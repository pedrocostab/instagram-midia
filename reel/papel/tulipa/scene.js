// A mania das tulipas (1637) — filme em papel recortado para o Reels do @mercadodeformafacil.
// Um mundo só: um mapa antigo da Holanda impresso no chão, Amsterdã com canal e a taverna do leilão, campos de
// tulipa com um gráfico de papel que sobe e despenca, a mesa dos historiadores e a balança "preço ≠ valor".
// A câmera corta entre os lugares no ritmo da narração (tempos de video.json).
import * as P2 from 'papercraft/lib/paperkit-2d.js';
import { makeCard } from 'papercraft/lib/paperkit-3d.js';
import { boxHouse } from 'papercraft/examples/built-ground.js';
import { polarCameraPos } from 'papercraft/lib/paper-motion.js';
import { createHarness } from './harness.js';

// ---- paleta (Holanda, século XVII, luz de fim de tarde): ocre de pergaminho, tijolo, azul Delft, tulipas vivas ----
const C = {
  ground: '#d9cfae', wash: '#c9c39a', washB: '#d8cca6', field: '#b9b37a',
  parch: '#efe0b8', parchD: '#d9c08a', sea: '#9fb7b4', seaD: '#7f9c9a', land: '#e3cf98', landD: '#c9ad6e', ink: '#3b2614',
  brick: '#a8503a', brickB: '#8a4632', brickC: '#6f5a46', slate: '#4d5560', white: '#f3ead6', delft: '#2f5f8f',
  canal: '#6f9aa0', canalD: '#557f86',
  tulR: '#d23a32', tulY: '#efb72e', tulP: '#b8467a', tulW: '#f4e6d0', leaf: '#5f7f3e', leafD: '#4a6630',
  up: '#4f9a5a', down: '#c8443a', gold: '#d9a83a', goldD: '#a77a22', wood: '#9a6a3c', woodD: '#6e4527',
  coatA: '#2c2a2e', coatB: '#5a3a2a', coatC: '#3f4f3a', coatD: '#6a2e2e', skin: '#f0d6b4',
};
const D = P2.draw2;
let rnd = P2.rng(1637);
const between = (a, b) => a + rnd() * (b - a);

// ---- lugares do mundo ----
const MAP = { x0: -9, x1: 10, z0: -10, z1: 9 };          // a folha do mapa
const lon2x = (lon) => (lon - 5.0) * 3.9, lat2z = (lat) => -(lat - 52.2) * 6.0;
const AMS = [lon2x(4.9), lat2z(52.37)];                   // Amsterdã no mapa
const TOWN = { x: 40, z: -2 };                            // a cidade (canal + taverna)
const CHART = { x: -38, z: -2 };                          // o gráfico entre os campos
const DESK = { x: 2, z: 30 };                             // historiadores + balança

const H = createHarness({
  ground: C.ground, bounds: { x0: -62, x1: 62, z0: -40, z1: 46 },
  view: { pitch: 46, dist: 40, target: [0, 1.5, 0] }, autoOpen: false, roam: true, crossTurn: 40,
  light: { leak: '#7a4a2a' },
});

// ---- o chão impresso: aguadas, campos listrados de tulipa, o canal, o mapa antigo, a mesa do gráfico ----
const NL = [[3.4, 51.37], [3.8, 51.75], [4.05, 51.98], [4.3, 52.12], [4.5, 52.4], [4.62, 52.75], [4.72, 52.96], [5.05, 53.08],
  [5.4, 53.2], [5.95, 53.42], [6.6, 53.47], [7.2, 53.25], [7.05, 52.65], [6.7, 52.05], [6.05, 51.85], [6.2, 51.4], [5.95, 50.78],
  [5.65, 50.8], [5.75, 51.2], [5.0, 51.42], [4.4, 51.36], [3.9, 51.22], [3.4, 51.37]];
const ZUIDER = [[5.0, 52.38], [5.05, 52.62], [5.1, 52.9], [5.35, 53.05], [5.62, 52.85], [5.85, 52.6], [5.7, 52.4], [5.35, 52.3], [5.1, 52.34]];
const ISLANDS = [[[4.75, 53.0], [4.9, 53.18], [5.0, 53.1], [4.85, 52.98]], [[5.15, 53.3], [5.6, 53.42], [5.6, 53.36], [5.2, 53.26]], [[5.75, 53.46], [6.3, 53.52], [6.3, 53.47], [5.8, 53.42]]];
const fieldStripes = [];   // retângulos de campos de tulipa (x, z, w, d, ângulo, cores)
for (const [fx, fz, fw, fd, fa] of [[-48, -14, 14, 9, 0.12], [-27, -16, 12, 8, -0.1], [-50, 10, 13, 10, -0.08], [-26, 13, 12, 9, 0.15], [-40, 24, 16, 8, 0.05], [20, 18, 12, 8, -0.12], [26, -22, 12, 7, 0.1]])
  fieldStripes.push({ fx, fz, fw, fd, fa, cols: [C.tulR, C.tulY, C.tulP, C.tulW, C.tulR, C.tulY].sort(() => rnd() - 0.5) });
const canalX = (z) => TOWN.x + 3 + Math.sin(z * 0.11) * 1.2;   // o canal de Amsterdã atravessa a cidade

