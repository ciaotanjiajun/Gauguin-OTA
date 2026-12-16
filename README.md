# LineageOS 24.0 官方底包 + 官方 microG（gauguin）改造 OTA

小米 gauguin（Mi 10T Pro）的 **官方 LineageOS 24.0（gauguin）+ 官方上游 microG + 最初改造** 整包，无需 root，刷入后可用系统自带 Updater 直接 OTA。

> 底包是官方原生 LineageOS（不是 LineageOS for microG）；microG 组件直接来自 microG 官方 GitHub Release；不包含 MicroGPlus、Mindful 或 F-Droid。

## 下载

- 最新 Release：<https://github.com/ciaotanjiajun/gauguin-ota/releases/tag/ota-20261209>
- 当前整包：`lineage-24.0-20261209-official-microG-gauguin-mod-ota.zip`
  - 大小：1,941,031,927 字节
  - sha256：`9af2b636332df2c5fb9c495f7a7d3015a9ba0797236a0c9b463c5054aec09bdd`
- OTA 清单（手机 Updater 读取）：<https://raw.githubusercontent.com/ciaotanjiajun/gauguin-ota/main/ota.json>
- 历史版本：`ota-20261111`（LineageOS for microG 底包）仍保留可下载。

## 当前版本内容（20261209）

- **底包**：官方 LineageOS 24.0 20261209（`lineage-24.0-20261209-nightly-gauguin-signed.zip`，安全补丁 2026-12-01，SDK 37）
- **官方上游 microG**：
  - GmsCore 0.3.18.252432（`com.google.android.gms`）
  - FakeStore 0.3.18.40226（`com.android.vending`）
  - GsfProxy v0.1.0（`com.google.android.gsf`）
  - 配套的 privapp 权限、default-permissions、sysconfig XML

## 相对官方底包的改动

1. **应用替换（保留原版签名）**
   - 内置 **AppMarket**（`top.nkbe.appmarket`，授予 `INSTALL_PACKAGES` 支持静默安装）
   - 内置 **CatShare**（`moe.reimu.catshare`，互传工具，不是应用商店替代品）
   - 删除 AOSP 键盘 `LatinIME`，换成 **Gboard**（Google 官方原版 APK，放在 `product/app/Gboard`）
2. **自带 Updater OTA**
   - system 与 recovery ramdisk 的 `otacerts.zip` 均加入本项目的自签 OTA 证书
   - 整包用自签证书按 SignApk 格式重新签名
   - product `/etc/build.prop` 写入 `lineage.updater.uri` 指向本仓库 `ota.json`
3. **Gemini / Pixel 静态整合（无 root）**
   - 预装 Google App（Velvet 17.56.15.sa.arm64，Pixel Android 17 原版）与 Gemini（`com.google.android.apps.bard` 1.0.928324527）
   - 加入 NgaResources、NGA / Gemini / Pixel Experience feature XML、GSA / TTS overlay、Google TTS，以及 Hotword hidden API 白名单
   - system/product 写入 Pixel 10 Pro（blazer）静态伪装属性（`ro.product.*`、`ro.build.fingerprint`、`ro.opa.eligible_device=true` 等）
   - 补齐 Velvet 的 privapp 权限白名单
4. **语音唤醒**
   - 官方 LineageOS 底包本身已包含 `HotwordEnrollmentOKGoogleHEXAGON`、`HotwordEnrollmentXGoogleHEXAGON`、权限白名单以及 system_ext 的 `com.android.hotwordenrollment.common.util`，已原样保留
   - 需在 Google App 内授予麦克风权限并手动开启 Voice Match
5. **保持官方文件结构**
   - Release 资产提供 `boot.img`、`dtbo.img`、`super_empty.img`、`vbmeta.img`、`vbmeta_system.img`，以及改造版 `mod-recovery.img`、`mod-ota.zip` 和各自 `.sha256sum`
   - 无需 root，不清数据；首次从官方未改造系统切换需先刷 `mod-recovery.img`；从本项目的旧改造版（同一自签证书）可直接在「设置 → 系统 → 更新」里 OTA

## 备注

- product 分区无需额外扩容：官方完整 product 镜像为 2,550,063,104 字节，本身有约 1.86 GB 剩余空间。
- 本项目与 LineageOS / LineageOS for microG / microG / Google 官方无关。
- 构建脚本、签名密钥、素材与交接文档保存在私有仓库中，不在本公开仓库提供。
