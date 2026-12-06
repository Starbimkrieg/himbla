import { FRONT_OUT, HALL } from './casinoPlan.js'; // casino: where the hall's door wall ends and the forecourt starts
import * as THREE from 'three';
import { Kit, T, G, D, GLASS, BEAM, prism, container, crate, tank, junkHeap, PALETTE } from './outpostModels.js';
import { FACTIONS, ILMB_WINGS_AT, DEN_YAW } from './locations.js';
import { pixelFont } from './fonts.js';
import { glow, glowShared, gradientMap } from './toon.js';
import { patchBermMaterial } from './moonSkins.js';
import { market, tickerText } from './market.js';
import { casinoNode, casinoSlot, lotNode, lotSlot } from './models.js';
import { keplerModel, keplerSlot, militaryModel, militarySlot, pirateModel, pirateSlot, meridianModel, meridianSlot, heliumModel, heliumSlot, makeCargoBox } from './models.js';
import { CARGO_OF, looted } from './outpostLooks.js';
import { KEPLER_PAD, DOOR_HEX, TUNNEL, HALL_FLAGS, SHOP_SCALE, SHOP_OFF, SHOP_UNITS, TOWN_LAYOUT, keplerLayout } from './keplerLayout.js';
import { bakeUnitRow } from './ilmbCore.js';
import { waterMesh } from './fountainFx.js';
import { craneModel, craneSlot, CRANE_H, CRANE_LOAD_DROP, CRANE_TROLLEY_MIN, CRANE_TROLLEY_SPAN, gantryModel, cargoSlot, CARGO_BOX, garageModel, garageSlot, dishModel, dishSlot, DISH_KINDS, powerModel, powerSlot, POWER_PULSE, habitatModel, habitatSlot, wingModel, wingSlot, WING_GLASS } from './models.js';

// Settlements, HQs and landmarks built with the outpost Kit (outpostModels.js): static parts bake into one merged mesh per
// material plus one ink hull, so a detailed place costs a handful of draw calls. Moving parts (cranes, wheels, tickers, rides)
// are separate objects tagged userData.tick / spin / blink / flag, animated by World.update while the place is active.
// Colliders are in the settlement's local frame.
const { STEEL, DARK, LIGHT, CONC, YEL, RUST, TYRE } = PALETTE;
const WHITE = 0xfff4e0, PANEL = 0x5b5870, ROOF = 0x3a3550, WARM = 0xfff6a8;
const TAU = Math.PI * 2;
const hex = (c) => new THREE.Color(c).getHex();
// a Blender model's slot colour ({ color, glow }) as a Kit material
const slotMat = (c) => (c.glow ? (c.halo ? glowShared(c.color, true) : G(c.color)) : T(c.color)); // (halo: a light source, toon.js)
const ONE = new THREE.Vector3(1, 1, 1);
// a model node's matrix under its parent's m
const nodeMatrix = (n, m) => new THREE.Matrix4().compose(n.pos, n.quat, ONE).premultiply(m);

// Build one settlement: fn(k, { fc, rr }) draws into a Kit in its local frame (fc: the faction colour, rr: the world's random
// stream); the result is placed, colliders registered and moving parts handed to the world's animator.
export function settle(world, loc, seed, fn) {
  const fc = hex((FACTIONS[loc.faction] || FACTIONS.spacecom).color || 0xffd23f);
  const k = new Kit(fc, seed, false);
  k.onGround = true; // settlement dressing (toon.dropFloorFaces)
  k.curveR = world.curveR ? world.curveR(loc) : 0; // curved places are drawn flat and bent onto their sphere (curve.js)
  fn(k, { fc, rr: world.rand });
  k.at();
  const t = k.finish();
  if (globalThis.__kitTags) loc._kitCols = t.cols; // for the dev collider audit
  world.put(t.root, loc, 0, 0, 0, 0, true);
  t.root.userData.kitRoot = true; // static; only tagged parts move
  for (const c of t.cols) world.col(loc, c);
  const list = [];
  t.root.traverse((o) => { const u = o.userData; if (u.tick || u.spin || u.blink || u.flag) list.push(o); });
  if (list.length) world.anims.push({ loc, list, seed });
  return t;
}

// a moving piece from its own small Kit (merged meshes + ink), as a Group
export function part(color, fn) {
  const k = new Kit(color, 1, false);
  fn(k);
  return k.finish().root;
}

// a model's blinker node as a red blinking lamp (radius r unless the node sets one), scaled by sc
function blinkLamp(b, r, sc = 1) {
  const m = new THREE.Mesh(new THREE.SphereGeometry((b.data.radius || r) * sc, 8, 6), G(0xff2a4a));
  m.userData.blink = true;
  m.position.copy(b.pos).multiplyScalar(sc);
  return m;
}

// ---------------------------------------------------------------------------------------------
// shared structures (each sets its own frame with k.at and leaves k at the origin)
// ---------------------------------------------------------------------------------------------

// Hab dome: a pressurised shell on a ring footing, banked with a regolith berm (radiation cover) cut by retaining walls at the
// airlock and at `gaps` (local yaws where something docks). Meridian ribs and latitude rings up to a crown compression ring
// (node plates on big domes), some swapped panels, hooded windows, floodlights, a ladder up one flank and conduits up the
// other. Above r 9: a cupola with antenna, small dish and vents. The airlock (ribbed tunnel, lock housing, grated step) faces
// local yaw `door`. `yard` adds a radiator rack, power cabinet and gas bottles. Glass domes show a planted floor.
// Berm regolith: darker than the ground so it reads; on the regolith skin it takes the ground's grain and stones
// (moonSkins.js patchBermMaterial). One shared material, so a place's berms merge into one mesh.
const REGO = 0x6f6878;
let bermMat = null;
const BERM = () => (bermMat ||= patchBermMaterial(new THREE.MeshToonMaterial({ color: REGO, gradientMap: gradientMap() })));
const angDiff = (p, q) => Math.atan2(Math.sin(p - q), Math.cos(p - q));
// smooth lumpiness along an arc (s: metres round, t: 0 foot to 1 crest), about -1..1
function domeWobble(seed) {
  const p = [1, 2, 3, 4].map((i) => { const s = Math.sin(seed * 9.17 + i * 78.233) * 43758.5453; return (s - Math.floor(s)) * TAU; });
  return (s, t) => 0.5 * Math.sin(s * 0.8 + p[0] + t * 1.7) + 0.3 * Math.sin(s * 1.9 + p[1] - t * 2.9) + 0.35 * Math.sin(s * 4.1 + p[2] + t * 5.3) * Math.sin(s * 0.37 + p[3]);
}
// Berm segment from radius r0 at height h (against the shell) to r1 on the ground, azimuths a0..a1 (0 = +z): lumpy,
// straightening at each end where a retaining wall holds it.
function bermGeo(r0, r1, h, a0, a1, seg, wob) {
  const n = Math.max(3, Math.round(((a1 - a0) / TAU) * seg * 2)), rows = 4, w = r1 - r0;
  const g = new THREE.CylinderGeometry(r0, r1, h, n, rows, true, a0, a1 - a0), p = g.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const u = (i % (n + 1)) / n, t = 1 - Math.floor(i / (n + 1)) / rows; // rows run crest to foot
    if (t === 1) continue; // crest stays tight to the shell
    const s = (a0 + u * (a1 - a0)) * (r0 + r1) / 2;
    const end = Math.min(1, (Math.min(u, 1 - u) * (a1 - a0) * r1) / 2.5);
    const lump = wob(s, t) * end, rise = Math.sin(Math.PI * t);
    const dr = (rise * 0.2 * end + lump * 0.16) * w, x = p.getX(i), z = p.getZ(i), q = (Math.hypot(x, z) + dr) / Math.hypot(x, z);
    p.setXYZ(i, x * q, p.getY(i) + rise * lump * h * 0.18, z * q);
  }
  g.translate(0, h / 2, 0);
  g.computeVertexNormals();
  return g;
}
// wall along local z on y = 0: hIn tall at -z sloping to hOut at +z
function wedge(th, hIn, hOut, len) {
  const g = new THREE.BoxGeometry(th, 1, len).translate(0, 0.5, 0), p = g.attributes.position;
  for (let i = 0; i < p.count; i++) if (p.getY(i) > 0.5) p.setY(i, p.getZ(i) < 0 ? hIn : hOut);
  g.computeVertexNormals();
  return g;
}

export function habDome(k, x, z, r, color, { door = 0, trim = 0xffd23f, windows = true, cupola = true, glass = false, yard = r >= 9, gaps = [] } = {}) {
  k.at(x, z, door);
  const seg = Math.max(24, Math.min(56, Math.round(r * 2))), hs = Math.max(8, Math.round(seg / 3)); // (hs: the shell's rows)
  const wob = domeWobble(x * 0.37 + z * 0.91 + r * 1.7);
  const hash = (i) => { const s = Math.sin(i * 12.9898 + x * 0.731 + z * 0.417 + r) * 43758.5453; return s - Math.floor(s); };
  // Shell centre at height C on the footing. on(): point d out from the shell at azimuth a (from +z), elevation el;
  // face(): rotation pointing a part's +z out there, x along the shell; pt(): on() shifted sideways
  const C = 1.0;
  const on = (a, el, d = 0) => { const R = r + d; return [Math.sin(a) * Math.cos(el) * R, C + Math.sin(el) * R, Math.cos(a) * Math.cos(el) * R]; };
  const face = (a, el) => new THREE.Quaternion().setFromEuler(new THREE.Euler(-el, a, 0, 'YXZ'));
  const pt = (a, el, d, off) => { const p = on(a, el, d); return [p[0] + Math.cos(a) * off, p[1], p[2] - Math.sin(a) * off]; };
  const ar = Math.min(2.6, 1.4 + r * 0.06), L = Math.min(5, 2 + r * 0.12), ay = ar + 0.2; // airlock tunnel
  const hw = ar * 1.35, hh = ar * 2.3, hz = r + L - 0.4, hd = 1.8; // lock housing

  // footing: concrete ring wall
  k.cyl(r + 0.2, r + 0.45, C + 0.05, seg, T(CONC), 0, 0, 0, { outline: 0.08 });
  // berm segments between the cuts, a retaining wall at each end
  const bh = Math.min(2.6, 0.9 + r * 0.05), bw = bh * 1.2 + 0.5;
  const rIn = bh > C ? Math.sqrt(r * r - (bh - C) ** 2) - 0.05 : r + 0.15;
  const cuts = [[0, ar + 1.1], ...gaps.map((a) => [a, 4.2])]
    .map(([a, w]) => [((a % TAU) + TAU) % TAU, Math.asin(Math.min(0.9, w / r))]).sort((p, q) => p[0] - q[0]);
  cuts.forEach(([a, h], i) => {
    const [b, hb] = cuts[(i + 1) % cuts.length];
    const a0 = a + h, a1 = b + (i + 1 < cuts.length ? 0 : TAU) - hb;
    if (a1 - a0 < 0.05) return;
    k.add(bermGeo(rIn, r + bw, bh, a0, a1, seg, wob), BERM(), 0, 0, 0, { outline: 0.08 });
    const mid = (rIn + r + bw) / 2, len = r + bw - rIn + 0.6;
    for (const e of [a0, a1]) k.add(wedge(0.5, bh + 0.25, 0.3, len), T(CONC), Math.sin(e) * mid, 0, Math.cos(e) * mid, { ry: e, outline: 0.05 });
  });

  // the shell
  const shell = glass ? GLASS(color, 0.28) : T(color);
  k.add(new THREE.SphereGeometry(r, seg, hs, 0, TAU, 0, Math.PI / 2), shell, 0, C, 0, { outline: glass ? 0 : Math.min(0.3, 0.1 + r * 0.008) });
  // frame: M meridian ribs (none over the airlock) to the crown ring, latitude rings, a painted band above the berm
  const M = glass ? (r < 12 ? 12 : 16) : r < 8 ? 8 : r < 18 ? 12 : r < 40 ? 16 : 24;
  const ribT = Math.max(0.12, r * 0.012);
  const crown = Math.acos(0.24);
  const rings = glass ? [0.26, 0.52, 0.8, 1.06] : r < 8 ? [0.62] : r < 20 ? [0.42, 0.86] : [0.34, 0.66, 0.98];
  const ribA = (i) => ((i + 0.5) / M) * TAU;
  for (let i = 0; i < M; i++) k.add(new THREE.TorusGeometry(r + ribT * 0.4, ribT, 4, Math.max(6, Math.round(seg * 0.25)), crown), T(WHITE), 0, C, 0, { ry: ribA(i) - Math.PI / 2, outline: 0 });
  // rings no finer than the shell's facets (Kit.ring uses five segments a metre)
  const ring = (rad, tube, mat, y, outline = 0) => k.add(new THREE.TorusGeometry(rad, tube, 4, Math.min(seg, Math.max(12, Math.round(rad * 5)))).rotateX(Math.PI / 2), mat, 0, y, 0, { outline });
  for (const el of rings) ring(r * Math.cos(el) + ribT * 0.3, ribT * 0.9, T(WHITE), C + r * Math.sin(el));
  ring(r * Math.cos(crown) + ribT * 0.3, ribT * 1.6, T(WHITE), C + r * Math.sin(crown), 0.04);
  const elT = Math.asin(Math.min(0.5, Math.max(0, bh + 0.3 - C) / r));
  ring(r * Math.cos(elT) + 0.08, Math.max(0.16, r * 0.008), T(trim), C + r * Math.sin(elT));
  if (!glass && r >= 14) for (let i = 0; i < M; i++) for (const el of rings) {
    const [px, py, pz] = on(ribA(i), el, ribT * 0.9);
    k.add(new THREE.BoxGeometry(ribT * 3.2, ribT * 3.2, ribT * 0.8), T(LIGHT), px, py, pz, { q: face(ribA(i), el), outline: 0 });
  }
  // swapped panels above the windows, paler or darker (sphere patches finer than the shell's facets, so they never dip under)
  if (!glass) {
    const edges = [...rings, crown], cA = new THREE.Color(color);
    const tints = [hex(cA.clone().lerp(new THREE.Color(WHITE), 0.3)), hex(cA.clone().lerp(new THREE.Color(DARK), 0.2))];
    for (let j = 0; j + 1 < edges.length; j++) for (let i = 0; i < M; i++) {
      const h = hash(i * 7 + j * 31);
      if (h > 0.3) continue;
      const e0 = edges[j] + (ribT * 1.6) / r, e1 = edges[j + 1] - (ribT * 1.6) / r;
      const w = TAU / M - (ribT * 3.2) / (r * Math.cos(e1));
      if (e1 - e0 < 0.04 || w < 0.04) continue;
      const nW = Math.max(2, Math.ceil((w * seg) / TAU) * 2), nH = Math.max(2, Math.ceil(((e1 - e0) / (Math.PI / 2)) * hs) * 2);
      k.add(new THREE.SphereGeometry(r + 0.05, nW, nH, (i / M) * TAU + Math.PI / 2 - w / 2, w, Math.PI / 2 - e1, e1 - e0), T(tints[h < 0.15 ? 0 : 1]), 0, C, 0, { outline: 0 });
    }
  }
  // ladder beside rib iL, conduits beside rib iC
  const iL = Math.round(M / 4), iC = Math.round((3 * M) / 4), aL = ribA(iL), aC = ribA(iC);
  const el0 = Math.asin(Math.min(0.6, Math.max(0, bh + 0.15 - C) / r)); // just above the berm
  if (windows && !glass) {
    // hooded curved panes in the rib bays, clear of ribs, airlock and ladder
    const el = 0.2, pr = r + 0.06, fr = r + 0.03, rc = r * Math.cos(el);
    const dTheta = Math.min(0.32, 1.0 / r), dTh2 = dTheta * 1.35;
    const bay = TAU / M, per = Math.max(1, Math.round((bay * rc) / 3.6));
    const gap = (ribT * 2.5 + 0.5) / rc;
    const wA = Math.min(((bay - 2 * gap) / per) * 0.62, 1.5 / rc);
    const ladder = aL + (0.6 + ribT) / rc;
    for (let b = 0; b < M; b++) for (let j = 0; j < per; j++) {
      const a = (b - 0.5) * bay + gap + ((j + 0.5) / per) * (bay - 2 * gap);
      if (Math.abs(angDiff(a, 0)) < Math.max(0.4, (ar + 1.6) / r)) continue; // airlock side
      if (Math.abs(angDiff(a, ladder)) * rc < 0.7 + (wA * rc) / 2) continue;
      const phi0 = a + Math.PI / 2; // SphereGeometry azimuth for direction (sin a, cos a)
      k.add(new THREE.SphereGeometry(fr, 4, 2, phi0 - wA * 0.62, wA * 1.24, Math.PI / 2 - el - dTh2 / 2, dTh2), T(DARK), 0, C, 0, { outline: 0 });
      k.add(new THREE.SphereGeometry(pr, 4, 2, phi0 - wA / 2, wA, Math.PI / 2 - el - dTheta / 2, dTheta), G(WARM), 0, C, 0, { outline: 0 });
      const [px, py, pz] = on(a, el + dTh2 / 2 + 0.01, 0.2);
      k.add(new THREE.BoxGeometry(wA * 1.3 * rc, 0.08, 0.64), T(PANEL), px, py, pz, { q: face(a, el + dTh2 / 2), outline: 0 });
    }
  }
  // floodlights under the first ring, every other rib
  for (let i = 0; i < M; i += 2) {
    if (i === iL || i === iC) continue;
    const a = ribA(i), e = rings[0] - (ribT + 0.35) / r, q = face(a, e), [lx, ly, lz] = on(a, e, ribT + 0.2);
    k.add(new THREE.BoxGeometry(0.5, 0.24, 0.4), T(DARK), lx, ly, lz, { q, outline: 0.02 });
    k.add(new THREE.BoxGeometry(0.4, 0.05, 0.3).translate(0, -0.13, 0.02), G(0xfffbe0), lx, ly, lz, { q, outline: 0 });
  }
  // maintenance ladder on standoffs outside the rings, berm to crown
  {
    const d = 0.4 + ribT * 1.5, top = crown - 0.02, n = Math.max(4, Math.round(((top - el0) * r) / 1.6));
    const o1 = 0.3 + ribT, o2 = 0.9 + ribT;
    let prev = null;
    for (let i = 0; i <= n; i++) {
      const el = el0 + ((top - el0) * i) / n, cur = [pt(aL, el, d, o1), pt(aL, el, d, o2)];
      if (prev) for (let s = 0; s < 2; s++) k.beam(prev[s], cur[s], 0.05, T(LIGHT), { outline: 0, seg: 4 });
      if (i % 3 === 0) for (let s = 0; s < 2; s++) k.beam(pt(aL, el, -0.1, s ? o2 : o1), cur[s], 0.035, T(DARK), { outline: 0, seg: 4 });
      prev = cur;
    }
    const nr = Math.floor(((top - el0) * (r + d)) / 0.6);
    for (let i = 0; i <= nr; i++) {
      const el = el0 + ((top - el0) * i) / nr, p = pt(aL, el, d, (o1 + o2) / 2);
      k.add(new THREE.BoxGeometry(o2 - o1, 0.05, 0.05), T(LIGHT), p[0], p[1], p[2], { q: face(aL, el), outline: 0 });
    }
  }
  // service conduits: two clamped pipes from the berm to a junction box under the first ring
  {
    const d = 0.2 + ribT * 1.3, elJ = rings[0] - (ribT + 0.9) / r, e0 = el0 - 0.05;
    const n = Math.max(3, Math.round(((elJ - e0) * r) / 1.6));
    for (const [off, c, rad] of [[-(0.35 + ribT), LIGHT, 0.09], [-(0.65 + ribT), 0x6b6880, 0.07]]) {
      let prev = pt(aC, e0, d, off);
      for (let i = 1; i <= n; i++) { const cur = pt(aC, e0 + ((elJ - e0) * i) / n, d, off); k.beam(prev, cur, rad, T(c), { outline: 0.015, seg: 6 }); prev = cur; }
    }
    for (let el = el0 + 0.9 / r; el < elJ - 0.5 / r; el += 1.8 / r) {
      const p = pt(aC, el, d, -(0.5 + ribT));
      k.add(new THREE.BoxGeometry(0.62, 0.1, 0.26), T(DARK), p[0], p[1], p[2], { q: face(aC, el), outline: 0 });
    }
    const q = face(aC, elJ), p = pt(aC, elJ, d / 2 + 0.1, -(0.5 + ribT));
    k.add(new THREE.BoxGeometry(1.1, 0.9, d + 0.4), T(PANEL), p[0], p[1] + 0.35, p[2], { q, outline: 0.03 });
    const f = pt(aC, elJ, d + 0.31, -(0.5 + ribT));
    k.add(new THREE.BoxGeometry(0.16, 0.16, 0.04), G(0x7dff6a), f[0], f[1] + 0.5, f[2], { q, outline: 0 });
  }
  if (cupola && r > 9) {
    // cupola: collar, glazed drum, cap, antenna and beacon
    const y0 = C + r * Math.sin(crown), cr = r * 0.16, cy = y0 + 0.6;
    k.cyl(r * 0.2, r * 0.235, 1.1, 18, T(PANEL), 0, y0 - 0.5, 0, { outline: 0.06 });
    k.cyl(cr, cr, 1.3, 16, T(WHITE), 0, cy, 0, { outline: 0.05 });
    k.cyl(cr + 0.04, cr + 0.04, 0.6, 16, G(0xbfe9ff), 0, cy + 0.45, 0, { outline: 0 });
    for (let i = 0; i < 8; i++) { const a = (i / 8) * TAU; k.box(0.14, 0.62, 0.14, T(WHITE), Math.sin(a) * (cr + 0.06), cy + 0.44, Math.cos(a) * (cr + 0.06), { outline: 0 }); }
    k.add(new THREE.SphereGeometry(cr, 16, 5, 0, TAU, 0, Math.PI / 2), T(color), 0, cy + 1.3, 0, { outline: 0.05 });
    k.ring(cr + 0.05, 0.12, T(trim), 0, cy + 1.3, 0);
    if (r >= 14) {
      const rr = r * 0.2 - 0.15; // railing round the collar walkway
      for (let i = 0; i < 12; i++) { const a = (i / 12) * TAU; k.cyl(0.04, 0.04, 0.95, 4, T(DARK), Math.sin(a) * rr, cy, Math.cos(a) * rr, { outline: 0 }); }
      k.ring(rr, 0.05, T(trim), 0, cy + 0.95, 0);
    }
    const capTop = cy + 1.3 + cr;
    k.cyl(0.08, 0.13, r * 0.3, 5, T(DARK), 0, capTop - 0.2, 0, { outline: 0.03 });
    k.blinker(0, capTop + r * 0.3, 0, 0xff2a4a, 0.3);
    // small dish on a stalk at the back, looking up and out
    const aD = Math.PI + 0.5, eD = crown - 0.25, ds = 0.5 + r * 0.025;
    const base = on(aD, eD, 0), tip = on(aD, eD, 0.9 + ds * 0.5);
    const look = new THREE.Vector3(Math.sin(aD) * 0.6, 1, Math.cos(aD) * 0.6).normalize();
    k.beam(base, tip, 0.08, T(DARK));
    k.add(new THREE.ConeGeometry(ds, ds * 0.35, 14, 1, true).rotateX(Math.PI), D(LIGHT), tip[0], tip[1], tip[2], { q: new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), look), outline: 0.03 });
    k.beam(tip, [tip[0] + look.x * ds * 0.7, tip[1] + look.y * ds * 0.7, tip[2] + look.z * ds * 0.7], 0.04, T(DARK), { outline: 0 });
    // vents on the upper shell
    const vEl = (rings[rings.length - 1] + crown) / 2;
    for (const a of [0.6, 2.5, 5.3]) {
      const [px, py, pz] = on(a, vEl, 0);
      k.cyl(0.16 + r * 0.004, 0.16 + r * 0.004, 1.1, 8, T(LIGHT), px, py - 0.5, pz, { outline: 0.03 });
      k.cyl(0.34 + r * 0.006, 0.26 + r * 0.006, 0.16, 8, T(DARK), px, py + 0.6, pz, { outline: 0.02 });
    }
  }
  if (glass) {
    // inside: floor, rows of planting beds, a ring of grow lamps
    k.cyl(r - 0.2, r - 0.2, 0.12, seg, T(0x6b6880), 0, C - 0.1, 0, { outline: 0 });
    const pr = r * 0.78;
    for (let zz = -pr + 1.2; zz < pr - 0.6; zz += 2.6) {
      const len = 2 * Math.sqrt(pr * pr - zz * zz) - 1;
      if (len < 2) continue;
      k.box(len, 0.6, 1.2, T(0x8a5a3a), 0, C, zz, { outline: 0.03 });
      for (let px = -len / 2 + 0.5; px < len / 2 - 0.3; px += 0.9) k.add(new THREE.SphereGeometry(0.42, 6, 4).scale(1, 0.7, 1), T(hash(px * 3 + zz) < 0.5 ? 0x5fcf5a : 0x8fe36a), px, C + 0.7, zz, { outline: 0 });
    }
    k.ring(r * 0.5, 0.08, G(0xff7ad9), 0, C + r * 0.55, 0);
  }
  // airlock: ribbed tunnel out to +z into the lock housing
  k.add(new THREE.CylinderGeometry(ar, ar, L + 1, 16).rotateX(Math.PI / 2), T(WHITE), 0, ay, r - 0.6 + L / 2, { outline: 0.06 });
  // at the dome: flared collar, docking ring, bolts
  k.add(new THREE.CylinderGeometry(ar + 0.3, ar + 1.0, 1.6, 18).rotateX(Math.PI / 2), T(PANEL), 0, ay, r - 0.55, { outline: 0.05 });
  k.add(new THREE.TorusGeometry(ar + 0.34, 0.24, 6, 18), T(trim), 0, ay, r + 0.27, { outline: 0 });
  for (let i = 0; i < 10; i++) { const t = (i / 10) * TAU; k.add(new THREE.SphereGeometry(0.11, 6, 4), T(LIGHT), Math.cos(t) * (ar + 0.62), ay + Math.sin(t) * (ar + 0.62), r - 0.05, { outline: 0 }); }
  for (let i = 1; i <= 3; i++) k.add(new THREE.TorusGeometry(ar + 0.06, 0.13, 4, 16), T(i === 2 ? trim : PANEL), 0, ay, r - 0.4 + (L * i) / 4, { outline: 0 });
  // housing: square lock chamber with a roof vent
  k.box(hw * 2, hh, hd, T(WHITE), 0, 0, hz, { outline: 0.08 });
  k.box(hw * 2 + 0.2, 0.35, hd + 0.2, T(trim), 0, hh, hz, { outline: 0.03 });
  k.box(hw * 2 + 0.1, 0.3, hd + 0.1, T(PANEL), 0, 0, hz, { outline: 0 });
  k.cyl(0.22, 0.22, 0.7, 8, T(LIGHT), hw * 0.55, hh + 0.3, hz - 0.2, { outline: 0.02 });
  k.cyl(0.36, 0.3, 0.14, 8, T(DARK), hw * 0.55, hh + 1.0, hz - 0.2, { outline: 0.02 });
  // doorway: recessed frame with hazard stripes, split doors with portholes
  const dw = ar * 1.0, dh = ar * 1.65, fz = hz + hd / 2;
  k.box(dw * 2 + 0.5, dh + 0.5, 0.12, T(DARK), 0, 0.35, fz + 0.02, { outline: 0 });
  const nStripe = 7;
  for (let i = 0; i < nStripe; i++) k.box((dw * 2 + 0.5) / nStripe, 0.22, 0.1, T(i % 2 ? DARK : YEL), -dw - 0.25 + (i + 0.5) * ((dw * 2 + 0.5) / nStripe), dh + 0.62, fz + 0.06, { outline: 0 });
  for (const sx of [-1, 1]) {
    k.box(dw - 0.06, dh, 0.14, T(0x3a3550), sx * (dw / 2 + 0.03), 0.35, fz + 0.08, { outline: 0.02 });
    k.add(new THREE.CylinderGeometry(0.28, 0.28, 0.06, 12).rotateX(Math.PI / 2), G(0x9be7ff), sx * (dw / 2 + 0.03), 0.35 + dh * 0.68, fz + 0.17, { outline: 0 });
    k.add(new THREE.TorusGeometry(0.3, 0.05, 4, 12), T(LIGHT), sx * (dw / 2 + 0.03), 0.35 + dh * 0.68, fz + 0.18, { outline: 0 });
    for (let j = 0; j < 3; j++) k.box(dw - 0.3, 0.1, 0.05, T(j % 2 ? DARK : YEL), sx * (dw / 2 + 0.03), 0.45 + j * 0.12, fz + 0.16, { outline: 0 });
  }
  k.box(0.05, dh, 0.16, T(DARK), 0, 0.35, fz + 0.1, { outline: 0 }); // door seam
  // status lamp, cycle lights (green: outer door, red: inner), keypad
  k.box(dw * 1.4, 0.22, 0.25, G(WARM), 0, dh + 0.9, fz + 0.05, { outline: 0 });
  k.add(new THREE.SphereGeometry(0.16, 8, 6), G(0x7dff6a), -dw - 0.55, 0.35 + dh * 0.85, fz + 0.1, { outline: 0 });
  k.add(new THREE.SphereGeometry(0.16, 8, 6), G(0xff2a4a), dw + 0.55, 0.35 + dh * 0.85, fz + 0.1, { outline: 0 });
  k.box(0.4, 0.55, 0.12, T(DARK), dw + 0.55, 0.35 + dh * 0.4, fz + 0.06, { outline: 0.02 });
  k.box(0.28, 0.2, 0.05, G(0x2ee6ff), dw + 0.55, 0.35 + dh * 0.4 + 0.25, fz + 0.13, { outline: 0 });
  // floodlights on the housing's top corners, aimed at the step
  for (const sx of [-1, 1]) {
    k.box(0.5, 0.26, 0.45, T(DARK), sx * (hw - 0.4), hh - 0.05, fz + 0.2, { outline: 0.02 });
    k.box(0.4, 0.05, 0.36, G(0xfffbe0), sx * (hw - 0.4), hh - 0.09, fz + 0.2, { outline: 0 });
  }
  // grated step with a handrail each side
  k.box(dw * 2 + 1, 0.22, 1.6, T(CONC), 0, 0, fz + 0.8, { outline: 0.03 });
  for (let i = -2; i <= 2; i++) k.box(dw * 2 + 0.4, 0.04, 0.12, T(DARK), 0, 0.22, fz + 0.8 + i * 0.28, { outline: 0 });
  for (const sx of [-1, 1]) {
    const px = sx * (dw + 0.32);
    for (const pz of [fz + 0.2, fz + 1.4]) k.cyl(0.05, 0.05, 1.0, 5, T(trim), px, 0.22, pz, { outline: 0.015 });
    k.beam([px, 1.22, fz + 0.2], [px, 1.22, fz + 1.4], 0.05, T(trim), { outline: 0.015 });
  }
  if (yard) {
    // beside the airlock, clear of the berm: radiator racks left (two on big domes), power cabinet and gas bottles right,
    // each with a line into the berm
    const rx = hw + 2.6, rz = Math.max(r + L * 0.45 + 1, Math.sqrt((r + bw) ** 2 - rx * rx) + 1.8);
    const into = (px, pz) => { const s = (r + bw * 0.4) / Math.hypot(px, pz); return [px * s, 0.3, pz * s]; };
    const rh = Math.min(4.5, 2.4 + r * 0.04), fh = (rh - 0.5) / 3;
    // racks face out, side by side along x
    const rzR = Math.max(r + L * 0.45 + 1, Math.sqrt((r + bw) ** 2 - (hw + 1.4) ** 2) + 1.2);
    for (let j = 0; j < (r >= 20 ? 2 : 1); j++) {
      const px = -(hw + 3.2 + j * 3.6);
      for (const sx of [-1, 1]) k.box(0.18, rh, 0.18, T(STEEL), px + sx * 1.6, 0, rzR, { outline: 0.03 });
      for (let f = 0; f < 3; f++) {
        const fy = 0.5 + f * fh;
        k.box(3.0, fh - 0.15, 0.08, T(WHITE), px, fy, rzR, { outline: 0.03 });
        for (let c = -2; c <= 2; c++) k.box(0.06, fh - 0.3, 0.14, T(0x6b6880), px + c * 0.6, fy + 0.07, rzR, { outline: 0 });
      }
      k.box(3.4, 0.3, 0.3, T(STEEL), px, rh - 0.15, rzR, { outline: 0.03 });
      k.beam([px, 0.3, rzR - 0.1], into(px, rzR), 0.1, T(LIGHT));
      k.solid(1.75, rh / 2, 0.3, px, rzR);
    }
    k.box(1.6, 1.9, 0.9, T(PANEL), rx, 0, rz, { outline: 0.05 });
    k.box(1.7, 0.16, 1.0, T(trim), rx, 1.9, rz, { outline: 0.02 });
    k.box(1.2, 1.2, 0.05, T(0x4a4660), rx, 0.45, rz + 0.46, { outline: 0 });
    for (let i = 0; i < 3; i++) k.box(0.12, 0.12, 0.05, G(i === 2 ? YEL : 0x7dff6a), rx - 0.3 + i * 0.3, 1.55, rz + 0.47, { outline: 0 });
    for (let i = 0; i < 3; i++) {
      const bx = rx + 1.3 + i * 0.55;
      k.cyl(0.24, 0.24, 1.5, 8, T([0x7dff6a, WHITE, 0x2ec4ff][i]), bx, 0, rz - 0.1, { outline: 0.03 });
      k.cyl(0.09, 0.09, 0.2, 6, T(DARK), bx, 1.5, rz - 0.1, { outline: 0 });
    }
    k.box(1.9, 0.08, 0.08, T(DARK), rx + 1.85, 1.1, rz + 0.16, { outline: 0 });
    k.beam([rx, 0.3, rz - 0.45], into(rx, rz - 0.45), 0.12, T(DARK));
    k.solid(1.65, 0.95, 0.55, rx + 0.85, rz);
  }
  k.sphere(r, 0, 0.6, 0);
  k.solid(ar + 0.2, ar + 0.2, L / 2 + 0.3, 0, r + L / 2 - 0.4);
  k.solid(hw, hh / 2, hd / 2, 0, hz);
  k.at();
}

