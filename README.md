# LineageOS 24.0 microG（gauguin）自动改造 + OTA 发布器

只要 `https://download.lineage.microg.org/gauguin/` 出现新的 `lineage-24.0-<日期>-microG-gauguin.zip`，
脚本会自动完成：

**下载 → 解包 → 改 product（F-Droid→AppMarket/CatShare、LatinIME→Gboard + updater.uri）→ 改 system（加 OTA 信任证书）→
改 recovery（ramdisk 加 OTA 信任证书）→ 重打整包并用自签证书签名 → 上传 GitHub Release → 更新 ota.json**

之后手机自带的 **Updater** 就能检查到更新、下载并直接安装，不需要 root，也不需要连电脑。

## 原理（为什么这样设计）

1. **官方签名不可用**：官方 zip 由 lineageos4microg 私钥签名，拿不到私钥无法复签。
2. **LineageOS 24 recovery 信任哪些证书**：读 ramdisk 里的 `/system/etc/security/otacerts.zip`
   （只接受文件名以 `x509.pem` 结尾的条目，要求 RSA 2048/4096、sha256WithRSA）。原版有 `lineage.x509.pem`、`releasekey.x509.pem`。
3. **系统 Updater 校验用哪份**：`RecoverySystem.verifyPackage` 读 system 分区 `/etc/security/otacerts.zip`（原版只有 `releasekey.x509.pem`）。
4. 所以脚本生成一把自签 RSA-2048 证书（`assets/ota/ota.key` + `ota.x509.pem`），把公钥以 `mods.x509.pem`
   同时塞进 **system** 和 **recovery ramdisk** 的 `otacerts.zip`；官方已有的两把证书保留不动。
5. 新 OTA 整包用这把自签私钥按 SignApk `-w` 的格式整包签名（PKCS#7 SignedData，无 signedAttrs，
   签名放在 zip comment，footer 6 字节与 recovery `verify_file()` 一致）。脚本内置了与 recovery 等价的验签自检。
6. Updater 从哪里查更新：`lineage.updater.uri` 系统属性。脚本把它追加进 product 的 `/etc/build.prop`：
   `lineage.updater.uri=https://raw.githubusercontent.com/ciaotanjiajun/gauguin-ota/main/ota.json`
   （必须 https、不跟随 302，所以用 raw.githubusercontent.com 直出 200）。
7. `ota.json` 是数组，字段：`datetime`（必须 > 当前 `ro.build.date.utc`）、`type=microG`、
   `version`、`files[{filename, os_patch_level, os_sdk_level, sha256, size, url}]`。
   Updater 过滤条件：`datetime > 当前构建时间`、`os_sdk_level >= 37`、`type` 忽略大小写等于 `microG`。
8. 官方 `updater-script` **不刷 recovery.img**，所以刷过一次改造 recovery 后永久保留；
   system/product 每次 OTA 都会被新包整块覆盖，所以脚本每次都会对官方新包重新做一遍改造再签名。

## 目录结构

```
ota-builder/
├── ota_builder.py       主程序（python3 + brotli + lz4 + cryptography + e2fsprogs + curl）
├── assets/
│   ├── AppMarket.apk                        官方原版 2.4.2（签名未改）
│   ├── CatShare.apk                         官方原版 1.6（签名未改）
│   ├── Gboard.apk                           Gboard 16.6.3（Google 官方签名，arm64-v8a 单 APK，签名未改）
│   ├── privapp-permissions-appmarket.xml    只授予 INSTALL_PACKAGES
│   ├── privapp-permissions-catshare.xml     只授予 LOCAL_MAC_ADDRESS
│   └── ota/
│       ├── ota.key                          自签 OTA 签名私钥（PKCS#8 PEM，请勿丢失）
│       └── ota.x509.pem                     自签 OTA 证书（CN=gauguin OTA Signing，RSA-2048，sha256WithRSA）
├── .github_token        GitHub PAT（chmod 600；也可用环境变量 GITHUB_TOKEN），不写进任何文档
├── state.json           已构建的最新版本记录（脚本自动维护）
├── work/                构建临时文件
└── out/
    ├── <日期>/
    │   ├── product.img / system.img / recovery.img   改造后的分区镜像
    │   ├── lineage-<版本>-<日期>-microG-gauguin-mod-ota.zip   ← 自签整包（上传 GitHub Release 的那个）
    │   ├── ota.json
    │   ├── flash_recovery.bat / first_install.sh / 首次刷入说明.md
    │   └── sha256sums.txt
    └── 旧版遗留：lineage-…-mod.zip（product.img 的 fastboot 包）
```

## 配置

脚本顶部常量：

```python
GITHUB_OWNER = "ciaotanjiajun"
GITHUB_REPO  = "gauguin-ota"
GITHUB_BRANCH = "main"
OTA_JSON_PATH = "ota.json"
```

- 仓库必须是 **public**（手机匿名读 raw 链接），不存在时脚本首次发布会自动创建（需要 PAT 带建仓库权限）。
- 改仓库名/分支后，`lineage.updater.uri` 会变，需要 `--force` 重新构建并重新 sideload 一次。
- GitHub PAT：classic token 勾 `repo`（或 fine-grained 对目标仓库给 Contents: Read and write + Administration: Read and write）。
  写入 `ota-builder/.github_token`（单行），或设置环境变量 `GITHUB_TOKEN`。

