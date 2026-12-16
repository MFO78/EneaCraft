from pathlib import Path
import re

p = Path('index.html')
s = p.read_text(encoding='utf-8')
if '// EneaCraft v11: Terra Perduta' in s:
    raise SystemExit('v11 Terra Perduta already installed')

def change(old, new):
    global s
    if s.count(old) != 1:
        raise SystemExit('Anchor mismatch: ' + old[:100])
    s = s.replace(old, new, 1)

v11_js = r'''
      // EneaCraft v11: Terra Perduta (underground ancient world with pyramids, mountains, hills & normal + huge dinosaurs)
      expansionBiomes.push('lostworld');
      let lostDinos = [];

      function clearLostDinos() {
        lostDinos.forEach(d => scene.remove(d.group));
        lostDinos = [];
      }

      function createVoxelDino(kind, scale, x, y, z) {
        const g = new THREE.Group();
        const legs = [];
        let tail = null;

        if (kind === 'brachio') {
          const bodyM = new THREE.MeshLambertMaterial({ color: 0x2f855a });
          const bellyM = new THREE.MeshLambertMaterial({ color: 0x68d391 });
          const eyeM = new THREE.MeshBasicMaterial({ color: 0x0f172a });
          const body = new THREE.Mesh(new THREE.BoxGeometry(1.1, 0.9, 1.8), bodyM);
          body.position.set(0, 1.35, 0);
          g.add(body);
          const neck = new THREE.Mesh(new THREE.BoxGeometry(0.45, 2.2, 0.45), bodyM);
          neck.position.set(0, 2.4, 0.95);
          neck.rotation.x = 0.25;
          g.add(neck);
          const head = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.4, 0.7), bellyM);
          head.position.set(0, 3.45, 1.35);
          g.add(head);
          [-0.22, 0.22].forEach(ex => {
            const eye = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.08, 0.08), eyeM);
            eye.position.set(ex, 3.52, 1.58);
            g.add(eye);
          });
          tail = new THREE.Mesh(new THREE.BoxGeometry(0.4, 0.4, 1.7), bodyM);
          tail.position.set(0, 1.1, -1.5);
          tail.rotation.x = -0.2;
          g.add(tail);
          [[-0.38, -0.6], [0.38, -0.6], [-0.38, 0.6], [0.38, 0.6]].forEach(([lx, lz]) => {
            const leg = new THREE.Mesh(new THREE.BoxGeometry(0.32, 1.1, 0.32), bellyM);
            leg.position.set(lx, 0.55, lz);
            g.add(leg);
            legs.push(leg);
          });
        } else if (kind === 'trex') {
          const bodyM = new THREE.MeshLambertMaterial({ color: 0xb91c1c });
          const accentM = new THREE.MeshLambertMaterial({ color: 0xf97316 });
          const toothM = new THREE.MeshBasicMaterial({ color: 0xffffff });
          const eyeM = new THREE.MeshBasicMaterial({ color: 0xfef08a });
          const body = new THREE.Mesh(new THREE.BoxGeometry(0.95, 0.85, 1.5), bodyM);
          body.position.set(0, 1.35, 0);
          body.rotation.x = -0.15;
          g.add(body);
          const head = new THREE.Mesh(new THREE.BoxGeometry(0.75, 0.62, 0.95), bodyM);
          head.position.set(0, 2.05, 0.95);
          g.add(head);
          const jaw = new THREE.Mesh(new THREE.BoxGeometry(0.65, 0.2, 0.8), accentM);
          jaw.position.set(0, 1.65, 0.95);
          g.add(jaw);
          for (let tx = -0.22; tx <= 0.22; tx += 0.22) {
            const tooth = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.12, 0.08), toothM);
            tooth.position.set(tx, 1.78, 1.32);
            g.add(tooth);
          }
          [-0.36, 0.36].forEach(ex => {
            const eye = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.1, 0.1), eyeM);
            eye.position.set(ex, 2.15, 1.15);
            g.add(eye);
          });
          tail = new THREE.Mesh(new THREE.BoxGeometry(0.45, 0.42, 1.6), bodyM);
          tail.position.set(0, 1.25, -1.35);
          g.add(tail);
          [[-0.34, -0.1], [0.34, -0.1]].forEach(([lx, lz]) => {
            const leg = new THREE.Mesh(new THREE.BoxGeometry(0.32, 1.05, 0.38), accentM);
            leg.position.set(lx, 0.52, lz);
            g.add(leg);
            legs.push(leg);
          });
        } else if (kind === 'tricera') {
          const bodyM = new THREE.MeshLambertMaterial({ color: 0x0284c7 });
          const frillM = new THREE.MeshLambertMaterial({ color: 0x38bdf8 });
          const hornM = new THREE.MeshLambertMaterial({ color: 0xfef9c3 });
          const body = new THREE.Mesh(new THREE.BoxGeometry(0.85, 0.65, 1.3), bodyM);
          body.position.set(0, 0.72, 0);
          g.add(body);
          const frill = new THREE.Mesh(new THREE.BoxGeometry(0.95, 0.78, 0.16), frillM);
          frill.position.set(0, 0.95, 0.68);
          g.add(frill);
          const head = new THREE.Mesh(new THREE.BoxGeometry(0.56, 0.46, 0.65), bodyM);
          head.position.set(0, 0.76, 0.92);
          g.add(head);
          [[-0.22, 1.08, 1.18], [0.22, 1.08, 1.18], [0, 0.85, 1.32]].forEach(([hx, hy, hz]) => {
            const horn = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.1, 0.35), hornM);
            horn.position.set(hx, hy, hz);
            g.add(horn);
          });
          tail = new THREE.Mesh(new THREE.BoxGeometry(0.28, 0.28, 0.75), bodyM);
          tail.position.set(0, 0.68, -0.92);
          g.add(tail);
          [[-0.3, -0.42], [0.3, -0.42], [-0.3, 0.42], [0.3, 0.42]].forEach(([lx, lz]) => {
            const leg = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.46, 0.22), frillM);
            leg.position.set(lx, 0.23, lz);
            g.add(leg);
            legs.push(leg);
          });
        } else {
          // Stegosauro
          const bodyM = new THREE.MeshLambertMaterial({ color: 0x65a30d });
          const plateM = new THREE.MeshLambertMaterial({ color: 0xf59e0b });
          const body = new THREE.Mesh(new THREE.BoxGeometry(0.8, 0.68, 1.35), bodyM);
          body.position.set(0, 0.72, 0);
          g.add(body);
          for (let pz = -0.5; pz <= 0.5; pz += 0.32) {
            const plate = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.36, 0.22), plateM);
            plate.position.set(0, 1.18, pz);
            g.add(plate);
          }
          const head = new THREE.Mesh(new THREE.BoxGeometry(0.36, 0.32, 0.46), bodyM);
          head.position.set(0, 0.72, 0.85);
          g.add(head);
          tail = new THREE.Mesh(new THREE.BoxGeometry(0.24, 0.24, 0.85), bodyM);
          tail.position.set(0, 0.68, -0.95);
          g.add(tail);
          [[-0.28, -0.42], [0.28, -0.42], [-0.28, 0.42], [0.28, 0.42]].forEach(([lx, lz]) => {
            const leg = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.46, 0.22), bodyM);
            leg.position.set(lx, 0.23, lz);
            g.add(leg);
            legs.push(leg);
          });
        }

        g.scale.set(scale, scale, scale);
        g.position.set(x, y, z);
        scene.add(g);
        return {
          group: g, legs, tail, x, y, z, scale,
          yaw: Math.random() * Math.PI * 2,
          speed: scale > 1.8 ? 0.75 : 1.35,
          phase: Math.random() * Math.PI * 2,
          turnTimer: 2 + Math.random() * 4
        };
      }

      function findCavernFloorY(wx, wz) {
        const ix = Math.max(2, Math.min(WORLD_X - 3, Math.floor(wx)));
        const iz = Math.max(2, Math.min(WORLD_Z - 3, Math.floor(wz)));
        for (let y = 16; y >= 1; y--) {
          const b = getBlock(ix, y, iz);
          if (b !== BLOCK.AIR && b !== BLOCK.WATER) return y + 1;
        }
        return 5;
      }

      function spawnLostWorldDinos() {
        clearLostDinos();
        if (currentBiome !== 'lostworld') return;
        const specs = [
          // Dinosauri ENORMI
          ['brachio', 2.4, 15, 32],
          ['brachio', 2.7, 34, 16],
          ['trex', 2.2, 24, 34],
          // Dinosauri di dimensioni normali
          ['tricera', 1.0, 14, 16],
          ['tricera', 1.15, 32, 30],
          ['stego', 1.05, 20, 20],
          ['stego', 0.95, 30, 22],
          ['trex', 1.0, 18, 28],
          ['brachio', 1.1, 28, 14]
        ];
        specs.forEach(([kind, sc, dx, dz]) => {
          const dy = findCavernFloorY(dx, dz);
          lostDinos.push(createVoxelDino(kind, sc, dx, dy, dz));
        });
      }

      function updateLostDinos(dt, tSec) {
        for (let i = 0; i < lostDinos.length; i++) {
          const d = lostDinos[i];
          d.turnTimer -= dt;
          if (d.turnTimer <= 0) {
            d.yaw += (Math.random() - 0.5) * 1.8;
            d.turnTimer = 2.5 + Math.random() * 4;
          }
          const nx = d.x + Math.sin(d.yaw) * d.speed * dt;
          const nz = d.z + Math.cos(d.yaw) * d.speed * dt;
          if (nx > 5 && nx < WORLD_X - 6 && nz > 5 && nz < WORLD_Z - 6) {
            const ny = findCavernFloorY(nx, nz);
            const below = getBlock(Math.floor(nx), ny - 1, Math.floor(nz));
            if (Math.abs(ny - d.y) <= 1.2 && below !== BLOCK.WATER) {
              d.x = nx; d.z = nz;
              d.y += (ny - d.y) * Math.min(1, dt * 6);
              d.phase += dt * (d.scale > 1.8 ? 3.2 : 6.0);
              const sw = Math.sin(d.phase) * 0.35;
              d.legs.forEach((leg, idx) => { leg.rotation.x = idx % 2 === 0 ? sw : -sw; });
            } else {
              d.yaw += Math.PI * 0.7;
            }
          } else {
            d.yaw += Math.PI * 0.85;
          }
          if (d.tail) d.tail.rotation.y = Math.sin(tSec * 2.4 + i) * 0.25;
          d.group.position.set(d.x, d.y, d.z);
          d.group.rotation.y = d.yaw;
        }
      }

      function buildStepPyramid(px, pz, halfSize) {
        const baseY = findCavernFloorY(px, pz) - 1;
        for (let step = 0; step <= halfSize; step++) {
          const r = halfSize - step;
          const y = baseY + step;
          if (y >= WORLD_Y - 4) break;
          for (let dx = -r; dx <= r; dx++) {
            for (let dz = -r; dz <= r; dz++) {
              const bx = px + dx, bz = pz + dz;
              if (!inBounds(bx, y, bz)) continue;
              const isEdge = (Math.abs(dx) === r || Math.abs(dz) === r);
              const isDoor = (step <= 2 && dx === 0 && dz === r);
              if (isDoor) {
                setBlockRaw(bx, y, bz, BLOCK.AIR);
              } else if (step === halfSize) {
                setBlockRaw(bx, y, bz, BLOCK.GOLD);
              } else if (isEdge || step === 0) {
                setBlockRaw(bx, y, bz, (step % 2 === 0) ? BLOCK.SAND : BLOCK.STONE);
              }
            }
          }
        }
        if (inBounds(px, baseY + halfSize + 1, pz)) {
          setBlockRaw(px, baseY + halfSize + 1, pz, BLOCK.STAR_BLOCK);
        }
      }

      function expansionTerrainV11() {
        clearLostDinos();
        if (currentBiome !== 'lostworld') return;
        worldData.fill(BLOCK.AIR);
        const cx = WORLD_X / 2;
        const cz = WORLD_Z / 2;

        for (let x = 0; x < WORLD_X; x++) {
          for (let z = 0; z < WORLD_Z; z++) {
            setBlockRaw(x, 0, z, BLOCK.BEDROCK);
            // Colline e montagne sotterranee molto estese
            const nHill = smoothNoise(x, z, 13, currentSeed) * 5.0;
            const nMtn = Math.pow(smoothNoise(x, z, 9, currentSeed + 41), 2) * 8.5;
            const distC = Math.hypot(x - cx, z - cz);
            let h = Math.floor(3 + nHill + (distC > 12 ? nMtn : nMtn * 0.25));
            h = Math.max(2, Math.min(13, h));

            for (let y = 1; y <= h; y++) {
              let b = BLOCK.STONE;
              if (y === h) b = h >= 10 ? BLOCK.STONE : (h <= 4 ? BLOCK.SAND : BLOCK.GRASS);
              else if (y >= h - 2) b = BLOCK.DIRT;
              setBlockRaw(x, y, z, b);
            }
            if (h <= 3) {
              for (let y = h + 1; y <= 4; y++) setBlockRaw(x, y, z, BLOCK.WATER);
            }

            // Volta sotterranea in cima con grande apertura luminosa al centro
            const isEdge = (x <= 1 || x >= WORLD_X - 2 || z <= 1 || z >= WORLD_Z - 2);
            if (isEdge) {
              for (let y = 1; y < WORLD_Y - 1; y++) setBlockRaw(x, y, z, BLOCK.STONE);
            } else if (distC > 11) {
              setBlockRaw(x, WORLD_Y - 3, z, BLOCK.STONE);
              setBlockRaw(x, WORLD_Y - 2, z, BLOCK.GRASS);
            }
          }
        }

        // Due piramidi antiche a gradoni nel mondo sotterraneo
        buildStepPyramid(12, 12, 5);
        buildStepPyramid(35, 34, 6);

        // Alberi preistorici sparsi sulle colline
        for (let x = 5; x < WORLD_X - 5; x += 6) {
          for (let z = 5; z < WORLD_Z - 5; z += 6) {
            if (Math.hypot(x - 12, z - 12) < 8 || Math.hypot(x - 35, z - 34) < 9) continue;
            if (hash2D(x, z, currentSeed + 612) > 0.62) {
              const ty = findCavernFloorY(x, z);
              if (ty >= 5 && ty <= 10) placeTree(x, ty, z, hash2D(x + 9, z, currentSeed) > 0.7);
            }
          }
        }

        spawnLostWorldDinos();
      }

      function expansionSkyV11() {
        if (currentBiome !== 'lostworld') return;
        cloudGroup.visible = false;
        rainbowGroup.visible = false;
        starField.material.opacity = 0;
        scene.background.setHex(0x1f3d36);
        scene.fog.color.setHex(0x1f3d36);
        ambientLight.intensity = 0.86;
        sunLight.intensity = 0.55;
        dom.timeBadge.textContent = '🦕 Terra Perduta';
      }

      function expansionUIV11() {
        const worlds = document.querySelector('.world-selector');
        if (!worlds) return;
        const b = document.createElement('button');
        b.type = 'button';
        b.className = 'world-option';
        b.dataset.biome = 'lostworld';
        b.setAttribute('role', 'radio');
        b.setAttribute('aria-checked', 'false');
        const spIco = document.createElement('span');
        spIco.className = 'ico';
        spIco.setAttribute('aria-hidden', 'true');
        spIco.textContent = '🦕';
        const spLbl = document.createElement('span');
        spLbl.textContent = 'Terra Perduta';
        b.append(spIco, spLbl);
        worlds.append(b);
      }
'''

