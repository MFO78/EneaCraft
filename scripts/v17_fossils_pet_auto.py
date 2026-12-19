from pathlib import Path
import re

p = Path('index.html')
s = p.read_text(encoding='utf-8')
if '// EneaCraft v17:' in s:
    raise SystemExit('v17 already installed')

def change(old, new):
    global s
    if s.count(old) != 1:
        raise SystemExit('Anchor mismatch: ' + old[:100])
    s = s.replace(old, new, 1)

# 1. STOP FOSSIL VIBRATION: Skip fossil allies inside updateMobs so only updateFossilAllies controls them!
change(
    """          if (m.isAlly && !m.moving) {
            m.legs.forEach((leg) => { leg.rotation.x *= 0.85; });
            m.group.position.set(m.x, m.y, m.z);
            m.group.rotation.y = m.yaw;
            continue;
          }""",
    """          if (m.isAlly) {
            // EneaCraft v17: Fossil allies are exclusively driven by updateFossilAllies (zero dual-update jitter)
            continue;
          }"""
)

# Replace updateFossilAllies with smooth, damped, jitter-free steering + gentle leg/tail animation
old_ally_start = "      // EneaCraft v15:"
old_ally_end = "      function maybeSpawnFossilOnMine("
i1 = s.index(old_ally_start)
i2 = s.index(old_ally_end)

smooth_ally = r'''      // EneaCraft v17: Smooth, zero-jitter fossil allies with direction lock & damped yaw
      function updateFossilAllies(dt) {
        const tSec = performance.now() * 0.001;
        const clampDt = Math.min(dt, 0.05);
        const findStandY = (bx, curY, bz) => {
          for (const dy of [0, 1, -1, -2]) {
            const by = curY + dy;
            if (by < 1 || by >= WORLD_Y - 2) continue;
            const feet = getBlock(bx, by, bz);
            const head = getBlock(bx, by + 1, bz);
            const floor = getBlock(bx, by - 1, bz);
            if (!BLOCK_INFO[feet].solid && !BLOCK_INFO[head].solid && BLOCK_INFO[floor].solid && feet !== BLOCK.WATER) {
              return by;
            }
          }
          return null;
        };

        const shortestAngleDiff = (from, to) => {
          let d = ((to - from + Math.PI) % (Math.PI * 2)) - Math.PI;
          if (d < -Math.PI) d += Math.PI * 2;
          return d;
        };

        for (let i = 0; i < mobs.length; i++) {
          const m = mobs[i];
          if (!m.isAlly) continue;

          const dx = player.x - m.x;
          const dz = player.z - m.z;
          const dist = Math.hypot(dx, dz);
          const toPlayerYaw = Math.atan2(dx, dz);

          m.dirLockTimer = (m.dirLockTimer || 0) - clampDt;
          m.pauseTimer = (m.pauseTimer || 0) - clampDt;
          if (typeof m.targetYaw !== 'number') m.targetYaw = m.yaw || 0;

          if (m.pauseTimer > 0) {
            m.moving = false;
          } else if (m.dirLockTimer <= 0) {
            let baseYaw = toPlayerYaw;
            if (dist <= 3.0) {
              baseYaw = (m.yaw || 0) + (Math.random() - 0.5) * 1.6;
            }
            const angles = [0, 0.5, -0.5, 1.05, -1.05, 1.7, -1.7];
            let foundYaw = null;
            const curY = Math.round(m.y);
            for (let a = 0; a < angles.length; a++) {
              const cand = baseYaw + angles[a];
              const px = m.x + Math.sin(cand) * 0.75;
              const pz = m.z + Math.cos(cand) * 0.75;
              if (px <= 2 || px >= WORLD_X - 3 || pz <= 2 || pz >= WORLD_Z - 3) continue;
              if (findStandY(Math.floor(px), curY, Math.floor(pz)) !== null) {
                foundYaw = cand;
                break;
              }
            }
            if (foundYaw !== null) {
              m.targetYaw = foundYaw;
              m.dirLockTimer = 1.1 + Math.random() * 0.8;
              m.moving = true;
            } else {
              m.moving = false;
              m.pauseTimer = 0.9;
              m.targetYaw = toPlayerYaw;
            }
          }

          // Smooth yaw interpolation (no instant 180-degree snapping)
          m.yaw += shortestAngleDiff(m.yaw, m.targetYaw) * Math.min(1, clampDt * 5);

          if (m.moving) {
            const spd = dist <= 3.0 ? m.speed * 0.45 : m.speed * 0.78;
            const nx = m.x + Math.sin(m.yaw) * spd * clampDt;
            const nz = m.z + Math.cos(m.yaw) * spd * clampDt;
            const ty = (nx > 2 && nx < WORLD_X - 3 && nz > 2 && nz < WORLD_Z - 3)
              ? findStandY(Math.floor(nx), Math.round(m.y), Math.floor(nz))
              : null;
            if (ty !== null) {
              m.x = nx;
              m.z = nz;
              m.y += (ty - m.y) * Math.min(1, clampDt * 7);
              m.walkPhase = (m.walkPhase || 0) + clampDt * 7;
              const sw = Math.sin(m.walkPhase) * 0.38;
              m.legs.forEach((leg, idx) => { leg.rotation.x = idx % 2 === 0 ? sw : -sw; });
            } else {
              // Hit an obstacle: pause calmly instead of vibrating back and forth
              m.moving = false;
              m.dirLockTimer = 0;
              m.pauseTimer = 0.7;
            }
          } else {
            m.legs.forEach((leg) => { leg.rotation.x *= 0.82; });
          }

          let hop = 0;
          if (m.happyBounce > 0) {
            m.happyBounce = Math.max(0, m.happyBounce - clampDt * 1.4);
            hop = Math.sin(m.happyBounce * Math.PI * 2) * 0.25;
          }
          if (m.tailMesh) {
            m.tailMesh.rotation.y = Math.sin(tSec * (m.moving ? 6 : 3) + i) * 0.24;
          }
          m.group.position.set(m.x, m.y + Math.max(0, hop), m.z);
          m.group.rotation.y = m.yaw;
        }
      }

'''

