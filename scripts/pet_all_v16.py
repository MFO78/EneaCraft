from pathlib import Path
import re

p = Path('index.html')
s = p.read_text(encoding='utf-8')
if '// EneaCraft v16:' in s:
    raise SystemExit('v16 pet-all & character variety already installed')

def change(old, new):
    global s
    if s.count(old) != 1:
        raise SystemExit('Anchor mismatch: ' + old[:100])
    s = s.replace(old, new, 1)

# 1. Add 15 new voxel character models to spawnV13Entity
new_models = r'''        } else if (kind === 'arctic_fox' || kind === 'red_fox') {
          const fur = kind === 'arctic_fox' ? 0xf8fafc : 0xea580c;
          const tip = kind === 'arctic_fox' ? 0xbae6fd : 0xfef3c7;
          const furM = new THREE.MeshLambertMaterial({ color: fur });
          const tipM = new THREE.MeshLambertMaterial({ color: tip });
          const body = new THREE.Mesh(new THREE.BoxGeometry(0.38, 0.34, 0.68), furM);
          body.position.set(0, 0.36, 0); g.add(body);
          const head = new THREE.Mesh(new THREE.BoxGeometry(0.34, 0.28, 0.36), furM);
          head.position.set(0, 0.56, 0.4); g.add(head);
          const snout = new THREE.Mesh(new THREE.BoxGeometry(0.18, 0.14, 0.18), tipM);
          snout.position.set(0, 0.5, 0.62); g.add(snout);
          [-0.12, 0.12].forEach(ex => {
            const ear = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.14, 0.08), furM);
            ear.position.set(ex, 0.74, 0.34); g.add(ear);
          });
          const tail = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.2, 0.48), tipM);
          tail.position.set(0, 0.4, -0.52); g.add(tail);
          [[-0.13, -0.22], [0.13, -0.22], [-0.13, 0.22], [0.13, 0.22]].forEach(([lx, lz]) => {
            const leg = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.24, 0.1), furM);
            leg.position.set(lx, 0.12, lz); g.add(leg); parts.push(leg);
          });
          speed = 1.6;
        } else if (kind === 'polar_bear' || kind === 'panda') {
          const isPanda = kind === 'panda';
          const mainM = new THREE.MeshLambertMaterial({ color: 0xf8fafc });
          const darkM = new THREE.MeshLambertMaterial({ color: isPanda ? 0x111827 : 0xe2e8f0 });
          const body = new THREE.Mesh(new THREE.BoxGeometry(0.86, 0.72, 1.18), mainM);
          body.position.set(0, 0.68, 0); g.add(body);
          if (isPanda) {
            const band = new THREE.Mesh(new THREE.BoxGeometry(0.88, 0.74, 0.34), darkM);
            band.position.set(0, 0.68, 0.24); g.add(band);
          }
          const head = new THREE.Mesh(new THREE.BoxGeometry(0.62, 0.56, 0.58), mainM);
          head.position.set(0, 0.92, 0.72); g.add(head);
          [-0.24, 0.24].forEach(ex => {
            const ear = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.16, 0.12), darkM);
            ear.position.set(ex, 1.24, 0.68); g.add(ear);
          });
          [[-0.3, -0.38], [0.3, -0.38], [-0.3, 0.38], [0.3, 0.38]].forEach(([lx, lz]) => {
            const leg = new THREE.Mesh(new THREE.BoxGeometry(0.24, 0.42, 0.24), darkM);
            leg.position.set(lx, 0.21, lz); g.add(leg); parts.push(leg);
          });
          speed = 1.05;
        } else if (kind === 'toucan' || kind === 'owl' || kind === 'pterodactyl') {
          const cBody = kind === 'toucan' ? 0x111827 : (kind === 'owl' ? 0x92400e : 0x7c3aed);
          const cWing = kind === 'toucan' ? 0xf97316 : (kind === 'owl' ? 0xd97706 : 0xa78bfa);
          const bodyM = new THREE.MeshLambertMaterial({ color: cBody });
          const wingM = new THREE.MeshLambertMaterial({ color: cWing });
          const wSpan = kind === 'pterodactyl' ? 1.15 : 0.42;
          const body = new THREE.Mesh(new THREE.BoxGeometry(0.32, 0.28, 0.65), bodyM);
          g.add(body);
          const beak = new THREE.Mesh(new THREE.BoxGeometry(0.14, 0.14, kind === 'owl' ? 0.14 : 0.44), wingM);
          beak.position.set(0, 0.04, 0.48); g.add(beak);
          [-wSpan * 0.65, wSpan * 0.65].forEach(wx => {
            const w = new THREE.Mesh(new THREE.BoxGeometry(wSpan, 0.06, 0.38), wingM);
            w.position.set(wx, 0.06, 0); g.add(w); parts.push(w);
          });
          mode = 'fly';
          speed = kind === 'pterodactyl' ? 3.2 : 2.3;
        } else if (kind === 'alien') {
          const greenM = new THREE.MeshLambertMaterial({ color: 0x4ade80 });
          const eyeM = new THREE.MeshBasicMaterial({ color: 0x0f172a });
          const body = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.56, 0.3), greenM);
          body.position.set(0, 0.56, 0); g.add(body);
          const head = new THREE.Mesh(new THREE.BoxGeometry(0.54, 0.44, 0.42), greenM);
          head.position.set(0, 1.08, 0); g.add(head);
          [-0.14, 0.14].forEach(ex => {
            const eye = new THREE.Mesh(new THREE.BoxGeometry(0.14, 0.16, 0.06), eyeM);
            eye.position.set(ex, 1.1, 0.22); g.add(eye);
            const ant = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.28, 0.06), greenM);
            ant.position.set(ex * 1.1, 1.42, 0); g.add(ant);
          });
          [-0.14, 0.14].forEach(lx => {
            const leg = new THREE.Mesh(new THREE.BoxGeometry(0.14, 0.32, 0.14), greenM);
            leg.position.set(lx, 0.16, 0); g.add(leg); parts.push(leg);
          });
          speed = 1.45;
        } else if (kind === 'astronaut') {
          const suitM = new THREE.MeshLambertMaterial({ color: 0xf8fafc });
          const visorM = new THREE.MeshLambertMaterial({ color: 0xf59e0b });
          const packM = new THREE.MeshLambertMaterial({ color: 0x94a3b8 });
          const body = new THREE.Mesh(new THREE.BoxGeometry(0.52, 0.68, 0.34), suitM);
          body.position.set(0, 0.72, 0); g.add(body);
          const pack = new THREE.Mesh(new THREE.BoxGeometry(0.38, 0.48, 0.2), packM);
          pack.position.set(0, 0.76, -0.24); g.add(pack);
          const helmet = new THREE.Mesh(new THREE.BoxGeometry(0.52, 0.5, 0.5), suitM);
          helmet.position.set(0, 1.32, 0); g.add(helmet);
          const visor = new THREE.Mesh(new THREE.BoxGeometry(0.38, 0.28, 0.08), visorM);
          visor.position.set(0, 1.32, 0.24); g.add(visor);
          [-0.16, 0.16].forEach(lx => {
            const leg = new THREE.Mesh(new THREE.BoxGeometry(0.18, 0.4, 0.2), suitM);
            leg.position.set(lx, 0.2, 0); g.add(leg); parts.push(leg);
          });
          speed = 1.15;
        } else if (kind === 'gingerbread') {
          const doughM = new THREE.MeshLambertMaterial({ color: 0xb45309 });
          const icingM = new THREE.MeshBasicMaterial({ color: 0xffffff });
          const btnM = new THREE.MeshBasicMaterial({ color: 0xef4444 });
          const body = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.62, 0.24), doughM);
          body.position.set(0, 0.62, 0); g.add(body);
          const head = new THREE.Mesh(new THREE.BoxGeometry(0.46, 0.44, 0.26), doughM);
          head.position.set(0, 1.16, 0); g.add(head);
          [0.52, 0.72].forEach(by => {
            const btn = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.1, 0.06), btnM);
            btn.position.set(0, by, 0.14); g.add(btn);
          });
          const smile = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.06, 0.06), icingM);
          smile.position.set(0, 1.08, 0.15); g.add(smile);
          [-0.16, 0.16].forEach(lx => {
            const leg = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.34, 0.2), doughM);
            leg.position.set(lx, 0.17, 0); g.add(leg); parts.push(leg);
          });
          speed = 1.35;
        } else if (kind === 'unicorn') {
          const bodyM = new THREE.MeshLambertMaterial({ color: 0xffffff });
          const maneM = new THREE.MeshLambertMaterial({ color: 0xf472b6 });
          const hornM = new THREE.MeshBasicMaterial({ color: 0xfacc15 });
          const body = new THREE.Mesh(new THREE.BoxGeometry(0.58, 0.56, 1.08), bodyM);
          body.position.set(0, 0.76, 0); g.add(body);
          const neck = new THREE.Mesh(new THREE.BoxGeometry(0.28, 0.54, 0.28), bodyM);
          neck.position.set(0, 1.12, 0.44); g.add(neck);
          const head = new THREE.Mesh(new THREE.BoxGeometry(0.32, 0.3, 0.5), bodyM);
          head.position.set(0, 1.38, 0.6); g.add(head);
          const horn = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.36, 0.08), hornM);
          horn.position.set(0, 1.66, 0.68); horn.rotation.x = 0.25; g.add(horn);
          const mane = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.56, 0.18), maneM);
          mane.position.set(0, 1.18, 0.28); g.add(mane);
          [[-0.2, -0.36], [0.2, -0.36], [-0.2, 0.36], [0.2, 0.36]].forEach(([lx, lz]) => {
            const leg = new THREE.Mesh(new THREE.BoxGeometry(0.14, 0.52, 0.14), bodyM);
            leg.position.set(lx, 0.26, lz); g.add(leg); parts.push(leg);
          });
          speed = 1.6;
        } else if (kind === 'turtle' || kind === 'octopus') {
          if (kind === 'turtle') {
            const shellM = new THREE.MeshLambertMaterial({ color: 0x15803d });
            const skinM = new THREE.MeshLambertMaterial({ color: 0x86efac });
            const shell = new THREE.Mesh(new THREE.BoxGeometry(0.95, 0.36, 1.15), shellM);
            g.add(shell);
            const head = new THREE.Mesh(new THREE.BoxGeometry(0.34, 0.28, 0.42), skinM);
            head.position.set(0, 0, 0.72); g.add(head);
            [-0.65, 0.65].forEach(fx => {
              const flip = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.1, 0.36), skinM);
              flip.position.set(fx, -0.05, 0.25); g.add(flip); parts.push(flip);
            });
          } else {
            const octM = new THREE.MeshLambertMaterial({ color: 0x9333ea });
            const head = new THREE.Mesh(new THREE.BoxGeometry(0.76, 0.72, 0.76), octM);
            head.position.set(0, 0.35, 0); g.add(head);
            for (let t = 0; t < 4; t++) {
              const ang = (t / 4) * Math.PI * 2;
              const tent = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.78, 0.16), octM);
              tent.position.set(Math.cos(ang) * 0.28, -0.35, Math.sin(ang) * 0.28);
              g.add(tent); parts.push(tent);
            }
          }
          mode = 'orbit';
          speed = 0.18 + Math.random() * 0.1;
        } else if (kind === 'crystal_golem') {
          const rockM = new THREE.MeshLambertMaterial({ color: 0x475569 });
          const gemM = new THREE.MeshBasicMaterial({ color: 0x22d3ee });
          const body = new THREE.Mesh(new THREE.BoxGeometry(0.72, 0.78, 0.56), rockM);
          body.position.set(0, 0.78, 0); g.add(body);
          const crystal = new THREE.Mesh(new THREE.BoxGeometry(0.32, 0.42, 0.32), gemM);
          crystal.position.set(0, 1.38, 0); g.add(crystal);
          [-0.48, 0.48].forEach(ax => {
            const arm = new THREE.Mesh(new THREE.BoxGeometry(0.24, 0.68, 0.24), rockM);
            arm.position.set(ax, 0.76, 0); g.add(arm); parts.push(arm);
          });
          [-0.22, 0.22].forEach(lx => {
            const leg = new THREE.Mesh(new THREE.BoxGeometry(0.24, 0.4, 0.24), rockM);
            leg.position.set(lx, 0.2, 0); g.add(leg); parts.push(leg);
          });
          speed = 0.9;
        } else if (kind === 'camel') {
          const sandM = new THREE.MeshLambertMaterial({ color: 0xd97706 });
          const body = new THREE.Mesh(new THREE.BoxGeometry(0.68, 0.64, 1.35), sandM);
          body.position.set(0, 1.0, 0); g.add(body);
          const hump = new THREE.Mesh(new THREE.BoxGeometry(0.46, 0.36, 0.54), sandM);
          hump.position.set(0, 1.46, -0.05); g.add(hump);
          const neck = new THREE.Mesh(new THREE.BoxGeometry(0.26, 0.74, 0.26), sandM);
          neck.position.set(0, 1.42, 0.68); g.add(neck);
          const head = new THREE.Mesh(new THREE.BoxGeometry(0.32, 0.28, 0.48), sandM);
          head.position.set(0, 1.76, 0.86); g.add(head);
          [[-0.24, -0.46], [0.24, -0.46], [-0.24, 0.46], [0.24, 0.46]].forEach(([lx, lz]) => {
            const leg = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.72, 0.16), sandM);
            leg.position.set(lx, 0.36, lz); g.add(leg); parts.push(leg);
          });
          speed = 1.05;
        } else if (kind === 'shark' || kind === 'manta') {'''

