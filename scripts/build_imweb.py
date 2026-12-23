"""Build the Imweb code-widget version of a tool.

Usage: python3 scripts/build_imweb.py player
Reads <tool>/index.html and writes <tool>/imweb-code.html, with every class and
id prefixed by "lp-" and every style scoped to the tool, so it does not
change the rest of the site. Dark mode is removed because the site is light.
"""
import re, sys, pathlib

tool = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else 'player')
src = (tool / 'index.html').read_text(encoding='utf-8')
head, rest = src.split('<style>', 1)
css, rest = rest.split('</style>', 1)
html, rest = rest.split('<script>', 1)
js, _ = rest.split('</script>', 1)

css = re.sub(r'@media \(prefers-color-scheme: dark\) \{.*?\n\}\n:root\[data-theme="dark"\] \{.*?\n\}\n', '', css, flags=re.S)
# Keep url(...) out of the renaming below, or font addresses would break.
urls = []
css = re.sub(r'url\([^)]*\)', lambda m: urls.append(m.group(0)) or f'url(@{len(urls) - 1}@)', css)
css = re.sub(r'\.([a-zA-Z][\w-]*)', r'.lp-\1', css)
css = re.sub(r'#([a-zA-Z][\w-]*)\b(?=[^;{}]*\{)', r'#lp-\1', css)
css = css.replace(':root {', '.lp-app {', 1)
css = css.replace('* { box-sizing: border-box; }', '.lp-app, .lp-app * { box-sizing: border-box; }')
css = css.replace('[hidden] { display: none !important; }', '.lp-app [hidden] { display: none !important; }')
css = css.replace('body {\n  background: var(--bg);', '.lp-app {\n  background: var(--bg);')
css = css.replace('button, input, label { font: inherit; color: inherit; }',
                  ':where(.lp-app) :where(button, input, label) { font: inherit; color: inherit; margin: 0; text-transform: none; letter-spacing: normal; box-shadow: none; }\n'
                  ':where(.lp-app) :where(h1, h2, p, ul) { margin: 0; padding: 0; }')
css = css.replace('button { cursor: pointer; }', '.lp-app button { cursor: pointer; }')
css = css.replace(':focus-visible {', '.lp-app :focus-visible {')
css = css.replace('input[type="range"] {', '.lp-app input[type="range"] {')
css = re.sub(r'url\(@(\d+)@\)', lambda m: urls[int(m.group(1))], css)
assert not re.search(r'(^|\n)\s*body\s*\{', css) and ':root' not in css, 'unscoped CSS left'

def pc(m): return 'class="' + ' '.join('lp-' + c for c in m.group(1).split()) + '"'
html = re.sub(r'class="([^"]*)"', pc, html)
html = re.sub(r'\bid="([^"]+)"', r'id="lp-\1"', html)
html = html.replace('for="file"', 'for="lp-file"')
i = html.index('</main>')
html = html[:i] + html[i:].replace('</main>', '').strip() + '\n</main>\n'

js = js.replace("const $ = (id) => document.getElementById(id);", "const $ = (id) => document.getElementById('lp-' + id);")
for a, b in [("'#zoomChips .chip'", "'#lp-zoomChips .lp-chip'"), ("'#gapChips .chip'", "'#lp-gapChips .lp-chip'"),
             ("'#rateChips .chip'", "'#lp-rateChips .lp-chip'"),
             ("tb.className = 'mtime mono'", "tb.className = 'lp-mtime lp-mono'"), ("inp.className = 'mlabel'", "inp.className = 'lp-mlabel'"),
             ("del.className = 'mdel'", "del.className = 'lp-mdel'"), ("classList.toggle('empty'", "classList.toggle('lp-empty'"),
             ("inp.id = 'mark-' + i", "inp.id = 'lp-mark-' + i"),
             ("<svg class=\"ico\"", "<svg class=\"lp-ico\""),
             ("cs = getComputedStyle(document.documentElement)", "cs = getComputedStyle(document.querySelector('.lp-app'))"),
             ("if (e.target.closest('input, textarea') || e.metaKey || e.ctrlKey || e.altKey) return;",
              "if (e.target.closest('input, textarea, select, [contenteditable]') || e.metaKey || e.ctrlKey || e.altKey) return;\n    if (e.target !== document.body && !e.target.closest('.lp-app')) return;")]:
    assert a in js, a
    js = js.replace(a, b)

fonts = '\n'.join(l for l in head.splitlines() if l.startswith('<link'))
out = ('<!-- 레슨 플레이어 (아임웹 코드 위젯용): 이 내용 전체를 그대로 붙여넣으세요 -->\n' + fonts +
       '\n<style>' + css + '</style>\n' + html.strip() + '\n<script>' + js + '</script>\n')
(tool / 'imweb-code.html').write_text(out, encoding='utf-8')
print('wrote', tool / 'imweb-code.html', len(out.encode()), 'bytes')
