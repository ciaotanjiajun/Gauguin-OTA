# LineageOS 24.0 系统包 | Gauguin-OTA

小米 gauguin「Redmi Note 9 Pro 5G | Mi 10i 5G」的 LineageOS 24.0 系统包。

**20261216 已实测**「基础改造与 OTA 流程」：系统内更新「Updater」OTA 安装正常，ViPER4Android 驱动识别正常「已替换原版 AudioFX」。**20261223 最新修订待真机复验**：互传 `20261220.07` 删除主界面全部说明小字与页脚「仅保留标题、设备名、状态行、协议标签、发送两卡、接收、可见性「始终可见 \| 10 分钟」与更多设置两开关及权限提示」；原生通知小图标修复 2026-12-24 三次返工「`skipGlyph` 收紧为仅普通 `TYPE_BITMAP` / `TYPE_RESOURCE` 且非 `AdaptiveIconDrawable` 包装图标；`AdaptiveIconDrawable` 透明底单色前景直接输出前景位图 `path=adaptiveGlyph`；日志增加 `drawable` 类型」。无需 root，刷入后可直接使用系统自带更新 OTA。最新修订已移除 Pixel 10 Pro 机型/指纹伪装、把原生音乐应用 Twelve 换成了自研 Flutter 播放器「最新稳定版 2026.12.19」、把互传改为系统内置组件、**移除内置 Gemini「改由用户作为普通应用自行安装，只内置 Google App」**，并加入 Google App 默认助手 overlay 与录音/通知权限预授。**系统内置「互传」把互传联盟「CatShare」与谷歌互传「Quick Share | Bada」两套协议源码融合为唯一系统组件** `/priv-app/Huchuan/Huchuan.apk`，主界面与设置页改为本项目用 Flutter 自研实现，采用 Material 3 + 系统 Monet 壁纸动态取色「Android 12+ 读取系统动态调色板，无渐变扁平品牌图标」，参考小米 | OPPO | vivo | 三星互传提供可见性时长、保持屏幕常亮、传输详情等设置项「设备名称只在主界面展示系统名称，不再提供不可改的只读设置行」，并按 LineageOS 内置应用方式加入电池优化白名单与完整运行时权限预授；系统分享面板只保留一个「通过互传发送」入口，附近设备列表自动识别并合并两套协议、同名设备优先谷歌互传；唯一 QS 磁贴「互传」一个开关同时启停两套接收端；彻底移除无意义的应用内「检查更新」「系统自签 priv-app 随 OTA 更新，签名不同也无法自更新」，互传与自研音乐统一使用同一把发布自签密钥「`CN=Rinagi`，APK v2 签名」，界面中不再出现 Quick Share | Bada 名称，应用内部包名也改为 `org.lineageos.huchuan`「不再保留旧的 `dev.bluehouse.bada`」；新增**原生内置第三方通知小图标修复**「移植 Notification Icon Fix 算法到 system_server 的 `services.jar`，不内置 root | LSPosed | Xposed」；系统显示的构建日期保持 LineageOS 原包日期「2026-12-23」。历史版本 20261216、20261209 也已按同一最新流程重建并更新 Release「未单独实测」。

## 当前版本「20261223」

- **底包**：官方 LineageOS 24.0 `20261223`「`lineage-24.0-20261223-nightly-gauguin-signed.zip`，官方 sha256 `818324d692e1c7e37d837de611889ea83913e538c2907eaf8dda7108c3317e57`，security patch 2026-12-01，SDK 37」
- **官方上游 microG**：GmsCore 0.3.18.252432（`com.google.android.gms`）、FakeStore 0.3.18.40226（`com.android.vending`）、GsfProxy v0.1.0（`com.google.android.gsf`），以及对应 privapp 权限、default-permissions、sysconfig XML
- **当前整包**：`lineage-24.0-20261223-nightly-gauguin-signed.zip`
  - 大小：`1945607088` 字节
  - sha256：`b70dbac3d32318821d7a18a5fd41d90ad943a7273073f51a555c5766bd719d05`