change("        } else if (kind === 'shark' || kind === 'manta') {", new_models)

# 2. Spawn the richer cast of biome-matched characters across ALL worlds
old_spawn_end = """        } else if (currentBiome === 'volcano' || currentBiome === 'lava') {
          for (let i = 0; i < 6; i++) {
            spawnV13Entity('firewisp', 10 + i * 5, 11 + (i % 3) * 2, 12 + (i % 2) * 16);
          }
        }
      }"""

new_spawn_end = """        } else if (currentBiome === 'volcano' || currentBiome === 'lava') {
          for (let i = 0; i < 6; i++) {
            spawnV13Entity('firewisp', 10 + i * 5, 11 + (i % 3) * 2, 12 + (i % 2) * 16);
          }
        } else if (currentBiome === 'underwater') {
          for (let i = 0; i < 3; i++) spawnV13Entity('turtle', cx + 10, 9 + i * 2, cz);
          for (let i = 0; i < 3; i++) spawnV13Entity('octopus', cx - 10, 7 + i * 2, cz);
        } else if (currentBiome === 'lostworld') {
          for (let i = 0; i < 5; i++) spawnV13Entity('pterodactyl', 18 + i * 11, 21 + (i % 2) * 3, 20 + i * 9);
        } else if (currentBiome === 'desert') {
          for (let i = 0; i < 3; i++) {
            const x0 = 12 + i * 11, z0 = 15 + (i % 2) * 14;
            spawnV13Entity('camel', x0, findSurfaceY(x0, z0), z0);
          }
        } else if (currentBiome === 'snow') {
          for (let i = 0; i < 3; i++) {
            const x0 = 11 + i * 10, z0 = 14 + (i % 2) * 12;
            spawnV13Entity('arctic_fox', x0, findSurfaceY(x0, z0), z0);
          }
          spawnV13Entity('polar_bear', cx + 8, findSurfaceY(cx + 8, cz + 8), cz + 8);
        } else if (currentBiome === 'sky' || currentBiome === 'noir') {
          for (let i = 0; i < 4; i++) spawnV13Entity('owl', 12 + i * 8, 15 + (i % 2) * 3, 14 + i * 7);
        } else if (currentBiome === 'hills' || currentBiome === 'flat' || currentBiome === 'island') {
          for (let i = 0; i < 3; i++) {
            const x0 = 12 + i * 10, z0 = 16 + (i % 2) * 12;
            spawnV13Entity('red_fox', x0, findSurfaceY(x0, z0), z0);
          }
        }

        // Extra variety inside existing v13 worlds
        if (currentBiome === 'crystal') {
          spawnV13Entity('arctic_fox', cx - 10, findSurfaceY(cx - 10, cz + 8), cz + 8);
          spawnV13Entity('polar_bear', cx - 12, findSurfaceY(cx - 12, cz - 10), cz - 10);
        } else if (currentBiome === 'jungle') {
          spawnV13Entity('panda', cx - 8, findSurfaceY(cx - 8, cz + 10), cz + 10);
          spawnV13Entity('panda', cx + 10, findSurfaceY(cx + 10, cz - 8), cz - 8);
          for (let i = 0; i < 4; i++) spawnV13Entity('toucan', 14 + i * 10, 18 + (i % 2) * 3, 18 + i * 8);
        } else if (currentBiome === 'spacestation' || currentBiome === 'moon' || currentBiome === 'mars') {
          for (let i = 0; i < 3; i++) {
            const ax = 15 + i * 8, az = 16 + (i % 2) * 10;
            spawnV13Entity('alien', ax, findSurfaceY(ax, az), az);
          }
          spawnV13Entity('astronaut', cx + 4, findSurfaceY(cx + 4, cz + 6), cz + 6);
        } else if (currentBiome === 'candy') {
          for (let i = 0; i < 3; i++) {
            const gx = 14 + i * 9, gz = 26 + (i % 2) * 6;
            spawnV13Entity('gingerbread', gx, findSurfaceY(gx, gz), gz);
          }
          spawnV13Entity('unicorn', cx + 9, findSurfaceY(cx + 9, cz + 5), cz + 5);
          spawnV13Entity('unicorn', cx - 9, findSurfaceY(cx - 9, cz - 5), cz - 5);
        } else if (currentBiome === 'atlantis') {
          for (let i = 0; i < 3; i++) spawnV13Entity('turtle', cx + 22, 10 + i * 3, cz);
          for (let i = 0; i < 2; i++) spawnV13Entity('octopus', cx - 22, 9 + i * 4, cz);
        }
      }"""

