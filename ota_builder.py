#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LineageOS 24.0 microG (gauguin) 自动构建脚本

功能：
  1. 访问 https://download.lineage.microg.org/gauguin/ 检测最新构建
  2. 多线程下载官方 OTA zip 并校验 .sha256sum
  3. 解出 product.img（brotli + sdat2img，流式）
  4. 用 debugfs 无挂载改写 ext4：
       - 删除 F-Droid / FDroidPrivilegedExtension 及其白名单
       - 加入 AppMarket（官方原版 APK，不动签名）
       - 加入 CatShare（官方原版 APK，不动签名）
       - 写入两份 privapp 权限白名单
  5. e2fsck 修复 + 只读校验，产出：
       out/<构建号>/product.img
       out/<构建号>/flash_product.bat
       out/<构建号>/使用说明.md
       out/<构建号>/sha256sums.txt
       out/lineage-<版本>-<构建号>-microG-gauguin-mod.zip（整包）
  6. 更新 state.json，下次不重复构建

用法：
  python3 ota_builder.py                 # 检测到新版就构建
  python3 ota_builder.py --check         # 只检查（输出 JSON，不下载）
  python3 ota_builder.py --force         # 即使已构建也重建
  python3 ota_builder.py --source-zip X  # 用本地已有 zip（离线/测试）
  python3 ota_builder.py --keep-zip      # 构建后保留下载的 zip
