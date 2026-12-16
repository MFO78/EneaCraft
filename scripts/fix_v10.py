from pathlib import Path
import re

p = Path('index.html')
s = p.read_text(encoding='utf-8')
if '// EneaCraft fix v10:' in s:
    raise SystemExit('v10 fix already installed')

def change(old, new):
    global s
    if s.count(old) != 1:
        raise SystemExit('Anchor mismatch: ' + old[:100])
    s = s.replace(old, new, 1)

# 1. Restore subterranean cavern world under the surface floor and make it huge
old_cave_start = "        } else if (currentBiome === 'cave') {"
old_cave_end = "        } else if (currentBiome === 'noir') {"
i1 = s.index(old_cave_start)
i2 = s.index(old_cave_end)

new_cave_block = """        } else if (currentBiome === 'cave') {
          // EneaCraft fix v10: Gigantic subterranean cavern world under a surface floor
          worldData.fill(BLOCK.AIR);
          const cx = WORLD_X / 2;
          const cz = WORLD_Z / 2;
          for (let x = 0; x < WORLD_X; x++) {
            for (let z = 0; z < WORLD_Z; z++) {
              setBlockRaw(x, 0, z, BLOCK.BEDROCK);
              const floorH = 2 + Math.floor(smoothNoise(x, z, 14, currentSeed) * 3);
              const roofStart = 18 + Math.floor(smoothNoise(x, z, 14, currentSeed + 91) * 2);
              const isEdge = (x <= 1 || x >= WORLD_X - 2 || z <= 1 || z >= WORLD_Z - 2);
              const pillarNoise = smoothNoise(x, z, 7, currentSeed + 202);
              const isPillar = !isEdge && Math.hypot(x - cx, z - cz) > 8 && pillarNoise > 0.78;

              for (let y = 1; y < WORLD_Y - 1; y++) {
                // Strato superiore (pavimento/tetto del mondo sotterraneo) + pavimento inferiore + pilastri giganti
                if (isEdge || y <= floorH || y >= roofStart || isPillar) {
                  let b = BLOCK.STONE;
                  if (y === WORLD_Y - 2 && !isEdge) {
                    b = BLOCK.GRASS;
                  } else if (y === WORLD_Y - 3 && !isEdge) {
                    b = BLOCK.DIRT;
                  } else {
                    const ore = hash2D(x * 11 + y, z * 17, currentSeed + 707);
                    if (ore > 0.965) b = BLOCK.GOLD;
                    else if (ore > 0.935) b = BLOCK.STAR_BLOCK;
                    else if (ore < 0.05) b = BLOCK.MARBLE;
                  }
                  setBlockRaw(x, y, z, b);
                }
              }
            }
          }
"""

s = s[:i1] + new_cave_block + s[i2:]

# Restore Grotte Profonde label, icon, and cavern sky
change(
    "          scene.background.setHex(0x1b1528);\n          scene.fog.color.setHex(0x1b1528);\n          ambientLight.intensity = 0.62;\n          starField.material.opacity = 0.85;\n          dom.timeBadge.textContent = '🪦 Grave Digger';",
    "          scene.background.setHex(0x111827);\n          scene.fog.color.setHex(0x111827);\n          ambientLight.intensity = 0.74;\n          starField.material.opacity = 0;\n          dom.timeBadge.textContent = '⛏️ Grotte Profonde';"
)

change(
    "['cave', '🪦', 'Grave Digger'],",
    "['cave', '⛏️', 'Grotte Profonde'],"
)

# 2. Prevent fossil allies from shaking/jittering when blocked or without space
old_ally = """      function updateFossilAllies(dt) {
        for (let i = 0; i < mobs.length; i++) {
          const m = mobs[i];
          if (!m.isAlly) continue;
          const dx = player.x - m.x;
          const dz = player.z - m.z;
          const dist = Math.hypot(dx, dz);
          if (dist > 2.6) {
            m.moving = true;
            m.walkTimer = 1.5;
            m.yaw = Math.atan2(dx, dz);
            const step = Math.min(dist - 2.2, m.speed * dt);
            const nx = m.x + Math.sin(m.yaw) * step;
            const nz = m.z + Math.cos(m.yaw) * step;
            if (nx > 2 && nx < WORLD_X - 3 && nz > 2 && nz < WORLD_Z - 3) {
              m.x = nx; m.z = nz;
              const sy = findSurfaceY(nx, nz);
              m.y += (sy - m.y) * Math.min(1, dt * 8);
            }
          } else {
            m.moving = false;
            m.yaw = Math.atan2(dx, dz);
          }
        }
      }"""

new_ally = """      function updateFossilAllies(dt) {
        for (let i = 0; i < mobs.length; i++) {
          const m = mobs[i];
          if (!m.isAlly) continue;
          const dx = player.x - m.x;
          const dz = player.z - m.z;
          const dist = Math.hypot(dx, dz);
          if (dist > 2.8) {
            const desiredYaw = Math.atan2(dx, dz);
            const step = Math.min(dist - 2.4, m.speed * dt);
            const nx = m.x + Math.sin(desiredYaw) * step;
            const nz = m.z + Math.cos(desiredYaw) * step;
            const ix = Math.floor(nx);
            const iy = Math.floor(m.y);
            const iz = Math.floor(nz);
            const feetClear = !BLOCK_INFO[getBlock(ix, iy, iz)].solid;
            const headClear = !BLOCK_INFO[getBlock(ix, iy + 1, iz)].solid;
            const groundBelow = BLOCK_INFO[getBlock(ix, iy - 1, iz)].solid;
            if (nx > 2 && nx < WORLD_X - 3 && nz > 2 && nz < WORLD_Z - 3 && feetClear && headClear && groundBelow) {
              m.moving = true;
              m.walkTimer = 1.0;
              m.idleTimer = 0;
              m.yaw = desiredYaw;
              m.x = nx;
              m.z = nz;
            } else {
              // Nessuno spazio per muoversi: resta fermo senza tremare
              m.moving = false;
              m.walkTimer = 0;
              m.idleTimer = 999;
            }
          } else {
            m.moving = false;
            m.walkTimer = 0;
            m.idleTimer = 999;
          }
        }
      }"""

change(old_ally, new_ally)

# Keep fossil allies still inside updateMobs when m.moving is false
change(
    "          if (m.moving) {",
    "          if (m.isAlly && !m.moving) {\n            m.legs.forEach((leg) => { leg.rotation.x = 0; });\n            m.group.position.set(m.x, m.y, m.z);\n            m.group.rotation.y = m.yaw;\n            continue;\n          }\n          if (m.moving) {"
)

p.write_text(s, encoding='utf-8')

# Bump SW cache to eneacraft-v10
sw = Path('sw.js')
t = sw.read_text(encoding='utf-8')
t, n = re.subn(r"const CACHE_NAME = '[^']+';", "const CACHE_NAME = 'eneacraft-v10';", t, count=1)
if n != 1:
    raise SystemExit('SW cache anchor missing')
sw.write_text(t, encoding='utf-8')

for i, code in enumerate(re.findall(r'<script(?:\s[^>]*)?>([\s\S]*?)</script>', s)):
    if code.strip():
        Path(f'/tmp/eneacraft-v10-{i}.js').write_text(code, encoding='utf-8')