## 用法

```bash
python3 ota_builder.py                       # 检测到新版就构建 + 推送 GitHub；已是最新则秒退
python3 ota_builder.py --check               # 只检测（输出 STATUS JSON）
python3 ota_builder.py --force               # 强制重建当前最新版
python3 ota_builder.py --source-zip X        # 用本地已有官方 zip（离线/测试）
python3 ota_builder.py --no-upload           # 只本地构建，不推 GitHub
python3 ota_builder.py --keep-zip --keep-work --quality 9
```

输出行：`STATUS {...}`（检测结果）、`BUILT {...}`（构建完成，含 ota_url / pushed）、
`PENDING_UPLOAD {...}`（构建完成但缺 token 未上传）、`FAILED ...`。

## 首次安装（只做一次，需要电脑）

当前手机系统里的 otacerts 还不信任我们的证书，所以第一次要走 recovery sideload：

1. 手机开 USB 调试连电脑；
2. `adb reboot bootloader && fastboot flash recovery recovery.img && fastboot reboot recovery`
   （或双击 `out/<日期>/flash_recovery.bat`）；
3. 手机 recovery 里选 **Apply update → Apply from ADB**；
4. 电脑 `adb sideload lineage-24.0-<日期>-microG-gauguin-mod-ota.zip`（或把 zip 放进手机存储从内部存储选）；
5. 重启后就是改造版（同版本号），之后在手机 **设置 → 系统 → 更新** 里检查更新即可。

## 日常自动更新

- 豆包定时任务每天运行 `python3 ota_builder.py`；
- 有新官方包 → 构建 → 上传 GitHub Release（tag `ota-<日期>`）→ 更新 `ota.json`（最后更新，避免出现清单指向 404）；
- 手机 Updater 检查到 `datetime` 更新 → 下载（支持断点续传）→ `RecoverySystem.verifyPackage` 用 system otacerts 验签通过 →
  `RecoverySystem.installPackage` 写 BCB 重启进 recovery → recovery 用 ramdisk otacerts 再验一次 → 执行官方 `updater-script`
  （擦写 system/vendor/product/odm/system_ext/boot/dtbo/vbmeta/vbmeta_system，不动 recovery）→ 重启。
- 每次新 OTA 包里的 system/product 本身就是重新改造好的，所以更新后 AppMarket/CatShare/updater.uri/信任证书都还在。

## 校验细节

- **签名格式**：CMS ContentInfo(OID signedData) → [0] SignedData{INTEGER 1, SET{SHA256}, SEQ{data}, [0]{cert DER}, SET{SignerInfo{1, issuerAndSerial, sha256+NULL, rsaEncryption+NULL, OCTET STRING 256B sig}}}；
  签名 = RSA PKCS#1 v1.5（DigestInfo SHA-256）对「zip 去掉最后 2 字节 comment length 后的全部字节」的 SHA-256。
- **zip comment**：`"signed by SignApk\x00" || cms_der || [sig_start:u16 LE][0xffff][comment_size:u16 LE]`，
  `sig_start = comment_size - 18`。zip EOCD 的 comment length 字段写 `comment_size`。
- **recovery `verify_file` 兼容**：脚本 `verify_ota_zip()` 逐段复刻 `otautil/verifier.cpp read_pkcs7()` 的松散解析（只跳过 tag&0xE0==0xA0 的构造节点）与 RSA 校验。
- **transfer.list v4**：`4\n<总块数>\n0\n0\n` + 每 1024 块一行 `new 2,<start>,<end>`（与官方格式一致）。
- **brotli**：流式 `Compressor(quality=9, lgwin=24)`，输出 `.new.dat.br` 直接 STORED 进 zip。
- **ext4**：`debugfs -w` 改写后用 `e2fsck -fy` + `-fn`，再反 dump 校验模式 0644/0600、uid/gid 0、SELinux xattr `u:object_r:system_file:s0`(26 字节)。
- **recovery.img**：boot header v2，page 4096；ramdisk 为 LZ4 legacy（magic `0x184C2102`，8MB 分块 + 4B 长度前缀）；
  ramdisk 内容为 newc cpio；只改 `system/etc/security/otacerts.zip` 条目并按 512 字节对齐重写 cpio，
  更新 header 的 `ramdisk_size`(off 16) 与 `recovery_dtbo_offset`(off 1636)，其余 kernel/dtbo/dtb 原样搬运并保持镜像 128MB。

## 风险与回滚

- 改造后的 boot 链（vbmeta 已由 LineageOS 关闭校验）可正常开机；recovery 无 AVB 签名依赖 fastboot 直接引导。
- 首次 sideload 失败/想回官方：刷回官方 recovery 后 sideload 官方完整包即可恢复。
- 千万不要删 `assets/ota/ota.key`：丢了这个私钥以后构建的新包无法被已改造手机信任，只能重新做一次首次刷入。
- 如果以后官方 `updater-script` 开始刷 recovery.img，改造 recovery 会被覆盖，需要重新 fastboot 刷一次（脚本每次都会生成新的 `out/<日期>/recovery.img`）。