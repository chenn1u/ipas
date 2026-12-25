#!/usr/bin/env python3
import json
import os
import re
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APPS_JSON = ROOT / "apps.json"
QNQ_JSON = ROOT / "qnq.json"
README = ROOT / "README.md"
QNQ_SOURCE_URL = "https://raw.githubusercontent.com/chenn1u/ipas/main/qnq.json"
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
    {"bundleIdentifier": "com.huami.facet", "repo": "huami1314/Facet"},
    {"bundleIdentifier": "com.liuliuya.PiliNative", "repo": "liuliuya2333/LiLite"},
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
sizes = {}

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

    # apps.json 只留 LiveContainer 会读的键，size 仅全能签那份需要，单独存起来
    sizes[app["bundleIdentifier"]] = asset["size"]
    app.pop("size", None)
    app.pop("category", None)
    app.update({
        "version": version_of(release["tag_name"], source.get("version_regex")),
        "versionDate": release["published_at"][:10],
        "versionDescription": "同步上游最新 Release。",
        "downloadURL": asset["browser_download_url"],
    })

APPS_JSON.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

# 全能签（NSKSign）单独一份：根键、字段类型、详情文本都按它自己的规范走
qnq = {
    "name": data["name"],
    "message": data["description"],
    "identifier": QNQ_SOURCE_URL,
    "sourceURL": QNQ_SOURCE_URL,
    "sourceicon": data["iconURL"],
    "payURL": "",
    "unlockURL": "",
    "apps": [
        {
            "name": app["name"],
            "type": "1",
            "version": app["version"],
            # 全能签按带时区的 ISO8601 解析日期
            "versionDate": app["versionDate"] + "T00:00:00+08:00",
            # 全能签的应用详情只显示这个字段，用副标题作简短描述
            "versionDescription": app.get("subtitle") or app.get("localizedDescription", ""),
            "lock": "0",
            "downloadURL": app["downloadURL"],
            "isLanZouCloud": "0",
            "iconURL": app["iconURL"],
            "tintColor": "",
            "size": str(sizes[app["bundleIdentifier"]]),
        }
        for app in data["apps"]
    ],
}
assert all(a["size"].isdigit() and a["versionDescription"] and "+08:00" in a["versionDate"] for a in qnq["apps"])
QNQ_JSON.write_text(json.dumps(qnq, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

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
print(f"updated {len(data['apps'])} apps in apps.json, qnq.json and README.md")
