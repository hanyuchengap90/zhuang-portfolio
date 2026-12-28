"""Build the public one-page A4 resume with ReportLab and embedded Chinese fonts."""
import json
import os
from html import escape
from io import BytesIO
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph

ASSETS = Path(__file__).resolve().parents[1] / 'public/assets/resume'
data = json.loads((ASSETS / 'resume-data.json').read_text())
copy = data['resume']
W, H = A4
LEFT, RIGHT = 38, W - 38
WIDTH = RIGHT - LEFT
INK, BODY, MUTED, BLUE, RULE = map(HexColor, (
    '#121921', '#293641', '#536474', '#235783', '#ccd6df'))
REG, BOLD = 'ResumeRegular', 'ResumeMedium'


def register_fonts():
    base = Path('/System/Library/Fonts')
    regular = os.getenv('RESUME_FONT')
    for key, weight in [(REG, 'Light'), (BOLD, 'Medium')]:
        custom = os.getenv('RESUME_FONT_BOLD', regular) if key == BOLD else regular
        path = base / f'STHeiti {weight}.ttc'
        if custom or not path.is_file():
            path = Path(custom) if custom else base / 'Supplemental/Arial Unicode.ttf'
            if not path.is_file():
                raise SystemExit('Set RESUME_FONT to a Chinese TrueType font.')
            face = TTFont(key, str(path))
        else:
            # The second face in each STHeiti collection is Simplified Chinese.
            face = TTFont(key, str(path), subfontIndex=1)
        pdfmetrics.registerFont(face)


register_fonts()
buffer = BytesIO()
pdf = Canvas(buffer, pagesize=A4, pageCompression=1, initialFontName=REG)
pdf.setTitle(f"{data['name']} | {copy['focus']} | {data['location']}")
pdf.setAuthor(data['name'])
pdf.setSubject(copy['focus'])


def line(x1, y1, x2, y2, color=RULE):
    pdf.setStrokeColor(color)
    pdf.setLineWidth(.6)
    pdf.line(x1, H - y1, x2, H - y2)


def label(x, y, text, size=10, font=REG, color=INK, *, right=False, url=None):
    width = pdfmetrics.stringWidth(text, font, size)
    if right:
        x -= width
    if x < LEFT - .1 or x + width > RIGHT + .1:
        raise ValueError(f'Label exceeds margins: {text}')
    pdf.setFillColor(color)
    pdf.setFont(font, size)
    pdf.drawString(x, H - y, text)
    if url:
        line(x, y + 3, x + width, y + 3, HexColor('#8ba8be'))
        pdf.linkURL(url, (x, H - y - 5, x + width, H - y + size + 2), relative=0)
    return x + width


def paragraph(top, text, x=LEFT, size=10.5, leading=16, emphasis=()):
    style = ParagraphStyle('body', fontName=REG, fontSize=size, leading=leading,
                           textColor=BODY, wordWrap='CJK', splitLongWords=False)
    markup = escape(text).replace('\n', '<br/>')
    for phrase in emphasis:
        value = escape(phrase)
        markup = markup.replace(value, f'<font name="{BOLD}" color="#163f65">{value}</font>')
    block = Paragraph(markup, style)
    _, height = block.wrap(RIGHT - x, H)
    block.drawOn(pdf, x, H - top - height)
    return top + height


def section(top, title):
    end = label(LEFT, top + 14, title, 14.5, BOLD)
    line(end + 14, top + 9, RIGHT, top + 9)
    return top + 29


def project(top, name, kind, description, link=None, emphasis=()):
    end = label(LEFT, top + 11, name, 12, BOLD)
    label(end + 11, top + 11, kind, 9.6, REG, MUTED)
    if link:
        caption, url = link
        label(RIGHT, top + 11, caption, 9.5, REG, BLUE, right=True, url=url)
    return paragraph(top + 18, description, emphasis=emphasis)


def header():
    pdf.saveState()
    mask = pdf.beginPath()
    mask.circle(LEFT + 30, H - 63, 30)
    pdf.clipPath(mask, stroke=0)
    pdf.drawImage(str(ASSETS / 'profile-avatar.png'), LEFT, H - 93, 60, 60)
    pdf.restoreState()
    x = LEFT + 76
    label(x, 53, data['name'], 25, BOLD)
    label(x, 74, copy['focus'], 12, BOLD, BLUE)
    label(x, 92, data['education'], 9.6, color=MUTED)
    label(RIGHT, 47, data['location'] + '   /   自由职业', 10, color=MUTED, right=True)
    label(RIGHT, 69, '微信  ' + data['wechat'], 11, BOLD, right=True)
    label(RIGHT - 50, 91, '个人网站', 10, color=BLUE, right=True, url=copy['website'])
    label(RIGHT, 91, 'GitHub', 10, color=BLUE, right=True, url=data['github'])


def experience(top):
    for job in data['experience']:
        label(LEFT, top + 10, job['period'], 9.6, REG, MUTED)
        label(LEFT + 82, top + 10, job['company'], 10.6, BOLD)
        label(RIGHT, top + 10, job['role'], 10, REG, BLUE, right=True)
        top = paragraph(top + 16, job['resume_note'], LEFT + 82, 10, 15) + 10
    return top - 10


header()
users, launch, recharge = (metric['value'] for metric in data['metrics'])
y = section(120, 'AI 产品研发')
y = project(y, '造境 AI', data['portal_label'] + '   /   ' + launch + '上线',
            copy['product'].format(users=users, recharge=recharge),
            ('体验产品', data['product']), emphasis=(users, recharge))
y = project(y + 13, '引客舟', data['commerce_label'], copy['commerce'],
            ('体验产品', data['yinkezhou']), emphasis=('经济档', '标准档'))
y = section(y + 19, 'AI 内容创作')
y = project(y, '悟空嘲漫', '原创讽刺短剧',
            copy['stories'].format(views=data['views'], program=data['creator_program']),
            emphasis=(data['views'], data['creator_program'], '多 Agent 协作'))
y = project(y + 13, '老韩的AI实验室', '商业创意与产品获客', copy['lab'],
            emphasis=('2 条宣传广告样片', '50 万次'))
y = section(y + 19, 'AI 应用开发')
y = paragraph(y - 2, copy['tools'], emphasis=('10 个项目仓库',)) + 6
for repo in data['repositories']:
    label(LEFT, y + 10, repo['resume_title'], 10, BOLD, BLUE, url=data['github'] + '/' + repo['slug'])
    y = paragraph(y, repo['resume_use'], LEFT + 104, 10, 15) + 5
y = experience(section(y + 14, '设计与团队管理经历'))

# Fail before replacing the downloadable file if new copy pushes past one page.
if y > H - 35:
    raise ValueError(f'Resume exceeds A4 print area by {y - H + 35:.1f} pt')
pdf.showPage()
pdf.save()
output = ASSETS / 'zhuang-zhicheng-resume.pdf'
output.write_bytes(buffer.getvalue())
print(f'{output} (bottom margin {H - y:.1f} pt)')
