from pathlib import Path
import re

p = Path('index.html')
s = p.read_text(encoding='utf-8')
if '// EneaCraft fix v8:' in s:
    raise SystemExit('v8 fix already installed')

def change(old, new):
    global s
    if s.count(old) != 1:
        raise SystemExit('Anchor mismatch: ' + old[:100])
    s = s.replace(old, new, 1)

# 1. No land animals in underwater world
change(
    "      function spawnCuteMobs() {\n        clearMobs();",
    "      function spawnCuteMobs() {\n        clearMobs();\n        if (currentBiome === 'underwater') return;"
)

# 2. Replace fossil ally model with true skeleton + 1 every 20 underground blocks mined
old_fossil_start = "      function spawnFossilAlly(x, y, z) {"
old_fossil_end = "      function expansionTerrainV7() {"
i1 = s.index(old_fossil_start)
i2 = s.index(old_fossil_end)

new_fossil_block = r'''      // EneaCraft fix v8: Skeleton fossil model + 1 every 20 underground blocks
      let undergroundMinedCount = 0;

      function spawnFossilAlly(x, y, z) {
        const group = new THREE.Group();
        const boneMat = new THREE.MeshLambertMaterial({ color: 0xf8f6ec });
        const jointMat = new THREE.MeshLambertMaterial({ color: 0xd6d1c0 });
        const socketMat = new THREE.MeshBasicMaterial({ color: 0x0f172a });
        const glowMat = new THREE.MeshBasicMaterial({ color: 0x38bdf8 });
        const legs = [];

        // Colonna vertebrale a vertebre separate
        for (let vz = -0.32; vz <= 0.32; vz += 0.16) {
          const vert = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.12, 0.10), boneMat);
          vert.position.set(0, 0.56, vz);
          group.add(vert);
          const ridge = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.08, 0.06), jointMat);
          ridge.position.set(0, 0.65, vz);
          group.add(ridge);
        }

        // Gabbia toracica ad archi costali ben staccati
        for (let rz = -0.16; rz <= 0.16; rz += 0.16) {
          [-1, 1].forEach(side => {
            const ribTop = new THREE.Mesh(new THREE.BoxGeometry(0.18, 0.05, 0.05), boneMat);
            ribTop.position.set(side * 0.13, 0.54, rz);
            group.add(ribTop);
            const ribSide = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.22, 0.05), boneMat);
            ribSide.position.set(side * 0.20, 0.43, rz);
            group.add(ribSide);
            const ribLow = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.04, 0.05), jointMat);
            ribLow.position.set(side * 0.14, 0.33, rz);
            group.add(ribLow);
          });
        }

        // Collo osseo
        const neck = new THREE.Mesh(new THREE.BoxGeometry(0.10, 0.22, 0.10), boneMat);
        neck.position.set(0, 0.66, 0.36);
        neck.rotation.x = 0.35;
        group.add(neck);

        // Teschio scheletrico con orbite scure e denti
        const skull = new THREE.Group();
        skull.position.set(0, 0.80, 0.48);
        const cranium = new THREE.Mesh(new THREE.BoxGeometry(0.30, 0.22, 0.26), boneMat);
        const snout = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.12, 0.22), boneMat);
        snout.position.set(0, -0.02, 0.20);
        const jaw = new THREE.Mesh(new THREE.BoxGeometry(0.18, 0.06, 0.20), jointMat);
        jaw.position.set(0, -0.14, 0.16);
        skull.add(cranium, snout, jaw);

        [-0.08, 0.08].forEach(ex => {
          const socket = new THREE.Mesh(new THREE.BoxGeometry(0.09, 0.09, 0.04), socketMat);
          socket.position.set(ex, 0.02, 0.13);
          const pupil = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.04, 0.05), glowMat);
          pupil.position.set(ex, 0.02, 0.135);
          skull.add(socket, pupil);
        });
        for (let tx = -0.07; tx <= 0.07; tx += 0.07) {
          const tooth = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.05, 0.03), boneMat);
          tooth.position.set(tx, -0.09, 0.28);
          skull.add(tooth);
        }
        group.add(skull);

        // Coda a segmenti ossei
        const tailMesh = new THREE.Group();
        tailMesh.position.set(0, 0.54, -0.38);
        for (let t = 0; t < 4; t++) {
          const seg = new THREE.Mesh(new THREE.BoxGeometry(0.08 - t * 0.012, 0.08 - t * 0.012, 0.12), t % 2 === 0 ? boneMat : jointMat);
          seg.position.set(0, -t * 0.02, -t * 0.14);
          tailMesh.add(seg);
        }
        group.add(tailMesh);

        // Zampe scheletriche sottili con ginocchia
        [[-0.16, -0.22], [0.16, -0.22], [-0.16, 0.20], [0.16, 0.20]].forEach(([lx, lz]) => {
          const leg = new THREE.Group();
          leg.position.set(lx, 0.36, lz);
          const upper = new THREE.Mesh(new THREE.BoxGeometry(0.07, 0.18, 0.07), boneMat);
          upper.position.y = -0.09;
          const knee = new THREE.Mesh(new THREE.BoxGeometry(0.09, 0.07, 0.09), jointMat);
          knee.position.y = -0.18;
          const lower = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.16, 0.06), boneMat);
          lower.position.y = -0.28;
          const foot = new THREE.Mesh(new THREE.BoxGeometry(0.10, 0.04, 0.14), jointMat);
          foot.position.set(0, -0.35, 0.03);
          leg.add(upper, knee, lower, foot);
          group.add(leg);
          legs.push(leg);
        });

        group.position.set(x + 0.5, y, z + 0.5);
        scene.add(group);

        const ally = {
          species: 'fossil',
          isAlly: true,
          label: 'Scheletro Fossile Alleato 🦴',
          cuteMsg: '🦴 Il tuo Scheletro Fossile batte i denti felice e ti segue! ✨',
          group, legs, tailMesh,
          x: x + 0.5, y: y, z: z + 0.5,
          yaw: 0, speed: 3.1,
          walkTimer: 2, idleTimer: 0, moving: true,
          hopPhase: 0, happyBounce: 1.0,
          radius: 0.62, height: 0.96
        };
        mobs.push(ally);
        spawnCuddleBurst(ally.x, ally.y + 0.7, ally.z);
        SoundFX.pet('puppy');
        showToast('🦴 Fossile scoperto! Uno Scheletro Dino si anima e diventa tuo alleato!');
      }

      function updateFossilAllies(dt) {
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
      }

      function maybeSpawnFossilOnMine(bx, by, bz, blockId) {
        const underground = (currentBiome === 'cave') || (by <= 7);
        const diggable = new Set([BLOCK.STONE, BLOCK.DIRT, BLOCK.SAND, BLOCK.MARBLE, BLOCK.MOON_ROCK, BLOCK.RED_ROCK]);
        if (!underground || !diggable.has(blockId)) return;
        undergroundMinedCount += 1;
        if (undergroundMinedCount % 20 === 0) {
          spawnFossilAlly(bx, by, bz);
        }
      }

'''

