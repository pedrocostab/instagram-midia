// Motor genérico de Reels em papel recortado: lê spec.json (gerado por gerar.py a partir do conteudo.json + tempos da
// narração) e monta um mundo de papel com uma "vinheta" por cena da narração; a câmera corta de vinheta em vinheta.
// Temas por perfil: mercado (pergaminho/campo), agents (mesa de tecnologia), unbroken (fórum romano ao entardecer).
import * as P2 from 'papercraft/lib/paperkit-2d.js';
import { makeCard } from 'papercraft/lib/paperkit-3d.js';
import { polarCameraPos } from 'papercraft/lib/paper-motion.js';
import { createHarness } from './harness.js';

const Q = new URLSearchParams(location.search);
const SPEC = await (await fetch(Q.get('spec') || 'spec.json')).json();
const D = P2.draw2;
let rnd = P2.rng(SPEC.seed || 7);
const between = (a, b) => a + rnd() * (b - a);
const pick = (arr) => arr[Math.floor(rnd() * arr.length)];

// ---- temas ----
const THEMES = {
  mercado: { ground: '#d9cfae', washes: ['#c9c39a', '#d8cca6', '#c9c39a', '#b9b37a'], ink: '#3b2614', paper: '#f6ecd2', frame: '#2f5f8f', accent: '#4f9a5a', accent2: '#c8443a', font: 'Georgia, serif',
    patch: '#efe0b8', patchLine: '#b9a072', bars: { up: '#4f9a5a', down: '#c8443a' }, leak: '#7a4a2a' },
  agents: { ground: '#9db6b8', washes: ['#8fabb0', '#a9c0c0', '#97b2b6', '#86a3aa'], ink: '#1d2a3a', paper: '#f3f1ea', frame: '#2a7fa8', accent: '#26a7b8', accent2: '#7b5cc4', font: 'Poppins, sans-serif',
    patch: '#dfe4e2', patchLine: '#5d8fa3', bars: { up: '#26a7b8', down: '#d0574a' }, leak: '#3a4a6a' },
  unbroken: { ground: '#d6c7a8', washes: ['#cbb995', '#dccdad', '#c6b18a', '#bfa67c'], ink: '#2a1a10', paper: '#f4ead4', frame: '#8a2a20', accent: '#d9a23a', accent2: '#8a2a20', font: 'Georgia, serif',
    patch: '#e8dcc0', patchLine: '#a88f66', bars: { up: '#c9962e', down: '#8a2a20' }, leak: '#6a3a20' },
};
const TH = THEMES[SPEC.perfil] || THEMES.mercado;

// ---- layout: vinhetas numa trilha em zigue-zague ----
const N = SPEC.cenas.length;
const SPOT = SPEC.cenas.map((_, i) => [(i % 2 ? 1 : -1) * 15 + (i % 3 - 1) * 3, -i * 30 + 120]);
const zs = SPOT.map((s) => s[1]);
const B = { x0: -60, x1: 60, z0: Math.min(...zs) - 40, z1: Math.max(...zs) + 40 };
const H = createHarness({ ground: TH.ground, bounds: B, view: { pitch: 40, dist: 26, target: [SPOT[0][0], 2, SPOT[0][1]] }, autoOpen: false, roam: true, crossTurn: 40, light: { leak: TH.leak } });