// Prefab cabin: corner posts, lit windows, door with lamp, parapet roof, AC unit, vent. Door faces local +z.
export function cabin(k, x, z, w, d, h, color, yaw = 0, { roof = ROOF, trim = YEL, solar = false } = {}) {
  k.at(x, z, yaw);
  k.box(w + 0.5, 0.5, d + 0.5, T(CONC), 0, 0, 0, { outline: 0.05 });
  k.box(w, h, d, T(color), 0, 0.4, 0, { outline: 0.1 });
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) k.box(0.4, h, 0.4, T(PANEL), sx * (w / 2), 0.4, sz * (d / 2), { outline: 0 });
  k.box(w + 0.6, 0.5, d + 0.6, T(roof), 0, h + 0.4, 0, { outline: 0.06 });
  k.box(w + 0.7, 0.18, d + 0.7, T(trim), 0, h + 0.85, 0, { outline: 0 });
  // lit windows on all four faces
  const wy = 0.4 + h * 0.55;
  for (const [len, face, rot] of [[w, d / 2, 0], [w, -d / 2, Math.PI], [d, w / 2, Math.PI / 2], [d, -w / 2, -Math.PI / 2]]) {
    const n = Math.max(1, Math.floor((len - 2.4) / 2.6));
    for (let i = 0; i < n; i++) {
      const u = (i - (n - 1) / 2) * 2.6;
      if (rot === 0 && Math.abs(u) < 1.6) continue; // door
      const px = rot === 0 || rot === Math.PI ? u : face, pz = rot === 0 || rot === Math.PI ? face : u;
      k.box(1.5, 1.1, 0.12, G(WARM), px * (rot === Math.PI ? -1 : 1), wy - 0.55, pz, { ry: rot, outline: 0 });
      k.box(1.7, 0.16, 0.2, T(DARK), px * (rot === Math.PI ? -1 : 1), wy + 0.55, pz, { ry: rot, outline: 0 });
    }
  }
  k.box(1.5, 2.3, 0.15, T(0x2a2540), 0, 0.4, d / 2 + 0.04, { outline: 0.02 });
  k.box(1.9, 0.2, 0.7, T(trim), 0, 2.85, d / 2 + 0.3, { outline: 0.02 });
  k.box(0.5, 0.18, 0.18, G(WARM), 0, 2.7, d / 2 + 0.5, { outline: 0 });
  // roof kit
  if (solar) {
    // tilted panels on rack legs (trim top: h + 1.03)
    const pd = Math.min(d - 1.5, 3), pc = h + 1.03 + (pd / 2) * Math.sin(0.35) + 0.12, rz = (pd / 2) * 0.75;
    for (let i = 0; i < Math.max(1, Math.floor(w / 4)); i++) {
      const px = -w / 2 + 2.4 + i * 3.8;
      k.add(new THREE.BoxGeometry(3.2, 0.12, pd), T(0x2b3a8f), px, pc, 0, { rx: -0.35, outline: 0.03 });
      k.add(new THREE.BoxGeometry(3.24, 0.05, 0.06), T(LIGHT), px, pc + 0.07, 0, { rx: -0.35, outline: 0 });
      for (const sz of [-1, 1]) {
        const top = pc + sz * rz * Math.tan(0.35) - 0.08;
        for (const sx of [-1.3, 1.3]) k.box(0.12, top - (h + 1.03), 0.12, T(STEEL), px + sx, h + 1.03, sz * rz, { outline: 0 });
      }
    }
  } else {
    k.box(1.8, 1.0, 1.4, T(LIGHT), -w / 4, h + 0.9, -d / 6, { outline: 0.04 });
    k.add(new THREE.CylinderGeometry(0.5, 0.5, 0.1, 12), T(DARK), -w / 4, h + 1.95, -d / 6, { outline: 0 });
    k.cyl(0.25, 0.3, 1.6, 8, T(STEEL), w / 4, h + 0.9, d / 6, { outline: 0.03 });
  }
  k.solid(w / 2 + 0.3, (h + 1.2) / 2, d / 2 + 0.3, 0, 0);
  k.at();
}

// Tall industrial shed: glazed sawtooth roof, roll-up doors, loading dock (+z).
export function warehouse(k, x, z, w, d, h, color, yaw, trim) {
  k.at(x, z, yaw);
  k.box(w, h, d, T(color), 0, 0, 0, { outline: 0.15 });
  for (let i = 0; i < 6; i++) k.box(0.3, h, d + 0.15, T(PANEL), -w / 2 + (w / 6) * (i + 0.5) - w / 12, 0, 0, { outline: 0 });
  // north-light roof: ridges front to back, one slope of each glazed
  const teeth = Math.max(3, Math.round(w / 6)), tw = w / teeth, th = 2.6, lean = Math.atan(tw / 2 / th);
  for (let i = 0; i < teeth; i++) {
    const tx = -w / 2 + tw * (i + 0.5);
    k.add(prism(d, tw, th), T(trim), tx, h + 0.4, 0, { ry: Math.PI / 2, outline: 0.06 });
    k.add(new THREE.BoxGeometry(0.12, th * 0.85 / Math.cos(lean), d - 1.2), G(0xcfefff), tx + tw / 4 + 0.08, h + 0.4 + th / 2, 0, { rz: lean, outline: 0 });
  }
  k.box(w + 0.4, 0.4, d + 0.4, T(ROOF), 0, h, 0, { outline: 0.05 });
  // two striped roll-up doors and a raised dock
  for (const s of [-1, 1]) {
    k.box(w * 0.28, h * 0.62, 0.3, T(0x6b6880), s * w * 0.22, 0, d / 2 + 0.05, { outline: 0.03 });
    for (let j = 1; j < 6; j++) k.box(w * 0.28, 0.12, 0.34, T(DARK), s * w * 0.22, (h * 0.62 * j) / 6, d / 2 + 0.06, { outline: 0 });
    k.box(w * 0.3, 0.4, 0.4, T(YEL), s * w * 0.22, h * 0.62, d / 2 + 0.1, { outline: 0 });
    k.box(0.4, 0.6, 0.6, G(WARM), s * w * 0.22, h * 0.62 + 0.8, d / 2 + 0.3, { outline: 0 });
  }
  k.box(w * 0.86, 1.1, 3, T(CONC), 0, 0, d / 2 + 1.5, { outline: 0.05 });
  for (let i = -3; i <= 3; i++) k.box(0.8, 0.12, 0.2, T(i % 2 ? YEL : DARK), i * 1.6, 1.1, d / 2 + 2.95, { outline: 0 });
  k.solid(w / 2 + 0.2, h / 2 + 1.5, d / 2 + 0.2, 0, 0);
  k.solid(w * 0.43, 0.55, 1.5, 0, d / 2 + 1.5);
  k.at();
}

// Vehicle garage (tools/blender/build_garage.py). 'main': three-bay motor pool with an end office and a compound (bunded fuel
// yard with pump island, rover park, parts store and rack, power compound); 'small': a two-bay shed. Shell, roof, yards and the
// parts store's cargo boxes are baked. `open` (per bay) rolls doors up to show a lit workshop (rover on a lift, engine stand or
// bench). Turbine vents turn; (main) the antenna lamp blinks. Doors (+z) face the yaw. Colliders are the model's `col` pivots
// (hall, its door plane a wall; office; tanks; yard furniture).
export function garage(k, x, z, yaw, open = [true, false, true], kind = 'main') {
  const M = garageModel(open, kind);
  const mat = (slot) => slotMat(garageSlot(slot));
  const I = new THREE.Matrix4();
  k.at(x, z, yaw);
  for (const n of M.flat) k.baked(n, mat, I);
  for (const f of M.fans) {
    const head = part(0xffffff, (q) => q.baked(f, mat, I));
    head.userData.spin = f.data.speed || 1;
    k.dyn(head, f.pos.x, f.pos.y, f.pos.z);
  }
  for (const b of M.blinkers) k.blinker(b.pos.x, b.pos.y, b.pos.z, 0xffd23f, b.data.radius || 0.25);
  for (const c of M.cargo) cargoStack(k, c.pos.x, c.pos.z, c.data.n || 1, [c.data.faction || 'meridian'], c.data.yaw || 0, c.pos.y);
  modelCols(k, M.cols);
  k.at();
}

// A Blender model's `col` pivots as Kit colliders in the current frame (extras `shape` box / cyl / hcyl / sphere and sizes;
// boxes may `pitch`: build_habitat.py's legs).
function modelCols(k, cols) {
  for (const { pos: p, data: d } of cols) {
    if (d.shape === 'box') k.solid(d.hx, d.hy, d.hz, p.x, p.z, d.yaw || 0, p.y, d.pitch || 0);
    else if (d.shape === 'cyl') k.column(d.r, p.y + d.h, p.x, p.z, p.y);
    else if (d.shape === 'hcyl') k.hcyl(d.r, d.len, p.x, p.z, d.yaw || 0, p.y);
    else if (d.shape === 'sphere') k.sphere(d.r, p.x, p.y, p.z);
  }
}

// ILMB Power Block (tools/blender/build_power.py, proposal B): a D-He3 fusion plant in the power wing's frame (+x away from
// the hub), origin at (x, z) turned by yaw. Baked whole; the aircraft lamps blink, and the plasma windows and converter faces
// breathe (their own glow materials, stepped by a tick piece). Colliders are the model's `col` pivots.
export function powerBlock(k, x, z, yaw) {
  const M = powerModel();
  const pulse = new Map(POWER_PULSE.map((s) => [s, glow(powerSlot(s).color)]));
  const mat = (slot) => pulse.get(slot) || slotMat(powerSlot(slot));
  k.at(x, z, yaw);
  k.baked(M.root, mat, new THREE.Matrix4());
  for (const b of M.blinkers) k.blinker(b.pos.x, b.pos.y, b.pos.z, 0xff2a4a, b.data.radius || 0.25);
  modelCols(k, M.cols);
  const beat = new THREE.Group();
  beat.userData.tick = (o, dt, t) => {
    const f = 0.72 + 0.14 * (1 + Math.sin(t * 1.8)); // (dims to 72 % and back, about every 3.5 s)
    for (const [s, m] of pulse) m.color.setHex(powerSlot(s).color).multiplyScalar(f);
  };
  k.dyn(beat, 0, 0, 0);
  k.at();
}

// ILMB Kepler Habitat, "Orrery" (tools/blender/build_habitat.py): the family wing in its frame (+x away from the hub), origin at
// (x, z) turned by yaw. Baked whole but for the orbit ring round the crown, a part of its own that turns. Colliders are the
// model's `col` pivots (the slanted legs are pitched boxes).
export function keplerHabitat(k, x, z, yaw) {
  const M = habitatModel(), I = new THREE.Matrix4();
  const mat = (slot) => (slot === 'glass' ? GLASS(0x9be7ff, 0.22) : slotMat(habitatSlot(slot)));
  k.at(x, z, yaw);
  k.baked(M.root, mat, I);
  const orbit = part(0xff9f1c, (o) => o.baked(M.orbit, mat, I));
  orbit.userData.spin = M.orbit.data.spin;
  k.dyn(orbit, M.orbit.pos.x, M.orbit.pos.y, M.orbit.pos.z);
  modelCols(k, M.cols);
  k.at();
}

// The ILMB's other wings (models.js ILMB_WINGS: Hydroponics, Meridian Labs, Vostok Hangar, Daedalus Relay; tools/blender/
// build_<name>.py), each in its wing's frame (+x away from the hub), origin at (x, z) turned by yaw. Baked whole; the aircraft
// lamps blink and the `fan` parts turn (pieces of their own). Colliders are the model's `col` pivots. Returns the dock distance.
export function ilmbWing(k, name, x, z, yaw) {
  const M = wingModel(name), I = new THREE.Matrix4();
  const mat = (slot) => (slot === 'glass' ? GLASS(WING_GLASS[name], 0.22) : slotMat(wingSlot(slot)));
  k.at(x, z, yaw);
  k.baked(M.root, mat, I);
  for (const b of M.blinkers) k.blinker(b.pos.x, b.pos.y, b.pos.z, 0xff2a4a, b.data.radius || 0.25);
  for (const f of M.fans) {
    const piece = part(0xffffff, (q) => q.baked(f, mat, I));
    piece.userData.spin = f.data.spin;
    k.dyn(piece, f.pos.x, f.pos.y, f.pos.z);
  }
  modelCols(k, M.cols);
  k.at();
  return M.dock;
}

