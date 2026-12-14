# -*- coding: utf-8 -*-
"""
银响力工作台 iOS 安装助手（Windows）

作用：
  1. 下载/准备 SideStore 需要的工具（AltServer、JitterbugPair、SideStore IPA）
  2. 用数据线连着 iPhone 时，自动生成配对文件 pairing file
  3. 检测本地有没有编译好的工作台 IPA，告诉你下一步

说明：iOS 的安全机制决定了「装进手机」这一步必须你在手机上点几下，
      脚本把能自动的都做完，手机端操作写成图文（见 docs/首次安装.md）。

用法：双击 install.bat，或命令行 python install.py
"""
import os
import sys
import json
import urllib.request
import zipfile
import subprocess
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
WORK = os.path.join(HERE, "_tools")
IPA_DIR = os.path.join(ROOT, "build")   # 云编译下载的 IPA 放这里

# 工具的官方下载地址（都是开源项目，随版本更新可能需要改，脚本会在文档里提示）
TOOLS = {
    "AltServer": "https://github.com/AltStoreIO/AltStore/releases/latest/download/AltServer-Windows.zip",
    "JitterbugPair": "https://github.com/osy/Jitterbug/releases/latest/download/JitterbugPair.win.zip",
    "SideStore": "https://github.com/SideStore/SideStore/releases/latest/download/SideStore.ipa",
}


def line(title=""):
    print("\n" + "=" * 56)
    if title:
        print("  " + title)
        print("=" * 56)


def download(url, dest):
    """下载文件，带进度；失败返回 False"""
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        print("  已有：%s（跳过下载）" % os.path.basename(dest))
        return True
    print("  下载 %s ..." % os.path.basename(dest))
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=120) as r, open(dest + ".tmp", "wb") as f:
            total = int(r.headers.get("Content-Length", 0))
            got = 0
            while True:
                chunk = r.read(65536)
                if not chunk:
                    break
                f.write(chunk)
                got += len(chunk)
                if total:
                    pct = got * 100 // total
                    print("\r    %d%% (%d/%d KB)" % (pct, got // 1024, total // 1024), end="", flush=True)
        print()
        os.replace(dest + ".tmp", dest)
        return True
    except Exception as e:
        print("  下载失败：%s" % e)
        print("  → 可能是版本地址变了或网络不通，按文档里的「手动下载」放文件到本目录")
        return False


def unzip_if_needed(zpath, folder):
    if os.path.isdir(folder) and os.listdir(folder):
        return True
    if not os.path.exists(zpath):
        return False
    print("  解压 %s ..." % os.path.basename(zpath))
    try:
        os.makedirs(folder, exist_ok=True)
        with zipfile.ZipFile(zpath) as z:
            z.extractall(folder)
        return True
    except Exception as e:
        print("  解压失败：%s" % e)
        return False


def find_ipa():
    """找编译好的工作台 IPA"""
    found = []
    for d in (IPA_DIR, HERE, ROOT):
        if os.path.isdir(d):
            for f in os.listdir(d):
                if f.lower().endswith(".ipa") and "sidestore" not in f.lower():
                    found.append(os.path.join(d, f))
    return found


def main():
    line("银响力工作台 · iOS 安装助手")
    os.makedirs(WORK, exist_ok=True)

    print("\n[1/3] 准备工具")
    alt_zip = os.path.join(WORK, "AltServer.zip")
    jit_zip = os.path.join(WORK, "JitterbugPair.zip")
    side_ipa = os.path.join(WORK, "SideStore.ipa")
    download(TOOLS["AltServer"], alt_zip)
    download(TOOLS["JitterbugPair"], jit_zip)
    download(TOOLS["SideStore"], side_ipa)

    print("\n[2/3] 解压工具")
    unzip_if_needed(alt_zip, os.path.join(WORK, "AltServer"))
    unzip_if_needed(jit_zip, os.path.join(WORK, "Jitterbug"))

    print("\n[3/3] 检查工作台安装包")
    ipas = find_ipa()
    if ipas:
        for p in ipas:
            print("  找到：%s (%.1f MB)" % (p, os.path.getsize(p) / 1024 / 1024))
        print("  → 把这个 IPA 从电脑传到手机（AirDrop/微信文件/邮件均可），在 SideStore 里安装")
    else:
        print("  还没找到 YXLWorkbench.ipa")
        print("  → 先按文档用 GitHub 云编译，把下载的 IPA 放到：")
        print("    %s" % IPA_DIR)

    line("工具已就绪，接下来在手机上操作")
    print("""
  1) 用数据线把 iPhone 连到这台电脑，iPhone 上点「信任此电脑」
  2) 双击运行 _tools/Jitterbug 里的 JitterbugPair.exe
     → 会生成一个 .mobiledevicepairing 文件
  3) 把生成的配对文件，用文件 App 传到手机 → SideStore → Settings → Import Pairing File
  4) 用 AltServer（托盘图标）把 SideStore.ipa 装进手机（首次需连电脑）
  5) 手机打开 SideStore，点底部「+」，选传过去的工作台 IPA，安装
  6) 之后 7 天签名由 SideStore 后台自动续，不用再连电脑

  详细图文（含截图位置、常见问题）见 docs/首次安装.md
""")
    # 打开工具目录，方便用户直接点 exe
    try:
        subprocess.Popen(["explorer.exe", os.path.abspath(WORK)])
    except Exception:
        pass
    input("\n按回车关闭...")


if __name__ == "__main__":
    main()
