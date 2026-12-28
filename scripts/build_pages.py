"""Generate the resume routes from public, shared resume facts (stdlib only)."""
import json
import sys
from html import escape as e
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
D = json.loads((ROOT / 'public/assets/resume/resume-data.json').read_text())
PDF = './public/assets/resume/zhuang-zhicheng-resume.pdf'
DOWNLOAD = f'href="{PDF}" download="{e(D["name"])}-AI产品简历.pdf"'

def nav(active):
    items = [('index.html', '首页'), ('ai.html', 'AI 项目'), ('apps.html', 'AI 应用开发'), ('content.html', 'AI 内容创作'), ('design.html', '设计作品'), ('about.html', '经历与联系')]
    compact = {'设计作品': '设计', '经历与联系': '联系'}
    def label_text(label):
        if label not in compact:
            return label
        return f'<span class="nav-full">{label}</span><span class="nav-short">{compact[label]}</span>'
    links = ''.join(f'<a href="./{path}"'+ (' class="active" aria-current="page"' if path == active else '') + f'>{label_text(label)}</a>' for path,label in items)
    return (f'<header class="site-nav liquid-glass"><div class="nav-inner">'
            f'<a class="site-wordmark" href="./index.html" aria-label="庄志城首页">ap<span>.</span></a>'
            f'<nav class="site-nav-links" aria-label="主导航">{links}</nav>'
            f'<a class="nav-resume" {DOWNLOAD} aria-label="下载 PDF 简历"><span>下载</span>简历</a></div></header>')

def section_header(title, links=(), more_url=None):
    controls = ''
    if links:
        buttons = ''.join(f'<a class="resume-button" href="#{anchor}">{e(label)}</a>' for anchor,label in links)
        if more_url:
            buttons += f'<a class="resume-button more-repos" href="{e(more_url)}" aria-label="更多 GitHub 仓库" target="_blank" rel="noopener">更多</a>'
        controls = f'<div class="resume-actions">{buttons}</div>'
    return f'<header class="resume-case-header"><h1>{e(title)}</h1>{controls}</header>'

def page(path, title, body, extra='', body_class=''):
    description = {
        'index.html': D['summary'],
        'ai.html': f"造境 AI · {D['portal_label']}，引客舟 · {D['commerce_label']}。",
        'apps.html': D['tools'],
        'content.html': '悟空嘲漫原创讽刺短剧与老韩的AI实验室商业短片。',
        'design.html': '庄志城的建筑与室内设计作品。',
        'about.html': '庄志城的教育背景、从业经历与联系方式。'
    }[path]
    text = f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(description)}">
<link rel="stylesheet" href="./styles.css?v=work9"><link rel="stylesheet" href="./resume.css?v=work10">
<script src="./work-motion.js?v=work10" defer></script>
</head><body class="resume-page {Path(path).stem}-page {body_class}"><a class="skip-link" href="#main">跳到正文</a>{nav(path)}
<p id="download-status" role="status"></p>
<main id="main">{body}</main>
<a class="back-to-top" href="#main" aria-label="回到顶部" hidden>
  <svg viewBox="0 0 48 48" aria-hidden="true"><circle cx="24" cy="24" r="22" pathLength="1"/></svg>
  顶部
</a>{extra}</body></html>'''
    (ROOT/path).write_text(text)

def metrics():
    cells = []
    for metric in D['metrics']:
        cells.append(f'<div><dt>{e(metric["label"])}</dt><dd>{e(metric["value"])}</dd></div>')
    return '<dl class="resume-metrics">' + ''.join(cells) + '</dl>'

def feature(href, image, alt, label, title, intro, style=''):
    return f"""<a class="feature {style}" href="{href}" aria-label="{e(title)}，了解详情">
      <img src="./public/assets/{image}" alt="{e(alt)}" loading="lazy">
      <div class="caption"><p>{e(label)}</p><h3>{e(title)}</h3>
      <span>{e(intro)}</span><strong class="detail-button">了解详情</strong></div>
    </a>"""

def tool_cards(preview=False):
    cards = []
    for repo in D['repositories']:
        anchor = Path(repo['image']).stem
        art = f'<img src="./public/assets/{e(repo["image"])}" alt="{e(repo["image_alt"])}" loading="lazy" width="1672" height="941">'
        if preview:
            cards.append(f'''<a class="tool-preview" href="./apps.html#{anchor}">
              {art}<div><h3>{e(repo['short_name'])}</h3><p>{e(repo['use'])}</p></div></a>''')
        else:
            cards.append(f'''<a class="tool-card" id="{anchor}" href="{D['github']}/{repo['slug']}" target="_blank" rel="noopener">
              {art}<div class="tool-copy"><p class="tool-platform">{e(repo['platform'])}</p>
              <h2>{e(repo['name'])}</h2><p>{e(repo['description'])}</p>
              <strong class="detail-button">查看仓库</strong></div></a>''')
    return ''.join(cards)

page('index.html', '庄志城｜AI 产品与内容创作', f'''
<section class="resume-hero" aria-labelledby="identity">
  <img class="hero-art" src="./public/assets/brand/glass-wave.webp" width="1859" height="846" alt="" fetchpriority="high">
  <div class="intro">
    <p class="name-en" lang="en">Zhuang Zhicheng</p>
    <h1 id="identity">{e(D['name'])}</h1>
    <p class="resume-role">{e(D['target'])}<span> · </span>{e(D['location'])}</p>
    <div class="resume-actions">
      <button class="resume-button" type="button" id="open-contact" aria-haspopup="dialog" aria-controls="wechat-contact">联系我</button>
    </div>
  </div>
