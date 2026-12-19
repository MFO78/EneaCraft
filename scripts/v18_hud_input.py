from pathlib import Path
import re

path = Path('index.html')
html = path.read_text(encoding='utf-8')


def replace(old, new):
    global html
    if html.count(old) != 1:
        raise SystemExit(f'Expected one v18 HUD anchor: {old[:100]!r}')
    html = html.replace(old, new, 1)


replace("        document.body.appendChild(bar);", """        const hud = document.getElementById('hud-top');
        const pet = document.getElementById('btn-pet-quick');
        if (pet) bar.prepend(pet);
        hud.appendChild(bar);""")
replace("        bar.setAttribute('role', 'toolbar');", "        bar.setAttribute('role', 'group');")
start = html.index('        function placeV18BarsSafely() {')
end = html.index('        function v18Loop() {', start)
html = html[:start] + html[end:]
replace('            placeV18BarsSafely();\n', '')
replace("          #toast { pointer-events: none !important; }", """          #toast { pointer-events: none !important; }
          #hud-top { flex-wrap: wrap; }
          #hud-top #v18-toolbar {
            position: static;
            z-index: auto;
            flex: 0 0 100%;
            max-width: 100%;
            pointer-events: none;
          }
          #v18-toolbar .v18-tool-btn, #v18-toolbar #btn-pet-quick {
            pointer-events: auto;
            min-height: 44px;
          }
          #v18-toolbar #btn-pet-quick {
            position: static;
            z-index: auto;
          }""")
replace("          flyModeV18 = !flyModeV18;", """          flyModeV18 = !flyModeV18;
          b.setAttribute('aria-pressed', String(flyModeV18));""")
replace("        const homeBtn = mkBtn(", "        flyBtn.setAttribute('aria-pressed', 'false');\n        const homeBtn = mkBtn(")

# Keep the pointer free in the large-touch layout without changing standard mouse-look.
pattern = r'(?<![\w$.])([A-Za-z_$][\w$]*(?:\.[A-Za-z_$][\w$]*)*)\.requestPointerLock(?:\?\.)?\(\s*\)'
html, count = re.subn(pattern, r'requestV18GameplayPointerLock(\1)', html)
if count:
    replace('      function initQuickWinsV18() {', """      function requestV18GameplayPointerLock(target) {
        if (document.body.classList.contains('auto-mode')) return Promise.resolve();
        return target.requestPointerLock?.();
      }

      function initQuickWinsV18() {""")
print(f'Pointer lock call sites adapted for large-touch mode: {count}')
path.write_text(html, encoding='utf-8')
for i, script in enumerate(re.findall(r'<script(?:\s[^>]*)?>([\s\S]*?)</script>', html)):
    if script.strip():
        Path(f'/tmp/eneacraft-v18-hud-{i}.js').write_text(script, encoding='utf-8')