H.printGround(({ g, ppu, X, Z, rnd: r, washes, torn, band, ribbon }) => {
  washes([C.wash, C.washB, C.wash, C.field, C.washB]);
  // campos de tulipa: papel rasgado em faixas de cor (cada faixa uma camada)
  for (const F of fieldStripes) {
    const ca = Math.cos(F.fa), sa = Math.sin(F.fa), at = ([u, v]) => [F.fx + u * ca - v * sa, F.fz + u * sa + v * ca];
    torn([[-F.fw / 2, -F.fd / 2], [F.fw / 2, -F.fd / 2], [F.fw / 2, F.fd / 2], [-F.fw / 2, F.fd / 2]].map(at), P2.rgba('#8f9a5a', 0.9));
    const n = F.cols.length, sh = F.fd / n;
    F.cols.forEach((c, i) => {
      const v0 = -F.fd / 2 + i * sh + 0.18, v1 = v0 + sh - 0.36;
      torn([[-F.fw / 2 + 0.4, v0], [F.fw / 2 - 0.4, v0], [F.fw / 2 - 0.4, v1], [-F.fw / 2 + 0.4, v1]].map(at), P2.rgba(c, 0.8), 'rgba(255,246,226,0.5)');
      for (let k = 0; k < F.fw * 4; k++) {   // pontinhos de flor na faixa
        const u = -F.fw / 2 + 0.6 + r() * (F.fw - 1.2), v = v0 + r() * (v1 - v0), [x, z] = at([u, v]);
        g.fillStyle = P2.rgba(P2.shade(c, r() < 0.5 ? -0.25 : 0.25), 0.8); g.beginPath(); g.arc(X(x), Z(z), (0.09 + r() * 0.08) * ppu, 0, 7); g.fill();
      }
    });
  }
  // o canal de Amsterdã
  torn(band(canalX, () => 3.2, -30, 26), '#efe4c6');
  torn(band(canalX, () => 2.6, -30, 26), C.canal, 'rgba(250,240,220,0.35)');
  ribbon(canalX, 1.6, P2.rgba(C.canalD, 0.5), -30, 26, 0.3);
  for (let k = 0; k < 160; k++) { const z = -30 + r() * 56, x = canalX(z) + (r() - 0.5) * 4, l = (0.5 + r()) * ppu;
    g.strokeStyle = P2.rgba(k % 3 ? '#f2ead4' : C.canalD, 0.8); g.lineWidth = 0.1 * ppu; g.beginPath(); g.moveTo(X(x) - l / 2, Z(z)); g.quadraticCurveTo(X(x), Z(z) - 0.1 * ppu, X(x) + l / 2, Z(z)); g.stroke(); }
  // ruas de pedra dos dois lados do canal
  for (const sd of [-1, 1]) ribbon((z) => canalX(z) + sd * 5.2, 3.6, P2.rgba('#cdb994', 0.85), -24, 22, 0.2);
  for (let k = 0; k < 900; k++) { const z = -24 + r() * 46, sd = r() < 0.5 ? -1 : 1, x = canalX(z) + sd * (3.6 + r() * 3.2);
    g.fillStyle = P2.rgba(r() < 0.5 ? '#a8936c' : '#e6d6b2', 0.55); g.fillRect(X(x), Z(z), 0.42 * ppu, 0.26 * ppu); }

  // ---- o mapa antigo: uma folha de pergaminho rasgada, mar, terra, a Zuiderzee, nomes e rosa dos ventos ----
  const sheet = [[MAP.x0, MAP.z0], [MAP.x1, MAP.z0 + 0.4], [MAP.x1 - 0.3, MAP.z1], [MAP.x0 + 0.2, MAP.z1 - 0.3]];
  torn(sheet.map(([x, z]) => [x + 0.5, z + 0.6]), 'rgba(90,60,30,0.28)', 'rgba(0,0,0,0)');   // sombra da folha
  torn(sheet, C.parch);
  torn([[MAP.x0 + 0.5, MAP.z0 + 0.5], [MAP.x1 - 0.5, MAP.z0 + 0.8], [MAP.x1 - 0.7, MAP.z1 - 0.5], [MAP.x0 + 0.6, MAP.z1 - 0.7]], C.sea, 'rgba(250,240,220,0.4)');
  g.strokeStyle = P2.rgba(C.seaD, 0.6); g.lineWidth = 0.07 * ppu;   // ondinhas do mar
  for (let k = 0; k < 70; k++) { const x = MAP.x0 + 1 + r() * 9, z = MAP.z0 + 1 + r() * 16, l = 0.5 * ppu;
    g.beginPath(); g.moveTo(X(x) - l, Z(z)); g.quadraticCurveTo(X(x) - l / 2, Z(z) - 0.15 * ppu, X(x), Z(z)); g.quadraticCurveTo(X(x) + l / 2, Z(z) + 0.15 * ppu, X(x) + l, Z(z)); g.stroke(); }
  const toW = (pts) => pts.map(([lo, la]) => [lon2x(lo), lat2z(la)]);
  torn(toW(NL).map(([x, z]) => [x, z]), C.landD, 'rgba(0,0,0,0)');
  torn(toW(NL).map(([x, z]) => [x + 0.15, z - 0.1]), C.land, 'rgba(255,246,226,0.5)');
  for (const isl of ISLANDS) torn(toW(isl), C.land, 'rgba(255,246,226,0.5)');
  torn(toW(ZUIDER), C.sea, 'rgba(250,240,220,0.4)');
  // terra: hachuras de campos e um rio
  g.strokeStyle = P2.rgba(C.landD, 0.55); g.lineWidth = 0.05 * ppu;
  for (let k = 0; k < 60; k++) { const lo = 4.3 + r() * 2.6, la = 51.5 + r() * 1.6, x = lon2x(lo), z = lat2z(la);
    g.beginPath(); g.moveTo(X(x), Z(z)); g.lineTo(X(x + 0.35), Z(z + 0.1)); g.stroke(); }
  // nomes (tinta escura, serifada)
  const label = (txt, x, z, size, col = C.ink, ital = false) => { g.save(); g.fillStyle = col; g.font = `${ital ? 'italic ' : ''}700 ${size * ppu}px Georgia, serif`; g.textAlign = 'center'; g.fillText(txt, X(x), Z(z)); g.restore(); };
  label('MAR DO NORTE', MAP.x0 + 4.2, -2.5, 0.7, P2.shade(C.seaD, -0.35), true);
  label('HOLANDA', lon2x(6.0), lat2z(52.05), 0.95);
  label('Amsterdã', AMS[0] - 0.4, AMS[1] - 0.7, 0.62);
  label('Haarlem', lon2x(4.64) - 1.6, lat2z(52.38) + 0.2, 0.45);
  label('Zuiderzee', lon2x(5.45), lat2z(52.7), 0.42, P2.shade(C.seaD, -0.3), true);
  g.fillStyle = C.down; g.beginPath(); g.arc(X(AMS[0]), Z(AMS[1]), 0.28 * ppu, 0, 7); g.fill();
  g.fillStyle = C.ink; g.beginPath(); g.arc(X(lon2x(4.64)), Z(lat2z(52.38)), 0.15 * ppu, 0, 7); g.fill();
  // rosa dos ventos no canto do mapa
  const rx = MAP.x1 - 2.6, rz = MAP.z1 - 2.8, R = 1.5;
  for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4, L = i % 2 ? R * 0.55 : R;
    g.fillStyle = i % 2 ? P2.rgba(C.delft, 0.75) : P2.rgba(C.ink, 0.85);
    g.beginPath(); g.moveTo(X(rx), Z(rz)); g.lineTo(X(rx + Math.cos(a - 0.2) * L * 0.3), Z(rz + Math.sin(a - 0.2) * L * 0.3)); g.lineTo(X(rx + Math.cos(a) * L), Z(rz + Math.sin(a) * L)); g.lineTo(X(rx + Math.cos(a + 0.2) * L * 0.3), Z(rz + Math.sin(a + 0.2) * L * 0.3)); g.closePath(); g.fill(); }
  label('N', rx, rz - R - 0.25, 0.5);
  // moldura do mapa
  g.strokeStyle = P2.rgba(C.ink, 0.55); g.lineWidth = 0.08 * ppu; g.strokeRect(X(MAP.x0 + 0.35), Z(MAP.z0 + 0.4), (MAP.x1 - MAP.x0 - 1) * ppu, (MAP.z1 - MAP.z0 - 1) * ppu);

  // ---- a lousa do gráfico (entre os campos): papel claro com grade, eixo e o título ----
  const cx0 = CHART.x - 9, cx1 = CHART.x + 9, cz0 = CHART.z - 5, cz1 = CHART.z + 4;
  torn([[cx0 + 0.4, cz0 + 0.5], [cx1 + 0.4, cz0 + 0.5], [cx1 + 0.4, cz1 + 0.5], [cx0 + 0.4, cz1 + 0.5]], 'rgba(80,50,20,0.25)', 'rgba(0,0,0,0)');
  torn([[cx0, cz0], [cx1, cz0], [cx1, cz1], [cx0, cz1]], '#f4ead2');
  g.strokeStyle = P2.rgba('#8b7a5a', 0.35); g.lineWidth = 0.04 * ppu;
  for (let x = cx0 + 1; x < cx1; x += 1) { g.beginPath(); g.moveTo(X(x), Z(cz0 + 0.5)); g.lineTo(X(x), Z(cz1 - 0.5)); g.stroke(); }
  for (let z = cz0 + 1; z < cz1; z += 1) { g.beginPath(); g.moveTo(X(cx0 + 0.5), Z(z)); g.lineTo(X(cx1 - 0.5), Z(z)); g.stroke(); }
  g.strokeStyle = C.ink; g.lineWidth = 0.12 * ppu; g.beginPath(); g.moveTo(X(cx0 + 0.8), Z(CHART.z + 1.6)); g.lineTo(X(cx1 - 0.6), Z(CHART.z + 1.6)); g.stroke();
  label('PREÇO DA TULIPA · 1636–1637', CHART.x, cz1 - 0.9, 0.55);

  // ---- a mesa dos historiadores: um tampo de madeira impresso sob os livros e a balança ----
  const dx0 = DESK.x - 9, dx1 = DESK.x + 9, dz0 = DESK.z - 5, dz1 = DESK.z + 5;
  torn([[dx0, dz0], [dx1, dz0], [dx1, dz1], [dx0, dz1]], C.wood);
  for (let k = 0; k < 9; k++) { const z = dz0 + 0.6 + k * 1.05; g.strokeStyle = P2.rgba(C.woodD, 0.55); g.lineWidth = 0.06 * ppu; g.beginPath(); g.moveTo(X(dx0 + 0.3), Z(z)); g.bezierCurveTo(X(dx0 + 6), Z(z + 0.2), X(dx1 - 6), Z(z - 0.2), X(dx1 - 0.3), Z(z)); g.stroke(); }
});