// ---- chão impresso: aguadas, um "tapete" de papel sob cada vinheta, marcas do tema, a trilha entre vinhetas ----
const pathX = (z) => { // passa pelas vinhetas
  let k = Math.max(0, Math.min(N - 1, (120 - z) / 30)); const i = Math.floor(k), f = k - i, a = SPOT[i], b = SPOT[Math.min(N - 1, i + 1)];
  return a[0] + (b[0] - a[0]) * (f * f * (3 - 2 * f));
};
H.printGround(({ g, ppu, X, Z, rnd: r, washes, torn, band, ribbon }) => {
  washes(TH.washes);
  torn(band(pathX, () => 2.4, B.z0, B.z1), P2.rgba(TH.patch, 0.85));
  ribbon(pathX, 1.2, P2.rgba(P2.shade(TH.patch, 0.08), 0.6), B.z0, B.z1, 0.3);
  for (const [sx, sz] of SPOT) {
    const w = 13, d = 10, jit = () => (r() - 0.5) * 0.8;
    torn([[sx - w / 2 + 0.5 + jit(), sz - d / 2 + 0.6 + jit()], [sx + w / 2 + 0.5 + jit(), sz - d / 2 + 0.6], [sx + w / 2 + 0.5, sz + d / 2 + 0.6 + jit()], [sx - w / 2 + 0.5, sz + d / 2 + 0.6]], 'rgba(60,40,20,0.22)', 'rgba(0,0,0,0)');
    torn([[sx - w / 2 + jit(), sz - d / 2 + jit()], [sx + w / 2 + jit(), sz - d / 2], [sx + w / 2, sz + d / 2 + jit()], [sx - w / 2, sz + d / 2]], TH.patch);
    g.strokeStyle = P2.rgba(TH.patchLine, 0.35); g.lineWidth = 0.05 * ppu;
    if (SPEC.perfil === 'agents') {   // trilhas de circuito
      for (let k = 0; k < 14; k++) { let x = sx - w / 2 + 0.8 + r() * (w - 1.6), z = sz - d / 2 + 0.8 + r() * (d - 1.6); g.beginPath(); g.moveTo(X(x), Z(z));
        for (let s = 0; s < 3; s++) { if (s % 2) z += (r() - 0.5) * 3; else x += (r() - 0.5) * 4; g.lineTo(X(x), Z(z)); } g.stroke(); g.fillStyle = P2.rgba(TH.patchLine, 0.5); g.beginPath(); g.arc(X(x), Z(z), 0.12 * ppu, 0, 7); g.fill(); }
    } else if (SPEC.perfil === 'unbroken') {   // lajotas de pedra
      for (let x = sx - w / 2 + 1.6; x < sx + w / 2 - 0.4; x += 1.6) { g.beginPath(); g.moveTo(X(x), Z(sz - d / 2 + 0.4)); g.lineTo(X(x), Z(sz + d / 2 - 0.4)); g.stroke(); }
      for (let z = sz - d / 2 + 1.6; z < sz + d / 2 - 0.4; z += 1.6) { g.beginPath(); g.moveTo(X(sx - w / 2 + 0.4), Z(z)); g.lineTo(X(sx + w / 2 - 0.4), Z(z)); g.stroke(); }
    } else {   // papel quadriculado de caderno de contas
      for (let z = sz - d / 2 + 0.8; z < sz + d / 2 - 0.3; z += 0.8) { g.beginPath(); g.moveTo(X(sx - w / 2 + 0.4), Z(z)); g.lineTo(X(sx + w / 2 - 0.4), Z(z)); g.stroke(); }
      g.strokeStyle = P2.rgba(TH.accent2, 0.35); g.beginPath(); g.moveTo(X(sx - w / 2 + 1.4), Z(sz - d / 2 + 0.4)); g.lineTo(X(sx - w / 2 + 1.4), Z(sz + d / 2 - 0.4)); g.stroke();
    }
  }
  // marcas do tema espalhadas (grama, pontos, folhas)
  for (let k = 0; k < 2600; k++) { const x = B.x0 + r() * (B.x1 - B.x0), z = B.z0 + r() * (B.z1 - B.z0);
    g.fillStyle = P2.rgba(P2.shade(pick(TH.washes), r() < 0.5 ? -0.22 : 0.15), 0.6); g.beginPath(); g.ellipse(X(x), Z(z), (0.08 + r() * 0.12) * ppu, (0.05 + r() * 0.08) * ppu, r() * 3, 0, 7); g.fill(); }
});

// ---- impressão de texto (a impressão tem y para cima) ----
const text = (g, txt, x, y, size, col, { font = TH.font, weight = 700, maxW = 0 } = {}) => {
  g.save(); g.scale(1, -1); g.font = `${weight} ${size}px ${font}`;
  if (maxW) { const m = g.measureText(txt).width; if (m > maxW) { size *= maxW / m; g.font = `${weight} ${size}px ${font}`; } }
  g.fillStyle = col; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(txt, x, -y); g.restore();
};
const strip = (s) => String(s || '').replace(/__|==|\*\*/g, '');
const wrap = (s, n = 16) => { const ws = strip(s).split(/\s+/); const out = []; let cur = ''; for (const w of ws) { if ((cur + ' ' + w).trim().length > n && cur) { out.push(cur); cur = w; } else cur = (cur + ' ' + w).trim(); } if (cur) out.push(cur); return out.slice(0, 3); };
const hiWords = (s) => (String(s || '').match(/__(.+?)__|==(.+?)==/g) || []).map((m) => m.replace(/__|==/g, '').toLowerCase());

