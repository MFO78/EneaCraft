from pathlib import Path
import re

page = Path('index.html')
html = page.read_text(encoding='utf-8')
if 'function initFeaturesV23()' in html:
    raise SystemExit('v23 already installed')


def insert(old, new):
    global html
    if html.count(old) != 1:
        raise SystemExit(f'Expected exactly one v23 anchor: {old!r}')
    html = html.replace(old, new, 1)


module = r'''
      // EneaCraft v23: Blueprints, Undo, Secret Compass, Daily Missions, Rain/Fireflies/Rainbow
      function initFeaturesV23() {
        const byId = (id) => document.getElementById(id);
        const exploreDialog = byId('v20-explore');
        const exploreActions = exploreDialog ? exploreDialog.querySelector('.ec-v20-actions') : null;
        if (!exploreDialog || !exploreActions) return;

        const style = document.createElement('style');
        style.id = 'v23-features-style';
        style.textContent = `
          #v23-compass-bar {
            margin: 0 0 10px;
            padding: 7px 10px;
            border-radius: 10px;
            background: #fef9c3;
            border: 1px solid #fde047;
            color: #713f12;
            font-size: 12px;
            font-weight: 700;
            text-align: center;
          }
          .v23-mission-list {
            display: flex;
            flex-direction: column;
            gap: 8px;
            margin: 12px 0;
          }
          .v23-mission-item {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 10px;
            padding: 10px 12px;
            border-radius: 12px;
            background: #ffffff;
            border: 1.5px solid #cbd5e1;
            font-size: 13px;
            font-weight: 700;
            color: #0f172a;
          }
          .v23-mission-item.done {
            background: #dcfce7;
            border-color: #4ade80;
            color: #14532d;
          }
          .v23-bp-grid {
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 8px;
            margin: 12px 0;
          }
          .v23-bp-grid button {
            min-height: 46px;
            padding: 8px 10px;
            border-radius: 12px;
            border: 1.5px solid #7dd3fc;
            background: #ffffff;
            color: #0f172a;
            font-weight: 700;
            font-size: 13px;
            cursor: pointer;
          }
        `;
        document.head.appendChild(style);

        function createDialogV23(id, title) {
          const dlg = document.createElement('dialog');
          dlg.id = id;
          dlg.className = 'ec-v20-dialog';
          const h = document.createElement('h2');
          h.id = id + '-title';
          h.textContent = title;
          dlg.setAttribute('aria-labelledby', h.id);
          dlg.addEventListener('keydown', (e) => {
            if (e.key === 'Escape') { e.preventDefault(); dlg.close(); }
            e.stopPropagation();
          });
          dlg.addEventListener('keyup', (e) => e.stopPropagation());
          dlg.appendChild(h);
          document.body.appendChild(dlg);
          return dlg;
        }

        // === 1. BUSSOLA DEI SEGRETI DENTRO ESPLORA ===
        const compassEl = document.createElement('div');
        compassEl.id = 'v23-compass-bar';
        compassEl.setAttribute('aria-live', 'polite');
        compassEl.textContent = '🧭 Bussola segreti pronta';
        exploreDialog.insertBefore(compassEl, exploreActions);

        const refreshCompassV23 = () => {
          if (typeof getNearestSecretHintV19 === 'function') {
            compassEl.textContent = getNearestSecretHintV19();
          }
        };
        const exploreOpenBtn = byId('v20-explore-open');
        if (exploreOpenBtn) exploreOpenBtn.addEventListener('click', refreshCompassV23);

        // === 2. ANNULLA AZIONE (UNDO FINO A 20 OPERAZIONI) ===
        const v23UndoStack = [];
        const pushUndoBatchV23 = (entries) => {
          if (!entries || !entries.length) return;
          v23UndoStack.push(entries);
          if (v23UndoStack.length > 20) v23UndoStack.shift();
          updateUndoBtnV23();
        };

        if (typeof setBlock === 'function' && !setBlock.__v23Wrapped) {
          const origSetBlock = setBlock;
          const wrappedSetBlock = function (x, y, z, id) {
            let prev = null;
            if (typeof getBlock === 'function') {
              try { prev = getBlock(x, y, z); } catch {}
            }
            const res = origSetBlock.apply(this, arguments);
            if (prev !== null && prev !== id) {
              pushUndoBatchV23([{ x, y, z, prev }]);
              recordMissionProgressV23('build');
            }
            return res;
          };
          wrappedSetBlock.__v23Wrapped = true;
          try { setBlock = wrappedSetBlock; } catch {}
        }

        function undoLastActionV23() {
          if (!v23UndoStack.length) {
            if (typeof showToast === 'function') showToast('↩️ Nessuna azione recente da annullare.');
            return false;
          }
          const batch = v23UndoStack.pop();
          for (let i = batch.length - 1; i >= 0; i--) {
            const it = batch[i];
            if (typeof setBlockRaw === 'function') {
              setBlockRaw(it.x, it.y, it.z, it.prev);
            }
          }
          if (typeof rebuildAllChunks === 'function') rebuildAllChunks();
          updateUndoBtnV23();
          if (typeof showToast === 'function') showToast('↩️ Ultima azione annullata (' + batch.length + ' blocchi)!');
          return true;
        }

        const undoBtn = document.createElement('button');
        undoBtn.type = 'button';
        undoBtn.id = 'v23-btn-undo';
        undoBtn.className = 'hud-btn';
        undoBtn.textContent = '↩️ Annulla (0)';
        undoBtn.addEventListener('click', () => undoLastActionV23());
        const updateUndoBtnV23 = () => {
          undoBtn.textContent = '↩️ Annulla (' + v23UndoStack.length + ')';
        };
        exploreActions.appendChild(undoBtn);

        window.addEventListener('keydown', (e) => {
          if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'z' && !e.shiftKey) {
            if (document.activeElement && /INPUT|TEXTAREA/.test(document.activeElement.tagName)) return;
            e.preventDefault();
            undoLastActionV23();
          }
        });

        // === 3. MODELLI RAPIDI (BLUEPRINTS) ===
        const B = (typeof BLOCK !== 'undefined' && BLOCK) ? BLOCK : {};
        const WOOD = B.WOOD || B.PLANK || 3;
        const PLANK = B.PLANK || B.WOOD || 4;
        const LEAF = B.LEAF || B.LEAVES || 5;
        const GLASS = B.GLASS || 6;
        const STONE = B.STONE || B.BRICK || 2;
        const LAMP = B.LAMP || B.GOLD || PLANK;
        const FLOWER = B.FLOWER || LEAF;
        const AIR = B.AIR || 0;

        function placeBlueprintV23(kind) {
          if (typeof player === 'undefined' || typeof WORLD_X === 'undefined' || typeof setBlockRaw !== 'function') return 0;
          const fx = Math.round(player.x - Math.sin(player.yaw || 0) * 5);
          const fz = Math.round(player.z - Math.cos(player.yaw || 0) * 5);
          const cx = Math.max(4, Math.min(WORLD_X - 5, fx));
          const cz = Math.max(4, Math.min(WORLD_Z - 5, fz));
          const cy = (typeof findSurfaceY === 'function')
            ? Math.max(2, Math.min(WORLD_Y - 10, Math.floor(findSurfaceY(cx, cz))))
            : Math.max(2, Math.floor(player.y));

          const changes = [];
          const put = (dx, dy, dz, id) => {
            const x = cx + dx, y = cy + dy, z = cz + dz;
            if (x < 1 || x >= WORLD_X - 1 || y < 1 || y >= WORLD_Y - 1 || z < 1 || z >= WORLD_Z - 1) return;
            const prev = (typeof getBlock === 'function') ? getBlock(x, y, z) : AIR;
            if (prev !== id) {
              changes.push({ x, y, z, prev });
              setBlockRaw(x, y, z, id);
            }
          };

          let title = 'Modello';
          if (kind === 'house') {
            title = '🏡 Casetta di legno';
            for (let dx = -2; dx <= 2; dx++) {
              for (let dz = -2; dz <= 2; dz++) {
                put(dx, 0, dz, PLANK);
                for (let dy = 1; dy <= 3; dy++) {
                  const wall = Math.abs(dx) === 2 || Math.abs(dz) === 2;
                  const door = dz === 2 && dx === 0 && dy <= 2;
                  const win = dy === 2 && ((Math.abs(dx) === 2 && dz === 0) || (dz === -2 && dx === 0));
                  if (wall && !door) put(dx, dy, dz, win ? GLASS : WOOD);
                  else put(dx, dy, dz, AIR);
                }
                put(dx, 4, dz, PLANK);
              }
            }
            put(0, 3, 0, LAMP);
          } else if (kind === 'tower') {
            title = '🗼 Torretta panoramica';
            for (let dy = 0; dy <= 6; dy++) {
              for (let dx = -1; dx <= 1; dx++) {
                for (let dz = -1; dz <= 1; dz++) {
                  const edge = Math.abs(dx) === 1 || Math.abs(dz) === 1;
                  if (dy === 0 || dy === 6 || edge) put(dx, dy, dz, dy === 6 ? PLANK : STONE);
                  else put(dx, dy, dz, AIR);
                }
              }
            }
            put(0, 7, 0, LAMP);
          } else if (kind === 'tree') {
            title = '🌳 Albero gigante';
            for (let dy = 0; dy <= 4; dy++) put(0, dy, 0, WOOD);
            for (let dx = -2; dx <= 2; dx++) {
              for (let dz = -2; dz <= 2; dz++) {
                for (let dy = 4; dy <= 6; dy++) {
                  if (Math.abs(dx) + Math.abs(dz) + (dy - 4) <= 3) put(dx, dy, dz, LEAF);
                }
              }
            }
          } else if (kind === 'arch') {
            title = '🌸 Arco fiorito';
            for (let dy = 0; dy <= 3; dy++) {
              put(-2, dy, 0, WOOD);
              put(2, dy, 0, WOOD);
            }
            for (let dx = -2; dx <= 2; dx++) put(dx, 4, 0, LEAF);
            put(0, 4, 0, LAMP);
            put(-1, 5, 0, FLOWER);
            put(1, 5, 0, FLOWER);
          } else if (kind === 'bridge') {
            title = '🌉 Ponte di legno';
            for (let dz = -3; dz <= 3; dz++) {
              for (let dx = -1; dx <= 1; dx++) {
                put(dx, 0, dz, PLANK);
              }
              put(-1, 1, dz, dz % 2 === 0 ? WOOD : AIR);
              put(1, 1, dz, dz % 2 === 0 ? WOOD : AIR);
            }
          }

          if (changes.length) {
            pushUndoBatchV23(changes);
            if (typeof rebuildAllChunks === 'function') rebuildAllChunks();
            recordMissionProgressV23('build');
            if (typeof showToast === 'function') showToast(title + ' costruita! (' + changes.length + ' blocchi, annullabile con Undo)');
          }
          return changes.length;
        }

        const bpDialog = createDialogV23('v23-blueprints', '🏗️ Modelli rapidi');
        const bpGrid = document.createElement('div');
        bpGrid.className = 'v23-bp-grid';
        [
          ['house', '🏡 Casetta'],
          ['tower', '🗼 Torretta'],
          ['tree', '🌳 Albero gigante'],
          ['arch', '🌸 Arco fiorito'],
          ['bridge', '🌉 Ponte']
        ].forEach(([kind, label]) => {
          const b = document.createElement('button');
          b.type = 'button';
          b.id = 'v23-bp-' + kind;
          b.textContent = label;
          b.addEventListener('click', () => {
            bpDialog.close();
            placeBlueprintV23(kind);
          });
          bpGrid.appendChild(b);
        });
        const bpClose = document.createElement('button');
        bpClose.type = 'button';
        bpClose.id = 'v23-bp-close';
        bpClose.className = 'hud-btn';
        bpClose.textContent = 'Chiudi';
        bpClose.addEventListener('click', () => bpDialog.close());
        bpDialog.append(bpGrid, bpClose);

        const bpOpenBtn = document.createElement('button');
        bpOpenBtn.type = 'button';
        bpOpenBtn.id = 'v23-btn-blueprints';
        bpOpenBtn.className = 'hud-btn';
        bpOpenBtn.textContent = '🏗️ Modelli';
        bpOpenBtn.addEventListener('click', () => {
          if (!bpDialog.open) bpDialog.showModal();
        });
        exploreActions.appendChild(bpOpenBtn);

        // === 4. MINI-MISSIONI DEL GIORNO ===
        const V23_MISSIONS_KEY = 'eneacraft_missions_v23';
        const todayKeyV23 = () => new Date().toISOString().slice(0, 10);
        const defaultMissionsV23 = () => ({
          date: todayKeyV23(),
          pet: 0,
          build: 0,
          explore: 0
        });
        function loadMissionsV23() {
          try {
            const raw = JSON.parse(localStorage.getItem(V23_MISSIONS_KEY) || 'null');
            if (raw && raw.date === todayKeyV23()) return raw;
          } catch {}
          return defaultMissionsV23();
        }
        function saveMissionsV23(data) {
          try { localStorage.setItem(V23_MISSIONS_KEY, JSON.stringify(data)); } catch {}
        }

        const missionDefsV23 = [
          { key: 'pet', icon: '🐾', label: 'Accarezza 2 amici', target: 2 },
          { key: 'build', icon: '🏗️', label: 'Costruisci 1 modello o blocco', target: 1 },
          { key: 'explore', icon: '🌈', label: 'Cambia atmosfera o scatta una foto', target: 1 }
        ];

        function recordMissionProgressV23(type) {
          const st = loadMissionsV23();
          const def = missionDefsV23.find((m) => m.key === type);
          if (!def) return;
          const wasDone = (st[type] || 0) >= def.target;
          st[type] = Math.min(def.target, (st[type] || 0) + 1);
          saveMissionsV23(st);
          updateMissionButtonV23();
          if (!wasDone && st[type] >= def.target && typeof showToast === 'function') {
            showToast('🏆 Missione completata: ' + def.icon + ' ' + def.label + '!');
          }
        }

        const missionsDialog = createDialogV23('v23-missions', '🎯 Missioni del giorno');
        const missionsList = document.createElement('div');
        missionsList.className = 'v23-mission-list';
        const missionsClose = document.createElement('button');
        missionsClose.type = 'button';
        missionsClose.id = 'v23-missions-close';
        missionsClose.className = 'hud-btn';
        missionsClose.textContent = 'Chiudi';
        missionsClose.addEventListener('click', () => missionsDialog.close());
        missionsDialog.append(missionsList, missionsClose);

        function renderMissionsV23() {
          const st = loadMissionsV23();
          missionsList.innerHTML = missionDefsV23.map((m) => {
            const val = Math.min(m.target, st[m.key] || 0);
            const done = val >= m.target;
            return `<div class="v23-mission-item ${done ? 'done' : ''}"><span>${m.icon} ${m.label}</span><span>${done ? '✅ Fatto' : (val + '/' + m.target)}</span></div>`;
          }).join('');
        }

        const missionsBtn = document.createElement('button');
        missionsBtn.type = 'button';
        missionsBtn.id = 'v23-btn-missions';
        missionsBtn.className = 'hud-btn';
        const updateMissionButtonV23 = () => {
          const st = loadMissionsV23();
          const done = missionDefsV23.filter((m) => (st[m.key] || 0) >= m.target).length;
          missionsBtn.textContent = '🎯 Missioni (' + done + '/' + missionDefsV23.length + ')';
        };
        updateMissionButtonV23();
        missionsBtn.addEventListener('click', () => {
          renderMissionsV23();
          if (!missionsDialog.open) missionsDialog.showModal();
        });
        exploreActions.appendChild(missionsBtn);

        const petBtn = byId('btn-pet-quick');
        if (petBtn) petBtn.addEventListener('click', () => recordMissionProgressV23('pet'));
        const photoBtn = byId('v18-btn-photo');
        if (photoBtn) photoBtn.addEventListener('click', () => recordMissionProgressV23('explore'));

        // === 5. ATMOSFERA ESTESA: GIORNO, TRAMONTO, NOTTE+LUCCIOLE, PIOGGIA, NEVE + ARCOBALENO ===
        let rainPointsV23 = null;
        let fireflyPointsV23 = null;
        let rainbowGroupV23 = null;
        let rainbowTimerV23 = 0;
        let lastWeatherV23 = 0;

        function ensureFxMeshesV23() {
          if (typeof scene === 'undefined' || !scene || typeof THREE === 'undefined') return;
          if (!rainPointsV23) {
            const count = 420;
            const pos = new Float32Array(count * 3);
            for (let i = 0; i < count; i++) {
              pos[i * 3] = (Math.random() - 0.5) * 32;
              pos[i * 3 + 1] = Math.random() * 18;
              pos[i * 3 + 2] = (Math.random() - 0.5) * 32;
            }
            const geo = new THREE.BufferGeometry();
            geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
            const mat = new THREE.PointsMaterial({ color: 0x60a5fa, size: 0.16, transparent: true, opacity: 0.78 });
            rainPointsV23 = new THREE.Points(geo, mat);
            rainPointsV23.visible = false;
            scene.add(rainPointsV23);
          }
          if (!fireflyPointsV23) {
            const count = 110;
            const pos = new Float32Array(count * 3);
            for (let i = 0; i < count; i++) {
              pos[i * 3] = (Math.random() - 0.5) * 28;
              pos[i * 3 + 1] = 1 + Math.random() * 6;
              pos[i * 3 + 2] = (Math.random() - 0.5) * 28;
            }
            const geo = new THREE.BufferGeometry();
            geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
            const mat = new THREE.PointsMaterial({ color: 0xfde047, size: 0.28, transparent: true, opacity: 0.92 });
            fireflyPointsV23 = new THREE.Points(geo, mat);
            fireflyPointsV23.visible = false;
            scene.add(fireflyPointsV23);
          }
          if (!rainbowGroupV23) {
            rainbowGroupV23 = new THREE.Group();
            const colors = [0xef4444, 0xf97316, 0xfacc15, 0x22c55e, 0x3b82f6, 0xa855f7];
            colors.forEach((c, idx) => {
              const geo = new THREE.TorusGeometry(22 - idx * 0.7, 0.32, 6, 36, Math.PI);
              const mat = new THREE.MeshBasicMaterial({ color: c, transparent: true, opacity: 0.55 });
              const arc = new THREE.Mesh(geo, mat);
              rainbowGroupV23.add(arc);
            });
            rainbowGroupV23.visible = false;
            scene.add(rainbowGroupV23);
          }
        }

        const v23Presets = [
          { label: '☀️ Giorno', sky: 0x87ceeb, fog: 0x87ceeb, sun: 1.0, amb: 0.75, snow: false, rain: false, fireflies: false },
          { label: '🌅 Tramonto', sky: 0xf97316, fog: 0xfb923c, sun: 0.85, amb: 0.62, snow: false, rain: false, fireflies: false },
          { label: '🌙 Notte', sky: 0x0f172a, fog: 0x1e293b, sun: 0.35, amb: 0.42, snow: false, rain: false, fireflies: true },
          { label: '🌧️ Pioggia', sky: 0x64748b, fog: 0x94a3b8, sun: 0.62, amb: 0.68, snow: false, rain: true, fireflies: false },
          { label: '❄️ Neve', sky: 0xcbd5e1, fog: 0xdbeafe, sun: 0.8, amb: 0.78, snow: true, rain: false, fireflies: false }
        ];

        let activeWeatherLabelV23 = null;
        function applyWeatherV23(mode) {
          const prev = lastWeatherV23;
          const idx = ((mode % v23Presets.length) + v23Presets.length) % v23Presets.length;
          lastWeatherV23 = idx;
          if (typeof weatherStateV18 !== 'undefined') weatherStateV18 = idx;
          const p = v23Presets[idx];
          ensureFxMeshesV23();

          if (typeof scene !== 'undefined' && scene) {
            scene.background = new THREE.Color(p.sky);
            if (scene.fog) scene.fog.color.setHex(p.fog);
            scene.traverse((obj) => {
              if (obj.isDirectionalLight) obj.intensity = p.sun;
              if (obj.isAmbientLight || obj.isHemisphereLight) obj.intensity = p.amb;
            });
            if (typeof snowPointsV18 !== 'undefined' && snowPointsV18) snowPointsV18.visible = p.snow;
            if (p.snow && typeof applyWeatherV18 === 'function' && (!snowPointsV18)) {
              try { applyWeatherV18(3); } catch {}
              if (typeof weatherStateV18 !== 'undefined') weatherStateV18 = idx;
            }
            if (rainPointsV23) rainPointsV23.visible = p.rain;
            if (fireflyPointsV23) fireflyPointsV23.visible = p.fireflies;
            if (idx === 0 && (prev === 3 || prev === 4) && rainbowGroupV23 && typeof player !== 'undefined') {
              rainbowGroupV23.position.set(player.x, Math.max(2, player.y - 2), player.z - 18);
              rainbowGroupV23.visible = true;
              rainbowTimerV23 = 18;
              if (typeof showToast === 'function') showToast('🌈 È comparso un arcobaleno nel cielo!');
            }
          }

          activeWeatherLabelV23 = p.label;
          const wBtn = byId('v18-btn-weather');
          const tBadge = byId('hud-time-badge');
          if (wBtn) wBtn.textContent = p.label;
          if (tBadge) tBadge.textContent = p.label;
          recordMissionProgressV23('explore');
          if (typeof showToast === 'function') showToast('Atmosfera: ' + p.label);
        }

        // Sostituisce i listener precedenti di #v18-btn-weather con un unico gestore pulito a 5 stati
        const oldWeatherBtn = byId('v18-btn-weather');
        if (oldWeatherBtn && oldWeatherBtn.parentNode) {
          const freshWeatherBtn = oldWeatherBtn.cloneNode(true);
          freshWeatherBtn.textContent = v23Presets[0].label;
          oldWeatherBtn.parentNode.replaceChild(freshWeatherBtn, oldWeatherBtn);
          freshWeatherBtn.addEventListener('click', (e) => {
            e.stopPropagation();
            applyWeatherV23(lastWeatherV23 + 1);
            const optDlg = byId('v20-options');
            if (optDlg && optDlg.open) optDlg.close();
          });
        }

        const timeBadgeV23 = byId('hud-time-badge');
        if (timeBadgeV23) {
          new MutationObserver(() => {
            if (activeWeatherLabelV23 && timeBadgeV23.textContent !== activeWeatherLabelV23) {
              timeBadgeV23.textContent = activeWeatherLabelV23;
            }
          }).observe(timeBadgeV23, { childList: true, characterData: true, subtree: true });
        }

        // Loop leggero per animare pioggia, lucciole e arcobaleno
        let lastFxTs = performance.now();
        function v23FxLoop(now) {
          const dt = Math.min(0.1, (now - lastFxTs) * 0.001);
          lastFxTs = now;
          if (typeof player !== 'undefined' && player) {
            if (rainPointsV23 && rainPointsV23.visible) {
              rainPointsV23.position.set(player.x, Math.max(0, player.y - 4), player.z);
              const arr = rainPointsV23.geometry.attributes.position.array;
              for (let i = 1; i < arr.length; i += 3) {
                arr[i] -= dt * 16;
                if (arr[i] < 0) arr[i] = 18;
              }
              rainPointsV23.geometry.attributes.position.needsUpdate = true;
            }
            if (fireflyPointsV23 && fireflyPointsV23.visible) {
              fireflyPointsV23.position.set(player.x, Math.max(0, player.y - 2), player.z);
              fireflyPointsV23.rotation.y += dt * 0.08;
            }
            if (rainbowGroupV23 && rainbowGroupV23.visible) {
              rainbowTimerV23 -= dt;
              if (rainbowTimerV23 <= 0) rainbowGroupV23.visible = false;
            }
          }
          requestAnimationFrame(v23FxLoop);
        }
        requestAnimationFrame(v23FxLoop);
      }

'''

insert('      window.onload = initGame;', module + '      window.onload = initGame;')
insert(
    '          initHudLayoutV21();\n          initRationalizeV22();',
    '          initHudLayoutV21();\n          initRationalizeV22();\n          initFeaturesV23();'
)

worker = Path('sw.js')
sw, count = re.subn(r"(?m)^const CACHE_NAME = 'eneacraft-v22';$", "const CACHE_NAME = 'eneacraft-v23';", worker.read_text(encoding='utf-8'))
if count != 1:
    raise SystemExit('Expected v22 service worker cache')
page.write_text(html, encoding='utf-8')
worker.write_text(sw, encoding='utf-8')

for i, script in enumerate(re.findall(r'<script(?:\s[^>]*)?>([\s\S]*?)</script>', html)):
    if script.strip():
        Path(f'/tmp/eneacraft-v23-{i}.js').write_text(script, encoding='utf-8')
