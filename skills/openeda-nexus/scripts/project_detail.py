#!/usr/bin/env python3
"""Read public OSHWHub project details and report design evidence."""
import argparse
import json
import re
import sys
from html.parser import HTMLParser
from urllib.error import HTTPError, URLError
from urllib.parse import quote, unquote, urlsplit
from urllib.request import Request, urlopen

SITE = "https://oshwhub.com"
UUID = re.compile(r"[0-9a-f]{32}", re.IGNORECASE)
SOURCE_EXTENSIONS = (".eprj3", ".eprj", ".epro2", ".epro", ".kicad_pro",
                     ".kicad_sch", ".kicad_pcb", ".schdoc", ".pcbdoc")
MAX_RESPONSE = 8 * 1024 * 1024
BOM_LIMIT = 30


def project_path(reference):
    url = urlsplit(reference)
    if url.scheme or url.netloc:
        if url.scheme != "https" or url.netloc.lower() != "oshwhub.com":
            raise ValueError("只接受 https://oshwhub.com 的项目链接")
    path = unquote(url.path).strip("/")
    segments = path.split("/")
    if len(segments) != 2 or any(
        not segment or segment in (".", "..") or
        any(char in segment for char in "\\?#") or
        any(ord(char) < 32 for char in segment)
        for segment in segments
    ):
        raise ValueError("项目路径必须为 作者/项目")
    return path


def get_result(url, timeout):
    request = Request(url, headers={"Accept": "application/json", "User-Agent": "OpenEDA-Nexus/0.1"})
    with urlopen(request, timeout=timeout) as response:
        body = response.read(MAX_RESPONSE + 1)
    if len(body) > MAX_RESPONSE:
        raise ValueError("开源广场响应超过大小限制")
    data = json.loads(body)
    if not isinstance(data, dict):
        raise ValueError("开源广场响应格式异常")
    if data.get("success") is not True or data.get("code") != 0:
        raise ValueError(f"开源广场接口错误（code={data.get('code')}）")
    if not isinstance(data.get("result"), dict):
        raise ValueError("开源广场响应缺少结果对象")
    return data["result"]


class DescriptionText(HTMLParser):
    """Keep paragraph breaks while discarding markup and embedded code."""
    def __init__(self):
        super().__init__()
        self.parts = []
        self.hidden = None

    def handle_starttag(self, tag, attrs):
        if self.hidden:
            return
        if tag in ("script", "style"):
            self.hidden = tag
        elif tag in ("p", "br", "div", "li", "tr", "h1", "h2", "h3", "h4", "h5", "h6"):
            self.parts.append("\n")
        elif tag in ("td", "th"):
            self.parts.append(" ")

    def handle_endtag(self, tag):
        if tag == self.hidden:
            self.hidden = None

    def handle_data(self, data):
        if not self.hidden:
            self.parts.append(data)


def description_text(data):
    value = data.get("content")
    if not isinstance(value, str):
        return None, False
    if data.get("text_editor_type") == "richText":
        parser = DescriptionText()
        parser.feed(value)
        parser.close()
        value = "".join(parser.parts)
    value = re.sub(r"\n\s*\n+", "\n\n", value).strip()
    return value[:7000] or None, len(value) > 7000


def attachment_kind(name):
    suffix = name.casefold()
    if suffix.endswith(SOURCE_EXTENSIONS):
        return "editable_eda_source"
    if "gerber" in suffix or "制板文件" in suffix:
        return "manufacturing"
    if suffix.endswith((".stl", ".step", ".stp", ".3mf")):
        return "3d_model"
    if suffix.endswith((".pdf", ".png", ".jpg", ".jpeg", ".svg")):
        return "document_or_image"
    return "unclassified"


def list_attachments(project):
    listed = project.get("attachments")
    if not isinstance(listed, list):
        return None
    attachments = []
    for row in listed:
        if not isinstance(row, dict) or not isinstance(row.get("name"), str) or not row["name"].strip():
            return None
        attachments.append({
            "name": row["name"], "kind": attachment_kind(row["name"]),
            "size_bytes": row.get("size"),
            "has_file_reference": bool(row.get("src")),
        })
    return attachments


def preview_url(value):
    if not isinstance(value, str) or not value:
        return None
    if value.startswith("//"):
        value = "https:" + value
    try:
        url = urlsplit(value)
    except ValueError:
        return None
    return value if url.scheme == "https" and url.netloc and not url.username else None


def document(row, kind, board=None):
    return {"kind": kind, "board": board, "id": row.get("uuid"),
            "title": row.get("display_title") or row.get("title"),
            "preview_url": preview_url(row.get("thumb"))}


def bom_rows(raw):
    if isinstance(raw, dict):
        raw = raw.get("boms")
    try:
        rows = json.loads(raw) if isinstance(raw, str) else raw
    except ValueError:
        return None
    if not isinstance(rows, list):
        return None
    normalized = []
    for row in rows:
        if isinstance(row, dict):
            fields = (row.get("Name"), row.get("Designator"), row.get("Footprint"), row.get("Quantity"), row)
        elif isinstance(row, list) and len(row) >= 4 and row[0] != "Value":
            extra = row[4] if len(row) > 4 and isinstance(row[4], dict) else {}
            fields = (row[0], row[3], row[2], row[1], extra)
        else:
            continue
        name, designators, footprint, quantity, extra = fields
        normalized.append({
            "name": name, "designators": designators, "footprint": footprint, "quantity": quantity,
            "manufacturer_part": extra.get("Manufacturer Part") or extra.get("BOM_Manufacturer Part") or None,
            "supplier_part": extra.get("Supplier Part") or extra.get("BOM_Supplier Part") or None,
        })
    if rows and not normalized and not (isinstance(rows[0], list) and rows[0][:1] == ["Value"]):
        return None
    return normalized


