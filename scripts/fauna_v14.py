from pathlib import Path
import re

p = Path('index.html')
s = p.read_text(encoding='utf-8')
if '// EneaCraft v14:' in s:
    raise SystemExit('v14 fauna consistency already installed')

def change(old, new):
    global s
    if s.count(old) != 1:
        raise SystemExit('Anchor mismatch: ' + old[:100])
    s = s.replace(old, new, 1)

# 1. Exclude generic land animals from underwater, space, cave, prehistoric, crystal, candy, jungle, volcano worlds
change(
    "      function spawnCuteMobs() {\n        clearMobs();\n        if (currentBiome === 'underwater') return;",
    """      // EneaCraft v14: Consistent biome-specific fauna
      const NO_LAND_MOBS_BIOMES = new Set([
        'underwater', 'atlantis', 'moon', 'mars', 'spacestation',
        'lostworld', 'cave', 'crystal', 'candy', 'jungle', 'volcano', 'lava'
      ]);
      function spawnCuteMobs() {
        clearMobs();
        if (NO_LAND_MOBS_BIOMES.has(currentBiome)) return;"""
)

# 2. Add themed creatures (bat, firewisp, monkey, alien_drone) to spawnV13Entity
change(
    "        } else if (kind === 'shark' || kind === 'manta') {",
    """        } else if (kind === 'bat') {
          const darkM = new THREE.MeshLambertMaterial({ color: 0x1e1b4b });
          const eyeM = new THREE.MeshBasicMaterial({ color: 0xfacc15 });
          const body = new THREE.Mesh(new THREE.BoxGeometry(0.24, 0.22, 0.34), darkM);
          g.add(body);
          [-0.28, 0.28].forEach(wx => {
            const w = new THREE.Mesh(new THREE.BoxGeometry(0.36, 0.05, 0.24), darkM);
            w.position.set(wx, 0.04, 0); g.add(w); parts.push(w);
          });
          [-0.06, 0.06].forEach(ex => {
            const eye = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.05, 0.05), eyeM);
            eye.position.set(ex, 0.04, 0.18); g.add(eye);
          });
          mode = 'fly';
          speed = 2.4;
        } else if (kind === 'firewisp') {
          const coreM = new THREE.MeshBasicMaterial({ color: 0xfef08a });
          const flameM = new THREE.MeshLambertMaterial({ color: 0xf97316 });
          const body = new THREE.Mesh(new THREE.BoxGeometry(0.36, 0.44, 0.36), flameM);
          g.add(body);
          const core = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.24, 0.2), coreM);
          core.position.set(0, 0.06, 0); g.add(core);
          [-0.26, 0.26].forEach(wx => {
            const spark = new THREE.Mesh(new THREE.BoxGeometry(0.14, 0.14, 0.14), coreM);
            spark.position.set(wx, 0.12, 0); g.add(spark); parts.push(spark);
          });
          mode = 'fly';
          speed = 2.0;
        } else if (kind === 'drone') {
          const metalM = new THREE.MeshLambertMaterial({ color: 0x94a3b8 });
          const glowM = new THREE.MeshBasicMaterial({ color: 0x38bdf8 });
          const body = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.26, 0.42), metalM);
          g.add(body);
          const lens = new THREE.Mesh(new THREE.BoxGeometry(0.18, 0.12, 0.08), glowM);
          lens.position.set(0, 0, 0.22); g.add(lens);
          [-0.32, 0.32].forEach(wx => {
            const fin = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.06, 0.18), glowM);
            fin.position.set(wx, 0.06, 0); g.add(fin); parts.push(fin);
          });
          mode = 'fly';
          speed = 2.2;
        } else if (kind === 'monkey') {
          const furM = new THREE.MeshLambertMaterial({ color: 0x78350f });
          const faceM = new THREE.MeshLambertMaterial({ color: 0xfde68a });
          const body = new THREE.Mesh(new THREE.BoxGeometry(0.38, 0.48, 0.3), furM);
          body.position.set(0, 0.44, 0); g.add(body);
          const head = new THREE.Mesh(new THREE.BoxGeometry(0.36, 0.34, 0.34), furM);
          head.position.set(0, 0.84, 0.04); g.add(head);
          const face = new THREE.Mesh(new THREE.BoxGeometry(0.24, 0.2, 0.08), faceM);
          face.position.set(0, 0.82, 0.2); g.add(face);
          [-0.14, 0.14].forEach(lx => {
            const leg = new THREE.Mesh(new THREE.BoxGeometry(0.14, 0.26, 0.14), furM);
            leg.position.set(lx, 0.13, 0); g.add(leg); parts.push(leg);
          });
          speed = 1.65;
        } else if (kind === 'shark' || kind === 'manta') {"""
)

