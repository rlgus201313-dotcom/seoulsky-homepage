"""홈페이지를 올리기 전 점검. 실행: python tests/check_site.py"""
import re, subprocess, sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent
PAGES = ["index.html", "academic.html"]
errors = []
text = {p: (ROOT / p).read_text(encoding="utf-8") for p in PAGES}
ids = {p: set(re.findall(r'\bid="([^"]+)"', t)) for p, t in text.items()}

for page, html in text.items():
    for ref in re.findall(r'(?:src|href)="([^"]+)"', html) + re.findall(r'url\(["\']?([^"\')]+)', html):
        if re.match(r"(https?:|data:|tel:|mailto:|//)", ref) or ref == "#" or "'+" in ref:
            continue
        name, _, anchor = unquote(ref).partition("#")
        name = name.split("?")[0] or page
        if not (ROOT / name).is_file():
            errors.append(f"{page}: 파일 없음 {ref}")
            continue
        ignored = subprocess.run(["git", "check-ignore", "--no-index", "-q", name], cwd=ROOT).returncode == 0
        if ignored:
            errors.append(f"{page}: 올리지 않는 파일을 사용함 {ref}")
        if anchor and anchor not in ids.get(name, set()):
            errors.append(f"{page}: 연결할 칸 없음 {ref}")

for e in errors:
    print("실패:", e)
print("점검 실패" if errors else "점검 통과")
sys.exit(1 if errors else 0)
