from pathlib import Path
import re

p = Path('index.html')
s = p.read_text(encoding='utf-8')
if '// EneaCraft v18:' in s:
    raise SystemExit('v18 already installed')

def change(old, new):
    global s
    if s.count(old) != 1:
        raise SystemExit('Anchor mismatch: ' + old[:100])
    s = s.replace(old, new, 1)

# 0. Move #btn-pet-quick away from the bottom-right crouch button
change(
    """          #btn-pet-quick {
            position: fixed;
            right: 14px;
            bottom: 92px;
            z-index: 44;""",
    """          #btn-pet-quick {
            position: fixed;
            left: 12px;
            top: 64px;
            z-index: 2147483640;"""
)

# 1. Hook pet discovery diary right inside tryPetAnyCharacter
change(
    """        const msg = (best.isClassicMob && best.obj.cuteMsg)
          ? best.obj.cuteMsg
          : (V16_PET_MESSAGES[best.kind] || '❤️ Hai accarezzato un amico felice! ✨');
        showToast(msg);
        return true;""",
    """        const msg = (best.isClassicMob && best.obj.cuteMsg)
          ? best.obj.cuteMsg
          : (V16_PET_MESSAGES[best.kind] || '❤️ Hai accarezzato un amico felice! ✨');
        if (typeof recordPetDiscoveryV18 === 'function') recordPetDiscoveryV18(best.kind, msg);
        showToast(msg);
        return true;"""
)

# 2. Add Scava & Piazza buttons inside Android Auto dock
change(
    """        acts.append(petBtn, jumpBtn, menuBtn, exitAutoBtn);""",
    """        const digBtn = document.createElement('button');
        digBtn.type = 'button';
        digBtn.id = 'btn-auto-dig';
        digBtn.className = 'auto-btn';
        digBtn.innerHTML = '⛏️<span>Scava</span>';
        digBtn.addEventListener('pointerdown', (e) => {
          e.preventDefault(); e.stopPropagation();
          if (typeof triggerAutoDigV18 === 'function') triggerAutoDigV18();
        });
        const placeBtn = document.createElement('button');
        placeBtn.type = 'button';
        placeBtn.id = 'btn-auto-place';
        placeBtn.className = 'auto-btn';
        placeBtn.innerHTML = '🧱<span>Piazza</span>';
        placeBtn.addEventListener('pointerdown', (e) => {
          e.preventDefault(); e.stopPropagation();
          if (typeof triggerAutoPlaceV18 === 'function') triggerAutoPlaceV18();
        });
        acts.append(digBtn, placeBtn, petBtn, jumpBtn, menuBtn, exitAutoBtn);"""
)

change(
    ".auto-actions { grid-template-columns: repeat(2, 74px); }",
    ".auto-actions { grid-template-columns: repeat(3, 68px); }"
)

