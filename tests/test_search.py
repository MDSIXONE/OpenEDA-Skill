import importlib.util
import io
import json
import unittest
from pathlib import Path
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("search_oshwhub", Path(__file__).resolve().parents[1] / "skills" / "openeda-nexus" / "scripts" / "search_oshwhub.py")
search = importlib.util.module_from_spec(spec)
spec.loader.exec_module(search)


class SearchTests(unittest.TestCase):
    def response(self, data):
        return io.BytesIO(json.dumps(data, ensure_ascii=False).encode("utf-8"))

    def test_normalizes_result_without_inventing_license(self):
        result = {"success": True, "code": 0, "result": {"page": 2, "pageSize": 1, "total": 2, "totalPage": 2,
                  "lists": [{"uuid": "abc", "path": "author/project", "name": "测试电路", "owner": {"nickname": "作者"}}]}}
        with patch.object(search.urllib.request, "urlopen", return_value=self.response(result)) as call:
            found = search.search("温湿度", page=2, page_size=1)
        self.assertEqual(found["projects"][0]["url"], "https://oshwhub.com/author/project")
        self.assertIsNone(found["projects"][0]["license"])
        self.assertIsNone(found["projects"][0]["engineering_files_available"])
        body = json.loads(call.call_args.args[0].data)
        self.assertEqual((body["keywords"], body["type"], body["page"]), ("温湿度", "project", 2))

    def test_invalid_response_is_not_a_successful_empty_result(self):
        with patch.object(search.urllib.request, "urlopen", return_value=self.response({"success": False, "code": 500})):
            with self.assertRaises(ValueError):
                search.search("test")

    def test_rejects_unsafe_project_path(self):
        result = {"success": True, "code": 0, "result": {"lists": [{"path": "../other"}]}}
        with patch.object(search.urllib.request, "urlopen", return_value=self.response(result)):
            with self.assertRaises(ValueError):
                search.search("test")


if __name__ == "__main__":
    unittest.main()
