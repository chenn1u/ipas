# ipas

iOS 侧载 IPA 源。同一批应用提供两份源文件，LiveContainer 与全能签各用一份，字段互不干扰。

## 源地址

| 客户端 | 源地址 |
| --- | --- |
| LiveContainer | `https://raw.githubusercontent.com/chenn1u/ipas/main/apps.json` |
| 全能签（NSKSign） | `https://raw.githubusercontent.com/chenn1u/ipas/main/qnq.json` |

## 文件说明

| 客户端 | 源文件 | 读取的字段 |
| --- | --- | --- |
| LiveContainer | `apps.json` | 根 `name` / `description` / `iconURL`，应用 `bundleIdentifier` + 扁平的 `version` / `versionDate` / `downloadURL` / `iconURL`；介绍取 `localizedDescription`，版本说明取 `versionDescription` |
| 全能签（NSKSign） | `qnq.json` | 根 `message` / `sourceicon` / `sourceURL` / `payURL` / `unlockURL`，应用 `type` / `lock` / `isLanZouCloud` / `tintColor` / `versionDescription`；`size` 为字符串，`versionDate` 为带时区的 ISO8601 |
| AltStore / SideStore 官方 App | 无 | 要求标准 `versions[]` 数组结构，未适配 |

两份文件都由同步脚本从同一批上游 Release 生成，应用、版本、下载地址保持一致，各自只保留对应客户端会读取的字段，不混写。差异只在字段形状和介绍文案：全能签的应用详情只显示 `versionDescription`，所以 `qnq.json` 里放的是简短描述（取应用副标题）；`apps.json` 里仍保留「同步上游最新 Release。」作为版本说明。

## 收录应用

<!-- apps:begin -->
| 软件 | 主页 | 版本 |
| --- | --- | --- |
| Erosion | https://github.com/Kianuni/Erosion-CN | 1.0.19 |
| iPadn | https://github.com/mengangs/ipadn | 2.3.5 |
| GestaltX | https://github.com/huami1314/GestaltX | 1.2.4 |
| ParcelHelper | https://github.com/O96u/ParcelHelper | 1.3.11 |
| WQManager | https://github.com/hseons/WQManager | 0.7.3 |
| WQ Files | https://github.com/kolbicz/WQFiles | 0.9.95 |
| 小果影视 | https://github.com/Xanerix/guoapp | 2.0.6 |
| WCLab | https://github.com/huami1314/WCLab | 2.0.6 |
| XMGO | https://github.com/juzinailao/XMGO | 0.1.3 |
| Facet | https://github.com/huami1314/Facet | 0.4.12 |
| 轻哩 LiLite | https://github.com/liuliuya2333/LiLite | 1.0.80 |
<!-- apps:end -->

## 更新方式

每天 00:00 UTC 自动同步上游最新 Release，也可在 GitHub Actions 手动触发。表格由 `scripts/update_apps.py` 从 `apps.json` 生成，请勿手工修改。