# 3. Inject Quick Wins v18 module right before window.onload = initGame;
v18_js = r'''
      // EneaCraft v18: Quick Wins (Flight, Home TP, Photo, Pet Diary, Auto Dig/Place, Day/Night/Weather, Mute)
      const V18_DIARY_KEY = 'eneacraft_pet_diary_v18';
      const V18_MUTE_KEY = 'eneacraft_muted_v18';
      const V18_CATALOG = [
        ['puppy', '🐶 Cucciolo'], ['kitten', '🐱 Gattino'], ['bunny', '🐰 Coniglietto'],
        ['chick', '🐥 Pulcino'], ['panda', '🐼 Panda'], ['fossil_rex', '🦖 T-Rex Fossile'],
        ['fossil_tri', '🦕 Triceratopo Fossile'], ['fossil_steg', '🦴 Stegosauro Fossile'],
        ['penguin', '🐧 Pinguino'], ['polarbear', '🐻‍❄️ Orso Polare'], ['crab', '🦀 Granchio'],
        ['camel', '🐪 Cammello'], ['dragon', '🐉 Draghetto'], ['yeti', '❄️ Yeti'],
        ['alien', '👽 Alieno'], ['astronaut', '👩‍🚀 Astronauta'], ['unicorn', '🦄 Unicorno'],
        ['fairy', '🧚 Fatina'], ['dolphin', '🐬 Delfino'], ['shark', '🦈 Squalo'],
        ['turtle', '🐢 Tartaruga'], ['parrot', '🦜 Pappagallo'], ['monkey', '🐒 Scimmietta'],
        ['mushroomman', '🍄 Funghetto'], ['golem', '💎 Golem'], ['robot', '🤖 Robot'],
        ['brachio', '🦕 Brachiosauro'], ['trex', '🦖 T-Rex'], ['tricera', '🦕 Triceratopo'],
        ['stego', '🦕 Stegosauro'], ['fish', '🐠 Pesciolino']
      ];

      let flyModeV18 = false;
      let soundMutedV18 = false;
      let weatherStateV18 = 0;
      let snowPointsV18 = null;

      function loadDiaryV18() {
        try { return JSON.parse(localStorage.getItem(V18_DIARY_KEY) || '{}'); }
        catch { return {}; }
      }
      function saveDiaryV18(data) {
        try { localStorage.setItem(V18_DIARY_KEY, JSON.stringify(data)); } catch {}
      }
      function recordPetDiscoveryV18(kind, msg) {
        const key = String(kind || 'friend').toLowerCase();
        const data = loadDiaryV18();
        if (!data[key]) {
          data[key] = { count: 1, firstSeen: Date.now(), msg: msg || '' };
          saveDiaryV18(data);
          updateDiaryBadgeV18();
          showToast('📖 Nuovo amico aggiunto al Diario! (' + Object.keys(data).length + '/' + V18_CATALOG.length + ')');
        } else {
          data[key].count = (data[key].count || 1) + 1;
          saveDiaryV18(data);
        }
      }
      function updateDiaryBadgeV18() {
        const btn = document.getElementById('v18-btn-diary');
        if (!btn) return;
        const n = Object.keys(loadDiaryV18()).length;
        btn.querySelector('span').textContent = n + '/' + V18_CATALOG.length;
      }

      function triggerAutoDigV18() {
        const nativeBreak = document.getElementById('btn-break') || document.getElementById('touch-break');
        if (nativeBreak) { nativeBreak.click(); return; }
        if (typeof breakTargetBlock === 'function') { breakTargetBlock(); return; }
        if (typeof renderer !== 'undefined' && renderer && renderer.domElement) {
          renderer.domElement.dispatchEvent(new MouseEvent('mousedown', { button: 0, bubbles: true }));
          renderer.domElement.dispatchEvent(new MouseEvent('mouseup', { button: 0, bubbles: true }));
        }
      }
      function triggerAutoPlaceV18() {
        const nativePlace = document.getElementById('btn-place') || document.getElementById('touch-place');
        if (nativePlace) { nativePlace.click(); return; }
        if (typeof placeTargetBlock === 'function') { placeTargetBlock(); return; }
        if (typeof renderer !== 'undefined' && renderer && renderer.domElement) {
          renderer.domElement.dispatchEvent(new MouseEvent('mousedown', { button: 2, bubbles: true }));
          renderer.domElement.dispatchEvent(new MouseEvent('mouseup', { button: 2, bubbles: true }));
        }
      }

      function teleportHomeV18() {
        if (typeof player === 'undefined' || typeof WORLD_X === 'undefined') return;
        const cx = Math.floor(WORLD_X / 2);
        const cz = Math.floor(WORLD_Z / 2);
        let safeY = Math.min(WORLD_Y - 3, 18);
        for (let y = WORLD_Y - 3; y >= 2; y--) {
          const b = getBlock(cx, y - 1, cz);
          const f = getBlock(cx, y, cz);
          const h = getBlock(cx, y + 1, cz);
          if (BLOCK_INFO[b] && BLOCK_INFO[b].solid && (!BLOCK_INFO[f] || !BLOCK_INFO[f].solid) && (!BLOCK_INFO[h] || !BLOCK_INFO[h].solid)) {
            safeY = y + 0.2;
            break;
          }
        }
        player.x = cx + 0.5;
        player.z = cz + 0.5;
        player.y = safeY;
        player.vy = 0;
        showToast('🧭 Tornato al centro del mondo!');
      }

      function takePhotoV18() {
        if (typeof renderer === 'undefined' || !renderer || !renderer.domElement) return;
        try {
          if (typeof scene !== 'undefined' && typeof camera !== 'undefined') {
            renderer.render(scene, camera);
          }
          const url = renderer.domElement.toDataURL('image/png');
          const a = document.createElement('a');
          const ts = new Date().toISOString().replace(/[:.]/g, '-').slice(0, 19);
          a.href = url;
          a.download = 'eneacraft-foto-' + ts + '.png';
          document.body.appendChild(a);
          a.click();
          a.remove();
          showToast('📸 Foto ricordo salvata!');
        } catch (err) {
          showToast('📸 Impossibile salvare la foto su questo browser.');
        }
      }

      function applyWeatherV18(mode) {
        weatherStateV18 = mode % 4;
        const presets = [
          { label: '☀️ Giorno', sky: 0x87ceeb, fog: 0x87ceeb, sun: 1.0, amb: 0.75, snow: false },
          { label: '🌅 Tramonto', sky: 0xf97316, fog: 0xfb923c, sun: 0.85, amb: 0.62, snow: false },
          { label: '🌙 Notte', sky: 0x0f172a, fog: 0x1e293b, sun: 0.35, amb: 0.42, snow: false },
          { label: '❄️ Neve', sky: 0xcbd5e1, fog: 0xdbeafe, sun: 0.8, amb: 0.78, snow: true }
        ];
        const p = presets[weatherStateV18];
        if (typeof scene !== 'undefined' && scene) {
          scene.background = new THREE.Color(p.sky);
          if (scene.fog) scene.fog.color.setHex(p.fog);
          scene.traverse((obj) => {
            if (obj.isDirectionalLight) obj.intensity = p.sun;
            if (obj.isAmbientLight || obj.isHemisphereLight) obj.intensity = p.amb;
          });
          if (p.snow && !snowPointsV18) {
            const count = 350;
            const pos = new Float32Array(count * 3);
            for (let i = 0; i < count; i++) {
              pos[i * 3] = (Math.random() - 0.5) * 32;
              pos[i * 3 + 1] = Math.random() * 18;
              pos[i * 3 + 2] = (Math.random() - 0.5) * 32;
            }
            const geo = new THREE.BufferGeometry();
            geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
            const mat = new THREE.PointsMaterial({ color: 0xffffff, size: 0.22, transparent: true, opacity: 0.85 });
            snowPointsV18 = new THREE.Points(geo, mat);
            scene.add(snowPointsV18);
          }
          if (snowPointsV18) snowPointsV18.visible = p.snow;
        }
        const btn = document.getElementById('v18-btn-weather');
        if (btn) btn.innerHTML = p.label.split(' ')[0] + '<span>' + p.label.split(' ')[1] + '</span>';
        showToast('Atmosfera: ' + p.label);
      }

      function setupMuteWrapperV18() {
        soundMutedV18 = localStorage.getItem(V18_MUTE_KEY) === '1';
        if (typeof SoundFX !== 'undefined' && SoundFX && !SoundFX.__v18Wrapped) {
          Object.keys(SoundFX).forEach((k) => {
            if (typeof SoundFX[k] === 'function') {
              const orig = SoundFX[k].bind(SoundFX);
              SoundFX[k] = (...args) => {
                if (soundMutedV18) return;
                return orig(...args);
              };
            }
          });
          SoundFX.__v18Wrapped = true;
        }
      }

      function openDiaryModalV18() {
        let modal = document.getElementById('v18-diary-modal');
        if (!modal) {
          modal = document.createElement('div');
          modal.id = 'v18-diary-modal';
          modal.setAttribute('role', 'dialog');
          modal.setAttribute('aria-modal', 'true');
          modal.setAttribute('aria-label', 'Diario degli Amici Accarezzati');
          document.body.appendChild(modal);
        }
        const data = loadDiaryV18();
        const foundCount = Object.keys(data).length;
        const cards = V18_CATALOG.map(([k, label]) => {
          const entry = data[k];
          const cls = entry ? 'v18-card found' : 'v18-card locked';
          const count = entry ? ('❤️ ×' + (entry.count || 1)) : '🔒 Da scoprire';
          return `<div class="${cls}"><div>${label}</div><small>${count}</small></div>`;
        }).join('');
        modal.innerHTML = `
          <div class="v18-modal-box">
            <div class="v18-modal-head">
              <h2>📖 Diario degli Amici (${foundCount}/${V18_CATALOG.length})</h2>
              <button type="button" id="v18-diary-close" aria-label="Chiudi diario">✕</button>
            </div>
            <div class="v18-grid">${cards}</div>
          </div>`;
        modal.style.display = 'flex';
        document.getElementById('v18-diary-close').onclick = () => { modal.style.display = 'none'; };
        modal.onclick = (e) => { if (e.target === modal) modal.style.display = 'none'; };
      }

      function initQuickWinsV18() {
        setupMuteWrapperV18();
        const style = document.createElement('style');
        style.textContent = `
          #toast { pointer-events: none !important; }
          #v18-toolbar {
            position: fixed;
            top: 56px;
            left: 10px;
            z-index: 2147483640 !important;
            display: flex;
            flex-direction: row;
            flex-wrap: wrap;
            justify-content: flex-start;
            gap: 6px;
            max-width: 78vw;
            visibility: hidden;
          }
          .v18-tool-btn {
            min-width: 48px;
            min-height: 42px;
            padding: 3px 6px;
            border-radius: 12px;
            border: 1.5px solid rgba(255,255,255,0.45);
            background: rgba(15, 23, 42, 0.88);
            color: #f8fafc;
            font-size: 16px;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            cursor: pointer;
            box-shadow: 0 2px 8px rgba(0,0,0,0.35);
          }
          .v18-tool-btn span { font-size: 10px; font-weight: 600; margin-top: 1px; }
          .v18-tool-btn.active { background: #0284c7; border-color: #facc15; }
          #v18-diary-modal {
            position: fixed;
            inset: 0;
            background: rgba(2, 6, 23, 0.82);
            z-index: 2147483645 !important;
            display: none;
            align-items: center;
            justify-content: center;
            padding: 16px;
          }
          .v18-modal-box {
            background: #0f172a;
            color: #f8fafc;
            border: 2px solid rgba(255,255,255,0.25);
            border-radius: 18px;
            max-width: 540px;
            width: 100%;
            max-height: 82vh;
            display: flex;
            flex-direction: column;
            padding: 14px;
          }
          .v18-modal-head {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 10px;
          }
          .v18-modal-head h2 { font-size: 17px; margin: 0; }
          #v18-diary-close {
            background: #ef4444;
            color: #fff;
            border: none;
            border-radius: 10px;
            width: 34px;
            height: 34px;
            font-size: 16px;
            cursor: pointer;
          }
          .v18-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(128px, 1fr));
            gap: 8px;
            overflow-y: auto;
          }
          .v18-card {
            padding: 8px;
            border-radius: 12px;
            font-size: 13px;
            display: flex;
            flex-direction: column;
            gap: 4px;
          }
          .v18-card.found { background: rgba(16, 185, 129, 0.22); border: 1px solid #34d399; }
          .v18-card.locked { background: rgba(148, 163, 184, 0.14); border: 1px solid rgba(148,163,184,0.3); opacity: 0.7; }
        `;
        document.head.appendChild(style);

        const bar = document.createElement('div');
        bar.id = 'v18-toolbar';
        bar.setAttribute('role', 'toolbar');
        bar.setAttribute('aria-label', 'Strumenti rapidi EneaCraft');

        const mkBtn = (id, icon, text, aria, onClick) => {
          const b = document.createElement('button');
          b.id = id;
          b.type = 'button';
          b.className = 'v18-tool-btn';
          b.setAttribute('aria-label', aria);
          b.innerHTML = icon + '<span>' + text + '</span>';
          b.addEventListener('click', (e) => { e.stopPropagation(); onClick(b); });
          return b;
        };

        const flyBtn = mkBtn('v18-btn-fly', '✈️', 'Vola', 'Attiva o disattiva volo', (b) => {
          flyModeV18 = !flyModeV18;
          b.classList.toggle('active', flyModeV18);
          if (typeof player !== 'undefined') player.vy = 0;
          showToast(flyModeV18 ? '✈️ Modalità Volo ATTIVA (Spazio su, Shift/C giù)' : '✈️ Modalità Volo spenta');
        });
        const homeBtn = mkBtn('v18-btn-home', '🧭', 'Casa', 'Torna al centro del mondo', () => teleportHomeV18());
        const photoBtn = mkBtn('v18-btn-photo', '📸', 'Foto', 'Scatta una foto ricordo', () => takePhotoV18());
        const diaryBtn = mkBtn('v18-btn-diary', '📖', '0/' + V18_CATALOG.length, 'Apri diario degli amici', () => openDiaryModalV18());
        const weatherBtn = mkBtn('v18-btn-weather', '☀️', 'Giorno', 'Cambia atmosfera e meteo', () => applyWeatherV18(weatherStateV18 + 1));
        const muteBtn = mkBtn('v18-btn-mute', soundMutedV18 ? '🔇' : '🔊', soundMutedV18 ? 'Muto' : 'Audio', 'Attiva o disattiva audio', (b) => {
          soundMutedV18 = !soundMutedV18;
          localStorage.setItem(V18_MUTE_KEY, soundMutedV18 ? '1' : '0');
          b.innerHTML = (soundMutedV18 ? '🔇' : '🔊') + '<span>' + (soundMutedV18 ? 'Muto' : 'Audio') + '</span>';
          b.classList.toggle('active', soundMutedV18);
          showToast(soundMutedV18 ? '🔇 Audio disattivato' : '🔊 Audio attivato');
        });
        if (soundMutedV18) muteBtn.classList.add('active');

        bar.append(flyBtn, homeBtn, photoBtn, diaryBtn, weatherBtn, muteBtn);
        document.body.appendChild(bar);
        updateDiaryBadgeV18();

        function placeV18BarsSafely() {
          const hud = document.getElementById('hud-top');
          const hotbar = document.getElementById('hotbar-wrap');
          const overlaps = (a, b) => !(a.right <= b.left || a.left >= b.right || a.bottom <= b.top || a.top >= b.bottom);
          const ur = hud ? hud.getBoundingClientRect() : { bottom: 48, top: 0, height: 48 };
          const hr = hotbar ? hotbar.getBoundingClientRect() : null;
          const baseTop = (ur.height > 0 && ur.top < 120) ? Math.ceil(ur.bottom) + 8 : 56;

          const candidates = [
            { top: baseTop, left: '10px', right: 'auto' },
            { top: baseTop, left: 'auto', right: '10px' },
            { top: 10, left: '10px', right: 'auto' },
            { top: Math.max(10, Math.floor(window.innerHeight * 0.35)), left: '10px', right: 'auto' }
          ];
          for (const c of candidates) {
            bar.style.top = c.top + 'px';
            bar.style.left = c.left;
            bar.style.right = c.right;
            const br = bar.getBoundingClientRect();
            if (!hr || hr.height === 0 || !overlaps(br, hr)) break;
          }
          const brFinal = bar.getBoundingClientRect();
          const quickPet = document.getElementById('btn-pet-quick');
          if (quickPet) {
            quickPet.style.top = Math.ceil(brFinal.bottom + 8) + 'px';
            quickPet.style.left = '12px';
            quickPet.style.right = 'auto';
            quickPet.style.bottom = 'auto';
          }
        }

        function v18Loop() {
          const active = isGameActiveV17();
          bar.style.visibility = active ? 'visible' : 'hidden';
          const autoDock = document.getElementById('auto-dock');
          const quickPet = document.getElementById('btn-pet-quick');
          if (autoDock) autoDock.style.visibility = active ? 'visible' : 'hidden';
          if (quickPet) quickPet.style.visibility = active ? 'visible' : 'hidden';
          if (active) {
            placeV18BarsSafely();
            if (flyModeV18 && typeof player !== 'undefined') {
              player.vy = 0;
              if (typeof keys !== 'undefined') {
                if (keys['Space']) player.y = Math.min((typeof WORLD_Y !== 'undefined' ? WORLD_Y - 2 : 36), player.y + 0.14);
                if (keys['ShiftLeft'] || keys['ShiftRight'] || keys['KeyC']) player.y = Math.max(2, player.y - 0.14);
              }
            }
            if (snowPointsV18 && snowPointsV18.visible && typeof player !== 'undefined') {
              snowPointsV18.position.set(player.x, Math.max(0, player.y - 6), player.z);
              const arr = snowPointsV18.geometry.attributes.position.array;
              for (let i = 1; i < arr.length; i += 3) {
                arr[i] -= 0.06;
                if (arr[i] < 0) arr[i] = 18;
              }
              snowPointsV18.geometry.attributes.position.needsUpdate = true;
            }
          }
          requestAnimationFrame(v18Loop);
        }
        requestAnimationFrame(v18Loop);
      }

'''

change("      window.onload = initGame;", v18_js + "      window.onload = initGame;")
change(
    "          initAndroidAutoMode();\n          setupEventListeners();",
    "          initAndroidAutoMode();\n          initQuickWinsV18();\n          setupEventListeners();"
)

p.write_text(s, encoding='utf-8')

sw = Path('sw.js')
t = sw.read_text(encoding='utf-8')
t, n = re.subn(r"const CACHE_NAME = '[^']+';", "const CACHE_NAME = 'eneacraft-v18';", t, count=1)
if n != 1:
    raise SystemExit('SW cache anchor missing')
sw.write_text(t, encoding='utf-8')

for i, code in enumerate(re.findall(r'<script(?:\s[^>]*)?>([\s\S]*?)</script>', s)):
    if code.strip():
        Path(f'/tmp/eneacraft-v18-{i}.js').write_text(code, encoding='utf-8')
