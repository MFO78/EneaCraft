from pathlib import Path
import re

p = Path('index.html')
s = p.read_text(encoding='utf-8')
if '// EneaCraft expansion v7:' in s:
    raise SystemExit('v7 expansion already installed')

def change(old, new):
    global s
    if s.count(old) != 1:
        raise SystemExit('Anchor mismatch: ' + old[:100])
    s = s.replace(old, new, 1)

v7_js = r'''
      // EneaCraft expansion v7: Fossils -> Allies, Underwater+Fish, Cave Digger, Noir
      expansionBiomes.push('underwater', 'cave', 'noir');
      let swimFish = [];

      function clearSwimFish() {
        swimFish.forEach(f => scene.remove(f.group));
        swimFish = [];
      }

      function spawnUnderwaterFish() {
        clearSwimFish();
        if (currentBiome !== 'underwater') return;
        const palettes = [
          [0xf97316, 0xffffff],
          [0x38bdf8, 0xfef08a],
          [0xfacc15, 0xfb7185],
          [0x34d399, 0xe0f2fe]
        ];
        for (let i = 0; i < 16; i++) {
          const [c1, c2] = palettes[i % palettes.length];
          const g = new THREE.Group();
          const m1 = new THREE.MeshLambertMaterial({ color: c1 });
          const m2 = new THREE.MeshLambertMaterial({ color: c2 });
          const eyeM = new THREE.MeshBasicMaterial({ color: 0x0f172a });
          const body = new THREE.Mesh(new THREE.BoxGeometry(0.26, 0.24, 0.52), m1);
          const stripe = new THREE.Mesh(new THREE.BoxGeometry(0.28, 0.25, 0.14), m2);
          const tail = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.22, 0.22), m2);
          tail.position.set(0, 0, -0.34);
          const fin = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.14, 0.22), m2);
          fin.position.set(0, 0.16, 0);
          const eL = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.05, 0.05), eyeM);
          eL.position.set(0.12, 0.04, 0.18);
          const eR = eL.clone(); eR.position.x = -0.12;
          g.add(body, stripe, tail, fin, eL, eR);
          const fx = 6 + Math.random() * (WORLD_X - 12);
          const fz = 6 + Math.random() * (WORLD_Z - 12);
          const fy = 7 + Math.random() * 7;
          g.position.set(fx, fy, fz);
          scene.add(g);
          swimFish.push({
            group: g, tail, x: fx, y: fy, z: fz,
            yaw: Math.random() * Math.PI * 2,
            speed: 1.6 + Math.random() * 1.4,
            phase: Math.random() * Math.PI * 2,
            turnRate: (Math.random() - 0.5) * 0.7
          });
        }
      }

      function updateSwimFish(dt, tSec) {
        for (let i = 0; i < swimFish.length; i++) {
          const f = swimFish[i];
          f.yaw += (f.turnRate + Math.sin(tSec * 0.6 + f.phase) * 0.35) * dt;
          f.x += Math.sin(f.yaw) * f.speed * dt;
          f.z += Math.cos(f.yaw) * f.speed * dt;
          f.y += Math.sin(tSec * 1.8 + f.phase) * 0.35 * dt;
          if (f.x < 4 || f.x > WORLD_X - 4 || f.z < 4 || f.z > WORLD_Z - 4) {
            f.yaw = Math.atan2(WORLD_X / 2 - f.x, WORLD_Z / 2 - f.z);
          }
          f.y = Math.max(6, Math.min(14.5, f.y));
          f.group.position.set(f.x, f.y, f.z);
          f.group.rotation.y = f.yaw;
          f.tail.rotation.y = Math.sin(tSec * 12 + f.phase) * 0.55;
        }
      }

      function spawnFossilAlly(x, y, z) {
        const group = new THREE.Group();
        const boneMat = new THREE.MeshLambertMaterial({ color: 0xf5f5dc });
        const ribMat = new THREE.MeshLambertMaterial({ color: 0xd6d3c4 });
        const eyeMat = new THREE.MeshBasicMaterial({ color: 0x38bdf8 });
        const legs = [];

        const spine = new THREE.Mesh(new THREE.BoxGeometry(0.36, 0.28, 0.68), boneMat);
        spine.position.set(0, 0.44, 0);
        group.add(spine);
        for (let r = -0.2; r <= 0.2; r += 0.2) {
          const rib = new THREE.Mesh(new THREE.BoxGeometry(0.46, 0.22, 0.08), ribMat);
          rib.position.set(0, 0.40, r);
          group.add(rib);
        }
        const head = new THREE.Mesh(new THREE.BoxGeometry(0.38, 0.32, 0.42), boneMat);
        head.position.set(0, 0.68, 0.38);
        const crest = new THREE.Mesh(new THREE.BoxGeometry(0.10, 0.14, 0.30), ribMat);
        crest.position.set(0, 0.20, -0.04);
        head.add(crest);
        [-0.11, 0.11].forEach(ex => {
          const eye = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.08, 0.04), eyeMat);
          eye.position.set(ex, 0.04, 0.21);
          head.add(eye);
        });
        group.add(head);

        const tailMesh = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.14, 0.44), boneMat);
        tailMesh.position.set(0, 0.44, -0.46);
        group.add(tailMesh);

        [[-0.14, -0.20], [0.14, -0.20], [-0.14, 0.20], [0.14, 0.20]].forEach(([lx, lz]) => {
          const leg = new THREE.Mesh(new THREE.BoxGeometry(0.11, 0.28, 0.11), boneMat);
          leg.position.set(lx, 0.14, lz);
          group.add(leg);
          legs.push(leg);
        });

        group.position.set(x + 0.5, y, z + 0.5);
        scene.add(group);

        const ally = {
          species: 'fossil',
          isAlly: true,
          label: 'Dino-Fossile Alleato 🦴',
          cuteMsg: '🦴 Il tuo Dino-Fossile scodinzola felice e ti protegge! ✨',
          group, legs, tailMesh,
          x: x + 0.5, y: y, z: z + 0.5,
          yaw: 0, speed: 3.1,
          walkTimer: 2, idleTimer: 0, moving: true,
          hopPhase: 0, happyBounce: 1.0,
          radius: 0.62, height: 0.92
        };
        mobs.push(ally);
        spawnCuddleBurst(ally.x, ally.y + 0.7, ally.z);
        SoundFX.pet('puppy');
        showToast('🦴 Fossile scoperto! Un Dino-Fossile si anima e diventa tuo alleato!');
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
        const chance = currentBiome === 'cave' ? 0.28 : 0.16;
        if (Math.random() < chance) {
          spawnFossilAlly(bx, by, bz);
        }
      }

      function expansionTerrainV7() {
        clearSwimFish();
        if (currentBiome === 'underwater') {
          worldData.fill(BLOCK.AIR);
          for (let x = 0; x < WORLD_X; x++) {
            for (let z = 0; z < WORLD_Z; z++) {
              setBlockRaw(x, 0, z, BLOCK.BEDROCK);
              const floorH = 3 + Math.floor(smoothNoise(x, z, 9, currentSeed) * 4);
              for (let y = 1; y <= floorH; y++) {
                setBlockRaw(x, y, z, y === floorH ? BLOCK.SAND : BLOCK.STONE);
              }
              for (let y = floorH + 1; y <= 15; y++) {
                setBlockRaw(x, y, z, BLOCK.WATER);
              }
              const r = hash2D(x, z, currentSeed + 404);
              if (r > 0.965 && floorH < 8) {
                const kelpH = 3 + Math.floor(hash2D(x + 3, z + 5, currentSeed) * 4);
                for (let k = 1; k <= kelpH; k++) setBlockRaw(x, floorH + k, z, BLOCK.LEAVES);
              } else if (r < 0.015) {
                setBlockRaw(x, floorH + 1, z, BLOCK.BLOSSOM);
              }
            }
          }
          spawnUnderwaterFish();
        } else if (currentBiome === 'cave') {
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
          }
        } else if (currentBiome === 'noir') {
          worldData.fill(BLOCK.AIR);
          for (let x = 0; x < WORLD_X; x++) {
            for (let z = 0; z < WORLD_Z; z++) {
              setBlockRaw(x, 0, z, BLOCK.BEDROCK);
              for (let y = 1; y <= 6; y++) setBlockRaw(x, y, z, BLOCK.STONE);
              const onRoad = (x % 12 < 4) || (z % 12 < 4);
              if (!onRoad && x > 2 && x < WORLD_X - 3 && z > 2 && z < WORLD_Z - 3) {
                const bSeed = hash2D(Math.floor(x / 12), Math.floor(z / 12), currentSeed + 55);
                const bh = 10 + Math.floor(bSeed * 8);
                const bx = x % 12, bz = z % 12;
                const isWall = (bx === 4 || bx === 11 || bz === 4 || bz === 11);
                for (let y = 7; y <= bh; y++) {
                  if (y === bh) setBlockRaw(x, y, z, BLOCK.OBSIDIAN);
                  else if (isWall) {
                    const isWin = (y % 3 === 0) && ((bx === 7 || bx === 8) || (bz === 7 || bz === 8));
                    setBlockRaw(x, y, z, isWin ? BLOCK.GLASS : BLOCK.MARBLE);
                  }
                }
              } else if (x % 12 === 3 && z % 12 === 3) {
                setBlockRaw(x, 7, z, BLOCK.OBSIDIAN);
                setBlockRaw(x, 8, z, BLOCK.OBSIDIAN);
                setBlockRaw(x, 9, z, BLOCK.LAMP);
              }
            }
          }
        }
      }

      function expansionSkyV7() {
        if (dom.canvas) {
          dom.canvas.style.filter = currentBiome === 'noir' ? 'grayscale(1) contrast(1.28) brightness(0.92)' : '';
        }
        if (currentBiome === 'underwater') {
          cloudGroup.visible = false;
          rainbowGroup.visible = false;
          starField.material.opacity = 0;
          scene.background.setHex(0x0c4a6e);
          scene.fog.color.setHex(0x0c4a6e);
          ambientLight.intensity = 0.85;
          dom.timeBadge.textContent = '🐠 Mondo Marino';
        } else if (currentBiome === 'cave') {
          cloudGroup.visible = false;
          rainbowGroup.visible = false;
          starField.material.opacity = 0;
          scene.background.setHex(0x111827);
          scene.fog.color.setHex(0x111827);
          ambientLight.intensity = 0.68;
          dom.timeBadge.textContent = '⛏️ Grotte Profonde';
        } else if (currentBiome === 'noir') {
          cloudGroup.visible = true;
          rainbowGroup.visible = false;
          starField.material.opacity = 0.85;
          scene.background.setHex(0x18181b);
          scene.fog.color.setHex(0x18181b);
          ambientLight.intensity = 0.58;
          dom.timeBadge.textContent = '🎬 Mondo Noir';
        }
      }

      function expansionUIV7() {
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
      }
'''

