"""Tests for export.py. Run: uv run --with openpyxl python -m unittest scripts/test_export.py"""

from __future__ import annotations

import io
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(__file__))
import export  # noqa: E402

DOCS_FIXTURE = """\
## Supported generic patterns

| Provider | Token | Description | Precision |
| :------- | :---- | :---------- | :-------- |
| Generic  | rsa\\_private\\_key | RSA private keys | High |

## Supported patterns

| Provider | Secret | Secret type | Partner | User alert | Push protection | Validity check | Metadata | Base64 |
| --- | --- | --- | :---: | :---: | :---: | :---: | :---: | :---: |
| Amazon AWS | Access Key ID | aws_access_key_id aws_secret_access_key | ✓ | ✓ | ✓ | ✗ | ✗ | ✗ |
| Asana | PAT | asana_personal_access_token, [Token versions](#token-versions) | ✗ | ✓ | ✓ | ✗ | ✗ | ✗ |
| Adafruit | IO Key | adafruit_io_key | ✓ | ✗ | ✗ | ✗ | ✗ | ✗ |
"""


def alert(n: int, stype: str, state: str = "open", **extra):
    return {
        "number": n,
        "state": state,
        "secret_type": stype,
        "secret": "s3cr3t",
        "html_url": f"https://github.com/o/r/security/secret-scanning/{n}",
        "repository": {"name": "r", "full_name": "o/r", "owner": {"login": "o"}},
        **extra,
    }


class ExportTests(unittest.TestCase):
    def test_query_urls_chunks_types_and_keeps_commas_unescaped(self):
        types = [f"t{i}" for i in range(45)]
        urls = export.query_urls("/orgs/o/secret-scanning/alerts", "open", types)
        self.assertEqual(len(urls), 3)
        self.assertIn("state=open", urls[0])
        self.assertIn("secret_type=t0,t1,", urls[0])
        self.assertTrue(urls[2].endswith("secret_type=" + ",".join(types[40:])))

    def test_classify_dedupes_drops_excluded_and_strips_secrets(self):
        alerts = [alert(1, "aws_access_key_id"), alert(1, "aws_access_key_id"), alert(2, "password"), alert(3, "cp_16")]
        provider, generic, dropped = export.classify(alerts, {"password"}, {"cp_16"})
        self.assertEqual([a["number"] for a in provider], [1])
        self.assertEqual([a["number"] for a in generic], [2])
        self.assertEqual(dropped, {"cp_16": 1})
        self.assertTrue(all("secret" not in a for a in provider + generic))

    def test_docs_provider_types_keeps_user_alert_types_only(self):
        resp = mock.MagicMock()
        resp.__enter__.return_value.read.return_value = DOCS_FIXTURE.encode()
        with mock.patch.object(export.urllib.request, "urlopen", return_value=resp) as urlopen:
            types = export.docs_provider_types("3.19")
        self.assertIn("enterprise-server%403.19", urlopen.call_args.args[0])
        self.assertEqual(types, ["aws_access_key_id", "aws_secret_access_key", "asana_personal_access_token"])

    def test_gh_paginate_aborts_over_limit(self):
        lines = "".join(f'{{"number": {i}}}\n' for i in range(5))
        proc = mock.MagicMock(stdout=io.StringIO(lines), stderr=io.StringIO(""))
        with mock.patch.object(export.subprocess, "Popen", return_value=proc):
            with self.assertRaises(export.ExportError) as ctx:
                export.gh_paginate("github.com", "/x", 3)
        self.assertEqual(ctx.exception.code, 5)
        proc.kill.assert_called_once()

    def test_workbook_links_alert_urls(self):
        try:
            from openpyxl import load_workbook
        except ImportError:
            self.skipTest("openpyxl not installed")
        resolved = alert(2, "password", "resolved", resolution="false_positive")
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "out.xlsx")
            export.write_workbook(path, {"Generic patterns": [resolved]}, [("Host", "github.com")])
            wb = load_workbook(path)
            ws = wb["Generic patterns"]
            headers = [c.value for c in ws[1]]
            url = ws.cell(2, headers.index("Alert URL") + 1)
            self.assertEqual(url.hyperlink.target, resolved["html_url"])
            self.assertEqual(ws.cell(2, headers.index("Resolution") + 1).value, "false_positive")
            summary = [r for r in wb["Summary"].iter_rows(values_only=True)]
            self.assertIn(("Generic patterns", "resolved", "false_positive", 1, None), summary)


if __name__ == "__main__":
    unittest.main()
