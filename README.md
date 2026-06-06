# 江 · 摄影 — 个人摄影作品集

极简杂志风格的个人摄影网站，自动同步照片，部署在 GitHub Pages。

## 🚀 快速开始

### 1. 创建 GitHub 仓库

1. 打开 [github.com/new](https://github.com/new)
2. 仓库名：`你的用户名.github.io`（个人主页）或任意名字（项目页面）
3. 设为 **Public**

### 2. 本地初始化并推送

```bash
cd photo-site
git init
git add .
git commit -m "🎞 初始化摄影作品集"
git remote add origin https://github.com/你的用户名/你的仓库名.git
git push -u origin main
```

### 3. 开启 GitHub Pages

- 仓库 → Settings → Pages
- Source: **Deploy from a branch**
- Branch: `main` / `/(root)` → Save
- 等 1-2 分钟，你的站在 `https://你的用户名.github.io/仓库名/` 上线

> ⚠️ 如果是 `用户名.github.io` 仓库，访问地址就是 `https://你的用户名.github.io/`。

### 4. 启动自动上传

```bash
cd photo-site
python watcher.py
```

然后把照片丢进 `E:\手机作品\江作品`，脚本会自动：

1. ✅ 检测新照片
2. ✅ 压缩优化（缩略图 600px / 展示图 1920px）
3. ✅ 打标签（通过文件名自动判断：黑白/暖调/街拍等）
4. ✅ 更新画廊 JSON
5. ✅ 自动 git commit + push → GitHub Pages 立即更新

## 📁 目录结构

```
photo-site/
├── index.html          # 网站主页
├── css/style.css       # 样式表
├── js/script.js        # 画廊交互
├── data/gallery.json   # 照片元数据（自动生成）
├── photos/             # 优化后的照片（自动生成）
├── thumbnails/         # 缩略图（自动生成）
├── build_gallery.py    # 画廊构建脚本
├── watcher.py          # 自动监控+上传脚本
└── README.md
```

## 🏷 标签规则

脚本根据文件名自动识别标签：

| 文件名包含 | 标签 |
|-----------|------|
| 黑白 / bw / mono | 黑白 |
| 暖 / warm / 日落 | 暖调 |
| 街 / street / 城市 | 街拍 |
| 人 / portrait | 人像 |
| 山水 / 自然 / landscape | 风光 |

你也可以手动修改 `data/gallery.json` 中的 `tags` 字段。

## ⚙️ 手动构建

不启动监控的话，手动处理所有照片：

```bash
python build_gallery.py
```

然后手动提交推送：

```bash
git add .
git commit -m "📸 更新照片集"
git push
```

## 🎨 设计说明

- 深色背景 + 暖色点缀（#c4956a）
- 杂志风格瀑布流布局
- 全屏 Lightbox 查看大图
- 响应式，手机/平板/桌面均适配
- 按标签过滤（全部 / 黑白 / 暖调 / 街拍）
- 首图自动作为 Hero 封面
- 入场渐入动画
