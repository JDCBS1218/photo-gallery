# -*- coding: utf-8 -*-
"""
build_gallery.py — 扫描照片目录，生成 gallery.json
"""
import os
import sys
import json
import hashlib
from datetime import datetime
from pathlib import Path
from PIL import Image

# Windows GBK 兼容
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

# === CONFIG ===
PHOTO_SOURCE = r"E:\手机作品\江作品"
SITE_DIR = Path(__file__).parent
PHOTOS_DIR = SITE_DIR / "photos"
THUMBS_DIR = SITE_DIR / "thumbnails"
DATA_FILE = SITE_DIR / "data" / "gallery.json"

# 支持的扩展名
EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".heic", ".heif"}

# 缩略图尺寸
THUMB_MAX = 600
PHOTO_MAX = 1920


def get_tags(filename: str) -> list[str]:
    """根据文件夹名称推断标签"""
    name = filename.lower()
    tags = []
    if any(w in name for w in ["黑白", "bw", "黑白", "mono", "黑"]):
        tags.append("黑白")
    if any(w in name for w in ["暖", "warm", "golden", " sunset", "日出", "日落"]):
        tags.append("暖调")
    if any(w in name for w in ["街", "street", "city", "城市", "路"]):
        tags.append("街拍")
    if any(w in name for w in ["人", "portrait", "人物", "face"]):
        tags.append("人像")
    if any(w in name for w in ["景", "landscape", "山", "水", "自然"]):
        tags.append("风光")
    return tags


def file_hash(path: Path) -> str:
    """快速文件哈希（用于去重检测）"""
    h = hashlib.md5()
    with open(path, "rb") as f:
        h.update(f.read(8192))
    return h.hexdigest()


def optimize_image(src: Path, dst: Path, max_size: int) -> str | None:
    """压缩/调整图片大小"""
    try:
        img = Image.open(src)
        img = img.convert("RGB")  # 统一转为 RGB

        # 按比例缩放
        w, h = img.size
        if max(w, h) > max_size:
            ratio = max_size / max(w, h)
            img = img.resize((int(w * ratio), int(h * ratio)), Image.LANCZOS)

        dst.parent.mkdir(parents=True, exist_ok=True)
        img.save(dst, "JPEG", quality=85, optimize=True)
        return dst.name
    except Exception as e:
        print(f"  ⚠️  处理失败: {e}")
        return None


def build():
    print("📷 扫描照片中...")
    source = Path(PHOTO_SOURCE)
    if not source.exists():
        print(f"❌ 源目录不存在: {PHOTO_SOURCE}")
        return

    # 遍历所有图片
    photo_entries = []
    processed = 0
    skipped = 0

    for filepath in sorted(source.rglob("*")):
        if filepath.suffix.lower() not in EXTENSIONS:
            continue
        if filepath.name.startswith("."):
            continue

        # 相对路径用于组织
        rel = filepath.relative_to(source)
        stem = filepath.stem
        fhash = file_hash(filepath)

        # 目标文件名（用哈希避免重名）
        dst_name = f"{fhash[:12]}.jpg"
        thumb_name = f"{fhash[:12]}_thumb.jpg"

        dst_path = PHOTOS_DIR / dst_name
        thumb_path = THUMBS_DIR / thumb_name

        # 如果目标已存在则跳过
        if dst_path.exists() and thumb_path.exists():
            skipped += 1
        else:
            print(f"  → {rel}")
            optimize_image(filepath, dst_path, PHOTO_MAX)
            optimize_image(filepath, thumb_path, THUMB_MAX)
            processed += 1

        # 提取日期（优先 EXIF，否则用文件修改时间）
        try:
            exif_img = Image.open(filepath)
            exif = exif_img._getexif()
            if exif and 36867 in exif:  # DateTimeOriginal
                date_str = exif[36867]
            else:
                mtime = os.path.getmtime(filepath)
                date_str = datetime.fromtimestamp(mtime).isoformat()
        except:
            mtime = os.path.getmtime(filepath)
            date_str = datetime.fromtimestamp(mtime).isoformat()

        entry = {
            "src": f"photos/{dst_name}",
            "thumbnail": f"thumbnails/{thumb_name}",
            "title": stem,
            "date": date_str,
            "tags": get_tags(stem),
            "hash": fhash,
        }
        photo_entries.append(entry)

    # 保存 gallery.json
    gallery = {
        "title": "江 · 摄影",
        "updated": datetime.now().isoformat(),
        "total": len(photo_entries),
        "photos": photo_entries,
    }

    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    DATA_FILE.write_text(json.dumps(gallery, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"\n✅ 完成！")
    print(f"   扫描到图片: {len(photo_entries)} 张")
    print(f"   新增处理: {processed} 张")
    print(f"   跳过已存在: {skipped} 张")
    print(f"   数据文件: {DATA_FILE}")


if __name__ == "__main__":
    build()
