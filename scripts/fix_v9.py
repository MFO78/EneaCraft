from pathlib import Path
import re

p = Path('index.html')
s = p.read_text(encoding='utf-8')
if '// EneaCraft fix v9:' in s:
    raise SystemExit('v9 fix already installed')

def change(old, new):
    global s
    if s.count(old) != 1:
        raise SystemExit('Anchor mismatch: ' + old[:100])
    s = s.replace(old, new, 1)

# 1. Replace cave terrain with Grave Digger (gothic graveyard + underground catacombs)
old_cave = """        } else if (currentBiome === 'cave') {
          worldData.fill(BLOCK.AIR);
          for (let x = 0; x < WORLD_X; x++) {
            for (let z = 0; z < WORLD_Z; z++) {
              setBlockRaw(x, 0, z, BLOCK.BEDROCK);
              const floorH = 2 + Math.floor(smoothNoise(x, z, 8, currentSeed) * 4);
              const ceilH = 14 + Math.floor(smoothNoise(x, z, 10, currentSeed + 91) * 4);
              for (let y = 1; y < WORLD_Y - 2; y++) {
                const isRoom = Math.hypot(x - WORLD_X / 2, z - WORLD_Z / 2) < 6 && y >= floorH + 1 && y <= floorH + 6;
                const tunnel = smoothNoise(x + y * 2, z - y * 2, 7, currentSeed + 202) > 0.46;
                if (y <= floorH || y >= ceilH || (!isRoom && !tunnel)) {
                  const ore = hash2D(x * 11 + y, z * 17, currentSeed + 707);
                  let b = BLOCK.STONE;
                  if (ore > 0.97) b = BLOCK.GOLD;
                  else if (ore > 0.945) b = BLOCK.STAR_BLOCK;
                  else if (ore < 0.05) b = BLOCK.MARBLE;
                  setBlockRaw(x, y, z, b);
                }
              }
            }
          }"""

new_cave = """        } else if (currentBiome === 'cave') {
          // EneaCraft fix v9: Grave Digger theme (gothic cemetery + diggable catacombs)
          worldData.fill(BLOCK.AIR);
          for (let x = 0; x < WORLD_X; x++) {
            for (let z = 0; z < WORLD_Z; z++) {
              setBlockRaw(x, 0, z, BLOCK.BEDROCK);
              const groundH = 8 + Math.floor(smoothNoise(x, z, 12, currentSeed) * 2);
              for (let y = 1; y <= groundH; y++) {
                const isCatacomb = (y >= 2 && y <= 5) && (smoothNoise(x, z, 6, currentSeed + 313) > 0.62);
                if (isCatacomb) continue;
                let b = BLOCK.STONE;
                if (y === groundH) {
                  const onPath = (Math.abs(x - WORLD_X / 2) <= 1) || (Math.abs(z - WORLD_Z / 2) <= 1);
                  b = onPath ? BLOCK.STONE : BLOCK.DIRT;
                } else if (y >= groundH - 2) {
                  b = BLOCK.DIRT;
                } else {
                  const ore = hash2D(x * 11 + y, z * 17, currentSeed + 707);
                  if (ore > 0.96) b = BLOCK.GOLD;
                  else if (ore > 0.92) b = BLOCK.MARBLE;
                }
                setBlockRaw(x, y, z, b);
              }
              // Lapidi, tombe, lanterne e mura del cimitero
              const onPath = (Math.abs(x - WORLD_X / 2) <= 2) || (Math.abs(z - WORLD_Z / 2) <= 2);
              const isBorder = (x === 2 || x === WORLD_X - 3 || z === 2 || z === WORLD_Z - 3);
              if (isBorder) {
                setBlockRaw(x, groundH + 1, z, BLOCK.OBSIDIAN);
                setBlockRaw(x, groundH + 2, z, (x + z) % 2 === 0 ? BLOCK.STONE : BLOCK.OBSIDIAN);
              } else if (!onPath && x > 4 && x < WORLD_X - 5 && z > 4 && z < WORLD_Z - 5) {
                if (x % 6 === 0 && z % 5 === 0) {
                  // Lapide in marmo/pietra + tumulo davanti
                  const headMat = ((x + z) % 2 === 0) ? BLOCK.MARBLE : BLOCK.STONE;
                  setBlockRaw(x, groundH + 1, z, headMat);
                  setBlockRaw(x, groundH + 2, z, headMat);
                  setBlockRaw(x, groundH, z + 1, BLOCK.DIRT);
                  if (hash2D(x, z, currentSeed + 88) > 0.72) {
                    setBlockRaw(x + 1, groundH + 1, z, BLOCK.LAMP);
                  }
                } else if (x % 12 === 3 && z % 12 === 3) {
                  // Albero spettrale di ossidiana
                  for (let ty = 1; ty <= 4; ty++) setBlockRaw(x, groundH + ty, z, BLOCK.OBSIDIAN);
                  setBlockRaw(x + 1, groundH + 4, z, BLOCK.OBSIDIAN);
                  setBlockRaw(x - 1, groundH + 3, z, BLOCK.OBSIDIAN);
                }
              }
            }
          }"""