// ---- as peças ----
// texto num cartão: a impressão tem y para cima, então o texto é escrito num contexto desvirado
const text = (g, txt, x, y, size, col, { font = 'Georgia, serif', weight = 700, align = 'center' } = {}) => {
  g.save(); g.scale(1, -1); g.fillStyle = col; g.font = `${weight} ${size}px ${font}`; g.textAlign = align; g.textBaseline = 'middle'; g.fillText(txt, x, -y); g.restore();
};
const plain = (c, k = 0.5) => (P) => { P.gradient(P2.shade(c, 0.1), P2.shade(c, -0.12), 0.4); P.felt(k); P.innerShade(P2.shade(c, -0.55), { alpha: 0.3, blurPx: 8 }); };

// tulipa: caule, duas folhas e a taça de três pétalas (a "Semper Augustus" tem chamas brancas no vermelho)
function tulipPiece(col, { h = 2.6, flame = false } = {}) {
  return P2.drawnPiece((g, ink) => {
    g.fillStyle = ink(C.leafD); D.rect(g, -0.06, 0, 0.12, h * 0.72);
    g.fillStyle = ink(C.leaf); D.poly(g, [[-0.05, 0.05], [-0.55, h * 0.42], [-0.38, h * 0.5], [0.02, h * 0.2]]); D.poly(g, [[0.05, 0.05], [0.5, h * 0.33], [0.32, h * 0.4], [-0.02, h * 0.16]]);
    g.fillStyle = ink(P2.shade(col, -0.18)); D.ell(g, 0, h * 0.8, 0.42, 0.36);
    g.fillStyle = ink(col); D.poly(g, [[-0.42, h * 0.78], [-0.3, h], [-0.12, h * 0.86], [0, h * 1.02], [0.12, h * 0.86], [0.3, h], [0.42, h * 0.78], [0, h * 0.62]]);
    if (flame) { g.fillStyle = ink(C.tulW, 'print'); for (const fx of [-0.2, 0, 0.2]) D.poly(g, [[fx - 0.05, h * 0.68], [fx, h * 0.97], [fx + 0.05, h * 0.68]]); }
    g.fillStyle = ink(P2.shade(col, 0.3), 'print'); D.ell(g, -0.18, h * 0.85, 0.06, 0.12);
  }, { w: 1.3, h: h * 1.08, name: 'tulipa' });
}
// pessoa do século XVII: chapéu alto, gola branca, casaco; variações de cor e chapéu
function personPiece(coat, { hat = true, skirt = false, h = 3.2 } = {}) {
  return P2.drawnPiece((g, ink) => {
    g.fillStyle = ink('#2a2018'); D.rect(g, -0.32, 0, 0.24, 0.9); D.rect(g, 0.08, 0, 0.24, 0.9);
    g.fillStyle = ink(coat); if (skirt) D.poly(g, [[-0.75, 0.15], [0.75, 0.15], [0.42, h * 0.62], [-0.42, h * 0.62]]); else D.rect(g, -0.55, 0.7, 1.1, h * 0.42, 0.18);
    g.fillStyle = ink(P2.shade(coat, 0.18)); D.rect(g, -0.72, h * 0.3, 0.24, h * 0.32, 0.1); D.rect(g, 0.48, h * 0.3, 0.24, h * 0.32, 0.1);
    g.fillStyle = ink(C.white); D.ell(g, 0, h * 0.63, 0.55, 0.16);
    g.fillStyle = ink(C.skin); D.ell(g, 0, h * 0.75, 0.34, 0.38);
    g.fillStyle = ink('#2a1608', 'print'); D.ell(g, -0.12, h * 0.77, 0.04, 0.05); D.ell(g, 0.12, h * 0.77, 0.04, 0.05);
    g.fillStyle = ink('#b86a4a', 'print'); D.rect(g, -0.08, h * 0.69, 0.16, 0.03, 0.015);
    if (hat) { g.fillStyle = ink('#1f1c1e'); D.rect(g, -0.55, h * 0.86, 1.1, 0.12, 0.05); D.rect(g, -0.32, h * 0.86, 0.64, 0.62, 0.08); g.fillStyle = ink(C.gold, 'print'); D.rect(g, -0.32, h * 0.9, 0.64, 0.08); }
    else { g.fillStyle = ink(C.white); D.ell(g, 0, h * 0.86, 0.38, 0.22); }
    g.fillStyle = ink(C.gold, 'print'); for (const y of [0.4, 0.5, 0.6]) D.ell(g, 0.0, h * y, 0.045, 0.045);
  }, { w: 1.6, h: h * 1.1, name: 'pessoa' });
}
// cartão de texto (placa, balão, faixa): moldura colorida, papel claro, texto em tinta
function signPiece(lines, { w = 5, h = 2.2, bg = C.white, frame = C.delft, ink = C.ink, size = 0.9, post = 0, bubble = false } = {}) {
  const pts = bubble
    ? P2.fromDrawing((g) => { D.ell(g, 0, post + h / 2, w / 2, h / 2); D.poly(g, [[-0.4, post + 0.45], [0.3, post + 0.6], [-0.9, post + 0.02]]); if (post) D.rect(g, -0.08, 0, 0.16, post + 0.3); }, { w: w + 0.2, h: post + h + 0.2, name: 'balão' })
    : P2.fromDrawing((g) => { D.rect(g, -w / 2, post, w, h, 0.25); if (post) D.rect(g, -0.15, 0, 0.3, post + 0.1); }, { w: w + 0.2, h: post + h + 0.2, name: 'placa' });
  const paint = (P) => {
    const { box } = P;
    P.fill(post ? C.woodD : bg);
    P.parts((g, k) => {
      g.fillStyle = k(frame); if (bubble) D.ell(g, 0, post + h / 2, w / 2 - 0.02, h / 2 - 0.02); else D.rect(g, -w / 2, post, w, h, 0.25);
      g.fillStyle = k(bg); if (bubble) D.ell(g, 0, post + h / 2, w / 2 - 0.16, h / 2 - 0.16); else D.rect(g, -w / 2 + 0.16, post + 0.16, w - 0.32, h - 0.32, 0.18);
    });
    P.draw((g) => { const n = lines.length; lines.forEach((ln, i) => text(g, ln, 0, post + h / 2 + ((n - 1) / 2 - i) * size * 1.15, size, i === 0 ? ink : P2.shade(ink, 0.25))); });
    P.innerShade(P2.shade(frame, -0.5), { alpha: 0.22, blurPx: 6 });
    void box;
  };
  return [pts, paint];
}
// barra do gráfico (vela): corpo + pavio, verde subindo, vermelho caindo
function barPiece(hgt, col) {
  const pts = P2.fromDrawing((g) => { D.rect(g, -0.5, 0, 1.0, hgt, 0.08); D.rect(g, -0.08, hgt - 0.05, 0.16, 0.7); }, { w: 1.2, h: hgt + 0.8, name: 'barra' });
  return [pts, (P) => { P.gradient(P2.shade(col, 0.14), P2.shade(col, -0.16), 0.2); P.felt(0.4);
    P.parts((g, k) => { g.fillStyle = k(P2.shade(col, 0.22)); D.rect(g, -0.5, 0, 0.32, hgt, 0.06); g.fillStyle = k(P2.shade(col, -0.3), 'print'); D.rect(g, -0.08, hgt, 0.16, 0.7); });
    P.innerShade(P2.shade(col, -0.6), { alpha: 0.3, blurPx: 6 }); }];
}
const coinPiece = (r = 0.7) => [P2.fromDrawing((g) => D.ell(g, 0, r, r, r), { w: r * 2.1, h: r * 2.1, name: 'moeda' }), (P) => {
  P.gradient(P2.shade(C.gold, 0.18), C.goldD, 0.6); P.felt(0.3);
  P.parts((g, k) => { g.fillStyle = k(P2.shade(C.gold, 0.1)); D.ell(g, 0, r, r * 0.78, r * 0.78); });
  P.draw((g) => text(g, 'ƒ', 0, r * 0.97, r * 1.1, P2.shade(C.goldD, -0.35), { font: 'Georgia, serif', weight: 700 }));
  P.innerShade(P2.shade(C.goldD, -0.5), { alpha: 0.35, blurPx: 5 }); }];