s = s[:i1] + new_fossil_block + s[i2:]

# 3. Add visible <span class="ico"> icons to the 3 new worlds in main menu
change(
    """      function expansionUIV7() {
        const worlds = document.querySelector('.world-selector');
        if (!worlds) return;
        for (const [biome, label] of [
          ['underwater', 'Mondo Marino'],
          ['cave', 'Grotte Profonde'],
          ['noir', 'Mondo Noir']
        ]) {
          const b = document.createElement('button');
          b.type = 'button';
          b.className = 'world-option';
          b.dataset.biome = biome;
          b.setAttribute('role', 'radio');
          b.setAttribute('aria-checked', 'false');
          b.textContent = label;
          worlds.append(b);
        }
      }""",
    """      function expansionUIV7() {
        const worlds = document.querySelector('.world-selector');
        if (!worlds) return;
        for (const [biome, ico, label] of [
          ['underwater', '🐠', 'Mondo Marino'],
          ['cave', '⛏️', 'Grotte Profonde'],
          ['noir', '🎬', 'Mondo Noir']
        ]) {
          const b = document.createElement('button');
          b.type = 'button';
          b.className = 'world-option';
          b.dataset.biome = biome;
          b.setAttribute('role', 'radio');
          b.setAttribute('aria-checked', 'false');
          const spIco = document.createElement('span');
          spIco.className = 'ico';
          spIco.setAttribute('aria-hidden', 'true');
          spIco.textContent = ico;
          const spLbl = document.createElement('span');
          spLbl.textContent = label;
          b.append(spIco, spLbl);
          worlds.append(b);
        }
      }"""
)

p.write_text(s, encoding='utf-8')

# Remove duplicate CSS ::before rules for the 3 v7 worlds
css_p = Path('pwa-a11y.css')
css = css_p.read_text(encoding='utf-8')
marker = '.world-option[data-biome="underwater"]::before,'
if marker in css:
    css = css[:css.index(marker)].rstrip() + '\n'
    css_p.write_text(css, encoding='utf-8')

# Bump SW cache to eneacraft-v8
sw = Path('sw.js')
t = sw.read_text(encoding='utf-8')
t, n = re.subn(r"const CACHE_NAME = '[^']+';", "const CACHE_NAME = 'eneacraft-v8';", t, count=1)
if n != 1:
    raise SystemExit('SW cache anchor missing')
sw.write_text(t, encoding='utf-8')

for i, code in enumerate(re.findall(r'<script(?:\s[^>]*)?>([\s\S]*?)</script>', s)):
    if code.strip():
        Path(f'/tmp/eneacraft-v8-{i}.js').write_text(code, encoding='utf-8')