change(old_cave, new_cave)

# Update Grave Digger sky & menu label/icon
change(
    "          scene.background.setHex(0x111827);\n          scene.fog.color.setHex(0x111827);\n          ambientLight.intensity = 0.68;\n          dom.timeBadge.textContent = '⛏️ Grotte Profonde';",
    "          scene.background.setHex(0x1b1528);\n          scene.fog.color.setHex(0x1b1528);\n          ambientLight.intensity = 0.62;\n          starField.material.opacity = 0.85;\n          dom.timeBadge.textContent = '🪦 Grave Digger';"
)

change(
    "['cave', '⛏️', 'Grotte Profonde'],",
    "['cave', '🪦', 'Grave Digger'],"
)

# 2. Add "Esci senza salvare" button to confirm-dialog
change(
    """      <button type="button" class="mc-btn mc-btn-secondary" id="confirm-cancel">Resta qui</button>
      <button type="button" class="mc-btn mc-btn-primary" id="confirm-ok">Salva ed Esci 💾</button>""",
    """      <button type="button" class="mc-btn mc-btn-secondary" id="confirm-cancel">Resta qui</button>
      <button type="button" class="mc-btn mc-btn-danger" id="confirm-exit-nosave">Esci senza salvare 🚪</button>
      <button type="button" class="mc-btn mc-btn-primary" id="confirm-ok">Salva ed Esci 💾</button>"""
)

change(
    "    .dialog-actions {\n      display: flex;\n      gap: 10px;\n      margin-top: 16px;\n    }",
    "    .dialog-actions {\n      display: flex;\n      flex-wrap: wrap;\n      gap: 10px;\n      margin-top: 16px;\n    }"
)

change(
    "        dom.confirmOk.addEventListener('click', () => {",
    """        const btnExitNoSave = document.getElementById('confirm-exit-nosave');
        if (btnExitNoSave) {
          btnExitNoSave.addEventListener('click', () => {
            SoundFX.click();
            dom.confirmDialog.close();
            returnToTitleScreen();
          });
        }

        dom.confirmOk.addEventListener('click', () => {"""
)

p.write_text(s, encoding='utf-8')

# Bump SW cache to eneacraft-v9
sw = Path('sw.js')
t = sw.read_text(encoding='utf-8')
t, n = re.subn(r"const CACHE_NAME = '[^']+';", "const CACHE_NAME = 'eneacraft-v9';", t, count=1)
if n != 1:
    raise SystemExit('SW cache anchor missing')
sw.write_text(t, encoding='utf-8')

for i, code in enumerate(re.findall(r'<script(?:\s[^>]*)?>([\s\S]*?)</script>', s)):
    if code.strip():
        Path(f'/tmp/eneacraft-v9-{i}.js').write_text(code, encoding='utf-8')
