# 互传 Huchuan | Gauguin-OTA 内置组件源码与资源

更新日期：2026-12-30

本目录归档 Gauguin LineageOS 24.0 内置「互传」Huchuan 的自有源码、品牌资源与宿主补丁。应用包名 `org.lineageos.huchuan`，系统内置 `priv-app/Huchuan/Huchuan.apk`，无桌面入口；融合谷歌互传 Bada 与互传联盟 CatShare，主界面与设置页为 Flutter 自研实现。

## 目录结构

- `ui/` Flutter 主界面与设置页源码、widget 测试与截图测试，基线 Flutter 3.50.2 · Dart 3.14.2
- `bada/` Android 宿主与协议源码，基于 `kyujin-cho/Bada` 上游 commit `8f92b7a`，含 `:catshare` 互传联盟模块
- `brand/` 图标母版、派生资源、预览图、生成脚本与验收脚本
- `patches/` 相对上游的宿主补丁快照：`huchuan-system.patch`、`catshare-system.patch`
- `Huchuan.apk.sha256` 当前已发布 APK 的 sha256
- `COPYING` GPL-3.0-or-later 许可证文本

## 当前状态

- 本目录是 2026-12-30 源码快照：包含品牌图标改为广播图形、应用内顶栏只保留文字标题、启动时自动检测并申请附近设备权限、蓝牙与 Wi-Fi 状态提示，以及官方库优先重构与页签反馈修复。
- 第三版 `20261229.2` 修复接收开关等待原生返回时的拇指延迟：点击后先本地即时切换，原生失败再回滚；顶部设备卡片关闭态改用中性容器色；展开接收区外层固定全宽，只保留从上向下的高度动画，避免横向生长。
- 第四版 `20261229.3` 调整顶部状态卡片：浅、深色模式均使用深底品牌卡，协议标签改为半透明浅色胶囊；右侧广播图标开启态使用主色容器，关闭态使用中性容器。
- 第五版 `20261230.1` 继续收紧接收开关关闭时的卡顿：点击后先在本帧本地切换开关与顶部卡片，原生状态切换延后到下一帧下发；宿主侧把服务停止与共享偏好写入放到后台线程，状态读回后再回到主线程回复，避免主线程短暂阻塞导致收起动画起手一顿。
- 当前测试 `Huchuan.apk` 为 2026-12-30 构建的 arm64-v8a `20261230.1`，sha256 `feb95fed15fe9c74363a84ffa335b68a49ddcf374166e78ef45130e2e7636682`；已写入 `Huchuan.apk.sha256`。
- 待办：真机安装验证开关即时跟随、接收区展开方向、权限申请、蓝牙与 Wi-Fi 跳转、新图标、顶栏布局与顶部状态卡片视觉，再更新宿主 `patches/` 与 OTA 整包。真机复验前文档保持「待真机验证」。

## 许可

- Bada 宿主：GPL-3.0-or-later，许可见 `COPYING` 与 `bada/LICENSE`
- CatShare 协议层：MIT，版权归 `kmod-midori/CatShare` 作者所有
- Flutter 引擎与框架：BSD-3-Clause