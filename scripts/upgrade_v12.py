from pathlib import Path
import re

p = Path('index.html')
s = p.read_text(encoding='utf-8')
if '// EneaCraft v12:' in s:
    raise SystemExit('v12 upgrade already installed')

def change(old, new):
    global s
    if s.count(old) != 1:
        raise SystemExit('Anchor mismatch: ' + old[:100])
    s = s.replace(old, new, 1)

# 1. Make world dimensions mutable so Terra Perduta can be huge (80x40x80) while other worlds stay 48x24x48
change(
    """      const WORLD_X = 48;
      const WORLD_Y = 24;
      const WORLD_Z = 48;
      const CHUNK_SIZE = 16; // 3x3 = 9 chunk sul piano XZ
      const CHUNKS_X = WORLD_X / CHUNK_SIZE;
      const CHUNKS_Z = WORLD_Z / CHUNK_SIZE;""",
    """      let WORLD_X = 48;
      let WORLD_Y = 24;
      let WORLD_Z = 48;
      const CHUNK_SIZE = 16;
      let CHUNKS_X = WORLD_X / CHUNK_SIZE;
      let CHUNKS_Z = WORLD_Z / CHUNK_SIZE;"""
)

# Helper to clear old chunk meshes and resize world arrays cleanly
resize_helper = r'''
      // EneaCraft v12: Dynamic world sizing (80x40x80 for Terra Perduta, 48x24x48 for other worlds)
      function resizeWorldForBiome(biome) {
        const nx = biome === 'lostworld' ? 80 : 48;
        const ny = biome === 'lostworld' ? 40 : 24;
        const nz = biome === 'lostworld' ? 80 : 48;
        if (nx === WORLD_X && ny === WORLD_Y && nz === WORLD_Z) return;
        for (let cx = 0; cx < chunkMeshes.length; cx++) {
          if (!chunkMeshes[cx]) continue;
          for (let cz = 0; cz < chunkMeshes[cx].length; cz++) {
            const existing = chunkMeshes[cx][cz];
            if (!existing) continue;
            if (existing.opaque) { scene.remove(existing.opaque); existing.opaque.geometry.dispose(); }
            if (existing.transparent) { scene.remove(existing.transparent); existing.transparent.geometry.dispose(); }
          }
        }
        chunkMeshes = [];
        WORLD_X = nx;
        WORLD_Y = ny;
        WORLD_Z = nz;
        CHUNKS_X = WORLD_X / CHUNK_SIZE;
        CHUNKS_Z = WORLD_Z / CHUNK_SIZE;
        worldData = new Uint8Array(WORLD_X * WORLD_Y * WORLD_Z);
        if (camera) {
          camera.far = biome === 'lostworld' ? 220 : 140;
          camera.updateProjectionMatrix();
        }
        if (scene && scene.fog) {
          scene.fog.near = biome === 'lostworld' ? 38 : 26;
          scene.fog.far = biome === 'lostworld' ? 115 : 68;
        }
      }
'''

change("      function generateWorld(biome, seed) {\n        currentBiome = biome || 'hills';", resize_helper + "\n      function generateWorld(biome, seed) {\n        currentBiome = biome || 'hills';\n        resizeWorldForBiome(currentBiome);")

change(
    "          expansionValidate(data);\n          fireAges.clear();crouchToggle=false;",
    "          resizeWorldForBiome(data && data.biome ? data.biome : 'hills');\n          expansionValidate(data);\n          fireAges.clear();crouchToggle=false;"
)

change(
    "            const d=expansionValidate(JSON.parse(await file.text()));",
    "            const rawParsed=JSON.parse(await file.text());\n            resizeWorldForBiome(rawParsed && rawParsed.biome ? rawParsed.biome : 'hills');\n            const d=expansionValidate(rawParsed);"
)

# 2. Restore the ORIGINAL first Grotte Profonde (v7) geometry
old_cave_start = "        } else if (currentBiome === 'cave') {"
old_cave_end = "        } else if (currentBiome === 'noir') {"
i1 = s.index(old_cave_start)
i2 = s.index(old_cave_end)

original_v7_cave = """        } else if (currentBiome === 'cave') {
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
"""

s = s[:i1] + original_v7_cave + s[i2:]