change(old_spawn_end, new_spawn_end)

# Ensure spawnV13WorldEntities runs for ALL biomes on world generation
change(
    "        if (['moon', 'mars', 'cave', 'volcano', 'lava'].includes(currentBiome)) spawnV13WorldEntities();",
    "        if (!['crystal', 'jungle', 'spacestation', 'candy', 'atlantis'].includes(currentBiome)) spawnV13WorldEntities();"
)

# 3. Universal petting for ALL characters (dinos, v13Entities, swimFish)
pet_v16_js = r'''
      // EneaCraft v16: Universal petting for EVERY character in every world
      const V16_PET_MESSAGES = {
        brachio: '🦕 Il Brachiosauro abbassa il lungo collo per farsi accarezzare! ❤️',
        trex: '🦖 Il T-Rex fa le fusa come un cucciolone gigante! ✨',
        tricera: '🦕 Il Triceratopo strofina contento il suo collare! 💚',
        stego: '🦕 Lo Stegosauro agita felice le sue placche dorsali! 🌟',
        penguin: '🐧 Il Pinguino batte le ali super felice! ❄️',
        yeti: '❄️ Il grande Yeti sorride e ti saluta con la zampa! 💙',
        arctic_fox: '🦊 La Volpe Artica scodinzola nella neve! ✨',
        red_fox: '🦊 La Volpe Rossa fa un piccolo salto di gioia! 🧡',
        polar_bear: '🐻‍❄️ L\'Orso Polare si lascia fare le coccole! ❄️',
        panda: '🐼 Il Panda rotola felice tra le foglie! 🎋',
        parrot: '🦜 Il Pappagallo cinguetta una melodia allegra! 🎶',
        toucan: '🦜 Il Tucano apre le ali colorate tutto fiero! 🌈',
        monkey: '🐒 La Scimmietta fa una piroetta contenta! 🍌',
        rover: '🤖 Il Rover lunare lampeggia felice: bip-bop! 🚀',
        drone: '🛸 Il Drone spaziale fa un giro su se stesso! ✨',
        alien: '👽 Il piccolo Alieno muove le antenne contento! 💚',
        astronaut: '👩‍🚀 L\'Astronauta ti fa il saluto spaziale! 🌟',
        gummy: '🧸 L\'Orsetto Gommoso rimbalza dolce e felice! 🍭',
        gingerbread: '🍪 L\'Omino di Pan di Zenzero profuma di cannella e sorride! ✨',
        unicorn: '🦄 L\'Unicorno di Zucchero sparge stelline magiche! 💖',
        shark: '🦈 Lo Squalo fa un giro elegante attorno a te! 🌊',
        manta: '🌊 La Manta gigante plana dolce vicino alla cupola! 💙',
        turtle: '🐢 La Tartaruga Marina nuota felice e ti saluta! 🌊',
        octopus: '🐙 Il Polpo ti fa ciao con tutti i tentacoli! 💜',
        bat: '🦇 Il Pipistrello squittisce allegro nella grotta! ✨',
        crystal_golem: '💎 Il Golem di Cristallo brilla ancora più forte! ⛏️',
        firewisp: '🔥 L\'Elementale di Fuoco scintilla caldo e amichevole! ✨',
        pterodactyl: '🦅 Lo Pterodattilo plana gioioso sopra la valle! 🌿',
        camel: '🐪 Il Cammello del deserto annuisce contento! ☀️',
        owl: '🦉 Il Gufo sbatte gli occhi saggio e affettuoso! 🌙',
        fish: '🐠 Il Pesciolino fa tante bollicine felici! 🫧'
      };

      function tryPetExtraCharacter() {
        if (!camera) return false;
        const look = new THREE.Vector3();
        camera.getWorldDirection(look);
        let best = null;
        let bestScore = Infinity;

        const consider = (list, defaultKind, extraReach) => {
          if (!list) return;
          for (let i = 0; i < list.length; i++) {
            const c = list[i];
            const scale = c.scale || 1;
            const cx = c.x, cy = c.y + 0.7 * scale, cz = c.z;
            const dx = cx - player.x, dy = cy - (player.y + 1.4), dz = cz - player.z;
            const dist = Math.hypot(dx, dy, dz);
            const maxDist = (extraReach || 5.8) + scale * 1.6;
            if (dist > maxDist || dist < 0.1) continue;
            const dot = (dx * look.x + dy * look.y + dz * look.z) / dist;
            if (dot < 0.68) continue;
            const score = dist * (1.25 - dot);
            if (score < bestScore) {
              bestScore = score;
              best = { obj: c, kind: c.kind || defaultKind, cx, cy, cz };
            }
          }
        };

        consider(v13Entities, 'penguin', 6.0);
        consider(lostDinos, 'brachio', 7.5);
        consider(swimFish, 'fish', 5.5);

        if (!best) return false;
        best.obj.happyTimer = 1.0;
        spawnCuddleBurst(best.cx, best.cy + 0.4, best.cz);
        if (typeof SoundFX !== 'undefined' && SoundFX.pet) SoundFX.pet('puppy');
        showToast(V16_PET_MESSAGES[best.kind] || '❤️ Hai accarezzato un nuovo amico! ✨');
        return true;
      }

      // Hook E / F key and right-click / pet button to pet extra characters seamlessly
      window.addEventListener('keydown', (ev) => {
        if ((ev.code === 'KeyE' || ev.code === 'KeyF' || ev.code === 'KeyP') && typeof gameRunning !== 'undefined' && gameRunning) {
          tryPetExtraCharacter();
        }
      });
      window.addEventListener('mousedown', (ev) => {
        if (ev.button === 0 && typeof gameRunning !== 'undefined' && gameRunning) {
          tryPetExtraCharacter();
        }
      });
'''