</section>
<dialog id="wechat-contact" aria-labelledby="wechat-title" aria-describedby="wechat-id">
  <h2 id="wechat-title">微信号</h2>
  <p id="wechat-id">{e(D['wechat'])}</p>
  <form method="dialog" class="resume-actions">
    <button class="resume-button primary" type="button" id="copy-wechat" aria-live="polite">复制微信号</button>
    <button class="resume-button">关闭</button>
  </form>
</dialog>
<section id="selected" class="selected">
  <section class="work-group">
    <h2 class="work-intro">AI 产品研发</h2>
    <div class="pair">
      {feature('./ai.html#zaojing', 'brand/zaojing-cover.jpg', '造境 AI 建筑空间效果图', D['portal_label'], '造境 AI', D['portal'])}
      {feature('./ai.html#video', 'brand/coffee-sample.jpg', '咖啡门店宣传片中的浓缩咖啡特写', D['commerce_label'], '引客舟', D['commerce'], 'video-case')}
    </div>
  </section>
  <section class="work-group" id="github">
    <h2 class="work-intro">AI 应用开发</h2>
    <div class="tool-previews">{tool_cards(preview=True)}</div>
    <div class="tool-actions"><a class="resume-button" href="./apps.html">了解详情</a></div>
  </section>
  <section class="work-group">
    <h2 class="work-intro">AI 内容创作</h2>
    <div class="pair">
      {feature('./content.html#stories', 'brand/wukong-lock.jpg', '悟空嘲漫《开锁天价》剧照', '原创讽刺短剧', '悟空嘲漫', '用悟空的视角，讲日常生活里的荒诞与幽默。', 'story-case')}
      {feature('./content.html#lab', 'brand/bakery-sample.jpg', '烘焙宣传样片中的面包出炉镜头', '品牌影像与创意实验', '老韩的AI实验室', '分享 AI 视频创作经验，探索品牌故事的不同讲法。', 'lab-case')}
    </div>
  </section>
  <section class="work-group">
    <h2 class="work-intro">建筑与室内设计</h2>
    {feature('./design.html', 'projects/home-03-02.webp', '住宅客厅设计作品', '住宅与商业空间', '空间作品集', '从人的使用习惯出发，探索空间、材质与光影的关系。', 'architecture')}
  </section>
</section>''')

if '--home-only' in sys.argv:
    print('Built homepage')
    raise SystemExit

page('ai.html', 'AI 项目｜庄志城', f'''
<script>
  if (['#stories', '#lab'].includes(location.hash)) location.replace('./content.html' + location.hash);
  if (location.hash === '#tools') location.replace('./apps.html');
</script>
{section_header('AI 项目', [('zaojing','造境 AI'), ('video','引客舟')])}
<section class="resume-section" id="zaojing">
  <div class="case-split product-intro"><div>
    <p class="resume-kicker">{e(D['portal_label'])}</p><h2>造境 AI</h2>
    <p>{e(D['portal'])}</p>
    <h3 class="case-question">从需求验证到自然获客</h3>
    <p>{e(D['growth'])}</p>
    <div class="resume-actions"><a class="resume-button primary" href="{D['product']}" target="_blank" rel="noopener">体验造境 AI</a></div>
  </div><img src="./public/assets/brand/zaojing-cover.jpg" alt="造境 AI 建筑空间效果图"></div>
  {metrics()}
