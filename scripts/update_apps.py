#!/usr/bin/env python3
import json
import os
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APPS_JSON = ROOT / "apps.json"
BUNDLE_ID = "com.jbdotparty.Erosion"
RELEASE_API = "https://api.github.com/repos/Kianuni/Erosion-CN/releases/latest"

headers = {
    "Accept": "application/vnd.github+json",
    "User-Agent": "ipas-source-updater",
}
if os.environ.get("GITHUB_TOKEN"):
    headers["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"

request = urllib.request.Request(RELEASE_API, headers=headers)
with urllib.request.urlopen(request, timeout=30) as response:
    release = json.load(response)

assets = [asset for asset in release.get("assets", []) if asset["name"].lower().endswith(".ipa")]
if not assets:
    raise SystemExit("No IPA asset in latest Erosion-CN release")
asset = assets[0]

data = json.loads(APPS_JSON.read_text(encoding="utf-8"))
app = next((item for item in data["apps"] if item.get("bundleIdentifier") == BUNDLE_ID), None)
if app is None:
    raise SystemExit(f"App {BUNDLE_ID} not found in apps.json")

app.update({
    "version": re.sub(r"^v", "", release["tag_name"]),
    "versionDate": release["published_at"][:10],
    "versionDescription": "同步上游最新 Release。",
    "downloadURL": asset["browser_download_url"],
    "size": asset["size"],
})
APPS_JSON.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
