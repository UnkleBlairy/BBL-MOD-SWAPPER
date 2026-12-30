/* the FM-1 front, from the Case Lab */
function buildFM1(THREE,groups){
const G = {"A":[6,[30,51,51,63,51,51,51]],"B":[6,[62,51,51,62,51,51,62]],"D":[6,[62,51,51,51,51,51,62]],"E":[6,[63,48,48,62,48,48,63]],"L":[6,[48,48,48,48,48,48,63]],"M":[7,[99,119,127,107,99,99,99]],"O":[6,[30,51,51,51,51,51,30]],"P":[6,[62,51,51,62,48,48,48]],"R":[6,[62,51,51,62,60,54,51]],"S":[6,[31,48,48,30,3,3,62]],"W":[7,[99,99,99,107,127,119,99]]};
function logoText(ctx, W, t, y, sx, gap, col) {
  let w = -gap; for (const ch of t) w += G[ch][0] * sx + gap;
  let X = Math.round((W - w) / 2); ctx.fillStyle = col;
  for (const ch of t) { const [n, rows] = G[ch]; for (let r = 0; r < 7; r++) for (let k = 0; k < n; k++) if (rows[r] & (1 << (n - 1 - k))) ctx.fillRect(X + k * sx, y + r * sx, sx, sx); X += n * sx + gap; }
}
const KNOBS = [
  { id: "L1", x: 14, y: 81, name: "MASTER" }, { id: "L2", x: 31, y: 81, name: "SELECT" },
  { id: "L3", x: 14, y: 64, name: "PRESETS" }, { id: "L4", x: 31, y: 64, name: "ALGORITHM" },
  { id: "K1", x: 91, y: 81, name: "KNOB1" }, { id: "K2", x: 109, y: 81, name: "KNOB2" },
  { id: "K3", x: 127, y: 81, name: "KNOB3" }, { id: "K4", x: 145, y: 81, name: "KNOB4" }];
const W = 162, D = 97, GEL_H = 1.0;
const PAD = { x: 118.15, y: 58.65, w: 63.8, h: 21.8, pitchX: 10, pitchY: 10, btn: 9.33 };   // gel buttons 9.33 square
const STOCK = ["FX","SEL","ENV","LFO","EDIT","GLO","HOME","SAVE","ARP","SEQ","PLAY/STOP","REC"];
const SCREEN = { x: 61.1, y: 70.2, s: 38 }, KEYS = { x: 81, y: 24.25, w: 148.8, h: 34.8, pitch: 9.1 };
const OCT = { x: 22.05, y: 51.3, w: 24.7, h: 7.6, kw: 10.85, kd: 6.95, pitch: 13 };

const P = (x, y) => new THREE.Vector3(x - W / 2, 0, -(y - D / 2));   // FM-1 mm -> world (front edge toward camera)
const mat = (hex, rough = 0.62) => new THREE.MeshStandardMaterial({ color: new THREE.Color(hex).convertSRGBToLinear(), roughness: rough, metalness: 0 });
const face = new THREE.Group(); groups.shell.add(face);
const gelMat = mat("#8f6dc6", 0.55), gelKey = mat("#b498e6", 0.45);
function roundRect(w, h, r) {
  const s = new THREE.Shape(), x = -w / 2, y = -h / 2;
  s.moveTo(x + r, y); s.lineTo(x + w - r, y); s.quadraticCurveTo(x + w, y, x + w, y + r); s.lineTo(x + w, y + h - r);
  s.quadraticCurveTo(x + w, y + h, x + w - r, y + h); s.lineTo(x + r, y + h); s.quadraticCurveTo(x, y + h, x, y + h - r);
  s.lineTo(x, y + r); s.quadraticCurveTo(x, y, x + r, y); return s;
}
function slab(w, h, t, r, m, bevel = 0.4) {
  const g = new THREE.ExtrudeGeometry(roundRect(w, h, r), { depth: t, bevelEnabled: bevel > 0, bevelSize: bevel, bevelThickness: bevel, bevelSegments: 2, curveSegments: 10 });
  g.rotateX(-Math.PI / 2); return new THREE.Mesh(g, m);
}

// Screen with the splash
{ const cv = document.createElement("canvas"); cv.width = cv.height = 256; const x = cv.getContext("2d");
  x.fillStyle = "#050505"; x.fillRect(0, 0, 256, 256); x.save(); x.translate(8, 30);
  logoText(x, 240, "BBL", 0, 12, 4, "#ff1494"); logoText(x, 240, "MOD", 91, 11, 8, "#ffffff"); logoText(x, 240, "SWAPPER", 179, 5, 2, "#ffffff"); x.restore();
  const bez = slab(SCREEN.s, SCREEN.s, 0.3, 3, mat("#050505", 0.3), 0); bez.position.copy(P(SCREEN.x, SCREEN.y)); face.add(bez);
  const t = new THREE.CanvasTexture(cv); t.encoding = THREE.sRGBEncoding;
  const lcd = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), new THREE.MeshBasicMaterial({ map: t }));
  lcd.rotation.x = -Math.PI / 2; lcd.position.copy(P(SCREEN.x, SCREEN.y)); lcd.position.y = 0.36; face.add(lcd); }