// Four-legged lattice tower (masts, derricks): legs taper from half-width w0 to w1, X-braced in `bays` bays. Draws in the
// current frame.
export function lattice(k, x, z, h, w0, w1, bays, legM, braceM, { r = 0.22 } = {}) {
  const cn = [[-1, -1], [1, -1], [1, 1], [-1, 1]];
  const hw = (y) => w0 + (w1 - w0) * (y / h);
  for (const [sx, sz] of cn) k.beam([x + sx * w0, 0, z + sz * w0], [x + sx * w1, h, z + sz * w1], r, legM, { outline: 0.05, seg: 6 });
  for (let i = 0; i < bays; i++) {
    const y0 = (h * i) / bays, y1 = (h * (i + 1)) / bays, a = hw(y0), b = hw(y1);
    for (let f = 0; f < 4; f++) {
      const [ax, az] = cn[f], [bx, bz] = cn[(f + 1) % 4];
      k.beam([x + ax * a, y0, z + az * a], [x + bx * b, y1, z + bz * b], r * 0.4, braceM, { outline: 0.02, seg: 4 });
      k.beam([x + bx * a, y0, z + bz * a], [x + ax * b, y1, z + az * b], r * 0.4, braceM, { outline: 0.02, seg: 4 });
      k.beam([x + ax * b, y1, z + az * b], [x + bx * b, y1, z + bz * b], r * 0.5, legM, { outline: 0.02, seg: 4 });
    }
  }
  // solid core in two tapering steps (to the legs, not the bracing)
  k.column(Math.max(w0, hw(h / 2)) * 1.15 + r, h / 2, x, z);
  k.column(hw(h / 2) * 1.15 + r, h, x, z, h / 2);
}

// Tower crane (tools/blender/build_crane.py): foundation, base and mast baked; slewing head (jib, counter-jib, cab, lamps),
// trolley, rope and hook with load move. Model: 34 m mast, 30 m jib; `h` scales it uniformly (`jib` is unused, kept for callers:
// reach follows from the scale). The hook carries the Prospector's container in one of three liveries (by `phase`: Kepler,
// Meridian, SpaceCom).
// Meridian Exchange main garage: out toward the ring road on the south-west diagonal, facing it (16 m clear of the landing pad at
// (-100, -60), 6 m of the container yard, just past the ring's casino-road junction); `yaw` turns its +z bays outward
const GARAGE_R = 128, GARAGE_ANGLE = 236;
const GARAGE_AT = { angle: GARAGE_ANGLE, x: Math.cos((GARAGE_ANGLE * Math.PI) / 180) * GARAGE_R, z: Math.sin((GARAGE_ANGLE * Math.PI) / 180) * GARAGE_R, yaw: Math.atan2(Math.cos((GARAGE_ANGLE * Math.PI) / 180), Math.sin((GARAGE_ANGLE * Math.PI) / 180)) };
const CRANE_CARGO = ['kepler', 'meridian', 'spacecom'];
export function towerCrane(k, x, z, h, jib, color, { speed = 0.12, phase = 0 } = {}) {
  const C = craneModel(), sc = h / CRANE_H;
  const faction = CRANE_CARGO[Math.abs(Math.round(phase * 3)) % 3];
  const mat = (slot) => slotMat(craneSlot(slot, color, faction));
  k.at(x, z);
  k.baked(C.root, mat, new THREE.Matrix4().makeScale(sc, sc, sc));
  k.solid(4.3 * sc, 1.0 * sc, 4.3 * sc, 0, 0); // foundation and ballast
  k.column(1.7 * sc, h, 0, 0); // mast
  // a moving piece: the node's meshes plus its `load` and matching `livery` descendants, in the node's frame
  const piece = (node) => part(color, (q) => {
    const walk = (n, m) => {
      q.baked(n, mat, m);
      for (const c of n.kids) {
        if (c.role === 'load' || (c.role === 'livery' && c.data.faction === faction)) walk(c, nodeMatrix(c, m));
      }
    };
    walk(node, new THREE.Matrix4().makeScale(sc, sc, sc));
  });
  const top = piece(C.slew);
  for (const b of C.blinkers) top.add(blinkLamp(b, 0.3, sc));
  const trolley = piece(C.trolley), cable = piece(C.cable), hook = piece(C.hook);
  for (const [o, n] of [[trolley, C.trolley], [cable, C.cable], [hook, C.hook]]) o.position.copy(n.pos).multiplyScalar(sc);
  trolley.add(cable, hook);
  top.add(trolley);
  top.position.y = C.slew.pos.y * sc;
  // rope pays out until the container is 1.5 m up (hook height in the model: H + trolley + hook - rope)
  const ropeMax = CRANE_H + C.trolley.pos.y + C.hook.pos.y - CRANE_LOAD_DROP - 1.5 - 2;
  top.userData.tick = (o, dt, t) => {
    const u = t * speed + phase;
    o.rotation.y = phase * 2 + Math.sin(u) * 1.6;
    trolley.position.x = (CRANE_TROLLEY_MIN + CRANE_TROLLEY_SPAN * (0.5 + 0.5 * Math.sin(u * 1.7 + 1))) * sc;
    const rope = 2 + ropeMax * (0.5 + 0.5 * Math.sin(u * 1.3)); // metres, at model size
    cable.scale.y = rope;
    hook.position.y = (C.hook.pos.y - rope) * sc;
  };
  k.dyn(top, 0, top.position.y, 0);
  k.at();
}

// Gantry crane (tools/blender/build_gantry.py) over a container yard: one moving object running along x (`travel` m either side
// of `x`), trolley at `lane` along z. It sets its load (land-train container on a spreader, `faction` livery) down and lifts it at
// each end of the run: one cycle per 1 / `speed` s, starting at `phase`. Settlement frame (k at the origin); legs at z +- 15
// of `z`. No colliders: it never stands still.
export function gantryCrane(k, x, z, color, { speed = 1 / 70, phase = 0, travel = 24, lane = 10, faction = 'meridian' } = {}) {
  const C = gantryModel();
  const mat = (slot, cargo) => slotMat(cargo ? cargoSlot(slot, faction) : craneSlot(slot, color, faction));
  // a moving piece: the node's meshes plus, under `load`, the spreader, cargo and its matching livery
  const piece = (node) => part(color, (q) => {
    const walk = (n, m, cargo) => {
      q.baked(n, (slot) => mat(slot, cargo), m);
      for (const c of n.kids) {
        if (c.role === 'load' || c.role === 'cargo' || (c.role === 'livery' && c.data.faction === faction)) {
          walk(c, nodeMatrix(c, m), cargo || c.role === 'cargo');
        }
      }
    };
    walk(node, new THREE.Matrix4(), false);
  });
  const body = piece(C.root);
  for (const b of C.blinkers) body.add(blinkLamp(b, 0.3));
  const trolley = piece(C.trolley), cable = piece(C.cable), hook = piece(C.hook);
  for (const [o, n] of [[trolley, C.trolley], [cable, C.cable], [hook, C.hook]]) o.position.copy(n.pos);
  trolley.add(cable, hook);
  body.add(trolley);
  // rope pays out until the container is 0.3 m up
  const drop = C.hook.data.drop || 8.9;
  const ropeMin = 1.5, ropeMax = C.trolley.pos.y + C.hook.pos.y - drop - 0.3;
  const ease = (f) => 0.5 - 0.5 * Math.cos(Math.PI * f); // (f is in 0..1 on both runs)
  body.userData.tick = (o, dt, t) => {
    const u = ((t * speed + phase) % 1 + 1) % 1;
    // cycle: dip here (0 to 0.2), run (0.2 to 0.5), dip at the far end (0.5 to 0.7), run back
    let along, dip;
    if (u < 0.2) { along = 0; dip = Math.sin(Math.PI * u / 0.2); }
    else if (u < 0.5) { along = ease((u - 0.2) / 0.3); dip = 0; }
    else if (u < 0.7) { along = 1; dip = Math.sin(Math.PI * (u - 0.5) / 0.2); }
    else { along = 1 - ease((u - 0.7) / 0.3); dip = 0; }
    o.position.x = x - travel + 2 * travel * along;
    trolley.position.z = lane + Math.sin(t * 0.5 + phase * 7) * 0.4;
    const rope = ropeMin + (ropeMax - ropeMin) * dip;
    cable.scale.y = rope;
    hook.position.y = C.hook.pos.y - rope;
  };
  k.dyn(body, x, 0, z);
}

// Stack of `n` land-train containers (gantryModel().box) at (x, z), liveries `factions[j]` bottom first, along local z turned by
// `ry`, on y0; one collider for the stack.
export function cargoStack(k, x, z, n, factions, ry = 0, y0 = 0) {
  const C = gantryModel();
  for (let j = 0; j < n; j++) {
    const f = factions[j % factions.length];
    const mat = (slot) => slotMat(cargoSlot(slot, f));
    const m = new THREE.Matrix4().makeRotationY(ry).setPosition(x, y0 + j * CARGO_BOX.h, z);
    k.baked(C.box, mat, m);
    for (const c of C.box.kids) {
      if (c.role === 'livery' && c.data.faction !== f) continue;
      k.baked(c, mat, nodeMatrix(c, m));
    }
  }
  k.solid(CARGO_BOX.hx + 0.1, (n * CARGO_BOX.h) / 2, CARGO_BOX.hz + 0.1, x, z, ry, y0);
}

// Radio-dish station (tools/blender/build_dish.py): 'cryo' (He-3 tanker on end under a banded dish) or 'gantry' (lattice mast over
// container control rooms). Baked in `faction` livery with dish number `no` ('01'..). The head turns about the vertical, the dish
// nods on its trunnions, a feed lamp blinks. `size` scales the 30 m mount uniformly; the front (panel, cabinet, plates) faces `yaw`.
const DISH_COLLIDERS = {
  // skirt and vessel (a cylinder each), valve cabinet (on the thin pad)
  cryo(k, s) {
    k.column(6.9 * s, 3.2 * s, 0, 0);
    k.column(5.7 * s, 20.5 * s, 0, 0);
    k.solid(2.1 * s, 1.35 * s, 0.6 * s, -3.9 * s, 7.6 * s, 0, 0.3 * s);
  },
  // footings, mast core in three tapering steps, containers (one stacked), battery bank, fuel tank, generator and stack
  gantry(k, s) {
    for (const sx of [-1, 1]) for (const sz of [-1, 1]) k.solid(1.5 * s, 0.55 * s, 1.5 * s, sx * 4.3 * s, sz * 4.3 * s);
    k.solid(4.4 * s, 4.0 * s, 4.4 * s, 0, 0);
    k.solid(3.9 * s, 3.3 * s, 3.9 * s, 0, 0, 0, 8 * s);
    k.solid(3.4 * s, 3.5 * s, 3.4 * s, 0, 0, 0, 14.6 * s);
    k.solid(1.75 * s, 3.3 * s, 4.8 * s, -11.5 * s, 3.0 * s);
    k.solid(1.75 * s, 1.65 * s, 4.8 * s, 11.5 * s, 4.5 * s);
    k.solid(1.75 * s, 1.65 * s, 4.8 * s, 11.5 * s, -7.0 * s);
    k.hcyl(1.45 * s, 5.6 * s, -1.5 * s, -9.5 * s, Math.PI / 2, 2.3 * s);
    k.solid(1.4 * s, 1.0 * s, 1.4 * s, -12.5 * s, -4.5 * s);
    k.column(0.5 * s, 11.5 * s, -12.5 * s, -4.5 * s);
  },
};
export function dishStation(k, x, z, size, kind, faction, no, { yaw = 0, speed = 0.1, phase = 0 } = {}) {
  const D = dishModel(kind, faction, no), sc = size / D.size;
  const mat = (slot) => slotMat(dishSlot(slot, faction));
  const S = new THREE.Matrix4().makeScale(sc, sc, sc);
  k.at(x, z, yaw);
  for (const n of D.fixed) k.baked(n, mat, nodeMatrix(n, S));
  for (const b of D.blinkers) k.blinker(b.pos.x * sc, b.pos.y * sc, b.pos.z * sc, 0xff2a4a, (b.data.radius || 0.4) * sc);
  DISH_COLLIDERS[kind](k, sc);
  const piece = (node) => part(0xffffff, (q) => q.baked(node, mat, S));
  const head = piece(D.yaw), dish = piece(D.tilt);
  dish.position.copy(D.tilt.pos).multiplyScalar(sc);
  for (const b of D.tiltBlinkers) dish.add(blinkLamp(b, 0.4, sc));
  head.add(dish);
  const turn0 = k.yaw;
  head.userData.tick = (o, dt, t) => {
    o.rotation.y = turn0 + phase + t * speed;
    dish.rotation.x = -0.6 + Math.sin(t * speed * 2 + phase) * 0.25;
  };
  k.dyn(head, 0, D.yaw.pos.y * sc, 0);
  k.at();
}

// Horton sphere: pressure sphere on legs, equator walkway, bands, ladder.
export function hortonSphere(k, x, z, r, color, band) {
  k.at(x, z);
  const cy = r + 3.2;
  k.cyl(r * 0.9, r * 0.95, 0.4, 20, T(CONC), 0, 0, 0, { outline: 0.04 });
  const n = 8;
  for (let i = 0; i < n; i++) {
    const a = (i / n) * TAU;
    k.beam([Math.cos(a) * r * 0.82, 0.3, Math.sin(a) * r * 0.82], [Math.cos(a) * r * 0.98, cy, Math.sin(a) * r * 0.98], 0.22, T(STEEL), { outline: 0.04 });
    k.beam([Math.cos(a) * r * 0.82, 0.8, Math.sin(a) * r * 0.82], [Math.cos(a + TAU / n) * r * 0.82, cy * 0.55, Math.sin(a + TAU / n) * r * 0.82], 0.08, T(DARK), { outline: 0 });
  }
  k.add(new THREE.SphereGeometry(r, 24, 14), T(WHITE), 0, cy, 0, { outline: 0.14 });
  k.ring(r + 0.15, 0.32, T(band), 0, cy + r * 0.5, 0);
  k.ring(r + 0.05, 0.4, G(band), 0, cy + r * 0.2, 0);
  k.ring(r + 0.55, 0.12, T(DARK), 0, cy, 0);
  k.ring(r + 0.9, 0.1, T(YEL), 0, cy + 0.9, 0);
  k.cyl(0.6, 0.8, 1.0, 10, T(STEEL), 0, cy + r - 0.2, 0, { outline: 0.04 });
  for (const s of [-0.3, 0.3]) k.beam([r * 0.3 + s, 0.3, r + 0.2], [r * 0.3 + s, cy + r * 0.85, r * 0.45], 0.05, T(DARK), { outline: 0 });
  k.sphere(r + 0.2, 0, cy, 0);
  k.column(r * 0.95, cy, 0, 0);
  k.at();
}

// Price ticker: a drum of scrolling text (canvas texture offset each frame) between two rings.
export function ticker(k, x, y, z, r, h, text, { fg = '#7dff6a', bg = '#0d0a1a', ring = YEL, speed = 0.03 } = {}) {
  // the canvas is exactly one pass of the text, repeated whole round the drum, so the wrap never cuts an item
  const c = document.createElement('canvas');
  const parts = text.split('|').map((s) => s.trim() + '   ');
  const g = c.getContext('2d');
  let fs = 64;
  g.font = pixelFont(fs);
  let W = parts.reduce((a, s) => a + g.measureText(s).width, 0);
  // small drum: shrink the lettering so one pass fits unsqueezed
  const nat = (h * W) / 128;
  if (nat > TAU * r * 1.25) fs = Math.max(28, Math.floor((fs * TAU * r) / nat));
  if ((W * fs) / 64 > 8000) fs = Math.floor((fs * 8000 * 64) / (W * fs));
  g.font = pixelFont(fs);
  W = parts.reduce((a, s) => a + g.measureText(s).width, 0);
  c.width = Math.ceil(W); c.height = 128;
  // (re)paint; new text is squeezed or stretched to the same canvas, keeping whole passes as prices change length
  const paint = (items) => {
    const w = items.reduce((a, s) => a + g.measureText(s).width, 0);
    g.setTransform(1, 0, 0, 1, 0, 0);
    g.fillStyle = bg; g.fillRect(0, 0, c.width, c.height);
    g.font = pixelFont(fs);
    g.textBaseline = 'middle';
    g.scale(Math.max(0.7, Math.min(1.4, c.width / w)), 1);
    let px = 0;
    for (const s of items) {
      g.fillStyle = s.includes('▼') ? '#ff3b5c' : fg;
      g.fillText(s, px, 68);
      px += g.measureText(s).width;
    }
  };
  g.font = pixelFont(fs);
  paint(parts);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.wrapS = THREE.RepeatWrapping;
  // whole passes round the drum, near the text's natural aspect
  tex.repeat.set(Math.max(1, Math.round((TAU * r) / ((h * c.width) / c.height))), 1);
  const drum = new THREE.Mesh(new THREE.CylinderGeometry(r, r, h, 40, 1, true), new THREE.MeshBasicMaterial({ map: tex }));
  drum.userData.tick = (o, dt) => { tex.offset.x = (tex.offset.x + dt * speed) % 1; };
  drum.userData.retext = (t) => { paint(t.split('|').map((q) => q.trim() + '   ')); tex.needsUpdate = true; };
  k.dyn(drum, x, y + h / 2, z);
  k.ring(r + 0.1, 0.25, T(ring), x, y + h + 0.1, z);
  k.ring(r + 0.1, 0.25, T(ring), x, y - 0.1, z);
  return drum;
}

// Elevated conveyor on trestles along a polyline, ore lumps riding it.
export function conveyor(k, pts, y, { lump = 0x6b6378, n = 14, speed = 3, belt = DARK } = {}) {
  const segs = [];
  let total = 0;
  for (let i = 0; i < pts.length - 1; i++) {
    const [ax, az] = pts[i], [bx, bz] = pts[i + 1];
    const len = Math.hypot(bx - ax, bz - az);
    segs.push({ ax, az, bx, bz, len, s0: total });
    total += len;
    const yaw = Math.atan2(bx - ax, bz - az);
    k.box(1.6, 0.35, len + 1.2, T(belt), (ax + bx) / 2, y, (az + bz) / 2, { ry: yaw, outline: 0.04 });
    k.solid(0.95, 0.4, len / 2 + 0.6, (ax + bx) / 2, (az + bz) / 2, yaw, y - 0.1);
    for (const s of [-1, 1]) k.box(0.15, 0.5, len + 1.2, T(YEL), (ax + bx) / 2 + Math.cos(yaw) * s * 0.85, y + 0.1, (az + bz) / 2 - Math.sin(yaw) * s * 0.85, { ry: yaw, outline: 0 });
    for (let t = 0; t <= len; t += 7) {
      const px = ax + ((bx - ax) * t) / len, pz = az + ((bz - az) * t) / len;
      for (const s of [-1, 1]) k.beam([px + Math.cos(yaw) * s * 0.7, 0, pz - Math.sin(yaw) * s * 0.7], [px + Math.cos(yaw) * s * 0.6, y, pz - Math.sin(yaw) * s * 0.6], 0.12, T(STEEL), { outline: 0.02 });
      k.beam([px + Math.cos(yaw) * 0.7, y * 0.5, pz - Math.sin(yaw) * 0.7], [px - Math.cos(yaw) * 0.7, y * 0.5, pz + Math.sin(yaw) * 0.7], 0.06, T(STEEL), { outline: 0 });
    }
  }
  const geo = new THREE.DodecahedronGeometry(0.5, 0);
  const lumps = new THREE.InstancedMesh(geo, T(lump), n);
  lumps.castShadow = true;
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), p = new THREE.Vector3(), sc = new THREE.Vector3(1, 1, 1);
  lumps.userData.tick = (o, dt, t) => {
    for (let i = 0; i < n; i++) {
      const s = (t * speed + (i / n) * total) % total;
      const sg = segs.find((g2) => s < g2.s0 + g2.len) || segs[segs.length - 1];
      const f = (s - sg.s0) / sg.len;
      p.set(sg.ax + (sg.bx - sg.ax) * f, y + 0.6, sg.az + (sg.bz - sg.az) * f);
      q.setFromEuler(e.set(i, i * 2.3, 0));
      sc.setScalar(0.7 + (i % 3) * 0.2);
      o.setMatrixAt(i, m4.compose(p, q, sc));
    }
    o.instanceMatrix.needsUpdate = true;
  };
  lumps.frustumCulled = false;
  k.dyn(lumps, 0, 0, 0);
}

// Floodlight mast: lattice pole, lamp bank aimed at the yard centre.
export function floodMast(k, x, z, h = 14) {
  k.at(x, z, Math.atan2(-x, -z));
  k.box(1.6, 0.4, 1.6, T(CONC), 0, 0, 0, { outline: 0.03 });
  lattice(k, 0, 0, h, 0.6, 0.35, Math.round(h / 3), T(STEEL), T(DARK), { r: 0.12 });
  k.box(3.2, 0.3, 0.3, T(YEL), 0, h, 0.4, { outline: 0.03 });
  for (const s of [-1, 0, 1]) {
    k.box(0.9, 0.7, 0.5, T(DARK), s * 1.05, h + 0.3, 0.5, { rx: 0.4, outline: 0.03 });
    k.box(0.75, 0.55, 0.08, G(0xfffbe0), s * 1.05, h + 0.37, 0.77, { rx: 0.4, outline: 0 });
  }
  k.column(0.7, h, 0, 0);
  k.at();
}

// Exhaust stack with red-and-white bands and a blinker.
export function stack(k, x, z, h, r) {
  k.at(x, z);
  k.cyl(r * 0.8, r, h, 14, T(WHITE), 0, 0, 0, { outline: 0.08 });
  for (const f of [0.68, 0.84]) k.cyl(r * (1 - 0.2 * f) + 0.06, r * (1 - 0.2 * f) + 0.06, h * 0.07, 14, T(0xff3b5c), 0, h * f, 0, { outline: 0 });
  k.cyl(r * 0.85, r * 0.8, 0.6, 14, T(DARK), 0, h - 0.3, 0, { outline: 0.03 });
  k.blinker(0, h + 0.6, 0, 0xff2a4a, 0.35);
  k.column(r, h, 0, 0);
  k.at();
}

// Pipe run along a polyline at height y, with supports.
export function pipe(k, pts, y, r = 0.35, color = 0xd8d4e8) {
  for (let i = 0; i < pts.length - 1; i++) {
    const a = pts[i], b = pts[i + 1];
    k.beam([a[0], y, a[1]], [b[0], y, b[1]], r, T(color), { outline: 0.03, seg: 8 });
    k.ball(r * 1.3, T(color), b[0], y, b[1], { outline: 0 });
    const len = Math.hypot(b[0] - a[0], b[1] - a[1]);
    k.solid(r, r, len / 2 + r, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, Math.atan2(b[0] - a[0], b[1] - a[1]), y - r);
    for (let t = 4; t < len; t += 8) {
      const px = a[0] + ((b[0] - a[0]) * t) / len, pz = a[1] + ((b[1] - a[1]) * t) / len;
      k.beam([px, 0, pz], [px, y - r, pz], 0.1, T(STEEL), { outline: 0 });
    }
  }
}