# 3. Improve fossil ally movement: smoothly walk & step up/down 1 block when they have space, stay still when blocked
old_ally = """      function updateFossilAllies(dt) {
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

new_ally = """      function updateFossilAllies(dt) {
        const canStandAt = (bx, by, bz) => {
          if (by < 1 || by >= WORLD_Y - 2) return false;
          const feet = getBlock(bx, by, bz);
          const head = getBlock(bx, by + 1, bz);
          const floor = getBlock(bx, by - 1, bz);
          return !BLOCK_INFO[feet].solid && !BLOCK_INFO[head].solid && BLOCK_INFO[floor].solid && feet !== BLOCK.WATER;
        };
        for (let i = 0; i < mobs.length; i++) {
          const m = mobs[i];
          if (!m.isAlly) continue;
          const dx = player.x - m.x;
          const dz = player.z - m.z;
          const dist = Math.hypot(dx, dz);
          if (dist > 2.6) {
            const desiredYaw = Math.atan2(dx, dz);
            const step = Math.min(dist - 2.2, m.speed * dt);
            const nx = m.x + Math.sin(desiredYaw) * step;
            const nz = m.z + Math.cos(desiredYaw) * step;
            const ix = Math.floor(nx);
            const iy = Math.round(m.y);
            const iz = Math.floor(nz);
            let targetY = null;
            if (nx > 2 && nx < WORLD_X - 3 && nz > 2 && nz < WORLD_Z - 3) {
              if (canStandAt(ix, iy, iz)) targetY = iy;
              else if (canStandAt(ix, iy + 1, iz)) targetY = iy + 1;
              else if (canStandAt(ix, iy - 1, iz)) targetY = iy - 1;
            }
            if (targetY !== null) {
              m.moving = true;
              m.walkTimer = 1.0;
              m.idleTimer = 0;
              m.yaw = desiredYaw;
              m.x = nx;
              m.z = nz;
              m.y += (targetY - m.y) * Math.min(1, dt * 10);
            } else {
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

# 4. Upgrade Terra Perduta to a HUGE 80x40x80 hidden multi-level underground world
old_lw_start = "      function findCavernFloorY(wx, wz) {"
old_lw_end = "      function expansionSkyV11() {"
j1 = s.index(old_lw_start)
j2 = s.index(old_lw_end)

new_lw_block = r'''      function findCavernFloorY(wx, wz) {
        const ix = Math.max(2, Math.min(WORLD_X - 3, Math.floor(wx)));
        const iz = Math.max(2, Math.min(WORLD_Z - 3, Math.floor(wz)));
        for (let y = Math.min(20, WORLD_Y - 12); y >= 1; y--) {
          const b = getBlock(ix, y, iz);
          if (b !== BLOCK.AIR && b !== BLOCK.WATER) return y + 1;
        }
        return 5;
      }

      function spawnLostWorldDinos() {
        clearLostDinos();
        if (currentBiome !== 'lostworld') return;
        const specs = [
          // Dinosauri ENORMI (giganti colossali!)
          ['brachio', 3.1, 22, 54],
          ['brachio', 3.3, 58, 26],
          ['trex', 2.6, 42, 58],
          ['trex', 2.4, 20, 26],
          // Dinosauri di dimensioni normali sparsi nella grande valle
          ['tricera', 1.1, 18, 40],
          ['tricera', 1.2, 55, 50],
          ['tricera', 1.0, 34, 20],
          ['stego', 1.15, 28, 36],
          ['stego', 1.05, 50, 36],
          ['stego', 1.0, 44, 22],
          ['trex', 1.05, 30, 50],
          ['trex', 1.1, 62, 42],
          ['brachio', 1.2, 48, 60],
          ['brachio', 1.1, 24, 62]
        ];
        specs.forEach(([kind, sc, dx, dz]) => {
          if (dx < WORLD_X - 4 && dz < WORLD_Z - 4) {
            const dy = findCavernFloorY(dx, dz);
            lostDinos.push(createVoxelDino(kind, sc, dx, dy, dz));
          }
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
          if (nx > 6 && nx < WORLD_X - 7 && nz > 6 && nz < WORLD_Z - 7) {
            const ny = findCavernFloorY(nx, nz);
            const below = getBlock(Math.floor(nx), ny - 1, Math.floor(nz));
            if (Math.abs(ny - d.y) <= 1.4 && below !== BLOCK.WATER) {
              d.x = nx; d.z = nz;
              d.y += (ny - d.y) * Math.min(1, dt * 6);
              d.phase += dt * (d.scale > 1.8 ? 3.0 : 5.8);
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

      function buildStepPyramid(px, pz, halfSize, withTreasure) {
        const baseY = findCavernFloorY(px, pz) - 1;
        for (let step = 0; step <= halfSize; step++) {
          const r = halfSize - step;
          const y = baseY + step;
          if (y >= WORLD_Y - 12) break;
          for (let dx = -r; dx <= r; dx++) {
            for (let dz = -r; dz <= r; dz++) {
              const bx = px + dx, bz = pz + dz;
              if (!inBounds(bx, y, bz)) continue;
              const isEdge = (Math.abs(dx) === r || Math.abs(dz) === r);
              const isDoor = (step <= 3 && Math.abs(dx) <= 1 && dz === r);
              if (isDoor) {
                setBlockRaw(bx, y, bz, BLOCK.AIR);
              } else if (step === halfSize) {
                setBlockRaw(bx, y, bz, BLOCK.GOLD);
              } else if (isEdge || step === 0) {
                setBlockRaw(bx, y, bz, (step % 2 === 0) ? BLOCK.SAND : BLOCK.STONE);
              } else {
                setBlockRaw(bx, y, bz, BLOCK.AIR);
              }
            }
          }
        }
        if (withTreasure) {
          for (let dx = -1; dx <= 1; dx++) {
            for (let dz = -1; dz <= 1; dz++) {
              setBlockRaw(px + dx, baseY + 1, pz + dz, BLOCK.GOLD);
            }
          }
          setBlockRaw(px, baseY + 2, pz, BLOCK.STAR_BLOCK);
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

        // 3 LIVELLI:
        // Livello 1 (y = 1..18): Immensa Valle Perduta con montagne, colline, laghi, piramidi e dinosauri
        // Livello 2 (y = 22..29): Terrazze sospese, ponti antichi e grotte di cristallo con cascate
        // Livello 3 (y = 35..38): Superficie nascosta con prato, alberi e pozzo d'ingresso al mondo sotterraneo
        for (let x = 0; x < WORLD_X; x++) {
          for (let z = 0; z < WORLD_Z; z++) {
            setBlockRaw(x, 0, z, BLOCK.BEDROCK);
            const isEdge = (x <= 1 || x >= WORLD_X - 2 || z <= 1 || z >= WORLD_Z - 2);
            if (isEdge) {
              for (let y = 1; y < WORLD_Y - 1; y++) setBlockRaw(x, y, z, BLOCK.STONE);
              continue;
            }

            const distC = Math.hypot(x - cx, z - cz);

            // LIVELLO 1: Fondo valle, colline e grandi montagne sotterranee
            const nHill = smoothNoise(x, z, 16, currentSeed) * 6.0;
            const nMtn = Math.pow(smoothNoise(x, z, 12, currentSeed + 41), 2) * 12.0;
            let h = Math.floor(3 + nHill + (distC > 18 ? nMtn : nMtn * 0.25));
            h = Math.max(2, Math.min(17, h));
            for (let y = 1; y <= h; y++) {
              let b = BLOCK.STONE;
              if (y === h) b = h >= 13 ? BLOCK.STONE : (h <= 4 ? BLOCK.SAND : BLOCK.GRASS);
              else if (y >= h - 2) b = BLOCK.DIRT;
              else if (y <= 4 && hash2D(x * 7 + y, z * 13, currentSeed + 888) > 0.95) b = BLOCK.GOLD;
              setBlockRaw(x, y, z, b);
            }
            if (h <= 4) {
              for (let y = h + 1; y <= 5; y++) setBlockRaw(x, y, z, BLOCK.WATER);
            }

            // LIVELLO 2: Terrazze sospese e grotte di cristallo lungo il perimetro + ponti
            const shelfNoise = smoothNoise(x, z, 11, currentSeed + 303);
            const onBridge = (Math.abs(x - cx) <= 1 && distC > 10 && distC < 32) || (Math.abs(z - cz) <= 1 && distC > 10 && distC < 32);
            if ((distC > 24 && shelfNoise > 0.56) || onBridge) {
              setBlockRaw(x, 23, z, BLOCK.STONE);
              setBlockRaw(x, 24, z, onBridge ? BLOCK.MARBLE : BLOCK.GRASS);
              if (!onBridge && hash2D(x, z, currentSeed + 515) > 0.97) {
                setBlockRaw(x, 25, z, BLOCK.STAR_BLOCK);
              }
            }

            // LIVELLO 3: Mondo di superficie nascosto sopra (y = 35..38) con cratere d'ingresso al centro
            const isEntranceHole = distC < 7;
            if (!isEntranceHole) {
              const surfH = 36 + Math.floor(smoothNoise(x, z, 15, currentSeed + 909) * 2);
              setBlockRaw(x, 34, z, BLOCK.STONE);
              setBlockRaw(x, 35, z, BLOCK.DIRT);
              for (let y = 36; y <= surfH; y++) {
                setBlockRaw(x, y, z, y === surfH ? BLOCK.GRASS : BLOCK.DIRT);
              }
              // Cristalli luminosi appesi al soffitto della caverna
              if (hash2D(x * 3, z * 5, currentSeed + 777) > 0.985) {
                setBlockRaw(x, 33, z, BLOCK.STAR_BLOCK);
              }
            }
          }
        }

        // Cascata spettacolare dal Livello 2 al lago del Livello 1
        for (let y = 5; y <= 24; y++) {
          setBlockRaw(cx - 12, y, cz, BLOCK.WATER);
          setBlockRaw(cx - 12, y, cz + 1, BLOCK.WATER);
        }

        // Scala/rampa antica a spirale dall'ingresso centrale verso la valle
        for (let step = 0; step < 28; step++) {
          const ang = step * 0.35;
          const sx = Math.round(cx + Math.cos(ang) * 5.5);
          const sz = Math.round(cz + Math.sin(ang) * 5.5);
          const sy = 35 - step;
          if (sy >= 6 && inBounds(sx, sy, sz)) {
            setBlockRaw(sx, sy, sz, BLOCK.MARBLE);
            setBlockRaw(sx + 1, sy, sz, BLOCK.STONE);
            if (step % 6 === 0 && inBounds(sx, sy + 1, sz)) setBlockRaw(sx, sy + 1, sz, BLOCK.LAMP);
          }
        }

        // 3 Piramidi antiche nel mondo perduto (una Grande Piramide con camera del tesoro + 2 minori)
        buildStepPyramid(20, 20, 7, true);
        buildStepPyramid(58, 58, 9, true);
        buildStepPyramid(58, 22, 6, false);

        // Colonne di marmo e antiche rovine con bracieri attorno al centro
        [[cx + 12, cz + 10], [cx + 12, cz - 10], [cx - 10, cz + 14], [cx - 10, cz - 14]].forEach(([rx, rz]) => {
          const ry = findCavernFloorY(rx, rz);
          for (let h = 0; h < 6; h++) setBlockRaw(rx, ry + h, rz, BLOCK.MARBLE);
          setBlockRaw(rx, ry + 6, rz, BLOCK.GOLD);
          setBlockRaw(rx, ry + 7, rz, BLOCK.FIRE);
        });

        // Foreste preistoriche nel Livello 1 e alberi sulla superficie nascosta (Livello 3)
        for (let x = 6; x < WORLD_X - 6; x += 6) {
          for (let z = 6; z < WORLD_Z - 6; z += 6) {
            if (Math.hypot(x - 20, z - 20) < 10 || Math.hypot(x - 58, z - 58) < 12 || Math.hypot(x - 58, z - 22) < 9) continue;
            if (hash2D(x, z, currentSeed + 612) > 0.58) {
              const ty = findCavernFloorY(x, z);
              if (ty >= 6 && ty <= 13) placeTree(x, ty, z, hash2D(x + 9, z, currentSeed) > 0.65);
            }
          }
        }

        spawnLostWorldDinos();
      }

'''

s = s[:j1] + new_lw_block + s[j2:]

p.write_text(s, encoding='utf-8')

# Bump SW cache to eneacraft-v12
sw = Path('sw.js')
t = sw.read_text(encoding='utf-8')
t, n = re.subn(r"const CACHE_NAME = '[^']+';", "const CACHE_NAME = 'eneacraft-v12';", t, count=1)
if n != 1:
    raise SystemExit('SW cache anchor missing')
sw.write_text(t, encoding='utf-8')

for i, code in enumerate(re.findall(r'<script(?:\s[^>]*)?>([\s\S]*?)</script>', s)):
    if code.strip():
        Path(f'/tmp/eneacraft-v12-{i}.js').write_text(code, encoding='utf-8')
