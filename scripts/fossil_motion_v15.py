from pathlib import Path
import re

p = Path('index.html')
s = p.read_text(encoding='utf-8')
if '// EneaCraft v15:' in s:
    raise SystemExit('v15 fossil motion already installed')

def change(old, new):
    global s
    if s.count(old) != 1:
        raise SystemExit('Anchor mismatch: ' + old[:100])
    s = s.replace(old, new, 1)

old_ally_start = "      function updateFossilAllies(dt) {"
old_ally_end = "      function maybeSpawnFossilOnMine("
i1 = s.index(old_ally_start)
i2 = s.index(old_ally_end)

new_ally = r'''      // EneaCraft v15: Lively fossil allies that steer around blocks, wander when free, and wag tail without jitter
      function updateFossilAllies(dt) {
        const tSec = performance.now() * 0.001;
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

        for (let i = 0; i < mobs.length; i++) {
          const m = mobs[i];
          if (!m.isAlly) continue;

          const dx = player.x - m.x;
          const dz = player.z - m.z;
          const dist = Math.hypot(dx, dz);
          const toPlayerYaw = Math.atan2(dx, dz);

          let baseYaw = toPlayerYaw;
          let moveSpeed = m.speed;
          if (dist <= 2.4) {
            // Vicino al giocatore: gironzola con calma se c'e' spazio invece di restare una statua
            m.wanderTimer = (m.wanderTimer || 0) - dt;
            if (m.wanderTimer <= 0) {
              m.wanderYaw = Math.random() * Math.PI * 2;
              m.wanderTimer = 1.8 + Math.random() * 2.5;
            }
            baseYaw = m.wanderYaw;
            moveSpeed = m.speed * 0.52;
          }

          // Prova la direzione principale e angoli laterali per aggirare ostacoli e uscire dalle nicchie
          const angles = [0, 0.55, -0.55, 1.15, -1.15, 1.8, -1.8, Math.PI];
          let chosen = null;
          const curY = Math.round(m.y);
          for (let a = 0; a < angles.length; a++) {
            const candYaw = baseYaw + angles[a];
            const probeDist = Math.max(0.45, moveSpeed * dt);
            const px = m.x + Math.sin(candYaw) * probeDist;
            const pz = m.z + Math.cos(candYaw) * probeDist;
            if (px <= 2 || px >= WORLD_X - 3 || pz <= 2 || pz >= WORLD_Z - 3) continue;
            const ty = findStandY(Math.floor(px), curY, Math.floor(pz));
            if (ty !== null) {
              chosen = { yaw: candYaw, ty };
              break;
            }
          }

          if (chosen) {
            const step = moveSpeed * dt;
            m.x += Math.sin(chosen.yaw) * step;
            m.z += Math.cos(chosen.yaw) * step;
            m.y += (chosen.ty - m.y) * Math.min(1, dt * 9);
            m.yaw = chosen.yaw;
            m.moving = true;
            m.walkTimer = 1.0;
            m.idleTimer = 0;
          } else {
            // Chiuso in uno spazio minuscolo: non trema sulla posizione ma resta vivo guardando verso il giocatore e scodinzolando
            m.moving = false;
            m.walkTimer = 0;
            m.idleTimer = 999;
            m.yaw += (toPlayerYaw - m.yaw) * Math.min(1, dt * 3);
          }

          if (m.tailMesh) {
            m.tailMesh.rotation.y = Math.sin(tSec * (m.moving ? 9 : 4.5) + i) * 0.32;
          }
        }
      }

'''

s = s[:i1] + new_ally + s[i2:]

# Keep legs gently animated when moving, and allow smooth idle pose without jitter
change(
    """          if (m.isAlly && !m.moving) {
            m.legs.forEach((leg) => { leg.rotation.x = 0; });
            m.group.position.set(m.x, m.y, m.z);
            m.group.rotation.y = m.yaw;
            continue;
          }""",
    """          if (m.isAlly && !m.moving) {
            m.legs.forEach((leg) => { leg.rotation.x *= 0.85; });
            m.group.position.set(m.x, m.y, m.z);
            m.group.rotation.y = m.yaw;
            continue;
          }"""
)

p.write_text(s, encoding='utf-8')

# Bump SW cache to eneacraft-v15
sw = Path('sw.js')
t = sw.read_text(encoding='utf-8')
t, n = re.subn(r"const CACHE_NAME = '[^']+';", "const CACHE_NAME = 'eneacraft-v15';", t, count=1)
if n != 1:
    raise SystemExit('SW cache anchor missing')
sw.write_text(t, encoding='utf-8')

for i, code in enumerate(re.findall(r'<script(?:\s[^>]*)?>([\s\S]*?)</script>', s)):
    if code.strip():
        Path(f'/tmp/eneacraft-v15-{i}.js').write_text(code, encoding='utf-8')