change("      window.onload = initGame;", v7_js + "\n      window.onload = initGame;")
change("          expansionUI();\n          setupEventListeners();", "          expansionUI();\n          expansionUIV7();\n          setupEventListeners();")
change("        expansionTerrain();\n        rebuildAllChunks();", "        expansionTerrain();\n        expansionTerrainV7();\n        rebuildAllChunks();")
change("        expansionSky();\n        expansionFire(dt);", "        expansionSky();\n        expansionSkyV7();\n        expansionFire(dt);")
change("        updateMobs(dt, now * 0.001);", "        updateMobs(dt, now * 0.001);\n        updateFossilAllies(dt);\n        updateSwimFish(dt, now * 0.001);")
change("        setBlockAndRebuild(hit.x, hit.y, hit.z, BLOCK.AIR);\n        spawnBreakParticles(hit.x, hit.y, hit.z, info.color);", "        setBlockAndRebuild(hit.x, hit.y, hit.z, BLOCK.AIR);\n        spawnBreakParticles(hit.x, hit.y, hit.z, info.color);\n        maybeSpawnFossilOnMine(hit.x, hit.y, hit.z, hit.blockId);")
change("          rebuildAllChunks();spawnCuteMobs();", "          rebuildAllChunks();spawnCuteMobs();spawnUnderwaterFish();")

