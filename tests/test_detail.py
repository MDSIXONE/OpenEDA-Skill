import importlib.util
import json
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import URLError

script = Path(__file__).resolve().parents[1] / "skills/openeda-nexus/scripts/project_detail.py"
spec = importlib.util.spec_from_file_location("project_detail", script)
project_detail = importlib.util.module_from_spec(spec)
spec.loader.exec_module(project_detail)
PROJECT_ID = "123456789abcdef0123456789abcdef0"


def project(**fields):
    return {"uuid": PROJECT_ID, "path": "author/project", "name": "参考电路",
            "public": True, "publish": True, **fields}


class DetailTests(unittest.TestCase):
    def test_standard_gerber_is_not_editable_source(self):
        data = project(
            origin="std", license="MIT",
            attachments=[{"name": "Gerber_board.zip", "src": "/attachments/gerber.zip"}],
            version_documents=[{"docType": 1, "title": "Sheet_1"}],
            boms=json.dumps([["Value", "Quantity", "Package", "Components"],
                             ["TP4056", 1, "SOP-8", "U1", {"Supplier Part": "C16581"}]]),
        )
        with patch.object(project_detail, "get_result", side_effect=[{"uuid": PROJECT_ID}, data]):
            result = project_detail.detail("https://oshwhub.com/author/project?from=search")
        files = result["engineering_files"]
        self.assertEqual(files["editable_source_attachment_status"], "not_listed")
        self.assertIsNone(files["editable_download_verified"])
        self.assertEqual(files["attachments"][0]["kind"], "manufacturing")
        self.assertEqual(result["circuit"]["documents"][0]["kind"], "schematic")
        self.assertEqual(result["circuit"]["bom_groups"][0]["rows"][0]["supplier_part"], "C16581")

    def test_professional_documents_and_native_attachment(self):
        data = project(origin="pro", allow_reprint=True,
                       attachments=[{"name": "design.epro", "src": "/attachments/design.epro"}])
        design = {"boards": [{
            "name": "controller",
            "schematic": {"documents": [{"uuid": "sch-id", "display_title": "Power"}]},
            "pcb_info": {"uuid": "pcb-id", "display_title": "Board", "boms": {"boms": json.dumps([
                {"Name": "MCU", "Designator": "U1", "Manufacturer Part": "TEST123"},
            ])}},
        }], "out_schematics": [], "out_pcbs": []}
        with patch.object(project_detail, "get_result", side_effect=[data, design]):
            result = project_detail.detail(PROJECT_ID)
        self.assertEqual([(item["kind"], item["title"]) for item in result["circuit"]["documents"]],
                         [("schematic", "Power"), ("pcb", "Board")])
        self.assertEqual(result["circuit"]["bom_groups"][0]["rows"][0]["manufacturer_part"], "TEST123")
        self.assertEqual(result["engineering_files"]["editable_source_attachment_status"], "listed")
        self.assertIsNone(result["engineering_files"]["editable_download_verified"])
        self.assertEqual(result["license"]["reprint_notice"], "未经作者授权，禁止转载")

    def test_missing_professional_metadata_keeps_detail_and_marks_unknown(self):
        data = project(origin="pro", license="GPL 3.0")
        with patch.object(project_detail, "get_result", side_effect=[data, URLError("offline")]):
            result = project_detail.detail(PROJECT_ID)
        self.assertEqual(result["license"]["label"], "GPL 3.0")
        self.assertIsNone(result["circuit"]["documents"])
        self.assertEqual(result["engineering_files"]["editable_source_attachment_status"], "unknown")
        self.assertTrue(result["warnings"])

    def test_rejects_foreign_urls_and_nonpublic_results(self):
        with patch.object(project_detail, "get_result") as fetch:
            with self.assertRaises(ValueError):
                project_detail.detail("https://oshwhub.com.example.org/author/project")
            fetch.assert_not_called()
        with patch.object(project_detail, "get_result", return_value=project(public=False)):
            with self.assertRaises(ValueError):
                project_detail.detail(PROJECT_ID)
