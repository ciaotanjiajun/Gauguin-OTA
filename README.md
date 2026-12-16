# LineageOS 24.0 官方底包 + 官方 microG（gauguin）改造 OTA

小米 gauguin（Redmi Note 9 Pro 5G / Mi 10i 5G）的 **官方 LineageOS 24.0 + 官方上游 microG + 如下改造** 整包，无需 root，刷入后可用系统自带 Updater 直接 OTA。

本项目的改造内容：

- **内置 AppMarket**（`top.nkbe.appmarket`，保留静默安装权限）
- **内置 CatShare**（`moe.reimu.catshare`，互传工具）
- **Gboard** 替换 AOSP LatinIME
- **多用户解锁**（product `/etc/build.prop` 写入 `fw.max_users=4`、`fw.show_multiuserui=true`，对齐 Pixel 4 个可切换用户，自动启用访客模式）
- **克隆应用（App Cloning）**（原生 AOSP 功能，内置 RRO overlay 开启克隆应用设置页与可克隆应用白名单，无需 GMS）
- **Gemini / Pixel 静态整合**（Google App、Gemini、NgaResources、feature XML、Google TTS、Pixel 10 Pro 静态属性）
- **自签 OTA 信任链** + product `lineage.updater.uri` 指向本仓库 `ota.json`

> - 底包是**官方原生 LineageOS**（不是 LineageOS for microG）；microG 组件直接来自 microG 官方 GitHub Release。
> - **20261209 已实测通过**；含多用户解锁与克隆应用的 20261209 整包已更新到同一 Release，可直接通过系统 Updater 检测安装（需先刷过一次改造版 mod-recovery）。

## 下载（每个版本一个独立 Release）