// =============================================================================================
// Helium-3 Exchange, a working strip-mine: bucket-wheel excavator feeding a conveyor to the refinery, a pumping derrick,
// Horton spheres, a trading hall with a price ticker, a tower crane.
// =============================================================================================
export function buildHelium(world, loc) {
  settle(world, loc, 3301, (k) => {
    const blue = 0x2ec4ff;
    // derrick: lattice tower over a rotary deck, drill string pumping and turning
    k.at(0, 0);
    k.box(18, 1.2, 18, T(CONC), 0, 0, 0, { outline: 0.08 });
    k.box(12, 0.6, 12, T(DARK), 0, 6, 0, { outline: 0.06 });
    for (const [sx, sz] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) k.beam([sx * 5.4, 1.2, sz * 5.4], [sx * 5.4, 6, sz * 5.4], 0.35, T(STEEL), { outline: 0.04 });
    lattice(k, 0, 0, 40, 5, 1.6, 9, T(YEL), T(0xff9f1c), { r: 0.32 });
    k.box(4.2, 2.4, 4.2, T(0xff9f1c), 0, 40, 0, { outline: 0.06 });
    k.blinker(0, 43, 0, 0xff2a4a, 0.5);
    for (let s = 0; s < 4; s++) {
      const a = (s / 4) * TAU + TAU / 8;
      k.box(12, 0.12, 0.12, T(YEL), Math.cos(a) * 6.2 * 0.7, 7.2, Math.sin(a) * 6.2 * 0.7, { ry: -a + Math.PI / 2, outline: 0 });
    }
    k.cyl(2.2, 2.6, 1.2, 14, T(LIGHT), 0, 6.6, 0, { outline: 0.05 });
    k.solid(6, 3.4, 6, 0, 0, 0, 0);
    const drill = part(YEL, (q) => {
      q.cyl(0.45, 0.45, 30, 10, T(STEEL), 0, -14, 0, { outline: 0.04 });
      q.box(2.4, 3.2, 2.4, T(0xff9f1c), 0, 16, 0, { outline: 0.05 });
      q.cyl(0.9, 0.9, 0.8, 10, T(DARK), 0, 19.4, 0, { outline: 0.03 });
      for (const s of [-1, 1]) q.box(0.3, 3, 0.3, T(YEL), s * 1.3, 15.8, 0, { outline: 0 });
    });
    drill.userData.tick = (o, dt, t) => { o.position.y = 7.8 + 9 * (0.5 + 0.5 * Math.sin(t * 0.5)); o.rotation.y += dt * 2.5; };
    k.dyn(drill, 0, 7.8, 0);
    // mud and separator tanks
    k.at(14, 8);
    tank(k, 0, 0, 2.6, 6, LIGHT, 0x7dff6a);
    tank(k, 0, 6.5, 2.2, 5, LIGHT, 0xc77dff);
    k.at();
    pipe(k, [[4, 4], [14, 4], [14, 8]], 3.2, 0.4);
    // He-3 tank farm: four green / purple Horton spheres piped to a manifold
    for (const [x, z, b] of [[58, -20, 0x7dff6a], [76, -20, 0xc77dff], [58, 2, 0xc77dff], [76, 2, 0x7dff6a]]) hortonSphere(k, x, z, 6, WHITE, b);
    pipe(k, [[44, -36], [44, -9], [67, -9]], 1.4, 0.45, 0x9be7ff);
    pipe(k, [[67, -9], [67, -20]], 1.4, 0.45, 0x9be7ff);
    pipe(k, [[67, -9], [67, 2]], 1.4, 0.45, 0x9be7ff);
    k.at(67, -9);
    k.box(3.4, 2.4, 2.4, T(STEEL), 0, 0, 0, { outline: 0.04 });
    for (const s of [-1, 0, 1]) k.add(new THREE.TorusGeometry(0.5, 0.12, 4, 10), T(0xff3b5c), s * 1.1, 2.7, 0, { rx: Math.PI / 2, outline: 0 });
    k.solid(1.8, 1.2, 1.3, 0, 0);
    k.at();
    // refinery: process hall, two stacks, cold boxes, pipe racks to the farm
    cabin(k, 30, -42, 26, 14, 10, 0xd8d4e8, 0.3, { roof: ROOF, trim: blue });
    stack(k, 18, -54, 26, 1.6);
    stack(k, 23, -57, 20, 1.3);
    k.at(44, -44, 0.3);
    for (let i = 0; i < 3; i++) {
      k.cyl(1.6, 1.6, 9, 14, T(LIGHT), i * 4, 0, 0, { outline: 0.06 });
      k.add(new THREE.SphereGeometry(1.6, 12, 6, 0, TAU, 0, Math.PI / 2), T(LIGHT), i * 4, 9, 0, { outline: 0.04 });
      k.ring(1.65, 0.14, G(0x7dff6a), i * 4, 6, 0);
      k.column(1.7, 9, i * 4, 0);
    }
    k.at();
    // bucket-wheel excavator on the heap, feeding the conveyor
    k.at(-34, 40, 2.2);
    k.box(12, 2, 3.4, T(TYRE), 0, 0, -3.2, { outline: 0.06 });
    k.box(12, 2, 3.4, T(TYRE), 0, 0, 3.2, { outline: 0.06 });
    for (const s of [-1, 1]) for (let i = -2; i <= 2; i++) k.add(new THREE.CylinderGeometry(0.8, 0.8, 3.5, 10).rotateX(Math.PI / 2), T(DARK), i * 2.4, 1, s * 3.2, { outline: 0 });
    k.cyl(4, 4.4, 1.4, 16, T(DARK), 0, 2, 0, { outline: 0.06 });
    k.box(8, 5, 6, T(YEL), -1, 3.4, 0, { outline: 0.1 });
    k.box(2.6, 2.4, 2.2, T(WHITE), 2.6, 8.4, 1.6, { outline: 0.05 });
    k.box(2.64, 0.9, 2.24, G(0xcfefff), 2.6, 9.4, 1.6, { outline: 0 });
    k.box(5, 3.2, 5, T(CONC), -7.5, 4.2, 0, { outline: 0.08 });
    k.box(0.3, 7, 0.3, T(DARK), 1, 8.4, 0, { outline: 0 });
    for (const s of [-1, 1]) {
      k.beam([2, 6.5, s * 1.2], [20, 5.5, s * 1.2], 0.35, T(YEL), { outline: 0.05 });
      k.beam([1, 15.4, 0], [19, 6.2, s * 1.2], 0.06, T(DARK), { outline: 0 });
      k.beam([-6, 6.4, s * 1.2], [1, 15.4, 0], 0.06, T(DARK), { outline: 0 });
    }
    for (let i = 0; i < 6; i++) k.beam([3 + i * 3, 6.5 - i * 0.18, -1.2], [4.5 + i * 3, 6.4 - i * 0.18, 1.2], 0.1, T(0xff9f1c), { outline: 0 });
    k.box(18, 0.4, 1.6, T(DARK), 11, 5.2, 0, { outline: 0.03 });
    k.solid(6.5, 4, 5, -1, 0);
    k.solid(9, 1, 1.4, 11, 0, 0, 5.3);
    const wheel = part(YEL, (q) => {
      q.add(new THREE.TorusGeometry(4.6, 0.35, 6, 24), T(YEL), 0, 0, 0, { outline: 0.05 });
      q.add(new THREE.TorusGeometry(2.0, 0.25, 6, 16), T(0xff9f1c), 0, 0, 0, { outline: 0.03 });
      for (let i = 0; i < 10; i++) {
        const a = (i / 10) * TAU;
        q.beam([Math.cos(a) * 2, Math.sin(a) * 2, 0], [Math.cos(a) * 4.5, Math.sin(a) * 4.5, 0], 0.16, T(YEL), { outline: 0 });
        q.add(new THREE.BoxGeometry(1.5, 1.2, 1.6), T(DARK), Math.cos(a) * 5.1, Math.sin(a) * 5.1, 0, { rz: a + 0.6, outline: 0.04 });
        q.add(new THREE.ConeGeometry(0.18, 0.5, 4), T(LIGHT), Math.cos(a + 0.25) * 5.8, Math.sin(a + 0.25) * 5.8, 0, { rz: a - Math.PI / 2 + 0.3, outline: 0 });
      }
      q.cyl(0.6, 0.6, 2.6, 10, T(DARK), 0, -1.3, 0, { rx: Math.PI / 2, outline: 0.03 });
    });
    wheel.userData.tick = (o, dt) => { o.rotation.z -= dt * 0.7; };
    k.dyn(wheel, 21, 5.6, 0);
    k.at();
    // the heap
    k.at(-52, 66);
    // closed lathe mound, solid from every side
    k.add(new THREE.LatheGeometry([[15, 0], [13, 2.6], [9.5, 5.6], [5, 8], [1.5, 8.9], [0, 9]].map(([r, y]) => new THREE.Vector2(r, y)), 16), T(0x8a8296), 0, 0, 0, { outline: 0.12 });
    for (let i = 0; i < 9; i++) { const a = i * 0.7; k.add(new THREE.DodecahedronGeometry(1 + (i % 3) * 0.6, 0), T(0x6b6378), Math.cos(a) * (6 + i), 0.6, Math.sin(a) * (6 + i), { ry: a, outline: 0.04 }); }
    k.at();
    // stepped colliders following the mound
    for (const [r, y1] of [[14, 1.6], [11.5, 4], [8, 6.6], [4, 8.6]]) world.col(loc, { type: 'cyl', x: -52, z: 66, y0: -2, y1, r });
    // conveyor from the boom to the refinery
    conveyor(k, [[-30, 28], [-6, 22], [8, 12], [16, -20], [22, -34]], 4.6);
    // trading hall with roof ticker, flags, plaza sign
    cabin(k, -28, -58, 26, 14, 9, WHITE, -0.35, { roof: blue, trim: YEL, solar: true });
    k.at(-28, -58, -0.35);
    k.box(10, 3.2, 8, T(blue), 0, 9.8, 0, { outline: 0.06 });
    k.at();
    ticker(k, -28, 13.4, -58, 6, 2.6, 'HE-3 ▲ 412.70 | REGOLITH ▼ 3.15 | DEUTERIUM ▲ 88.20 | ICE ▲ 19.95 | ANTIMATTER ▼ 9,999.00 | PIRATE RISK ▲ HIGH');
    k.at(-28, -58);
    k.cyl(0.25, 0.3, 6, 6, T(DARK), 0, 16.2, 0, { outline: 0.03 });
    k.blinker(0, 22.5, 0, 0x2ec4ff, 0.4);
    k.at(-18, -38, -0.35);
    k.sign('HE-3 EXCHANGE', 0, 0, { w: 14, y: 5, fg: '#2ec4ff' });
    k.at();
    k.flag(-44, -44, 12, blue);
    k.flag(-12, -72, 12, 0x7dff6a);
    // glowing canister racks by the pad
    for (const [rx, rz, ry] of [[40, 36, 0.6], [48, 26, 0.6]]) {
      k.at(rx, rz, ry);
      k.box(9, 0.4, 2.4, T(DARK), 0, 0, 0, { outline: 0.03 });
      for (const s of [-1, 1]) k.box(9, 0.2, 0.2, T(YEL), 0, 2.4, s * 1.1, { outline: 0 });
      for (let i = 0; i < 6; i++) for (const s of [-0.5, 0.5]) {
        k.cyl(0.42, 0.42, 1.8, 10, T(LIGHT), -3.75 + i * 1.5, 0.4, s, { outline: 0.02 });
        k.ring(0.44, 0.08, G(0x7dff6a), -3.75 + i * 1.5, 1.3, s);
      }
      k.solid(4.6, 1.2, 1.3, 0, 0);
      k.at();
    }
    // tower crane, site office, floodlights
    towerCrane(k, -50, -18, 30, 26, YEL, { speed: 0.1, phase: 0.6 });
    cabin(k, -64, -46, 16, 8, 5, 0x8a8aa0, Math.atan2(64, 46), { trim: blue });
    floodMast(k, 26, 22, 14); floodMast(k, -24, -24, 14); floodMast(k, 50, -60, 14); floodMast(k, -60, 20, 14);
    // site clutter
    for (const [x, z, c] of [[8, 34, 0x9a6a3a], [10, 36.5, 0x4f5a42], [6, 37.5, 0x9a6a3a]]) crate(k, x, 0, z, 1.4, c, x * 0.3);
    world.pad(loc, 70, 50, 12);
  });
}

// Sawtooth trade hall (the Exchange's bonded market, east of the plaza): plinth, white walls, faction band,
// sawtooth roof glazed toward -x (the plaza), three glass doors there under the name, three loading doors at the back.
// w across x, d along z.
function tradeHall(k, x, z, w, d, trim, name = 'TRADE HALL') {
  const H = 7, teeth = 4, tw = w / teeth, rise = 3.2;
  k.at(x, z);
  k.box(w + 1.2, 0.6, d + 1.2, T(CONC), 0, 0, 0, { outline: 0.08 });
  k.box(w, H, d, T(WHITE), 0, 0.6, 0, { outline: 0.14 });
  k.box(w + 0.12, 0.6, d + 0.12, T(trim), 0, 5.4, 0, { outline: 0.03 });
  // roof: sawtooth profile across x, extruded along z
  const pts = [new THREE.Vector2(-w / 2, 0)];
  for (let i = 0; i < teeth; i++) { const x0 = -w / 2 + i * tw; pts.push(new THREE.Vector2(x0, rise), new THREE.Vector2(x0 + tw, 0)); }
  k.add(new THREE.ExtrudeGeometry(new THREE.Shape(pts), { depth: d, bevelEnabled: false }).translate(0, 0, -d / 2), T(0xd8d4e8), 0, 0.6 + H, 0, { outline: 0.1 });
  for (let i = 0; i < teeth; i++) k.box(0.16, rise - 0.7, d - 2, G(0xbfe9ff), -w / 2 + i * tw + 0.1, 0.6 + H + 0.35, 0, { outline: 0 });
  // -x: three bronze-framed glass doors; +x: three loading doors
  for (const dz of [-d / 4, 0, d / 4]) {
    k.box(0.4, 5.2, 5.2, T(0x8a5a3a), -w / 2 - 0.1, 0.6, dz, { outline: 0.04 });
    k.box(0.2, 4.4, 4.4, G(0xbfe9ff), -w / 2 - 0.3, 1.0, dz, { outline: 0 });
    k.box(0.4, 4.6, 6, T(0x4e4a60), w / 2 + 0.1, 0.6, dz, { outline: 0.04 });
    for (let j = 0; j < 3; j++) k.box(0.1, 0.25, 6, T(YEL), w / 2 + 0.36, 1.2 + j * 1.5, dz, { outline: 0 });
    k.box(0.4, 0.5, 6.4, T(trim), w / 2 + 0.1, 5.2, dz, { outline: 0.02 });
  }
  k.text(name, -w / 2 - 0.35, 0.6 + H - 0.9, 0, -Math.PI / 2, 14, { fg: '#2ec4ff', bg: '#0d1a33', back: false, off: 0.03 });
  k.solid(w / 2 + 0.6, (0.6 + H + rise) / 2, d / 2 + 0.6, 0, 0);
  k.at();
}

// Plaza fountain (tools/blender/build_casino.py): basin, pedestal, bowl, stem and spigots baked; the centrepiece turns (`top`:
// the casino's 'chip', or the Meridian Exchange's 'dollar' in `accent`); ripples, curtain and jets are shaders (fountainFx.js).
// Colliders for basin, pedestal and stem. Settlement frame (k at the origin).
function fountain(k, x, z, { top = 'chip', accent = 0xff2e88 } = {}) {
  const F = casinoNode('fountain'), I = new THREE.Matrix4();
  const mat = (slot) => slotMat(casinoSlot(slot, accent));
  k.at(x, z);
  k.baked(F, mat, I);
  for (const n of F.kids) {
    if (n.role === 'spin') {
      if ((n.data.kind || 'chip') !== top) continue;
      const piece = part(0xffffff, (q) => q.baked(n, mat, I));
      piece.userData.spin = n.data.speed || 0.7;
      k.dyn(piece, n.pos.x, n.pos.y, n.pos.z);
    } else k.dyn(waterMesh(n), n.pos.x, n.pos.y, n.pos.z);
  }
  k.at();
  k.column(9.8, 1.05, x, z);
  k.column(2.7, 4.7, x, z);
  k.column(1.7, 9.2, x, z, 4.7);
}

// =============================================================================================
// Meridian Exchange, the trade HQ (docs/meridian-proposals/hub.md): the Halo, a glass tower inside a ring of live prices, on a
// round plaza; the shopping district south, the trade hall east, the lab dome west, the motor pool, and the logistics hub north
// (container yard, gantry, tower cranes, the transit pads). meridian.glb (tools/blender/build_meridian.py) holds the site and
// the Halo, with marks where the game builds what is its own: the tower cranes, gantry and crates, the garage, the lab dome,
// the trade hall and warehouses, the fountain, the transit pads, lamps, flood masts and flags. The tickers, names and quote
// boards are canvas, with the live market.
// =============================================================================================
const meridianMat = (slot) => slotMat(meridianSlot(slot));
export function buildMeridianHub(world, loc) {
  const site = meridianModel('site'), centre = meridianModel('centre');
  const blue = 0x2ec4ff, I = new THREE.Matrix4();
  const marks = (role) => [...site.kids(role), ...centre.kids(role)];
  const pads = [];
  settle(world, loc, 4409, (k) => {
    k.floorCols = true; // (the plinths, steps and the yard's slab)
    for (const M of [site, centre]) {
      k.baked(M.root, meridianMat, I);
      bakeCols(k, M.cols);
    }
    for (const n of marks('spin')) {
      const piece = part(0xffffff, (q) => q.baked(n, meridianMat, I));
      piece.userData.spin = 0.35;
      k.dyn(piece, n.pos.x, n.pos.y, n.pos.z);
    }
    for (const n of marks('dish')) k.dishHead(n.pos.x, n.pos.y, n.pos.z, n.data.rim, 'meridian', { az: n.data.az || 0, el: n.data.el ?? -0.5 });
    for (const n of marks('blinker')) k.blinker(n.pos.x, n.pos.y, n.pos.z, 0xff2a4a, n.data.r || 0.5);
    for (const n of marks('sign')) {
      const d = n.data, ry = d.yaw || 0;
      k.text(d.text, n.pos.x, n.pos.y + d.h / 2, n.pos.z, ry, d.w * 0.94, { fg: '#2ec4ff', bg: '#0d1a33', back: false, off: 0.03 });
    }
    // the live prices: every ticker (the centrepiece's and the kiosks') and the quote boards repaint as the market moves
    const live = [];
    for (const n of marks('ticker')) {
      const d = n.data;
      live.push(ticker(k, n.pos.x, n.pos.y, n.pos.z, d.r, d.h, tickerText(), { fg: '#ffd23f', speed: d.speed || 0.014 }));
    }
    marks('quotes').forEach((n, i) => live.push(quoteBoard(k, n, i)));
    if (live.length) {
      const drum = live[0], scroll = drum.userData.tick;
      let seen = market.version;
      drum.userData.tick = (o, dt, t) => {
        scroll(o, dt, t);
        market.update(t);
        if (market.version !== seen) { seen = market.version; for (const l of live) l.userData.retext(tickerText()); }
      };
    }
    // the logistics hub: today's yard (its slab is the model's), crates, gantry and tower cranes
    const freight = (f) => f.split(',');
    for (const n of marks('crates')) cargoStack(k, n.pos.x, n.pos.z, n.data.n, freight(n.data.f), n.data.yaw || 0, n.pos.y);
    for (const n of marks('gantry')) gantryCrane(k, n.pos.x, n.pos.z, YEL, { speed: n.data.speed, phase: n.data.phase, travel: n.data.travel, lane: n.data.lane, faction: 'meridian' });
    for (const n of marks('crane')) towerCrane(k, n.pos.x, n.pos.z, n.data.h, n.data.jib, YEL, { speed: n.data.speed, phase: n.data.phase });
    for (const n of marks('mast')) floodMast(k, n.pos.x, n.pos.z, n.data.h || 14);
    for (const n of marks('warehouse')) warehouse(k, n.pos.x, n.pos.z, n.data.w, n.data.d, n.data.h, LIGHT, n.data.yaw || 0, blue);
    // the motor pool: today's garage at its fixed spot (its road to the ring is traffic.js's), in the model's fenced compound
    const GA = GARAGE_AT;
    garage(k, GA.x, GA.z, GA.yaw, [true, false, true], 'main');
    loc.garage = { ...GA, bay: 2 };
    (loc.keep ||= []).push({ x: GA.x + 3 * Math.cos(GA.yaw) - 5.5 * Math.sin(GA.yaw), z: GA.z - 3 * Math.sin(GA.yaw) - 5.5 * Math.cos(GA.yaw), r: 36 });
    // today's trade hall, lab dome and fountain
    for (const n of marks('hall')) tradeHall(k, n.pos.x, n.pos.z, n.data.w, n.data.d, blue);
    for (const n of marks('dome')) keplerDome(k, 'B', n.pos.x, n.pos.z, n.data.r, n.data.yaw || 0, blue);
    for (const n of marks('fountain')) fountain(k, n.pos.x, n.pos.z, { top: 'dollar', accent: blue });
    for (const n of marks('lamp')) k.lamp(n.pos.x, n.pos.z, n.data.h || 8);
    // the streets in from the ring road (traffic.js joins each to the ring), and the ground kept clear
    for (const n of marks('street')) (loc.paved ||= []).push({ x0: n.data.x0, z0: n.data.z0, x1: n.data.x1, z1: n.data.z1, ring: true });
    for (const n of marks('keep')) (loc.keep ||= []).push({ x: n.pos.x, z: n.pos.z, r: n.data.r });
    for (const n of marks('leader')) loc.leaderSpot = { x: n.pos.x, z: n.pos.z, yaw: n.data.yaw || 0 };
    for (const n of marks('pad')) pads.push(n);
    for (const n of marks('flag')) world.flag(loc, n.pos.x, n.pos.z, [blue, 0xffffff, blue], n.data.h || 20);
  });
  // the transit pads beside the yard: the Exchange's lines land on these (traffic.js buildFlights, loc.transitPads)
  for (const n of pads) {
    const rec = world.pad(loc, n.pos.x, n.pos.z, n.data.r, n.data.kind === 'ship' ? 0xff9f1c : blue, false);
    rec.kind = n.data.kind;
    (loc.transitPads ||= []).push(rec);
  }
}

// A quote board's two faces (meridian.glb or helium.glb `quotes` mark: the board's foot, `w` by `h`, facing its `yaw`): four
// stocks a board (more on a tall one), starting from the i-th, each with its price and the session's move, green up and red down.
function quoteBoard(k, n, i) {
  const { w, h, yaw = 0 } = n.data;
  const c = document.createElement('canvas');
  c.width = 512; c.height = Math.round((512 * (h - 0.4)) / (w - 0.6));
  const g = c.getContext('2d');
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  const paint = () => {
    g.fillStyle = '#0d1a33'; g.fillRect(0, 0, c.width, c.height);
    const rows = Math.max(4, Math.min(8, Math.round(c.height / (c.width / 4.5)))), rh = c.height / rows, list = market.stocks;
    g.font = pixelFont(Math.floor(Math.min(rh * 0.55, c.width / 11.5)));
    g.textBaseline = 'middle';
    for (let r = 0; r < rows; r++) {
      const s = list[(i * rows + r) % list.length], y = rh * (r + 0.5);
      g.fillStyle = '#ffd23f'; g.textAlign = 'left'; g.fillText(s.sym, 14, y);
      g.fillStyle = s.change >= 0 ? '#7dff6a' : '#ff3b5c'; g.textAlign = 'right';
      g.fillText(`${s.change >= 0 ? '▲' : '▼'} ${s.price.toFixed(2)}`, c.width - 14, y);
    }
    tex.needsUpdate = true;
  };
  paint();
  const geo = new THREE.PlaneGeometry(w - 0.6, h - 0.4), mat = new THREE.MeshBasicMaterial({ map: tex });
  const board = new THREE.Group();
  for (const s of [1, -1]) {
    const m = new THREE.Mesh(geo, mat);
    m.position.set(0, h / 2, s * 0.32);
    if (s < 0) m.rotation.y = Math.PI;
    board.add(m);
  }
  board.userData.retext = paint;
  k.dyn(board, n.pos.x, n.pos.y, n.pos.z, yaw);
  return board;
}

