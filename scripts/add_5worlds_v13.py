from pathlib import Path
import re

p = Path('index.html')
s = p.read_text(encoding='utf-8')
if '// EneaCraft v13: 5 New Worlds' in s:
    raise SystemExit('v13 5 worlds already installed')

def change(old, new):
    global s
    if s.count(old) != 1:
        raise SystemExit('Anchor mismatch: ' + old[:100])
    s = s.replace(old, new, 1)

# 1. Extend dynamic world sizing to support 64x32x64 for Jungle and Atlantis
change(
    """      function resizeWorldForBiome(biome) {
        const nx = biome === 'lostworld' ? 80 : 48;
        const ny = biome === 'lostworld' ? 40 : 24;
        const nz = biome === 'lostworld' ? 80 : 48;""",
    """      function resizeWorldForBiome(biome) {
        const isHuge = biome === 'lostworld';
        const isLarge = biome === 'jungle' || biome === 'atlantis';
        const nx = isHuge ? 80 : (isLarge ? 64 : 48);
        const ny = isHuge ? 40 : (isLarge ? 32 : 24);
        const nz = isHuge ? 80 : (isLarge ? 64 : 48);"""
)

change(
    """        if (camera) {
          camera.far = biome === 'lostworld' ? 220 : 140;
          camera.updateProjectionMatrix();
        }
        if (scene && scene.fog) {
          scene.fog.near = biome === 'lostworld' ? 38 : 26;
          scene.fog.far = biome === 'lostworld' ? 115 : 68;
        }""",
    """        if (camera) {
          camera.far = isHuge ? 220 : (isLarge ? 180 : 140);
          camera.updateProjectionMatrix();
        }
        if (scene && scene.fog) {
          scene.fog.near = isHuge ? 38 : (isLarge ? 32 : 26);
          scene.fog.far = isHuge ? 115 : (isLarge ? 92 : 68);
        }"""
)

# 2. Low gravity on the Moon (optional safe regex patch on player.vy gravity line)
grav_pat = re.compile(r'player\.vy\s*-=\s*([A-Z0-9_.]+)\s*\*\s*dt;')
m_grav = grav_pat.search(s)
if m_grav:
    orig_g = m_grav.group(0)
    g_expr = m_grav.group(1)
    s = s.replace(orig_g, f"player.vy -= ({g_expr} * (currentBiome === 'moon' ? 0.36 : 1)) * dt;", 1)

# 3. Safe spawn height for Atlantis (inside dome) and Lost World
change(
    "        let sy = currentBiome === 'lostworld' ? findCavernFloorY(sx, sz) : findSurfaceY(sx, sz);",
    "        let sy = currentBiome === 'lostworld' ? findCavernFloorY(sx, sz) : (currentBiome === 'atlantis' ? 7 : findSurfaceY(sx, sz));"
)