"""
import argparse
import base64
import fcntl
import hashlib
import io
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

try:
    import brotli
except ImportError:  # pragma: no cover
    sys.exit("缺少 python 模块 brotli，请先执行: pip install brotli")
try:
    import lz4.block
except ImportError:  # pragma: no cover
    sys.exit("缺少 python 模块 lz4，请先执行: pip install lz4")
try:
    from cryptography import x509
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import padding, utils as asym_utils
except ImportError:  # pragma: no cover
    sys.exit("缺少 python 模块 cryptography，请先执行: pip install cryptography")

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
WORK = ROOT / "work"
OUT = ROOT / "out"
STATE = ROOT / "state.json"
LOCK = WORK / ".lock"
OTA_KEY = ASSETS / "ota" / "ota.key"
OTA_CERT = ASSETS / "ota" / "ota.x509.pem"
TOKEN_FILE = ROOT / ".github_token"

BASE_URL = "https://download.lineage.microg.org/gauguin/"
TRACK_VERSION = "24.0"          # 只跟 24.0 这条线
CHUNK = 4 * 1024 * 1024         # 下载分块 4MB
UA = "Mozilla/5.0 (X11; Linux x86_64) lineage-gauguin-ota-builder/1.0"
SEL_BYTES = b"u:object_r:system_file:s0\x00"

# ---- GitHub OTA 发布配置 ----
GITHUB_OWNER = "ciaotanjiajun"
GITHUB_REPO = "gauguin-ota"
GITHUB_BRANCH = "main"
OTA_JSON_PATH = "ota.json"
# 手机 Updater 读取的更新清单地址（写进 product /etc/build.prop 的 lineage.updater.uri）
UPDATER_URI = "https://raw.githubusercontent.com/%s/%s/%s/%s" % (
    GITHUB_OWNER, GITHUB_REPO, GITHUB_BRANCH, OTA_JSON_PATH)

APPS = [
    # (包名, APK 文件名, 白名单文件名)
    ("top.nkbe.appmarket", "AppMarket.apk", "privapp-permissions-appmarket.xml"),
    ("moe.reimu.catshare", "CatShare.apk", "privapp-permissions-catshare.xml"),
]


def log(msg):
    print("[%s] %s" % (time.strftime("%H:%M:%S"), msg), flush=True)


def sha256_file(path, bufsize=1 << 20):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            b = f.read(bufsize)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def http_get(url, timeout=60):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


# ---------------------------------------------------------------- 检测更新

def fetch_latest():
    text = http_get(BASE_URL).decode("utf-8", "replace")
    pat = re.compile(r'href="\./(lineage-(\d+\.\d+)-(\d{8})-microG-gauguin\.zip)"')
    cands = []
    for fn, ver, date in pat.findall(text):
        if ver == TRACK_VERSION:
            cands.append((date, ver, fn))
    if not cands:
        raise RuntimeError("目录里找不到 lineage-%s-*-microG-gauguin.zip" % TRACK_VERSION)
    date, ver, fn = max(cands)
    return {"date": date, "version": ver, "filename": fn, "url": BASE_URL + fn}


def fetch_sha256(filename):
    try:
        tok = http_get(BASE_URL + filename + ".sha256sum").decode("utf-8", "replace").split()
        if tok and re.fullmatch(r"[0-9a-fA-F]{64}", tok[0]):
            return tok[0].lower()
    except Exception as e:
        log("警告: 获取 .sha256sum 失败: %s" % e)
    return None


# ---------------------------------------------------------------- 下载

def download(url, dest, expect_sha=None, threads=16):
    dest = Path(dest)
    if dest.exists() and expect_sha and sha256_file(dest) == expect_sha:
        log("复用已下载的 ROM: %s" % dest.name)
        return
    if dest.exists() and not expect_sha:
        log("复用已存在的 ROM: %s" % dest.name)
        return

    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        size = int(r.headers["Content-Length"])
    log("下载 %s (%d MB, %d 线程) ..." % (dest.name, size // 1048576, threads))

    parts = dest.parent / (dest.name + ".parts")
    parts.mkdir(parents=True, exist_ok=True)
    n = (size + CHUNK - 1) // CHUNK
    the_lock = threading.Lock()
    done = [0]
    queue = list(range(n))
    qlock = threading.Lock()
    t0 = time.time()

    def worker():
        while True:
            with qlock:
                if not queue:
                    return
                i = queue.pop()
            s = i * CHUNK
            e = min(size, s + CHUNK) - 1
            want = e - s + 1
            tmp = parts / ("%d.part" % i)
            if tmp.exists() and tmp.stat().st_size == want:
                with the_lock:
                    done[0] += want
                continue
            for attempt in range(8):
                try:
                    rq = urllib.request.Request(url, headers={"User-Agent": UA, "Range": "bytes=%d-%d" % (s, e)})
                    data = urllib.request.urlopen(rq, timeout=120).read()
                    if len(data) != want:
                        raise IOError("short chunk %d != %d" % (len(data), want))
                    tmp.write_bytes(data)
                    with the_lock:
                        done[0] += want
                    break
                except Exception as ex:
                    if attempt == 7:
                        log("分块 %d 下载失败: %s" % (i, ex))
                    else:
                        time.sleep(1 + attempt * 2)
            else:
                continue

    ts = [threading.Thread(target=worker, daemon=True) for _ in range(threads)]
    for t in ts:
        t.start()
    last = 0
    while any(t.is_alive() for t in ts):
        time.sleep(5)
        pct = done[0] * 100 // size
        if pct >= last + 5:
            last = pct
            log("  下载进度 %d%% (%d/%d MB, %.1f MB/s)" %
                (pct, done[0] // 1048576, size // 1048576, done[0] / 1048576 / max(1, time.time() - t0)))
    for t in ts:
        t.join()

    missing = [i for i in range(n) if not (parts / ("%d.part" % i)).exists()]
    if missing:
        raise RuntimeError("下载不完整，缺 %d 个分块" % len(missing))

    with open(dest, "wb") as f:
        for i in range(n):
            f.write((parts / ("%d.part" % i)).read_bytes())
    shutil.rmtree(parts, ignore_errors=True)
    log("下载完成 %.0fs, %d 字节" % (time.time() - t0, dest.stat().st_size))
    if expect_sha:
        got = sha256_file(dest)
        if got != expect_sha:
            dest.unlink(missing_ok=True)
            raise RuntimeError("ROM sha256 不匹配! 期望 %s 得到 %s" % (expect_sha, got))


# ---------------------------------------------------------------- product.img 解包

def sdat2img_from_zip(zf, tl_name, br_name, out_path):
    lines = [l.strip() for l in zf.read(tl_name).decode("utf-8", "replace").splitlines() if l.strip()]
    ver = int(lines[0])
    idx = 1
    total_blocks = 0
    if ver >= 2:
        total_blocks = int(lines[idx])
        idx += 1
    if total_blocks <= 0:
        raise RuntimeError("transfer.list 解析失败")
    log("transfer.list v%d, total_blocks=%d (%d 字节)" % (ver, total_blocks, total_blocks * 4096))

    dec = brotli.Decompressor()
    state = {"buf": b"", "eof": False}

    with zf.open(br_name) as src, open(out_path, "wb") as f:
        f.truncate(total_blocks * 4096)

        def read(n):
            while len(state["buf"]) < n and not state["eof"]:
                c = src.read(1 << 20)
                if not c:
                    state["eof"] = True
                    break
                state["buf"] += dec.process(c)
            out, state["buf"] = state["buf"][:n], state["buf"][n:]
            return out

        written = 0
        for line in lines[idx:]:
            sp = line.split(" ", 1)
            if len(sp) == 1:
                continue
            cmd, rest = sp
            if cmd == "free":
                continue
            vals = [int(x) for x in rest.split(",")]
            pairs = [(vals[j], vals[j + 1] - vals[j]) for j in range(1, len(vals), 2)]
            count = sum(ln for _, ln in pairs)
            if count == 0:
                continue
            if cmd == "new":
                need = count * 4096
                data = read(need)
                if len(data) != need:
                    raise RuntimeError("brotli 数据不足: %d != %d" % (len(data), need))
                off = 0
                for start, ln in pairs:
                    f.seek(start * 4096)
                    f.write(data[off:off + ln * 4096])
                    off += ln * 4096
                    written += ln * 4096
            elif cmd in ("zero", "erase"):
                for start, ln in pairs:
                    f.seek(start * 4096)
                    f.write(b"\x00" * (ln * 4096))
                    written += ln * 4096
            else:
                raise RuntimeError("未知 transfer 命令: %s" % cmd)
    log("product.img 解出 %d 块" % (written // 4096))
    return total_blocks


# ---------------------------------------------------------------- debugfs ext4 改写

def run(cmd, check=True):
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, errors="replace")
    if check and p.returncode != 0:
        raise RuntimeError("命令失败(%d): %s\n%s\n%s" %
                           (p.returncode, " ".join(map(str, cmd)), p.stdout[-3000:], p.stderr[-3000:]))
    return p


def debugfs(img, request, write=False):
    cmd = ["debugfs"]
    if write:
        cmd.append("-w")
    cmd += ["-R", request, str(img)]
    return run(cmd, check=False)


def d_ls(img, path):
    """返回 [(name, mode)]，解析 debugfs 'ls -p' 输出；目录不存在返回 []"""
    p = debugfs(img, "ls -p " + path)
    res = []
    for line in p.stdout.splitlines():
        if not (line.startswith("/") and line.endswith("/")):
            continue
        parts = line.split("/")
        if len(parts) < 8:
            continue
        try:
            mode = int(parts[2], 8)
        except ValueError:
            continue
        name = parts[5]
        if name in (".", ".."):
            continue
        res.append((name, mode))
    return res


def d_exists(img, path):
    p = debugfs(img, "stat " + path)
    return "Inode:" in p.stdout


def remove_tree_cmds(img, path, cmds):
    """递归生成删除 path 的 debugfs 命令（文件 rm，目录从深到浅 rmdir）"""
    entries = d_ls(img, path)
    if not entries and not d_exists(img, path):
        return
    for name, mode in entries:
        child = path.rstrip("/") + "/" + name
        if (mode & 0o170000) == 0o040000:
            remove_tree_cmds(img, child, cmds)  # 内含 rmdir child
        else:
            cmds.append("rm " + child)
    cmds.append("rmdir " + path)


def build_product_image(raw_img, out_img, sel_file, updater_uri=None):
    img = WORK / "product-work.img"
    log("复制原始 product.img 到工作副本 ...")
    shutil.copyfile(raw_img, img)

    cmds = []
    # 1) 删 F-Droid 全家
    for p in ("/app/FDroid", "/priv-app/FDroidPrivilegedExtension"):
        if d_exists(img, p):
            log("删除 %s" % p)
            remove_tree_cmds(img, p, cmds)
    # 2) 删 F-Droid 相关白名单 xml + 旧版同名白名单（若有）
    for name, mode in d_ls(img, "/etc/permissions"):
        low = name.lower()
        if (mode & 0o170000) != 0o040000 and (
                "fdroid" in low or name in ("privapp-permissions-appmarket.xml", "privapp-permissions-catshare.xml")):
            log("删除 /etc/permissions/%s" % name)
            cmds.append("rm /etc/permissions/" + name)
    # 3) 清理旧目录（如果未来官方包自带）+ 删除 AOSP 键盘 LatinIME（换成 Gboard）
    for p in ("/priv-app/AppMarket", "/priv-app/CatShare", "/app/Gboard"):
        if d_exists(img, p):
            remove_tree_cmds(img, p, cmds)
    if d_exists(img, "/app/LatinIME"):
        log("删除 /app/LatinIME（AOSP 键盘，换成 Gboard）")
        remove_tree_cmds(img, "/app/LatinIME", cmds)

    # 4) 放入两个 APK + 白名单
    for pkg, apk_name, xml_name in APPS:
        apk = ASSETS / apk_name
        xml = ASSETS / xml_name
        if not apk.is_file() or not xml.is_file():
            raise RuntimeError("缺少素材: %s / %s" % (apk, xml))
        dir_name = "/priv-app/" + apk.stem
        cmds += [
            "mkdir " + dir_name,
            "cd " + dir_name,
            "write %s %s" % (apk, apk_name),
            "sif %s uid 0" % apk_name,
            "sif %s gid 0" % apk_name,
            "sif %s mode 0100644" % apk_name,
            "ea_set -f %s %s security.selinux" % (sel_file, apk_name),
            "cd /",
            "sif %s uid 0" % dir_name,
            "sif %s gid 0" % dir_name,
            "sif %s mode 040755" % dir_name,
            "ea_set -f %s %s security.selinux" % (sel_file, dir_name),
        ]
        xml_dst = "/etc/permissions/" + xml_name
        cmds += [
            "write %s %s" % (xml, xml_dst),
            "sif %s uid 0" % xml_dst,
            "sif %s gid 0" % xml_dst,
            "sif %s mode 0100644" % xml_dst,
            "ea_set -f %s %s security.selinux" % (sel_file, xml_dst),
        ]

    # 4.2) 放入 Gboard（官方 Google 签名单 APK，作为普通系统应用 /app/Gboard）
    gboard = ASSETS / "Gboard.apk"
    if gboard.is_file():
        dir_name = "/app/Gboard"
        cmds += [
            "mkdir " + dir_name,
            "cd " + dir_name,
            "write %s Gboard.apk" % gboard,
            "sif Gboard.apk uid 0",
            "sif Gboard.apk gid 0",
            "sif Gboard.apk mode 0100644",
            "ea_set -f %s Gboard.apk security.selinux" % sel_file,
            "cd /",
            "sif %s uid 0" % dir_name,
            "sif %s gid 0" % dir_name,
            "sif %s mode 040755" % dir_name,
            "ea_set -f %s %s security.selinux" % (sel_file, dir_name),
        ]

    cmdfile = WORK / "debugfs.cmds"
    cmdfile.write_text("\n".join(cmds) + "\n", encoding="utf-8")
    log("debugfs 注入（%d 条命令）..." % len(cmds))
    p = run(["debugfs", "-w", "-f", str(cmdfile), str(img)], check=False)
    # debugfs 对不存在的路径会报错但继续执行，这里只记录
    for ln in (p.stdout + p.stderr).splitlines():
        if "File not found" in ln or "already exists" in ln or "Ext2 inode" in ln:
            log("  debugfs: %s" % ln.strip())

    # 4.5) 往 /etc/build.prop 追加 lineage.updater.uri，让手机自带 Updater 改读我们的 ota.json
    if updater_uri:
        bp_old = WORK / "product-build.prop.orig"
        bp_new = WORK / "product-build.prop.new"
        bp_old.unlink(missing_ok=True)
        dump = debugfs(img, "dump /etc/build.prop %s" % bp_old)
        if not bp_old.is_file():
            raise RuntimeError("读取 product /etc/build.prop 失败: %s" % (dump.stdout + dump.stderr)[-500:])
        txt = bp_old.read_text(encoding="utf-8")
        line = "lineage.updater.uri=" + updater_uri
        if "lineage.updater.uri=" not in txt:
            if not txt.endswith("\n"):
                txt += "\n"
            txt += line + "\n"
            log("追加 %s" % line)
        bp_new.write_text(txt, encoding="utf-8")
        cmds2 = [
            "rm /etc/build.prop",
            "write %s /etc/build.prop" % bp_new,
            "sif /etc/build.prop uid 0",
            "sif /etc/build.prop gid 0",
            "sif /etc/build.prop mode 0100600",
            "ea_set -f %s /etc/build.prop security.selinux" % sel_file,
        ]
        cmdfile2 = WORK / "debugfs-prop.cmds"
        cmdfile2.write_text("\n".join(cmds2) + "\n", encoding="utf-8")
        p = run(["debugfs", "-w", "-f", str(cmdfile2), str(img)], check=False)
        if p.returncode != 0:
            raise RuntimeError("写入 build.prop 失败: %s" % (p.stdout + p.stderr)[-1000:])

    # 5) e2fsck 修复 + 只读验证
    log("e2fsck -fy ...")
    p = run(["e2fsck", "-fy", str(img)], check=False)
    if p.returncode not in (0, 1):
        raise RuntimeError("e2fsck -fy 失败(%d):\n%s\n%s" % (p.returncode, p.stdout[-2000:], p.stderr[-2000:]))
    log("e2fsck -fn 校验 ...")
    p = run(["e2fsck", "-fn", str(img)], check=False)
    if p.returncode != 0:
        raise RuntimeError("e2fsck -fn 不干净:\n%s" % (p.stdout + p.stderr)[-2000:])

    # 6) 验证内容
    ls_priv = {n for n, _ in d_ls(img, "/priv-app")}
    ls_app = {n for n, _ in d_ls(img, "/app")}
    for _, apk_name, _ in APPS:
        d = apk_name[:-4]
        if d not in ls_priv:
            raise RuntimeError("验证失败: /priv-app/%s 不存在" % d)
    if "FDroid" in ls_app or "FDroidPrivilegedExtension" in ls_priv:
        raise RuntimeError("验证失败: F-Droid 残留")
    if "LatinIME" in ls_app:
        raise RuntimeError("验证失败: /app/LatinIME 未删除")
    gboard = ASSETS / "Gboard.apk"
    if gboard.is_file() and "Gboard" not in ls_app:
        raise RuntimeError("验证失败: /app/Gboard 不存在")

    tmp_dump = WORK / "verify.apk"
    if gboard.is_file():
        tmp_dump.unlink(missing_ok=True)
        debugfs(img, "dump /app/Gboard/Gboard.apk %s" % tmp_dump)
        got = sha256_file(tmp_dump)
        want = sha256_file(gboard)
        if got != want:
            raise RuntimeError("验证失败: Gboard.apk 哈希不一致 (%s != %s)" % (got, want))
        ea = debugfs(img, "ea_list /app/Gboard/Gboard.apk").stdout
        if "security.selinux" not in ea or "(26)" not in ea:
            raise RuntimeError("验证失败: Gboard.apk 的 SELinux xattr 异常:\n%s" % ea)
        st = debugfs(img, "stat /app/Gboard/Gboard.apk").stdout
        if "Type: regular" not in st or "Mode:  0644" not in st:
            raise RuntimeError("验证失败: Gboard.apk 权限异常:\n%s" % st)
    for _, apk_name, _ in APPS:
        d = apk_name[:-4]
        remote = "/priv-app/%s/%s" % (d, apk_name)
        tmp_dump.unlink(missing_ok=True)
        debugfs(img, "dump %s %s" % (remote, tmp_dump))
        got = sha256_file(tmp_dump)
        want = sha256_file(ASSETS / apk_name)
        if got != want:
            raise RuntimeError("验证失败: %s 哈希不一致 (%s != %s)" % (remote, got, want))
        ea = debugfs(img, "ea_list " + remote).stdout
        if "security.selinux" not in ea or "(26)" not in ea:
            raise RuntimeError("验证失败: %s 的 SELinux xattr 异常:\n%s" % (remote, ea))
    tmp_dump.unlink(missing_ok=True)

    if updater_uri:
        bp_chk = WORK / "verify-build.prop"
        bp_chk.unlink(missing_ok=True)
        debugfs(img, "dump /etc/build.prop %s" % bp_chk)
        if ("lineage.updater.uri=" + updater_uri) not in bp_chk.read_text(encoding="utf-8"):
            raise RuntimeError("验证失败: /etc/build.prop 缺少 lineage.updater.uri")
        st = debugfs(img, "stat /etc/build.prop").stdout
        if "Type: regular" not in st or "Mode:  0600" not in st:
            raise RuntimeError("验证失败: /etc/build.prop 权限异常:\n%s" % st)
        ea = debugfs(img, "ea_list /etc/build.prop").stdout
        if "security.selinux" not in ea or "(26)" not in ea:
            raise RuntimeError("验证失败: /etc/build.prop 的 SELinux xattr 异常:\n%s" % ea)

    log("镜像验证通过，落地 %s" % out_img)
    os.replace(img, out_img)


# ---------------------------------------------------------------- 交付物生成

FIRST_INSTALL_TMPL = """# LineageOS {version} microG（gauguin）改造版 · 首次刷入说明