// casinha de canal para o "preço de uma casa" no mapa (fachada de empena escalonada)
function gableFacade(col, { w = 2.4, h = 4 } = {}) {
  const s = w / 6, pts = [[-w / 2, 0], [w / 2, 0], [w / 2, h * 0.62], [w / 2 - s, h * 0.62], [w / 2 - s, h * 0.74], [w / 2 - 2 * s, h * 0.74], [w / 2 - 2 * s, h * 0.86], [w / 2 - 2.4 * s, h * 0.86], [w / 2 - 2.4 * s, h],
    [-w / 2 + 2.4 * s, h], [-w / 2 + 2.4 * s, h * 0.86], [-w / 2 + 2 * s, h * 0.86], [-w / 2 + 2 * s, h * 0.74], [-w / 2 + s, h * 0.74], [-w / 2 + s, h * 0.62], [-w / 2, h * 0.62]];
  return [pts, (P) => {
    P.gradient(P2.shade(col, 0.12), P2.shade(col, -0.12), 0.3); P.marks('brick', { color: P2.shade(col, -0.4), alpha: 0.45, size: 0.06 });
    P.parts((g, k) => {
      for (let r = 0; r < 3; r++) for (let c = 0; c < 2; c++) { g.fillStyle = k(C.white); D.rect(g, -w * 0.32 + c * w * 0.38, h * (0.12 + r * 0.2) + (r === 0 ? 0.25 : 0), w * 0.26, h * 0.15, 0.05);
        g.fillStyle = k(C.delft, 'print'); D.rect(g, -w * 0.32 + c * w * 0.38 + w * 0.04, h * (0.12 + r * 0.2) + (r === 0 ? 0.25 : 0) + h * 0.02, w * 0.18, h * 0.11); }
      g.fillStyle = k(C.white); D.ell(g, 0, h * 0.82, w * 0.09, w * 0.09);
      g.fillStyle = k(P2.shade(col, -0.35)); D.rect(g, -w * 0.12, 0, w * 0.24, h * 0.18, 0.06);
    });
    P.innerShade(P2.shade(col, -0.6), { alpha: 0.3, blurPx: 8 });
  }];
}
// salgueiro / choupo (crosses) e arbustos para encher o mundo
const poplar = () => { const h = between(6, 8); return [P2.roughen(P2.shape.radial(rnd, { cx: 0, cy: h * 0.58, rx: h * 0.16, ry: h * 0.42, lobes: 9, depth: 0.1, stalk: { w: 0.3, base: 0 } }), rnd), (P) => {
  P.gradient('#7f9a52', '#5c7438', 0.2); P.felt(0.5);
  P.parts((g, k) => { for (let i = 0; i < 18; i++) { g.fillStyle = k(i % 2 ? '#8fae5a' : '#56703a'); D.ell(g, (rnd() - 0.5) * h * 0.22, h * (0.25 + rnd() * 0.65), 0.28, 0.45, rnd() - 0.5); }
    g.fillStyle = k('#6e4a2a'); D.rect(g, -0.15, 0, 0.3, h * 0.22); });
  P.innerShade('#2e3a1a', { alpha: 0.35, blurPx: 8 }); }]; };
