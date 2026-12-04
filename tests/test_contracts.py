import json
import unittest
from types import SimpleNamespace
from unittest.mock import patch
from urllib.error import HTTPError

from tools.adscrawl_client import AdsCrawlClientError, capture_options, post_json
from tools.render_page import RenderPageTool


class Harness:
    runtime = SimpleNamespace(credentials={"api_key": "test-only"})

    def create_json_message(self, value):
        return {"json": value}

    def create_text_message(self, value):
        return {"text": value}


class ContractTests(unittest.TestCase):
    def invoke(self, params, result):
        with patch("tools.render_page.post_json", return_value=("application/json", result)) as send:
            messages = list(RenderPageTool._invoke(Harness(), {"url": "https://example.com", **params}))
        return messages, send

    def test_generic_json_has_no_article_field_requirement(self):
        messages, send = self.invoke({"content_mode": "json"}, b'{"products":[]}')
        self.assertEqual(messages[0]["json"]["result"], {"products": []})
        self.assertEqual(send.call_args.args[1]["contentMode"], "json")
        self.assertEqual(send.call_count, 1)

    def test_configured_capture_and_false_values(self):
        formats = ["markdown", {"type": "json", "prompt": "Products", "schema": {"type": "object"}}]
        params = {"formats_json": json.dumps(formats), "content_mode": "markdown", "selector": "main",
                  "extraction_mode": "page", "only_main_content": False, "full_page": False,
                  "max_age": 0, "store_in_cache": False}
        messages, send = self.invoke(params, b'{"markdown":"# Hello","json":{"products":[]}}')
        body = send.call_args.args[1]
        self.assertNotIn("contentMode", body)
        self.assertEqual(body["formats"], formats)
        self.assertEqual(body["selector"], "main")
        self.assertEqual(body["maxAge"], 0)
        for field in ["onlyMainContent", "fullPage", "storeInCache"]:
            self.assertIs(body[field], False)
        self.assertEqual(messages[0]["json"]["content_mode"], "formats")
        self.assertEqual(messages[0]["json"]["result"]["json"], {"products": []})

    def test_text_mode_and_default_budget(self):
        messages, send = self.invoke({}, b'# Hello')
        self.assertIn("# Hello", messages[0]["text"])
        self.assertEqual(send.call_args.args[1]["timeoutMs"], 60000)
        self.assertEqual(send.call_args.args[1]["contentMode"], "markdown")

    def test_invalid_input_never_calls_transport(self):
        bad = [{"formats_json": "[]"}, {"formats_json": "{}"}, {"formats_json": "[\"pdf\"]"},
               {"formats_json": '[{"type":"json","schema":[]}]'},
               {"formats_json": '[{"type":"json"},{"type":"json"}]'},
               {"formats_json": "not json"}, {"max_age": -1}, {"max_age": True},
               {"max_age": 1.5}, {"store_in_cache": "false"}, {"extraction_mode": []}]
        for params in bad:
            with self.subTest(params=params):
                messages, send = self.invoke(params, b'{}')
                self.assertIn("error", messages[0]["json"])
                send.assert_not_called()

    def test_json_rejects_lists_and_invalid_json(self):
        for body in [b'[]', b'null', b'bad']:
            messages, _ = self.invoke({"content_mode": "json"}, body)
            self.assertIn("error", messages[0]["json"])

    def test_http_budget_result_bound_and_error_safety(self):
        class Response:
            headers = {"Content-Type": "application/json"}
            def __enter__(self): return self
            def __exit__(self, *args): pass
            def read(self, limit):
                self.limit = limit
                return b'{}'
        response = Response()
        with patch("tools.adscrawl_client.build_opener") as build:
            opener = build.return_value
            opener.open.return_value = response
            self.assertEqual(post_json("/html", {"url": "https://example.com"}, "test-only", 90000)[1], b'{}')
            self.assertEqual(opener.open.call_args.kwargs["timeout"], 130)
            self.assertEqual(response.limit, 1_048_577)
            request = opener.open.call_args.args[0]
            self.assertEqual(request.full_url, "https://api.adscrawl.net/html")
            opener.open.side_effect = HTTPError(request.full_url, 401, "SECRET", {}, None)
            with self.assertRaises(AdsCrawlClientError) as error:
                post_json("/html", {}, "test-only", 90000)
            self.assertNotIn("SECRET", str(error.exception))

    def test_empty_optional_values_remain_absent(self):
        self.assertEqual(capture_options({"formats_json": "", "extraction_mode": "", "max_age": ""}), {})


if __name__ == "__main__":
    unittest.main()