// Keyboard (stock gel, not editable yet): 16 keys starting on F, 11 "black" keys behind them on the white-key
// boundaries. Pitch 9.1, keys 16.4 deep, flared base ~9.8 wide, 1 mm proud (FM-1 model). Legends from photos.
const lineMat = mat("#4a4458", 0.5);
function legendPlane(text, w, h, px) {            // small printed legend on a gel key or the panel
  const cv = document.createElement("canvas"); cv.width = Math.round(w * 24); cv.height = Math.round(h * 24);
  const x = cv.getContext("2d"); x.fillStyle = "#3e3650"; x.font = `${px * 24}px BLBPixel`; x.textAlign = "center"; x.textBaseline = "middle";
  x.fillText(text, cv.width / 2, cv.height / 2);
  const t = new THREE.CanvasTexture(cv); t.encoding = THREE.sRGBEncoding; t.anisotropy = 4;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t, transparent: true })); m.rotation.x = -Math.PI / 2; return m;
}
const gelLegends = [];
function gelKeyAt(x, y, wBase, dBase, wTop, dTop) {   // flared gel key: thin wide base + rounded top, top at GEL_H
  const b = slab(wBase, dBase, 0.25, Math.min(wBase, dBase) / 2 - 0.01, gelKey, 0); b.position.copy(P(x, y)); face.add(b);
  const t = slab(wTop, dTop, GEL_H - 0.45, Math.min(wTop, dTop) / 2 - 0.2, gelKey, 0.2); t.position.copy(P(x, y)); t.position.y = 0.25; face.add(t);
}
{ const kb = slab(KEYS.w, KEYS.h, 0.02, 5, gelMat, 0); kb.position.copy(P(KEYS.x, KEYS.y)); face.add(kb);
  const p = KEYS.pitch, x0 = KEYS.x - 0.15 - 8 * p, yW = KEYS.y - 7.9, yB = KEYS.y + 8.1, LY = GEL_H + 0.03;
  for (let i = 0; i < 16; i++) {
    const x = x0 + p * (i + 0.5);
    gelKeyAt(x, yW, 9.6, 16.4, 7.4, 14.2);
    const l = new THREE.Mesh(new THREE.BoxGeometry(1.0, 0.06, 8), lineMat); l.position.copy(P(x, yW)); l.position.y = LY; face.add(l); }
  const BLACK = [[1,"OP1"],[2,"OP2"],[3,"OP3"],[5,"OP4"],[6,"OP5"],[8,"OP6"],[9,"PIT"],[10,"GLO"],[12,"MONO"],[13,"POLY"],[15,""]];
  for (const [b, name] of BLACK) {
    const x = x0 + p * b;
    gelKeyAt(x, yB, 9.6, 16.4, 7.4, 14.2);
    const l = new THREE.Mesh(new THREE.BoxGeometry(name ? 0.9 : 5.5, 0.06, name ? 4 : 0.9), lineMat); l.position.copy(P(x, name ? yB + 3 : yB)); l.position.y = LY; face.add(l);
    if (b === 15) l.rotation.y = Math.PI / 2;
    if (name) gelLegends.push([name, x, yB - 3, 7, 2.6, 1.7]); }
  const oc = slab(OCT.w, OCT.h, 0.02, 2.5, gelMat, 0); oc.position.copy(P(OCT.x, OCT.y)); face.add(oc);
  [["OCT-", -OCT.pitch / 2], ["OCT+", OCT.pitch / 2]].forEach(([n, d]) => { gelKeyAt(OCT.x + d, OCT.y, OCT.kw, OCT.kd, OCT.kw - 1.2, OCT.kd - 1.2);
    gelLegends.push([n, OCT.x + d, OCT.y, 10, 5, 2]); }); }
// Panel print (white, like the stock FM-1)
function panelPrint() {
  for (const [n, x, y, w, h, px] of gelLegends) { const m = legendPlane(n, w, h, px); m.position.copy(P(x, y)); m.position.y = GEL_H + 0.02; face.add(m); }
  const cv = document.createElement("canvas"); cv.width = W * 10; cv.height = D * 10; const x = cv.getContext("2d");
  x.fillStyle = "rgba(255,255,255,.92)"; x.font = "22px BLBPixel"; x.textAlign = "center"; x.textBaseline = "middle";
  for (const k of KNOBS) x.fillText(k.name, k.x * 10, (D - (k.y + 7)) * 10);
  const t = new THREE.CanvasTexture(cv); t.encoding = THREE.sRGBEncoding; t.anisotropy = 4;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(W, D), new THREE.MeshBasicMaterial({ map: t, transparent: true }));
  m.rotation.x = -Math.PI / 2; m.position.y = 0.02; face.add(m);
}
// 12-button tray: gel sheet with 9.33 mm square buttons on a 10 mm pitch
const padXY = i => { const r = Math.floor(i / 6), c = i % 6; return [PAD.x + (c - 2.5) * PAD.pitchX, PAD.y + (0.5 - r) * PAD.pitchY]; };
{ const t = slab(PAD.w, PAD.h, 0.02, 3, gelMat, 0); t.position.copy(P(PAD.x, PAD.y)); face.add(t);
  for (let i = 0; i < 12; i++) { const [x, y] = padXY(i); const b = slab(PAD.btn - 0.4, PAD.btn - 0.4, GEL_H - 0.2, 1.6, gelKey, 0.2); b.position.copy(P(x, y)); face.add(b); } }

STOCK.forEach((n, i) => { const [x, y] = padXY(i); gelLegends.push([n === "PLAY/STOP" ? "PLAY" : n, x, y, 9, 4, 2]); });
{ const g = new THREE.CylinderGeometry(3, 3, 10.8, 32), m = mat("#1b1b1f", 0.5); for (const k of KNOBS) { const s = new THREE.Mesh(g, m); s.position.copy(P(k.x, k.y)); s.position.y = 1.4; face.add(s); } }

return {KNOBS,P,mat,panelPrint};}
