"""Stage only public website files for GitHub Pages."""
from pathlib import Path
import shutil

root = Path(__file__).resolve().parents[1]
dest = root / '_site'
resume = root / 'public/assets/resume/zhuang-zhicheng-resume.pdf'
if not resume.is_file() or not resume.read_bytes().startswith(b'%PDF-'):
    raise SystemExit('Missing or invalid resume PDF. Run scripts/build_resume.py before staging.')
if dest.exists():
    shutil.rmtree(dest)
dest.mkdir()
for pattern in ('*.html', '*.css', '*.js', '.nojekyll'):
    for path in root.glob(pattern):
        shutil.copy2(path, dest / path.name)
shutil.copytree(root / 'public', dest / 'public')
print('Staged public files in _site/')