// ---- peças ----
function signPiece(lines, { w = 6, h = 2.4, size = 0.9, frame = TH.frame, bg = TH.paper, ink = TH.ink, post = 0, bubble = false, hi = [] } = {}) {
  const pts = bubble
    ? P2.fromDrawing((g) => { D.ell(g, 0, post + h / 2, w / 2, h / 2); D.poly(g, [[-0.4, post + 0.45], [0.3, post + 0.6], [-0.9, post + 0.02]]); if (post) D.rect(g, -0.08, 0, 0.16, post + 0.3); }, { w: w + 0.3, h: post + h + 0.3, name: 'balão' })
    : P2.fromDrawing((g) => { D.rect(g, -w / 2, post, w, h, 0.25); if (post) { D.rect(g, -w * 0.3, 0, 0.22, post + 0.1); D.rect(g, w * 0.3 - 0.22, 0, 0.22, post + 0.1); } }, { w: w + 0.3, h: post + h + 0.3, name: 'placa' });
  const paint = (P) => {
    P.fill(post ? '#6e4527' : bg);
    P.parts((g, k) => {
      g.fillStyle = k(frame); if (bubble) D.ell(g, 0, post + h / 2, w / 2 - 0.02, h / 2 - 0.02); else D.rect(g, -w / 2, post, w, h, 0.25);
      g.fillStyle = k(bg); if (bubble) D.ell(g, 0, post + h / 2, w / 2 - 0.16, h / 2 - 0.16); else D.rect(g, -w / 2 + 0.16, post + 0.16, w - 0.32, h - 0.32, 0.18);
    });
    P.draw((g) => { const n = lines.length; lines.forEach((ln, i) => {
      const isHi = hi.some((hw) => ln.toLowerCase().includes(hw));
      text(g, ln, 0, post + h / 2 + ((n - 1) / 2 - i) * size * 1.18, size, isHi ? P2.shade(TH.accent2 === TH.frame ? TH.accent : TH.accent2, -0.1) : (i === 0 ? ink : P2.shade(ink, 0.2)), { maxW: (bubble ? w * 0.78 : w - 0.7) });
    }); });
    P.innerShade(P2.shade(frame, -0.5), { alpha: 0.22, blurPx: 6 });
  };
  return [pts, paint];
}
// distintivo com emoji (um disco recortado num palito), o "ícone" da cena
function emojiBadge(emo, { r = 2.0, stalk = 1.4, col = TH.accent } = {}) {
  const pts = P2.roughen(P2.shape.radial(rnd, { cx: 0, cy: stalk + r, rx: r, ry: r, lobes: 16, depth: 0.04, wobble: 0.01, stalk: { w: 0.3, base: 0 } }), rnd, { amp: 0.02 });
  return [pts, (P) => {
    P.fill('#6e4527');
    P.parts((g, k) => { g.fillStyle = k(col); D.ell(g, 0, stalk + r, r, r); g.fillStyle = k(TH.paper); D.ell(g, 0, stalk + r, r * 0.8, r * 0.8); });
    P.draw((g) => text(g, emo, 0, stalk + r * 0.96, r * 1.05, '#000', { font: '"Noto Color Emoji"', weight: 400 }));
    P.innerShade(P2.shade(col, -0.55), { alpha: 0.25, blurPx: 6 });
  }];
}
function barPiece(hgt, col) {
  const pts = P2.fromDrawing((g) => { D.rect(g, -0.5, 0, 1.0, hgt, 0.08); D.rect(g, -0.08, hgt - 0.05, 0.16, 0.6); }, { w: 1.2, h: hgt + 0.8, name: 'barra' });
  return [pts, (P) => { P.gradient(P2.shade(col, 0.14), P2.shade(col, -0.16), 0.2); P.felt(0.4);
    P.parts((g, k) => { g.fillStyle = k(P2.shade(col, 0.22)); D.rect(g, -0.5, 0, 0.32, hgt, 0.06); g.fillStyle = k(P2.shade(col, -0.3), 'print'); D.rect(g, -0.08, hgt, 0.16, 0.6); });
    P.innerShade(P2.shade(col, -0.6), { alpha: 0.3, blurPx: 6 }); }];
}
const GRAF = {
  alta: [1, 1.4, 1.9, 2.5, 3.2, 4.1, 5.2], baixa: [5.2, 4.3, 3.6, 2.6, 1.9, 1.2, 0.8], juros: [0.6, 0.7, 0.9, 1.2, 1.7, 2.5, 3.8, 5.6],
  rompimento: [1.6, 1.9, 1.5, 1.8, 1.6, 3.4, 4.6], lateral: [2, 2.4, 1.8, 2.3, 1.9, 2.2, 2.0], candle: [2, 2.8, 2.2, 3.4, 2.6, 3.9, 3.1],
};
// pessoa genérica por tema
function personPiece(coat, { h = 3.2, kind = SPEC.perfil } = {}) {
  return P2.drawnPiece((g, ink) => {
    g.fillStyle = ink('#2a2018'); D.rect(g, -0.32, 0, 0.24, 0.9); D.rect(g, 0.08, 0, 0.24, 0.9);
    if (kind === 'unbroken') { g.fillStyle = ink('#efe4cc'); D.poly(g, [[-0.8, 0.2], [0.8, 0.2], [0.55, h * 0.64], [-0.55, h * 0.64]]); g.fillStyle = ink(coat); D.poly(g, [[-0.55, h * 0.64], [0.1, h * 0.64], [0.7, 0.3], [0.3, 0.3]]); }
    else { g.fillStyle = ink(coat); D.rect(g, -0.55, 0.7, 1.1, h * 0.42, 0.18); g.fillStyle = ink(P2.shade(coat, 0.18)); D.rect(g, -0.72, h * 0.3, 0.24, h * 0.32, 0.1); D.rect(g, 0.48, h * 0.3, 0.24, h * 0.32, 0.1); }
    g.fillStyle = ink('#f0d6b4'); D.ell(g, 0, h * 0.75, 0.34, 0.38);
    g.fillStyle = ink('#2a1608', 'print'); D.ell(g, -0.12, h * 0.77, 0.04, 0.05); D.ell(g, 0.12, h * 0.77, 0.04, 0.05); D.rect(g, -0.08, h * 0.69, 0.16, 0.03, 0.015);
    if (kind === 'unbroken') { g.fillStyle = ink('#6f8a3a'); for (let i = 0; i < 7; i++) { const a = Math.PI * (0.15 + i * 0.7 / 6); D.ell(g, Math.cos(a) * 0.36, h * 0.75 + Math.sin(a) * 0.36, 0.12, 0.07, a); } }
    else if (kind === 'agents') { g.fillStyle = ink('#3a2a1e'); D.ell(g, 0, h * 0.86, 0.36, 0.18); }
    else { g.fillStyle = ink('#1f1c1e'); D.rect(g, -0.55, h * 0.86, 1.1, 0.12, 0.05); D.rect(g, -0.32, h * 0.86, 0.64, 0.5, 0.08); }
  }, { w: 1.8, h: h * 1.1, name: 'pessoa' });
}
// enfeites de cada tema
const plainPrint = (c) => (P) => { P.gradient(P2.shade(c, 0.12), P2.shade(c, -0.14), 0.4); P.felt(0.5); P.innerShade(P2.shade(c, -0.55), { alpha: 0.3, blurPx: 8 }); };
const DECOR = {
  tree: () => { const h = between(5.5, 7.5), col = SPEC.perfil === 'unbroken' ? '#4f6a3a' : SPEC.perfil === 'agents' ? '#5f8f6a' : '#7f9a52';
    const pts = P2.roughen(P2.shape.radial(rnd, { cx: 0, cy: h * 0.6, rx: h * (SPEC.perfil === 'unbroken' ? 0.11 : 0.18), ry: h * 0.4, lobes: 9, depth: 0.1, stalk: { w: 0.3, base: 0 } }), rnd);
    return [pts, (P) => { P.gradient(P2.shade(col, 0.15), P2.shade(col, -0.15), 0.2); P.felt(0.5); P.parts((g, k) => { for (let i = 0; i < 16; i++) { g.fillStyle = k(i % 2 ? P2.shade(col, 0.18) : P2.shade(col, -0.14)); D.ell(g, (rnd() - 0.5) * h * 0.18, h * (0.3 + rnd() * 0.6), 0.25, 0.4, rnd() - 0.5); } g.fillStyle = k('#6e4a2a'); D.rect(g, -0.15, 0, 0.3, h * 0.22); }); P.innerShade('#2e3a1a', { alpha: 0.35, blurPx: 8 }); }, { cross: true }]; },
  bush: () => { const w = between(2.4, 3.4), col = '#6f8f4a'; return [P2.roughen(P2.shape.mound(rnd, { w, h: w * 0.5, lobes: 6, depth: 0.2 }), rnd), (P) => { P.gradient(P2.shade(col, 0.12), P2.shade(col, -0.15), 0.3); P.felt(0.5);
    P.parts((g, k) => { for (let i = 0; i < 9; i++) { const fl = i % 3 === 0; g.fillStyle = k(fl ? TH.accent2 : P2.shade(col, 0.2), fl ? 'print' : undefined); D.ell(g, (rnd() - 0.5) * w * 0.7, w * (0.1 + rnd() * 0.3), fl ? 0.12 : 0.3, fl ? 0.12 : 0.22); } }); P.innerShade('#2e3a1a', { alpha: 0.3, blurPx: 8 }); }, {}]; },
  coins: () => { const n = 3 + Math.floor(rnd() * 3); return [P2.fromDrawing((g) => { for (let i = 0; i < n; i++) D.rect(g, -0.7, i * 0.32, 1.4, 0.3, 0.12); D.ell(g, 0, n * 0.32 + 0.6, 0.7, 0.7); }, { w: 1.6, h: n * 0.32 + 1.4, name: 'moedas' }),
    (P) => { P.gradient('#e8bf52', '#a77a22', 0.5); P.parts((g, k) => { g.fillStyle = k('#f0c95a'); D.ell(g, 0, n * 0.32 + 0.6, 0.55, 0.55); for (let i = 0; i < n; i++) { g.fillStyle = k('#c99a32', 'print'); D.rect(g, -0.7, i * 0.32 + 0.27, 1.4, 0.03); } }); P.innerShade('#5a3a10', { alpha: 0.3, blurPx: 5 }); }, {}]; },
  house: () => { const w = between(2, 2.6), h = w * 1.6, col = pick(['#a8503a', '#8a4632', '#6f5a46']); return [[[-w / 2, 0], [w / 2, 0], [w / 2, h * 0.65], [0, h], [-w / 2, h * 0.65]], (P) => { plainPrint(col)(P); P.marks('brick', { color: P2.shade(col, -0.4), alpha: 0.4, size: 0.07 });
    P.parts((g, k) => { g.fillStyle = k('#f3ead6'); D.rect(g, -w * 0.3, h * 0.35, w * 0.22, h * 0.16, 0.04); D.rect(g, w * 0.08, h * 0.35, w * 0.22, h * 0.16, 0.04); g.fillStyle = k(P2.shade(col, -0.35)); D.rect(g, -w * 0.12, 0, w * 0.24, h * 0.24, 0.05); }); }, {}]; },
  robot: () => [P2.drawnPiece((g, ink) => { g.fillStyle = ink('#9aa8b2'); D.rect(g, -0.6, 0, 0.35, 0.5); D.rect(g, 0.25, 0, 0.35, 0.5); g.fillStyle = ink('#c9d3d8'); D.rect(g, -0.75, 0.45, 1.5, 1.3, 0.2); g.fillStyle = ink(TH.accent); D.rect(g, -0.4, 0.8, 0.8, 0.5, 0.1);
    g.fillStyle = ink('#dfe7ea'); D.rect(g, -0.65, 1.85, 1.3, 1.0, 0.3); g.fillStyle = ink('#1d2a3a', 'print'); D.ell(g, -0.25, 2.35, 0.12, 0.14); D.ell(g, 0.25, 2.35, 0.12, 0.14); g.fillStyle = ink(TH.accent2); D.rect(g, -0.05, 2.85, 0.1, 0.4); D.ell(g, 0, 3.3, 0.14, 0.14); }, { w: 1.8, h: 3.6, name: 'robô' }), null, {}],
  plant: () => [P2.drawnPiece((g, ink) => { g.fillStyle = ink('#c0703a'); D.poly(g, [[-0.6, 0], [0.6, 0], [0.75, 1.0], [-0.75, 1.0]]); g.fillStyle = ink('#5f8f4a'); for (let i = 0; i < 6; i++) { const a = Math.PI * (0.15 + i * 0.14); D.ell(g, Math.cos(a) * 0.8, 1.2 + Math.sin(a) * 1.0, 0.25, 0.6, a - Math.PI / 2); } }, { w: 2.4, h: 2.4, name: 'vaso' }), null, {}],
  laptop: () => [P2.drawnPiece((g, ink) => { g.fillStyle = ink('#5a6670'); D.rect(g, -1.4, 0, 2.8, 0.2, 0.05); g.fillStyle = ink('#3a4650'); D.rect(g, -1.2, 0.2, 2.4, 1.6, 0.1); g.fillStyle = ink(TH.accent); D.rect(g, -1.05, 0.35, 2.1, 1.3, 0.06);
    g.fillStyle = ink('#eaf6f8', 'print'); for (let i = 0; i < 4; i++) D.rect(g, -0.9, 0.5 + i * 0.28, 0.8 + (i % 2) * 0.6, 0.1); }, { w: 3.0, h: 2.0, name: 'notebook' }), null, {}],
  gear: () => [P2.shape.radial(rnd, { cx: 0, cy: 1.6, rx: 1.3, ry: 1.3, lobes: 10, depth: 0.2, spiky: false, stalk: { w: 0.3, base: 0 } }), (P) => { plainPrint('#8c9aa6')(P); P.parts((g, k) => { g.fillStyle = k('#5d6a76'); D.ell(g, 0, 1.6, 0.45, 0.45); }); }, {}],
  column: () => { const h = between(4.5, 6.5), broken = rnd() < 0.4; const hh = broken ? h * 0.6 : h;
    const pts = broken ? [[-0.8, 0], [0.8, 0], [0.8, 0.4], [0.55, 0.4], [0.55, hh], [0.1, hh - 0.4], [-0.2, hh + 0.2], [-0.55, hh - 0.1], [-0.55, 0.4], [-0.8, 0.4]]
      : [[-0.8, 0], [0.8, 0], [0.8, 0.4], [0.55, 0.4], [0.55, hh - 0.5], [0.85, hh - 0.5], [0.85, hh], [-0.85, hh], [-0.85, hh - 0.5], [-0.55, hh - 0.5], [-0.55, 0.4], [-0.8, 0.4]];
    return [pts, (P) => { P.gradient('#efe3c8', '#c9b48e', 0.5); P.felt(0.4); P.parts((g, k) => { for (let x = -0.4; x <= 0.41; x += 0.2) { g.fillStyle = k('#d8c7a2', 'print'); D.rect(g, x - 0.03, 0.4, 0.06, hh - 0.9); } }); P.innerShade('#6a5030', { alpha: 0.3, blurPx: 8 }); }, {}]; },
  amphora: () => [P2.fromDrawing((g) => { D.ell(g, 0, 1.1, 0.7, 0.9); D.rect(g, -0.25, 1.8, 0.5, 0.8); D.rect(g, -0.4, 2.5, 0.8, 0.15); D.rect(g, -0.25, 0, 0.5, 0.4); }, { w: 1.6, h: 2.8, name: 'ânfora' }),
    (P) => { P.gradient('#c8703a', '#8a4422', 0.4); P.parts((g, k) => { g.fillStyle = k('#2a1a10', 'print'); D.rect(g, -0.7, 1.0, 1.4, 0.12); D.rect(g, -0.7, 1.3, 1.4, 0.06); }); P.innerShade('#3a1a08', { alpha: 0.35, blurPx: 6 }); }, {}],
};
const DECOR_BY = { mercado: ['tree', 'bush', 'coins', 'house', 'bush', 'tree'], agents: ['robot', 'plant', 'laptop', 'gear', 'plant', 'tree'], unbroken: ['column', 'tree', 'amphora', 'bush', 'column', 'tree'] };

