#!/usr/bin/env python3
"""Search OSHWHub projects using the search endpoint used by its website."""
import argparse
import json
import sys
import urllib.error
import urllib.parse
import urllib.request

ENDPOINT = "https://oshwhub.com/api/search/data"


def search(keyword, page=1, page_size=10, sort="", timeout=20):
    payload = {"type": "project", "keywords": keyword, "category": "all",
               "sort": sort, "page": page, "pageSize": page_size}
    request = urllib.request.Request(
        ENDPOINT, data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json", "Accept": "application/json",
                 "Referer": "https://oshwhub.com/search", "User-Agent": "OpenEDA-Nexus/0.1"},
        method="POST")
    with urllib.request.urlopen(request, timeout=timeout) as response:
        data = json.load(response)
    if not isinstance(data, dict):
        raise ValueError("站内搜索接口返回格式异常")
    if data.get("success") is not True or data.get("code") != 0:
        raise ValueError("站内搜索接口返回失败: " + str(data.get("msg", data.get("code", "未知错误"))))
    result = data.get("result")
    if not isinstance(result, dict) or not isinstance(result.get("lists"), list):
        raise ValueError("站内搜索接口返回格式异常：缺少项目列表")
    projects = []
    for item in result["lists"]:
        if not isinstance(item, dict):
            raise ValueError("站内搜索接口返回格式异常：项目不是对象")
        path = item.get("path")
        if not isinstance(path, str) or not path or path.startswith("/") or ".." in path.split("/") or "\\" in path:
            raise ValueError("站内搜索接口返回格式异常：项目路径无效")
        owner = item.get("owner") or {}
        if not isinstance(owner, dict):
            raise ValueError("站内搜索接口返回格式异常：作者不是对象")
        projects.append({
            "id": item.get("uuid"), "name": item.get("name"),
            "url": "https://oshwhub.com/" + urllib.parse.quote(path, safe="/"),
            "description": item.get("introduction"),
            "author": owner.get("nickname") or owner.get("username"),
            "eda_edition": item.get("origin"), "updated_at": item.get("updated_at"),
            "counts": item.get("count"), "license": None, "engineering_files_available": None,
        })
    return {"source": "oshwhub_site_search", "query": keyword,
            "page": result.get("page"), "page_size": result.get("pageSize"),
            "total": result.get("total"), "total_pages": result.get("totalPage"),
            "projects": projects}


def main():
    parser = argparse.ArgumentParser(description="搜索立创开源硬件平台的公开工程，输出 JSON。")
    parser.add_argument("keyword", help="搜索关键词")
    parser.add_argument("--page", type=int, default=1, help="页码，从 1 开始")
    parser.add_argument("--page-size", type=int, default=10, help="每页数量，1–50")
    parser.add_argument("--sort", choices=["relevance", "views", "like", "collect", "new"], default="relevance")
    args = parser.parse_args()
    keyword = args.keyword.strip()
    if not keyword or args.page < 1 or not 1 <= args.page_size <= 50:
        parser.error("关键词不能为空；页码必须大于 0，每页数量必须为 1–50")
    try:
        result = search(keyword, args.page, args.page_size, "" if args.sort == "relevance" else args.sort)
    except (urllib.error.URLError, TimeoutError, OSError, ValueError, json.JSONDecodeError) as exc:
        print(json.dumps({"error": str(exc), "query": keyword}, ensure_ascii=False), file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    raise SystemExit(main())