// =============================================================================================
// PROPOSAL (docs/helium-proposals): the Helium-3 Exchange rebuilt as a Meridian works, built with ?helium=a ("Ledger") or
// ?helium=b ("Holder"), the office's two drafts (world.js buildMine). helium.glb (tools/blender/build_helium.py) holds the
// works, the drive and the plaza, and both offices, with marks where the game builds its own: the tower crane, the crates,
// the transit pads, lamps, flood masts and flags. The bucket wheel turns, the drill pumps, ore rides the conveyor; the ticker,
// the names and the quote boards are canvas, with the live market.
// =============================================================================================
const heliumMat = (slot) => slotMat(heliumSlot(slot));
export function buildHeliumHub(world, loc, draft) {
  const site = heliumModel('site'), office = heliumModel(`office_${draft}`);
  const blue = 0x2ec4ff, I = new THREE.Matrix4();
  const marks = (role) => [...site.kids(role), ...office.kids(role)];
  const pads = [];
  settle(world, loc, 3301, (k) => {
    k.floorCols = true; // (the plinths, the yard's slab, the car park, the drill floor)
    for (const M of [site, office]) {
      k.baked(M.root, heliumMat, I);
      bakeCols(k, M.cols);
    }
    // the bucket wheel turns about its axle (the pivot's x, turned by its yaw); the drill string pumps and turns
    for (const n of marks('wheel')) {
      const piece = part(0xffffff, (q) => q.baked(n, heliumMat, I));
      const yaw = n.data.yaw || 0, axis = new THREE.Vector3(Math.cos(yaw), 0, -Math.sin(yaw)), w = n.data.speed || 0.7;
      piece.userData.tick = (o, dt, t) => o.quaternion.setFromAxisAngle(axis, -t * w);
      k.dyn(piece, n.pos.x, n.pos.y, n.pos.z);
    }
    for (const n of marks('drill')) {
      const piece = part(0xffffff, (q) => q.baked(n, heliumMat, I));
      const y0 = n.pos.y, travel = n.data.travel || 9;
      piece.userData.tick = (o, dt, t) => { o.position.y = y0 + travel * (0.5 + 0.5 * Math.sin(t * 0.5)); o.rotation.y += dt * 2.5; };
      k.dyn(piece, n.pos.x, n.pos.y, n.pos.z);
    }
    for (const n of marks('belt')) oreLumps(k, n.data.pts.split(';').map((s) => s.split(',').map(Number)));
    for (const n of marks('blinker')) k.blinker(n.pos.x, n.pos.y, n.pos.z, 0xff2a4a, n.data.r || 0.5);
    for (const n of marks('sign')) {
      const d = n.data;
      k.text(d.text, n.pos.x, n.pos.y + d.h / 2, n.pos.z, d.yaw || 0, d.w * 0.94, { fg: '#2ec4ff', bg: '#0d1a33', back: false, off: 0.03 });
    }
    // the live prices: the Holder's ticker and the quote boards repaint as the market moves
    const live = [];
    for (const n of marks('ticker')) live.push(ticker(k, n.pos.x, n.pos.y, n.pos.z, n.data.r, n.data.h, tickerText(), { fg: '#ffd23f', speed: n.data.speed || 0.014 }));
    marks('quotes').forEach((n, i) => live.push(quoteBoard(k, n, i)));
    if (live.length) {
      const lead = live[0], own = lead.userData.tick;
      let seen = market.version;
      lead.userData.tick = (o, dt, t) => {
        if (own) own(o, dt, t);
        market.update(t);
        if (market.version !== seen) { seen = market.version; for (const l of live) l.userData.retext(tickerText()); }
      };
    }
    const freight = (f) => f.split(',');
    for (const n of marks('crates')) cargoStack(k, n.pos.x, n.pos.z, n.data.n, freight(n.data.f), n.data.yaw || 0, n.pos.y);
    for (const n of marks('crane')) towerCrane(k, n.pos.x, n.pos.z, n.data.h, n.data.jib, YEL, { speed: n.data.speed, phase: n.data.phase });
    for (const n of marks('mast')) floodMast(k, n.pos.x, n.pos.z, n.data.h || 14);
    for (const n of marks('lamp')) k.lamp(n.pos.x, n.pos.z, n.data.h || 8);
    for (const n of marks('street')) (loc.paved ||= []).push({ x0: n.data.x0, z0: n.data.z0, x1: n.data.x1, z1: n.data.z1, ring: true });
    for (const n of marks('keep')) (loc.keep ||= []).push({ x: n.pos.x, z: n.pos.z, r: n.data.r });
    for (const n of marks('pad')) pads.push(n);
    for (const n of marks('flag')) world.flag(loc, n.pos.x, n.pos.z, [blue, 0x7dff6a, blue], n.data.h || 18);
    // the lively works: the slots the stackers and the gantry move containers between, the vehicles on their loops, the
    // pit stop's machines and the truck in the shop
    const slots = {};
    for (const n of marks('slot')) {
      const d = n.data, yaw = d.yaw || 0, top = n.pos.y + d.n * CARGO_BOX.h;
      if (d.n) cargoStack(k, n.pos.x, n.pos.z, d.n, freight(d.f), yaw, n.pos.y);
      const box = makeCargoBox({ faction: freight(d.f)[d.n % freight(d.f).length] }).root;
      box.visible = !!d.full;
      k.dyn(box, n.pos.x, top, n.pos.z, yaw);
      slots[d.id] = { box, top, x: n.pos.x, z: n.pos.z, yaw };
    }
    for (const n of marks('mover')) k.dyn(heliumMover(n.data, slots), 0, 0, 0);
    const pit = marks('pit')[0];
    if (pit) pitWorks(k, loc, pit.data, marks('arm'), marks('gantry')[0], slots);
    for (const n of marks('truck')) {
      const r = heliumRig('truck'), yaw = n.data.yaw || 0;
      if (r.load) r.load.visible = false;
      k.dyn(r.root, n.pos.x, n.pos.y, n.pos.z, yaw);
      k.solid(2.4, 2.6, 5.0, n.pos.x, n.pos.z, yaw, n.pos.y);
    }
  });
  for (const n of marks('solar')) world.solarField(loc, n.pos.x, n.pos.z, n.data.rows, n.data.cols, n.data.yaw || 0);
  // the transit pads south of the works: the Exchange's lines land on these (traffic.js buildFlights, loc.transitPads)
  for (const n of pads) {
    const rec = world.pad(loc, n.pos.x, n.pos.z, n.data.r, n.data.kind === 'ship' ? 0xff9f1c : blue, false);
    rec.kind = n.data.kind;
    (loc.transitPads ||= []).push(rec);
  }
}

// A vehicle of helium.glb (`stacker` or `truck`) as nested groups: its static parts, and a group per moving pivot (lift,
// spreader, box, load), returned by role.
function heliumRig(name) {
  const M = heliumModel(name), I = new THREE.Matrix4(), out = {};
  const make = (n) => {
    const g = new THREE.Group();
    g.add(part(0xffffff, (q) => q.baked(n, heliumMat, I)));
    for (const c of n.kids) {
      if (c.role === 'col') continue;
      const cg = make(c);
      cg.position.copy(c.pos);
      g.add(cg);
      out[c.role] = cg;
    }
    return g;
  };
  out.root = make(M.root);
  return out;
}

// The pit stop's machines (helium_plan.py pit; traffic.js pitLane drives the land-trains round it). `loc.pit` carries
// the circuit (pts, place frame), its two stops (spots) and the trailers' distances behind the tractor; traffic.js adds the
// stops' records (stops: `at` the train standing there) and asks `busy(i, v)` before a train leaves stop i. At the north
// stop the loading rack's arms swing down over the tank cars, fill them a while and swing up; at the south stop the gantry
// lifts each container trailer's box off into an empty slot of its row and sets a full slot's box on. Only while the
// place is active (its ticks run): away from it nothing waits, and work left half done is put right when it is next seen.
const ARM_UP = -1.1, ARM_RATE = 0.6, FILL_T = 8; // an arm's stowed turn about its hinge (rad), its swing (rad/s), filling (s)
const GANTRY_RUN = 2.5, TROLLEY_RUN = 2.0, HOIST = 2.5, GANTRY_SET = 0.8; // travel, trolley, hoist (m/s), pause to latch (s)
const GANTRY_CLEAR = 6.2; // a held box's base while it moves: over the trains (about 5 m) and the row
const TRAILER_BOX_Y = 1.82; // a cargo trailer's deck top: its box stands here (build_landtrain.py container_frame)
function pitWorks(k, loc, data, armNodes, gn, slots) {
  const pairs = (s) => s.split(';').map((q) => q.split(',').map(Number));
  const pts = pairs(data.pts), spots = pairs(data.stops), behind = String(data.trailers).split(',').map(Number);
  const P = (loc.pit = { pts, spots, stops: null, busy: () => false });
  // each stop's heading along the circuit, so trailer j stands behind[j] back from the stop
  const heading = spots.map(([x, z]) => {
    let bi = 0, bd = Infinity;
    pts.forEach(([px, pz], i) => { const d = (px - x) ** 2 + (pz - z) ** 2; if (d < bd && i < pts.length - 1) { bd = d; bi = i; } });
    const dx = pts[bi + 1][0] - pts[bi][0], dz = pts[bi + 1][1] - pts[bi][1], l = Math.hypot(dx, dz);
    return [dx / l, dz / l];
  });
  const trailerAt = (i, j) => [spots[i][0] - heading[i][0] * behind[j], spots[i][1] - heading[i][1] * behind[j]];
  const standing = (i) => { const st = P.stops && P.stops[i], v = st && st.at; return v && v.state === 'stop' && v.goal === st ? v : null; };
  const site = k.root, I = new THREE.Matrix4(), _p = new THREE.Vector3();

  // the arms: a piece each, swung about its hinge's x (turned by its yaw); `v` the train it is filling
  const arms = armNodes.map((n) => {
    const piece = part(0xffffff, (q) => q.baked(n, heliumMat, I));
    const yaw = n.data.yaw || 0;
    const a = { piece, x: n.pos.x, axis: new THREE.Vector3(Math.cos(yaw), 0, -Math.sin(yaw)), angle: ARM_UP, fill: 0, v: null };
    k.dyn(piece, n.pos.x, n.pos.y, n.pos.z);
    piece.quaternion.setFromAxisAngle(a.axis, ARM_UP);
    return a;
  });
  let filling = null;
  const tickArms = (dt) => {
    const v = standing(0);
    if (v && v !== filling) {
      v.trailers.forEach((t, j) => {
        if (t.kind !== 'tank') return;
        const [x] = trailerAt(0, j), a = arms.find((q) => Math.abs(q.x - x) < 2);
        if (a) { a.v = v; a.fill = FILL_T; }
      });
    }
    filling = v;
    for (const a of arms) {
      if (a.v && a.v !== v) a.v = null; // (it left half filled: wrecked, or the place went quiet)
      const want = a.v && a.fill > 0 ? 0 : ARM_UP;
      a.angle += Math.sign(want - a.angle) * Math.min(Math.abs(want - a.angle), ARM_RATE * dt);
      if (a.v && a.angle === 0) a.fill -= dt;
      if (a.v && a.fill <= 0 && a.angle === ARM_UP) a.v = null;
      a.piece.quaternion.setFromAxisAngle(a.axis, a.angle);
    }
  };

  const G = gn ? pitGantry(k, gn) : null;
  // a trailer's box: the one the gantry set on it before (`cargoBox`), or its own (the model's `box` pivot)
  const deck = (t, off) => {
    const d = t.decks[0];
    if (!d) return;
    if (!d.boxed) d.boxed = { hy: d.hy, y: d.y }; // (the standable box with a container on: to its roof)
    if (off) { d.hy = TRAILER_BOX_Y / 2; d.y = TRAILER_BOX_Y / 2; } else { d.hy = d.boxed.hy; d.y = d.boxed.y; }
  };
  const takeOff = (t, faction) => {
    let box = t.cargoBox;
    if (box) t.cargoBox = null;
    else { box = makeCargoBox({ faction }).root; if (t.box) t.box.visible = false; }
    deck(t, true);
    return box;
  };
  const setOn = (t, box) => {
    if (!box) { if (t.box) t.box.visible = true; deck(t, false); return; } // (it had nothing to set on: the trailer keeps its own)
    t.root.add(box);
    box.position.set(0, TRAILER_BOX_Y, 0);
    box.rotation.set(0, 0, 0);
    t.cargoBox = box;
    deck(t, false);
  };
  const putInSlot = (s, box) => {
    if (!box) return;
    if (s.box) s.box.removeFromParent();
    site.add(box);
    box.position.set(s.x, s.top, s.z);
    box.rotation.set(0, s.yaw, 0);
    box.visible = true;
    s.box = box;
  };
  const row = G ? Object.values(slots).filter((s) => Math.abs(s.z - G.z) < 12 && s.x >= G.x0 - 1 && s.x <= G.x1 + 1) : [];
  const full = (s) => s.box && s.box.visible;
  let working = null, open = null, idleT = 0; // the train at the south stop being worked, the trailer whose box is off
  const tickGantry = (dt) => {
    const v = standing(1);
    if (working && v !== working) {
      // it left mid-swap: its trailer keeps its own box, and what the gantry holds goes back to the row
      G.jobs = G.jobs.filter((j) => j.v !== working);
      if (G.cur && G.cur.v === working) G.cur = null;
      if (open) { if (open.box) open.box.visible = true; open.cargoBox = null; deck(open, false); open = null; }
      if (G.carry) G.jobs.unshift({ v: null, at: () => row.find((s) => !full(s)), act: (s) => { if (G.carry) putInSlot(s, G.release()); } });
      working = null;
    }
    if (v && v !== working && !G.jobs.length) {
      working = v;
      const y = site.worldToLocal(_p.copy(v.pos)).y + TRAILER_BOX_Y;
      v.trailers.forEach((t, j) => {
        if (t.kind !== 'cargo') return;
        const [x, z] = trailerAt(1, j);
        let into = null;
        G.jobs.push(
          { v, at: () => ({ x, z, y }), act: () => { G.hold(takeOff(t, v.faction)); open = t; } },
          { v, at: () => (into = row.find((s) => !full(s))), act: (s) => putInSlot(s, G.release()) },
          { v, at: () => row.find((s) => full(s) && s !== into), act: (s) => { G.hold(s.box); s.box = null; } },
          { v, at: () => ({ x, z, y }), act: () => { setOn(t, G.release()); open = null; } },
        );
      });
    }
    // idle a while: move a box along the row
    idleT = G.jobs.length || G.cur ? 0 : idleT + dt;
    if (idleT > 14 && row.some(full) && row.some((s) => !full(s))) {
      idleT = 0;
      let from = null;
      G.jobs.push(
        { v: null, at: () => (from = row.filter(full)[Math.floor(Math.random() * row.filter(full).length)]), act: (s) => { G.hold(s.box); s.box = null; } },
        { v: null, at: () => row.filter((s) => !full(s) && s !== from)[0] || from, act: (s) => putInSlot(s, G.release()) },
      );
    }
    G.step(dt);
  };
  P.arms = arms; P.gantry = G; // (for a look from the console)
  P.busy = (i, v) => {
    if (!loc.active) return false;
    return i === 0 ? arms.some((a) => a.v === v) : !!G && (G.jobs.some((j) => j.v === v) || (G.cur && G.cur.v === v));
  };
  const driver = G ? G.body : new THREE.Group();
  const own = driver.userData.tick;
  driver.userData.tick = (o, dt, t) => {
    if (own) own(o, dt, t);
    tickArms(dt);
    if (G) tickGantry(dt);
  };
  if (!G) k.dyn(driver, 0, 0, 0);
}

// The pit stop's gantry (build_gantry.py) at its mark, on rails along x over the south bay and its row: travel x0..x1
// (place frame), the trolley across. It works a queue of jobs ({ v, at() -> where, act(where) }): up till a held box
// clears the trains, across to `at`, down till it (or the spreader) meets the container's base there (y), act, next.
// `hold` / `release` the box.
function pitGantry(k, gn) {
  const C = gantryModel(), color = YEL, faction = 'meridian';
  const mat = (slot) => slotMat(craneSlot(slot, color, faction));
  const piece = (node) => part(color, (q) => {
    const walk = (n, m) => {
      q.baked(n, mat, m);
      for (const c of n.kids) if (c.role === 'load') walk(c, nodeMatrix(c, m));
    };
    walk(node, new THREE.Matrix4());
  });
  const body = piece(C.root);
  for (const b of C.blinkers) body.add(blinkLamp(b, 0.3));
  const trolley = piece(C.trolley), cable = piece(C.cable), hook = piece(C.hook);
  for (const [o, n] of [[trolley, C.trolley], [cable, C.cable], [hook, C.hook]]) o.position.copy(n.pos);
  trolley.add(cable, hook);
  body.add(trolley);
  const drop = C.hook.data.drop || 8.9, top = C.trolley.pos.y + C.hook.pos.y; // (hook origin to a held box's base)
  const ropeMin = 1.5, ropeFor = (y) => Math.max(ropeMin, top - drop - y), ropeUp = ropeFor(GANTRY_CLEAR);
  const G = {
    body, z: gn.pos.z, x0: gn.data.x0, x1: gn.data.x1, jobs: [], cur: null, carry: null,
    x: (gn.data.x0 + gn.data.x1) / 2, tz: 0, rope: ropeUp, phase: '', wait: 0, where: null,
    hold(box) { if (G.carry) G.carry.removeFromParent(); box.removeFromParent(); hook.add(box); box.position.set(0, -drop, 0); box.rotation.set(0, Math.PI / 2, 0); box.visible = true; G.carry = box; },
    release() { const b = G.carry; G.carry = null; if (b) b.removeFromParent(); return b; },
  };
  const toward = (a, b, r) => a + Math.sign(b - a) * Math.min(Math.abs(b - a), r);
  G.step = (dt) => {
    if (!G.cur) {
      const j = G.jobs.shift();
      if (!j) return;
      const w = j.at();
      if (!w) return; // (nowhere to do it: dropped)
      G.cur = j; G.where = w; G.phase = 'up';
    }
    const w = G.where;
    if (G.phase === 'up') { G.rope = toward(G.rope, Math.min(G.rope, ropeUp), HOIST * dt); if (G.rope <= ropeUp) G.phase = 'run'; }
    else if (G.phase === 'run') {
      G.x = toward(G.x, Math.min(G.x1, Math.max(G.x0, w.x)), GANTRY_RUN * dt);
      G.tz = toward(G.tz, w.z - G.z, TROLLEY_RUN * dt);
      if (G.x === Math.min(G.x1, Math.max(G.x0, w.x)) && G.tz === w.z - G.z) G.phase = 'down';
    } else if (G.phase === 'down') {
      const r = ropeFor(w.y ?? w.top);
      G.rope = toward(G.rope, r, HOIST * dt);
      if (G.rope === r) { G.phase = 'set'; G.wait = GANTRY_SET; }
    } else if ((G.wait -= dt) <= 0) {
      G.cur.act(w);
      G.cur = null;
    }
  };
  body.userData.tick = () => {
    body.position.x = G.x;
    trolley.position.z = C.trolley.pos.z + G.tz;
    cable.scale.y = G.rope;
    hook.position.y = C.hook.pos.y - G.rope;
  };
  k.dyn(body, G.x, 0, G.z);
  return G;
}

// A helium.glb vehicle driven round its mark's closed loop (helium_plan.py mover): `pts` "x,z,F|R,wait,act;..." (F drives
// forward into the point, R backs into it), `speed` m/s, `phase` (0..1 of the round). At a stop the stacker lowers its
// boom to the slot and back, taking the box there or setting its own down halfway (act slot:<id>); the truck fills (load)
// or tips its bed and empties (dump).
const STACK_HEEL = 3.4, STACK_BOOM = 8.6, STACK_CARRY = -0.28, STACK_HANG = 4.2;
function heliumMover({ model, pts, speed = 3, phase = 0 }, slots) {
  const rig = heliumRig(model);
  const P = pts.split(';').map((s) => { const [x, z, dir, wait, act] = s.split(','); return { x: +x, z: +z, rev: dir === 'R', wait: +wait, act }; });
  const legs = P.map((p, i) => {
    const a = P[(i + P.length - 1) % P.length], dx = p.x - a.x, dz = p.z - a.z, len = Math.hypot(dx, dz);
    return { a, b: p, len, yaw: Math.atan2(dx, dz) + (p.rev ? Math.PI : 0) };
  });
  const T = legs.reduce((s, l) => s + l.len / speed + l.b.wait, 0);
  const box = model === 'stacker' ? makeCargoBox({ faction: 'meridian' }).root : null;
  if (box) { box.position.y = -CARGO_BOX.h; box.rotation.y = Math.PI / 2; rig.box.add(box); box.visible = false; }
  if (rig.load) rig.load.visible = false;
  const st = { carry: false, full: false, done: '' };
  const tri = (u) => (u < 0.4 ? u / 0.4 : u > 0.6 ? (1 - u) / 0.4 : 1);
  let yaw = legs[0].yaw;
  rig.root.userData.tick = (o, dt, t) => {
    let tau = (t + phase * T) % T, cycle = Math.floor((t + phase * T) / T), i = 0;
    for (; i < legs.length; i++) {
      const L = legs[i], drive = L.len / speed;
      if (tau < drive + L.b.wait) break;
      tau -= drive + L.b.wait;
    }
    const L = legs[Math.min(i, legs.length - 1)], drive = L.len / speed;
    let pitch = model === 'stacker' ? STACK_CARRY : 0;
    if (tau < drive) {
      const f = tau / drive;
      o.position.set(L.a.x + (L.b.x - L.a.x) * f, 0, L.a.z + (L.b.z - L.a.z) * f);
    } else {
      o.position.set(L.b.x, 0, L.b.z);
      const u = Math.min(1, (tau - drive) / Math.max(0.01, L.b.wait)), act = L.b.act || '';
      if (act.startsWith('slot:') && slots[act.slice(5)]) {
        const s = slots[act.slice(5)], low = -Math.asin(Math.min(1, Math.max(-1, (s.top + STACK_HANG - STACK_HEEL) / STACK_BOOM)));
        pitch = STACK_CARRY + (low - STACK_CARRY) * tri(u);
        if (u >= 0.5 && st.done !== `${cycle}:${i}`) {
          st.done = `${cycle}:${i}`;
          if (st.carry) { st.carry = false; s.box.visible = true; } else if (s.box.visible) { s.box.visible = false; st.carry = true; }
        }
      } else if (act === 'dump') {
        pitch = -0.9 * tri(u);
        if (u >= 0.5) st.full = false;
      } else if (act === 'load' && u >= 0.5) st.full = true;
    }
    let d = L.yaw - yaw;
    d = Math.atan2(Math.sin(d), Math.cos(d));
    yaw += d * Math.min(1, dt * 2.5);
    o.rotation.y = yaw;
    if (rig.lift) rig.lift.rotation.x = pitch;
    if (rig.spreader) rig.spreader.rotation.x = -pitch;
    if (box) box.visible = st.carry;
    if (rig.load) rig.load.visible = st.full;
  };
  return rig.root;
}

