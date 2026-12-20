from pathlib import Path
import re

page = Path('index.html')
html = page.read_text(encoding='utf-8')
if 'function initBlueprintsV24()' in html:
    raise SystemExit('v24 already installed')


def insert(old, new):
    global html
    if html.count(old) != 1:
        raise SystemExit(f'Expected exactly one v24 anchor: {old!r}')
    html = html.replace(old, new, 1)


module = r'''
      // EneaCraft v24: Interactive 3D Blueprint Placement, 10 Models, and Real Undo
      function initBlueprintsV24() {
        const byId = (id) => document.getElementById(id);
        const bpDialog = byId('v23-blueprints');
        const bpGrid = bpDialog ? bpDialog.querySelector('.v23-bp-grid') : null;
        if (!bpDialog || !bpGrid) return;

        const style = document.createElement('style');
        style.id = 'v24-blueprints-style';
        style.textContent = `
          #v24-place-bar {
            position: fixed;
            left: 50%;
            bottom: 84px;
            transform: translateX(-50%);
            z-index: 2147483642;
            display: none;
            flex-wrap: wrap;
            align-items: center;
            justify-content: center;
            gap: 6px;
            max-width: 94vw;
            padding: 8px 12px;
            border-radius: 16px;
            background: rgba(15, 23, 42, 0.92);
            border: 2px solid #38bdf8;
            color: #f8fafc;
            box-shadow: 0 8px 24px rgba(2, 6, 23, 0.45);
          }
          #v24-place-bar.active { display: flex; }
          #v24-place-label {
            font-size: 13px;
            font-weight: 700;
            padding: 0 6px;
            color: #bae6fd;
          }
          #v24-place-bar button {
            min-height: 36px;
            padding: 6px 10px;
            border-radius: 10px;
            border: 1.5px solid #7dd3fc;
            background: #f8fafc;
            color: #0f172a;
            font-weight: 700;
            font-size: 12px;
            cursor: pointer;
          }
          #v24-place-confirm {
            background: #16a34a !important;
            border-color: #4ade80 !important;
            color: #ffffff !important;
          }
          #v24-place-cancel {
            background: #ef4444 !important;
            border-color: #fca5a5 !important;
            color: #ffffff !important;
          }
        `;
        document.head.appendChild(style);

        const B = (typeof BLOCK !== 'undefined' && BLOCK) ? BLOCK : {};
        const AIR = B.AIR || 0;
        const STONE = B.STONE || 2;
        const WOOD = B.WOOD || 3;
        const PLANK = B.PLANK || B.WOOD || 4;
        const LEAF = B.LEAVES || B.LEAF || 5;
        const GLASS = B.GLASS || 6;
        const WATER = B.WATER || 7;
        const FLOWER = B.BLOSSOM || B.FLOWER || LEAF;
        const LAMP = B.LAMP || B.GOLD || PLANK;
        const MARBLE = B.MARBLE || STONE;
        const GOLD = B.GOLD || LAMP;
        const OBSIDIAN = B.OBSIDIAN || STONE;

        // Genera lista di blocchi relativi (dx, dy, dz, id) per ciascuno dei 10 modelli
        function buildBlueprintBlocksV24(kind) {
          const list = [];
          const put = (dx, dy, dz, id) => list.push([dx, dy, dz, id]);

          if (kind === 'house') {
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
            for (let dx = -1; dx <= 1; dx++) for (let dz = -1; dz <= 1; dz++) put(dx, 5, dz, WOOD);
            put(0, 3, 0, LAMP);
          } else if (kind === 'castle') {
            for (let dx = -3; dx <= 3; dx++) {
              for (let dz = -3; dz <= 3; dz++) {
                put(dx, 0, dz, STONE);
                const corner = Math.abs(dx) >= 2 && Math.abs(dz) >= 2;
                const wall = Math.abs(dx) === 3 || Math.abs(dz) === 3;
                const gate = dz === 3 && Math.abs(dx) <= 1;
                if (corner) {
                  for (let dy = 1; dy <= 5; dy++) put(dx, dy, dz, MARBLE);
                  if (Math.abs(dx) === 3 && Math.abs(dz) === 3) put(dx, 6, dz, LAMP);
                } else if (wall) {
                  for (let dy = 1; dy <= 3; dy++) {
                    if (!(gate && dy <= 2)) put(dx, dy, dz, STONE);
                  }
                  if ((dx + dz) % 2 === 0) put(dx, 4, dz, STONE);
                }
              }
            }
            put(0, 1, 0, GOLD);
            put(0, 2, 0, LAMP);
          } else if (kind === 'tower') {
            for (let dy = 0; dy <= 6; dy++) {
              for (let dx = -1; dx <= 1; dx++) {
                for (let dz = -1; dz <= 1; dz++) {
                  const edge = Math.abs(dx) === 1 || Math.abs(dz) === 1;
                  const door = dy >= 1 && dy <= 2 && dz === 1 && dx === 0;
                  if (dy === 0 || dy === 6 || (edge && !door)) put(dx, dy, dz, dy === 6 ? PLANK : STONE);
                  else put(dx, dy, dz, AIR);
                }
              }
            }
            put(-1, 7, -1, STONE); put(1, 7, -1, STONE); put(-1, 7, 1, STONE); put(1, 7, 1, STONE);
            put(0, 7, 0, LAMP);
          } else if (kind === 'tree') {
            for (let dy = 0; dy <= 4; dy++) put(0, dy, 0, WOOD);
            put(1, 0, 0, WOOD); put(-1, 0, 0, WOOD); put(0, 0, 1, WOOD); put(0, 0, -1, WOOD);
            for (let dx = -2; dx <= 2; dx++) {
              for (let dz = -2; dz <= 2; dz++) {
                for (let dy = 4; dy <= 6; dy++) {
                  if (Math.abs(dx) + Math.abs(dz) + (dy - 4) <= 3) put(dx, dy, dz, LEAF);
                }
              }
            }
            put(0, 7, 0, LEAF);
          } else if (kind === 'arch') {
            for (let dy = 0; dy <= 3; dy++) { put(-2, dy, 0, WOOD); put(2, dy, 0, WOOD); }
            for (let dx = -2; dx <= 2; dx++) put(dx, 4, 0, LEAF);
            put(0, 4, 0, LAMP);
            put(-1, 5, 0, FLOWER); put(1, 5, 0, FLOWER);
          } else if (kind === 'bridge') {
            for (let dz = -3; dz <= 3; dz++) {
              for (let dx = -1; dx <= 1; dx++) put(dx, 0, dz, PLANK);
              put(-1, 1, dz, dz % 2 === 0 ? WOOD : AIR);
              put(1, 1, dz, dz % 2 === 0 ? WOOD : AIR);
            }
            put(-1, 2, -3, LAMP); put(1, 2, 3, LAMP);
          } else if (kind === 'fountain') {
            for (let dx = -2; dx <= 2; dx++) {
              for (let dz = -2; dz <= 2; dz++) {
                const rim = Math.abs(dx) === 2 || Math.abs(dz) === 2;
                put(dx, 0, dz, MARBLE);
                put(dx, 1, dz, rim ? MARBLE : WATER);
              }
            }
            put(0, 1, 0, MARBLE);
            put(0, 2, 0, MARBLE);
            put(0, 3, 0, WATER);
            put(0, 4, 0, LAMP);
          } else if (kind === 'rocket') {
            put(-2, 0, 0, OBSIDIAN); put(2, 0, 0, OBSIDIAN); put(0, 0, -2, OBSIDIAN); put(0, 0, 2, OBSIDIAN);
            for (let dy = 0; dy <= 6; dy++) {
              for (let dx = -1; dx <= 1; dx++) {
                for (let dz = -1; dz <= 1; dz++) {
                  if (Math.abs(dx) + Math.abs(dz) <= 1) {
                    const id = dy === 0 ? LAMP : (dy === 4 && dz === 1 && dx === 0 ? GLASS : MARBLE);
                    put(dx, dy, dz, id);
                  }
                }
              }
            }
            put(0, 7, 0, GOLD);
            put(0, 8, 0, LAMP);
          } else if (kind === 'tent') {
            for (let dz = -2; dz <= 2; dz++) {
              for (let dx = -2; dx <= 2; dx++) put(dx, 0, dz, PLANK);
              put(-2, 1, dz, WOOD); put(2, 1, dz, WOOD);
              put(-1, 2, dz, PLANK); put(1, 2, dz, PLANK);
              put(0, 3, dz, PLANK);
            }
            put(0, 1, 3, LAMP);
          } else if (kind === 'gazebo') {
            for (let dx = -2; dx <= 2; dx++) {
              for (let dz = -2; dz <= 2; dz++) {
                put(dx, 0, dz, PLANK);
                put(dx, 4, dz, WOOD);
              }
            }
            for (let dy = 1; dy <= 3; dy++) {
              put(-2, dy, -2, WOOD); put(2, dy, -2, WOOD);
              put(-2, dy, 2, WOOD); put(2, dy, 2, WOOD);
            }
            put(0, 3, 0, LAMP);
            put(-2, 1, 0, FLOWER); put(2, 1, 0, FLOWER);
          }
          return list;
        }

        const modelsV24 = [
          ['house', '🏡 Casetta'],
          ['castle', '🏰 Mini Castello'],
          ['tower', '🗼 Torretta'],
          ['tree', '🌳 Albero gigante'],
          ['arch', '🌸 Arco fiorito'],
          ['bridge', '🌉 Ponte'],
          ['fountain', '⛲ Fontana'],
          ['rocket', '🚀 Razzo spaziale'],
          ['tent', '⛺ Tenda'],
          ['gazebo', '🏟️ Gazebo']
        ];

        // Sistema Undo potenziato che cattura anche setBlockAndRebuild
        const v24UndoStack = [];
        const undoBtn = byId('v23-btn-undo');
        const refreshUndoLabelV24 = () => {
          const b = byId('v23-btn-undo');
          if (b) b.textContent = '↩️ Annulla (' + v24UndoStack.length + ')';
        };
        const pushUndoV24 = (batch) => {
          if (!batch || !batch.length) return;
          v24UndoStack.push(batch);
          if (v24UndoStack.length > 25) v24UndoStack.shift();
          refreshUndoLabelV24();
        };

        if (typeof setBlockAndRebuild === 'function' && !setBlockAndRebuild.__v24Wrapped) {
          const origSBR = setBlockAndRebuild;
          const wrappedSBR = function (x, y, z, id) {
            let prev = null;
            if (typeof getBlock === 'function') {
              try { prev = getBlock(x, y, z); } catch {}
            }
            const r = origSBR.apply(this, arguments);
            if (prev !== null && prev !== id) pushUndoV24([{ x, y, z, prev }]);
            return r;
          };
          wrappedSBR.__v24Wrapped = true;
          try { setBlockAndRebuild = wrappedSBR; } catch {}
        }

        function undoV24() {
          if (!v24UndoStack.length) {
            if (typeof showToast === 'function') showToast('↩️ Nessuna azione recente da annullare.');
            return false;
          }
          const batch = v24UndoStack.pop();
          for (let i = batch.length - 1; i >= 0; i--) {
            const it = batch[i];
            if (typeof setBlockRaw === 'function') setBlockRaw(it.x, it.y, it.z, it.prev);
          }
          if (typeof rebuildAllChunks === 'function') rebuildAllChunks();
          refreshUndoLabelV24();
          if (typeof showToast === 'function') showToast('↩️ Azione annullata (' + batch.length + ' blocchi ripristinati).');
          return true;
        }

        if (undoBtn && undoBtn.parentNode) {
          const cleanUndo = undoBtn.cloneNode(true);
          undoBtn.parentNode.replaceChild(cleanUndo, undoBtn);
          cleanUndo.addEventListener('click', () => undoV24());
        }

        // === MODALITÀ PIAZZAMENTO INTERATTIVA CON ANTEPRIMA 3D ===
        let placeState = null;
        const bar = document.createElement('div');
        bar.id = 'v24-place-bar';
        bar.setAttribute('role', 'region');
        bar.setAttribute('aria-label', 'Posizionamento modello 3D');
        bar.innerHTML = `
          <span id="v24-place-label">Modello</span>
          <button type="button" id="v24-place-near" aria-label="Avvicina modello">➖</button>
          <button type="button" id="v24-place-far" aria-label="Allontana modello">➕</button>
          <button type="button" id="v24-place-rot">🔄 Ruota</button>
          <button type="button" id="v24-place-confirm">✅ Costruisci qui</button>
          <button type="button" id="v24-place-cancel">❌ Annulla</button>
        `;
        document.body.appendChild(bar);

        const rotCoord = (dx, dz, rot) => {
          if (rot === 1) return [-dz, dx];
          if (rot === 2) return [-dx, -dz];
          if (rot === 3) return [dz, -dx];
          return [dx, dz];
        };

        function computeTargetOriginV24(dist) {
          if (typeof player === 'undefined' || typeof WORLD_X === 'undefined') return { cx: 16, cy: 8, cz: 16 };
          let dirX = 0, dirZ = -1;
          if (typeof camera !== 'undefined' && camera && typeof THREE !== 'undefined') {
            const v = new THREE.Vector3();
            camera.getWorldDirection(v);
            const len = Math.hypot(v.x, v.z);
            if (len > 0.01) { dirX = v.x / len; dirZ = v.z / len; }
          } else {
            dirX = -Math.sin(player.yaw || 0);
            dirZ = -Math.cos(player.yaw || 0);
          }
          const cx = Math.max(4, Math.min(WORLD_X - 5, Math.round(player.x + dirX * dist)));
          const cz = Math.max(4, Math.min(WORLD_Z - 5, Math.round(player.z + dirZ * dist)));
          let cy = Math.max(2, Math.floor(player.y));
          if (typeof findSurfaceY === 'function') {
            const sy = findSurfaceY(cx, cz);
            if (Number.isFinite(sy)) cy = Math.max(2, Math.min(WORLD_Y - 10, Math.floor(sy)));
          }
          return { cx, cy, cz };
        }

        function clearPlacementV24() {
          if (placeState && placeState.ghostGroup && typeof scene !== 'undefined' && scene) {
            scene.remove(placeState.ghostGroup);
          }
          placeState = null;
          bar.classList.remove('active');
        }

        function buildGhostV24(blocks, rot) {
          if (typeof THREE === 'undefined') return null;
          const group = new THREE.Group();
          const geo = new THREE.BoxGeometry(0.96, 0.96, 0.96);
          const mat = new THREE.MeshBasicMaterial({
            color: 0x38bdf8,
            transparent: true,
            opacity: 0.42,
            wireframe: false
          });
          const edgeMat = new THREE.MeshBasicMaterial({
            color: 0xe0f2fe,
            wireframe: true,
            transparent: true,
            opacity: 0.75
          });
          for (let i = 0; i < blocks.length; i++) {
            const [dx, dy, dz, id] = blocks[i];
            if (id === AIR) continue;
            const [rx, rz] = rotCoord(dx, dz, rot);
            const m = new THREE.Mesh(geo, mat);
            m.position.set(rx + 0.5, dy + 0.5, rz + 0.5);
            group.add(m);
            if (blocks.length <= 140) {
              const e = new THREE.Mesh(geo, edgeMat);
              e.position.copy(m.position);
              group.add(e);
            }
          }
          return group;
        }

        function startPlacementV24(kind, label) {
          clearPlacementV24();
          const blocks = buildBlueprintBlocksV24(kind);
          const dist = 6;
          const rot = 0;
          const ghostGroup = buildGhostV24(blocks, rot);
          const pos = computeTargetOriginV24(dist);
          if (ghostGroup && typeof scene !== 'undefined' && scene) {
            ghostGroup.position.set(pos.cx, pos.cy, pos.cz);
            scene.add(ghostGroup);
          }
          placeState = { kind, label, rot, dist, blocks, ghostGroup, ...pos };
          byId('v24-place-label').textContent = label + ' (' + dist + 'm)';
          bar.classList.add('active');
          if (typeof showToast === 'function') {
            showToast('👁️ Muoviti per scegliere dove piazzare ' + label + ', poi premi «Costruisci qui».');
          }
        }

        function confirmPlacementV24() {
          if (!placeState || typeof setBlockRaw !== 'function') return 0;
          const { blocks, rot, cx, cy, cz, label } = placeState;
          const changes = [];
          for (let i = 0; i < blocks.length; i++) {
            const [dx, dy, dz, id] = blocks[i];
            const [rx, rz] = rotCoord(dx, dz, rot);
            const x = cx + rx, y = cy + dy, z = cz + rz;
            if (x < 1 || x >= WORLD_X - 1 || y < 1 || y >= WORLD_Y - 1 || z < 1 || z >= WORLD_Z - 1) continue;
            const prev = (typeof getBlock === 'function') ? getBlock(x, y, z) : AIR;
            if (prev !== id) {
              changes.push({ x, y, z, prev });
              setBlockRaw(x, y, z, id);
            }
          }
          clearPlacementV24();
          if (changes.length) {
            pushUndoV24(changes);
            if (typeof rebuildAllChunks === 'function') rebuildAllChunks();
            if (typeof SoundFX !== 'undefined' && SoundFX && typeof SoundFX.place === 'function') {
              try { SoundFX.place(); } catch {}
            }
            if (typeof showToast === 'function') {
              showToast('✨ ' + label + ' costruito! (' + changes.length + ' blocchi)');
            }
          }
          return changes.length;
        }

        byId('v24-place-near').addEventListener('click', () => {
          if (!placeState) return;
          placeState.dist = Math.max(4, placeState.dist - 1);
          byId('v24-place-label').textContent = placeState.label + ' (' + placeState.dist + 'm)';
        });
        byId('v24-place-far').addEventListener('click', () => {
          if (!placeState) return;
          placeState.dist = Math.min(12, placeState.dist + 1);
          byId('v24-place-label').textContent = placeState.label + ' (' + placeState.dist + 'm)';
        });
        byId('v24-place-rot').addEventListener('click', () => {
          if (!placeState) return;
          placeState.rot = (placeState.rot + 1) % 4;
          if (placeState.ghostGroup && typeof scene !== 'undefined' && scene) scene.remove(placeState.ghostGroup);
          placeState.ghostGroup = buildGhostV24(placeState.blocks, placeState.rot);
          if (placeState.ghostGroup && typeof scene !== 'undefined' && scene) {
            placeState.ghostGroup.position.set(placeState.cx, placeState.cy, placeState.cz);
            scene.add(placeState.ghostGroup);
          }
        });
        byId('v24-place-confirm').addEventListener('click', () => confirmPlacementV24());
        byId('v24-place-cancel').addEventListener('click', () => {
          clearPlacementV24();
          if (typeof showToast === 'function') showToast('Piazzamento annullato.');
        });

        window.addEventListener('keydown', (e) => {
          if (!placeState) return;
          if (e.key === 'r' || e.key === 'R') {
            byId('v24-place-rot').click();
          } else if (e.key === 'Enter') {
            e.preventDefault();
            confirmPlacementV24();
          } else if (e.key === 'Escape') {
            clearPlacementV24();
          }
        });

        function v24GhostLoop() {
          if (placeState && placeState.ghostGroup) {
            const pos = computeTargetOriginV24(placeState.dist);
            placeState.cx = pos.cx;
            placeState.cy = pos.cy;
            placeState.cz = pos.cz;
            placeState.ghostGroup.position.set(pos.cx, pos.cy, pos.cz);
          }
          requestAnimationFrame(v24GhostLoop);
        }
        requestAnimationFrame(v24GhostLoop);

        bpGrid.innerHTML = '';
        modelsV24.forEach(([kind, label]) => {
          const btn = document.createElement('button');
          btn.type = 'button';
          btn.id = 'v24-bp-' + kind;
          btn.textContent = label;
          btn.addEventListener('click', () => {
            bpDialog.close();
            startPlacementV24(kind, label);
          });
          bpGrid.appendChild(btn);
        });

        window.__v24Blueprints = {
          getState: () => placeState ? { kind: placeState.kind, cx: placeState.cx, cy: placeState.cy, cz: placeState.cz, dist: placeState.dist, rot: placeState.rot } : null,
          undoCount: () => v24UndoStack.length,
          countSolidAround: (cx, cy, cz, r) => {
            if (typeof getBlock !== 'function') return 0;
            let count = 0;
            for (let dx = -r; dx <= r; dx++) {
              for (let dy = 0; dy <= 6; dy++) {
                for (let dz = -r; dz <= r; dz++) {
                  if (getBlock(cx + dx, cy + dy, cz + dz) !== 0) count++;
                }
              }
            }
            return count;
          }
        };
      }

'''

insert('      window.onload = initGame;', module + '      window.onload = initGame;')
insert(
    '          initRationalizeV22();\n          initFeaturesV23();',
    '          initRationalizeV22();\n          initFeaturesV23();\n          initBlueprintsV24();'
)

worker = Path('sw.js')
sw, count = re.subn(r"(?m)^const CACHE_NAME = 'eneacraft-v23';$", "const CACHE_NAME = 'eneacraft-v24';", worker.read_text(encoding='utf-8'))
if count != 1:
    raise SystemExit('Expected v23 service worker cache')
page.write_text(html, encoding='utf-8')
worker.write_text(sw, encoding='utf-8')

for i, script in enumerate(re.findall(r'<script(?:\s[^>]*)?>([\s\S]*?)</script>', html)):
    if script.strip():
        Path(f'/tmp/eneacraft-v24-{i}.js').write_text(script, encoding='utf-8')