s = s[:i1] + smooth_ally + s[i2:]

# 2. MAKE EVERY CHARACTER PETTABLE (mouse, touch, E/F/P, AND dedicated HUD button!)
old_pet_start = "      function tryPetExtraCharacter() {"
old_pet_end = "      window.onload = initGame;"
p1 = s.index(old_pet_start)
p2 = s.index(old_pet_end)

universal_pet_and_auto = r'''      function tryPetAnyCharacter() {
        if (!camera) return false;
        const look = new THREE.Vector3();
        camera.getWorldDirection(look);
        let best = null;
        let bestScore = Infinity;

        const consider = (list, defaultKind, extraReach, isClassicMob) => {
          if (!list) return;
          for (let i = 0; i < list.length; i++) {
            const c = list[i];
            const scale = c.scale || 1;
            const cx = c.x, cy = c.y + 0.65 * scale, cz = c.z;
            const dx = cx - player.x, dy = cy - (player.y + 1.3), dz = cz - player.z;
            const dist = Math.hypot(dx, dy, dz);
            const maxDist = (extraReach || 7.5) + scale * 2.2;
            if (dist > maxDist || dist < 0.05) continue;
            const dot = (dx * look.x + dy * look.y + dz * look.z) / dist;
            if (dot < 0.42 && dist > 3.5) continue;
            const score = dist * (1.35 - Math.max(0, dot));
            if (score < bestScore) {
              bestScore = score;
              best = { obj: c, kind: c.kind || c.species || defaultKind, cx, cy, cz, isClassicMob };
            }
          }
        };

        consider(mobs, 'puppy', 7.5, true);
        consider(v13Entities, 'penguin', 8.0, false);
        consider(lostDinos, 'brachio', 10.0, false);
        consider(swimFish, 'fish', 7.5, false);

        if (!best) return false;
        if (best.isClassicMob) {
          best.obj.happyBounce = 1.0;
        } else {
          best.obj.happyTimer = 1.0;
        }
        spawnCuddleBurst(best.cx, best.cy + 0.4, best.cz);
        if (typeof SoundFX !== 'undefined' && SoundFX.pet) SoundFX.pet(best.isClassicMob ? (best.obj.species || 'puppy') : 'puppy');
        const msg = (best.isClassicMob && best.obj.cuteMsg)
          ? best.obj.cuteMsg
          : (V16_PET_MESSAGES[best.kind] || '❤️ Hai accarezzato un amico felice! ✨');
        showToast(msg);
        return true;
      }

      // Hook keyboard (E/F/P) and pointer tap/click to pet any character seamlessly
      window.addEventListener('keydown', (ev) => {
        if ((ev.code === 'KeyE' || ev.code === 'KeyF' || ev.code === 'KeyP') && typeof gameRunning !== 'undefined' && gameRunning) {
          tryPetAnyCharacter();
        }
      });
      window.addEventListener('pointerdown', (ev) => {
        if (typeof gameRunning === 'undefined' || !gameRunning) return;
        if (ev.target && ev.target.closest && ev.target.closest('button, .hud-btn, #auto-dock, #start-screen')) return;
        if (ev.button === 0 || ev.pointerType === 'touch') {
          tryPetAnyCharacter();
        }
      });

      // EneaCraft v17: Android Auto / Car Display Mode (large touch controls, widescreen compact menu, D-Pad support)
      function initAndroidAutoMode() {
        const style = document.createElement('style');
        style.textContent = `
          #auto-dock {
            position: fixed;
            bottom: 12px;
            left: 12px;
            right: 12px;
            display: none;
            justify-content: space-between;
            align-items: flex-end;
            pointer-events: none;
            z-index: 45;
          }
          body.auto-mode #auto-dock { display: flex; }
          .auto-pad, .auto-actions {
            display: grid;
            gap: 8px;
            pointer-events: auto;
          }
          .auto-pad { grid-template-columns: repeat(3, 58px); }
          .auto-actions { grid-template-columns: repeat(2, 74px); }
          .auto-btn {
            min-width: 58px;
            min-height: 58px;
            border-radius: 16px;
            border: 2px solid rgba(255,255,255,0.45);
            background: rgba(15, 23, 42, 0.82);
            color: #f8fafc;
            font-size: 22px;
            font-weight: 700;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            touch-action: none;
            user-select: none;
            box-shadow: 0 4px 12px rgba(0,0,0,0.4);
          }
          .auto-btn span { font-size: 11px; margin-top: 2px; }
          .auto-btn:active, .auto-btn:focus-visible {
            background: #2563eb;
            outline: 3px solid #facc15;
          }
          .auto-btn.pet-btn { background: rgba(219, 39, 119, 0.9); }
          #btn-pet-quick {
            position: fixed;
            right: 14px;
            bottom: 92px;
            z-index: 44;
            min-width: 56px;
            min-height: 56px;
            border-radius: 999px;
            border: 2px solid rgba(255,255,255,0.6);
            background: rgba(219, 39, 119, 0.92);
            color: #fff;
            font-size: 22px;
            box-shadow: 0 4px 14px rgba(0,0,0,0.35);
            cursor: pointer;
          }
          body.auto-mode #btn-pet-quick { display: none; }
          body.auto-mode .world-selector {
            display: flex !important;
            flex-wrap: nowrap !important;
            overflow-x: auto !important;
            gap: 10px !important;
            padding: 8px 4px !important;
            max-width: 94vw !important;
          }
          body.auto-mode .world-option {
            flex: 0 0 auto !important;
            min-width: 112px !important;
            min-height: 64px !important;
            font-size: 15px !important;
          }
          .world-option:focus-visible, button:focus-visible {
            outline: 3px solid #facc15 !important;
            outline-offset: 2px;
          }
          @media (max-height: 560px) and (min-width: 720px) {
            .world-selector {
              display: flex !important;
              flex-wrap: nowrap !important;
              overflow-x: auto !important;
              gap: 8px !important;
            }
            .world-option { flex: 0 0 auto !important; min-width: 104px !important; }
          }
        `;
        document.head.appendChild(style);

        // Quick floating Pet button for all touch/desktop users
        const quickPet = document.createElement('button');
        quickPet.id = 'btn-pet-quick';
        quickPet.type = 'button';
        quickPet.setAttribute('aria-label', 'Accarezza personaggio vicino');
        quickPet.title = 'Accarezza (E)';
        quickPet.textContent = '❤️';
        quickPet.addEventListener('click', (e) => {
          e.stopPropagation();
          if (!tryPetAnyCharacter()) showToast('Avvicinati e guarda un personaggio per accarezzarlo ❤️');
        });
        document.body.appendChild(quickPet);

        // Toggle button for Car / Android Auto mode in start menu
        const startCard = document.querySelector('#start-screen .menu-card, #start-screen');
        if (startCard) {
          const autoToggle = document.createElement('button');
          autoToggle.id = 'btn-auto-mode';
          autoToggle.type = 'button';
          autoToggle.className = 'btn-secondary';
          autoToggle.style.marginTop = '8px';
          autoToggle.textContent = '🚗 Modalità Auto / Touch Grande';
          autoToggle.addEventListener('click', () => {
            const on = document.body.classList.toggle('auto-mode');
            autoToggle.textContent = on ? '🚗 Modalità Auto: ATTIVA' : '🚗 Modalità Auto / Touch Grande';
            showToast(on ? '🚗 Modalità Auto attiva: controlli grandi touch & D-Pad' : 'Modalità standard attiva');
          });
          const btnStart = document.getElementById('btn-start-new');
          if (btnStart && btnStart.parentNode) btnStart.parentNode.insertBefore(autoToggle, btnStart.nextSibling);
          else startCard.appendChild(autoToggle);
        }

        // Auto-enable Car Mode on widescreen low-height car displays (e.g. 800x480, 1280x480)
        if (window.innerWidth >= 720 && window.innerHeight <= 540) {
          document.body.classList.add('auto-mode');
        }

        // Large Car / Touch Control Dock
        const dock = document.createElement('div');
        dock.id = 'auto-dock';
        dock.setAttribute('role', 'region');
        dock.setAttribute('aria-label', 'Controlli Auto e Touch');

        const pad = document.createElement('div');
        pad.className = 'auto-pad';
        const mkHold = (label, sub, keyCode, onHold) => {
          const b = document.createElement('button');
          b.type = 'button';
          b.className = 'auto-btn';
          b.innerHTML = `${label}<span>${sub}</span>`;
          const setState = (down) => {
            if (typeof keys !== 'undefined' && keyCode) keys[keyCode] = down;
            if (onHold) onHold(down);
          };
          b.addEventListener('pointerdown', (e) => { e.preventDefault(); e.stopPropagation(); setState(true); });
          b.addEventListener('pointerup', () => setState(false));
          b.addEventListener('pointerleave', () => setState(false));
          b.addEventListener('pointercancel', () => setState(false));
          return b;
        };

        let autoTurnDir = 0;
        setInterval(() => {
          if (autoTurnDir !== 0 && typeof player !== 'undefined') {
            player.yaw += autoTurnDir * 0.045;
          }
        }, 16);

        pad.append(
          mkHold('↩️', 'Gira Sx', null, (d) => { autoTurnDir = d ? 1 : 0; }),
          mkHold('⬆️', 'Avanti', 'KeyW'),
          mkHold('↪️', 'Gira Dx', null, (d) => { autoTurnDir = d ? -1 : 0; }),
          mkHold('⬅️', 'Sinistra', 'KeyA'),
          mkHold('⬇️', 'Indietro', 'KeyS'),
          mkHold('➡️', 'Destra', 'KeyD')
        );

        const acts = document.createElement('div');
        acts.className = 'auto-actions';
        const petBtn = document.createElement('button');
        petBtn.type = 'button';
        petBtn.className = 'auto-btn pet-btn';
        petBtn.innerHTML = '❤️<span>Carezza</span>';
        petBtn.addEventListener('pointerdown', (e) => {
          e.preventDefault(); e.stopPropagation();
          if (!tryPetAnyCharacter()) showToast('Guarda un personaggio vicino per accarezzarlo ❤️');
        });
        const jumpBtn = mkHold('🦘', 'Salta', 'Space');
        const menuBtn = document.createElement('button');
        menuBtn.type = 'button';
        menuBtn.className = 'auto-btn';
        menuBtn.innerHTML = '🏠<span>Menu</span>';
        menuBtn.addEventListener('click', () => {
          const bMenu = document.getElementById('btn-menu');
          if (bMenu) bMenu.click();
        });
        const exitAutoBtn = document.createElement('button');
        exitAutoBtn.type = 'button';
        exitAutoBtn.className = 'auto-btn';
        exitAutoBtn.innerHTML = '🚗<span>Auto Off</span>';
        exitAutoBtn.addEventListener('click', () => document.body.classList.remove('auto-mode'));

        acts.append(petBtn, jumpBtn, menuBtn, exitAutoBtn);
        dock.append(pad, acts);
        document.body.appendChild(dock);

        // Hide dock while on start screen, show during play
        setInterval(() => {
          const running = typeof gameRunning !== 'undefined' && gameRunning;
          quickPet.style.visibility = running ? 'visible' : 'hidden';
          dock.style.visibility = running ? 'visible' : 'hidden';
        }, 250);
      }

'''

s = s[:p1] + universal_pet_and_auto + s[p2:]

# Call initAndroidAutoMode inside initGame UI setup
change(
    "          expansionUIV13();\n          setupEventListeners();",
    "          expansionUIV13();\n          initAndroidAutoMode();\n          setupEventListeners();"
)

p.write_text(s, encoding='utf-8')

# Bump SW cache to eneacraft-v17
sw = Path('sw.js')
t = sw.read_text(encoding='utf-8')
t, n = re.subn(r"const CACHE_NAME = '[^']+';", "const CACHE_NAME = 'eneacraft-v17';", t, count=1)
if n != 1:
    raise SystemExit('SW cache anchor missing')
sw.write_text(t, encoding='utf-8')

for i, code in enumerate(re.findall(r'<script(?:\s[^>]*)?>([\s\S]*?)</script>', s)):
    if code.strip():
        Path(f'/tmp/eneacraft-v17-{i}.js').write_text(code, encoding='utf-8')