这是改造版 OTA 整包：**{ota_name}**
- 大小：{ota_size} 字节
- sha256：`{ota_sha}`

改造内容（相对官方包）：
1. **product**：删 F-Droid，内置 AppMarket（静默安装，原签名）、CatShare（原签名），删 AOSP 键盘 LatinIME、
   换成 Gboard（Google 官方签名单 APK，放 /app/Gboard，作为普通系统应用；首次开机自动成为唯一输入法），
   并在 `/etc/build.prop` 写入 `lineage.updater.uri={updater_uri}`。
2. **system**：`/etc/security/otacerts.zip` 追加自签 OTA 证书 `mods.x509.pem`（让系统里的 Updater 信任我们的包）。
3. **recovery**：ramdisk 里的 `system/etc/security/otacerts.zip` 同样追加 `mods.x509.pem`（让 recovery 信任我们的包）。
4. 整包用自签 OTA 证书重新签名（不再用 lineageos4microg 的私钥，也无法再用官方签名校验）。

## 只需要一次：电脑刷入改造版 recovery + sideload 本包

手机当前系统还不信任我们的证书，所以第一次必须通过 recovery 装；之后就能在手机 Updater 里直接 OTA。

1. 手机打开 USB 调试，连电脑，确认 `adb devices` 能看到设备。
2. 双击 `flash_recovery.bat`（或手动）：
   ```
   adb reboot bootloader
   fastboot flash recovery recovery.img
   fastboot reboot recovery
   ```
   只刷 recovery 分区（128MB），不动其他分区。
3. 手机进入 Lineage Recovery 后，用音量键选 **Apply update → Apply from ADB**。
4. 电脑执行：
   ```
   adb sideload {ota_name}
   ```
   （也可以把 zip 拷进手机存储，在 recovery 里选 Apply update → Choose from internal storage。）
5. 刷完选 Reboot system now。重启后版本仍是 `{version}`，但已是改造版。
6. 以后在 **设置 → 系统 → 更新（Updater）** 里点检查更新，下载后点安装就会自动进 recovery 刷入并重启，不再需要电脑。

## 为什么不是直接点 Updater 更新

官方包由 lineageos4microg 私钥签名，我们拿不到私钥；现在整包换成自签证书，
必须先把「改造版 system + recovery」装上，手机才会信任后续由 GitHub 自动构建的包。

## 后续自动更新流程

- 云端脚本检测 https://download.lineage.microg.org/gauguin/ 出现新 24.0 包后，
  自动重复整套改造 + 自签，上传到 GitHub Release：`https://github.com/{owner}/{repo}/releases/tag/{tag}`，
  并更新 `ota.json`。
- Updater 读取 `ota.json` → 发现 datetime 比当前系统新 → 下载 → 校验通过 → 安装。
- 官方 `updater-script` 不刷 recovery.img，所以改造版 recovery 会一直保留；system/product 每次 OTA 都会被脚本重新改好。

## 校验值

```
product.img   sha256 {product_sha}
system.img    sha256 {system_sha}
recovery.img  sha256 {recovery_sha}
{ota_name}  sha256 {ota_sha}
```
"""

README_TMPL = """# LineageOS {version} microG（gauguin）改造包

构建：{filename}
基线包 sha256：`{zip_sha}`

## 一、改了什么

改动全部落在 **product 分区**（F-Droid 原本就装在这里），system / vendor / boot 一个字节没动。

| 位置 | 改动 |
| --- | --- |
| `/product/app/FDroid/` | 删除（含 `oat/arm64` 预编译产物） |
| `/product/priv-app/FDroidPrivilegedExtension/` | 删除（含 oat 与 privapp 白名单 xml） |
| `/product/priv-app/AppMarket/AppMarket.apk` | 新增 AppMarket 官方原版（**签名未改动**） |
| `/product/priv-app/CatShare/CatShare.apk` | 新增 CatShare 官方原版（**签名未改动**） |
| `/product/etc/permissions/privapp-permissions-appmarket.xml` | 新增：授予 `android.permission.INSTALL_PACKAGES` |
| `/product/etc/permissions/privapp-permissions-catshare.xml` | 新增：授予 `android.permission.LOCAL_MAC_ADDRESS` |

分区镜像大小与官方完全一致（{img_size} 字节 = {img_blocks} × 4096）。

## 二、为什么官方原版 APK 就能静默安装 / 读 MAC

两个 APK 都是 GitHub Release 原文件，签名未改：

- **AppMarket 静默安装**：放进 `priv-app` + 白名单后 `INSTALL_PACKAGES`（signature|privileged）自动授予。
  AppMarket 提交安装会话时不调用 `setRequireUserAction()`，参数是默认的 `USER_ACTION_UNSPECIFIED`；
  AOSP `PackageInstallerSession.computeUserActionRequirement()` 对「持有 INSTALL_PACKAGES 且未显式要求用户确认」的安装方直接放行（`USER_ACTION_NOT_NEEDED`），后台装完不弹确认框。
- **CatShare 读 p2p0 MAC**：`LOCAL_MAC_ADDRESS` 同样由白名单自动授予。CatShare 源码里检查到该权限后走本进程
  `NetworkInterface.getHardwareAddress()` 直读，不再需要 Shizuku / root / 手填 MAC，设置页里的 Shizuku 卡片也会消失。