v13_js = r'''
      // EneaCraft v13: 5 New Worlds (crystal, jungle, moon, candy, atlantis)
      expansionBiomes.push('crystal', 'jungle', 'moon', 'candy', 'atlantis');
      let v13Entities = [];
      let v13SkyProps = [];

      function clearV13World() {
        v13Entities.forEach(e => scene.remove(e.group));
        v13Entities = [];
        v13SkyProps.forEach(o => scene.remove(o));
        v13SkyProps = [];
      }

      function spawnV13Entity(kind, x, y, z) {
        const g = new THREE.Group();
        const parts = [];
        let mode = 'walk';
        let speed = 1.2;

        if (kind === 'penguin') {
          const blackM = new THREE.MeshLambertMaterial({ color: 0x111827 });
          const whiteM = new THREE.MeshLambertMaterial({ color: 0xf8fafc });
          const beakM = new THREE.MeshLambertMaterial({ color: 0xf97316 });
          const body = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.62, 0.36), blackM);
          body.position.set(0, 0.38, 0); g.add(body);
          const belly = new THREE.Mesh(new THREE.BoxGeometry(0.32, 0.48, 0.08), whiteM);
          belly.position.set(0, 0.34, 0.17); g.add(belly);
          const beak = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.08, 0.18), beakM);
          beak.position.set(0, 0.54, 0.24); g.add(beak);
          [-0.24, 0.24].forEach(wx => {
            const wing = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.35, 0.18), blackM);
            wing.position.set(wx, 0.38, 0); g.add(wing); parts.push(wing);
          });
          speed = 0.9;
        } else if (kind === 'yeti') {
          const furM = new THREE.MeshLambertMaterial({ color: 0xe0f2fe });
          const faceM = new THREE.MeshLambertMaterial({ color: 0x38bdf8 });
          const body = new THREE.Mesh(new THREE.BoxGeometry(1.1, 1.3, 0.75), furM);
          body.position.set(0, 1.45, 0); g.add(body);
          const head = new THREE.Mesh(new THREE.BoxGeometry(0.7, 0.65, 0.65), furM);
          head.position.set(0, 2.38, 0.05); g.add(head);
          const face = new THREE.Mesh(new THREE.BoxGeometry(0.46, 0.32, 0.1), faceM);
          face.position.set(0, 2.36, 0.35); g.add(face);
          [-0.75, 0.75].forEach(ax => {
            const arm = new THREE.Mesh(new THREE.BoxGeometry(0.32, 1.1, 0.32), furM);
            arm.position.set(ax, 1.45, 0); g.add(arm); parts.push(arm);
          });
          [-0.32, 0.32].forEach(lx => {
            const leg = new THREE.Mesh(new THREE.BoxGeometry(0.36, 0.85, 0.36), furM);
            leg.position.set(lx, 0.42, 0); g.add(leg); parts.push(leg);
          });
          speed = 0.85;
        } else if (kind === 'parrot') {
          const col = [0xef4444, 0x22c55e, 0x3b82f6, 0xfacc15][Math.floor(Math.random() * 4)];
          const bodyM = new THREE.MeshLambertMaterial({ color: col });
          const wingM = new THREE.MeshLambertMaterial({ color: 0xfde047 });
          const body = new THREE.Mesh(new THREE.BoxGeometry(0.24, 0.24, 0.48), bodyM);
          g.add(body);
          [-0.24, 0.24].forEach(wx => {
            const w = new THREE.Mesh(new THREE.BoxGeometry(0.34, 0.06, 0.26), wingM);
            w.position.set(wx, 0.04, 0); g.add(w); parts.push(w);
          });
          mode = 'fly';
          speed = 2.6;
        } else if (kind === 'rover') {
          const hullM = new THREE.MeshLambertMaterial({ color: 0xe2e8f0 });
          const solarM = new THREE.MeshLambertMaterial({ color: 0x1d4ed8 });
          const wheelM = new THREE.MeshLambertMaterial({ color: 0x1e293b });
          const body = new THREE.Mesh(new THREE.BoxGeometry(0.8, 0.36, 1.1), hullM);
          body.position.set(0, 0.45, 0); g.add(body);
          const panel = new THREE.Mesh(new THREE.BoxGeometry(1.1, 0.06, 0.7), solarM);
          panel.position.set(0, 0.7, -0.1); g.add(panel);
          const mast = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.45, 0.12), hullM);
          mast.position.set(0, 0.82, 0.36); g.add(mast);
          [[-0.45, -0.38], [0.45, -0.38], [-0.45, 0.38], [0.45, 0.38]].forEach(([wx, wz]) => {
            const wh = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.28, 0.28), wheelM);
            wh.position.set(wx, 0.18, wz); g.add(wh); parts.push(wh);
          });
          speed = 1.4;
        } else if (kind === 'gummy') {
          const col = [0xf472b6, 0x38bdf8, 0xfacc15, 0x4ade80, 0xc084fc][Math.floor(Math.random() * 5)];
          const mat = new THREE.MeshLambertMaterial({ color: col });
          const body = new THREE.Mesh(new THREE.BoxGeometry(0.55, 0.65, 0.42), mat);
          body.position.set(0, 0.55, 0); g.add(body);
          const head = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.46, 0.42), mat);
          head.position.set(0, 1.08, 0); g.add(head);
          [-0.2, 0.2].forEach(ex => {
            const ear = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.16, 0.14), mat);
            ear.position.set(ex, 1.36, 0); g.add(ear);
          });
          [-0.18, 0.18].forEach(lx => {
            const leg = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.28, 0.22), mat);
            leg.position.set(lx, 0.14, 0); g.add(leg); parts.push(leg);
          });
          speed = 1.25;
        } else if (kind === 'shark' || kind === 'manta') {
          const mat = new THREE.MeshLambertMaterial({ color: kind === 'shark' ? 0x475569 : 0x1e3a8a });
          const bellyM = new THREE.MeshLambertMaterial({ color: 0xe2e8f0 });
          if (kind === 'shark') {
            const body = new THREE.Mesh(new THREE.BoxGeometry(0.7, 0.65, 2.2), mat);
            g.add(body);
            const fin = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.55, 0.55), mat);
            fin.position.set(0, 0.52, -0.1); g.add(fin);
            const tail = new THREE.Mesh(new THREE.BoxGeometry(0.14, 0.75, 0.6), mat);
            tail.position.set(0, 0.05, -1.35); g.add(tail); parts.push(tail);
          } else {
            const body = new THREE.Mesh(new THREE.BoxGeometry(2.8, 0.16, 1.6), mat);
            g.add(body);
            const belly = new THREE.Mesh(new THREE.BoxGeometry(1.4, 0.1, 1.0), bellyM);
            belly.position.set(0, -0.1, 0); g.add(belly);
            const tail = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.1, 1.6), mat);
            tail.position.set(0, 0, -1.5); g.add(tail); parts.push(tail);
          }
          mode = 'orbit';
          speed = 0.22 + Math.random() * 0.12;
        }

        g.position.set(x, y, z);
        scene.add(g);
        v13Entities.push({
          kind, mode, group: g, parts, x, y, z, baseY: y,
          yaw: Math.random() * Math.PI * 2,
          orbitAng: Math.random() * Math.PI * 2,
          orbitRad: 21 + Math.random() * 7,
          speed, phase: Math.random() * Math.PI * 2,
          turnTimer: 2 + Math.random() * 3
        });
      }

      function spawnV13WorldEntities() {
        clearV13World();
        const cx = WORLD_X / 2, cz = WORLD_Z / 2;
        if (currentBiome === 'crystal') {
          // Aurora Boreale 3D nel cielo
          const auroraColors = [0x22d3ee, 0x34d399, 0xa855f7];
          auroraColors.forEach((col, i) => {
            const band = new THREE.Mesh(
              new THREE.PlaneGeometry(58, 7, 12, 1),
              new THREE.MeshBasicMaterial({ color: col, transparent: true, opacity: 0.34, side: THREE.DoubleSide })
            );
            band.position.set(cx + (i - 1) * 7, 29 + i * 2, cz - 14 + i * 6);
            band.rotation.y = 0.25 * (i - 1);
            scene.add(band);
            v13SkyProps.push(band);
          });
          for (let i = 0; i < 6; i++) {
            const px = 10 + i * 5.5, pz = 12 + (i % 3) * 10;
            spawnV13Entity('penguin', px, findSurfaceY(px, pz), pz);
          }
          spawnV13Entity('yeti', cx + 10, findSurfaceY(cx + 10, cz + 10), cz + 10);
        } else if (currentBiome === 'jungle') {
          for (let i = 0; i < 10; i++) {
            spawnV13Entity('parrot', 10 + Math.random() * (WORLD_X - 20), 16 + Math.random() * 9, 10 + Math.random() * (WORLD_Z - 20));
          }
        } else if (currentBiome === 'moon') {
          // La Terra visibile nel cielo lunare!
          const earth = new THREE.Mesh(
            new THREE.BoxGeometry(8, 8, 8),
            new THREE.MeshBasicMaterial({ color: 0x2563eb })
          );
          earth.position.set(cx + 22, 34, cz - 26);
          const cont = new THREE.Mesh(new THREE.BoxGeometry(8.2, 4.2, 4.2), new THREE.MeshBasicMaterial({ color: 0x22c55e }));
          earth.add(cont);
          scene.add(earth);
          v13SkyProps.push(earth);
          for (let i = 0; i < 4; i++) {
            const rx = 12 + i * 8, rz = 14 + (i % 2) * 16;
            spawnV13Entity('rover', rx, findSurfaceY(rx, rz), rz);
          }
        } else if (currentBiome === 'candy') {
          for (let i = 0; i < 9; i++) {
            const gx = 10 + (i % 3) * 12, gz = 10 + Math.floor(i / 3) * 12;
            spawnV13Entity('gummy', gx, findSurfaceY(gx, gz), gz);
          }
        } else if (currentBiome === 'atlantis') {
          for (let i = 0; i < 4; i++) spawnV13Entity('shark', cx + 22, 12 + i * 3, cz);
          for (let i = 0; i < 4; i++) spawnV13Entity('manta', cx - 22, 15 + i * 2.5, cz);
        }
      }

      function updateV13Entities(dt, tSec) {
        const cx = WORLD_X / 2, cz = WORLD_Z / 2;
        if (currentBiome === 'crystal') {
          v13SkyProps.forEach((b, i) => { b.position.y = 29 + i * 2 + Math.sin(tSec * 0.9 + i) * 1.1; });
        } else if (currentBiome === 'moon' && v13SkyProps[0]) {
          v13SkyProps[0].rotation.y = tSec * 0.12;
        }
        for (let i = 0; i < v13Entities.length; i++) {
          const e = v13Entities[i];
          if (e.mode === 'orbit') {
            e.orbitAng += e.speed * dt;
            e.x = cx + Math.cos(e.orbitAng) * e.orbitRad;
            e.z = cz + Math.sin(e.orbitAng) * e.orbitRad;
            e.y = e.baseY + Math.sin(tSec * 1.4 + i) * 1.1;
            e.yaw = -e.orbitAng;
            e.parts.forEach(p => { p.rotation.y = Math.sin(tSec * 4.5 + i) * 0.35; });
          } else if (e.mode === 'fly') {
            e.turnTimer -= dt;
            if (e.turnTimer <= 0) { e.yaw += (Math.random() - 0.5) * 2.0; e.turnTimer = 2 + Math.random() * 3; }
            const nx = e.x + Math.sin(e.yaw) * e.speed * dt;
            const nz = e.z + Math.cos(e.yaw) * e.speed * dt;
            if (nx > 5 && nx < WORLD_X - 6 && nz > 5 && nz < WORLD_Z - 6) { e.x = nx; e.z = nz; } else { e.yaw += Math.PI * 0.85; }
            e.y = e.baseY + Math.sin(tSec * 3 + i) * 1.2;
            const flap = Math.sin(tSec * 12 + i) * 0.6;
            if (e.parts[0]) e.parts[0].rotation.z = flap;
            if (e.parts[1]) e.parts[1].rotation.z = -flap;
          } else {
            e.turnTimer -= dt;
            if (e.turnTimer <= 0) { e.yaw += (Math.random() - 0.5) * 1.8; e.turnTimer = 2 + Math.random() * 3.5; }
            const nx = e.x + Math.sin(e.yaw) * e.speed * dt;
            const nz = e.z + Math.cos(e.yaw) * e.speed * dt;
            if (nx > 4 && nx < WORLD_X - 5 && nz > 4 && nz < WORLD_Z - 5) {
              const ny = findSurfaceY(nx, nz);
              const below = getBlock(Math.floor(nx), ny - 1, Math.floor(nz));
              if (Math.abs(ny - e.y) <= 1.2 && below !== BLOCK.WATER) {
                e.x = nx; e.z = nz; e.y += (ny - e.y) * Math.min(1, dt * 7);
                e.phase += dt * 6;
                const sw = Math.sin(e.phase) * 0.35;
                e.parts.forEach((pt, idx) => { pt.rotation.x = idx % 2 === 0 ? sw : -sw; });
              } else { e.yaw += Math.PI * 0.75; }
            } else { e.yaw += Math.PI * 0.85; }
          }
          e.group.position.set(e.x, e.y, e.z);
          e.group.rotation.y = e.yaw;
        }
      }

      function expansionTerrainV13() {
        clearV13World();
        const cx = Math.floor(WORLD_X / 2), cz = Math.floor(WORLD_Z / 2);

        if (currentBiome === 'crystal') {
          worldData.fill(BLOCK.AIR);
          for (let x = 0; x < WORLD_X; x++) {
            for (let z = 0; z < WORLD_Z; z++) {
              setBlockRaw(x, 0, z, BLOCK.BEDROCK);
              const canyon = Math.abs(x - cx) < 4 && Math.abs(z - cz) > 8;
              let h = canyon ? 2 : (6 + Math.floor(smoothNoise(x, z, 11, currentSeed) * 6));
              for (let y = 1; y <= h; y++) {
                const b = y === h ? (canyon ? BLOCK.WATER : BLOCK.SNOW) : (y >= h - 1 ? BLOCK.GLASS : BLOCK.MARBLE);
                setBlockRaw(x, y, z, b);
              }
              if (canyon) for (let y = 3; y <= 4; y++) setBlockRaw(x, y, z, BLOCK.WATER);
              if (!canyon && hash2D(x, z, currentSeed + 123) > 0.96) {
                for (let s = 1; s <= 4; s++) setBlockRaw(x, h + s, z, s === 4 ? BLOCK.STAR_BLOCK : BLOCK.GLASS);
              }
            }
          }
          // Castello di Cristallo centrale
          const base = 9;
          for (let dx = -6; dx <= 6; dx++) {
            for (let dz = -6; dz <= 6; dz++) {
              setBlockRaw(cx + dx, base, cz + dz, BLOCK.MARBLE);
              const edge = Math.abs(dx) === 6 || Math.abs(dz) === 6;
              const corner = Math.abs(dx) === 6 && Math.abs(dz) === 6;
              const door = Math.abs(dx) <= 1 && dz === 6;
              if (edge && !door) {
                const top = corner ? 10 : 6;
                for (let h = 1; h <= top; h++) {
                  setBlockRaw(cx + dx, base + h, cz + dz, (h % 2 === 0) ? BLOCK.GLASS : BLOCK.MARBLE);
                }
                if (corner) setBlockRaw(cx + dx, base + top + 1, cz + dz, BLOCK.STAR_BLOCK);
              }
            }
          }
          // Ponti congelati sul canyon
          for (let dx = -5; dx <= 5; dx++) {
            setBlockRaw(cx + dx, 8, cz + 14, BLOCK.GLASS);
            setBlockRaw(cx + dx, 8, cz - 14, BLOCK.GLASS);
          }
          spawnV13WorldEntities();
        } else if (currentBiome === 'jungle') {
          worldData.fill(BLOCK.AIR);
          for (let x = 0; x < WORLD_X; x++) {
            for (let z = 0; z < WORLD_Z; z++) {
              setBlockRaw(x, 0, z, BLOCK.BEDROCK);
              const river = Math.abs(x - z) < 4;
              const h = river ? 3 : (5 + Math.floor(smoothNoise(x, z, 12, currentSeed) * 4));
              for (let y = 1; y <= h; y++) {
                setBlockRaw(x, y, z, y === h ? (river ? BLOCK.SAND : BLOCK.GRASS) : BLOCK.DIRT);
              }
              if (river) for (let y = 4; y <= 5; y++) setBlockRaw(x, y, z, BLOCK.WATER);
            }
          }
          // 6 Alberi Colossali con piattaforme/case sugli alberi
          const trees = [[16, 16], [46, 16], [16, 46], [46, 46], [32, 22], [32, 42]];
          trees.forEach(([tx, tz]) => {
            const topY = 20;
            for (let y = 4; y <= topY; y++) {
              for (let dx = -1; dx <= 1; dx++) {
                for (let dz = -1; dz <= 1; dz++) {
                  setBlockRaw(tx + dx, y, tz + dz, BLOCK.WOOD);
                }
              }
            }
            // Chioma immensa
            for (let dx = -5; dx <= 5; dx++) {
              for (let dz = -5; dz <= 5; dz++) {
                if (dx * dx + dz * dz <= 28) {
                  setBlockRaw(tx + dx, topY + 1, tz + dz, BLOCK.LEAVES);
                  if (dx * dx + dz * dz <= 16) setBlockRaw(tx + dx, topY + 2, tz + dz, (dx + dz) % 3 === 0 ? BLOCK.BLOSSOM : BLOCK.LEAVES);
                }
              }
            }
            // Casa/piattaforma sospesa a y = 15
            for (let dx = -3; dx <= 3; dx++) {
              for (let dz = -3; dz <= 3; dz++) {
                setBlockRaw(tx + dx, 15, tz + dz, BLOCK.PLANKS);
              }
            }
            setBlockRaw(tx + 3, 16, tz + 3, BLOCK.LAMP);
          });
          // Ponti sospesi tra gli alberi
          for (let x = 16; x <= 46; x++) {
            setBlockRaw(x, 15, 16, BLOCK.PLANKS);
            setBlockRaw(x, 15, 46, BLOCK.PLANKS);
          }
          for (let z = 16; z <= 46; z++) {
            setBlockRaw(16, 15, z, BLOCK.PLANKS);
            setBlockRaw(46, 15, z, BLOCK.PLANKS);
          }
          // Cascata dalla chioma al fiume
          for (let y = 5; y <= 21; y++) setBlockRaw(32, y, 26, BLOCK.WATER);
          spawnV13WorldEntities();
        } else if (currentBiome === 'moon') {
          worldData.fill(BLOCK.AIR);
          const craters = [[14, 14, 6], [34, 16, 5], [16, 35, 7], [36, 36, 5]];
          for (let x = 0; x < WORLD_X; x++) {
            for (let z = 0; z < WORLD_Z; z++) {
              setBlockRaw(x, 0, z, BLOCK.BEDROCK);
              let h = 6 + Math.floor(smoothNoise(x, z, 12, currentSeed) * 3);
              craters.forEach(([crx, crz, rad]) => {
                const d = Math.hypot(x - crx, z - crz);
                if (d < rad - 1) h = Math.max(2, h - Math.floor((rad - d) * 0.7));
                else if (d < rad + 1.2) h += 1;
              });
              for (let y = 1; y <= h; y++) {
                setBlockRaw(x, y, z, (y === h && hash2D(x, z, currentSeed + 9) > 0.75) ? BLOCK.MARBLE : BLOCK.STONE);
              }
            }
          }
          // Base Spaziale con cupola di vetro
          const by = 7;
          for (let dx = -5; dx <= 5; dx++) {
            for (let dz = -5; dz <= 5; dz++) {
              const r = Math.hypot(dx, dz);
              if (r <= 5.2) {
                setBlockRaw(cx + dx, by, cz + dz, BLOCK.MARBLE);
                for (let dy = 1; dy <= 5; dy++) {
                  const s3 = Math.hypot(dx, dy, dz);
                  if (s3 >= 4.2 && s3 <= 5.2) {
                    const isDoor = dy <= 2 && Math.abs(dx) <= 1 && dz > 3;
                    setBlockRaw(cx + dx, by + dy, cz + dz, isDoor ? BLOCK.AIR : BLOCK.GLASS);
                  } else if (s3 < 4.2) {
                    setBlockRaw(cx + dx, by + dy, cz + dz, BLOCK.AIR);
                  }
                }
              }
            }
          }
          setBlockRaw(cx, by + 1, cz, BLOCK.LAMP);
          // Razzo spaziale vicino alla base
          const rx = cx + 10, rz = cz;
          for (let y = 7; y <= 18; y++) {
            const b = y === 18 ? BLOCK.GOLD : (y % 3 === 0 ? BLOCK.RED_WOOL || BLOCK.BRICK : BLOCK.MARBLE);
            setBlockRaw(rx, y, rz, b);
            if (y <= 14) {
              setBlockRaw(rx + 1, y, rz, b); setBlockRaw(rx - 1, y, rz, b);
              setBlockRaw(rx, y, rz + 1, b); setBlockRaw(rx, y, rz - 1, b);
            }
          }
          spawnV13WorldEntities();
        } else if (currentBiome === 'candy') {
          worldData.fill(BLOCK.AIR);
          for (let x = 0; x < WORLD_X; x++) {
            for (let z = 0; z < WORLD_Z; z++) {
              setBlockRaw(x, 0, z, BLOCK.BEDROCK);
              const river = Math.abs(z - cz - Math.sin(x * 0.2) * 4) < 2.2;
              const h = river ? 4 : (6 + Math.floor(smoothNoise(x, z, 11, currentSeed) * 4));
              for (let y = 1; y <= h; y++) {
                let b = BLOCK.DIRT;
                if (river && y === h) b = BLOCK.WOOD;
                else if (y === h) b = ((x + z) % 7 === 0) ? BLOCK.SNOW : BLOCK.BLOSSOM;
                else if (y === h - 1) b = BLOCK.SAND;
                setBlockRaw(x, y, z, b);
              }
            }
          }
          // Alberi Lecca-Lecca colorati
          for (let x = 7; x < WORLD_X - 7; x += 9) {
            for (let z = 7; z < WORLD_Z - 7; z += 9) {
              const ty = findSurfaceY(x, z);
              if (ty < 6) continue;
              for (let h = 0; h < 5; h++) setBlockRaw(x, ty + h, z, BLOCK.MARBLE);
              const candyB = (x + z) % 2 === 0 ? BLOCK.BLOSSOM : BLOCK.GOLD;
              for (let dx = -2; dx <= 2; dx++) {
                for (let dy = -2; dy <= 2; dy++) {
                  if (dx * dx + dy * dy <= 5) setBlockRaw(x + dx, ty + 6 + dy, z, candyB);
                }
              }
            }
          }
          // Casetta di Pan di Zenzero al centro
          const gy = findSurfaceY(cx, cz - 7);
          for (let dx = -3; dx <= 3; dx++) {
            for (let dz = -3; dz <= 3; dz++) {
              const edge = Math.abs(dx) === 3 || Math.abs(dz) === 3;
              for (let h = 0; h <= 3; h++) {
                if (edge && !(dx === 0 && dz === 3 && h <= 1)) {
                  setBlockRaw(cx + dx, gy + h, cz - 7 + dz, h === 3 ? BLOCK.SNOW : BLOCK.BRICK);
                }
              }
              setBlockRaw(cx + dx, gy + 4, cz - 7 + dz, BLOCK.SNOW);
            }
          }
          setBlockRaw(cx, gy + 5, cz - 7, BLOCK.STAR_BLOCK);
          spawnV13WorldEntities();
        } else if (currentBiome === 'atlantis') {
          worldData.fill(BLOCK.AIR);
          const domeR = 18;
          for (let x = 0; x < WORLD_X; x++) {
            for (let z = 0; z < WORLD_Z; z++) {
              setBlockRaw(x, 0, z, BLOCK.BEDROCK);
              const dist = Math.hypot(x - cx, z - cz);
              const floorY = dist <= domeR ? 5 : (3 + Math.floor(smoothNoise(x, z, 11, currentSeed) * 4));
              for (let y = 1; y <= floorY; y++) {
                setBlockRaw(x, y, z, dist <= domeR ? (y === floorY ? BLOCK.MARBLE : BLOCK.STONE) : BLOCK.SAND);
              }
              for (let y = floorY + 1; y <= 26; y++) {
                const s3 = Math.hypot(x - cx, y - 5, z - cz);
                if (s3 > domeR) {
                  setBlockRaw(x, y, z, BLOCK.WATER);
                } else if (s3 >= domeR - 1.2) {
                  setBlockRaw(x, y, z, BLOCK.GLASS);
                }
              }
            }
          }
          // Tempio di Atlantide al centro della cupola
          for (let dx = -6; dx <= 6; dx++) {
            for (let dz = -6; dz <= 6; dz++) {
              setBlockRaw(cx + dx, 6, cz + dz, BLOCK.MARBLE);
              if ((Math.abs(dx) === 5 || Math.abs(dz) === 5) && (dx % 2 === 0 || dz % 2 === 0)) {
                for (let h = 1; h <= 7; h++) setBlockRaw(cx + dx, 6 + h, cz + dz, BLOCK.MARBLE);
              }
              setBlockRaw(cx + dx, 14, cz + dz, (Math.abs(dx) <= 2 && Math.abs(dz) <= 2) ? BLOCK.GOLD : BLOCK.MARBLE);
            }
          }
          setBlockRaw(cx, 15, cz, BLOCK.STAR_BLOCK);
          // Fontana luminosa davanti al tempio
          for (let dx = -2; dx <= 2; dx++) {
            for (let dz = -2; dz <= 2; dz++) {
              setBlockRaw(cx + dx, 6, cz + 11 + dz, (Math.abs(dx) === 2 || Math.abs(dz) === 2) ? BLOCK.GOLD : BLOCK.WATER);
            }
          }
          setBlockRaw(cx, 8, cz + 11, BLOCK.STAR_BLOCK);
          spawnV13WorldEntities();
        }
      }

      function expansionSkyV13() {
        if (currentBiome === 'crystal') {
          cloudGroup.visible = false; rainbowGroup.visible = false;
          scene.background.setHex(0x0b1630); scene.fog.color.setHex(0x0b1630);
          ambientLight.intensity = 0.78; starField.material.opacity = 0.9;
          dom.timeBadge.textContent = '❄️ Città di Cristallo';
        } else if (currentBiome === 'jungle') {
          cloudGroup.visible = true; rainbowGroup.visible = true;
          scene.background.setHex(0x4ade80); scene.fog.color.setHex(0x86efac);
          ambientLight.intensity = 0.88; starField.material.opacity = 0;
          dom.timeBadge.textContent = '🦜 Giungla Sospesa';
        } else if (currentBiome === 'moon') {
          cloudGroup.visible = false; rainbowGroup.visible = false;
          scene.background.setHex(0x030712); scene.fog.color.setHex(0x030712);
          ambientLight.intensity = 0.76; starField.material.opacity = 1.0;
          dom.timeBadge.textContent = '🚀 Stazione Lunare';
        } else if (currentBiome === 'candy') {
          cloudGroup.visible = true; rainbowGroup.visible = true;
          scene.background.setHex(0xfbcfe8); scene.fog.color.setHex(0xfce7f3);
          ambientLight.intensity = 0.95; starField.material.opacity = 0;
          dom.timeBadge.textContent = '🍭 Villaggio Dolci';
        } else if (currentBiome === 'atlantis') {
          cloudGroup.visible = false; rainbowGroup.visible = false;
          scene.background.setHex(0x0c4a6e); scene.fog.color.setHex(0x0c4a6e);
          ambientLight.intensity = 0.84; starField.material.opacity = 0;
          dom.timeBadge.textContent = '🔱 Atlantide';
        }
      }

      function expansionUIV13() {
        const worlds = document.querySelector('.world-selector');
        if (!worlds) return;
        const newWorlds = [
          ['crystal', '❄️', 'Cristallo'],
          ['jungle', '🦜', 'Giungla'],
          ['moon', '🚀', 'Luna'],
          ['candy', '🍭', 'Caramelle'],
          ['atlantis', '🔱', 'Atlantide']
        ];
        newWorlds.forEach(([id, ico, label]) => {
          const b = document.createElement('button');
          b.type = 'button';
          b.className = 'world-option';
          b.dataset.biome = id;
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
        });
      }
'''