change("      window.onload = initGame;", v11_js + "\n      window.onload = initGame;")
change("          expansionUIV7();\n          setupEventListeners();", "          expansionUIV7();\n          expansionUIV11();\n          setupEventListeners();")
change("        expansionTerrainV7();\n        rebuildAllChunks();", "        expansionTerrainV7();\n        expansionTerrainV11();\n        rebuildAllChunks();")
change("        expansionSkyV7();\n        expansionFire(dt);", "        expansionSkyV7();\n        expansionSkyV11();\n        expansionFire(dt);")
change("        updateSwimFish(dt, now * 0.001);", "        updateSwimFish(dt, now * 0.001);\n        updateLostDinos(dt, now * 0.001);")
change("          rebuildAllChunks();spawnCuteMobs();spawnUnderwaterFish();", "          rebuildAllChunks();spawnCuteMobs();spawnUnderwaterFish();spawnLostWorldDinos();")

# Spawn player inside the cavern floor in lostworld instead of on top of the ceiling
change(
    "        let sy = findSurfaceY(sx, sz);",
    "        let sy = currentBiome === 'lostworld' ? findCavernFloorY(sx, sz) : findSurfaceY(sx, sz);"
)

p.write_text(s, encoding='utf-8')

# Bump SW cache to eneacraft-v11
sw = Path('sw.js')
t = sw.read_text(encoding='utf-8')
t, n = re.subn(r"const CACHE_NAME = '[^']+';", "const CACHE_NAME = 'eneacraft-v11';", t, count=1)
if n != 1:
    raise SystemExit('SW cache anchor missing')
sw.write_text(t, encoding='utf-8')

for i, code in enumerate(re.findall(r'<script(?:\s[^>]*)?>([\s\S]*?)</script>', s)):
    if code.strip():
        Path(f'/tmp/eneacraft-v11-{i}.js').write_text(code, encoding='utf-8')