const bush = () => { const w = between(2.6, 3.6); return [P2.roughen(P2.shape.mound(rnd, { w, h: w * 0.5, lobes: 6, depth: 0.2 }), rnd), (P) => {
  P.gradient('#7a9550', '#566f36', 0.3); P.felt(0.5);
  P.parts((g, k) => { for (let i = 0; i < 10; i++) { g.fillStyle = k(i % 3 ? '#8aa75a' : '#c94a3a', i % 3 ? undefined : 'print'); D.ell(g, (rnd() - 0.5) * w * 0.7, w * (0.1 + rnd() * 0.3), i % 3 ? 0.3 : 0.12, i % 3 ? 0.22 : 0.12); } });
  P.innerShade('#2e3a1a', { alpha: 0.35, blurPx: 8 }); }]; };

// moinho: corpo de tijolo, telhado, e as pás num cartão que gira em volta do eixo
const mills = [];
function windmill(x, z, s = 1) {
  const grp = new H.THREE.Group();
  const body = P2.fromDrawing((g) => { D.poly(g, [[-1.3, 0], [1.3, 0], [0.9, 4.2], [-0.9, 4.2]]); D.poly(g, [[-1.05, 4.1], [1.05, 4.1], [0, 5.4]]); }, { w: 2.8, h: 5.6, name: 'moinho' });
  const bodyCard = makeCard(body, { paper: H.paper, thickness: 0.08, edgeWidth: 0.08, pxPerUnit: 48, seed: 900 + mills.length, paint: (P) => {
    P.gradient('#a85a40', '#7d4030', 0.3); P.marks('brick', { color: '#4a2214', alpha: 0.45, size: 0.06 });
    P.parts((g, k) => { g.fillStyle = k(C.slate); D.poly(g, [[-1.05, 4.1], [1.05, 4.1], [0, 5.4]]); g.fillStyle = k(C.white); D.rect(g, -0.35, 0, 0.7, 1.2, 0.3); D.rect(g, -0.25, 2.4, 0.5, 0.6, 0.1); g.fillStyle = k(C.delft, 'print'); D.rect(g, -0.18, 2.5, 0.36, 0.42); });
    P.innerShade('#3a1a0a', { alpha: 0.3, blurPx: 8 }); } });
  grp.add(bodyCard);
  const sail = P2.fromDrawing((g) => { g.translate(0, 3.8); for (let i = 0; i < 4; i++) { g.save(); g.rotate(i * Math.PI / 2); D.rect(g, -0.08, 0, 0.16, 3.4); D.rect(g, 0.08, 0.7, 0.75, 2.6, 0.05); g.restore(); } D.ell(g, 0, 0, 0.3, 0.3); }, { w: 7.8, h: 7.6, name: 'pás' });
  const cy = -3.8;
  const sailCard = makeCard(sail.map(([px, py]) => [px, py - cy]), { paper: H.paper, thickness: 0.06, edgeWidth: 0.06, pxPerUnit: 40, seed: 950 + mills.length, folds: [], back: 'mirror', paint: (P) => {
    P.fill('#ead9b4'); P.marks('hatch', { color: '#8a6a40', alpha: 0.5, size: 0.05 }); P.innerShade('#4a3018', { alpha: 0.3, blurPx: 6 }); } });
  const pivot = new H.THREE.Group(); pivot.position.set(0, 4.3, 0.18); sailCard.position.set(0, cy, 0); pivot.add(sailCard); grp.add(pivot);
  mills.push(pivot);
  const h = H.popup(null, null, { node: grp, height: 5.4, x, z, yaw: 0, scale: s }); BUILT.push(h); return h;
}

// ---- montar o mundo ----
const BUILT = [];
const pop = (pts, paint, o) => { const h = H.popup(pts, paint, o); BUILT.push(h); return h; };
const S = {};   // as peças que a câmera e os cues usam