## 三、为什么给的是 product.img 而不是改好的 zip

官方 OTA zip 用 lineageos4microg 的私钥签名，重打包后的 zip 会被 recovery 以 `Signature verification failed` 拒绝，
私钥拿不到就无法复签。所以直接给改好的 product 分区镜像，走 fastbootd 写分区。

## 四、刷入步骤

前置：手机已经是这一版 ROM，电脑装好 Android platform-tools。

1. 手机开启 USB 调试，连电脑；
2. 双击 `flash_product.bat`，或手动执行：

```
adb reboot fastboot
fastboot flash product product.img
fastboot reboot
```

如果手机已在 bootloader 界面，先 `fastboot reboot fastboot` 进 fastbootd，再 `fastboot flash product product.img`。
必须看到 fastbootd 字样（普通 bootloader 里没有 product 分区名），写入约 790MB，中途别拔线。

## 五、刷完之后

- 桌面出现 **App Store（AppMarket）** 和 **CatShare**。
- **AppMarket**：下载完直接后台安装，不弹确认框，也不用授权未知来源。设置里的「免确认安装」开关对系统应用隐藏，属正常现象。
- **CatShare**：`LOCAL_MAC_ADDRESS` 已自动授予；蓝牙 / 附近设备 / 通知等运行时权限首次打开时按提示允许。
- **F-Droid 残留**：之前若更新过 F-Droid，`/data` 里还有一份，刷完手动卸载一次即可。
- **microG 更新**：可用 AppMarket 里的 F-Droid 源更新 GmsCore / FakeStore。
- **AppMarket 更新**：签名与官方一致，应用内「检查更新」可直接装新版，仍是系统应用。

## 六、回滚

recovery 里重新 sideload 官方完整包 `{filename}` 即可恢复原 product 分区。

## 七、校验值

```
product.img   sha256 {img_sha}  {img_size} 字节
AppMarket.apk sha256 {am_sha}  {am_size} 字节（官方原版）
CatShare.apk  sha256 {cs_sha}  {cs_size} 字节（官方原版）
```

## 八、风险提示

product 分区内容变了，`vbmeta_system` 里的 AVB 记录对不上；但 LineageOS 顶层 `vbmeta` 关闭了校验（Flags: 3），
正常不影响开机。万一开机报 dm-verity 损坏，按第六节重刷官方完整包即可恢复。
"""


def make_readme(out_dir, build, img_sha, img_size):
    am = ASSETS / "AppMarket.apk"
    cs = ASSETS / "CatShare.apk"
    txt = README_TMPL.format(
        version=build["version"], filename=build["filename"], zip_sha=build["zip_sha"] or "未知",
        img_size=img_size, img_blocks=img_size // 4096, img_sha=img_sha,
        am_sha=sha256_file(am), am_size=am.stat().st_size,
        cs_sha=sha256_file(cs), cs_size=cs.stat().st_size,
    )
    (out_dir / "使用说明.md").write_text(txt, encoding="utf-8")


def make_bundle(out_dir, zpath):
    log("打包整包 %s ..." % zpath.name)
    with zipfile.ZipFile(zpath, "w", allowZip64=True) as z:
        for f in sorted(out_dir.iterdir()):
            if f.name == "build.log":
                continue
            comp = zipfile.ZIP_STORED if f.suffix == ".img" else zipfile.ZIP_DEFLATED
            z.write(f, f.name, compress_type=comp)
    log("整包大小 %.0f MB" % (zpath.stat().st_size / 1048576))


# ---------------------------------------------------------------- OTA 整包签名（SignApk 兼容）

def _der_len(n):
    if n < 0x80:
        return bytes([n])
    b = n.to_bytes((n.bit_length() + 7) // 8, "big")
    return bytes([0x80 | len(b)]) + b


def _tlv(tag, content):
    return bytes([tag]) + _der_len(len(content)) + content


def _der_int(n):
    if n == 0:
        return _tlv(0x02, b"\x00")
    b = n.to_bytes((n.bit_length() + 8) // 8, "big")
    return _tlv(0x02, b)


def _der_oid(s):
    p = [int(x) for x in s.split(".")]
    out = bytearray([p[0] * 40 + p[1]])
    for v in p[2:]:
        st = [v & 0x7F]
        v >>= 7
        while v:
            st.append((v & 0x7F) | 0x80)
            v >>= 7
        out += bytes(reversed(st))
    return _tlv(0x06, bytes(out))


def _build_cms(cert, key, file_hash):
    """构造无 signedAttrs 的 PKCS#7 SignedData，结构与 SignApk -w 产物一致"""
    sig = key.sign(file_hash, padding.PKCS1v15(), asym_utils.Prehashed(hashes.SHA256()))
    alg_sha = _tlv(0x30, _der_oid("2.16.840.1.101.3.4.2.1") + b"\x05\x00")
    alg_rsa = _tlv(0x30, _der_oid("1.2.840.113549.1.1.1") + b"\x05\x00")
    sid = _tlv(0x30, cert.issuer.public_bytes() + _der_int(cert.serial_number))
    signer_info = _tlv(0x30, _der_int(1) + sid + alg_sha + alg_rsa + _tlv(0x04, sig))
    signed_data = _tlv(0x30, _der_int(1) + _tlv(0x31, alg_sha) +
                       _tlv(0x30, _der_oid("1.2.840.113549.1.7.1")) +
                       _tlv(0xA0, cert.public_bytes(serialization.Encoding.DER)) +
                       _tlv(0x31, signer_info))
    return _tlv(0x30, _der_oid("1.2.840.113549.1.7.2") + _tlv(0xA0, signed_data))


def sign_ota_zip(in_path, out_path, cert_path=OTA_CERT, key_path=OTA_KEY):
    """SignApk -w 等价的整文件签名：RSA PKCS#1 v1.5(SHA-256) 签 zip 去掉最后 2 字节后的全部内容，
    签名放在 zip comment 里（recovery verify_file / RecoverySystem.verifyPackage 读取方式）。"""
    in_size = os.path.getsize(in_path)
    h = hashlib.sha256()
    signed_len = in_size - 2
    with open(in_path, "rb") as f:
        f.seek(in_size - 2)
        if f.read() != b"\x00\x00":
            raise RuntimeError("待签 zip 末尾不是空 comment")
        f.seek(0)
        remain = signed_len
        while remain > 0:
            c = f.read(min(1 << 22, remain))
            if not c:
                raise RuntimeError("读取 zip 失败")
            h.update(c)
            remain -= len(c)
    cert = x509.load_pem_x509_certificate(Path(cert_path).read_bytes())
    key = serialization.load_pem_private_key(Path(key_path).read_bytes(), password=None)
    cms = _build_cms(cert, key, h.digest())
    msg = b"signed by SignApk\x00"
    comment_size = len(msg) + len(cms) + 6
    if comment_size > 0xFFFF:
        raise RuntimeError("签名 comment 过长")
    sig_start = comment_size - len(msg)
    footer = struct.pack("<H", sig_start) + b"\xff\xff" + struct.pack("<H", comment_size)
    block = msg + cms + footer
    if b"PK\x05\x06" in block:
        raise RuntimeError("签名块里意外出现 EOCD 魔数")
    with open(in_path, "rb") as src, open(out_path, "wb") as dst:
        remain = signed_len
        while remain > 0:
            c = src.read(min(1 << 22, remain))
            if not c:
                raise RuntimeError("复制 zip 失败")
            dst.write(c)
            remain -= len(c)
        dst.write(struct.pack("<H", comment_size))
        dst.write(block)
    return comment_size, len(cms)


def _read_tlv(buf, pos):
    tag = buf[pos]
    pos += 1
    l = buf[pos]
    pos += 1
    if l & 0x80:
        n = l & 0x7F
        l = int.from_bytes(buf[pos:pos + n], "big")
        pos += n
    return tag, buf[pos:pos + l], pos + l


