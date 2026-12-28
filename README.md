# 庄志城的个人网站

原生 HTML、CSS、JavaScript，沿用 GitHub Pages 发布。首页展示作品概览。AI 项目、AI 应用开发、AI 内容创作、设计作品和经历与联系各有独立页面。页面由 scripts/build_pages.py 统一生成，图库结构在 scripts/gallery.html。

## 更新内容

公开事实集中在 `public/assets/resume/resume-data.json`。更新后运行：

```sh
python3 scripts/build_pages.py
python3 scripts/build_resume.py
```

PDF 生成需要 reportlab 和中文 TrueType 字体。macOS 默认使用华文黑体简体，缺失时回退到 Arial Unicode。其他环境通过 `RESUME_FONT` 指定正文字体，可选 `RESUME_FONT_BOLD` 指定标题字体。生成器将字体嵌入 PDF，阅读者无需安装字体。

```sh
python3 scripts/stage_site.py
python3 -m http.server 8765 --bind 127.0.0.1 --directory _site
```

推送至 main 后，Pages 工作流通过 `scripts/stage_site.py` 仅发布公开网页与素材，不发布本地文档或构建脚本。
