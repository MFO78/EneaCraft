from pathlib import Path
import re

page = Path('index.html')
html = page.read_text(encoding='utf-8')
if 'function initRationalizeV22()' in html:
    raise SystemExit('v22 already installed')


def insert(old, new):
    global html
    if html.count(old) != 1:
        raise SystemExit(f'Expected exactly one v22 anchor: {old!r}')
    html = html.replace(old, new, 1)


module = r'''
      // EneaCraft v22: Rationalize HUD indicators & eliminate redundant controls
      function initRationalizeV22() {
        const byId = (id) => document.getElementById(id);

        const style = document.createElement('style');
        style.id = 'v22-rationalize-style';
        style.textContent = `
          /* Nascondi i controlli duplicati eliminati */
          #v18-btn-fly,
          #btn-cycle-time,
          #v18-btn-mute {
            display: none !important;
          }

          /* In modalità Auto il pulsante coccole è già nel dock inferiore */
          body.auto-mode #btn-pet-quick {
            display: none !important;
          }

          /* Coordinate spostate nel dialogo Esplora come riga di stato leggera */
          #v20-explore #hud-coords {
            display: block !important;
            margin: 0 0 10px;
            padding: 6px 10px;
            border-radius: 10px;
            background: #e0f2fe;
            color: #0c4a6e;
            font-size: 12px;
            font-weight: 700;
            text-align: center;
            border: 1px solid #bae6fd;
          }

          /* Griglia adattiva pulita nei dialoghi: 2 colonne, 1 colonna su schermi molto stretti */
          .ec-v20-dialog .ec-v20-actions {
            display: grid !important;
            grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
            gap: 8px !important;
          }
          @media (max-width: 380px) {
            .ec-v20-dialog .ec-v20-actions {
              grid-template-columns: 1fr !important;
            }
          }
          .ec-v20-dialog .ec-v20-actions button {
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
          }

          /* Compatta ulteriormente la barra superiore */
          #hud-top > .hud-chip-group:first-child {
            padding: 2px 5px;
          }
          #hud-top > .hud-chip-group:first-child .hud-badge {
            padding: 3px 7px !important;
            font-size: 11.5px !important;
          }
        `;
        document.head.appendChild(style);

        // 1. Sposta le coordinate dentro il dialogo Esplora (sopra i pulsanti) per alleggerire l'HUD in gioco
        const coords = byId('hud-coords');
        const exploreDialog = byId('v20-explore');
        const exploreActions = exploreDialog ? exploreDialog.querySelector('.ec-v20-actions') : null;
        if (coords && exploreDialog && exploreActions) {
          exploreDialog.insertBefore(coords, exploreActions);
        }

        // 2. Pulisci le etichette duplicate nei pulsanti di Esplora
        const homeBtn = byId('v18-btn-home');
        if (homeBtn) homeBtn.textContent = '🏠 Torna al centro';

        const photoBtn = byId('v18-btn-photo');
        if (photoBtn) photoBtn.textContent = '📸 Foto ricordo';

        const diaryBtn = byId('v18-btn-diary');
        const formatDiaryLabel = () => {
          if (!diaryBtn) return;
          const n = (typeof loadDiaryV18 === 'function') ? Object.keys(loadDiaryV18()).length : 0;
          const total = (typeof V18_CATALOG !== 'undefined' && Array.isArray(V18_CATALOG)) ? V18_CATALOG.length : 31;
          diaryBtn.innerHTML = '📖 Amici <span>(' + n + '/' + total + ')</span>';
        };
        formatDiaryLabel();
        if (diaryBtn) {
          diaryBtn.addEventListener('click', formatDiaryLabel);
        }

        const secretsBtn = byId('v19-btn-secrets');
        if (secretsBtn) {
          const text = secretsBtn.textContent.replace(/Diario dei segreti/gi, '').trim();
          const match = text.match(/\d+\s*\/\s*\d+/);
          secretsBtn.textContent = match ? ('✨ Segreti (' + match[0] + ')') : '✨ Segreti';
        }

        // 3. Unifica Atmosfera/Meteo (#v18-btn-weather) e sincronizza #hud-time-badge in modo sincrono
        const weatherBtn = byId('v18-btn-weather');
        const timeBadge = byId('hud-time-badge');
        const weatherLabels = ['☀️ Giorno', '🌅 Tramonto', '🌙 Notte', '❄️ Neve'];
        let lockedWeatherLabel = null;
        const syncWeatherUI = (lock = false) => {
          const idx = (typeof weatherStateV18 === 'number') ? (weatherStateV18 % 4) : 0;
          const label = weatherLabels[idx] || '☀️ Giorno';
          if (lock) lockedWeatherLabel = label;
          if (weatherBtn) weatherBtn.textContent = label;
          if (timeBadge && timeBadge.textContent !== label) timeBadge.textContent = label;
        };
        syncWeatherUI(false);
        if (weatherBtn) {
          weatherBtn.addEventListener('click', () => {
            syncWeatherUI(true);
          });
        }
        if (timeBadge) {
          const weatherObs = new MutationObserver(() => {
            if (lockedWeatherLabel && timeBadge.textContent !== lockedWeatherLabel) {
              timeBadge.textContent = lockedWeatherLabel;
            }
          });
          weatherObs.observe(timeBadge, { childList: true, characterData: true, subtree: true });
        }

        // 4. Unifica Audio (#btn-sound) sincronizzando il mute v18
        const soundBtn = byId('btn-sound');
        if (soundBtn) {
          const syncSoundV22 = () => {
            const muted = /off|muto|spento|🔇/i.test(soundBtn.textContent || '');
            if (typeof soundMutedV18 !== 'undefined') soundMutedV18 = muted;
            try { localStorage.setItem('eneacraft_muted_v18', muted ? '1' : '0'); } catch {}
          };
          soundBtn.addEventListener('click', syncSoundV22);
        }

        // 5. Compatta etichetta coccole ("🐾 0 Coccole" -> "🐾 0") mantenendo aria-label accessibile
        const cuddles = byId('hud-cuddles');
        if (cuddles) {
          cuddles.setAttribute('aria-label', 'Coccole agli amici');
          const compactCuddles = () => {
            const raw = cuddles.textContent || '';
            if (/coccole/i.test(raw)) {
              cuddles.textContent = raw.replace(/\s*coccole/i, '').trim();
            }
          };
          compactCuddles();
          const obs = new MutationObserver(compactCuddles);
          obs.observe(cuddles, { childList: true, characterData: true, subtree: true });
        }
      }

'''

insert('      window.onload = initGame;', module + '      window.onload = initGame;')
insert(
    '          initMenusV20();\n          initHudLayoutV21();',
    '          initMenusV20();\n          initHudLayoutV21();\n          initRationalizeV22();'
)

worker = Path('sw.js')
sw, count = re.subn(r"(?m)^const CACHE_NAME = 'eneacraft-v21';$", "const CACHE_NAME = 'eneacraft-v22';", worker.read_text(encoding='utf-8'))
if count != 1:
    raise SystemExit('Expected v21 service worker cache')
page.write_text(html, encoding='utf-8')
worker.write_text(sw, encoding='utf-8')

for i, script in enumerate(re.findall(r'<script(?:\s[^>]*)?>([\s\S]*?)</script>', html)):
    if script.strip():
        Path(f'/tmp/eneacraft-v22-{i}.js').write_text(script, encoding='utf-8')