p.write_text(s, encoding='utf-8')

css_addition = r'''
.world-option[data-biome="underwater"]::before,
.world-option[data-biome="cave"]::before,
.world-option[data-biome="noir"]::before {
  content: '';
  display: block;
  width: 28px;
  height: 28px;
  flex: 0 0 28px;
  background: var(--environment-icon) center / contain no-repeat;
}
.world-option[data-biome="underwater"] {
  --environment-icon: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Ccircle cx='16' cy='16' r='14' fill='%230284c7'/%3E%3Cpath d='M9 16c3-5 10-5 13 0-3 5-10 5-13 0Z' fill='%23fb923c'/%3E%3Cpath d='M21 16l6-4v8l-6-4Z' fill='%23f97316'/%3E%3Ccircle cx='13' cy='15' r='1.5' fill='%230f172a'/%3E%3C/svg%3E");
}
.world-option[data-biome="cave"] {
  --environment-icon: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect x='2' y='2' width='28' height='28' rx='6' fill='%23334155'/%3E%3Cpath d='M6 28C6 13 11 9 16 9s10 4 10 19Z' fill='%230f172a'/%3E%3Cpolygon points='11,22 14,15 17,22' fill='%2338bdf8'/%3E%3Cpolygon points='18,24 21,18 24,24' fill='%23facc15'/%3E%3C/svg%3E");
}
.world-option[data-biome="noir"] {
  --environment-icon: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Ccircle cx='16' cy='16' r='14' fill='%2318181b' stroke='%23d4d4d8' stroke-width='1.5'/%3E%3Cellipse cx='16' cy='20' rx='11' ry='3' fill='%23e4e4e7'/%3E%3Cpath d='M9 19l2-8 5 1 5-1 2 8Z' fill='%23a1a1aa'/%3E%3Crect x='10' y='16' width='12' height='2' fill='%2318181b'/%3E%3C/svg%3E");
}
'''

css_p = Path('pwa-a11y.css')
css = css_p.read_text(encoding='utf-8')
if 'data-biome="underwater"' not in css:
    css_p.write_text(css + css_addition, encoding='utf-8')

sw = Path('sw.js')
t = sw.read_text(encoding='utf-8')
t, n = re.subn(r"const CACHE_NAME = '[^']+';", "const CACHE_NAME = 'eneacraft-v7';", t, count=1)
if n != 1:
    raise SystemExit('SW cache anchor missing')
sw.write_text(t, encoding='utf-8')

for i, code in enumerate(re.findall(r'<script(?:\s[^>]*)?>([\s\S]*?)</script>', s)):
    if code.strip():
        Path(f'/tmp/eneacraft-v7-{i}.js').write_text(code, encoding='utf-8')