// 1) o mapa: alfinete em Amsterdã, tulipa = casinha, o cartucho "1637"
{
  const [ax, az] = AMS;
  S.pin = pop(...(() => { const pts = P2.fromDrawing((g) => { D.rect(g, -0.06, 0, 0.12, 1.8); D.ell(g, 0, 2.1, 0.42, 0.42); }, { w: 1, h: 2.6, name: 'alfinete' });
    return [pts, (P) => { P.fill('#6a6a6a'); P.parts((g, k) => { g.fillStyle = k(C.down); D.ell(g, 0, 2.1, 0.42, 0.42); g.fillStyle = k('#f08a7a', 'print'); D.ell(g, -0.12, 2.22, 0.12, 0.1); }); }]; })(), { x: ax, z: az + 0.2, yaw: 0, scale: 1.1 });
  S.mapTulip = pop(...tulipPiece(C.tulR, { flame: true, h: 2.9 }), { x: ax - 2.6, z: az + 2.4, yaw: 0, scale: 1.2, sway: 0.4 });
  S.equals = pop(...signPiece(['='], { w: 1.4, h: 1.3, size: 1.1, frame: C.ink, bg: C.parch }), { x: ax, z: az + 2.5, yaw: 0 });
  S.mapHouse = pop(...gableFacade(C.brick, { w: 2.2, h: 3.6 }), { x: ax + 2.5, z: az + 2.4, yaw: 0 });
  S.year = pop(...signPiece(['1637'], { w: 5.2, h: 2.1, size: 1.35, frame: C.down, bg: C.parch }), { x: ax + 0.4, z: az - 3.4, yaw: 0, scale: 1.15 });
  // tulipas e moinhos à volta da folha do mapa (o mundo continua além dela)
  for (let i = 0; i < 26; i++) { const a = rnd() * 6.283, r = 13 + rnd() * 6; pop(...tulipPiece([C.tulR, C.tulY, C.tulP, C.tulW][i % 4], { flame: i % 5 === 0 }), { x: Math.cos(a) * r, z: Math.sin(a) * r * 0.8, cross: true, sway: 0.6, scale: between(0.9, 1.2) }); }
  S.mapMill = windmill(-12, -9, 1.1); windmill(14, 6, 0.9);
  for (const [x, z] of [[-13, 4], [13, -8], [-15, -2], [16, 1], [-11, 11], [12, 12]]) pop(...bush(), { x, z, sway: 0.3 });
  for (const [x, z] of [[-16, -13], [17, -12], [18, 9], [-17, 8]]) pop(...poplar(), { x, z, cross: true, sway: 0.4 });
}

// 2) Amsterdã: casas de canal dos dois lados, a taverna, a placa e a multidão do leilão
{
  const cols = [C.brick, C.brickB, C.brickC, '#7a3a2a', '#556a5a', '#8a6a4a'];
  const houseAt = (x, z, i, big = false) => {
    const node = boxHouse({ colors: { wall: cols[i % cols.length], roof: C.slate, window: '#f6e3a8', door: C.delft, ink: C.ink, chimney: '#7a3a2a' },
      w: big ? 7 : between(3.2, 4.2), d: big ? 5 : 3.6, wallH: big ? 4.2 : between(4.2, 5.6), roofH: big ? 2.6 : 2.2, windows: big ? 3 : 2, paper: H.paper, seed: 40 + i });
    return pop(null, null, { node, height: 7, x, z, yaw: 0 });
  };
  S.houses = [];
  let i = 0;
  for (let z = -22; z <= 14; z += 4.6) { if (z < TOWN.z - 4 || z > TOWN.z + 13) S.houses.push(houseAt(canalX(z) - 9.2, z, i)); i++; S.houses.push(houseAt(canalX(z) + 9.4, z + 2.2, i++)); }
  S.tavern = houseAt(TOWN.x - 4.2, TOWN.z - 1.5, 3, true);
  S.tavernSign = pop(...signPiece(['TAVERNA'], { w: 4.6, h: 1.4, size: 0.8, frame: C.woodD, bg: '#f0dfb6', post: 2.2 }), { x: TOWN.x - 0.6, z: TOWN.z + 2.6, yaw: 0 });
  S.crowd = [];
  const coats = [C.coatA, C.coatB, C.coatC, C.coatD, '#3a4a6a', C.coatA, '#5a4a3a'];
  const spots = [[-6.5, 4.2], [-4.6, 5.4], [-2.6, 4.6], [-7.8, 6.2], [-0.9, 5.9], [-5.6, 7.1], [-3.2, 7.6]];
  spots.forEach(([dx, dz], k) => S.crowd.push(pop(...personPiece(coats[k], { hat: k % 3 !== 2, skirt: k % 3 === 2 }), { x: TOWN.x + dx, z: TOWN.z + dz, yaw: (k % 2 ? 0.25 : -0.2), scale: between(0.92, 1.05) })));
  S.auctioneer = pop(...personPiece('#6a2e2e', { h: 3.4 }), { x: TOWN.x - 4.4, z: TOWN.z + 2.4, yaw: 0, scale: 1.05 });
  S.lotTulip = pop(...tulipPiece(C.tulR, { flame: true, h: 2.2 }), { x: TOWN.x - 2.9, z: TOWN.z + 2.6, yaw: 0, scale: 1 });
  S.bubble = pop(...signPiece(['Alguém paga', 'mais amanhã!'], { w: 6.4, h: 3.0, size: 0.78, frame: C.ink, bg: '#fff8e8', bubble: true, post: 3.4 }), { x: TOWN.x - 3.2, z: TOWN.z + 7.0, yaw: 0, scale: 0.8 });
  S.coinsTown = [0, 1, 2].map((k) => pop(...coinPiece(0.55), { x: TOWN.x - 1.6 + k * 1.2, z: TOWN.z + 8.8, yaw: 0.1 * k }));
  S.question = pop(...signPiece(['?'], { w: 2.4, h: 2.4, size: 1.8, frame: C.down, bg: '#fff8e8', bubble: true, post: 2.6 }), { x: TOWN.x - 4.4, z: TOWN.z + 4.6, yaw: 0 });
  // barquinho no canal e árvores na margem
  for (const z of [-20, -8, 10, 20]) pop(...poplar(), { x: canalX(z) + (z % 2 ? -5.4 : 5.6), z: z + 1, cross: true, sway: 0.4 });
  windmill(TOWN.x + 16, -18, 1); windmill(TOWN.x - 16, 18, 0.95);
}

// 3) o gráfico: velas verdes sobem uma a uma; no crash elas tombam e entram velas vermelhas cada vez menores
{
  const up = [1.0, 1.4, 1.9, 2.4, 3.2, 4.0, 5.2, 6.6];
  const dn = [5.0, 3.2, 1.9, 1.1, 0.6];
  S.upBars = up.map((h, k) => pop(...barPiece(h, C.up), { x: CHART.x - 7 + k * 1.25, z: CHART.z + 1.6, yaw: 0 }));
  S.dnBars = dn.map((h, k) => pop(...barPiece(h, C.down), { x: CHART.x + 3.2 + k * 1.25, z: CHART.z + 1.3, yaw: 0 }));
  // tulipas nos campos em volta do gráfico (crosses que balançam) e as que tombam no crash
  S.fieldTulips = [];
  for (const F of fieldStripes.slice(0, 5)) {
    const ca = Math.cos(F.fa), sa = Math.sin(F.fa);
    for (let k = 0; k < 14; k++) { const u = -F.fw / 2 + 1 + rnd() * (F.fw - 2), v = -F.fd / 2 + 1 + rnd() * (F.fd - 2), x = F.fx + u * ca - v * sa, z = F.fz + u * sa + v * ca;
      S.fieldTulips.push(pop(...tulipPiece(F.cols[Math.floor(rnd() * F.cols.length)], { flame: rnd() < 0.2 }), { x, z, cross: true, sway: 0.7, scale: between(0.85, 1.15) })); }
  }
  S.farmer = pop(...personPiece(C.coatC, { hat: false, skirt: true }), { x: CHART.x + 10.5, z: CHART.z + 5, yaw: -0.3 });
  windmill(CHART.x - 14, CHART.z - 10, 1.1); windmill(CHART.x + 13, CHART.z - 12, 0.9);
  for (const [x, z] of [[-30, 4], [-46, -4], [-33, -10], [-45, 6]]) pop(...bush(), { x, z, sway: 0.3 });
}

