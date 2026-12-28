# 互传 Huchuan | Gauguin-OTA 内置组件源码与资源

更新日期：2026-12-29

本目录归档 Gauguin LineageOS 24.0 内置「互传」Huchuan 的自有源码、品牌资源与宿主补丁。应用包名 `org.lineageos.huchuan`，系统内置 `priv-app/Huchuan/Huchuan.apk`，无桌面入口；融合谷歌互传 Bada 与互传联盟 CatShare，主界面与设置页为 Flutter 自研实现。

## 目录结构

- `ui/` Flutter 主界面与设置页源码、widget 测试与截图测试，基线 Flutter 3.50.2 · Dart 3.14.2
- `bada/` Android 宿主与协议源码，基于 `kyujin-cho/Bada` 上游 commit `8f92b7a`，含 `:catshare` 互传联盟模块
- `brand/` 图标母版、派生资源、预览图、生成脚本与验收脚本
- `patches/` 相对上游的宿主补丁快照：`huchuan-system.patch`、`catshare-system.patch`
- `Huchuan.apk.sha256` 当前已发布 APK 的 sha256
- `COPYING` GPL-3.0-or-later 许可证文本

## 当前状态

- 本目录是 2026-12-28 源码快照：包含品牌图标统一、文案清理、UI token 统一、官方库优先重构、页签按压高亮与水波纹修复。
- 当前 OTA 仓库内 `Huchuan.apk` 仍为 2026-12-28 09:40 构建的 `20261223`，sha256 `5e554cc23c367f86ad739506867603463700ab7a3a5fc4d39547e12b41b76ed3`；尚未包含 2026-12-28 10:00 后的 Bada 官方库重构与 23:42 的 Flutter 页签修复。
- 待办：完成 Bada Robolectric 测试、重建 Flutter Release AAR 与 `Huchuan.apk`，更新 `Huchuan.apk.sha256` 与 `patches/`，再重打 OTA 整包发布。真机复验前文档保持「待真机验证」。

## 许可

- Bada 宿主：GPL-3.0-or-later，许可见 `COPYING` 与 `bada/LICENSE`
- CatShare 协议层：MIT，版权归 `kmod-midori/CatShare` 作者所有
- Flutter 引擎与框架：BSD-3-Clause