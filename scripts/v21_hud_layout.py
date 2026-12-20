from pathlib import Path
import re

page = Path('index.html')
html = page.read_text(encoding='utf-8')
if 'function initHudLayoutV21()' in html:
    raise SystemExit('v21 already installed')


def insert(old, new):
    global html
    if html.count(old) != 1:
        raise SystemExit(f'Expected exactly one v21 anchor: {old!r}')
    html = html.replace(old, new, 1)


module = r'''
      // EneaCraft v21: Unified Single-Row Top HUD & Clean Modal Grids
      function initHudLayoutV21() {
        const hud = document.getElementById('hud-top');
        const bar = document.getElementById('v18-toolbar');
        if (!hud || !bar) return;

        const style = document.createElement('style');
        style.id = 'v21-hud-style';
        style.textContent = `
          #hud-top {
            top: max(8px, env(safe-area-inset-top));
            left: max(8px, env(safe-area-inset-left));
            right: max(8px, env(safe-area-inset-right));
            display: flex;
            flex-wrap: nowrap !important;
            align-items: center !important;
            justify-content: space-between !important;
            gap: 8px;
          }

          /* Unico pill compatto per gli indicatori di stato a sinistra */
          #hud-top > .hud-chip-group:first-child {
            display: inline-flex;
            flex-wrap: nowrap;
            align-items: center;
            gap: 0;
            padding: 3px 6px;
            border-radius: 999px;
            background: rgba(255, 254, 249, 0.88);
            border: 1.5px solid rgba(56, 189, 248, 0.55);
            backdrop-filter: blur(8px);
            box-shadow: 0 3px 10px rgba(15, 50, 90, 0.14);
            min-width: 0;
            overflow: hidden;
          }
          #hud-top > .hud-chip-group:first-child .hud-badge {
            background: transparent !important;
            border: none !important;
            box-shadow: none !important;
            backdrop-filter: none !important;
            border-radius: 0 !important;
            padding: 3px 8px !important;
            font-size: 11.5px !important;
            line-height: 1.2;
            white-space: nowrap;
            color: #1e293b;
          }
          #hud-top > .hud-chip-group:first-child .hud-badge + .hud-badge {
            border-left: 1px solid rgba(148, 163, 184, 0.45) !important;
          }
          #hud-top > .hud-chip-group:first-child .hud-badge.cuddles-badge {
            color: #92400e;
          }

          /* Barra azioni unificata a destra sulla stessa riga */
          #hud-top #v18-toolbar {
            position: static !important;
            flex: 0 0 auto !important;
            width: auto !important;
            max-width: none !important;
            display: inline-flex !important;
            flex-wrap: nowrap !important;
            align-items: center !important;
            justify-content: flex-end !important;
            gap: 6px !important;
            margin-left: auto;
            pointer-events: auto !important;
          }

          /* Stile coerente per tutti i pulsanti della barra superiore */
          #v18-toolbar .hud-btn,
          #v18-toolbar .v18-tool-btn,
          #v18-toolbar #btn-pet-quick {
            position: static !important;
            min-width: auto !important;
            min-height: 36px !important;
            height: 36px !important;
            padding: 0 11px !important;
            border-radius: 999px !important;
            border: 1.5px solid rgba(56, 189, 248, 0.7) !important;
            background: rgba(255, 254, 249, 0.92) !important;
            color: #0f172a !important;
            font-family: var(--font-title), system-ui, sans-serif !important;
            font-size: 12px !important;
            font-weight: 700 !important;
            display: inline-flex !important;
            flex-direction: row !important;
            align-items: center !important;
            justify-content: center !important;
            gap: 5px !important;
            box-shadow: 0 2px 8px rgba(15, 50, 90, 0.16) !important;
            white-space: nowrap;
            cursor: pointer;
          }
          #v18-toolbar #btn-pet-quick {
            width: 36px !important;
            padding: 0 !important;
            font-size: 16px !important;
            background: linear-gradient(180deg, #fb7185 0%, #e11d48 100%) !important;
            border-color: #fda4af !important;
            color: #ffffff !important;
          }
          #v18-toolbar #btn-pause {
            background: linear-gradient(180deg, #e0f2fe 0%, #bae6fd 100%) !important;
            border-color: #38bdf8 !important;
            color: #0c4a6e !important;
          }

          /* Griglia pulita e uniforme dentro i menu Esplora e Opzioni */
          .ec-v20-dialog .ec-v20-actions {
            display: grid !important;
            grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
            gap: 8px !important;
          }
          .ec-v20-dialog .ec-v20-actions button {
            width: 100% !important;
            min-height: 44px !important;
            padding: 8px 10px !important;
            border-radius: 12px !important;
            border: 1.5px solid #cbd5e1 !important;
            background: #ffffff !important;
            color: #0f172a !important;
            font-size: 13px !important;
            font-weight: 700 !important;
            display: inline-flex !important;
            flex-direction: row !important;
            align-items: center !important;
            justify-content: center !important;
            gap: 6px !important;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.08) !important;
          }
          .ec-v20-dialog .ec-v20-actions button span {
            font-size: 12px !important;
            margin: 0 !important;
          }

          /* Schermi stretti: mantieni sempre una sola riga pulita */
          @media (max-width: 900px) {
            #hud-coords, #hud-mode { display: none !important; }
          }
          @media (max-width: 560px) {
            #hud-cuddles { display: none !important; }
            #v18-toolbar .hud-btn, #v18-toolbar .v18-tool-btn {
              padding: 0 9px !important;
              font-size: 11px !important;
            }
          }
        `;
        document.head.appendChild(style);

        // Aggiungi icone chiare ai pulsanti Esplora e Opzioni
        const exploreOpen = document.getElementById('v20-explore-open');
        if (exploreOpen) exploreOpen.textContent = '🧭 Esplora';
        const optionsOpen = document.getElementById('v20-options-open');
        if (optionsOpen) optionsOpen.textContent = '🎛️ Opzioni';

        // Sposta #btn-pause in coda alla barra unificata e gli altri eventuali pulsanti extra dentro Opzioni
        const pauseBtn = document.getElementById('btn-pause');
        const optionsActions = document.querySelector('#v20-options .ec-v20-actions');
        const groups = hud.querySelectorAll(':scope > .hud-chip-group');
        if (groups.length > 1) {
          const secondGroup = groups[1];
          Array.from(secondGroup.children).forEach((el) => {
            if (el === pauseBtn) return;
            if (optionsActions && el.tagName === 'BUTTON') {
              optionsActions.appendChild(el);
            }
          });
          if (pauseBtn) bar.appendChild(pauseBtn);
          if (secondGroup.children.length === 0) {
            secondGroup.style.display = 'none';
          }
        } else if (pauseBtn && pauseBtn.parentElement !== bar) {
          bar.appendChild(pauseBtn);
        }
      }

'''

insert('      window.onload = initGame;', module + '      window.onload = initGame;')
insert(
    '          setupEventListeners();\n          initMenusV20();',
    '          setupEventListeners();\n          initMenusV20();\n          initHudLayoutV21();'
)

worker = Path('sw.js')
sw, count = re.subn(r"(?m)^const CACHE_NAME = 'eneacraft-v20';$", "const CACHE_NAME = 'eneacraft-v21';", worker.read_text(encoding='utf-8'))
if count != 1:
    raise SystemExit('Expected v20 service worker cache')
page.write_text(html, encoding='utf-8')
worker.write_text(sw, encoding='utf-8')

for i, script in enumerate(re.findall(r'<script(?:\s[^>]*)?>([\s\S]*?)</script>', html)):
    if script.strip():
        Path(f'/tmp/eneacraft-v21-{i}.js').write_text(script, encoding='utf-8')
