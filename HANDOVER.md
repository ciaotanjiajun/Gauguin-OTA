# LineageOS 24.0 microG (gauguin) 改造 OTA 项目 · 交接文档

## 手机与系统
- 设备：Xiaomi gauguin（Redmi Note 9 Pro 5G / Mi 10T Lite，非 A/B，dynamic partitions）
- 基线：官方 LineageOS 24.0-20261111-microG-gauguin（Android 17，SDK 37，security patch 2026-11-01，build date utc 1794359477）
- 改造产物：`lineage-24.0-20261111-microG-gauguin-mod-ota.zip`（1,697,510,540B，sha256 319c6dd54aee3be3f96966a0ce837aebff68a2a8f87f67589b5110d99c699718）

## 改造内容（每次官方新包自动重复）
1. product：删除 F-Droid（/app/FDroid、/priv-app/FDroidPrivilegedExtension、/etc/permissions/privapp-permissions-org.fdroid.fdroid.privileged.xml）；
   放入 AppMarket（top.nkbe.appmarket 2.4.2，原签名，授 INSTALL_PACKAGES 实现静默安装）、CatShare（moe.reimu.catshare 1.6，原签名，授 LOCAL_MAC_ADDRESS 读 p2p0 MAC）、
   Gboard（com.google.android.inputmethod.latin 16.6.3，Google 原签名单 APK，删除 LatinIME）；在 /etc/build.prop 追加
   `lineage.updater.uri=https://raw.githubusercontent.com/ciaotanjiajun/gauguin-ota/main/ota.json`（文件 mode 0100600）。
2. system：`/etc/security/otacerts.zip` 追加自签 OTA 公钥 `mods.x509.pem`（保留原 lineage.x509.pem、releasekey.x509.pem）。
3. recovery：ramdisk 内 `/system/etc/security/otacerts.zip` 同样追加 `mods.x509.pem`（boot header v2，LZ4 legacy，cpio 重写，更新 ramdisk_size 与 recovery_dtbo_offset）。
4. 整包用自签 RSA-2048 sha256WithRSA 证书按 SignApk `-w` 格式重签（PKCS#7 放 zip comment），内置 `verify_ota_zip()` 自检。

## 关键仓库与 URL
- 公开仓库：https://github.com/ciaotanjiajun/gauguin-ota
- OTA 清单（手机 Updater 读取）：https://raw.githubusercontent.com/ciaotanjiajun/gauguin-ota/main/ota.json
- Release：https://github.com/ciaotanjiajun/gauguin-ota/releases/tag/ota-20261111
- 官方源目录（脚本每天检测）：https://download.lineage.microg.org/gauguin/

## 云主机（env_id=vm）文件
- 项目目录：`/home/user/Doubao/chats/38460859258177026/ota-builder/`
- 入口脚本：`ota_builder.py`（`--check` / `--force` / `--source-zip` / `--no-upload` / `--threads` / `--quality`）
- 状态：`state.json`（version/build/sha256/pushed/release_url）
- 素材：`assets/{AppMarket.apk,CatShare.apk,Gboard.apk,privapp-permissions-*.xml}`、`assets/ota/ota.x509.pem`
- 签名私钥：`assets/ota/ota.key`（**绝不放进公开仓库**；仅备份到私有仓库 `gauguin-ota-secrets`）
- GitHub 凭据：`.github_token`（fine-grained PAT，Contents 读写，权限 0600；不放进仓库）
- 原始官方包：`/home/user/Doubao/chats/38460859258177026/rom/lineage-orig.zip`
- 产物：`out/20261111/`（mod-ota.zip、recovery.img、product.img、system.img、ota.json、flash_recovery.bat、首次刷入说明.md、sha256sums.txt）

## 手机首次刷入（只需一次）
1. fastboot：`fastboot flash recovery lineage-24.0-20261111-microG-gauguin-mod-recovery.img`（sha256 `1320b6f8…6b1a`；不是官方 recovery.img）
2. 进 Recovery（顶部应显示 24.0，不是 23.2）→ Apply update → Apply from ADB
3. `adb sideload lineage-24.0-20261111-microG-gauguin-mod-ota.zip`（不应再出现签名失败提示；若出现说明没刷上 mod-recovery）
4. Reboot system now，不要 Wipe data。

## 以后自动更新
- 定时任务「LineageOS 更新检查与自动构建」，每天 00:00（Asia/Urumqi），在云主机执行：
  `cd /home/user/Doubao/chats/38460859258177026/ota-builder && python3 ota_builder.py`
- 检测到官方新 24.0 包 → 自动改造 + 自签 + 上传 Release + 更新 ota.json；手机「设置 → 系统 → 更新」收到推送。
- 若只有云主机脚本丢失：从本仓库/Release 恢复 ota_builder.py、README.md、assets、ota 公钥；私钥从私有仓库 `gauguin-ota-secrets` 取回后放回 `assets/ota/ota.key`，并放好 `.github_token`。
- 改 GitHub 仓库名或分支：必须同步改 `ota_builder.py` 顶部常量并 `--force` 重建、重新 sideload（URI 写死在 product build.prop）。

## 校验值
- mod-ota.zip sha256 `319c6dd54aee3be3f96966a0ce837aebff68a2a8f87f67589b5110d99c699718`
- mod-recovery.img sha256 `1320b6f8a134a2648f3bf281834b169d9ff2927a398ff18002ef2fdbb8f36b1a`
- system.img sha256 `237af050559fda29f1de0bea8858b21cb9a5b2f3395724a984dd4732a7a2e68c`
- product.img sha256 `93b906fcb153f7bae425e6d9e1f21ae9e4d09346cc340d2d3bf23aadabadd597`
