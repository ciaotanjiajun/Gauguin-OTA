# LineageOS 24.0 microG (gauguin) 改造 OTA

小米 gauguin（Mi 10T Pro）的 **LineageOS 24.0 for microG** 改造版 OTA 整包，保留官方 microG 基底，并加入常用替换应用与 Gemini / Pixel 静态整合。无需 root，刷入后可使用系统自带 Updater 直接 OTA。

## 下载

- 最新 Release：<https://github.com/ciaotanjiajun/gauguin-ota/releases/tag/ota-20261111>
- 当前整包：`lineage-24.0-20261111-microG-gauguin-mod-ota.zip`
  - 大小：1,891,283,022 字节
  - sha256：`202501828dc567be7d7723a53eb907ac2707949ba05fb93682d9658baea276cc`
- OTA 清单（手机 Updater 读取）：<https://raw.githubusercontent.com/ciaotanjiajun/gauguin-ota/main/ota.json>

## 相对官方包的改动

1. **应用替换与新增（保留原版签名）**
   - 删除 `product` 里的 F-Droid 与 `FDroidPrivilegedExtension`，替换为 **AppMarket**（`top.nkbe.appmarket`，授予 `INSTALL_PACKAGES` 支持静默安装）
   - 新增 **CatShare**（`moe.reimu.catshare`）：互传工具（局域网/设备间传文件），授予读取 `p2p0` MAC 权限；它不是应用商店，与替换 F-Droid 无关
   - 删除 AOSP 键盘 `LatinIME`，换成 **Gboard**（Google 官方原版 APK，放在 `product/app/Gboard`）
2. **自带 Updater OTA**
   - system 与 recovery ramdisk 的 `otacerts.zip` 均加入本项目的自签 OTA 证书
   - 整包用自签证书按 SignApk 格式重新签名
   - product `/etc/build.prop` 写入 `lineage.updater.uri` 指向本仓库 `ota.json`
3. **Gemini / Pixel 静态整合（无 root）**
   - 预装 Google App（Velvet 17.56.15.sa.arm64，Pixel Android 17 原版）与 Gemini（`com.google.android.apps.bard` 1.0.928324527）
   - 加入 NgaResources、NGA / Gemini / Pixel Experience feature XML、GSA / TTS overlay、Google TTS，以及 Hotword hidden API 白名单
   - system/product 写入 Pixel 10 Pro（blazer）静态伪装属性（`ro.product.*`、`ro.build.fingerprint`、`ro.opa.eligible_device=true` 等）
   - 补齐 Velvet 的 privapp 权限白名单；product 分区扩容 900 MiB 至 1,769,910,272 字节，并同步 OTA 动态分区操作表
   - 说明：这是静态整合方案，不需要 root，也不安装 Pixelify-Next / Magisk 模块；语音唤醒需在 Google App 内授予麦克风并开启 Voice Match
4. **保持官方文件结构**
   - Release 资产按官方命名提供 `boot.img`、`dtbo.img`、`super_empty.img`、`vbmeta.img`，以及改造版 `mod-recovery.img`、`mod-ota.zip` 和各自 `.sha256sum`
   - 无需 root，不清数据；首次从官方系统切换需先刷 `mod-recovery.img`，之后可直接在手机「设置 → 系统 → 更新」里 OTA

## 自动构建

定时任务每天检查 <https://download.lineage.microg.org/gauguin/> 的 24.0 新构建：下载官方包 → 自动套用上述改造并自签 → 上传本仓库 Release → 更新 `ota.json`。构建脚本、签名密钥、素材与交接文档保存在私有仓库中，不在本公开仓库提供。

## 备注

- microG 环境下的 Gemini 由上述静态整合提供，已实测可正常使用；不同 Google 应用版本的兼容性可能随上游更新变化。
- 本项目与 LineageOS / LineageOS for microG / Google 官方无关。