- **同版本修订说明**：20261223 官方底包未变；本项目在 2026-12-24 按返工单重建并更新同一 `ota-20261223` Release（内部时间戳/`ota.json datetime=1798070016`）：通知小图标修复三次返工 R10–R12 + 互传 `20261220.07` 删除主界面全部说明小字与页脚，同时保留 2026-12-22 二次返工 `skipGlyph`、2026-12-21 通知处理链与互传 `20261220.05` / `20261220.06` 修复：
  - 内置 **「互传」统一系统组件「互传联盟 + 谷歌互传源码融合，Flutter 自研界面」**：
    - 仅一个系统组件：`org.lineageos.huchuan`「`/priv-app/Huchuan/Huchuan.apk`，约 31 MB，版本 `20261220.07` | versionCode `2026122007`，统一自签证书 `CN=Rinagi`「与自研音乐共用同一把发布密钥」，Bada `fdroid` 变体协议与系统服务 + 内嵌 CatShare 协议库 `:catshare` + Flutter 3.50.2 自研 UI AAR，仅 android-arm64，无桌面图标」，**不再有独立 CatShare APK 与桥接 Activity，也不再包含 Quick Share | Bada 旧界面与网页设置页**
    - **Flutter 自研主界面与设置**「长按 QS 磁贴「互传」或点击接收通知进入」：`20261220.07` 删除主界面全部说明小字与页脚「顶栏副标题「系统内置 · 统一收发」、主机卡说明、发送两卡副标题、接收副标题、可见性说明行「谁可以向我发送」与「省电模式 / 持续可见」及提示行、更多设置两行副标题、页脚版本与兼容说明全部删除」，只保留标题「互传」、系统设备名（如 Redmi Note 9 Pro）、状态行「接收已关闭 / 接收中 · 剩余 mm:ss / 接收中 · 附近可见」、协议标签「互传联盟」「谷歌互传」、发送两卡「发送文件」「发送文件夹」、接收开关「接收文件」、可见性分段按钮「始终可见 | 10 分钟」、更多设置两开关「传输时保持屏幕常亮」「显示传输详情」以及权限缺失横幅与「去授权」；「10 分钟倒计时到点自动关闭接收并停止两套接收端」；修复 Material 3 + Monet 动态取色把 Android 调色板档位 0..1000 当作 Material tone 使用的方向错误「此前 onSurface/surface 对比度仅 1.24:1、整页发白；修复后 16.33:1、onPrimary/primary 6.49:1」
    - **一个发送出口**：系统分享面板只出现一个「通过互传发送」「`SendActivity`」；附近设备列表由谷歌互传发现与互传联盟 BLE 扫描合并去重，同名设备优先走谷歌互传，仅互传联盟可达的设备自动走内嵌 CatShare 协议
    - **一个接收入口**：唯一的 QS 磁贴 **「互传」** 同时启停谷歌互传接收服务与互传联盟 GATT 广告接收端；常驻接收通知只保留统一的一条，收到任意协议传输都自动进入对应确认/接收流程，用户无需选择协议
    - **可见性持久化**：接收开关与「始终可见 | 10 分钟」模式写入独立 `SharedPreferences`，重启后自动恢复；10 分钟窗口到期自动关闭总开关并停止 `ReceiverForegroundService` 与 `GattServerService`，修复旧版仅内存保存导致重启后可见状态丢失的问题
    - **权限与系统集成**：设备名称只读取系统「设备名称」「应用内不再提供自定义覆盖」，在系统设置修改后返回互传即刷新并重建接收广播名称；保存位置固定为系统公共 Download 目录「两套协议统一直接写入 Download」；`default-permissions-huchuan.xml` 预授蓝牙 | 附近 Wi-Fi | 通知 | 位置 | 通讯录 | 电话状态与完整文件媒体读取权限，`huchuan-allowlist.xml` 按 LineageOS 短信/时钟/日历同款加入 `/etc/sysconfig/` 电池优化白名单，`privapp-permissions-huchuan.xml` 授予 `LOCAL_MAC_ADDRESS`；不再需要在界面里单独设置电池优化或权限
    - **彻底更换内部包名**：applicationId | namespace | Kotlin 源码包路径 | 权限白名单统一改为 `org.lineageos.huchuan`「`priv-app/Huchuan` 路径不变」，原先的 `dev.bluehouse.bada` 在 APK 与权限 XML 中不再存在；Manifest 中 Bada 命名的 HCE 服务类同步改为 `HuchuanNdefApduService` | `HuchuanTapHceService`，内部 SharedPreferences 键统一改为 `huchuan.*`
    - **统一品牌标识与通知**：Flutter UI LOGO、桌面/应用图标「Android 13+ 支持单色主题图标，Android 12+ 背景随壁纸动态取色」、QS 磁贴图标与所有通知小图标统一为同一个「互传」双箭头标志；接收/确认/进度通知不再使用系统下载箭头图标，通知渠道名本地化为中文
    - **移除应用内更新**：删除 `CheckForUpdatesActivity`、更新检查/下载/通知代码与 WorkManager 依赖；系统组件随 OTA 一起升级，界面不再出现「检查更新」与版本页脚
    - 验证状态：`20261220.07` 通过 5 项 Flutter widget 测试「360×800 无溢出 + 深色/浅色与三种接收状态 + 全部已删文案 `findsNothing` 断言；保留「互传」「接收已关闭」「接收文件」「更多设置」「始终可见」「10 分钟」断言」、AAR 重建、`build_huchuan_system_apk.sh` BUILD SUCCESSFUL；APK 30,742,564 字节、sha256 `60713cba4f2d278f9d91ae74de048b518f1c856c39a792fa2782f695581fd400`、APK v2 验签 `CN=Rinagi` / `937e7ba4…`，APK 内 16 条已删文案（UTF-16LE / UTF-8）全部不存在；真机复验待补深色/浅色主界面截图（无任何说明小字与页脚、发白不复发、开关/选择/发送入口功能不回退）
  - **原生内置通知小图标修复「无 root | LSPosed | Xposed，2026-12-24 三次返工版待真机复验」**：在 `ota_builder.py` 构建时从官方底包解出 `/system/framework/services.jar`，将 Notification Icon Fix 的第三方通知小图标处理算法原生注入 `NotificationManagerService` 的通知入队流程「`classes2.dex` 内新增 `org.lineageos.notifyiconfix.NotifyIconFix`」：`2026-12-24` 三次返工收紧 `skipGlyph` 放行条件——只有原始 Icon 本身能在状态栏正常显示时才允许原样放行：`icon.getType()` 必须为 `TYPE_BITMAP` 或普通 `TYPE_RESOURCE`，`loadDrawable` 返回的 Drawable 不得为 `AdaptiveIconDrawable`（含子类 / `DrawableWrapper` / `LayerDrawable` 包装），且仍满足「四角透明 + 不透明 bbox 面积 / 画布 <75% + 不透明像素中位色 Lab 距离 <20 占比 ≥95%」；对 `AdaptiveIconDrawable` 且前景为透明底单色字形的图标不再放弃处理，提取前景位图后直接返回 `Icon.createWithBitmap(foreground)`「`cropOpaque + scaleDown ≤96`，`path=adaptiveGlyph`，不再套 `clearOutsideCircle` 圆遮罩」；彩色不透明整底图标「蓝底黄风车等」继续走原处理链「无灰度/彩色入口门禁 → 内切圆透明底采样与覆盖度 → 背景/前景分离 → Otsu 二值化 → 转灰度 → 透明边裁剪 → 写回 `smallIcon` 与 `notification.color`」；每包首次处理输出 `NotifyIconFix: pkg=… type=… path=… drawable=…` logcat 日志；离线 Java 回归 155 项断言全部通过（ROM 内 `ic_sms_light` / `ic_sms_multi_light` 五档共 10 项仍 `skipGlyph` 且原 Icon 对象/像素零改动，透明底彩色字形仍 `skipGlyph`，风车 48/256px 仍 `processed` 字形非实心块，`AdaptiveIconDrawable` 前景字形 48/96/144px 全部 `adaptiveGlyph` 输出非空透明字形位图，`DrawableWrapper` / `LayerDrawable` 包装的 adaptive 也能识别）；全部逻辑 try/catch 异常隔离，不修改 SystemUI.apk；替换后同步删除 `/system/framework/oat/arm64/services.{odex,vdex,art}` 旧编译缓存
  - **不内置 Gemini APK**：只内置 Google App「Velvet」及其 NGA/Pixel 支持文件；Gemini 改为用户软件，用户可自行安装 `com.google.android.apps.bard`
  - 新增 Google App 开机热词修复：product `/etc/default-permissions/default-permissions-google.xml` 预授 `RECORD_AUDIO` | `POST_NOTIFICATIONS`，`/overlay/AssistantFrameworkOverlay.apk` 将 `config_defaultAssistant` 设为 `com.google.android.googlequicksearchbox`「用于修复重启后需手动打开 Gemini 才能语音唤醒；该修复待实测」
  - 沿用上一条同版本修订：音乐播放器替换为 GitHub 稳定 Release `v2026.12.19` 正式签名 arm64 APK「`com.rinagi.music`，未使用预发布版本」；系统「关于手机」显示的构建日期保持 LineageOS 原包日期 `Wed Dec 23 01:50:05 UTC 2026`，内部 `ro.build.date.utc` 与 `ota.json` 时间戳递增以支持同版本修订 OTA 检测
  - 保留最近 3 个 Release：`ota-20261223`、`ota-20261216`、`ota-20261209`；根目录 `ota.json` 指向最新的 `20261223`。

