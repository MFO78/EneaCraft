from pathlib import Path
import re

page = Path('index.html')
html = page.read_text(encoding='utf-8')
if 'function initMenusV20()' in html:
    raise SystemExit('v20 already installed')


def insert(old, new):
    global html
    if html.count(old) != 1:
        raise SystemExit(f'Expected exactly one v20 anchor: {old!r}')
    html = html.replace(old, new, 1)


module = r'''
      function initMenusV20() {
        const byId = id => document.getElementById(id);
        const bar = byId('v18-toolbar');
        const start = byId('btn-start-new');
        if (!bar || !start) throw new Error('EneaCraft: controlli v20 non disponibili');

        const style = document.createElement('style');
        style.textContent = `
          .ec-v20-dialog { box-sizing: border-box; width: min(94vw, 460px); max-height: 84vh;
            padding: 18px; border: 2px solid #7dd3fc; border-radius: 18px; color: #0f172a;
            background: #f8fafc; overflow: auto; overscroll-behavior: contain; touch-action: pan-y; }
          .ec-v20-dialog::backdrop { background: rgb(2 6 23 / .72); }
          .ec-v20-dialog h2 { margin: 0 0 12px; font-size: 1.3rem; }
          .ec-v20-actions { display: flex; flex-wrap: wrap; gap: 8px; margin: 12px 0; }
          .ec-v20-dialog button { min-height: 44px; }
          .ec-v20-dialog .hud-btn, .ec-v20-dialog .v18-tool-btn { visibility: visible; }
          #v20-reset-worlds { margin-top: 6px; min-height: 44px; }
          #v20-confirm-reset { background: #9f1239; color: white; border-color: #9f1239; box-shadow: none; }
        `;
        document.head.append(style);

        function button(label, id) {
          const node = document.createElement('button');
          node.type = 'button';
          node.className = 'hud-btn';
          node.id = id;
          node.textContent = label;
          return node;
        }

        function dialog(id, title) {
          const node = document.createElement('dialog');
          node.id = id;
          node.className = 'ec-v20-dialog';
          const heading = document.createElement('h2');
          heading.id = id + '-title';
          heading.textContent = title;
          node.setAttribute('aria-labelledby', heading.id);
          node.append(heading);
          document.body.append(node);
          return node;
        }

        function group(id, title, controls) {
          const panel = dialog(id, title);
          const open = button(title, id + '-open');
          open.classList.add('v18-tool-btn');
          open.setAttribute('aria-haspopup', 'dialog');
          open.setAttribute('aria-controls', id);
          const close = button('Chiudi', id + '-close');
          close.autofocus = true;
          close.addEventListener('click', () => panel.close());
          const actions = document.createElement('div');
          actions.className = 'ec-v20-actions';
          controls.forEach(([controlId, label]) => {
            const control = byId(controlId);
            if (!control) throw new Error('EneaCraft: controllo mancante: ' + controlId);
            control.title = label;
            if (control.classList.contains('v18-tool-btn')) {
              const prefix = document.createElement('span');
              prefix.textContent = label;
              control.prepend(prefix);
              if (controlId === 'v18-btn-weather' || controlId === 'v18-btn-mute') {
                control.addEventListener('click', () => control.prepend(prefix));
              }
            }
            actions.append(control);
          });
          actions.addEventListener('click', event => {
            if (event.target.closest('button')) panel.close();
          }, true);
          panel.append(actions, close);
          open.addEventListener('click', event => {
            event.stopPropagation();
            if (document.pointerLockElement) document.exitPointerLock();
            if (!panel.open) panel.showModal();
          });
          bar.append(open);
        }

        group('v20-explore', 'Esplora', [
          ['btn-fly', 'Modalità volo'], ['v18-btn-fly', 'Volo rapido'], ['v18-btn-home', 'Torna al centro'],
          ['v18-btn-photo', 'Scatta una foto'], ['v18-btn-diary', 'Diario degli amici'], ['v19-btn-secrets', 'Diario dei segreti']
        ]);
        group('v20-options', 'Opzioni', [
          ['btn-cycle-time', 'Ora del giorno'], ['v18-btn-weather', 'Meteo'], ['btn-toggle-touch', 'Controlli touch'],
          ['btn-sound', 'Audio di gioco'], ['v18-btn-mute', 'Silenzia effetti']
        ]);

        const reset = button('Resetta tutti i mondi', 'v20-reset-worlds');
        reset.setAttribute('aria-haspopup', 'dialog');
        const confirm = dialog('v20-reset', 'Resettare tutti i mondi?');
        reset.setAttribute('aria-controls', confirm.id);
        const warning = document.createElement('p');
        warning.id = 'v20-reset-warning';
        warning.textContent = 'I salvataggi dei mondi in questo browser saranno cancellati. I file esportati, i diari e le impostazioni restano intatti.';
        confirm.setAttribute('aria-describedby', warning.id);
        const error = document.createElement('p');
        error.setAttribute('role', 'alert');
        const controls = document.createElement('div');
        controls.className = 'ec-v20-actions';
        const cancel = button('Annulla', 'v20-cancel-reset');
        cancel.autofocus = true;
        cancel.addEventListener('click', () => confirm.close());
        const erase = button('Elimina i salvataggi', 'v20-confirm-reset');
        erase.addEventListener('click', () => {
          try {
            const keys = Object.keys(localStorage).filter(key => {
              if (!/^eneacraft/i.test(key)) return false;
              try {
                const value = JSON.parse(localStorage.getItem(key));
                return value && typeof value.biome === 'string' &&
                  (Array.isArray(value.rle) || Array.isArray(value.blocks) || Array.isArray(value.worldData) ||
                   Number.isFinite(value.seed) && /(?:world|save)/i.test(key));
              } catch { return false; }
            });
            keys.forEach(key => localStorage.removeItem(key));
          } catch {
            error.textContent = 'Impossibile completare il reset. Controlla le impostazioni del browser.';
            return;
          }
          confirm.close();
          updateSavedButtonVisibility();
          showToast('Reset dei mondi completato.');
        });
        controls.append(cancel, erase);
        confirm.append(warning, controls, error);
        reset.addEventListener('click', () => {
          error.textContent = '';
          confirm.showModal();
        });
        start.parentElement.append(reset);
      }

'''
insert('      window.onload = initGame;', module + '      window.onload = initGame;')
insert('          initSecretsV19();\n          setupEventListeners();', '          initSecretsV19();\n          setupEventListeners();\n          initMenusV20();')

worker = Path('sw.js')
sw, count = re.subn(r"(?m)^const CACHE_NAME = 'eneacraft-v19';$", "const CACHE_NAME = 'eneacraft-v20';", worker.read_text(encoding='utf-8'))
if count != 1:
    raise SystemExit('Expected v19 service worker cache')
page.write_text(html, encoding='utf-8')
worker.write_text(sw, encoding='utf-8')
for i, script in enumerate(re.findall(r'<script(?:\s[^>]*)?>([\s\S]*?)</script>', html)):
    if script.strip():
        Path(f'/tmp/eneacraft-v20-{i}.js').write_text(script, encoding='utf-8')