| 构建 | 状态 | 整包文件名 | Release | 整包 sha256 |
| --- | --- | --- | --- | --- |
| 20261209 | 最新（已实测） | `lineage-24.0-20261209-nightly-gauguin-signed.zip` | [ota-20261209](https://github.com/ciaotanjiajun/gauguin-ota/releases/tag/ota-20261209) | `30e1cae74f75617532919fb99aac238bdebccb9551b6ecbd51ed9d43901b88e7` |
| 20261202 | 历史版本 | `lineage-24.0-20261202-official-microG-gauguin-mod-ota.zip` | [ota-20261202](https://github.com/ciaotanjiajun/gauguin-ota/releases/tag/ota-20261202) | `473ce28654be970939cb0216360c4a4d406efc819522c3c13b1985b223f53ed7` |
| 20261125 | 历史版本 | `lineage-24.0-20261125-official-microG-gauguin-mod-ota.zip` | [ota-20261125](https://github.com/ciaotanjiajun/gauguin-ota/releases/tag/ota-20261125) | `7f99a942d4d9e18c3e75a40953397e382aea53a873587f4bdc2fe0cb520f8758` |

- 当前 OTA 清单（手机 Updater 读取）：<https://raw.githubusercontent.com/ciaotanjiajun/gauguin-ota/main/ota.json>，指向最新 `20261209` 构建。
- 每个 Release 都提供该版本完整的官方结构资产：`boot.img`、`dtbo.img`、`super_empty.img`、`vbmeta.img`、`vbmeta_system.img`，以及改造版 `mod-recovery.img`、标准命名 `lineage-24.0-<日期>-nightly-gauguin-signed.zip` 整包和各自 `.sha256sum`。
- **保留策略**：和官方 LineageOS 下载站一致，仅保留最近 **3** 个构建（当前为 20261209 / 20261202 / 20261125）；更老的 `ota-YYYYMMDD` Release 会由每日定时任务自动清理（旧 LineageOS for microG 底包 `ota-20261111` 已按此策略清理）。

## 当前版本（20261209）

- **底包**：官方 LineageOS 24.0 20261209（`lineage-24.0-20261209-nightly-gauguin-signed.zip`）
- **官方上游 microG**：
  - GmsCore 0.3.18.252432（`com.google.android.gms`）
  - FakeStore 0.3.18.40226（`com.android.vending`）
  - GsfProxy v0.1.0（`com.google.android.gsf`）
  - 配套的 privapp 权限、default-permissions、sysconfig XML
- 安全补丁：2026-12-01；SDK：37

## 相对官方底包的改动

1. **应用替换（保留原版签名）**
   - 内置 **AppMarket**（`top.nkbe.appmarket`，授予 `INSTALL_PACKAGES` 支持静默安装）
   - 内置 **CatShare**（`moe.reimu.catshare`，互传工具，不是应用商店替代品）
   - 删除 AOSP 键盘 `LatinIME`，换成 **Gboard**（Google 官方原版 APK，放在 `product/app/Gboard`）
2. **自带 Updater OTA**
   - system 与 recovery ramdisk 的 `otacerts.zip` 均加入本项目的自签 OTA 证书
   - 整包用自签证书按 SignApk 格式重新签名
   - **整包内置改造版 recovery**：包内根目录 `recovery.img` 与 vendor `/etc/recovery.img` 均为加入自签证书的改造版，并同步 `/vendor/bin/install-recovery.sh` 校验 SHA1；即使系统更新里开启「更新恢复模式」，也只会写入改造版 recovery，不会刷回官方 2 证书 Recovery
   - product `/etc/build.prop` 写入 `lineage.updater.uri` 指向本仓库 `ota.json`
3. **Gemini / Pixel 静态整合（无 root）**
   - 预装 Google App（Velvet 17.56.15.sa.arm64，Pixel Android 17 原版）与 Gemini（`com.google.android.apps.bard` 1.0.928324527）
   - 加入 NgaResources、NGA / Gemini / Pixel Experience feature XML、GSA / TTS overlay、Google TTS，以及 Hotword hidden API 白名单
   - system/product 写入 Pixel 10 Pro（blazer）静态伪装属性（`ro.product.*`、`ro.build.fingerprint`、`ro.opa.eligible_device=true` 等）
   - 补齐 Velvet 的 privapp 权限白名单
4. **多用户解锁（对齐 Pixel）**
   - product `/etc/build.prop` 写入 `fw.max_users=4`、`fw.show_multiuserui=true`
   - 开启「设置 → 系统 → 多用户」，最多 4 个可切换用户（机主 + 3 个附加用户），访客模式随多用户自动启用
   - 不改框架 APK，不影响自签 OTA 信任链
5. **克隆应用（AOSP App Cloning）**
   - 原生 AOSP 功能，LineageOS 默认关闭页面并留空白名单；本包通过 product `/overlay/` 下的两个 RRO overlay 开启：
     - `CloneSettingsOverlay.apk`：覆盖 `com.android.settings` 的 `config_cloned_apps_page_enabled=true`
     - `CloneFrameworkOverlay.apk`：覆盖 `android` 的 `cloneable_apps` 数组，写入常用中英文应用白名单
   - 与普通多用户独立；`fw.max_users` 只控制普通多用户，克隆应用底层会自动创建 Clone profile
   - 无需 GMS / root，可在设置中搜索「克隆应用」或进入应用设置使用
6. **语音唤醒**
   - 官方 LineageOS 底包本身已包含 `HotwordEnrollmentOKGoogleHEXAGON`、`HotwordEnrollmentXGoogleHEXAGON`、权限白名单以及 system_ext 的 `com.android.hotwordenrollment.common.util`，已原样保留
   - 需在 Google App 内授予麦克风权限并手动开启 Voice Match
7. **保持官方文件结构**
   - Release 资产提供 `boot.img`、`dtbo.img`、`super_empty.img`、`vbmeta.img`、`vbmeta_system.img`，以及改造版 `mod-recovery.img`、标准命名 `lineage-24.0-<日期>-nightly-gauguin-signed.zip` 整包和各自 `.sha256sum`
   - 无需 root，不清数据；首次从官方未改造系统切换需先刷 `mod-recovery.img`；从本项目的旧改造版（同一自签证书）可直接在「设置 → 系统 → 更新」里 OTA

## 自动构建与更新

- 云主机每日定时任务会检查官方 LineageOS API（<https://download.lineageos.org/api/v2/devices/gauguin/builds>）的 24.0 构建。
- 发现新构建后：从官方镜像下载底包并校验 sha256 → 注入官方 microG 与上述改造并自签 → 发布独立 Release `ota-<日期>`（完整官方结构资产）→ 更新 `ota.json` → 自动清理最旧的 Release（仅保留最近 3 个）。
- 手机「设置 → 系统 → 更新」检查更新即可下载安装，无需 root 或清数据。

## 备注

- product 分区无需额外扩容：各版本官方完整 product 镜像本身有约 1.8GB+ 剩余空间，注入 microG 后空间仍充足。
- 本项目与 LineageOS / LineageOS for microG / microG / Google 官方无关。
- 构建脚本、签名密钥、素材与交接文档保存在私有仓库中，不在本公开仓库提供。
