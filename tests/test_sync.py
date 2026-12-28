import unittest
from unittest.mock import patch
import sync


def release(tag, date, name="VImodloader-beta-0.34.elf"):
    return {"draft": False, "prerelease": True, "tag_name": tag,
            "published_at": date + "T12:00:00Z", "assets": [{
                "name": name, "state": "uploaded",
                "browser_download_url": f"https://github.com/{sync.UPSTREAM}/releases/download/{tag}/{name}",
                "digest": "sha256:" + "a" * 64, "size": 3607856}]}


class CatalogTests(unittest.TestCase):
    def test_preview_included(self):
        r = release("beta-0.34", "2026-12-26")
        self.assertEqual(sync.generate([r])["payloads"][0]["version"], "0.34-beta")

    def test_newest_and_stable_id(self):
        older = release("v0.4.0", "2026-12-26")
        newer = release("v0.5.0", "2026-12-27", "VIModLoader-v0.5.0.elf")
        p = sync.generate([older, newer])["payloads"][0]
        self.assertEqual(p["version"], "v0.5.0")
        self.assertEqual(p["id"], "vimodloader")
        self.assertEqual(p["checksum"], "a" * 64)

    def test_non_elf_and_draft_ignored(self):
        current = release("v0.4.0", "2026-12-26")
        draft = release("v0.5.0", "2026-12-27")
        draft["draft"] = True
        doc = release("v0.6.0", "2026-12-28", "FIRMWARE_MATRIX.json")
        self.assertEqual(sync.select_release([draft, doc, current])[0], current)

    def test_ambiguous_stops(self):
        r = release("v1", "2026-12-26")
        r["assets"] += release("v1", "2026-12-26", "VIModLoader-alt.elf")["assets"]
        with self.assertRaises(ValueError):
            sync.generate([r])

    def test_external_url_rejected(self):
        r = release("v1", "2026-12-26")
        r["assets"][0]["browser_download_url"] = "https://example.org/mod.elf"
        with self.assertRaises(ValueError):
            sync.generate([r])


if __name__ == "__main__":
    unittest.main()