// ---- montar ----
const ALL = [], TXT = new Set(), PER = SPEC.cenas.map(() => []);
const pop = (pts, paint, o, cena = -1, hide = true) => { const h = H.popup(pts, paint, o); ALL.push(h); if (cena >= 0) { PER[cena].push(h); if (hide) TXT.add(h); } return h; };
const drawnPop = ([pts, paint], o, cena, hide) => pop(pts, paint, o, cena, hide);
SPEC.cenas.forEach((c, i) => {
  const [sx, sz] = SPOT[i], last = i === N - 1, hi = hiWords(c.tela);
  const order = [];   // [handle, atraso]
  if (c.grafico && GRAF[c.grafico]) {
    const hs = GRAF[c.grafico]; const up = c.grafico !== 'baixa';
    hs.forEach((hh, k) => order.push([pop(...barPiece(hh * 0.8, (c.grafico === 'candle' || c.grafico === 'lateral') ? (k % 2 ? TH.bars.down : TH.bars.up) : (up ? TH.bars.up : TH.bars.down)), { x: sx - (hs.length - 1) * 0.42 + k * 0.84, z: sz - 0.6, yaw: 0, scale: 0.72 }, i), 0.1 + k * 0.14]));
  }
  if (c.emoji) order.push([pop(...emojiBadge(c.emoji, { r: c.grafico ? 1.3 : 1.8, stalk: c.grafico ? 6.0 : ((c.tela || c.num || c.itens) ? 3.6 : 1.6) }), { x: sx, z: sz - 2.6, yaw: 0 }, i), 0.02]);
  if (c.num) order.push([pop(...signPiece([strip(c.num)], { w: Math.max(3.2, strip(c.num).length * 1.05 + 1.2), h: 2.6, size: 1.7, frame: TH.accent2, bg: TH.paper }), { x: sx, z: sz + 0.6, yaw: 0 }, i), 0.08]);
  if (c.tipo === 'citacao' || (c.tela && !c.num)) {
    const lines = wrap(c.tela, 12), w = Math.min(6.2, Math.max(4.4, Math.max(...lines.map((l) => l.length)) * 0.5 + 1.3)), h = 1.2 + lines.length * 1.1;
    order.push([pop(...signPiece(lines, { w, h, size: 0.95, hi, frame: c.tipo === 'citacao' ? '#b98a4a' : TH.frame }), { x: sx, z: sz + (c.grafico ? 2.6 : 1.0), yaw: 0 }, i), 0.12]);
    if (c.autor) order.push([pop(...signPiece(wrap('— ' + strip(c.autor), 22), { w: 6.4, h: 1.5, size: 0.62, frame: TH.accent }), { x: sx, z: sz + 3.6, yaw: 0 }, i), 0.8]);   // centrado (zona segura)
  }
  if (c.rotulo) order.push([pop(...signPiece(wrap(c.rotulo, 18), { w: 5.8, h: 1.5, size: 0.62, frame: TH.accent }), { x: sx, z: sz + 3.2, yaw: 0 }, i), 0.5]);
  if (c.itens && c.itens.length) {
    const n = c.itens.length, wI = 2.7, cols = n === 1 ? 1 : 2;
    c.itens.forEach((it, k) => order.push([pop(...signPiece(wrap(it, 12), { w: wI, h: 2.2, size: 0.6, frame: k % 2 ? TH.accent : TH.frame }), { x: (cols === 1 || (k === n - 1 && n % 2)) ? sx : sx + (k % 2 ? 1 : -1) * (wI / 2 + 0.15), z: sz + (c.tela || c.num ? 3.4 : 1.0) + Math.floor(k / 2) * 2.6, yaw: 0 }, i), 0.35 + k * 0.6]));
  }
  if (last) {
    order.push([pop(...signPiece([SPEC.handle], { w: 6.2, h: 1.7, size: 0.7, frame: TH.accent }), { x: sx, z: sz + (c.tela ? 3.2 : 1.8), yaw: 0 }, i), 0.25]);
    if (!c.emoji) order.push([pop(...emojiBadge(SPEC.icone || '⭐', { r: 1.8 }), { x: sx, z: sz - 1.8, yaw: 0 }, i), 0.05]);
    if (SPEC.aviso) order.push([pop(...signPiece(wrap(SPEC.aviso, 30), { w: 5.6, h: 1.4, size: 0.36, frame: TH.ink }), { x: sx, z: sz + 0.2, yaw: 0 }, i), 0.6]);
  }
  // figurantes: uma ou duas pessoas olhando a cena
  if (!last) pop(...personPiece(pick(['#2c2a2e', '#5a3a2a', '#3f4f3a', '#3a4a6a', '#6a2e2e'])), { x: sx + (i % 2 ? 6.4 : -6.4), z: sz - 0.6, yaw: i % 2 ? -0.35 : 0.35 }, -1);
  if (!last && i % 2 === 0) pop(...personPiece(pick(['#2c2a2e', '#5a3a2a', '#3f4f3a', '#3a4a6a', '#6a2e2e'])), { x: sx + (i % 4 ? -5.8 : 5.8), z: sz + 2.8, yaw: i % 4 ? 0.3 : -0.3 }, i, false);
  PER[i].order = order;
  // enfeites em volta (já em pé desde o início)
  const kinds = DECOR_BY[SPEC.perfil] || DECOR_BY.mercado;
  for (let k = 0; k < 16; k++) {
    const a = Math.PI * (1.02 + 0.96 * k / 15) + (rnd() - 0.5) * 0.15, r = 7.5 + rnd() * 4.5, x = sx + Math.cos(a) * r * 1.15, z = sz + Math.sin(a) * r * 0.75 - 1.5;   // nada entre a câmera e a vinheta
    const kind = kinds[k % kinds.length], [pts, paint, o] = DECOR[kind]();
    if (paint) pop(pts, paint, { x, z, sway: 0.4, scale: between(0.85, 1.15), ...o }); else pop(pts[0], pts[1], { x, z, sway: 0.2, scale: between(0.85, 1.1), yaw: (rnd() - 0.5) * 0.6 });
  }
});

