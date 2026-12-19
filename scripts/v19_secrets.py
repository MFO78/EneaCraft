from pathlib import Path
import re

p = Path('index.html')
s = p.read_text(encoding='utf-8')
if '// EneaCraft v19: Secrets' in s:
    raise SystemExit('v19 secrets already installed')

def change(old, new):
    global s
    if s.count(old) != 1:
        raise SystemExit('Anchor mismatch: ' + old[:100])
    s = s.replace(old, new, 1)

v19_js = r'''
      // EneaCraft v19: Secrets in Every Environment (32 Secrets across 16 Biomes)
      const V19_SECRETS_KEY = 'eneacraft_secrets_v19';
      const V19_BIOME_LABELS = {
        hills: '🌳 Valle Avventura',
        islands: '🏝️ Isole del Tesoro',
        flat: '🏰 Prato Creativo',
        moon: '🌕 Luna',
        alien: '👽 Pianeta Alieno',
        saturn: '🪐 Saturno',
        mars: '🔴 Marte',
        underwater: '🐠 Mondo Marino',
        cave: '⛏️ Grotte Profonde',
        noir: '🎬 Mondo Noir',
        lostworld: '🦖 Mondo Perduto',
        crystal: '❄️ Città di Cristallo',
        jungle: '🦜 Giungla Sospesa',
        spacestation: '🚀 Stazione Spaziale',
        candy: '🍭 Villaggio Dolci',
        atlantis: '🔱 Atlantide'
      };

      const V19_SECRETS_CATALOG = {
        hills: [
          { id: 'hills_crown', icon: '👑', name: 'Corona della Valle', hint: 'Esplora la collina a Nord-Est vicino agli alberi.', lore: 'Apparteneva al primo esploratore della Valle Avventura.', rx: 0.72, rz: 0.28, color: 0xfacc15 },
          { id: 'hills_acorn', icon: '🌰', name: 'Ghianda Dorata', hint: 'Cerca verso Sud-Ovest tra i fiori del prato.', lore: 'Si dice che piantandola nasca un albero alto fino alle nuvole.', rx: 0.25, rz: 0.76, color: 0xf59e0b }
        ],
        islands: [
          { id: 'islands_chest', icon: '🏴‍☠️', name: 'Forziere del Pirata Gentile', hint: 'Nuota o vola verso la spiaggia a Est.', lore: 'Pieno di monete di cioccolato e mappe stellate.', rx: 0.78, rz: 0.52, color: 0xfbbf24 },
          { id: 'islands_pearl', icon: '🦪', name: 'Perla della Laguna', hint: 'Cerca lungo la riva a Nord-Ovest.', lore: 'Brilla come un piccolo faro quando cala il tramonto.', rx: 0.24, rz: 0.26, color: 0x38bdf8 }
        ],
        flat: [
          { id: 'flat_blueprint', icon: '📐', name: 'Progetto del Grande Castello', hint: 'Avventurati verso il bordo Nord-Est del prato.', lore: 'Contiene gli schizzi segreti del costruttore capo.', rx: 0.76, rz: 0.24, color: 0x60a5fa },
          { id: 'flat_trophy', icon: '🏆', name: 'Coppa dell Architetto', hint: 'Controlla il quadrante Sud-Ovest del prato.', lore: 'Premio speciale per chi costruisce con fantasia.', rx: 0.24, rz: 0.76, color: 0xfacc15 }
        ],
        moon: [
          { id: 'moon_flag', icon: '🚩', name: 'Bandiera Lunare Perduta', hint: 'Esplora i crateri verso Nord-Ovest.', lore: 'Lasciata da una missione spaziale segreta.', rx: 0.26, rz: 0.28, color: 0xe2e8f0 },
          { id: 'moon_cheese', icon: '🧀', name: 'Cristallo di Formaggio Lunare', hint: 'Cerca vicino ai crateri a Sud-Est.', lore: 'Forse la Luna non è di formaggio, ma questo blocco brilla davvero!', rx: 0.74, rz: 0.74, color: 0xfde047 }
        ],
        alien: [
          { id: 'alien_orb', icon: '🔮', name: 'Sfera Telepatica', hint: 'Cerca tra le formazioni viola a Nord-Est.', lore: 'Sussurra melodie spaziali a chi si avvicina.', rx: 0.74, rz: 0.26, color: 0xc084fc },
          { id: 'alien_seed', icon: '🌱', name: 'Seme Bioluminescente', hint: 'Esplora il settore Sud-Ovest del pianeta.', lore: 'Illumina la notte aliena con una luce verde smeraldo.', rx: 0.26, rz: 0.72, color: 0x34d399 }
        ],
        saturn: [
          { id: 'saturn_ring', icon: '💍', name: 'Frammento degli Anelli', hint: 'Cerca nella zona Nord-Ovest di Saturno.', lore: 'Ghiaccio cosmico puro staccato dagli anelli principali.', rx: 0.28, rz: 0.26, color: 0x38bdf8 },
          { id: 'saturn_compass', icon: '🧭', name: 'Bussola Orbitale', hint: 'Esplora il lato Sud-Est del terreno.', lore: 'Punta sempre verso la stella più luminosa della galassia.', rx: 0.74, rz: 0.72, color: 0xfbbf24 }
        ],
        mars: [
          { id: 'mars_capsule', icon: '🛰️', name: 'Capsula del Rover Antico', hint: 'Cerca tra le rocce rosse a Nord-Est.', lore: 'Conserva ancora le prime foto del cielo di Marte.', rx: 0.72, rz: 0.28, color: 0xf97316 },
          { id: 'mars_ice', icon: '🧊', name: 'Ghiaccio Marziano Nascosto', hint: 'Esplora le dune rosse a Sud-Ovest.', lore: 'Una rara riserva di acqua cristallina sotto la polvere rossa.', rx: 0.26, rz: 0.74, color: 0x7dd3fc }
        ],
        underwater: [
          { id: 'underwater_trident', icon: '🔱', name: 'Mini Tridente Sommerso', hint: 'Nuota sul fondale verso Nord-Est tra le alghe.', lore: 'Un cimelio luccicante protetto dai pesciolini.', rx: 0.72, rz: 0.28, color: 0x22d3ee },
          { id: 'underwater_shell', icon: '🐚', name: 'Conchiglia Musicale', hint: 'Cerca sul fondale sabbioso a Sud-Ovest.', lore: 'Racchiude il canto dolce delle correnti oceaniche.', rx: 0.28, rz: 0.72, color: 0xf472b6 }
        ],
        cave: [
          { id: 'cave_diamond', icon: '💎', name: 'Cuore di Diamante', hint: 'Scava o esplora i cunicoli verso Nord-Est.', lore: 'Un cristallo antichissimo nato nel cuore della montagna.', rx: 0.70, rz: 0.30, color: 0x38bdf8, carve: true },
          { id: 'cave_lantern', icon: '🏮', name: 'Lanterna del Minatore', hint: 'Cerca una nicchia luminosa verso Sud-Ovest.', lore: 'Non si spegne mai, nemmeno nelle grotte più buie.', rx: 0.30, rz: 0.70, color: 0xf59e0b, carve: true }
        ],
        noir: [
          { id: 'noir_hat', icon: '🎩', name: 'Cappello del Detective', hint: 'Controlla i vicoli a Nord-Est tra i palazzi.', lore: 'Indizio numero uno di un mistero in bianco e nero.', rx: 0.74, rz: 0.26, color: 0xe4e4e7 },
          { id: 'noir_reel', icon: '🎞️', name: 'Pellicola Segreta', hint: 'Cerca vicino ai lampioni a Sud-Ovest.', lore: 'Contiene il finale perduto di un film classico.', rx: 0.26, rz: 0.74, color: 0xfacc15 }
        ],
        lostworld: [
          { id: 'lostworld_egg', icon: '🥚', name: 'Uovo di Dinosauro Dorato', hint: 'Esplora la caverna preistorica verso Nord-Est.', lore: 'Caldo al tatto e pronto a schiudersi tra mille anni.', rx: 0.72, rz: 0.28, color: 0xfbbf24 },
          { id: 'lostworld_amber', icon: '🟠', name: 'Ambra Millenaria', hint: 'Cerca nella zona Sud-Ovest del Mondo Perduto.', lore: 'Custodisce una minuscola foglia preistorica intatta.', rx: 0.28, rz: 0.72, color: 0xf97316 }
        ],
        crystal: [
          { id: 'crystal_prism', icon: '🔷', name: 'Prisma dell Aurora', hint: 'Cerca fuori dalle mura del castello verso Nord-Est.', lore: 'Scompone la luce dell aurora in sette colori magici.', rx: 0.76, rz: 0.26, color: 0x22d3ee },
          { id: 'crystal_snowflake', icon: '❄️', name: 'Fiocco Eterno', hint: 'Esplora le guglie di ghiaccio a Sud-Ovest.', lore: 'Non si scioglie mai, nemmeno sotto il sole estivo.', rx: 0.24, rz: 0.74, color: 0xa855f7 }
        ],
        jungle: [
          { id: 'jungle_idol', icon: '🗿', name: 'Idolo della Giungla', hint: 'Cerca vicino agli alberi giganti a Nord-Est.', lore: 'Scolpito nel legno dorato dagli antichi custodi della foresta.', rx: 0.74, rz: 0.26, color: 0xfacc15 },
          { id: 'jungle_orchid', icon: '🌺', name: 'Orchidea Sospesa', hint: 'Esplora la riva del fiume verso Sud-Ovest.', lore: 'Fiorisce solo una volta ogni cento arcobaleni.', rx: 0.26, rz: 0.74, color: 0xf472b6 }
        ],
        spacestation: [
          { id: 'space_core', icon: '⚡', name: 'Nucleo Quantistico', hint: 'Cerca dietro il razzo verso Nord-Est.', lore: 'Fornisce energia pulita a tutta la stazione spaziale.', rx: 0.76, rz: 0.28, color: 0x38bdf8 },
          { id: 'space_log', icon: '📟', name: 'Diario di Bordo Segreto', hint: 'Esplora il cratere a Sud-Ovest della cupola.', lore: 'Contiene le coordinate di una galassia inesplorata.', rx: 0.24, rz: 0.74, color: 0x4ade80 }
        ],
        candy: [
          { id: 'candy_ticket', icon: '🎫', name: 'Biglietto d Oro', hint: 'Cerca tra i lecca-lecca giganti a Nord-Est.', lore: 'Dà accesso illimitato alla fabbrica dei dolci!', rx: 0.74, rz: 0.26, color: 0xfacc15 },
          { id: 'candy_star', icon: '🍬', name: 'Caramella Stellare', hint: 'Esplora la zona Sud-Ovest vicino al fiume dolce.', lore: 'Ha il sapore di fragola, vaniglia e polvere di stelle.', rx: 0.26, rz: 0.74, color: 0xf472b6 }
        ],
        atlantis: [
          { id: 'atlantis_key', icon: '🗝️', name: 'Chiave di Atlantide', hint: 'Cerca vicino al bordo interno della cupola a Nord-Est.', lore: 'Apre gli archivi sommersi della città perduta.', rx: 0.64, rz: 0.36, color: 0x38bdf8, dome: true },
          { id: 'atlantis_crown', icon: '👑', name: 'Diadema degli Abissi', hint: 'Esplora il lato Sud-Ovest dentro la cupola di vetro.', lore: 'Intrecciato con oro marino e cristalli luminosi.', rx: 0.36, rz: 0.64, color: 0xfbbf24, dome: true }
        ]
      };

      let v19ActiveSecrets = [];

      function getAllSecretsListV19() {
        const list = [];
        Object.keys(V19_SECRETS_CATALOG).forEach((b) => {
          V19_SECRETS_CATALOG[b].forEach((item) => list.push({ biome: b, ...item }));
        });
        return list;
      }

      function loadSecretsV19() {
        try { return JSON.parse(localStorage.getItem(V19_SECRETS_KEY) || '{}'); }
        catch { return {}; }
      }

      function saveSecretsV19(data) {
        try { localStorage.setItem(V19_SECRETS_KEY, JSON.stringify(data)); } catch {}
      }

      function clearSecretsV19() {
        v19ActiveSecrets.forEach((sObj) => {
          if (sObj.group && typeof scene !== 'undefined' && scene) scene.remove(sObj.group);
        });
        v19ActiveSecrets = [];
      }

      function buildSecretMeshV19(colorHex, found) {
        const g = new THREE.Group();
        const pedMat = new THREE.MeshLambertMaterial({ color: found ? 0x34d399 : 0xfbbf24 });
        const gemMat = new THREE.MeshBasicMaterial({ color: found ? 0x6ee7b7 : colorHex });
        const haloMat = new THREE.MeshBasicMaterial({ color: found ? 0x34d399 : colorHex, transparent: true, opacity: found ? 0.25 : 0.45, wireframe: true });

        const base = new THREE.Mesh(new THREE.BoxGeometry(0.62, 0.26, 0.62), pedMat);
        base.position.set(0, 0.13, 0);
        g.add(base);

        const core = new THREE.Mesh(new THREE.OctahedronGeometry(0.32, 0), gemMat);
        core.position.set(0, 0.72, 0);
        g.add(core);

        const halo = new THREE.Mesh(new THREE.OctahedronGeometry(0.52, 0), haloMat);
        halo.position.set(0, 0.72, 0);
        g.add(halo);

        return { group: g, core, halo };
      }

      function spawnSecretsForCurrentBiomeV19() {
        clearSecretsV19();
        if (typeof scene === 'undefined' || !scene || typeof WORLD_X === 'undefined') return;
        const defs = V19_SECRETS_CATALOG[currentBiome] || [
          { id: currentBiome + '_relic', icon: '🗝️', name: 'Reliquia Nascosta', hint: 'Esplora gli angoli del mondo.', lore: 'Un tesoro misterioso di questo ambiente.', rx: 0.72, rz: 0.28, color: 0xfacc15 }
        ];
        const saved = loadSecretsV19();
        let carvedAny = false;

        defs.forEach((def, idx) => {
          let sx = Math.max(4, Math.min(WORLD_X - 5, Math.floor(WORLD_X * def.rx)));
          let sz = Math.max(4, Math.min(WORLD_Z - 5, Math.floor(WORLD_Z * def.rz)));
          let sy = 8;

          if (def.dome && currentBiome === 'atlantis') {
            sy = 6.2;
          } else if (currentBiome === 'lostworld' && typeof findCavernFloorY === 'function') {
            sy = findCavernFloorY(sx, sz);
          } else if (def.carve && currentBiome === 'cave') {
            sy = 7;
            for (let dx = -1; dx <= 1; dx++) {
              for (let dz = -1; dz <= 1; dz++) {
                setBlockRaw(sx + dx, sy - 1, sz + dz, BLOCK.MARBLE);
                for (let dy = 0; dy <= 2; dy++) {
                  setBlockRaw(sx + dx, sy + dy, sz + dz, BLOCK.AIR);
                }
              }
            }
            setBlockRaw(sx, sy + 2, sz, BLOCK.LAMP);
            carvedAny = true;
          } else if (typeof findSurfaceY === 'function') {
            sy = findSurfaceY(sx, sz);
            if (currentBiome === 'underwater') sy = Math.max(5, Math.min(9, sy));
          }

          const found = Boolean(saved[def.id]);
          const built = buildSecretMeshV19(def.color || 0xfacc15, found);
          built.group.position.set(sx + 0.5, sy + 0.15, sz + 0.5);
          scene.add(built.group);
          v19ActiveSecrets.push({
            ...def,
            biome: currentBiome,
            x: sx + 0.5,
            y: sy + 0.15,
            z: sz + 0.5,
            found,
            phase: idx * 1.7,
            group: built.group,
            core: built.core,
            halo: built.halo
          });
        });

        if (carvedAny && typeof rebuildAllChunks === 'function') {
          rebuildAllChunks();
        }
        updateSecretsBadgeV19();
      }

      function discoverSecretV19(sec) {
        if (!sec || sec.found) return false;
        sec.found = true;
        const data = loadSecretsV19();
        data[sec.id] = { foundAt: Date.now(), biome: sec.biome, name: sec.name };
        saveSecretsV19(data);
        if (sec.core && sec.core.material) sec.core.material.color.setHex(0x6ee7b7);
        if (sec.halo && sec.halo.material) {
          sec.halo.material.color.setHex(0x34d399);
          sec.halo.material.opacity = 0.25;
        }
        if (typeof spawnCuddleBurst === 'function') spawnCuddleBurst(sec.x, sec.y + 0.8, sec.z);
        if (typeof SoundFX !== 'undefined' && SoundFX && typeof SoundFX.pet === 'function') SoundFX.pet('puppy');
        const biomeFound = v19ActiveSecrets.filter((x) => x.found).length;
        updateSecretsBadgeV19();
        if (typeof showToast === 'function') {
          showToast('🗝️ Segreto scoperto! ' + sec.icon + ' ' + sec.name + ' (' + biomeFound + '/' + v19ActiveSecrets.length + ' in questo mondo)');
        }
        return true;
      }

      function updateSecretsV19(dt, tSec) {
        if (!v19ActiveSecrets.length) return;
        for (let i = 0; i < v19ActiveSecrets.length; i++) {
          const sec = v19ActiveSecrets[i];
          if (sec.core) {
            sec.core.rotation.y = tSec * 1.8 + sec.phase;
            sec.core.position.y = 0.72 + Math.sin(tSec * 2.6 + sec.phase) * 0.14;
          }
          if (sec.halo) {
            sec.halo.rotation.y = -tSec * 1.1 + sec.phase;
            sec.halo.rotation.x = Math.sin(tSec * 0.9 + sec.phase) * 0.4;
          }
          if (!sec.found && typeof player !== 'undefined' && player) {
            const d = Math.hypot(player.x - sec.x, (player.y - sec.y) * 0.7, player.z - sec.z);
            if (d < 2.6) {
              discoverSecretV19(sec);
            }
          }
        }
      }

      function getNearestSecretHintV19() {
        const remaining = v19ActiveSecrets.filter((x) => !x.found);
        if (!remaining.length) return '✨ Hai trovato tutti i segreti di questo ambiente!';
        if (typeof player === 'undefined' || !player) return '🧭 Esplora il mondo per trovare i segreti!';
        let best = remaining[0];
        let bestD = Infinity;
        remaining.forEach((sObj) => {
          const d = Math.hypot(sObj.x - player.x, sObj.z - player.z);
          if (d < bestD) { bestD = d; best = sObj; }
        });
        const dx = best.x - player.x;
        const dz = best.z - player.z;
        const ns = Math.abs(dz) > 3 ? (dz < 0 ? 'Nord' : 'Sud') : '';
        const ew = Math.abs(dx) > 3 ? (dx > 0 ? 'Est' : 'Ovest') : '';
        const dir = [ns, ew].filter(Boolean).join('-') || 'qui vicino';
        return '🧭 Segreto più vicino: ~' + Math.max(1, Math.round(bestD)) + ' blocchi verso ' + dir;
      }

      function updateSecretsBadgeV19() {
        const btn = document.getElementById('v19-btn-secrets');
        if (!btn) return;
        const total = getAllSecretsListV19().length;
        const found = Object.keys(loadSecretsV19()).length;
        const sp = btn.querySelector('span');
        if (sp) sp.textContent = found + '/' + total;
      }

      function openSecretsModalV19() {
        let modal = document.getElementById('v19-secrets-modal');
        if (!modal) {
          modal = document.createElement('div');
          modal.id = 'v19-secrets-modal';
          modal.setAttribute('role', 'dialog');
          modal.setAttribute('aria-modal', 'true');
          modal.setAttribute('aria-label', 'Diario dei Segreti');
          document.body.appendChild(modal);
        }
        const saved = loadSecretsV19();
        const all = getAllSecretsListV19();
        const foundCount = Object.keys(saved).length;
        const compassText = getNearestSecretHintV19();

        const currentLabel = V19_BIOME_LABELS[currentBiome] || currentBiome;
        const biomeOrder = [currentBiome, ...Object.keys(V19_SECRETS_CATALOG).filter((b) => b !== currentBiome)];
        const sections = biomeOrder.map((b) => {
          const defs = V19_SECRETS_CATALOG[b];
          if (!defs) return '';
          const cards = defs.map((d) => {
            const isFound = Boolean(saved[d.id]);
            const cls = isFound ? 'v18-card found' : 'v18-card locked';
            const title = isFound ? (d.icon + ' ' + d.name) : '🔒 Segreto nascosto';
            const sub = isFound ? d.lore : ('Indizio: ' + d.hint);
            return `<div class="${cls}"><div><strong>${title}</strong></div><small>${sub}</small></div>`;
          }).join('');
          const tag = b === currentBiome ? ' (Ambiente attuale)' : '';
          return `<div class="v19-biome-group"><h3>${V19_BIOME_LABELS[b] || b}${tag}</h3><div class="v18-grid">${cards}</div></div>`;
        }).join('');

        modal.innerHTML = `
          <div class="v18-modal-box">
            <div class="v18-modal-head">
              <h2>🗝️ Diario dei Segreti (${foundCount}/${all.length})</h2>
              <button type="button" id="v19-secrets-close" aria-label="Chiudi diario dei segreti">✕</button>
            </div>
            <div class="v19-compass">${currentLabel}: ${compassText}</div>
            <div class="v19-scroll">${sections}</div>
          </div>`;
        modal.style.display = 'flex';
        const closeBtn = document.getElementById('v19-secrets-close');
        closeBtn.onclick = () => { modal.style.display = 'none'; };
        modal.onclick = (e) => { if (e.target === modal) modal.style.display = 'none'; };
        closeBtn.focus();
      }

      function initSecretsV19() {
        const style = document.createElement('style');
        style.textContent = `
          #v19-secrets-modal {
            position: fixed;
            inset: 0;
            background: rgba(2, 6, 23, 0.84);
            z-index: 2147483646 !important;
            display: none;
            align-items: center;
            justify-content: center;
            padding: 16px;
          }
          .v19-compass {
            background: rgba(250, 204, 21, 0.16);
            border: 1px solid #facc15;
            color: #fef08a;
            border-radius: 12px;
            padding: 8px 10px;
            font-size: 12px;
            font-weight: 700;
            margin-bottom: 10px;
          }
          .v19-scroll {
            overflow-y: auto;
            display: flex;
            flex-direction: column;
            gap: 10px;
          }
          .v19-biome-group h3 {
            margin: 0 0 6px;
            font-size: 13px;
            color: #7dd3fc;
          }
          #v19-secrets-close {
            background: #ef4444;
            color: #fff;
            border: none;
            border-radius: 10px;
            width: 34px;
            height: 34px;
            font-size: 16px;
            cursor: pointer;
          }
        `;
        document.head.appendChild(style);

        const bar = document.getElementById('v18-toolbar');
        if (bar && !document.getElementById('v19-btn-secrets')) {
          const btn = document.createElement('button');
          btn.id = 'v19-btn-secrets';
          btn.type = 'button';
          btn.className = 'v18-tool-btn';
          btn.setAttribute('aria-label', 'Apri diario dei segreti');
          btn.innerHTML = '🗝️<span>0/' + getAllSecretsListV19().length + '</span>';
          btn.addEventListener('click', (e) => {
            e.stopPropagation();
            openSecretsModalV19();
          });
          bar.appendChild(btn);
          updateSecretsBadgeV19();
        }

        window.addEventListener('keydown', (e) => {
          if (e.key === 'Escape') {
            const m = document.getElementById('v19-secrets-modal');
            if (m && m.style.display === 'flex') m.style.display = 'none';
          }
        });

        window.__v19Secrets = {
          catalog: V19_SECRETS_CATALOG,
          getActive: () => v19ActiveSecrets,
          discoverFirst: () => v19ActiveSecrets[0] ? discoverSecretV19(v19ActiveSecrets[0]) : false,
          openModal: openSecretsModalV19
        };
      }
'''

change("      window.onload = initGame;", v19_js + "\n      window.onload = initGame;")
change(
    "          initQuickWinsV18();\n          setupEventListeners();",
    "          initQuickWinsV18();\n          initSecretsV19();\n          setupEventListeners();"
)
change(
    "        expansionTerrainV13();\n        rebuildAllChunks();",
    "        expansionTerrainV13();\n        spawnSecretsForCurrentBiomeV19();\n        rebuildAllChunks();"
)
change(
    "        updateV13Entities(dt, now * 0.001);",
    "        updateV13Entities(dt, now * 0.001);\n        updateSecretsV19(dt, now * 0.001);"
)

p.write_text(s, encoding='utf-8')

sw = Path('sw.js')
t = sw.read_text(encoding='utf-8')
t, n = re.subn(r"const CACHE_NAME = '[^']+';", "const CACHE_NAME = 'eneacraft-v19';", t, count=1)
if n != 1:
    raise SystemExit('SW cache anchor missing')
sw.write_text(t, encoding='utf-8')

for i, code in enumerate(re.findall(r'<script(?:\s[^>]*)?>([\s\S]*?)</script>', s)):
    if code.strip():
        Path(f'/tmp/eneacraft-v19-{i}.js').write_text(code, encoding='utf-8')