def add_bom(groups, raw, board, source):
    rows = bom_rows(raw)
    if rows is not None:
        groups.append({"board": board, "source": source, "total_rows": len(rows),
                       "truncated": len(rows) > BOM_LIMIT, "rows": rows[:BOM_LIMIT]})


def standard_evidence(project):
    types = {1: "schematic", 8: "schematic", 3: "pcb"}
    rows = project.get("version_documents")
    docs = [
        document(row, types[row["docType"]]) for row in rows
        if isinstance(row, dict) and isinstance(row.get("docType"), int) and row["docType"] in types
    ] if isinstance(rows, list) else None
    boms = []
    add_bom(boms, project.get("boms"), None, "project")
    return docs, boms


def professional_evidence(data):
    if any(not isinstance(data.get(key), list) for key in ("boards", "out_schematics", "out_pcbs")):
        raise ValueError("专业版设计图接口缺少版图或文档列表")
    docs, boms = [], []

    def add_schematic(schematic, board):
        rows = schematic.get("documents", [])
        if not isinstance(rows, list):
            raise ValueError("专业版接口返回了无效原理图列表")
        for row in rows:
            if isinstance(row, dict) and row.get("uuid"):
                docs.append(document(row, "schematic", board))
        add_bom(boms, schematic.get("boms"), board, "schematic")

    def add_pcb(pcb, board):
        if pcb.get("uuid"):
            docs.append(document(pcb, "pcb", board))
        add_bom(boms, pcb.get("boms"), board, "pcb")

    for board in data["boards"]:
        if not isinstance(board, dict):
            raise ValueError("专业版设计图接口返回了无效板卡")
        add_schematic(board.get("schematic") or {}, board.get("name"))
        add_pcb(board.get("pcb_info") or {}, board.get("name"))
    for schematic in data["out_schematics"]:
        add_schematic(schematic, schematic.get("display_name"))
    for pcb in data["out_pcbs"]:
        add_pcb(pcb, pcb.get("display_title"))
    return docs, boms


def detail(reference, timeout=20):
    reference = reference.strip()
    if UUID.fullmatch(reference):
        project_id = reference.lower()
    else:
        path = project_path(reference)
        lookup = f"{SITE}/api/common/projects/getUuidByPath?path={quote(path, safe='')}"
        project_id = get_result(lookup, timeout).get("uuid")
    if not isinstance(project_id, str) or not UUID.fullmatch(project_id):
        raise ValueError("开源广场未返回有效的项目 UUID")

    detail_url = f"{SITE}/api/project/{project_id}"
    project = get_result(detail_url, timeout)
    if project.get("uuid") != project_id or project.get("public") is not True or project.get("publish") is not True:
        raise ValueError("接口未返回对应的公开发布项目")
    path = project_path(project.get("path") or "")
    page_url = f"{SITE}/{quote(path, safe='/')}"
    origin = project.get("origin")
    sources = {"project_page": page_url, "project_detail": detail_url}
    warnings = []
    docs, boms = None, []
    editor_url = None
    if origin == "std":
        docs, boms = standard_evidence(project)
        editor_url = f"https://lceda.cn/editor#project_id={project_id}"
    elif origin == "pro":
        preview_api = detail_url + "/proImages"
        sources["professional_design_metadata"] = preview_api
        editor_url = f"https://pro.lceda.cn/editor#id={project_id}"
        try:
            docs, boms = professional_evidence(get_result(preview_api, timeout))
        except (URLError, OSError, ValueError, AttributeError, TypeError) as error:
            warnings.append(f"专业版设计图元数据未能读取：{error}")

    attachments = list_attachments(project)
    if attachments is None:
        source_status = "unknown"
    elif any(row["kind"] == "editable_eda_source" for row in attachments):
        source_status = "listed"
    else:
        source_status = "not_listed"
    description, truncated = description_text(project)
    reprint = project.get("allow_reprint")
    reprint_notice = "未经作者授权，禁止转载" if reprint is True else None
    owner = project.get("owner") or {}
    if not isinstance(owner, dict):
        raise ValueError("开源广场返回了无效的作者信息")
    return {
        "id": project_id, "url": page_url, "name": project.get("name"),
        "author": owner.get("nickname") or owner.get("username"),
        "eda_edition": origin, "updated_at": project.get("updated_at"),
        "license": {"label": project.get("license") or None, "reprint_notice": reprint_notice},
        "engineering_files": {
            "editor_url": editor_url, "attachments": attachments,
            "editable_source_attachment_status": source_status,
            "site_attachment_access": "login_required" if attachments else None,
            "editable_download_verified": None,
        },
        "circuit": {
            "introduction": project.get("introduction"), "description": description,
            "description_truncated": truncated, "documents": docs, "bom_groups": boms,
        },
        "sources": sources, "warnings": warnings,
    }


def main():
    parser = argparse.ArgumentParser(description="读取开源广场公开项目详情，输出 JSON。")
    parser.add_argument("project", help="项目链接、作者/项目路径，或搜索结果的项目 UUID")
    args = parser.parse_args()
    try:
        result = detail(args.project)
    except HTTPError as error:
        print(json.dumps({"error": f"开源广场返回 HTTP {error.code}"}, ensure_ascii=False), file=sys.stderr)
        return 1
    except (URLError, OSError, ValueError) as error:
        print(json.dumps({"error": str(error)}, ensure_ascii=False), file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    raise SystemExit(main())