change("      window.onload = initGame;", v13_js + "\n      window.onload = initGame;")
change("          expansionUIV11();\n          setupEventListeners();", "          expansionUIV11();\n          expansionUIV13();\n          setupEventListeners();")
change("        expansionTerrainV11();\n        rebuildAllChunks();", "        expansionTerrainV11();\n        expansionTerrainV13();\n        rebuildAllChunks();")
change("        expansionSkyV11();\n        expansionFire(dt);", "        expansionSkyV11();\n        expansionSkyV13();\n        expansionFire(dt);")
change("        updateLostDinos(dt, now * 0.001);", "        updateLostDinos(dt, now * 0.001);\n        updateV13Entities(dt, now * 0.001);")
change("spawnLostWorldDinos();", "spawnLostWorldDinos();spawnV13WorldEntities();")

p.write_text(s, encoding='utf-8')

# Bump SW cache to eneacraft-v13
sw = Path('sw.js')
t = sw.read_text(encoding='utf-8')
t, n = re.subn(r"const CACHE_NAME = '[^']+';", "const CACHE_NAME = 'eneacraft-v13';", t, count=1)
if n != 1:
    raise SystemExit('SW cache anchor missing')
sw.write_text(t, encoding='utf-8')

for i, code in enumerate(re.findall(r'<script(?:\s[^>]*)?>([\s\S]*?)</script>', s)):
    if code.strip():
        Path(f'/tmp/eneacraft-v13-{i}.js').write_text(code, encoding='utf-8')