def verify_ota_zip(path, cert_path=OTA_CERT):
    """按 Lineage recovery otautil/verifier.cpp verify_file() 的逻辑自检签名"""
    size = os.path.getsize(path)
    with open(path, "rb") as f:
        f.seek(size - 6)
        footer = f.read(6)
        if footer[2] != 0xFF or footer[3] != 0xFF:
            raise RuntimeError("verify: footer 非法 %s" % footer.hex())
        sig_start = footer[0] + (footer[1] << 8)
        comment_size = footer[4] + (footer[5] << 8)
        if comment_size + 2 > size or sig_start < 6 or sig_start > comment_size:
            raise RuntimeError("verify: footer 尺寸非法")
        f.seek(size - comment_size - 22)
        eocd = f.read(22)
        if eocd[:4] != b"PK\x05\x06":
            raise RuntimeError("verify: 找不到 EOCD")
        # 与官方 checks 一样，确保 EOCD 到结尾之间没有第二个 EOCD 魔数
        f.seek(size - comment_size - 22)
        tail = f.read(comment_size + 22)
        if tail.find(b"PK\x05\x06", 4) != -1:
            raise RuntimeError("verify: 注释区出现多余 EOCD")
        signed_len = size - comment_size - 2
        h = hashlib.sha256()
        remain = signed_len
        f.seek(0)
        while remain > 0:
            c = f.read(min(1 << 22, remain))
            if not c:
                raise RuntimeError("verify: 读取失败")
            h.update(c)
            remain -= len(c)
        cms_off = size - sig_start
        f.seek(cms_off)
        cms = f.read(sig_start - 6)
    # 按 verifier.cpp read_pkcs7() 的松散解析路径取 SignerInfo 里的 OCTET STRING
    tag, outer, _ = _read_tlv(cms, 0)
    if tag != 0x30:
        raise RuntimeError("verify: CMS 外层不是 SEQUENCE")
    tag, _, q = _read_tlv(outer, 0)
    if tag != 0x06:
        raise RuntimeError("verify: CMS 缺少 contentType")
    tag, app, _ = _read_tlv(outer, q)
    if tag != 0xA0:
        raise RuntimeError("verify: CMS 缺少 [0] content")
    tag, sd, _ = _read_tlv(app, 0)
    if tag != 0x30:
        raise RuntimeError("verify: SignedData 不是 SEQUENCE")
    t, _, q = _read_tlv(sd, 0)
    t, _, q = _read_tlv(sd, q)
    t, _, q = _read_tlv(sd, q)
    while True:
        t = sd[q]
        if (t & 0xE0) != 0xA0:
            break
        t, _, q = _read_tlv(sd, q)
    if sd[q] != 0x31:
        raise RuntimeError("verify: 找不到 SignerInfos SET")
    t, sigset, _ = _read_tlv(sd, q)
    t, si, _ = _read_tlv(sigset, 0)
    if t != 0x30:
        raise RuntimeError("verify: SignerInfo 不是 SEQUENCE")
    t, _, q = _read_tlv(si, 0)       # version
    t, _, q = _read_tlv(si, q)       # sid
    t, _, q = _read_tlv(si, q)       # digestAlgorithm
    t, _, q = _read_tlv(si, q)       # digestEncryptionAlgorithm
    t, sigval, _ = _read_tlv(si, q)
    if t != 0x04:
        raise RuntimeError("verify: SignerInfo 缺少签名 OCTET STRING")
    cert = x509.load_pem_x509_certificate(Path(cert_path).read_bytes())
    cert.public_key().verify(sigval, h.digest(), padding.PKCS1v15(), asym_utils.Prehashed(hashes.SHA256()))
    return True


# ---------------------------------------------------------------- recovery.img 改造（ramdisk 增加受信任证书）

def _lz4_legacy_decompress(data):
    if data[:4] != b"\x02\x21\x4c\x18":
        raise RuntimeError("ramdisk 不是 LZ4 legacy 格式")
    out = bytearray()
    off = 4
    while off < len(data):
        sz = struct.unpack("<I", data[off:off + 4])[0]
        off += 4
        if sz == 0:
            break
        out += lz4.block.decompress(data[off:off + sz], uncompressed_size=8 * 1024 * 1024)
        off += sz
    if off != len(data):
        raise RuntimeError("LZ4 legacy 数据长度异常")
    return bytes(out)


def _lz4_legacy_compress(data, block=8 * 1024 * 1024):
    out = bytearray(b"\x02\x21\x4c\x18")
    for i in range(0, len(data), block):
        c = lz4.block.compress(data[i:i + block], store_size=False, compression=9)
        out += struct.pack("<I", len(c)) + c
    return bytes(out)


def _cpio_parse(data):
    off = 0
    entries = []
    while True:
        if data[off:off + 6] != b"070701":
            raise RuntimeError("cpio 头非法 @%d" % off)
        hdr = data[off:off + 110]
        f = [int(hdr[6 + i * 8:6 + (i + 1) * 8], 16) for i in range(13)]
        namesize = f[11]
        size = f[6]
        name = data[off + 110:off + 110 + namesize - 1].decode("utf-8")
        off = (off + 110 + namesize + 3) & ~3
        body = data[off:off + size]
        off = (off + size + 3) & ~3
        entries.append((f, name, body))
        if name == "TRAILER!!!":
            break
    return entries, off


def _cpio_write(entries):
    out = bytearray()
    for f, name, body in entries:
        nb = name.encode() + b"\x00"
        hdr = b"070701" + b"".join(b"%08x" % v for v in [
            f[0], f[1], f[2], f[3], f[4], f[5], len(body), f[7], f[8], f[9], f[10], len(nb), 0])
        out += hdr + nb
        out += b"\x00" * ((-len(out)) % 4)
        out += body
        out += b"\x00" * ((-len(out)) % 4)
    out += b"\x00" * ((-len(out)) % 512)
    return bytes(out)


