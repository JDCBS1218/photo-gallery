# -*- coding: utf-8 -*-
"""
watcher.py — 监控照片文件夹，自动处理并更新画廊
"""
import os
import sys
import time
import json
import subprocess
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

# Windows GBK 兼容
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

SITE_DIR = Path(__file__).parent
PHOTO_SOURCE = r"E:\手机作品\江作品"
BUILD_SCRIPT = SITE_DIR / "build_gallery.py"
GIT_REPO = SITE_DIR  # GitHub Pages 仓库路径

EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".heic", ".heif"}


class PhotoHandler(FileSystemEventHandler):
    def __init__(self):
        self._debounce = {}  # path -> last event time
        self._debounce_sec = 3  # 3秒内同一文件只处理一次
        self._pending_build = False

    def on_created(self, event):
        self._handle(event)

    def on_modified(self, event):
        self._handle(event)

    def _handle(self, event):
        if event.is_directory:
            return

        ext = Path(event.src_path).suffix.lower()
        if ext not in EXTENSIONS:
            return

        now = time.time()
        path = event.src_path
        last = self._debounce.get(path, 0)

        if now - last < self._debounce_sec:
            return  # 防抖

        self._debounce[path] = now

        # 等文件写完（大文件复制需要时间）
        time.sleep(2)

        print(f"\n📸 检测到新照片: {Path(path).name}")
        self._trigger_build()

    def _trigger_build(self):
        if self._pending_build:
            return
        self._pending_build = True

        print("  正在处理并更新画廊...")
        try:
            result = subprocess.run(
                [sys.executable, str(BUILD_SCRIPT)],
                capture_output=True, text=True, timeout=120
            )
            print(result.stdout)
            if result.stderr:
                print(f"  ⚠️  {result.stderr}")
            print("  ✅ 画廊已更新")
        except subprocess.TimeoutExpired:
            print("  ⚠️  处理超时")
        except Exception as e:
            print(f"  ❌ 处理失败: {e}")

        self._pending_build = False
        self._auto_git_push()

    def _auto_git_push(self):
        """自动提交并推送到 GitHub"""
        try:
            os.chdir(GIT_REPO)
            # 检查是否有 git 仓库
            result = subprocess.run(
                ["git", "status", "--porcelain"],
                capture_output=True, text=True, timeout=10
            )
            if not result.stdout.strip():
                return  # 没有变更

            print("  📤 推送到 GitHub Pages...")
            subprocess.run(["git", "add", "."], capture_output=True, timeout=10)
            subprocess.run(
                ["git", "commit", "-m", f"📸 更新照片 {time.strftime('%Y-%m-%d %H:%M')}"],
                capture_output=True, timeout=10
            )
            push = subprocess.run(["git", "push"], capture_output=True, text=True, timeout=60)
            if push.returncode == 0:
                print(f"  ✅ 已推送到 GitHub Pages")
            else:
                print(f"  ⚠️ 推送失败: {push.stderr.strip()}")
        except Exception as e:
            print(f"  ⚠️  Git 自动推送跳过 ({e})")


def main():
    source = Path(PHOTO_SOURCE)
    if not source.exists():
        print(f"❌ 监控目录不存在: {PHOTO_SOURCE}")
        print("请先创建该目录或修改脚本中的 PHOTO_SOURCE")
        sys.exit(1)

    # 先执行一次全量构建
    print("🔄 首次全量构建...")
    subprocess.run([sys.executable, str(BUILD_SCRIPT)])

    # 启动监控
    event_handler = PhotoHandler()
    observer = Observer()
    observer.schedule(event_handler, str(source), recursive=True)
    observer.start()

    print(f"\n👀 正在监控: {PHOTO_SOURCE}")
    print("   有新照片加入时自动处理并更新画廊网站")
    print("   按 Ctrl+C 停止\n")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n👋 监控已停止")
        observer.stop()
    observer.join()


if __name__ == "__main__":
    main()