change("      window.onload = initGame;", pet_v16_js + "\n      window.onload = initGame;")

# Add happy bounce animation to v13Entities, lostDinos, and swimFish when petted
change(
    "          e.group.position.set(e.x, e.y, e.z);",
    """          let hop = 0;
          if (e.happyTimer > 0) {
            e.happyTimer = Math.max(0, e.happyTimer - dt);
            hop = Math.sin(e.happyTimer * Math.PI * 3) * 0.45;
          }
          e.group.position.set(e.x, e.y + Math.max(0, hop), e.z);"""
)

change(
    "          d.group.position.set(d.x, d.y, d.z);",
    """          let dHop = 0;
          if (d.happyTimer > 0) {
            d.happyTimer = Math.max(0, d.happyTimer - dt);
            dHop = Math.sin(d.happyTimer * Math.PI * 3) * 0.4;
          }
          d.group.position.set(d.x, d.y + Math.max(0, dHop), d.z);"""
)

# Also tag dino kind in createVoxelDino so each dinosaur species has its own pet message
change(
    "          group: g, legs, tail, x, y, z, scale,",
    "          kind, group: g, legs, tail, x, y, z, scale,"
)

p.write_text(s, encoding='utf-8')

# Bump SW cache to eneacraft-v16
sw = Path('sw.js')
t = sw.read_text(encoding='utf-8')
t, n = re.subn(r"const CACHE_NAME = '[^']+';", "const CACHE_NAME = 'eneacraft-v16';", t, count=1)
if n != 1:
    raise SystemExit('SW cache anchor missing')
sw.write_text(t, encoding='utf-8')

for i, code in enumerate(re.findall(r'<script(?:\s[^>]*)?>([\s\S]*?)</script>', s)):
    if code.strip():
        Path(f'/tmp/eneacraft-v16-{i}.js').write_text(code, encoding='utf-8')