// 4) os historiadores e a balança
{
  const book = (col, w, h) => [P2.shape.rect(w, h), (P) => { P.gradient(P2.shade(col, 0.12), P2.shade(col, -0.15), 0.2);
    P.parts((g, k) => { g.fillStyle = k(C.gold, 'print'); D.rect(g, -w / 2, h * 0.18, w, h * 0.06); D.rect(g, -w / 2, h * 0.78, w, h * 0.06); g.fillStyle = k(P2.shade(col, 0.25)); D.rect(g, -w * 0.32, h * 0.35, w * 0.64, h * 0.3, 0.05); });
    P.innerShade(P2.shade(col, -0.6), { alpha: 0.3, blurPx: 6 }); }];
  S.books = [['#6a2e2e', 1.0, 4.2], ['#2f5f8f', 0.8, 3.6], ['#4f6a3a', 1.1, 4.6], ['#8a5a2a', 0.9, 3.9], ['#3a3a4a', 1.0, 4.3]]
    .map(([c, w, h], k) => pop(...book(c, w, h), { x: DESK.x - 7.2 + k * 1.05, z: DESK.z - 2.4, yaw: 0 }));
  S.scroll = pop(...signPiece(['A lenda', 'foi maior'], { w: 5, h: 2.8, size: 0.72, frame: '#b98a4a', bg: C.parch }), { x: DESK.x - 3.6, z: DESK.z + 0.2, yaw: 0.1 });
  S.historian = pop(...personPiece('#3a3a4a', { h: 3.3 }), { x: DESK.x - 9.2, z: DESK.z + 1.4, yaw: 0.3 });
  // a balança: coluna, braço, dois pratos; moedas de um lado, tulipa do outro
  const bal = P2.fromDrawing((g) => { D.rect(g, -0.15, 0, 0.3, 4.6); D.rect(g, -1.1, 0, 2.2, 0.35, 0.1); D.rect(g, -3.4, 4.3, 6.8, 0.22, 0.08); D.ell(g, 0, 4.6, 0.3, 0.3);
    for (const s of [-1, 1]) { D.rect(g, s * 3.0 - 0.04, 2.4, 0.08, 2.0); D.poly(g, [[s * 3 - 1.2, 2.5], [s * 3 + 1.2, 2.5], [s * 3 + 0.8, 2.1], [s * 3 - 0.8, 2.1]]); } }, { w: 9, h: 5.2, name: 'balança' });
  S.scale = pop(bal, (P) => { P.gradient(P2.shade(C.gold, 0.15), C.goldD, 0.4); P.felt(0.3); P.innerShade(P2.shade(C.goldD, -0.6), { alpha: 0.35, blurPx: 6 }); }, { x: DESK.x + 3.4, z: DESK.z - 0.6, yaw: 0 });
  S.scaleCoins = [0, 1, 2].map((k) => pop(...coinPiece(0.45), { x: DESK.x + 0.4 + k * 0.5 - 0.5, z: DESK.z - 0.4 + k * 0.05, yaw: 0, scale: 1 }));
  S.scaleTulip = pop(...tulipPiece(C.tulR, { flame: true, h: 1.9 }), { x: DESK.x + 6.4, z: DESK.z - 0.4, yaw: 0, scale: 1 });
  S.banner = pop(...signPiece(['PREÇO ≠ VALOR'], { w: 8.4, h: 1.8, size: 0.95, frame: C.delft, bg: '#fff8e8' }), { x: DESK.x + 3.4, z: DESK.z + 3.6, yaw: 0 });
  S.lesson = pop(...signPiece(['preço: o que você paga', 'valor: outra coisa'], { w: 8.6, h: 2.6, size: 0.6, frame: C.ink, bg: C.parch }), { x: DESK.x + 3.4, z: DESK.z + 6.6, yaw: 0, scale: 0.95 });
  for (const [x, z] of [[DESK.x - 13, DESK.z - 4], [DESK.x + 13, DESK.z - 3], [DESK.x - 12, DESK.z + 6], [DESK.x + 14, DESK.z + 6]]) pop(...poplar(), { x, z, cross: true, sway: 0.4 });
  windmill(DESK.x - 16, DESK.z - 8, 1); windmill(DESK.x + 17, DESK.z - 9, 0.9);
  S.handle = pop(...signPiece(['@mercadodeformafacil'], { w: 9.4, h: 1.7, size: 0.78, frame: C.up, bg: '#fff8e8' }), { x: AMS[0] + 0.2, z: AMS[1] + 6.2, yaw: 0 });
}

// ---- vida: pás dos moinhos girando, um pouco de vento ----
H.onStep((t) => { mills.forEach((p, i) => { p.rotation.z = -t * (0.55 + i * 0.07) - i; }); });