// Ore riding a conveyor: lumps along a polyline of [x, y, z] (the belt's top), in the place's frame.
function oreLumps(k, pts, { n = 16, speed = 3, color = 0x6b6378 } = {}) {
  const segs = [];
  let total = 0;
  for (let i = 0; i < pts.length - 1; i++) {
    const a = new THREE.Vector3(...pts[i]), b = new THREE.Vector3(...pts[i + 1]), len = a.distanceTo(b);
    segs.push({ a, b, len, s0: total });
    total += len;
  }
  const lumps = new THREE.InstancedMesh(new THREE.DodecahedronGeometry(0.45, 0), T(color), n);
  lumps.castShadow = true;
  lumps.frustumCulled = false;
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), p = new THREE.Vector3(), sc = new THREE.Vector3();
  lumps.userData.tick = (o, dt, t) => {
    for (let i = 0; i < n; i++) {
      const s = (t * speed + (i / n) * total) % total;
      const sg = segs.find((g2) => s < g2.s0 + g2.len) || segs[segs.length - 1];
      p.lerpVectors(sg.a, sg.b, (s - sg.s0) / sg.len);
      p.y += 0.35;
      q.setFromEuler(e.set(i, i * 2.3, 0));
      sc.setScalar(0.7 + (i % 3) * 0.2);
      o.setMatrixAt(i, m4.compose(p, q, sc));
    }
    o.instanceMatrix.needsUpdate = true;
  };
  k.dyn(lumps, 0, 0, 0);
}

// outline-only shell for the gored shapes (draws nothing; only its ink hull shows)
let _inkShell = null;
const inkShell = () => (_inkShell ||= new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false }));

// =============================================================================================
// The Monolith's survey dig (the slab is world.buildMonolith): berm, floodlight tripods, scaffold, tents and generator, a laser
// theodolite, glyph lines in the dust, black shards circling it.
// =============================================================================================
export function dressMonolith(world, loc) {
  settle(world, loc, 7703, (k) => {
    const vio = 0xc77dff;
    // low ring berm, open on the approach side
    for (let i = 0; i < 38; i++) {
      const a = (i / 44) * TAU + 0.5;
      k.add(new THREE.SphereGeometry(3.2, 8, 5, 0, TAU, 0, Math.PI / 2), T(0x9a92a8), Math.cos(a) * 36, -0.7, Math.sin(a) * 36, { outline: 0.06 });
      k.sphere(3.2, Math.cos(a) * 36, -0.7, Math.sin(a) * 36);
    }
    // radiating glyph lines and two carved rings
    for (let i = 0; i < 16; i++) {
      const a = (i / 16) * TAU + 0.13;
      k.box(0.3, 0.04, 12 + (i % 3) * 4, G(vio), Math.cos(a) * 13, 0.03, Math.sin(a) * 13, { ry: -a + Math.PI / 2, outline: 0 });
    }
    k.ring(8.5, 0.15, G(vio), 0, 0.05, 0);
    k.ring(14, 0.1, G(vio), 0, 0.05, 0);
    // floodlight tripods aimed at the slab
    for (const a of [0.6, 1.9, 3.1, 4.2, 5.3]) {
      const x = Math.cos(a) * 22, z = Math.sin(a) * 22;
      k.at(x, z, Math.atan2(-x, -z));
      for (let j = 0; j < 3; j++) { const b = (j / 3) * TAU; k.beam([Math.sin(b) * 1.8, 0, Math.cos(b) * 1.8], [0, 7, 0], 0.08, T(DARK), { outline: 0.02 }); }
      k.box(1.8, 1.2, 1.1, T(LIGHT), 0, 7, 0, { rx: -0.3, outline: 0.04 });
      k.box(1.6, 1.0, 0.1, G(0xfffbe0), 0, 7.15, 0.57, { rx: -0.3, outline: 0 });
      k.at();
    }
    // scaffold tower beside the slab, platforms at half and full height
    k.at(7.6, -3.4);
    for (const [sx, sz] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) k.beam([sx * 1.7, 0, sz * 1.7], [sx * 1.7, 36, sz * 1.7], 0.11, T(YEL), { outline: 0.02 });
    for (let y = 4; y <= 36; y += 4) {
      for (const [a, b] of [[[-1.7, -1.7], [1.7, -1.7]], [[1.7, -1.7], [1.7, 1.7]], [[1.7, 1.7], [-1.7, 1.7]], [[-1.7, 1.7], [-1.7, -1.7]]]) k.beam([a[0], y, a[1]], [b[0], y, b[1]], 0.07, T(YEL), { outline: 0 });
      k.beam([-1.7, y - 4, -1.7], [1.7, y, -1.7], 0.05, T(DARK), { outline: 0 });
    }
    k.box(3.8, 0.2, 3.8, T(0x8a5a3a), 0, 36, 0, { outline: 0.03 });
    k.box(3.8, 0.2, 3.8, T(0x8a5a3a), 0, 18, 0, { outline: 0.03 });
    k.solid(1.9, 18.2, 1.9, 0, 0);
    k.at();
    // camp: two tents, site cabin, generator, crates, a theodolite beaming at the slab
    for (const [x, z, yaw, c] of [[-24, 13, 0.8, 0xff9f1c], [14, 27, 2.6, 0x2ec4ff]]) {
      k.at(x, z, yaw);
      k.add(prism(7, 5, 3.6), T(c), 0, 0, 0, { outline: 0.08 });
      k.box(0.1, 2.4, 1.8, T(0x2a2540), 3.55, 0, 0, { outline: 0 });
      k.box(0.4, 0.2, 0.1, G(WARM), 3.56, 2.6, 0, { outline: 0 });
      k.solid(3.5, 1.8, 2.5, 0, 0);
      k.at();
    }
    // site cabin with lit window, antenna, instrument bench
    k.at(-26, -14, 0.5 + Math.PI / 2);
    k.box(8, 3.2, 5, T(0xd8d4e8), 0, 0, 0, { outline: 0.08 });
    k.box(8.4, 0.3, 5.4, T(vio), 0, 3.2, 0, { outline: 0.03 });
    k.box(2.6, 1.0, 0.1, G(WARM), -1.5, 1.6, 2.52, { outline: 0 });
    k.box(1.1, 2.3, 0.1, T(0x2a2540), 2.2, 0, 2.52, { outline: 0 });
    k.beam([3, 3.5, -1.5], [3, 7.5, -1.5], 0.06, T(DARK), { outline: 0 });
    k.box(3.2, 0.9, 1.0, T(0x5b5870), -1.5, 0, 3.6, { outline: 0.03 });
    for (let j = 0; j < 3; j++) k.box(0.6, 0.5, 0.5, G([0x2ee6ff, vio, 0x7dff6a][j]), -2.6 + j * 1.1, 0.9, 3.6, { outline: 0 });
    k.solid(4, 1.6, 2.5, 0, 0);
    k.solid(1.6, 0.7, 0.5, -1.5, 3.6); // instrument bench
    k.at();
    for (const [x, z, c] of [[-15, 22, 0x9a6a3a], [-13.6, 20.2, 0x4f5a42], [-16.6, 20.6, 0x9a6a3a], [16, -22, 0x4f5a42], [17.4, -20.5, 0x9a6a3a]]) crate(k, x, 0, z, 1.1, c, x);
    k.at(-29, -3, 0.4);
    k.box(2.4, 1.6, 1.4, T(YEL), 0, 0, 0, { outline: 0.05 });
    k.cyl(0.15, 0.2, 1, 6, T(DARK), 0.7, 1.6, 0, { outline: 0.02 });
    k.solid(1.2, 0.8, 0.7, 0, 0);
    k.at();
    // survey stakes and tape
    for (let i = 0; i < 10; i++) {
      const a = (i / 10) * TAU + 0.2, b = ((i + 1) / 10) * TAU + 0.2, r = 18;
      k.cyl(0.08, 0.08, 1.2, 4, T(0xff9f1c), Math.cos(a) * r, 0, Math.sin(a) * r, { outline: 0.02 });
      if (i % 3 !== 2) k.beam([Math.cos(a) * r, 1.0, Math.sin(a) * r], [Math.cos(b) * r, 1.0, Math.sin(b) * r], 0.03, T(YEL), { outline: 0, seg: 3 });
    }
    k.at(18, 15);
    for (let j = 0; j < 3; j++) { const b = (j / 3) * TAU; k.beam([Math.sin(b) * 0.8, 0, Math.cos(b) * 0.8], [0, 1.6, 0], 0.05, T(DARK), { outline: 0 }); }
    k.box(0.6, 0.5, 0.8, T(0xff9f1c), 0, 1.6, 0, { outline: 0.03 });
    k.at();
    const beamLen = Math.hypot(18, 15) - 1.6;
    k.add(new THREE.CylinderGeometry(0.04, 0.04, beamLen, 4).rotateZ(Math.PI / 2), G(0xff2a4a), 9, 1.85, 7.5, { ry: Math.atan2(15, -18) + Math.PI, outline: 0 });
    k.at(-5, 33, Math.PI);
    k.sign('DO NOT TOUCH. SERIOUSLY.', 0, 0, { w: 10, y: 3, fg: '#c77dff' });
    k.at();
    // violet-edged black shards circling at varied heights and speeds
    for (let i = 0; i < 9; i++) {
      const shard = new THREE.Group();
      const s = new THREE.Mesh(new THREE.OctahedronGeometry(0.7 + (i % 3) * 0.4, 0), new THREE.MeshBasicMaterial({ color: 0x050308 }));
      s.scale.set(0.6, 1.8, 0.6);
      const edge = new THREE.Mesh(s.geometry, new THREE.MeshBasicMaterial({ color: vio, side: THREE.BackSide }));
      edge.scale.setScalar(1.15);
      s.add(edge);
      shard.add(s);
      const r = 8.5 + (i % 4) * 2.2, h = 5 + i * 3.3, w = (i % 2 ? 1 : -1) * (0.15 + (i % 3) * 0.08), ph = i * 0.7;
      shard.userData.tick = (o, dt, t) => {
        const a = ph + t * w;
        s.position.set(Math.cos(a) * r, h + Math.sin(t * 0.8 + i) * 0.8, Math.sin(a) * r);
        s.rotation.set(t * 0.5 + i, t * 0.7, 0);
      };
      k.dyn(shard, 0, 0, 0);
    }
  });
}

// Comms mast with a turning dish head on a boom, in `faction` paint.
export function commsMast(world, loc, k, x, z, h, color, faction) {
  k.at(x, z);
  k.box(3, 0.5, 3, T(CONC), 0, 0, 0, { outline: 0.03 });
  lattice(k, 0, 0, h, 1, 0.4, Math.round(h / 3.5), T(LIGHT), T(DARK), { r: 0.14 });
  k.blinker(0, h + 0.4, 0, 0xff2a4a, 0.35);
  k.column(1, h, 0, 0);
  k.box(0.5, 0.5, 0.5, T(color), 0, h * 0.75 - 0.25, 0, { outline: 0.02 });
  k.dishHead(0, h * 0.75, 0, 1.15, faction, { az: Math.PI, el: -0.7, spin: 0.25, arm: 1.7 });
  k.at();
}

// =============================================================================================
// Kepler towns (Tranquility, Aldrin, Kepler Civic Center, Twilight, Hertzsprung): laid out from keplerLayout.js (three
// layouts and the Civic Center's, docs/kepler-proposals) with the pieces of kepler.glb (tools/blender/build_kepler.py): the
// two hab domes, Earthrise Hall, raised modules, longhouses, stalls, greenhouses, the water tank, tunnels, and the ILMB
// quarter's shop units. The towns' lanes and courts are cleared regolith, walked, not driven; only the Civic Center's
// avenue is a road.
// =============================================================================================
const rad = (d) => (d * Math.PI) / 180;
let clearedMat = null;
// cleared ground: the ground's own grain and stones (moonSkins.js patchBermMaterial), a shade paler
const CLEARED = () => (clearedMat ||= patchBermMaterial(new THREE.MeshToonMaterial({ color: keplerSlot('cleared').color, gradientMap: gradientMap() })));
const keplerMat = (door) => (slot) => (slot === 'household' ? T(door) : slot === 'glass' ? GLASS(0x9be7ff, 0.22) : slot === 'cleared' ? CLEARED() : slotMat(keplerSlot(slot)));

// Bake a kepler.glb piece (`kepler_<name>`) into the kit at (x, z) turned by yaw (radians), with its colliders; leaves the kit
// at the origin. door: the household's door colour; turn: a geodesic dome's lock (airlock, portholes) turned that far about
// the piece's centre while its shell stays as built; s: [x, z] stretch (ground tiles, which have no colliders); scale: the
// whole piece that many times its built size, colliders too (Kit.sc: your town's small domes). Returns the model.
export function keplerPiece(k, name, x, z, yaw = 0, { door = DOOR_HEX.sage, turn = 0, s = null, scale = 1 } = {}) {
  const M = keplerModel(name), mat = keplerMat(door);
  k.at(x, z, yaw);
  if (scale !== 1) { k.base.multiply(new THREE.Matrix4().makeScale(scale, scale, scale)); k.sc = scale; }
  k.baked(M.root, mat, s ? new THREE.Matrix4().makeScale(s[0], 1, s[1]) : new THREE.Matrix4());
  if (M.lock) k.baked(M.lock, mat, nodeMatrix(M.lock, new THREE.Matrix4().makeRotationY(turn)));
  bakeCols(k, M.cols, turn);
  k.at();
  k.sc = 1;
  return M;
}

// A Blender piece's `col` pivots (wing_kit col()) as kit colliders in the current frame; those marked `lock` turned by `turn`
// about the piece's middle (a geodesic dome's airlock)
function bakeCols(k, cols, turn = 0) {
  for (const { pos: p, data: d } of cols) {
    const t = d.lock ? turn : 0, c = Math.cos(t), sn = Math.sin(t);
    const px = p.x * c + p.z * sn, pz = -p.x * sn + p.z * c;
    if (d.shape === 'box') k.solid(d.hx, d.hy, d.hz, px, pz, (d.yaw || 0) + t, p.y, d.pitch || 0);
    else if (d.shape === 'cyl') k.column(d.r, p.y + d.h, px, pz, p.y);
    else if (d.shape === 'hcyl') k.hcyl(d.r, d.len, px, pz, (d.yaw || 0) + t, p.y);
    else if (d.shape === 'sphere') k.sphere(d.r, px, p.y, pz);
  }
}

// A hab dome: 'A' the Shield (turns whole to its door), 'B' the Geode (its solar facets keep facing +z, the sunward side;
// only the airlock and portholes turn to the door). r: a size kepler.glb holds (keplerLayout.js DOME_A, DOME_B).
export function keplerDome(k, kind, x, z, r, yaw, door = DOOR_HEX.sage, scale = 1) {
  return kind === 'A' ? keplerPiece(k, `dome_a_${r}`, x, z, yaw, { door, scale }) : keplerPiece(k, `dome_b_${r}`, x, z, 0, { door, turn: yaw, scale });
}

// A connecting tube between two ground points: whole segments end to end, stretched a little to fit; one lying collider
export function keplerTunnel(k, ax, az, bx, bz) {
  const L = Math.hypot(bx - ax, bz - az), n = Math.max(1, Math.round(L / TUNNEL.seg)), M = keplerModel('tunnel'), mat = keplerMat(0);
  k.at((ax + bx) / 2, (az + bz) / 2, Math.atan2(bx - ax, bz - az));
  const st = new THREE.Matrix4().makeScale(1, 1, L / n / TUNNEL.seg);
  for (let i = 0; i < n; i++) k.baked(M.root, mat, new THREE.Matrix4().makeTranslation(0, 0, ((i - (n - 1) / 2) * L) / n).multiply(st));
  k.hcyl(TUNNEL.r, L, 0, 0, 0, TUNNEL.y);
  k.at();
}

// Earthrise Hall at (x, z) turned by yaw: the piece, its Earth dial's hands turning (the minute hand at 0.2 rad/s, the hour
// hand a twelfth of that; the back face's hands turned half round), the two flags on their masts
export function keplerHall(world, loc, k, x, z, yaw = 0) {
  const M = keplerPiece(k, 'hall', x, z, yaw), mat = keplerMat(0);
  for (const h of M.hands) {
    const hand = part(0xffffff, (q) => q.baked(h, mat, new THREE.Matrix4()));
    const rate = h.data.rate || 1;
    hand.userData.tick = (o, dt, t) => { o.rotation.z = -t * 0.2 * rate; };
    k.at(x, z, yaw);
    k.dyn(hand, h.pos.x, h.pos.y, h.pos.z, (h.data.side || 1) < 0 ? Math.PI : 0);
  }
  k.at();
  const c = Math.cos(yaw), sn = Math.sin(yaw);
  for (const [fx, fz] of HALL_FLAGS) world.flag(loc, x + fx * c + fz * sn, z - fx * sn + fz * c, [0xff9f1c, 0xffffff, 0xff9f1c], 16);
}

// cleared ground from (ax, az) to (bx, bz), w wide; markers: route markers down both edges, about 9 m apart
function clearLane(k, ax, az, bx, bz, w, markers) {
  const L = Math.hypot(bx - ax, bz - az), yaw = Math.atan2(bx - ax, bz - az);
  keplerPiece(k, 'clear', (ax + bx) / 2, (az + bz) / 2, yaw, { s: [w, L] });
  if (!markers) return;
  const n = Math.max(1, Math.round(L / 9)), c = Math.cos(yaw), sn = Math.sin(yaw);
  for (let i = 0; i <= n; i++) for (const side of [-1, 1]) {
    const lx = side * (w / 2 + 0.4), lz = (i / n - 0.5) * (L - 2);
    keplerPiece(k, 'marker', (ax + bx) / 2 + lx * c + lz * sn, (az + bz) / 2 - lx * sn + lz * c, yaw + (side < 0 ? Math.PI : 0));
  }
}

// a random spot on a layout's cleared ground (its lanes, courts, paths): where the townsfolk walk. r: a random stream.
export function townSpot(L, r, out) {
  const g = L.pieces.filter((q) => q.k === 'clear' || q.k === 'clearing' || q.k === 'path');
  if (!g.length) return out.set(0, 0, 0);
  const q = g[Math.floor(r() * g.length)];
  if (q.k === 'clear') return out.set(q.x0 + r() * (q.x1 - q.x0), 0, q.z0 + r() * (q.z1 - q.z0));
  if (q.k === 'clearing') { const a = r() * TAU, d = Math.sqrt(r()) * (q.r - 1); return out.set(q.x + Math.cos(a) * d, 0, q.z + Math.sin(a) * d); }
  const t = r();
  return out.set(q.x + (q.x2 - q.x) * t, 0, q.z + (q.z2 - q.z) * t);
}

// Lay a town from its layout (keplerLayout.js TOWN_LAYOUT); returns the layout
export function buildTown(world, loc) {
  const L = keplerLayout(TOWN_LAYOUT[loc.id] || '1');
  const domes = L.pieces.filter((q) => q.k === 'domeA' || q.k === 'domeB');
  settle(world, loc, 8101 + loc.id.length * 31, (k) => {
    k.floorCols = true; // (dome footings, the hall's podium, shop plinths: walked on at their drawn height)
    for (const q of L.pieces) {
      const yaw = rad(q.yaw || 0), door = DOOR_HEX[q.door];
      k.tag = q.k;
      switch (q.k) {
        case 'domeA': case 'domeB': keplerDome(k, q.k[4], q.x, q.z, q.r, yaw, door); break;
        case 'link': { // shell to shell, running in under both
          const a = domes[q.a], b = domes[q.b], l = Math.hypot(b.x - a.x, b.z - a.z), ux = (b.x - a.x) / l, uz = (b.z - a.z) / l;
          keplerTunnel(k, a.x + ux * a.r * 0.9, a.z + uz * a.r * 0.9, b.x - ux * b.r * 0.9, b.z - uz * b.r * 0.9);
          break;
        }
        case 'stilt': keplerPiece(k, q.feature ? 'stilt_commons' : q.stairs ? 'stilt' : 'stilt_plain', q.x, q.z, yaw, { door }); break;
        case 'longhouse': keplerPiece(k, 'longhouse', q.x, q.z, yaw, { door }); break;
        case 'stall': case 'bench': case 'greenhouse': case 'tank': keplerPiece(k, q.k, q.x, q.z, yaw); break;
        case 'solar': keplerPiece(k, `solar_${q.n}`, q.x, q.z, yaw); break;
        case 'shop': // (set forward of its spot: keplerLayout.js SHOP_OFF)
          bakeUnitRow(k, [SHOP_UNITS[q.name]], 10, q.x + SHOP_OFF * Math.sin(yaw), q.z + SHOP_OFF * Math.cos(yaw), yaw, SHOP_SCALE, [q.name]);
          k.at();
          break;
        case 'hall': // (the leader stands on the forecourt, facing the doors)
          keplerHall(world, loc, k, q.x, q.z, yaw);
          loc.leaderSpot = { x: q.x + 5 * Math.cos(yaw) + 31 * Math.sin(yaw), z: q.z - 5 * Math.sin(yaw) + 31 * Math.cos(yaw), yaw: yaw + Math.PI };
          break;
        case 'mast': commsMast(world, loc, k, q.x, q.z, 16, 0xff9f1c, 'kepler'); break;
        case 'lamp': k.lamp(q.x, q.z, 7); break;
        case 'sign':
          k.at(q.x, q.z, yaw);
          k.sign(loc.name.toUpperCase(), 0, 0, { w: Math.max(10, loc.name.length * 0.75), y: 4, fg: '#ff9f1c', solid: true });
          k.at();
          break;
        case 'clear': clearLane(k, (q.x0 + q.x1) / 2, q.z0, (q.x0 + q.x1) / 2, q.z1, q.x1 - q.x0, q.markers); break;
        case 'clearing': keplerPiece(k, 'clear_round', q.x, q.z, 0, { s: [q.r, q.r] }); break;
        case 'path': clearLane(k, q.x, q.z, q.x2, q.z2, q.w, q.markers); break;
        case 'road': (loc.paved ||= []).push({ x0: q.x0, z0: q.z0, x1: q.x1, z1: q.z1 }); break; // (traffic.js pavedStrip lays it)
      }
    }
  });
  world.pad(loc, KEPLER_PAD.x, KEPLER_PAD.z, KEPLER_PAD.r, 0xffd23f, true);
  return L;
}

// Quonset hut (barracks, garages): ribbed half-barrel, end wall, door, lamps; door end faces local +z.
export function quonset(k, x, z, r, len, color, yaw, trim) {
  k.at(x, z, yaw);
  k.box(r * 2 + 1, 0.4, len + 1, T(CONC), 0, 0, 0, { outline: 0.04 });
  k.add(new THREE.CylinderGeometry(r, r, len, 18, 1, true, Math.PI / 2, Math.PI).rotateX(Math.PI / 2), D(color), 0, 0.4, 0, { outline: 0.12 });
  for (let t = -len / 2 + 1; t < len / 2; t += 3) k.add(new THREE.TorusGeometry(r + 0.05, 0.12, 4, 18, Math.PI), T(PANEL), 0, 0.4, t, { outline: 0 });
  k.add(new THREE.TorusGeometry(r + 0.08, 0.25, 4, 18, Math.PI), T(trim), 0, 0.4, len / 2 - 0.5, { outline: 0 });
  k.add(new THREE.CircleGeometry(r, 18, 0, Math.PI), T(LIGHT), 0, 0.4, len / 2, { outline: 0 });
  k.add(new THREE.CircleGeometry(r, 18, 0, Math.PI), T(LIGHT), 0, 0.4, -len / 2, { ry: Math.PI, outline: 0 });
  k.box(r * 0.8, r * 0.75, 0.2, T(0x2a2540), 0, 0.4, len / 2 + 0.05, { outline: 0.02 });
  for (const s of [-1, 1]) k.add(new THREE.CylinderGeometry(0.35, 0.35, 0.1, 10).rotateX(Math.PI / 2), G(WARM), s * r * 0.6, r * 0.6, len / 2 + 0.06, { outline: 0 });
  k.box(0.6, 0.25, 0.3, G(WARM), 0, r * 0.75 + 0.6, len / 2 + 0.15, { outline: 0 }); // (on the end wall)
  k.solid(r + 0.5, 0.2, len / 2 + 0.5, 0, 0); // concrete pad
  k.hcyl(r + 0.1, len, 0, 0, 0, 0.4); // round roof you can roll over
  k.at();
}

