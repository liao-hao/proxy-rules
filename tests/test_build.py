import json
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.error import URLError

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.build import build, render


class RuleTests(unittest.TestCase):
    def test_openai_ipv4_ipv6_and_metadata(self):
        source = {"parser": "openai_prefixes_json", "behavior": "ipcidr"}
        data = {"creationTime": "a", "prefixes": [
            {"ipv6Prefix": "2001:db8::/32"},
            {"ipv4Prefix": "192.0.2.10/32"},
            {"ipv4Prefix": "192.0.2.2/32"},
            {"ipv4Prefix": "192.0.2.2/32"},
        ]}
        expected = (
            "192.0.2.2/32\n192.0.2.10/32\n2001:db8::/32\n",
            "IP-CIDR,192.0.2.2/32,no-resolve\nIP-CIDR,192.0.2.10/32,no-resolve\n"
            "IP-CIDR6,2001:db8::/32,no-resolve\n",
        )
        self.assertEqual(render(source, json.dumps(data)), expected)
        data["prefixes"].reverse()
        data["creationTime"] = "b"
        self.assertEqual(render(source, json.dumps(data)), expected)

    def test_domains(self):
        source = {"parser": "text_lines", "behavior": "domain"}
        self.assertEqual(render(source, "# hosts\nB.example\na.example\nb.example # dup\n"),
                         ("a.example\nb.example\n", "DOMAIN,a.example\nDOMAIN,b.example\n"))

    def test_build_and_preserve_previous_outputs(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            upstream = root / "upstream"
            source = {"parser": "text_lines", "behavior": "ipcidr",
                      "url": upstream.as_uri(), "min_entries": 2}
            config = root / "sources.json"
            config.write_text(json.dumps({"sample": source}))
            upstream.write_text("192.0.2.3/32\n192.0.2.1/32\n")
            (root / "manual").mkdir()
            (root / "manual/sample.txt").write_text("192.0.2.2/32\n192.0.2.1/32\n")
            build(root)
            plain = root / "rules/sample.list"
            self.assertEqual(plain.read_text(), "192.0.2.1/32\n192.0.2.2/32\n192.0.2.3/32\n")
            originals = {p: p.read_bytes() for p in (root / "rules").iterdir()}
            self.assertIn(root / "rules/sample-classical.list", originals)

            upstream.write_text("192.0.2.4/32\n192.0.2.4/32\n")
            with self.assertRaisesRegex(ValueError, "unique upstream"):
                build(root)
            source["parser"] = "openai_prefixes_json"
            config.write_text(json.dumps({"sample": source}))
            with self.assertRaises(json.JSONDecodeError):
                build(root)
            upstream.unlink()
            with self.assertRaises(URLError):
                build(root)
            for path, data in originals.items():
                self.assertEqual(path.read_bytes(), data)