// ---- roteiro: tempos das cenas da narração (video.json do Reels) ----
const T = [0, 5.025, 8.369, 11.122, 14.763, 17.802, 22.254, 25.575, 30.3, 34.69];
const ease = (u) => (u <= 0 ? 0 : u >= 1 ? 1 : u * u * (3 - 2 * u));
const lerp = (a, b, u) => a + (b - a) * u, lerp3 = (a, b, u) => a.map((v, i) => lerp(v, b[i], u));
// cada plano: alvo, azimute (rad), inclinação (graus) e distância, do início ao fim do plano
const SHOTS = [
  { a: { tgt: [AMS[0] + 2.5, 1, AMS[1] + 1], az: -0.2, p: 56, d: 64 }, b: { tgt: [AMS[0] + 0.6, 1.6, AMS[1] + 0.8], az: 0.05, p: 44, d: 27 } },   // o mapa: desce até Amsterdã
  { a: { tgt: [TOWN.x - 3, 2.5, TOWN.z + 2], az: 0.35, p: 30, d: 30 }, b: { tgt: [TOWN.x - 3, 2.6, TOWN.z + 3], az: -0.05, p: 26, d: 22 } },  // a taverna
  { a: { tgt: [CHART.x - 2, 2, CHART.z + 1], az: -0.3, p: 34, d: 28 }, b: { tgt: [CHART.x + 0, 3, CHART.z + 1], az: 0.05, p: 26, d: 26 } }, // o preço sobe
  { a: { tgt: [TOWN.x - 3.5, 2.8, TOWN.z + 4], az: -0.3, p: 24, d: 18 }, b: { tgt: [TOWN.x - 3, 2.8, TOWN.z + 4.5], az: 0.25, p: 22, d: 17 } },   // a multidão
  { a: { tgt: [TOWN.x - 3.5, 2.2, TOWN.z + 4], az: 0.1, p: 30, d: 19 }, b: { tgt: [TOWN.x - 3.5, 2.0, TOWN.z + 4], az: 0.0, p: 40, d: 24 } },     // ninguém quis pagar
  { a: { tgt: [CHART.x + 1, 2.5, CHART.z + 1], az: 0.25, p: 28, d: 24 }, b: { tgt: [CHART.x + 3, 1.6, CHART.z + 1], az: -0.15, p: 36, d: 30 } },  // o crash
  { a: { tgt: [DESK.x - 5, 2, DESK.z - 1], az: -0.35, p: 34, d: 20 }, b: { tgt: [DESK.x - 4, 2.2, DESK.z], az: 0.0, p: 30, d: 18 } },            // os historiadores
  { a: { tgt: [DESK.x + 3.4, 2.6, DESK.z + 1.5], az: 0.3, p: 30, d: 22 }, b: { tgt: [DESK.x + 3.4, 2.8, DESK.z + 2.5], az: -0.1, p: 26, d: 21 } }, // preço ≠ valor
  { a: { tgt: [AMS[0], 1.5, AMS[1] + 4], az: 0.1, p: 40, d: 24 }, b: { tgt: [AMS[0], 1.2, AMS[1] + 3], az: -0.05, p: 50, d: 44 } },              // final: o @ e o mapa
];
const camAt = (t) => {
  let i = 0; while (i < SHOTS.length - 1 && t >= T[i + 1]) i++;
  const s = SHOTS[i], u = ease((t - T[i]) / (T[i + 1] - T[i]));
  const tgt = lerp3(s.a.tgt, s.b.tgt, u), az = lerp(s.a.az, s.b.az, u), p = lerp(s.a.p, s.b.p, u), d = lerp(s.a.d, s.b.d, u);
  return { tgt, pos: polarCameraPos({ target: tgt, azim: az, pitchDeg: p, dist: d, time: t, drift: 0.15 }) };
};
H.setCameraController((t, dt, ctx) => {
  const c = camAt(t);
  ctx.target.set(...c.tgt); ctx.camera.position.set(...c.pos); ctx.camera.lookAt(ctx.target);
  ctx.setFocus(...c.tgt); ctx.fitShadow(ctx.lights, ctx.target);
  ctx.post.o.focusBand = 0.42; ctx.post.o.maxBlur = 14;
});

// ---- os cues: o que sobe e o que tomba em cada cena ----
const raise = (list, t0, gap = 0.08) => list.forEach((h, k) => H.fold(h, true, t0 + k * gap));
const drop = (list, t0, gap = 0.08) => list.forEach((h, k) => H.fold(h, false, t0 + k * gap));
const ALL = () => BUILT;
const special = new Set();
const mark = (...hs) => hs.flat().forEach((h) => special.add(h));
mark(S.pin, S.mapTulip, S.equals, S.mapHouse, S.year, S.crowd, S.auctioneer, S.lotTulip, S.bubble, S.question, S.coinsTown, S.upBars, S.dnBars,
  S.books, S.scroll, S.historian, S.scale, S.scaleCoins, S.scaleTulip, S.banner, S.lesson, S.handle, S.tavernSign);
H.cue(0.0, () => ALL().forEach((h) => { if (!special.has(h)) H.fold(h, true, 0.05 + ((h.id * 37) % 23) / 60); }));   // o mundo já em pé
H.cue(0.25, () => { H.fold(S.pin, true, 0); H.fold(S.year, true, 0.35); });
H.cue(2.4, () => { H.fold(S.mapTulip, true, 0); H.fold(S.equals, true, 0.25); H.fold(S.mapHouse, true, 0.5); });
H.cue(4.6, () => { H.fold(S.tavernSign, true, 0); H.fold(S.auctioneer, true, 0.1); H.fold(S.lotTulip, true, 0.2); });
H.cue(5.6, () => raise(S.crowd, 0, 0.12));
H.cue(8.5, () => raise(S.upBars, 0, 0.28));
H.cue(11.4, () => { H.fold(S.bubble, true, 0); raise(S.coinsTown, 0.4, 0.15); });
H.cue(14.6, () => { H.fold(S.bubble, false, 0); drop(S.crowd, 0.3, 0.1); drop(S.coinsTown, 0.2, 0.1); });
H.cue(15.6, () => H.fold(S.question, true, 0));
H.cue(17.9, () => { drop(S.upBars.slice().reverse(), 0.2, 0.18); raise(S.dnBars, 0.9, 0.35); drop(S.fieldTulips.filter((_, k) => k % 2 === 0), 1.2, 0.02); });
H.cue(22.0, () => { raise(S.books, 0, 0.12); H.fold(S.historian, true, 0.3); H.fold(S.scroll, true, 0.9); });
H.cue(25.4, () => { H.fold(S.scale, true, 0); raise(S.scaleCoins, 0.4, 0.12); H.fold(S.scaleTulip, true, 0.6); H.fold(S.banner, true, 1.4); H.fold(S.lesson, true, 2.6); });
H.cue(30.2, () => { H.fold(S.handle, true, 0.2); });

// peças com texto ou que só existem num momento ficam invisíveis enquanto deitadas (não se leem antes da hora)
const keepFlat = new Set([...S.fieldTulips]);
H.onStep(() => { for (const h of special) if (!keepFlat.has(h)) h.group.visible = h.p > 0.03 || h.open > 0.5; });
window.__S = S; window.__special = special; window.__BUILT = BUILT;
H.start();