// cartões de texto ficam invisíveis enquanto deitados (não se leem antes da hora)
H.onStep(() => { for (const h of TXT) h.group.visible = h.p > 0.03 || h.open > 0.5; });

// ---- câmera: um plano por cena, cortes nos tempos da narração ----
const T = SPEC.T;   // inícios das cenas + fim
const ease = (u) => (u <= 0 ? 0 : u >= 1 ? 1 : u * u * (3 - 2 * u));
const camAt = (t) => {
  let i = 0; while (i < N - 1 && t >= T[i + 1]) i++;
  const u = ease((t - T[i]) / (T[i + 1] - T[i])), [sx, sz] = SPOT[i], sd = i % 2 ? 1 : -1, last = i === N - 1;
  const c0 = SPEC.cenas[i], off = c0.emoji && !c0.grafico && (c0.tela || c0.num) ? -0.8 : 0;
  const tgt = [sx, 2.0 + (c0.grafico ? 0.8 : 0), sz + 1.0];
  // zona segura: o assunto fica no terço central (câmera mais afastada, giro pequeno)
  const az = sd * (0.1 - 0.18 * u), p = last ? 34 + 8 * u : 31 - 4 * u, d = 0.98 * (last ? 24 + 6 * u : (i === 0 ? 30 - 6 * u : 28 - 4 * u));
  // quebra de padrão no 2º segundo: abre num close baixo do primeiro objeto e corta seco para o plano aberto
  if (i === 0 && t < 1.8) {
    const q = t / 1.8, tg = [sx, 3.6, sz - 2.4];
    return { tgt: tg, pos: polarCameraPos({ target: tg, azim: -0.05 + 0.08 * q, pitchDeg: 18, dist: 15 - 2 * q, time: t, drift: 0 }) };
  }
  return { tgt, pos: polarCameraPos({ target: tgt, azim: az, pitchDeg: p, dist: d, time: t, drift: 0.12 }) };
};
H.setCameraController((t, dt, ctx) => {
  const c = camAt(t);
  ctx.target.set(...c.tgt); ctx.camera.position.set(...c.pos); ctx.camera.lookAt(ctx.target);
  ctx.setFocus(...c.tgt); ctx.fitShadow(ctx.lights, ctx.target);
  ctx.post.o.focusBand = 0.42; ctx.post.o.maxBlur = 14;
});
// ---- cues: o mundo já em pé; cada vinheta sobe no início da sua cena ----
const special = new Set(PER.flat());
H.cue(0, () => ALL.forEach((h) => { if (!special.has(h)) H.fold(h, true, 0.02 + ((h.id * 37) % 23) / 80); }));
SPEC.cenas.forEach((_, i) => H.cue(Math.max(0, T[i] - 0.2), () => {
  for (const [h, d] of PER[i].order) H.fold(h, true, d);
  for (const h of PER[i]) if (!PER[i].order.some(([x]) => x === h)) H.fold(h, true, 0.3);
}));
H.start();