# 3. Spawn themed fauna for moon, mars, cave, volcano/lava, and monkeys in jungle
change(
    """        } else if (currentBiome === 'jungle') {
          for (let i = 0; i < 10; i++) {
            spawnV13Entity('parrot', 10 + Math.random() * (WORLD_X - 20), 16 + Math.random() * 9, 10 + Math.random() * (WORLD_Z - 20));
          }""",
    """        } else if (currentBiome === 'jungle') {
          for (let i = 0; i < 10; i++) {
            spawnV13Entity('parrot', 10 + Math.random() * (WORLD_X - 20), 16 + Math.random() * 9, 10 + Math.random() * (WORLD_Z - 20));
          }
          for (let i = 0; i < 5; i++) {
            const mx = 14 + i * 8, mz = 20 + (i % 2) * 14;
            spawnV13Entity('monkey', mx, findSurfaceY(mx, mz), mz);
          }"""
)

change(
    """        } else if (currentBiome === 'atlantis') {
          for (let i = 0; i < 4; i++) spawnV13Entity('shark', cx + 22, 12 + i * 3, cz);
          for (let i = 0; i < 4; i++) spawnV13Entity('manta', cx - 22, 15 + i * 2.5, cz);
        }""",
    """        } else if (currentBiome === 'atlantis') {
          for (let i = 0; i < 4; i++) spawnV13Entity('shark', cx + 22, 12 + i * 3, cz);
          for (let i = 0; i < 4; i++) spawnV13Entity('manta', cx - 22, 15 + i * 2.5, cz);
        } else if (currentBiome === 'moon' || currentBiome === 'mars') {
          for (let i = 0; i < 3; i++) {
            const rx = 12 + i * 10, rz = 14 + (i % 2) * 14;
            spawnV13Entity('rover', rx, findSurfaceY(rx, rz), rz);
          }
          for (let i = 0; i < 4; i++) {
            spawnV13Entity('drone', 10 + i * 8, 12 + (i % 2) * 3, 12 + i * 7);
          }
        } else if (currentBiome === 'cave') {
          for (let i = 0; i < 6; i++) {
            spawnV13Entity('bat', 14 + (i % 3) * 8, 9 + (i % 2) * 2, 14 + Math.floor(i / 3) * 12);
          }
        } else if (currentBiome === 'volcano' || currentBiome === 'lava') {
          for (let i = 0; i < 6; i++) {
            spawnV13Entity('firewisp', 10 + i * 5, 11 + (i % 3) * 2, 12 + (i % 2) * 16);
          }
        }"""
)

# Also ensure spawnV13WorldEntities is invoked when generating moon/mars/cave/volcano worlds
change(
    "        expansionTerrainV13();\n        rebuildAllChunks();",
    "        expansionTerrainV13();\n        if (['moon', 'mars', 'cave', 'volcano', 'lava'].includes(currentBiome)) spawnV13WorldEntities();\n        rebuildAllChunks();"
)

p.write_text(s, encoding='utf-8')

# Bump SW cache to eneacraft-v14
sw = Path('sw.js')
t = sw.read_text(encoding='utf-8')
t, n = re.subn(r"const CACHE_NAME = '[^']+';", "const CACHE_NAME = 'eneacraft-v14';", t, count=1)
if n != 1:
    raise SystemExit('SW cache anchor missing')
sw.write_text(t, encoding='utf-8')

for i, code in enumerate(re.findall(r'<script(?:\s[^>]*)?>([\s\S]*?)</script>', s)):
    if code.strip():
        Path(f'/tmp/eneacraft-v14-{i}.js').write_text(code, encoding='utf-8')