## 相对官方 LineageOS 24.0 做的改动

1. **应用与系统组件**
   - 内置 **[AppMarket](https://github.com/HSSkyBoy/AppMarket)**「`top.nkbe.appmarket`，官方 v2.4.2 原签名 APK，保留静默安装权限」：开源多源应用商店，基于 Kotlin Multiplatform + COUI「ColorOS 17 设计风格」，聚合小米 | vivo | OPPO | 华为 | 荣耀 | 三星 | TapTap | 豌豆荚 | 7723 | F-Droid | 应用宝 | Google Play | 酷安等 13 个应用源；支持多源搜索、更新检查、历史版本、增量更新、Shizuku | Root 静默安装、安装器自动回退与来源归因伪装；作为 `priv-app` 授予 `INSTALL_PACKAGES` 特权白名单后免 root 即可静默安装
   - **系统内置「互传」「互传联盟 + 谷歌互传源码融合，Flutter 自研界面与设置」**：单一应用 `org.lineageos.huchuan`「`/priv-app/Huchuan/Huchuan.apk`，约 31 MB，版本 `20261220.07` | versionCode `2026122007`，统一自签证书 `CN=Rinagi`「与自研音乐共用同一把发布密钥」」，应用名与 QS 磁贴名统一为 **「互传」**，无桌面图标/Launcher 入口，通过系统分享面板、QS 磁贴、接收通知/确认弹窗以及 QS 磁贴长按打开的主界面出现；APK 内部源码工程名、输出文件名与资源均已改为 `Huchuan` | 互传，用户可见界面不再出现 Quick Share 或 Bada
     - **自研 Flutter 界面**：主界面与设置页使用 Flutter 3.50.2「Dart 3.14.2」Material 3 从零实现，经 `HuchuanBridge`「MethodChannel `dev.bluehouse.huchuan/native`」调用原生能力；Flutter Activity 启动与返回前台时刷新接收端状态，发送文件/文件夹通过原生选择结果回传后刷新 UI；主界面提供接收总开关、始终可见 | 10 分钟倒计时、发送文件/发送文件夹、系统设备名称展示、传输时保持屏幕常亮、显示传输详情「更多设置只保留后两个开关，不再显示不可改的只读项」；`20261220.07` 删除主界面全部说明小字与页脚，顶栏仅保留「互传」、系统设备名与状态行；使用 Material 3 + 系统 Monet 动态取色且无渐变「已修正 Android 调色板 0..1000 档位到 Material tone 的换算方向，浅色/深色主题对比度达标」，LOGO/桌面图标/磁贴/通知图标统一
     - **统一宿主与协议**：以 [kyujin-cho/Bada](https://github.com/kyujin-cho/Bada)「GPL-3.0-or-later，上游 commit `8f92b7a`」的协议与系统服务代码作为 `:app` 宿主，将 [kmod-midori/CatShare](https://github.com/kmod-midori/CatShare)「MIT，上游 commit `034a52b`」的协议层源码「models/services/utils/exceptions/BleSecurity」并入 `:catshare` Android library 模块；不使用 CatShare 的 Compose UI、Launcher、独立磁贴与桥接 Activity，也不再使用 Bada 原主界面/设置 Fragment 与应用内更新代码；两套协议在同进程运行
     - **一个发送出口**：系统分享面板只注册 `org.lineageos.huchuan.send.SendActivity` 的 `ACTION_SEND` | `ACTION_SEND_MULTIPLE`「标签「通过互传发送」/「Share via 互传」」；发送界面同时运行谷歌互传发现与互传联盟 BLE 扫描「`CatSharePeerScanner`」，合并渲染到同一个附近设备列表，按设备名称去重「同名优先保留谷歌互传行，仅互传联盟可达的设备自动走内嵌 CatShare 协议发送」
     - **一个接收入口**：唯一 QS 磁贴 `UnifiedChuanTileService`「标签「互传」」一次点击同时启停 Bada `ReceiverForegroundService` 与 CatShare `GattServerService`；Bada 接收服务进入前台后通过进程内回调自动拉起/停止 CatShare 接收端，避免 Android 12+ 后台服务限制；去掉 CatShare 独立常驻通知，只保留统一的一条「互传已开启」通知
     - **统一通知与协议栈**：谷歌互传协议「mDNS + BLE + Wi-Fi LAN/Wi-Fi Direct、PIN 确认、NFC 碰一碰」由 Bada 实现；互传联盟协议「BLE GATT 广告/连接 + Wi-Fi Direct + HTTPS/WSS 传输」由内嵌 CatShare 协议栈实现；接收端同时保持两套协议在线，收到任意协议的传输都直接进入对应的确认/接收流程，用户无需选择协议
     - **权限预授与省电白名单**：`default-permissions-huchuan.xml` 首次开机预授 `org.lineageos.huchuan` 的蓝牙 | 附近 Wi-Fi | 通知 | 位置 | 联系人 | 电话状态以及完整文件媒体读取权限「图片、视频、音频、旧版存储」；`huchuan-allowlist.xml` 写入 `/etc/sysconfig/`，与 LineageOS 短信、时钟、日历一致预加入电池优化白名单；`privapp-permissions-huchuan.xml` 为 priv-app 授予 `LOCAL_MAC_ADDRESS`「互传联盟读取本机 P2P MAC；两套源码同进程合并后无需旧 CatShare 独立包与 `CONTROL_RECEIVER` 桥接权限」；界面上不再要求用户手动设置电池优化或权限
     - **无应用内检查更新**：删除 Bada 原 GitHub/F-Droid 更新检查、下载、安装与通知组件及 WorkManager 依赖；该组件为系统自签 priv-app，随系统 OTA 整体更新，界面不再显示版本号或兼容说明页脚
   - **Gboard** 替换 AOSP LatinIME「`product/app/Gboard`」
   - **自研音乐播放器**「`com.rinagi.music`，Flutter + Rust，arm64，`extractNativeLibs=false`，2026.12.19 最新稳定版正式签名，来源 [v2026.12.19](https://github.com/ciaotanjiajun/Music/releases/tag/v2026.12.19)」预装为 `product/app/Music/Music.apk`，删除官方 `product/app/Twelve`「`org.lineageos.twelve`」
   - **ViPER4Android 2.1.2**「`com.llsl.viper4android`，来自 `likelikeslike/ViPER4Android`」作为 `product/priv-app` 预装，并配置 `MODIFY_AUDIO_ROUTING` 特权白名单，免 root 使用
   - **删除 system_ext 原版 AudioFX** 及 `/etc/permissions/AudioFX.xml`，由 ViPER4Android 取代
   - 保留官方底包自带的 HotwordEnrollment 两个 APK、权限 XML 及 system_ext common util
2. **ViPER4Android Legacy 驱动「免 root | 免开发者选项」**
   - 驱动来自 `likelikeslike/ViPERFX_RE` v2.1.2「Legacy，非 AIDL」，32/64 位 `libv4a_re.so` 写入 `/vendor/lib*/soundfx/`，SELinux 标签 `u:object_r:vendor_file:s0`
   - vendor `/etc/audio_effects.xml` 注入 `v4a_re` 库与 `v4a_standard_re` 效果「UUID `90380da3-8536-4744-a6a3-5731970e640f`」
   - 驱动放在 vendor 分区，供 vendor 进程中的 audio effect HAL「`libeffects.so`」直接加载；不依赖 root、Magisk 或开发者选项
3. **microG**
   - 直接使用官方上游 microG Release 组件，写入 product 并配置权限/sysconfig「不修改框架 APK」
4. **多用户解锁「对齐 Pixel」**
   - product `/etc/build.prop` 写入 `fw.max_users=4`、`fw.show_multiuserui=true`
   - 最多 4 个可切换用户「机主 + 3 个附加用户」，访客模式随多用户自动启用
5. **克隆应用「AOSP App Cloning」**
   - 原生 AOSP 功能，内置两个 RRO overlay 开启设置页与可克隆应用白名单：
     - `CloneSettingsOverlay.apk`
     - `CloneFrameworkOverlay.apk`
   - 与普通多用户独立，无需 GMS | root
6. **Google App | Pixel 静态整合「不内置 Gemini」**
   - 只内置 Google App「Velvet 17.56.15.sa.arm64」、NgaResources、NGA | Pixel feature XML、Google TTS、GSA | TTS overlay、Hotword hidden API 白名单、Velvet privapp 权限白名单
   - **不内置 Gemini APK**：不再注入 `/priv-app/GeminiShell_305/GeminiShell_305.apk`；Gemini「`com.google.android.apps.bard`」作为普通用户软件由用户自行安装「AppMarket | Google Play | 自行提供 APK」
   - **Google App 开机热词修复**：新增 `default-permissions-google.xml` 预授 Google App `RECORD_AUDIO`、`POST_NOTIFICATIONS`；新增 `AssistantFrameworkOverlay.apk`「product `/overlay`，target `android`」将 `config_defaultAssistant` 设为 `com.google.android.googlequicksearchbox`，让系统开机自动绑定 Google App 的 `GsaVoiceInteractionService`，不再依赖打开 Gemini 来拉起热词服务「待实测」
   - 保留 `ro.opa.eligible_device=true` 与 Hotword 语音唤醒支持；不伪装 Pixel 机型、设备名或 `ro.build.fingerprint`，避免 GCam 类相机误走 Pixel 10 Pro 拍照管线
7. **自签 OTA 与 Updater**
   - system 与 recovery 的 `otacerts.zip` 内嵌本项目自签 OTA 证书；整包按 SignApk 格式自签
   - 互传与自研音乐统一使用同一把发布自签密钥「`CN=Rinagi`，APK v2 签名」
   - product `/etc/build.prop` 写入 `lineage.updater.uri`，指向本仓库 `ota.json`
   - **整包内置改造版 recovery**：包根目录 `recovery.img` 与 vendor `/etc/recovery.img` 均为改造版并补齐 AVB footer「修复点击安装后黑屏进 fastboot」，同步 `/vendor/bin/install-recovery.sh` 的 recovery 分区 SHA1；即使开启「更新恢复模式」也不会刷回官方 Recovery

8. **通知小图标修复「原生内置，无 root | LSPosed | Xposed」**
   - 移植 [howard20181/NotificationIconFix](https://github.com/Xposed-Modules-Repo/io.github.howard20181.notificationiconfix) 的第三方通知小图标处理算法为 `org.lineageos.notifyiconfix.NotifyIconFix`，原生注入 `/system/framework/services.jar` 的 `NotificationManagerService.enqueueNotificationInternal` 入口「只改 `classes2.dex`，其余 dex 与 jar 条目保持不变；钩子传 `pkg`（p1，非 `opPkg` p2）」
   - 处理全部非 `android` 包第三方通知小图标「不再按灰度/彩色过滤」：内切圆透明底采样、背景/前景分离、圆形/圆角整底内环主色背景提取、Otsu 二值化、前景转灰度并在受控条件「非透明底、非整盘覆盖、Otsu 双峰且少数侧 3%–30%、非大色块」下执行少数像素清理、透明边裁剪；低分辨率「少于 2304 像素²」或检测到横幅/角标时回退应用图标「优先 Android 13+ 单色图标层」，并按提取的主题色补全 `notification.color`
   - 2026-12-24 三次返工修复（R10–R12）：`skipGlyph` 仅允许 `icon.getType()` 为 `TYPE_BITMAP` 或普通 `TYPE_RESOURCE` 且 `loadDrawable` 不是 `AdaptiveIconDrawable`（含子类 / `DrawableWrapper` / `LayerDrawable` 包装）的图标，并保留四角透明 + bbox<75% + 中位色 Lab<20 占比≥95% 三条；`AdaptiveIconDrawable` 且前景为透明底单色字形时直接输出前景位图 Icon（`cropOpaque + scaleDown ≤96`，`path=adaptiveGlyph`，不套圆遮罩）；日志增加 `type=… path=… drawable=…`；离线回归 155 项断言 0 失败（AdaptiveIconDrawable 前景 48/96/144px 全 `adaptiveGlyph`、短信 10 张仍 `skipGlyph` 零改动、风车 48/256px 仍 `processed`、透明底彩色字形仍 `skipGlyph`）；真机复验待补 Turrit 与天气图标同时显示、短信恢复原始气泡+三行字、风车仍为风车字形、静音区按系统原生显示、`logcat -s NotifyIconFix` 同时见 `skipGlyph` / `adaptiveGlyph` / `processed` 及状态栏截图
   - 2026-12-22 二次返工修复：在 `symmetricCrop` / 内切圆遮罩之前增加「已是合规字形」放行判定——`isTransparentCorner` 同源四点透明 + 不透明 bbox 面积 / 画布 <75% + 不透明像素中位色 Lab 距离 <20 的占比 ≥95%，三条同时满足即原样放行 `path=skipGlyph`，不替换 `smallIcon`、不改 `notification.color`、不写 `miui.isGrayscaleIcon` / `DONE_KEY`；已修复 AOSP 短信 `ic_sms_light` 被裁掉四角与气泡尾巴的问题；彩色蓝底黄风车不满足条件，继续走处理链
   - 2026-12-21 返工修复：`isTransparentBackground()` 不再用外接矩形四边「圆形图标只有切点不透明」而改内切圆外环 16 点 + 内环 8 点 + 圆心采样并检查内切圆不透明覆盖 <80%；稀疏边框不再误判 `uniformBorder`；`minorityClear` 增加 Otsu 双峰 η≥0.60、少数侧占比、边界环与 32×32 连通块守卫，透明底分支和整盘覆盖 >70% 内切圆时直接跳过；每包首次处理输出 `NotifyIconFix: pkg=… type=… path=…` 日志方便 `logcat -s NotifyIconFix` 取证；真机复验待补风车 App 与至少 2 个第三方通知的修复前后状态栏对比截图
   - 已处理通知在 extras 写 `org.lineageos.notifyiconfix.done=true` 防止重复处理，结果按「应用包名 + 用户 + 渠道 + 图标」做内存缓存「上限 128 项」；整个入口及算法用 try/catch(Throwable) 隔离，出错时保留原通知图标不影响系统
   - 构建时由 `assets/notifyiconfix/patcher.jar` + `helper-smali` 现场反汇编并重新汇编官方 `classes2.dex`「自动校验 `dex\n039` 版本、类标记与 jar 结构」，随后删除旧的 `services.odex` | `services.vdex` | `services.art`，让 ART 重新校验/编译新 dex；不修改 SystemUI.apk，不依赖 root | LSPosed | Xposed，也不内置任何 Xposed 模块

## 下载

当前 OTA 清单「手机 Updater 读取」：<https://raw.githubusercontent.com/ciaotanjiajun/Gauguin-OTA/main/ota.json>

| 构建 | 状态 | 整包文件名 | Release | 整包 sha256 |
| --- | --- | --- | --- | --- |
| 20261223 | 最新「Google App only \| 无内置 Gemini \| 系统内置「互传」统一组件：互传联盟 + 谷歌互传融合，Flutter 自研界面与设置，单分享入口/单磁贴自动选协议 \| 无应用内更新 \| 稳定版音乐 2026.12.19 \| 互传 20261220.07 删除主界面全部说明小字与页脚 \| 原生通知小图标修复 2026-12-24 三次返工「skipGlyph 收紧为普通 bitmap/resource 且非 AdaptiveIconDrawable 包装、AdaptiveIconDrawable 透明单色前景走 adaptiveGlyph、日志带 drawable 类型」待真机复验；显示构建日期保持官方 2026-12-23」 | `lineage-24.0-20261223-nightly-gauguin-signed.zip` | [ota-20261223](https://github.com/ciaotanjiajun/Gauguin-OTA/releases/tag/ota-20261223) | `b70dbac3d32318821d7a18a5fd41d90ad943a7273073f51a555c5766bd719d05` |
| 20261216 | 历史版本「2026-12-22 二次返工：互传 20261220.06 删除顶栏「无需安装」胶囊 \| 通知 skipGlyph 原样放行、风车 processed \| 按最新流程重建 2026-12-23；显示构建日期保持官方 2026-12-16」 | `lineage-24.0-20261216-nightly-gauguin-signed.zip` | [ota-20261216](https://github.com/ciaotanjiajun/Gauguin-OTA/releases/tag/ota-20261216) | `438c1bfe6cca2322443d701a20cf359ee0173e9fd321cce92b72135279f9447e` |
| 20261209 | 历史版本「按最新流程重建：Google App only \| 统一「互传」Flutter 自研界面 \| 稳定版音乐 2026.12.19；显示构建日期保持官方 2026-12-9；未单独实测」 | `lineage-24.0-20261209-nightly-gauguin-signed.zip` | [ota-20261209](https://github.com/ciaotanjiajun/Gauguin-OTA/releases/tag/ota-20261209) | `f17df1153ede37cc0d247717416b2b9b53b973d93a99a43edaf8834eed216056` |
- **保留策略**：和官方 LineageOS 下载站一致，仅保留最近 **3** 个 `ota-YYYYMMDD` 构建，更老的 Release 与 tag 自动清理。
- 每个 Release 提供完整官方结构资产及 `.sha256sum`「共 14 个文件」：
  - `lineage-24.0-<日期>-nightly-gauguin-signed.zip`「OTA 整包」
  - `lineage-24.0-<日期>-nightly-gauguin-mod-recovery.img`「改造版 recovery」
  - `lineage-24.0-<日期>-nightly-gauguin-boot.img`
  - `lineage-24.0-<日期>-nightly-gauguin-dtbo.img`
  - `lineage-24.0-<日期>-nightly-gauguin-super_empty.img`
  - `lineage-24.0-<日期>-nightly-gauguin-vbmeta.img`
  - `lineage-24.0-<日期>-nightly-gauguin-vbmeta_system.img`
  - 以上每个文件对应的 `.sha256sum`

## OTA 与首次刷入

### 已在本项目改造系统上

打开 **设置 → 系统 → 更新**，检查更新并下载安装即可；安装后保留数据，无需 wipe。若同日期修订版已发布，版本字符串仍为 `24.0-20261223`，但 `ota.json` 内部时间戳更新，Updater 会提示可更新。

### 从官方未改造系统首次切换

官方原包恢复分区只信任官方证书，首次必须刷入改造版 recovery，再 sideload 改造整包「需要解锁 Bootloader、开启 USB 调试」：

```bash
adb reboot bootloader
fastboot flash recovery lineage-24.0-20261223-nightly-gauguin-mod-recovery.img
fastboot reboot recovery
```

进入 Lineage Recovery 后选择 `Apply update → Apply from ADB`，电脑执行：

```bash
adb sideload lineage-24.0-20261223-nightly-gauguin-signed.zip
```

安装完成后选择 `Reboot system now`，不要 Wipe data。之后即可在系统 Updater 内直接 OTA。

## 自动构建与更新

- 云主机每日定时检查官方 LineageOS API「<https://download.lineageos.org/api/v2/devices/gauguin/builds>」的 24.0 构建。
- 发现新构建后：从官方镜像下载并校验 sha256 → 应用上述改动并自签 → 发布独立 Release `ota-<日期>`「完整结构资产」→ 更新 `ota.json` → 自动清理最旧 Release「仅保留最近 3 个」。
- 同一官方日期重新构建时，会覆盖对应 Release 的资产并同步更新 Release 标题、说明与 `ota.json` 时间戳。

## 开源引用「仅列实际使用的组件」

- [LineageOS](https://lineageos.org/) | 使用 LineageOS 24.0 官方底包的 `system` | `product` | `system_ext` | `vendor` | `recovery` 镜像、Updater 与恢复模式
- [microG](https://github.com/microg/GmsCore) | 使用官方上游 GmsCore 0.3.18.252432、FakeStore 0.3.18.40226、GsfProxy v0.1.0 的 APK 及配套 privapp 权限、default-permissions、sysconfig XML
- [HSSkyBoy/AppMarket](https://github.com/HSSkyBoy/AppMarket) | 使用官方 v2.4.2 原签名 APK 作为内置多源应用商店「Apache License 2.0，未修改代码与签名」
- [kmod-midori/CatShare](https://github.com/kmod-midori/CatShare) | 使用其互传联盟协议层源码「`models` | `services` | `utils` | `exceptions` | `BleSecurity`，MIT License，上游 commit `034a52b67fd1a5834c9cb3de2656dc244f3c3b3b`」并入 `:catshare` 库模块；未使用其 Compose UI、Launcher、独立磁贴与桥接 Activity
- [kyujin-cho/Bada](https://github.com/kyujin-cho/Bada) | 使用其 Android 客户端协议/系统服务源码作为统一「互传」宿主 `:app`「GPL-3.0-or-later，上游 commit `8f92b7a2a85ee5747a114ed12bef3ac1cd57bdc3`，`fdroid` 变体构建」，并内嵌上述 CatShare 协议层；原主界面、设置与更新代码已移除，改由本项目自研 Flutter UI 承载；完整修改补丁「含 `:catshare` 模块」随构建资产提供
- [Flutter](https://flutter.dev/) | 使用 Flutter 3.50.2 stable SDK | Flutter Engine「BSD-3-Clause，仅 android-arm64 release 嵌入体，`libflutter.so` 已 strip」编译并运行本项目自研「互传」主界面与设置页「源码位于构建工程 `work/huchuan-ui`，以 AAR 形式嵌入 `:app`」
- [likelikeslike/ViPER4Android](https://github.com/likelikeslike/ViPER4Android) | 使用 ViPER4Android 2.1.2 APK 作为内置音效应用
- [likelikeslike/ViPERFX_RE](https://github.com/likelikeslike/ViPERFX_RE) | 使用 v2.1.2 Legacy 驱动 `libv4a_re.so`「32/64 位」写入 vendor `soundfx` 并配置 `audio_effects.xml`
- [ciaotanjiajun/Music](https://github.com/ciaotanjiajun/Music) | 使用自研 Flutter + Rust 音乐播放器 `v2026.12.19` 正式版 arm64 APK
- [howard20181/NotificationIconFix](https://github.com/Xposed-Modules-Repo/io.github.howard20181.notificationiconfix) | 使用其第三方通知小图标修复算法「透明底与整底背景提取、前景提取、二值化与强调色提取」原生移植到系统 `services.jar` 的 `NotificationManagerService`，未打包其 Xposed/LSPosed 模块

## 备注

- 本项目与 LineageOS | microG | Google 官方无关。
- AppMarket、CatShare、Bada 等第三方开源组件归其原作者所有；本项目仅按各自许可证使用或修改，AppMarket 使用官方原版 APK 未修改其签名或代码。
- 构建脚本、签名密钥、素材与交接文档保存在私有仓库中，不在本公开仓库提供。
- 本公开仓库仅保留 `README.md` 与手机 Updater 使用的 `ota.json`；第三方组件源码与补丁「CatShare MIT、Bada GPL-3.0-or-later」保存在构建项目的 `assets/catshare/`、`assets/huchuan/` 中，其中 `assets/huchuan/huchuan-system.patch` 为统一宿主「含 `:catshare` 模块、Flutter 桥接与可见性持久化修改」相对 Bada 上游的完整补丁。