</section>
<section class="resume-section case-split" id="video"><div>
  <p class="resume-kicker">{e(D['commerce_label'])}</p><h2>引客舟</h2>
  <p>{e(D['commerce'])}</p>
  <h3 class="case-question">简单操作，自动成片</h3><p>{e(D['automation'])}</p>
  <h3 class="case-question">两档制作方案</h3><p>{e(D['tiers'])}</p>
  <div class="resume-actions"><a class="resume-button primary" href="{D['yinkezhou']}" target="_blank" rel="noopener">体验引客舟</a></div>
</div><img loading="lazy" src="./public/assets/brand/coffee-sample.jpg" alt="咖啡店宣传样片，咖啡机正在萃取浓缩咖啡"></section>
''')

repositories_url = D['github'] + '?tab=repositories'
page('apps.html', 'AI 应用开发｜庄志城', f'''
{section_header('AI 应用开发', [(Path(r['image']).stem, r['nav_name']) for r in D['repositories']], more_url=repositories_url)}
<section class="tool-grid" aria-label="应用工具">{tool_cards()}</section>
<div class="tool-actions"><a class="resume-button" href="{repositories_url}" target="_blank" rel="noopener">更多应用工具进入我的GitHub</a></div>''')

page('content.html', 'AI 内容创作｜庄志城', f'''
{section_header('AI 内容创作', [('stories','悟空嘲漫'), ('lab','老韩的AI实验室')])}
<section class="resume-section case-split" id="stories"><div>
  <p class="resume-kicker">原创讽刺短剧</p><h2>悟空嘲漫</h2><p>{e(D['content'])}</p>
  <dl class="creator-result">
    <div><dt>全网累计播放量</dt><dd>{e(D['views'])}</dd></div>
    <div><dt>参与抖音官方计划</dt><dd>{e(D['creator_program'])}</dd></div>
  </dl>
  <p>{e(D['creator_insight'])}</p>
  <h3 class="case-question">多模型协作与创作判断</h3>
  <p>{e(D['collaboration'])}</p>
</div><img loading="lazy" src="./public/assets/brand/wukong-lock.jpg" alt="《开锁天价》里的悟空"></section>
<section class="resume-section case-split" id="lab"><div>
  <p class="resume-kicker">品牌影像与创意实验</p><h2>老韩的AI实验室</h2><p>{e(D['lab'])}</p>
  <h3 class="case-question">从品牌定位到影像叙事</h3>
  <p>{e(D['lab_direction'])}</p>
  <p>{e(D['lab_testing'])}</p>
</div><img loading="lazy" src="./public/assets/brand/bakery-sample.jpg" alt="烘焙门店的面包出炉样片"></section>''')

jobs = ''.join(f'<article class="resume-job"><time>{e(j["period"])}</time><div><h3>{e(j["company"])}</h3><p class="job-role">{e(j["role"])}</p><p>{e(j["note"])}</p></div></article>' for j in D['experience'])
page('about.html', '经历与联系｜庄志城', f'''
{section_header('经历与联系', [('experience','从业经历'), ('contact','联系我')])}
<section class="resume-section" id="experience">
  <div class="resume-profile"><div><h2>{e(D['name'])}</h2><p>{e(D['education'])}<br>现居深圳 · 自由职业<br>{e(D['target'])}</p></div><img class="resume-avatar" src="./public/assets/resume/profile-avatar.png" alt="庄志城个人照片"></div>
  <h2>从业经历</h2>{jobs}
</section>
<section class="resume-section" id="contact"><p class="resume-kicker">联系我</p><h2>在深圳，寻找 AI 产品岗位。</h2><p>我想做面向设计师和视频创作者的 AI 工具。从理解创作需求、搭建原型到上线后跟进用户反馈，这些工作我都愿意亲自参与。</p><p>微信：<strong>{e(D['wechat'])}</strong></p><div class="resume-actions"><a class="resume-button primary" {DOWNLOAD}>下载 PDF 简历</a><a class="resume-button" href="{PDF}" target="_blank" rel="noopener">预览简历</a></div></section>''')

# Keep the gallery controls and lightbox independent of the common layout.
gallery = (ROOT/'scripts/gallery.html').read_text()
grid, lightbox = gallery.split('<!-- lightbox -->')
links = [('residential', '家装项目'), ('commercial', '工装项目')]
page('design.html', '设计作品｜庄志城', section_header('设计作品', links) + grid, lightbox, 'inner-page')
print('Built all six portfolio pages')