// Turning radar: lattice reflector on a yoke, spinning on a pedestal (dynamic).
export function radar(k, x, y, z, w, color, speed = 0.8) {
  const rd = part(color, (q) => {
    q.cyl(0.5, 0.7, 1.2, 10, T(DARK), 0, 0, 0, { outline: 0.03 });
    q.add(new THREE.CylinderGeometry(w * 0.32, w * 0.32, w, 16, 1, true, -0.7, 1.4).rotateZ(Math.PI / 2), D(LIGHT), 0, 1.8, -w * 0.18, { outline: 0.04 });
    for (let i = -2; i <= 2; i++) q.box(0.08, w * 0.42, 0.08, T(color), (i * w) / 5, 1.8, w * 0.08, { outline: 0 });
    q.box(w, 0.15, 0.15, T(color), 0, 1.8, w * 0.1, { outline: 0 });
    q.beam([0, 1.1, 0], [0, 1.8, w * 0.1], 0.08, T(DARK), { outline: 0 });
  });
  rd.userData.spin = speed;
  k.dyn(rd, x, y, z);
}

// A searchlight's soft light cone, `reach` long down its head's +z from the lens
function beamCone(reach) {
  const cone = new THREE.Mesh(new THREE.ConeGeometry(reach * 0.13, reach, 16, 1, true).rotateX(-Math.PI / 2).translate(0, 0, reach / 2 + 0.7), BEAM(0xfff3b0, 0.12));
  cone.renderOrder = 3;
  return cone;
}

// Searchlight: pedestal, tilted housing, soft light cone, sweeping (dynamic).
export function searchlight(k, x, y, z, reach = 40) {
  const sl = new THREE.Group();
  const ped = new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.5, 0.8, 8), T(DARK)); ped.position.y = 0.4; sl.add(ped);
  const head = new THREE.Group(); head.position.y = 1.15; head.rotation.x = 0.35; sl.add(head);
  const hous = new THREE.Mesh(new THREE.CylinderGeometry(0.6, 0.48, 1.3, 10).rotateX(Math.PI / 2), T(LIGHT)); head.add(hous);
  const lens = new THREE.Mesh(new THREE.CylinderGeometry(0.52, 0.52, 0.06, 10).rotateX(Math.PI / 2), G(0xfffbe0)); lens.position.z = 0.66; head.add(lens);
  head.add(beamCone(reach));
  sl.userData.spin = 0.5;
  k.dyn(sl, x, y, z);
}

// =============================================================================================
// ILMB core (wings, skywalks, walls and boards are in world.js): great dome, control spire through its crown, repair-bay
// hangar, launch gantry with fuel spheres, two outlying domes, comms mast, barracks.
// =============================================================================================
// the code-built great dome and control spire (?ilmbCore=old)
function ilmbOldCore(k) {
  // berm cut where the six wing skywalks dock (world.js buildIlmbWings: wing angle a runs along (cos a, sin a), dome azimuth pi/2 - a)
  habDome(k, 0, 0, 58, 0x9be7ff, { door: 0, trim: 0xffd23f, cupola: false, gaps: ILMB_WINGS_AT.map(([a]) => Math.PI / 2 - a) });
  // control spire: banded shaft, observation pod, antenna, beacon
  k.at(0, 0);
  k.cyl(2.6, 4.2, 70, 14, T(WHITE), 0, 0, 0, { outline: 0.12 });
  for (const y of [60, 64, 68]) k.ring(3.05 - (y - 60) * 0.03, 0.25, T(YEL), 0, y, 0);
  k.cyl(6.5, 4, 3, 18, T(WHITE), 0, 70, 0, { outline: 0.1 });
  k.cyl(6.6, 6.6, 2.2, 18, G(0xbfe9ff), 0, 73, 0, { outline: 0 });
  k.cyl(4.6, 6.8, 2.2, 18, T(0x2ec4ff), 0, 75.2, 0, { outline: 0.08 });
  k.cyl(0.4, 0.8, 9, 8, T(LIGHT), 0, 77.4, 0, { outline: 0.04 });
  k.blinker(0, 87, 0, 0xffd23f, 0.9);
  radar(k, 3.4, 77.4, 0, 4, 0x2ec4ff, 0.6);
  k.column(4.2, 82, 0, 0);
  k.at();
}

export function dressIlmb(world, loc, { core = true } = {}) {
  if (!core) return; // (the Blender core: ilmbCore.js; the rest of the base is Blender's whichever core: buildIlmbQuarters)
  settle(world, loc, 9203, (k) => ilmbOldCore(k));
}

// =============================================================================================
// Military bases (Vostok, Daedalus): each whole from Blender (military.glb, tools/blender/build_military.py;
// docs/military-proposals): Daedalus builds draft A, "Redoubt" (dug in: a command bunker under a regolith mound, banked arch
// barracks and motor bay, cast walls and gun redoubts behind a glacis), Vostok draft B, "Blockhouse" (a concrete command
// block with a glazed cab, two-storey module barracks, T-wall panels with a catwalk, cast gun towers, a steel motor shed).
// The radar and the searchlight turn; the flood masts and the magazine's containers are the shared props. world.js
// buildMilitary adds the guns (on the model's mounts), the dish, the flag and the road out, where the model says.
// =============================================================================================
const militaryMat = (slot) => (slot === 'cleared' ? CLEARED() : slotMat(militarySlot(slot)));
export function dressMilitary(world, loc) {
  const M = militaryModel(`${loc.faction === 'daedalus' ? 'a' : 'b'}_${loc.small ? 'post' : 'base'}`);
  settle(world, loc, 9901 + loc.id.length * 17, (k) => {
    k.floorCols = true; // (the aprons, footings and slabs)
    k.baked(M.root, militaryMat, new THREE.Matrix4());
    bakeCols(k, M.cols);
    if (M.radar) {
      const rd = part(0xffffff, (q) => q.baked(M.radar, militaryMat, new THREE.Matrix4()));
      rd.userData.spin = 0.8;
      k.dyn(rd, M.radar.pos.x, M.radar.pos.y, M.radar.pos.z);
    }
    if (M.searchlight) { // the housing tips 0.35 rad down toward +z about its trunnion at 1.7 m; the beam leaves its lens
      const sl = new THREE.Group();
      sl.add(part(0xffffff, (q) => q.baked(M.searchlight, militaryMat, new THREE.Matrix4())));
      const head = new THREE.Group();
      head.position.y = 1.7;
      head.rotation.x = 0.35;
      head.add(beamCone(46));
      sl.add(head);
      sl.userData.spin = 0.5;
      k.dyn(sl, M.searchlight.pos.x, M.searchlight.pos.y, M.searchlight.pos.z);
    }
    for (const m of M.masts) floodMast(k, m.pos.x, m.pos.z, 12);
    for (const c of M.crates) cargoStack(k, c.pos.x, c.pos.z, c.data.n || 1, CARGO_OF[loc.faction] || ['spacecom'], c.data.yaw || 0);
  });
  for (const m of M.mounts) world.mount(loc, m.pos.x, m.pos.z, m.pos.y, { wall: true });
  return M;
}

// =============================================================================================
// Research arrays (Shackleton, Farside): four dishes on Blender stations (cryo and gantry alternate, swapped at Farside), in the
// site's livery, numbered 01-04; an observatory with a turning cupola, lab blocks, a control centre with a status display, a comms
// mast, cable runs to the control centre, floodlights.
// =============================================================================================
// dish positions (x, z) and size (30 = a 30 m mount); ARRAY_CONTROL is where cables run and the stations face
export const ARRAY_DISHES = [[-60, -30, 26], [55, -40, 30], [0, 60, 34], [-80, 70, 18]];
const ARRAY_CONTROL = [-10, -72];
export function dressArray(world, loc, speeds = []) {
  settle(world, loc, 7301 + loc.id.length * 13, (k) => {
    const green = 0x7dff6a;
    // observatory: drum, turning slit cupola, telescope
    const ox = 70, oz = 50, r = 14;
    k.at(ox, oz);
    k.cyl(r + 1, r + 1.4, 1, 28, T(PANEL), 0, 0, 0, { outline: 0.08 });
    k.cyl(r, r, 7, 28, T(0xe0e0f0), 0, 1, 0, { outline: 0.15 });
    k.ring(r + 0.05, 0.3, T(green), 0, 7.8, 0);
    for (let i = 0; i < 10; i++) { const a = (i / 10) * TAU; k.box(1.2, 0.8, 0.2, G(WARM), Math.sin(a) * (r + 0.05), 4.5, Math.cos(a) * (r + 0.05), { ry: a, outline: 0 }); }
    k.box(2.4, 3.2, 0.3, T(0x2a2540), 0, 1, r + 0.1, { outline: 0.02 });
    k.at();
    k.column(r, 8, ox, oz);
    k.sphere(r, ox, 8, oz);
    const cup = part(LIGHT, (q) => {
      for (const s of [-1, 1]) q.add(new THREE.SphereGeometry(r * 0.98, 24, 10, s > 0 ? 0.18 : Math.PI + 0.18, Math.PI - 0.36, 0, Math.PI / 2), T(0xe8e4f4), 0, 0, 0, { outline: 0 });
      q.add(new THREE.SphereGeometry(r * 0.99, 24, 10, 0, TAU, 0, Math.PI / 2), inkShell(), 0, 0, 0, { outline: 0.15 });
      q.add(new THREE.SphereGeometry(r * 0.94, 20, 8, 0, TAU, 0, Math.PI / 2), T(0x1d1a29), 0, 0, 0, { outline: 0 });
      q.add(new THREE.CylinderGeometry(1.4, 1.8, 12, 12), T(WHITE), 2.5, 6, 0, { rz: -0.6, outline: 0.06 });
      q.add(new THREE.CylinderGeometry(1.45, 1.45, 0.4, 12), G(0x9be7ff), 5.9, 10.95, 0, { rz: -0.6, outline: 0 });
      q.cyl(2.4, 2.8, 2, 12, T(DARK), 0, 0, 0, { outline: 0.04 });
    });
    cup.userData.tick = (o, dt, t) => { o.rotation.y = Math.sin(t * 0.05) * 2.5; };
    k.dyn(cup, ox, 8, oz);
    // control centre: two tiers, raked glazed front, roof radome and antennas, door canopy, name on the upper tier; solar field
    // beside it, status display on a frame by the entrance
    cabin(k, 30, -95, 14, 12, 7, WHITE, -0.3 + Math.PI, { trim: green });
    k.at(-10, -80, 0.2 + Math.PI);
    k.box(34, 0.6, 20, T(CONC), 0, 0, 1, { outline: 0.05 });
    k.box(28, 8, 14, T(0xe0e0f0), 0, 0.6, 0, { outline: 0.15 });
    k.add(new THREE.BoxGeometry(28.2, 0.4, 3.6), T(PANEL), 0, 8.5, 7.6, { rx: -0.42, outline: 0.04 });   // raked eave
    k.box(28.1, 2.6, 0.2, G(0x9be7ff), 0, 4.2, 7.02, { outline: 0 });                                      // glazed band
    for (let i = 0; i < 8; i++) k.box(0.25, 2.8, 0.3, T(PANEL), -12.25 + i * 3.5, 4.1, 7.1, { outline: 0 }); // mullions
    k.box(28.4, 0.5, 14.4, T(green), 0, 8.6, 0, { outline: 0.04 });
    k.box(16, 5, 9, T(PANEL), -3, 9.1, -1.5, { outline: 0.12 });
    k.box(16.1, 1.0, 9.1, G(WARM), -3, 11.2, -1.5, { outline: 0 });
    k.box(16.4, 0.4, 9.4, T(green), -3, 14.1, -1.5, { outline: 0.03 });
    k.text(loc.name.toUpperCase(), -3, 12.4, 3.12, 0, 12, { fg: '#7dff6a', bg: '#10241a', back: false, off: 0.04 });
    // radome and antennas
    k.cyl(2.2, 2.6, 1.6, 14, T(DARK), 8, 9.1, -2.5, { outline: 0.04 });
    k.add(new THREE.SphereGeometry(3.2, 18, 12), T(WHITE), 8, 13.2, -2.5, { outline: 0.08 });
    k.ring(3.25, 0.12, G(green), 8, 13.2, -2.5);
    k.beam([-9, 14.5, -4], [-9, 23, -4], 0.12, T(DARK), { outline: 0.02 });
    k.beam([-6, 14.5, -5], [-6, 19.5, -5], 0.08, T(DARK), { outline: 0.02 });
    k.blinker(-9, 23.3, -4, 0xff2a4a, 0.35);
    // entrance: door, canopy, lamp
    k.box(4, 4, 0.3, T(DARK), 0, 0.6, 7.1, { outline: 0.02 });
    k.box(6.5, 0.35, 2.8, T(green), 0, 4.9, 8.4, { outline: 0.04 });
    for (const sx of [-1, 1]) k.beam([sx * 3, 0.6, 9.6], [sx * 3, 4.9, 9.6], 0.1, T(DARK), { outline: 0 });
    k.box(1.4, 0.25, 0.3, G(WARM), 0, 4.6, 7.3, { outline: 0 });
    k.solid(14, 4.3, 7, 0, 0);
    k.solid(8, 2.5, 4.5, -3, -1.5, 0, 9.1);
    k.solid(3.2, 1.6, 1.6, 8, -2.5, 0, 11.6);
    // status display on its own frame (waveform bars)
    k.box(11, 6, 0.4, T(DARK), 19, 2.6, 9, { ry: -0.35, outline: 0.05 });
    k.box(10, 5, 0.1, G(0x2ee6ff), 19 + Math.sin(-0.35) * 0.25, 3.1, 9 + Math.cos(-0.35) * 0.25, { ry: -0.35, outline: 0 });
    for (let i = 0; i < 6; i++) {
      const u = -3.75 + i * 1.5, h = 0.6 + ((i * 7) % 5) * 0.75;
      k.box(1.0, h, 0.05, G(green), 19 + Math.cos(-0.35) * u + Math.sin(-0.35) * 0.32, 3.4, 9 - Math.sin(-0.35) * u + Math.cos(-0.35) * 0.32, { ry: -0.35, outline: 0 });
    }
    for (const sx of [-1, 1]) k.beam([19 + Math.cos(-0.35) * sx * 4.5, 0, 9 - Math.sin(-0.35) * sx * 4.5], [19 + Math.cos(-0.35) * sx * 4.5, 2.6, 9 - Math.sin(-0.35) * sx * 4.5], 0.15, T(DARK), { outline: 0 });
    k.solid(5.5, 4.3, 0.5, 19, 9, -0.35);
    // solar field: three rows of tilted panels
    for (let row = 0; row < 3; row++) for (let i = 0; i < 5; i++) {
      const x = 23 + row * 5, z = -13 + i * 4;
      k.add(new THREE.BoxGeometry(4.2, 0.12, 3.2), T(0x2d4fc4), x, 2.0, z, { rz: -0.5, outline: 0.03 });
      k.add(new THREE.BoxGeometry(4.25, 0.14, 0.12), T(LIGHT), x, 2.02, z, { rz: -0.5, outline: 0 });
      k.cyl(0.1, 0.12, 2.0, 6, T(DARK), x, 0, z, { outline: 0 });
    }
    k.solid(7.4, 1.25, 9.7, 28, -5);
    k.at();
    commsMast(world, loc, k, 100, -20, 40, green, loc.faction);
    // dish stations and their cable runs
    ARRAY_DISHES.forEach(([x, z, size], i) => {
      const kind = DISH_KINDS[(i + (loc.id === 'farside' ? 1 : 0)) % DISH_KINDS.length];
      dishStation(k, x, z, size, kind, loc.faction, String(i + 1).padStart(2, '0'), { yaw: Math.atan2(ARRAY_CONTROL[0] - x, ARRAY_CONTROL[1] - z), speed: speeds[i] ?? 0.1, phase: i * 2.1 });
      k.strip([x, z], ARRAY_CONTROL, 0.6, 0.12, T(DARK), 0);
    });
    floodMast(k, 30, 10, 12); floodMast(k, -40, 30, 12);
  });
}

// =============================================================================================
// The code-built pirate pieces, kept for Rustmoon Hold's ruin, the abandoned camps and the clans' ILMB until those are rebuilt
// from the Blender kit (docs/code-vs-blender.md): a container shanty or scrap hut, a gutted wreck hull. The dens and camps are
// Blender (buildDen, buildPirateCamp below).
// =============================================================================================
export function shanty(k, x, z, w, h, d, color, yaw, rr) {
  k.at(x, z, yaw);
  if (rr() < 0.5) {
    container(k, 0, 0, 0, color, Math.PI / 2);
    k.add(new THREE.BoxGeometry(7.4, 0.15, 3.4), T(RUST), 0, 3.2, 1.7, { rx: 0.25, outline: 0.04 });
    for (const s of [-1, 1]) k.beam([s * 3.4, 0, 3.2], [s * 3.4, 2.8, 3.2], 0.07, T(DARK), { outline: 0 });
    k.box(1.2, 0.8, 0.1, G(0x7dff3a), 1.5, 1.3, 1.29, { outline: 0 });
    k.solid(3.1, 1.4, 1.3, 0, 0);
  } else {
    k.box(w, h, d, T(color), 0, 0, 0, { outline: 0.1 });
    k.add(prism(w + 0.8, d + 0.8, 2.2), T(RUST), 0, h, 0, { outline: 0.06 });
    for (let i = 0; i < 3; i++) k.box(rr() * 2 + 1, rr() * 1.5 + 0.8, 0.08, T([0x8a8698, 0x6b5a4a, 0x9a6a3a][i]), (rr() - 0.5) * (w - 2), rr() * (h - 2), d / 2 + 0.05, { rz: (rr() - 0.5) * 0.3, outline: 0.02 });
    k.box(1.4, 1, 0.1, G(0xff9f1c), w / 4, h * 0.55, d / 2 + 0.06, { outline: 0 });
    k.box(1.4, 2.2, 0.1, T(0x1d1a29), -w / 4, 0, d / 2 + 0.06, { outline: 0 });
    k.solid(w / 2, (h + 2.2) / 2, d / 2, 0, 0);
  }
  for (let i = 0; i < 2; i++) k.cyl(0.55, 0.55, 1.3, 8, T([0xa05a2a, 0x3a3550][i]), -2.8 + i * 1.2, 0, 2.6, { outline: 0.03 });
  k.solid(1.15, 0.65, 0.55, -2.2, 2.6);
  k.at();
}
export function wreckHull(k, x, z, yaw, len, color, tilt = 0.12) {
  k.at(x, z, yaw, 0, 0, tilt);
  const r = 7;
  k.add(new THREE.CapsuleGeometry(r, len * 0.45, 6, 14).rotateZ(Math.PI / 2), T(color), -len * 0.22, r * 0.75, 0, { outline: 0.25 });
  for (let t = 0; t < len * 0.5; t += 3.2) k.add(new THREE.TorusGeometry(r, 0.45, 4, 16, Math.PI * 1.25), T(0x4a4660), t + 2, r * 0.75, 0, { ry: Math.PI / 2, rz: -0.2, outline: 0.06 });
  k.beam([0, r * 1.6, 0], [len * 0.55, r * 1.5, 0], 0.4, T(0x4a4660), { outline: 0.05 });
  k.beam([0, 0.6, 0], [len * 0.55, 0.4, 0], 0.4, T(0x4a4660), { outline: 0.05 });
  k.add(new THREE.BoxGeometry(len * 0.35, 0.6, 9), T(color), -len * 0.2, r * 0.6, r + 3.5, { rx: 0.4, rz: -0.15, outline: 0.1 });
  k.add(new THREE.SphereGeometry(r * 0.55, 12, 8), T(0x1a3a1a), -len * 0.62, r * 0.95, 0, { sx: 1.4, outline: 0.08 });
  k.ball(1.2, G(0x7dff3a), -len * 0.66, r * 1.1, r * 0.25, { outline: 0 });
  for (let i = 0; i < 3; i++) k.cyl(1.2, 1.6, 2.4, 10, T(DARK), -len * 0.62 + 1, r * 0.4 + i * 1.6, 0, { rz: Math.PI / 2, outline: 0.04 });
  k.solid(len * 0.45, r * 0.75, r, -len * 0.22, 0);
  k.solid(len * 0.28, r * 0.75, r * 0.9, len * 0.27, 0); // bare ribs: one block, nothing to snag on
  k.solid(len * 0.18, 1.9, 4.2, -len * 0.2, r + 3.5, 0, r * 0.6 - 1.9); // leaning torn-off plate
  k.at();
}
// The ILMB after the clans took it: junk barricades, a trophy wreck, scrap heaps, crates, green clan lamps.
export function dressScrap(world, loc) {
  settle(world, loc, 6601, (k, { rr }) => {
    const R = loc.r;
    for (let i = 0; i < 10; i++) {
      const a = (i / 10) * TAU + 0.2 + rr() * 0.3, d = R * (0.55 + rr() * 0.3);
      junkHeap(k, Math.cos(a) * d, Math.sin(a) * d, 4 + rr() * 3, 1.6 + rr() * 1.4, 12, rr);
    }
    // barricades across the plaza approach
    for (let i = 0; i < 6; i++) {
      const x = -30 + i * 12 + (rr() - 0.5) * 4, z = 82 + (rr() - 0.5) * 6;
      container(k, x, 0, z, [0x6b4a32, 0x55607a, 0x3a3550][i % 3], rr() * 0.6 - 0.3 + Math.PI / 2);
      k.add(new THREE.BoxGeometry(4, 0.15, 2.5), T(RUST), x + 3, 1.2, z + 2, { rx: 0.5, ry: rr(), outline: 0.03 });
    }
    wreckHull(k, -R * 0.62, R * 0.35, 1.1, 18, 0x6b4a32, 0.3);
    for (let i = 0; i < 18; i++) { const a = rr() * TAU, d = R * (0.3 + rr() * 0.6); crate(k, Math.cos(a) * d, 0, Math.sin(a) * d, 1.2 + rr() * 0.6, [0x7a4a32, 0x2a2433, 0x4f5a42][i % 3], rr() * TAU); }
    for (let i = 0; i < 8; i++) {
      const a = (i / 8) * TAU + 0.1, d = R * 0.5;
      k.cyl(0.12, 0.16, 6, 5, T(DARK), Math.cos(a) * d, 0, Math.sin(a) * d, { outline: 0.02 });
      k.ball(0.45, G(0x7dff3a), Math.cos(a) * d, 6.3, Math.sin(a) * d, { outline: 0 });
    }
  });
}

