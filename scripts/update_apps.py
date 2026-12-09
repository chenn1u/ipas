#!/usr/bin/env python3
import json
import os
import re
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APPS_JSON = ROOT / "apps.json"
README = ROOT / "README.md"
SOURCES = [
    {"bundleIdentifier": "com.jbdotparty.Erosion", "repo": "Kianuni/Erosion-CN"},
    {"bundleIdentifier": "app.local.iPadn", "repo": "mengangs/ipadn", "exclude": "lite"},
    {"bundleIdentifier": "com.huami.gestultx", "repo": "huami1314/GestaltX"},
    {"bundleIdentifier": "cz.kolbi.wqfiles", "repo": "kolbicz/WQFiles"},
    {"bundleIdentifier": "com.muxui.ParcelHelper", "repo": "O96u/ParcelHelper"},
    {"bundleIdentifier": "mumu.pduola.WQManager", "repo": "hseons/WQManager"},
    {
        "bundleIdentifier": "com.yingshib.xg",
        "repo": "Xanerix/guoapp",
        "version_regex": r"^app-v([0-9.]+)",
    },
    {"bundleIdentifier": "com.huami.wclab", "repo": "huami1314/WCLab"},
    {"bundleIdentifier": "com.xmgo.player", "repo": "juzinailao/XMGO"},
]

headers = {
    "Accept": "application/vnd.github+json",
    "User-Agent": "ipas-source-updater",
}
if os.environ.get("GITHUB_TOKEN"):
    headers["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"


def latest_release(repo):
    request = urllib.request.Request(
        f"https://api.github.com/repos/{repo}/releases/latest",
        headers=headers,
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def version_of(tag, pattern=None):
    if not pattern:
        return re.sub(r"^v", "", tag)
    match = re.search(pattern, tag)
    if not match:
        raise SystemExit(f"Tag {tag} does not match {pattern}")
    return match.group(1)


def ipa_asset(release, exclude=None):
    assets = [asset for asset in release.get("assets", []) if asset["name"].lower().endswith(".ipa")]
    if exclude:
        assets = [asset for asset in assets if exclude not in asset["name"].lower()]
    if not assets:
        raise SystemExit(f"No matching IPA asset in release {release.get('tag_name')}")
    return assets[0]


data = json.loads(APPS_JSON.read_text(encoding="utf-8"))

for source in SOURCES:
    try:
        release = latest_release(source["repo"])
    except urllib.error.HTTPError as error:
        # 404 表示仓库无 Release（如被删除或整改），跳过该源，条目留给人工处理
        if error.code == 404:
            print(f"skip {source['repo']}: no release")
            continue
        raise
    asset = ipa_asset(release, source.get("exclude"))
    app = next(
        (item for item in data["apps"] if item.get("bundleIdentifier") == source["bundleIdentifier"]),
        None,
    )
    if app is None:
        raise SystemExit(f"App {source['bundleIdentifier']} not found in apps.json")

    app.update({
        "version": version_of(release["tag_name"], source.get("version_regex")),
        "versionDate": release["published_at"][:10],
        "versionDescription": "同步上游最新 Release。",
        "downloadURL": asset["browser_download_url"],
        "size": asset["size"],
    })

APPS_JSON.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

homepages = {
    source["bundleIdentifier"]: f"https://github.com/{source['repo']}" for source in SOURCES
}
table = ["| 软件 | 主页 | 版本 |", "| --- | --- | --- |"]
for app in data["apps"]:
    homepage = homepages.get(app["bundleIdentifier"], "")
    table.append(f"| {app['name']} | {homepage} | {app['version']} |")

readme = README.read_text(encoding="utf-8")
if "<!-- apps:begin -->" not in readme:
    raise SystemExit("README.md 缺少 <!-- apps:begin --> 标记")
# 用函数作为替换值，避免表格里的反斜杠被当成转义
readme = re.sub(
    r"<!-- apps:begin -->\n.*?<!-- apps:end -->",
    lambda _: f"<!-- apps:begin -->\n{chr(10).join(table)}\n<!-- apps:end -->",
    readme,
    count=1,
    flags=re.S,
)
README.write_text(readme, encoding="utf-8")
print(f"updated {len(data['apps'])} apps in apps.json and README.md")
