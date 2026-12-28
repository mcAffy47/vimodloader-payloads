"""Generate a Payload Manager manifest from the official upstream release assets."""
import json
import os
import re
import hashlib
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse, unquote
from urllib.request import Request, urlopen

UPSTREAM = "flashierpeak/VIModLoader"
API = f"https://api.github.com/repos/{UPSTREAM}/releases?per_page=100"
MANIFEST = Path(__file__).with_name("payloads.json")
FILENAME = re.compile(r"vimodloader(?:[-_.][a-z0-9._-]+)?\.elf", re.I)


def request(url, api=False):
    headers = {"User-Agent": "vimodloader-payload-catalog/1.0"}
    if api:
        headers.update({"Accept": "application/vnd.github+json",
                        "X-GitHub-Api-Version": "2022-11-28"})
        if os.environ.get("GH_TOKEN"):
            headers["Authorization"] = "Bearer " + os.environ["GH_TOKEN"]
    return urlopen(Request(url, headers=headers), timeout=45)


def trusted_url(url, filename, tag):
    p = urlparse(url)
    return (p.scheme == "https" and p.netloc == "github.com"
            and unquote(p.path) == f"/{UPSTREAM}/releases/download/{tag}/{filename}"
            and not p.query and not p.fragment)


def published(release):
    return datetime.fromisoformat(release["published_at"].replace("Z", "+00:00"))


def select_release(releases):
    eligible = [r for r in releases if not r.get("draft") and r.get("published_at")]
    for rel in sorted(eligible, key=published, reverse=True):
        candidates = [
            a for a in rel.get("assets", [])
            if FILENAME.fullmatch(a.get("name", ""))
            and a.get("state") == "uploaded"
            and trusted_url(a.get("browser_download_url", ""), a["name"], rel["tag_name"])
        ]
        if len(candidates) > 1:
            raise ValueError(f"{rel['tag_name']}: mehrere passende ELF-Dateien; bitte manuell prüfen.")
        if candidates:
            return rel, candidates[0]
    raise ValueError("Keine eindeutige VIModLoader-ELF gefunden.")


def asset_sha256(asset):
    digest = asset.get("digest") or ""
    if re.fullmatch(r"sha256:[a-f0-9]{64}", digest, re.I):
        return digest.split(":", 1)[1].lower()
    # Older GitHub releases may lack an asset digest. Hash bytes without running the ELF.
    expected = asset.get("size", 0)
    if not 0 < expected <= 128 * 1024 * 1024:
        raise ValueError("Ungültige Dateigröße.")
    h, count = hashlib.sha256(), 0
    with request(asset["browser_download_url"]) as response:
        while chunk := response.read(1024 * 1024):
            count += len(chunk)
            if count > expected:
                raise ValueError("Datei größer als GitHub-Angabe.")
            h.update(chunk)
    if count != expected:
        raise ValueError("Unvollständiger Download.")
    return h.hexdigest()


def generate(releases):
    rel, asset = select_release(releases)
    tag = rel["tag_name"]
    return {
        "name": "VIModLoader (Community-Quelle)",
        "payloads": [{
            "id": "vimodloader",
            "name": "VIModLoader",
            "filename": asset["name"],
            "url": asset["browser_download_url"],
            "description": ("VIModLoader: PC-Mods für GTA VI auf PS5 (Story-Modus). "
                            "Firmware- und Spielversion vor Nutzung in den Release-Hinweisen prüfen. "
                            "Spielstand vorher sichern."),
            "version": re.sub(r"^beta[-_](\d+(?:\.\d+)*)$", r"\1-beta", tag, flags=re.I),
            "last_update": published(rel).date().isoformat(),
            "category": "Game Mods",
            "checksum": asset_sha256(asset),
            "author": "flashierpeak",
            "source": f"https://github.com/{UPSTREAM}"
        }]
    }


def main():
    with request(API, api=True) as response:
        releases = json.load(response)
    if not isinstance(releases, list):
        raise ValueError("Ungültige GitHub-Antwort.")
    manifest = generate(releases)
    # Never overwrite the known-good manifest on network, hash or selection errors.
    tmp = MANIFEST.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(MANIFEST)
    print("Aktuell:", manifest["payloads"][0]["version"])


if __name__ == "__main__":
    main()