// A demolished den: Rustmoon Hold after SPACECOM's finale (scorched ground, broken wrecks, scrap, a field post, a memorial), or
// an abandoned camp (wreckage only).
export function buildRuin(world, loc) {
  settle(world, loc, 7301 + loc.id.length * 13, (k, { rr }) => {
    const R = loc.r;
    const hold = !loc.small;
    k.at();
    k.cyl(R * 0.75, R * 0.8, 0.18, 40, T(0x2a2433), 0, 0, 0, { outline: 0 });
    const n = hold ? 6 : 2;
    for (let i = 0; i < n; i++) {
      const a = (i / n) * TAU + rr() * 0.6, d = R * (0.4 + rr() * 0.3);
      wreckHull(k, Math.cos(a) * d, Math.sin(a) * d, rr() * TAU, 9 + rr() * 10, [0x6b4a32, 0x4a4f5e, 0x3a3550][i % 3], 0.3 + rr() * 0.25);
    }
    // scrap: containers, sheet metal, barrels, scorched crates
    for (let i = 0; i < (hold ? 26 : 8); i++) {
      const a = rr() * TAU, d = R * (0.15 + rr() * 0.6);
      const x = Math.cos(a) * d, z = Math.sin(a) * d;
      const r = rr();
      if (r < 0.3) container(k, x, 0, z, [0x6b4a32, 0x55607a, 0x3a3550][i % 3], rr() * TAU);
      else if (r < 0.6) k.add(new THREE.BoxGeometry(2 + rr() * 3, 0.15, 1.5 + rr() * 2), T(RUST), x, 0.3 + rr() * 0.6, z, { rx: rr() - 0.5, ry: rr() * TAU, rz: rr() - 0.5, outline: 0.03 });
      else if (r < 0.8) {
        const lying = rr() < 0.4;
        k.cyl(0.55, 0.55, 1.3, 8, T([0xa05a2a, 0x3a3550][i % 2]), x, 0, z, { rx: lying ? Math.PI / 2 : 0, outline: 0.03 });
        if (lying) k.hcyl(0.55, 1.3, x, z, 0, 0.65); else k.column(0.55, 1.3, x, z);
      }
      else crate(k, x, 0, z, 1.2, 0x2a2433, rr() * TAU);
    }
    k.at();
    if (hold) {
      // SPACECOM field post and memorial plinth
      quonset(k, -26, -18, 5, 12, 0xeeecf6, 0.6, YEL);
      quonset(k, -12, -30, 5, 12, 0xeeecf6, 0.6, YEL);
      k.at(0, 10);
      k.box(8, 1.4, 4, T(CONC), 0, 0, 0, { outline: 0.06 });
      k.box(6, 2.6, 1.2, T(0xd8d4e8), 0, 1.4, 0, { outline: 0.06 });
      k.text('RUSTMOON HOLD', 0, 3.2, 0.62, 0, 5.4, { fg: '#ffd23f', bg: '#241a3a', back: false, off: 0.02 });
      k.text('DECOMMISSIONED BY SPACECOM', 0, 2.3, 0.62, 0, 5.4, { fg: '#d8d4e8', bg: '#241a3a', back: false, off: 0.02 });
      k.solid(4, 2, 2, 0, 0);
      k.flag(-5, 0, 13, YEL); k.flag(5, 0, 13, 0x2ec4ff);
      k.at();
      floodMast(k, 30, 20, 14); floodMast(k, -30, 24, 14);
    }
  });
}

// The pirate places from Blender (tools/blender/build_pirate.py; docs/pirate-proposals): the three dens in draft B
// "Stackyard" (one plan, turned per den by DEN_YAW), Rustmoon Hold in draft A "Boneyard" (its ring of wrecks), the camps in
// B. Each is whole in the model: shacks, hall, lookout, heaps, light strings, colliders. The game adds the lookout's turning
// searchlight and its beam, the fires' flicker and the stolen containers (in looted liveries); world.js buildGulch and
// buildCamp the flag and the lamps, enemies.js setupCore the signal pylon, on spots the plan keeps clear (locations.js
// denSpot).
const pirateMat = (slot) => slotMat(pirateSlot(slot));
function dressPirate(world, loc, name, yaw, seed) {
  const M = pirateModel(name);
  settle(world, loc, seed, (k) => {
    k.floorCols = true; // (the decks, footings and plates on the ground)
    k.at(0, 0, yaw);
    if (Kit.tags) { // (the dev audits: each slot's meshes named, `pirate_<name>>slot#i`)
      M.root.parts.forEach((pt, i) => { k.tag = `pirate_${name}>${pt.slot}#${i}`; k.baked({ parts: [pt] }, pirateMat, new THREE.Matrix4()); });
      k.tag = '';
      k.baked({ parts: [], ink: M.root.ink, lines: M.root.lines }, pirateMat, new THREE.Matrix4());
    } else k.baked(M.root, pirateMat, new THREE.Matrix4());
    bakeCols(k, M.cols);
    if (M.searchlight) { // (military_kit's light: the housing tips 0.35 rad down toward +z about its trunnion at 1.7 m)
      const sl = new THREE.Group();
      sl.add(part(0xffffff, (q) => q.baked(M.searchlight, pirateMat, new THREE.Matrix4())));
      const head = new THREE.Group();
      head.position.y = 1.7;
      head.rotation.x = 0.35;
      head.add(beamCone(40));
      sl.add(head);
      sl.userData.spin = 0.5;
      k.dyn(sl, M.searchlight.pos.x, M.searchlight.pos.y, M.searchlight.pos.z);
    }
    for (const f of M.fires) flames(k, f.pos.x, f.pos.y, f.pos.z, f.data.s || 1);
    M.crates.forEach((c, i) => cargoStack(k, c.pos.x, c.pos.z, c.data.n || 1, looted(i), c.data.yaw || 0));
    k.at();
  });
}

// a fire's flicker: three glowing cones (orange, yellow, red) that pulse and turn, its foot at (x, y, z), s its size
function flames(k, x, y, z, s = 1) {
  for (let i = 0; i < 3; i++) {
    const f = new THREE.Mesh(new THREE.ConeGeometry((0.9 - i * 0.2) * s, (2 - i * 0.3) * s, 6), glow([0xff9f1c, 0xffd23f, 0xff2a4a][i]));
    f.userData.tick = (o, dt, t) => { o.scale.set(1, 0.8 + Math.abs(Math.sin(t * 9 + i * 2)) * 0.5, 1); o.rotation.y += dt * 2; };
    k.dyn(f, x + (i - 1) * 0.4 * s, y + (1 - i * 0.15) * s * 0.9, z + (i % 2) * 0.4 * s);
  }
}

export function buildDen(world, loc) {
  if (loc.id === 'rustmoon') dressPirate(world, loc, 'hold', 0, 6151);
  else dressPirate(world, loc, 'den', DEN_YAW[loc.id] || 0, 6151 + loc.id.length * 7);
}

export function buildPirateCamp(world, loc) {
  dressPirate(world, loc, 'camp', 0, 5101 + loc.id.length * 11);
}

// canvas terminal page of phosphor text lines
function screenTex(lines, { fg = '#8dffb4', bg = '#07120c', head = null, hc = '#ffd23f', w = 512, h = 320 } = {}) {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  const g = c.getContext('2d');
  g.fillStyle = bg; g.fillRect(0, 0, w, h);
  let y = 14;
  if (head) {
    g.fillStyle = hc; g.fillRect(0, 0, w, 52);
    g.fillStyle = bg; g.font = pixelFont(26); g.textBaseline = 'middle';
    g.fillText(head, 16, 28);
    y = 66;
  }
  g.font = pixelFont(18); g.textBaseline = 'top';
  for (const ln of lines) {
    g.fillStyle = ln.startsWith('!') ? '#ff3b5c' : ln.startsWith('*') ? '#ffd23f' : fg;
    g.fillText(ln.replace(/^[!*]/, ''), 16, y);
    y += 30;
  }
  for (let sy = 0; sy < h; sy += 4) { g.fillStyle = 'rgba(0,0,0,0.22)'; g.fillRect(0, sy, w, 1); }
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

// =============================================================================================
// Job terminal (ILMB): kiosk on a stepped plinth, main contract screen between two angled side screens (scrolling uplink feed,
// route map), lit canopy, turning holo ring, antenna. Faces local +z.
// =============================================================================================
export function jobTerminal(world, loc, x, z, yaw = 0, color = 0xffd23f, shell = null) {
  settle(world, loc, 1201, (k) => {
    k.at(x, z, yaw);
    if (shell) shell(k); // (the Blender-built kiosk: ilmbCore.js; the screens and the holo ring are drawn below as ever)
    else jobTerminalShell(k, color);
    jobTerminalScreens(k, color);
  });
}

// the code-built kiosk round the screens
function jobTerminalShell(k, color) {
    k.box(18, 0.5, 9, T(CONC), 0, 0, 0, { outline: 0.06 });
    k.box(15, 0.4, 7, T(PANEL), 0, 0.5, 0.4, { outline: 0.04 });
    k.box(15.2, 0.12, 0.2, G(0x2ee6ff), 0, 0.9, 3.9, { outline: 0 });
    // tall console with a sloped desk under the main screen
    k.box(10, 9, 2.2, T(0x2a2540), 0, 0.9, -0.8, { outline: 0.1 });
    k.add(new THREE.BoxGeometry(10, 0.6, 2.6), T(color), 0, 2.4, 1.2, { rx: 0.35, outline: 0.05 });
    for (let i = 0; i < 8; i++) k.box(0.6, 0.12, 0.4, G([0x2ee6ff, 0x7dff6a, 0xff3b5c, 0xffd23f][i % 4]), -3.5 + i, 2.75, 1.3, { rx: 0.35, outline: 0 });
    k.box(10.6, 0.5, 2.8, T(color), 0, 9.9, -0.8, { outline: 0.05 });
    // side wings angled toward the viewer
    for (const s of [-1, 1]) {
      k.add(new THREE.BoxGeometry(5, 6.4, 1.2), T(0x2a2540), s * 7.4, 5.4, 0, { ry: -s * 0.45, outline: 0.08 });
      k.add(new THREE.BoxGeometry(5.3, 0.4, 1.4), T(color), s * 7.4, 8.8, 0, { ry: -s * 0.45, outline: 0.04 });
      k.beam([s * 7.4, 0.9, 0], [s * 7.4, 2.2, 0], 0.3, T(STEEL), { outline: 0.03 });
    }
    // canopy on two posts with a light strip
    for (const s of [-1, 1]) k.beam([s * 8.5, 0.9, 3.4], [s * 8.5, 12.4, 3.4], 0.18, T(STEEL), { outline: 0.03 });
    k.box(19, 0.5, 6.6, T(0x3a3550), 0, 12.4, 0.8, { outline: 0.08 });
    k.box(19.2, 0.25, 6.8, T(color), 0, 12.9, 0.8, { outline: 0 });
    k.box(17, 0.15, 0.3, G(0xfff6a8), 0, 12.3, 3.6, { outline: 0 });
    k.cyl(0.12, 0.18, 5, 6, T(DARK), 6.5, 13.1, -1, { outline: 0.02 });
    k.blinker(6.5, 18.4, -1, 0xff2a4a, 0.35);
    k.solid(9.2, 6.6, 4.5, 0, 0);
}

// the job board's screens and the holo ring over the canopy (canvas faces: they stay code)
function jobTerminalScreens(k, color) {
    const scr = (tex, w, h, px, py, pz, ry = 0) => {
      const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: tex }));
      k.dyn(m, px, py, pz, ry);
      return m;
    };
    scr(screenTex(['> CONTRACTS ONLINE', '  PRESS F AT THE BOARD', '', '*  PRIORITY RUNS PAY MORE', '  CARGO · ROUTE · CLOCK', '! HOT CARGO DRAWS PIRATES', '  DELIVER IN STYLE'], { head: 'JOB BOARD', hc: '#ffd23f' }), 9, 5.6, 0, 6, 0.38);
    const feed = screenTex(['UPLINK 7 ... OK', 'SAT-7 ...... DRIFT', 'MERIDIAN .... 1204.5', 'KEPLER ...... OPEN', '!DARK SIDE .. HOSTILE', 'VOSTOK ...... ARMED', 'DAEDALUS .... ????', 'TRAFFIC ..... HEAVY', 'UPLINK 7 ... OK', 'SAT-7 ...... DRIFT', 'MERIDIAN .... 1204.5', 'KEPLER ...... OPEN'], { w: 256, h: 512 });
    feed.wrapT = THREE.RepeatWrapping;
    feed.repeat.set(1, 0.6);
    const f = scr(feed, 4.2, 5.4, -7.4 + Math.sin(0.45) * 0.66, 5.4, Math.cos(0.45) * 0.66, 0.45);
    f.userData.tick = (o, dt) => { feed.offset.y = (feed.offset.y - dt * 0.05 + 1) % 1; };
    scr(screenTex(['  ILMB ─┬─ TRANQ', '        ├─ MERIDIAN', '        ├─ KEPLER', '        └─ TWILIGHT', '', '* ROUTES CLEAR', '! PIRATE ACTIVITY', '! PAST THE TERMINATOR'], { head: 'ROUTES', hc: '#2ee6ff', w: 384, h: 480 }), 4.2, 5.4, 7.4 - Math.sin(0.45) * 0.66, 5.4, Math.cos(0.45) * 0.66, -0.45);
    // holo ring above the canopy, its lowest point (bobbing) clear of the canopy's crown (13.4 m) by half a metre
    const holo = new THREE.Group();
    const ring = new THREE.Mesh(new THREE.TorusGeometry(2.2, 0.12, 6, 32), glow(0x2ee6ff));
    const ring2 = new THREE.Mesh(new THREE.TorusGeometry(1.5, 0.08, 6, 28), glow(color));
    ring2.rotation.x = Math.PI / 2;
    holo.add(ring, ring2);
    holo.userData.tick = (o, dt, t) => { ring.rotation.y += dt * 1.2; ring2.rotation.z += dt * 0.8; o.position.y = 16.5 + Math.sin(t * 1.5) * 0.25; };
    k.dyn(holo, 0, 16.5, 0.8);
}

// =============================================================================================
// Lucky Crater Casino forecourt (the hall is casinoWorld.js): a neon avenue from the doors to a fountain plaza, with parked
// hover-cars in a wing each side.
// =============================================================================================
export function dressCasinoLot(world, loc, makeCar) {
  const PINK = 0xff2e88, CYAN = 0x2ee6ff, GOLD = 0xffd23f, ASPH = 0x34304a, CRM = 0xd8d4e8;
  const keep = (x, z, r) => (loc.keep ||= []).push({ x, z, r });
  const cars = [];
  const FZ = 98, PR = 17; // plaza centre and radius
  // Valet Court (docs/casino-forecourt.md): asphalt from the doors to z 58, then a paved walkway to the plaza. The court is an avenue
  // (AV either side of the middle) down which the carpet runs, with a parking wing each side behind the slot carousels: two rows of
  // BAYW x BAYD bays either side of an aisle, walled by giant cards (NMOD modules of MOD m between posts), open at the aisle's mouth.
  const AV = 8.6, W0 = 38.4, W1 = 58.4, MID = (W0 + W1) / 2, MOD = 2.4, NMOD = 14, XA = AV + 0.36, XB = XA + 0.72 + NMOD * MOD;
  const BX0 = 11, BAYW = 5.2, NB = 6, BAYD = 6.2;
  const bayZ = [W0 + 0.6 + 0.4 + BAYD / 2, W1 - 0.6 - 0.4 - BAYD / 2];   // row centres (z 42.5 and 54.3)
  settle(world, loc, 7707, (k) => {
    // ---- avenue: asphalt from the hall floor through the door wall to the court's far edge, gold edge lines meeting the wall's
    // plinth beyond the gate piers (at 6 to 7.35); neon lamp posts ----
    const DOOR_Z = FRONT_OUT, b1 = FZ - PR + 1;
    k.box(2 * AV, 0.1, W1 - DOOR_Z, T(0x4a4060), 0, 0, (DOOR_Z + W1) / 2, { outline: 0 });
    for (const s of [-1, 1]) k.box(0.3, 0.13, W0 - DOOR_Z, T(GOLD), s * AV, 0, (DOOR_Z + W0) / 2, { outline: 0 });
    // through the doors, just under the red carpet strip, so the road meets the hall floor
    k.box(2 * HALL.DOOR + 1, 0.06, DOOR_Z - HALL.FRONT + 0.1, T(0x4a4060), 0, 0, (HALL.FRONT + DOOR_Z) / 2, { outline: 0 });
    // lamp post (build_casino.py) scaled by `sc`, small lamp toward `yaw`'s +z; `accent` colours rings, lantern and small lamp
    const lamp = casinoNode('lamp_post');
    const lampAt = (x, z, accent, sc, yaw) => {
      k.at(x, z, yaw);
      k.baked(lamp, (slot) => slotMat(casinoSlot(slot, accent)), new THREE.Matrix4().makeScale(sc, sc, sc));
      k.at();
    };
    // forecourt-kit piece (build_lot.py) at (x, z), turned by yaw
    const I4 = new THREE.Matrix4();
    const lotAt = (name, x, z, yaw = 0) => {
      k.at(x, z, yaw);
      k.baked(lotNode(name), (slot) => slotMat(lotSlot(slot)), I4);
      k.at();
    };
    let lampN = 0;
    const post = (x, z, sc = 0.92) => {            // small lamp faces the middle of the way
      lampAt(x, z, lampN++ % 2 ? PINK : CYAN, sc, x < 0 ? Math.PI / 2 : -Math.PI / 2);
      k.column(0.5, 7.5, x, z);
    };
    // lamps: the wings' north corners, the outer south corners, and each side of the walkway start
    for (const s of [-1, 1]) {
      for (const x of [AV + 1.2, XB + 1.1]) post(s * x, W0 - 1.2);
      post(s * (XB + 1.1), W1 + 1.2);
      post(s * 7.4, W1 + 2);
    }
    // ---- the fountain plaza ----
    // gold-edged paving, a ring of chip-coloured tiles round the basin
    k.cyl(PR, PR + 0.3, 0.14, 48, T(0x4a4060), 0, 0, FZ, { outline: 0.03 });
    k.ring(PR - 0.4, 0.14, G(GOLD), 0, 0.15, FZ);
    for (let i = 0; i < 16; i++) {
      const g = new THREE.RingGeometry(10, 12.5, 4, 1, (i / 16) * TAU, TAU / 16).rotateX(-Math.PI / 2);
      k.add(g, T(i % 2 ? 0x8a1030 : 0x2a1450), 0, 0.16, FZ, { outline: 0 });
    }
    k.ring(12.6, 0.1, G(GOLD), 0, 0.17, FZ);
    // fountain with the casino's chip on top
    fountain(k, 0, FZ);
    // benches facing in (none across the -z way in)
    for (let i = 0; i < 6; i++) {
      const a = (i / 6) * TAU + TAU / 12;
      if (Math.sin(a) < -0.9) continue;
      const x = Math.cos(a) * 14.4, z = FZ + Math.sin(a) * 14.4;
      k.at(x, z, -a + Math.PI / 2);
      k.box(3.4, 0.2, 1.0, T(0x8a1030), 0, 0.55, 0, { outline: 0.03 });
      k.box(3.4, 0.7, 0.18, T(0x8a1030), 0, 0.75, 0.45, { outline: 0.03 });
      for (const s of [-1, 1]) k.box(0.2, 0.55, 0.9, T(0x2a1450), s * 1.4, 0, 0, { outline: 0.02 });
      k.solid(1.7, 0.72, 0.55, 0, 0);
      k.at();
    }
    // small lamp posts between the benches, small lamps facing the fountain
    for (let i = 0; i < 6; i++) {
      const a = (i / 6) * TAU;
      const x = Math.cos(a) * 15, z = FZ + Math.sin(a) * 15;
      lampAt(x, z, i % 2 ? PINK : CYAN, 0.62, Math.atan2(-Math.cos(a), -Math.sin(a)));
      k.column(0.7, 1, x, z);
      k.column(0.25, 5, x, z);
    }
    keep(0, FZ, PR + 2);
    keep(0, 40, 22);
    // ---- walkway from the court to the plaza: gold lines either side of the carpet, chip inlays every 6 m, chip-stack bollards ----
    k.box(10.4, 0.1, b1 - W1, T(0x6a5a8a), 0, 0, (W1 + b1) / 2, { outline: 0 });
    for (const s of [-1, 1]) {
      k.box(0.25, 0.13, b1 - W1, T(GOLD), s * 5.0, 0, (W1 + b1) / 2, { outline: 0 });
      for (let i = 0, z = W1 + 3.6; z < b1 - 1; i++, z += 6) k.cyl(0.7, 0.7, 0.04, 16, i % 2 ? G(CYAN) : G(PINK), s * 4.1, 0.1, z, { outline: 0 });
      for (let z = W1 + 2; z < b1 - 1; z += 3) { lotAt('lot_chip_bollard', s * 5.6, z); k.column(0.45, 1, s * 5.6, z); }
    }
    // card-stripe crossing where the court meets the walkway
    for (let i = 0; i < 9; i++) k.box(1.1, 0.02, 2, T(i % 2 ? GOLD : 0x2a1450), -AV + 0.6 + i * 1.9, 0.1, W1 - 1, { outline: 0 });
    keep(0, (W1 + b1) / 2, 14);

    // ---- the court's two wings ----
    for (const s of [-1, 1]) {
      const x0 = AV, x1 = XB + 0.38;                                              // 2 cm past the card posts' outer faces
      k.box(x1 - x0, 0.1, W1 - W0 + 0.04, T(ASPH), s * (x0 + x1) / 2, 0, MID, { outline: 0 });   // and 2 cm past the card walls' backs (no shared edge face)
      for (const [row, rz] of bayZ.entries()) {
        for (let i = 0; i <= NB; i++) k.box(0.12, 0.02, BAYD - 0.2, T(CRM), s * (BX0 + i * BAYW), 0.1, rz, { outline: 0 });
        for (let i = 0; i < NB; i++) {
          const bx = s * (BX0 + (i + 0.5) * BAYW), head = row === 0 ? W0 + 1.0 + 0.5 : W1 - 1.0 - 0.5;
          lotAt('lot_bay_stud', bx, head);
          // most bays hold a nose-in hover-car
          if ((i * 5 + (row === 0 ? 1 : 3) + (s > 0 ? 2 : 0)) % 4 !== 0) cars.push([bx, rz, row === 0 ? Math.PI : 0]);
        }
      }
      // card wall: north and south runs between posts, two outer-end stubs either side of the aisle's mouth
      for (const z of [W0 + 0.3, W1 - 0.3]) {
        for (let i = 0; i < NMOD; i++) lotAt('lot_card_wall', s * (XA + 0.36 + MOD * (i + 0.5)), z);
        for (const x of [XA, XB]) lotAt('lot_card_post', s * x, z);
        k.solid((XB - XA) / 2 + 0.36, 0.65, 0.3, s * (XA + XB) / 2, z);
      }
      for (const dir of [1, -1]) {
        const zc = (z) => MID + dir * (z - MID);                                  // south stub mirrors the north
        for (let i = 0; i < 2; i++) lotAt('lot_card_wall', s * XB, zc(W0 + 0.3 + 0.36 + MOD * (i + 0.5)), Math.PI / 2);
        lotAt('lot_card_post', s * XB, zc(W0 + 0.3 + 0.36 + 2 * MOD + 0.36));
        k.solid(0.3, 0.65, 2.4 + 0.36, s * XB, zc(W0 + 0.3 + 0.36 + MOD + 0.18));
      }
      // P pylons at the outer end, facing the road
      for (const dz of [-6.4, 6.4]) { lotAt('lot_pylon_p', s * (XB + 2.4), MID + dz, s * Math.PI / 2); k.solid(0.5, 2.3, 0.5, s * (XB + 2.4), MID + dz); }
      keep(s * 26, MID, 22);
    }
    // a road from each aisle end out to the ring road (traffic.js pavedStrip bed, blending under the wings' asphalt)
    loc.paved = [-1, 1].map((s) => ({ x0: s * (XB - 4), z0: MID, x1: s * 150, z1: MID, ring: true }));   // joins the ring by flared sweeps (traffic.js inletFor)
  });
  // parked cars (shared baked models), each a solid block
  cars.forEach(([x, z, yaw], i) => {
    world.put(makeCar({ paint: i * 2 }).root, loc, x, z, 1.15, yaw + (((i * 7) % 5) - 2) * 0.03); // civilian paints in turn
    world.col(loc, { type: 'box', x, y: 1.2, z, hx: 1.7, hy: 1.2, hz: 3.1, yaw });
  });
}