def add_cert_to_otacerts(zip_bytes, cert_pem, name="mods.x509.pem"):
    zin = zipfile.ZipFile(io.BytesIO(zip_bytes))
    items = [(i.filename, zin.read(i.filename)) for i in zin.infolist()]
    names = [n for n, _ in items]
    if name not in names:
        items.append((name, cert_pem))
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for n, d in items:
            zi = zipfile.ZipInfo(n, date_time=(2008, 1, 1, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(zi, d)
    return buf.getvalue()


def patch_recovery_image(orig_path, out_path, cert_path=OTA_CERT):
    """把 mods.x509.pem 塞进 recovery ramdisk 的 /system/etc/security/otacerts.zip，
    重新 LZ4 legacy 压缩并重拼 boot img（更新 ramdisk_size / recovery_dtbo_offset）。"""
    data = Path(orig_path).read_bytes()
    page = struct.unpack("<I", data[36:40])[0]
    ksize = struct.unpack("<I", data[8:12])[0]
    rsize = struct.unpack("<I", data[16:20])[0]
    dtbo_size, dtbo_off, _hdr_size, dtb_size, _dtb_addr = struct.unpack("<IQIIQ", data[1632:1660])
    koff = page
    roff = koff + (ksize + page - 1) // page * page
    kernel = data[koff:koff + ksize]
    ramdisk = data[roff:roff + rsize]
    cpio = _lz4_legacy_decompress(ramdisk)
    entries, _used = _cpio_parse(cpio)
    cert_pem = Path(cert_path).read_bytes()
    new_entries = []
    hit = False
    for f, name, body in entries:
        if name == "system/etc/security/otacerts.zip":
            body = add_cert_to_otacerts(body, cert_pem)
            hit = True
        new_entries.append((f, name, body))
    if not hit:
        raise RuntimeError("recovery ramdisk 里找不到 system/etc/security/otacerts.zip")
    new_cpio = _cpio_write(new_entries)
    new_ramdisk = _lz4_legacy_compress(new_cpio)
    new_dtbo_off = roff + (len(new_ramdisk) + page - 1) // page * page
    new_dtb_off = new_dtbo_off + (dtbo_size + page - 1) // page * page
    dtbo = data[dtbo_off:dtbo_off + dtbo_size] if dtbo_size else b""
    dtb_off_orig = dtbo_off + (dtbo_size + page - 1) // page * page
    dtb = data[dtb_off_orig:dtb_off_orig + dtb_size] if dtb_size else b""
    total = max(len(data), new_dtb_off + dtb_size)
    hdr = bytearray(data[:page])
    struct.pack_into("<I", hdr, 16, len(new_ramdisk))
    struct.pack_into("<Q", hdr, 1636, new_dtbo_off)
    out = bytearray(total)
    out[:page] = hdr
    out[koff:koff + ksize] = kernel
    out[roff:roff + len(new_ramdisk)] = new_ramdisk
    if dtbo_size:
        out[new_dtbo_off:new_dtbo_off + dtbo_size] = dtbo
    if dtb_size:
        out[new_dtb_off:new_dtb_off + dtb_size] = dtb
    Path(out_path).write_bytes(bytes(out))
    # 自检：重新解一遍
    chk = Path(out_path).read_bytes()
    chk_rsize = struct.unpack("<I", chk[16:20])[0]
    chk_rd = _lz4_legacy_decompress(chk[roff:roff + chk_rsize])
    chk_entries, _ = _cpio_parse(chk_rd)
    names = [n for _, n, _ in chk_entries if n.endswith("otacerts.zip")]
    if "system/etc/security/otacerts.zip" not in names:
        raise RuntimeError("recovery 自检失败")
    log("recovery.img 改造完成：ramdisk %d → %d 字节，dtbo 偏移 %d → %d" % (
        rsize, len(new_ramdisk), dtbo_off, new_dtbo_off))
    return len(new_ramdisk)


# ---------------------------------------------------------------- system.img 改造（trusted otacerts + OTA 公钥）

def build_system_image(raw_img, out_img, sel_file, cert_path=OTA_CERT):
    img = WORK / "system-work.img"
    log("复制原始 system.img 到工作副本 ...")
    shutil.copyfile(raw_img, img)
    old = WORK / "sys-otacerts-old.zip"
    new = WORK / "sys-otacerts-new.zip"
    old.unlink(missing_ok=True)
    debugfs(img, "dump /etc/security/otacerts.zip %s" % old)
    if not old.is_file():
        raise RuntimeError("system.img 里找不到 /etc/security/otacerts.zip")
    new.write_bytes(add_cert_to_otacerts(old.read_bytes(), Path(cert_path).read_bytes()))
    cmds = [
        "rm /etc/security/otacerts.zip",
        "write %s /etc/security/otacerts.zip" % new,
        "sif /etc/security/otacerts.zip uid 0",
        "sif /etc/security/otacerts.zip gid 0",
        "sif /etc/security/otacerts.zip mode 0100644",
        "ea_set -f %s /etc/security/otacerts.zip security.selinux" % sel_file,
    ]
    cmdfile = WORK / "system-debugfs.cmds"
    cmdfile.write_text("\n".join(cmds) + "\n", encoding="utf-8")
    log("debugfs 改写 system.img /etc/security/otacerts.zip ...")
    p = run(["debugfs", "-w", "-f", str(cmdfile), str(img)], check=False)
    if p.returncode != 0:
        raise RuntimeError("system.img debugfs 失败: %s" % (p.stdout + p.stderr)[-1500:])
    log("e2fsck -fy system.img ...")
    p = run(["e2fsck", "-fy", str(img)], check=False)
    if p.returncode not in (0, 1):
        raise RuntimeError("system e2fsck -fy 失败(%d): %s" % (p.returncode, (p.stdout + p.stderr)[-1500:]))
    log("e2fsck -fn system.img ...")
    p = run(["e2fsck", "-fn", str(img)], check=False)
    if p.returncode != 0:
        raise RuntimeError("system e2fsck -fn 不干净: %s" % (p.stdout + p.stderr)[-1500:])
    # 验证
    chk = WORK / "sys-otacerts-check.zip"
    chk.unlink(missing_ok=True)
    debugfs(img, "dump /etc/security/otacerts.zip %s" % chk)
    z = zipfile.ZipFile(chk)
    if "mods.x509.pem" not in z.namelist():
        raise RuntimeError("验证失败: system otacerts.zip 缺少 mods.x509.pem")
    st = debugfs(img, "stat /etc/security/otacerts.zip").stdout
    if "Mode:  0644" not in st:
        raise RuntimeError("验证失败: system otacerts.zip 权限异常:\n%s" % st)
    ea = debugfs(img, "ea_list /etc/security/otacerts.zip").stdout
    if "security.selinux" not in ea or "(26)" not in ea:
        raise RuntimeError("验证失败: system otacerts.zip SELinux xattr 异常:\n%s" % ea)
    os.chmod(img, 0o644)
    os.replace(img, out_img)
    log("system.img 改造完成，落地 %s" % out_img)


# ---------------------------------------------------------------- OTA zip 重打包

def brotli_compress_file(src, dst, quality=9):
    c = brotli.Compressor(quality=quality, lgwin=24)
    with open(src, "rb") as f, open(dst, "wb") as o:
        while True:
            chunk = f.read(8 * 1024 * 1024)
            if not chunk:
                break
            out = c.process(chunk)
            if out:
                o.write(out)
        o.write(c.finish())


def write_transfer_list(blocks, path):
    lines = ["4", str(blocks), "0", "0"]
    for s in range(0, blocks, 1024):
        lines.append("new 2,%d,%d" % (s, min(s + 1024, blocks)))
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")


def build_ota_zip(src_zip, out_zip, replacements, cert_pem):
    """按原官方 zip 的条目顺序/压缩方式复制，替换指定的条目并重写 otacert。"""
    src_zip = Path(src_zip)
    out_zip = Path(out_zip)
    repl = {k: Path(v) for k, v in replacements.items()}
    log("重打包 OTA zip: %s" % out_zip.name)
    with zipfile.ZipFile(src_zip) as zin, zipfile.ZipFile(out_zip, "w", allowZip64=True) as zout:
        total = len(zin.infolist())
        for idx, info in enumerate(zin.infolist()):
            name = info.filename
            zi = zipfile.ZipInfo(name, date_time=info.date_time)
            zi.compress_type = info.compress_type
            zi.external_attr = info.external_attr
            zi.internal_attr = info.internal_attr
            zi.create_system = info.create_system
            if name in repl:
                p = repl[name]
                if info.compress_type == zipfile.ZIP_STORED:
                    zi.file_size = p.stat().st_size
                    with open(p, "rb") as s, zout.open(zi, "w") as d:
                        shutil.copyfileobj(s, d, 4 * 1024 * 1024)
                else:
                    zout.write(p, name, compress_type=info.compress_type)
                log("  [%d/%d] 替换 %s (%.0f MB)" % (idx + 1, total, name, p.stat().st_size / 1048576))
            elif name == "META-INF/com/android/otacert":
                zi.compress_type = zipfile.ZIP_DEFLATED if info.compress_type else zipfile.ZIP_STORED
                zout.writestr(zi, cert_pem)
                log("  [%d/%d] 替换 %s" % (idx + 1, total, name))
            else:
                with zin.open(info) as s, zout.open(zi, "w") as d:
                    shutil.copyfileobj(s, d, 4 * 1024 * 1024)
    log("OTA zip 重打包完成: %.0f MB" % (os.path.getsize(out_zip) / 1048576))


# ---------------------------------------------------------------- GitHub 发布

def _github_token():
    tok = os.environ.get("GITHUB_TOKEN", "").strip()
    if not tok and TOKEN_FILE.is_file():
        tok = TOKEN_FILE.read_text(encoding="utf-8").strip()
    return tok


def github_api(method, url, token, body=None, timeout=90):
    data = None
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "gauguin-ota-builder",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if token:
        headers["Authorization"] = "Bearer " + token
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw = r.read()
            ct = r.headers.get("Content-Type", "")
            return r.status, (json.loads(raw) if raw and "json" in ct else raw)
    except urllib.error.HTTPError as e:
        raw = e.read()
        try:
            parsed = json.loads(raw)
        except Exception:
            parsed = raw.decode("utf-8", "replace")
        return e.code, parsed


def github_ensure_repo(token):
    base = "https://api.github.com/repos/%s/%s" % (GITHUB_OWNER, GITHUB_REPO)
    st, data = github_api("GET", base, token)
    if st == 200:
        if isinstance(data, dict) and data.get("private"):
            raise RuntimeError("仓库 %s/%s 是私有的，手机无法匿名读取 ota.json，请改为 public" % (GITHUB_OWNER, GITHUB_REPO))
        return data
    if st != 404:
        raise RuntimeError("查询仓库失败 HTTP %s: %s" % (st, str(data)[:300]))
    log("仓库不存在，创建 public 仓库 %s/%s ..." % (GITHUB_OWNER, GITHUB_REPO))
    st, data = github_api("POST", "https://api.github.com/user/repos", token, {
        "name": GITHUB_REPO,
        "description": "LineageOS 24.0 microG (gauguin) 自动改造 OTA 包：AppMarket 替换 F-Droid + CatShare + 自签 OTA",
        "private": False,
        "auto_init": True,
        "has_issues": False,
        "has_wiki": False,
    })
    if st not in (200, 201):
        raise RuntimeError("创建仓库失败 HTTP %s: %s（可先在 GitHub 网页手动建 public 仓库 %s）" % (
            st, str(data)[:300], GITHUB_REPO))
    return data


def github_create_release(token, tag, name, body_text):
    base = "https://api.github.com/repos/%s/%s/releases" % (GITHUB_OWNER, GITHUB_REPO)
    st, data = github_api("POST", base, token, {
        "tag_name": tag, "name": name, "body": body_text, "draft": False, "prerelease": False,
    })
    if st == 422:
        st2, data2 = github_api("GET", base + "/tags/" + urllib.parse.quote(tag), token)
        if st2 == 200:
            return data2
    if st not in (200, 201):
        raise RuntimeError("创建 Release 失败 HTTP %s: %s" % (st, str(data)[:300]))
    return data


def github_upload_asset(token, release, asset_path):
    """用 curl -T 流式上传大文件（resumable/不占内存）"""
    upload_url = release["upload_url"].split("{")[0]
    url = upload_url + "?" + urllib.parse.urlencode({"name": asset_path.name})
    cfg = ROOT / ".curl_upload.cfg"
    cfg.write_text(
        'header = "Authorization: Bearer %s"\n'
        'header = "Content-Type: application/zip"\n'
        'header = "Content-Length: %d"\n' % (token, asset_path.stat().st_size),
        encoding="utf-8")
    os.chmod(cfg, 0o600)
    log("上传 %s (%.0f MB) 到 GitHub Release ..." % (asset_path.name, asset_path.stat().st_size / 1048576))
    t0 = time.time()
    try:
        p = subprocess.run(
            ["curl", "-sS", "-L", "--fail-with-body", "-X", "POST", "-K", str(cfg),
             "-T", str(asset_path), url],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    finally:
        cfg.unlink(missing_ok=True)
    if p.returncode != 0:
        raise RuntimeError("上传 asset 失败(curl %d): %s" % (p.returncode, (p.stdout + p.stderr)[-800:]))
    try:
        data = json.loads(p.stdout)
    except Exception:
        raise RuntimeError("上传 asset 返回异常: %s" % p.stdout[:500])
    if data.get("state") != "uploaded":
        raise RuntimeError("上传 asset 未完成: %s" % str(data)[:500])
    log("上传完成，用时 %.0f 秒" % (time.time() - t0))
    return data


def github_put_file(token, path, text, message):
    url = "https://api.github.com/repos/%s/%s/contents/%s" % (GITHUB_OWNER, GITHUB_REPO, path)
    sha = None
    st, data = github_api("GET", url + "?ref=" + urllib.parse.quote(GITHUB_BRANCH), token)
    if st == 200 and isinstance(data, dict):
        sha = data.get("sha")
    elif st not in (404,):
        raise RuntimeError("读取 %s 失败 HTTP %s: %s" % (path, st, str(data)[:300]))
    body = {
        "message": message,
        "content": base64.b64encode(text.encode("utf-8")).decode("ascii"),
        "branch": GITHUB_BRANCH,
    }
    if sha:
        body["sha"] = sha
    st, data = github_api("PUT", url, token, body)
    if st not in (200, 201):
        raise RuntimeError("写入 %s 失败 HTTP %s: %s" % (path, st, str(data)[:300]))
    return data


def parse_ota_metadata(zf):
    txt = zf.read("META-INF/com/android/metadata").decode("utf-8", "replace")
    meta = {}
    for ln in txt.splitlines():
        if "=" in ln:
            k, v = ln.split("=", 1)
            meta[k.strip()] = v.strip()
    return meta


def make_ota_json(ts, version, filename, sha256, size, patch_level, sdk_level):
    tag = "ota-" + version.split("-")[1] if "-" in version else "ota"
    entry = [{
        "datetime": int(ts),
        "type": "microG",
        "version": version,
        "files": [{
            "filename": filename,
            "os_patch_level": patch_level,
            "os_sdk_level": int(sdk_level),
            "sha256": sha256,
            "size": int(size),
            "url": "https://github.com/%s/%s/releases/download/%s/%s" % (
                GITHUB_OWNER, GITHUB_REPO, tag, urllib.parse.quote(filename)),
        }],
    }]
    return entry


def publish_to_github(token, ota_zip_path, ota_entry, tag, release_name, release_body):
    github_ensure_repo(token)
    rel = github_create_release(token, tag, release_name, release_body)
    asset = None
    for a in rel.get("assets", []):
        if a.get("name") == ota_zip_path.name:
            asset = a
            break
    if asset is not None and asset.get("state") == "uploaded" and asset.get("size") == ota_zip_path.stat().st_size:
        log("Release 里已有同名同大小 asset，跳过上传")
    else:
        if asset is not None:
            log("删除旧的同名 asset ...")
            github_api("DELETE", asset["url"], token)
        github_upload_asset(token, rel, ota_zip_path)
    # 先确保 Release 资产已经上传完成，最后才更新 ota.json（避免手机先看到清单但下载 404）
    github_put_file(token, OTA_JSON_PATH, json.dumps(ota_entry, ensure_ascii=False, indent=2) + "\n",
                    "OTA manifest: %s" % release_name)
    url = "https://github.com/%s/%s/releases/download/%s/%s" % (
        GITHUB_OWNER, GITHUB_REPO, tag, urllib.parse.quote(ota_zip_path.name))
    log("ota.json 已更新: %s" % UPDATER_URI)
    return rel.get("html_url", ""), url


# ---------------------------------------------------------------- 主流程

def load_state():
    if STATE.exists():
        try:
            return json.loads(STATE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {}


def main():
    ap = argparse.ArgumentParser(description="LineageOS 24.0 microG gauguin 自动改造 + OTA 发布")
    ap.add_argument("--check", action="store_true", help="只检查是否有更新，不下载不构建")
    ap.add_argument("--force", action="store_true", help="即使已经构建过也重新构建")
    ap.add_argument("--threads", type=int, default=16, help="下载线程数（默认 16）")
    ap.add_argument("--source-zip", help="使用本地已有官方 OTA zip（离线/测试）")
    ap.add_argument("--keep-zip", action="store_true", help="构建后保留下载的官方 zip")
    ap.add_argument("--keep-work", action="store_true", help="构建后保留 work/ 中间文件")
    ap.add_argument("--no-upload", action="store_true", help="只构建，不推送 GitHub")
    ap.add_argument("--quality", type=int, default=9, help="brotli 压缩级别（默认 9）")
    args = ap.parse_args()

    WORK.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    for p in (OTA_KEY, OTA_CERT):
        if not p.is_file():
            raise RuntimeError("缺少 OTA 签名文件: %s" % p)

    with open(LOCK, "w") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)

        latest = fetch_latest()
        sha = fetch_sha256(latest["filename"])
        state = load_state()
        already = (state.get("version") == latest["version"] and state.get("build") == latest["date"]
                   and bool(state.get("ota_sha256")) and bool(state.get("ota_url"))
                   and (not sha or not state.get("source_sha256") or state.get("source_sha256") == sha))
        info = {
            "latest_version": latest["version"],
            "latest_build": latest["date"],
            "latest_file": latest["filename"],
            "latest_sha256": sha,
            "already_built": already,
            "update_available": not already,
            "state_build": state.get("build"),
            "state_ota": state.get("ota_zip"),
            "state_ota_url": state.get("ota_url"),
        }
        print("STATUS " + json.dumps(info, ensure_ascii=False), flush=True)

        if args.check:
            return 0
        if already and not args.force:
            token = _github_token()
            ota_existing = Path(state.get("ota_zip") or "")
            out_existing = Path(state.get("output_dir") or "")
            if (token and not args.no_upload and not state.get("pushed")
                    and ota_existing.is_file() and (out_existing / "ota.json").is_file()):
                # 已经构建好但上次缺 token 没推：直接补传，不重构建
                ota_entry = json.loads((out_existing / "ota.json").read_text(encoding="utf-8"))
                version = "%s-%s-microG-gauguin" % (state.get("version"), state.get("build"))
                tag = "ota-" + str(state.get("build", ""))
                rel_url, ota_url = publish_to_github(
                    token, ota_existing, ota_entry, tag,
                    "LineageOS %s mod OTA" % version,
                    "LineageOS %s (microG, gauguin) 改造 OTA + 自签整包" % version)
                state["pushed"] = True
                state["ota_url"] = ota_url
                state["release_url"] = rel_url
                state["released_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
                STATE.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
                log("补传完成: %s" % rel_url)
                print("PUBLISHED " + json.dumps(state, ensure_ascii=False), flush=True)
                return 0
            log("已是最新（%s），无需构建。" % latest["date"])
            return 0

        # ---- 获取官方 ROM
        if args.source_zip:
            zip_path = Path(args.source_zip).expanduser().resolve()
            if not zip_path.is_file():
                raise RuntimeError("--source-zip 不存在: %s" % zip_path)
            log("使用本地 ROM: %s" % zip_path)
        else:
            zip_path = WORK / latest["filename"]
            if not (zip_path.is_file() and (not sha or sha256_file(zip_path) == sha)):
                download(latest["url"], zip_path, sha, args.threads)

        zsha = sha256_file(zip_path)
        if sha and zsha != sha:
            raise RuntimeError("ROM sha256 不匹配! 期望 %s 实际 %s" % (sha, zsha))
        build = dict(latest)
        build["zip_sha"] = zsha
        build["zip_path"] = zip_path

        with zipfile.ZipFile(zip_path) as zf:
            names = set(zf.namelist())
            meta = parse_ota_metadata(zf)
            log("官方 metadata: post-timestamp=%s patch=%s sdk=%s" % (
                meta.get("post-timestamp"), meta.get("post-security-patch-level"), meta.get("post-sdk-level")))
            ts = int(meta.get("post-timestamp") or 0)
            patch_level = meta.get("post-security-patch-level") or ""
            sdk_level = int(meta.get("post-sdk-level") or 0)
            dev = (meta.get("pre-device") or "").split(",")[0]
            if dev != "gauguin":
                raise RuntimeError("zip pre-device=%r 不是 gauguin" % dev)

            # ---- 解包 product.img / system.img
            raw_product = WORK / "product-raw.img"
            raw_system = WORK / "system-raw.img"
            for r in (raw_product, raw_system):
                r.unlink(missing_ok=True)
            log("解包 product.img ...")
            sdat2img_from_zip(zf, "product.transfer.list", "product.new.dat.br", raw_product)
            log("解包 system.img ...")
            system_blocks = sdat2img_from_zip(zf, "system.transfer.list", "system.new.dat.br", raw_system)
            product_blocks = raw_product.stat().st_size // 4096
            # 提取 recovery.img
            rec_orig = WORK / "recovery-orig.img"
            rec_orig.unlink(missing_ok=True)
            with zf.open("recovery.img") as s, open(rec_orig, "wb") as d:
                shutil.copyfileobj(s, d, 1 << 20)
        for p, label in ((raw_product, "product"), (raw_system, "system")):
            with open(p, "rb") as f:
                f.seek(0x438)
                if int.from_bytes(f.read(2), "little") != 0xEF53:
                    raise RuntimeError("解出的 %s.img 不是 ext4" % label)

        # ---- 改写分区镜像
        out_dir = OUT / latest["date"]
        out_dir.mkdir(parents=True, exist_ok=True)
        sel_file = WORK / "sel.bin"
        sel_file.write_bytes(SEL_BYTES)

        product_img = out_dir / "product.img"
        log("改造 product.img（F-Droid→AppMarket/CatShare + updater.uri）...")
        build_product_image(raw_product, product_img, sel_file, updater_uri=UPDATER_URI)
        os.chmod(product_img, 0o644)
        if product_img.stat().st_size != product_blocks * 4096:
            raise RuntimeError("product.img 尺寸异常")
        product_sha = sha256_file(product_img)
        log("product.img sha256 = %s" % product_sha)

        system_img = out_dir / "system.img"
        log("改造 system.img（受信任 otacerts 加 mods 证书）...")
        build_system_image(raw_system, system_img, sel_file)
        if system_img.stat().st_size != system_blocks * 4096:
            raise RuntimeError("system.img 尺寸异常")
        system_sha = sha256_file(system_img)
        log("system.img sha256 = %s" % system_sha)

        recovery_img = out_dir / "recovery.img"
        log("改造 recovery.img（ramdisk otacerts 加 mods 证书）...")
        patch_recovery_image(rec_orig, recovery_img)
        os.chmod(recovery_img, 0o644)
        recovery_sha = sha256_file(recovery_img)
        log("recovery.img sha256 = %s" % recovery_sha)

        raw_product.unlink(missing_ok=True)
        raw_system.unlink(missing_ok=True)

        # ---- 重新生成 product/system 的 .new.dat.br + transfer.list
        product_br = WORK / "product.new.dat.br"
        system_br = WORK / "system.new.dat.br"
        product_tl = WORK / "product.transfer.list"
        system_tl = WORK / "system.transfer.list"
        log("brotli 并行压缩 product.img / system.img (q=%d) ..." % args.quality)
        t0 = time.time()
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(max_workers=2) as ex:
            f1 = ex.submit(brotli_compress_file, str(product_img), str(product_br), args.quality)
            f2 = ex.submit(brotli_compress_file, str(system_img), str(system_br), args.quality)
            f1.result()
            f2.result()
        log("压缩完成: product %.0f MB / system %.0f MB，共 %.0f 秒" % (
            product_br.stat().st_size / 1048576, system_br.stat().st_size / 1048576, time.time() - t0))
        write_transfer_list(product_blocks, product_tl)
        write_transfer_list(system_blocks, system_tl)
        patch_dat = WORK / "empty.patch.dat"
        patch_dat.write_bytes(b"")

        # ---- 重打包 + 整包签名
        ota_name = "lineage-%s-%s-microG-gauguin-mod-ota.zip" % (TRACK_VERSION, latest["date"])
        ota_unsigned = WORK / "ota-unsigned.zip"
        ota_zip = out_dir / ota_name
        build_ota_zip(zip_path, ota_unsigned, {
            "product.new.dat.br": product_br,
            "product.transfer.list": product_tl,
            "product.patch.dat": patch_dat,
            "system.new.dat.br": system_br,
            "system.transfer.list": system_tl,
            "system.patch.dat": patch_dat,
        }, OTA_CERT.read_bytes())
        log("整包签名（自签 OTA 证书）...")
        sign_ota_zip(ota_unsigned, ota_zip)
        ota_unsigned.unlink(missing_ok=True)
        for f in (product_br, system_br):
            f.unlink(missing_ok=True)
        verify_ota_zip(ota_zip)
        ota_sha = sha256_file(ota_zip)
        ota_size = ota_zip.stat().st_size
        log("OTA zip 自检通过: %s (%.1f MB) sha256=%s" % (ota_zip.name, ota_size / 1048576, ota_sha))

        # ---- 生成 ota.json
        version = "%s-%s-microG-gauguin" % (TRACK_VERSION, latest["date"])
        tag = "ota-" + latest["date"]
        ota_entry = make_ota_json(ts, version, ota_name, ota_sha, ota_size, patch_level, sdk_level)
        ota_json_path = out_dir / "ota.json"
        ota_json_path.write_text(json.dumps(ota_entry, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        (out_dir / "sha256sums.txt").write_text(
            "%s  product.img\n%s  system.img\n%s  recovery.img\n%s  %s\n" % (
                product_sha, system_sha, recovery_sha, ota_sha, ota_name), encoding="utf-8")

        # ---- 首次刷机说明（fastboot flash recovery + recovery 里 sideload 本 OTA zip）
        rec_bat = out_dir / "flash_recovery.bat"
        rec_bat.write_text(
            "@echo off\r\n"
            "cd /d %%~dp0\r\n"
            "echo 进入 fastboot 并刷入改造版 recovery（只刷 recovery，128MB）...\r\n"
            "adb reboot bootloader\r\n"
            "fastboot flash recovery recovery.img\r\n"
            "fastboot reboot recovery\r\n"
            "echo 手机进入 Lineage Recovery 后，选择 Apply update -> Apply from ADB，再执行：\r\n"
            "echo   adb sideload %s\r\n"
            "pause\r\n" % ota_name, encoding="utf-8")
        rec_sh = out_dir / "first_install.sh"
        rec_sh.write_text(
            "#!/bin/sh\n"
            "set -e\n"
            "adb reboot bootloader\n"
            "fastboot flash recovery recovery.img\n"
            "fastboot reboot recovery\n"
            "echo '在手机 recovery 里选 Apply update -> Apply from ADB，然后回车继续'\n"
            "read x\n"
            "adb sideload %s\n" % ota_name, encoding="utf-8")
        os.chmod(rec_sh, 0o755)
        (out_dir / "首次刷入说明.md").write_text(FIRST_INSTALL_TMPL.format(
            version=version, ota_name=ota_name, ota_sha=ota_sha, ota_size=ota_size,
            recovery_sha=recovery_sha, product_sha=product_sha, system_sha=system_sha,
            updater_uri=UPDATER_URI, owner=GITHUB_OWNER, repo=GITHUB_REPO, tag=tag,
        ), encoding="utf-8")

        # ---- 推送 GitHub（Release 上传 zip + 更新 ota.json）
        token = _github_token()
        rel_url = ""
        ota_url = ota_entry[0]["files"][0]["url"]
        pushed = False
        if args.no_upload:
            log("--no-upload：跳过 GitHub 推送")
        elif not token:
            log("未找到 GitHub token（%s 或环境变量 GITHUB_TOKEN），跳过推送" % TOKEN_FILE)
        else:
            rel_url, ota_url = publish_to_github(
                token, ota_zip, ota_entry, tag,
                "LineageOS %s mod OTA" % version,
                "LineageOS %s (microG, gauguin) 改造 OTA：\n\n"
                "- 删除 F-Droid，内置 AppMarket（静默安装）+ CatShare\n"
                "- 内嵌自签 OTA 信任证书与 lineage.updater.uri\n"
                "- 校验：sha256 %s\n" % (version, ota_sha))
            pushed = True

        # ---- 清理临时大文件
        rec_orig.unlink(missing_ok=True)
        if not args.keep_zip and not args.source_zip:
            zip_path.unlink(missing_ok=True)

        new_state = {
            "version": latest["version"],
            "build": latest["date"],
            "source_file": latest["filename"],
            "source_sha256": zsha,
            "product_sha256": product_sha,
            "system_sha256": system_sha,
            "recovery_sha256": recovery_sha,
            "ota_zip": str(ota_zip),
            "ota_sha256": ota_sha,
            "ota_size": ota_size,
            "ota_url": ota_url,
            "release_url": rel_url,
            "updater_uri": UPDATER_URI,
            "pushed": pushed,
            "built_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "output_dir": str(out_dir),
        }
        STATE.write_text(json.dumps(new_state, ensure_ascii=False, indent=2), encoding="utf-8")
        log("完成: %s" % ota_zip)
        print("BUILT " + json.dumps(new_state, ensure_ascii=False), flush=True)
        if not pushed:
            print("PENDING_UPLOAD %s" % json.dumps({
                "ota_zip": str(ota_zip), "ota_sha256": ota_sha, "size": ota_size,
                "tag": tag, "version": version, "token_file": str(TOKEN_FILE),
            }, ensure_ascii=False), flush=True)
        return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:
        log("错误: %s" % e)
        print("FAILED %s" % e, flush=True)
        sys.exit(1)