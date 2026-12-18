import json
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import manifest as m

BASE = m.DOWNLOAD_PREFIX


def release(tag, assets=(), draft=False, body="notes"):
    return {
        "tag_name": tag, "name": f"Title {tag}", "body": body, "draft": draft,
        "published_at": "2026-12-18T12:00:00Z", "html_url": f"https://github.com/CursedWay-Audio/cwa-releases/releases/tag/{tag}",
        "assets": [{"name": n, "size": 10, "browser_download_url": BASE + f"{tag}/{n}", **({"digest": d} if d else {})} for n, d in assets],
    }


class Build(unittest.TestCase):
    def test_fixture(self):
        with open(os.path.join(os.path.dirname(__file__), "releases_fixture.json"), encoding="utf-8") as f:
            built = m.build(json.load(f), per_product=2)
        tags = [r["tag"] for r in built["releases"]]
        # drafts, odd tags dropped; 2 newest per product; versions compared as numbers, not text
        self.assertEqual(tags, ["comp-v0.3.10", "comp-v0.3.9", "eq-v0.4.0", "eq-v0.3.7"])
        self.assertEqual(built["schema"], 1)
        eq = built["releases"][2]
        self.assertEqual(eq["assets"][0], {"name": "CWA-EQ-0.4.0-windows-x64-setup.exe", "size": 10,
                                           "url": BASE + "eq-v0.4.0/CWA-EQ-0.4.0-windows-x64-setup.exe", "sha256": "a" * 64})
        self.assertNotIn("sha256", eq["assets"][1])  # no digest: the launcher falls back to SHA256SUMS.txt

    def test_foreign_urls_and_long_notes(self):
        r = release("eq-v1.0.0", [("a.exe", None)], body="x" * 20000)
        r["assets"].append({"name": "evil.exe", "size": 1, "browser_download_url": "https://evil.example/evil.exe"})
        out = m.build([r])["releases"][0]
        self.assertEqual([a["name"] for a in out["assets"]], ["a.exe"])
        self.assertEqual(len(out["notes"]), m.NOTES_LIMIT)

    def test_same_input_same_bytes(self):
        rs = [release("eq-v1.0.0"), release("comp-v1.0.0")]
        self.assertEqual(m.encode(m.build(rs)), m.encode(m.build(list(reversed(rs)))))


class Signing(unittest.TestCase):
    def test_good_tampered_wrong_key(self):
        private, public = m.new_key()
        _, other = m.new_key()
        data = m.encode(m.build([release("eq-v1.0.0")]))
        sig = m.sign(data, private)
        self.assertTrue(m.verify(data, sig, public))
        self.assertFalse(m.verify(data + b" ", sig, public))
        self.assertFalse(m.verify(data, sig, other))
        self.assertFalse(m.verify(data, "not base64!", public))

    def test_bad_key_is_refused(self):
        with self.assertRaises(ValueError):
            m.sign(b"x", "AAAA")


if __name__ == "__main__":
    unittest.main()
