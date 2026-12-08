/* Estúdio de Vídeo — runtime de animação determinístico.
 * Tudo é função do tempo: window.__seek(t) desenha o quadro exato do segundo t.
 * O render chama __seek quadro a quadro; o preview chama em tempo real.
 * Não use setTimeout/CSS transitions nas cenas: só os atributos documentados no CLAUDE.md.
 */
(function () {
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const EASE = {
    linear: p => p,
    out: p => 1 - Math.pow(1 - p, 3),
    inout: p => (p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2),
    back: p => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(p - 1, 3) + c1 * Math.pow(p - 1, 2); },
    elastico: p => (p === 0 || p === 1 ? p : Math.pow(2, -10 * p) * Math.sin((p * 10 - 0.75) * (2 * Math.PI) / 3) + 1),
  };
  const norm = s => (s || "").toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/[^a-z0-9]/g, "");
  const avisos = (window.__avisos = []);
  const avisa = m => { if (!avisos.includes(m)) { avisos.push(m); console.warn("[estudio] " + m); } };

  // Entradas: cada uma devolve {o, tx, ty, s, blur, rot} para o progresso p (já suavizado)
  const ENTRADAS = {
    fade: p => ({ o: p }),
    sobe: p => ({ o: clamp(p * 1.6), ty: (1 - p) * 90 }),
    desce: p => ({ o: clamp(p * 1.6), ty: -(1 - p) * 90 }),
    esquerda: p => ({ o: clamp(p * 1.6), tx: -(1 - p) * 140 }),
    direita: p => ({ o: clamp(p * 1.6), tx: (1 - p) * 140 }),
    pop: p => ({ o: clamp(p * 3), s: 0.3 + 0.7 * p }),
    blur: p => ({ o: p, blur: (1 - p) * 24, s: 1.08 - 0.08 * p }),
    zoom: p => ({ o: clamp(p * 2), s: 1.8 - 0.8 * p, blur: (1 - p) * 10 }),
    gira: p => ({ o: clamp(p * 2), s: 0.5 + 0.5 * p, rot: (1 - p) * -25 }),
    carimbo: p => ({ o: clamp(p * 4), s: 2.2 - 1.2 * p, rot: (1 - p) * 8 }),
    digita: p => ({ o: 1 }),
    conta: p => ({ o: 1 }),
  };
  const EASE_PADRAO = { pop: "back", carimbo: "back", gira: "back", digita: "linear", conta: "out" };
  const DUR_PADRAO = { digita: null, conta: 1.2, blur: 0.6, zoom: 0.5, carimbo: 0.35 };
  const DECORACOES = ["risca", "sublinha", "marca", "circula"];

  let cenas = [], legenda = null, chunks = [], cfgLeg = {};

  function tempo(valor, cena, padrao) {
    if (valor === undefined || valor === null || valor === "") return padrao;
    valor = String(valor).trim();
    let m = valor.match(/^fim\s*([+-]\s*[\d.]+)?$/);
    if (m) return cena.dur + (m[1] ? parseFloat(m[1].replace(/\s/g, "")) : 0);
    m = valor.match(/^@([^#+\-]+?)(?:#(\d+))?\s*([+-]\s*[\d.]+)?$/);
    if (m) {
      const alvo = norm(m[1]), n = parseInt(m[2] || "1", 10);
      let achou = 0;
      for (const p of cena.palavras) {
        if (norm(p.w) === alvo && ++achou === n) return p.s + (m[3] ? parseFloat(m[3].replace(/\s/g, "")) : 0);
      }
      avisa(`cena ${cena.id}: palavra "@${m[1]}${m[2] ? "#" + m[2] : ""}" não está na fala desta cena`);
      return padrao;
    }
    const x = parseFloat(valor);
    if (isNaN(x)) { avisa(`cena ${cena.id}: tempo inválido "${valor}"`); return padrao; }
    return x;
  }

  function prepara() {
    const palco = document.getElementById("palco");
    cenas = [...palco.querySelectorAll("section.cena")].map(el => {
      const c = {
        el, id: el.id,
        ini: parseFloat(el.dataset.inicio), fim: parseFloat(el.dataset.fim),
        palavras: JSON.parse(el.dataset.palavras || "[]"),
        camera: el.dataset.camera || "push",
        entrada: el.dataset.entrada || "corte",
        semLegenda: el.dataset.legenda === "oculta",
      };
      c.dur = c.fim - c.ini;
      c.itens = [...el.querySelectorAll("[data-anim],[data-sai],[data-pulsa]," + DECORACOES.map(d => `[data-${d}]`).join(","))].map(it => {
        const anim = it.dataset.anim || null;
        if (anim && !ENTRADAS[anim]) avisa(`cena ${c.id}: animação desconhecida "${anim}"`);
        const i = {
          el: it, anim,
          em: tempo(it.dataset.em, c, 0),
          dur: parseFloat(it.dataset.dur || (anim in DUR_PADRAO && DUR_PADRAO[anim] !== null ? DUR_PADRAO[anim] : 0.45)),
          ease: EASE[it.dataset.ease] || EASE[EASE_PADRAO[anim] || "out"],
          sai: it.dataset.sai ? tempo(it.dataset.sai, c, null) : null,
          pulsas: (it.dataset.pulsa || "").split(",").filter(Boolean).map(v => tempo(v, c, null)).filter(v => v !== null),
          deco: {},
        };
        for (const d of DECORACOES) if (it.dataset[d] !== undefined) i.deco[d] = tempo(it.dataset[d], c, 0);
        if (anim === "digita") {
          i.texto = it.textContent;
          if (!it.dataset.dur) i.dur = Math.max(0.3, i.texto.length * 0.045);
          // reserva o espaço do texto final para não "pular" layout
          it.style.minWidth = it.getBoundingClientRect().width + "px";
        }
        if (anim === "conta") {
          i.ate = parseFloat(it.dataset.ate || it.textContent.replace(/\D/g, "") || "0");
          i.de = parseFloat(it.dataset.de || "0");
          i.pre = it.dataset.prefixo || ""; i.suf = it.dataset.sufixo || "";
          i.casas = parseInt(it.dataset.casas || "0", 10);
          i.agrupar = it.dataset.agrupar !== "nao";   // data-agrupar="nao" → 1602 (anos), sem ponto de milhar
        }
        if ("circula" in i.deco) {
          const ns = "http://www.w3.org/2000/svg";
          const svg = document.createElementNS(ns, "svg");
          svg.setAttribute("class", "circulo"); svg.setAttribute("viewBox", "0 0 100 100");
          svg.setAttribute("preserveAspectRatio", "none");
          const e = document.createElementNS(ns, "path");
          e.setAttribute("d", "M 8 55 C 4 20, 90 6, 96 45 C 100 80, 30 98, 6 70 C -2 55, 20 22, 45 14");
          e.setAttribute("pathLength", "1"); e.setAttribute("vector-effect", "non-scaling-stroke");
          svg.appendChild(e); it.appendChild(svg); i.circ = e;
        }
        return i;
      });
      return c;
    });
    legenda = document.getElementById("legenda");
    cfgLeg = window.__legendaCfg || {};
    const palavras = window.__legendas || [];
    // agrupa palavras em blocos curtos (máx N palavras, quebra em pontuação e pausas)
    const max = cfgLeg.max_palavras || 3;
    let atual = [];
    palavras.forEach((p, k) => {
      atual.push(p);
      const prox = palavras[k + 1];
      const pont = /[.,!?;:…]$/.test(p.w);
      const pausa = prox && prox.s - p.e > 0.35;
      if (atual.length >= max || pont || pausa || !prox) { chunks.push(atual); atual = []; }
    });
    chunks = chunks.map((ws, k) => ({ ws, s: ws[0].s, e: ws[ws.length - 1].e }));
    chunks.forEach((c, k) => {
      const prox = chunks[k + 1];
      c.ate = prox ? Math.min(prox.s, c.e + 0.6) : c.e + 0.8;
    });
  }

  function aplica(it, c, lt) {
    let o = 1, tx = 0, ty = 0, s = 1, blur = 0, rot = 0;
    if (it.anim) {
      const p = clamp((lt - it.em) / it.dur);
      const r = ENTRADAS[it.anim] ? ENTRADAS[it.anim](it.ease(p)) : {};
      o = r.o ?? 1; tx = r.tx || 0; ty = r.ty || 0; s = r.s ?? 1; blur = r.blur || 0; rot = r.rot || 0;
      if (lt < it.em && it.anim !== "conta") o = 0;
      if (it.anim === "digita") it.el.textContent = it.texto.slice(0, Math.round(it.texto.length * p));
      if (it.anim === "conta") {
        const v = it.de + (it.ate - it.de) * it.ease(p);
        it.el.textContent = it.pre + v.toLocaleString("pt-BR", { minimumFractionDigits: it.casas, maximumFractionDigits: it.casas, useGrouping: it.agrupar }) + it.suf;
      }
    }
    for (const t of it.pulsas) {
      const q = (lt - t) / 0.4;
      if (q > 0 && q < 1) s *= 1 + 0.14 * Math.sin(q * Math.PI);
    }
    if (it.sai !== null && lt > it.sai) {
      const q = EASE.inout(clamp((lt - it.sai) / 0.3));
      o *= 1 - q; ty -= 30 * q; blur += 8 * q;
    }
    const st = it.el.style;
    st.opacity = o;
    st.transform = `translate(${tx}px, ${ty}px) scale(${s}) rotate(${rot}deg)`;
    st.filter = blur > 0.05 ? `blur(${blur}px)` : "";
    for (const d in it.deco) {
      const v = EASE.inout(clamp((lt - it.deco[d]) / 0.45));
      if (d === "circula") it.circ.style.strokeDashoffset = 1 - v;
      else st.setProperty("--" + d, v);
    }
  }

  function desenhaLegenda(t, cenaAtual) {
    if (!legenda) return;
    if (!chunks.length || (cenaAtual && cenaAtual.semLegenda)) { legenda.style.opacity = 0; return; }
    const cl = cenaAtual ? cenaAtual.el.classList : null;
    legenda.classList.toggle("sobre-escuro", !!cl && cl.contains("escuro"));
    legenda.classList.toggle("sobre-azul", !!cl && cl.contains("azul"));
    legenda.classList.toggle("sobre-foto", !!cl && cl.contains("foto"));
    const ch = chunks.find(c => t >= c.s - 0.05 && t < c.ate);
    if (!ch) { legenda.style.opacity = 0; return; }
    if (legenda.__chunk !== ch) {
      legenda.innerHTML = ch.ws.map(w => `<span>${w.w.replace(/</g, "&lt;")}</span> `).join("");
      legenda.__chunk = ch;
    }
    const spans = legenda.children;
    ch.ws.forEach((w, k) => spans[k].classList.toggle("ativa", t >= w.s && (k === ch.ws.length - 1 || t < ch.ws[k + 1].s)));
    const p = EASE.back(clamp((t - ch.s + 0.05) / 0.18));
    legenda.style.opacity = clamp((t - ch.s + 0.05) / 0.08);
    legenda.style.transform = `translateX(-50%) scale(${0.85 + 0.15 * p})`;
  }


  // ---------- efeitos sonoros: lista de {t, som} gerada a partir das animações ----------
  const SOM_ANIM = { pop: "pop", carimbo: "impacto", gira: "pop", zoom: "whoosh", digita: "tecla", conta: "ding" };
  const SOM_ENTRADA = { desliza: "whoosh", zoom: "whoosh", flash: "impacto" };
  const SOM_DECO = { risca: "risco", circula: "risco", sublinha: "risco", marca: "risco" };
  window.__eventosSom = function (modo) {
    if (modo === false || modo === "nenhum") return [];
    const ev = [];
    const add = (t, som, vol) => { if (som && som !== "nenhum") ev.push({ t: Math.max(0, +t.toFixed(3)), som, vol: vol || 1 }); };
    for (const c of cenas) {
      const somCena = c.el.dataset.som;
      if (somCena) add(c.ini, somCena); else if (modo !== "manual" && c.ini > 0) add(c.ini - 0.12, SOM_ENTRADA[c.entrada], 0.8);
      for (const it of c.itens) {
        const manual = it.el.dataset.som;
        if (manual === "nenhum") continue;
        if (manual) { add(c.ini + it.em, manual); continue; }
        if (modo === "manual") continue;
        const som = SOM_ANIM[it.anim];
        if (it.anim === "digita") {               // um toque por caractere, no máximo ~14 por segundo
          const n = Math.min(it.texto.replace(/\s/g, "").length, Math.floor(it.dur * 14));
          for (let k = 0; k < n; k++) add(c.ini + it.em + (it.dur * k) / Math.max(1, n), "tecla", 0.7);
        } else if (it.anim === "conta") add(c.ini + it.em + it.dur, "ding", 0.6);
        else if (som) add(c.ini + it.em, som);
        for (const d in it.deco) add(c.ini + it.deco[d], SOM_DECO[d], 0.8);
      }
    }
    ev.sort((a, b) => a.t - b.t);
    // evita amontoado: mesmo som a menos de 120ms (menos tecla) é descartado
    const out = [];
    for (const e of ev) {
      const ult = out.findLast ? out.findLast(o => o.som === e.som) : [...out].reverse().find(o => o.som === e.som);
      if (e.som !== "tecla" && ult && e.t - ult.t < 0.12) continue;
      out.push(e);
    }
    return out;
  };

  window.__seek = function (t) {
    let atual = null;
    for (const c of cenas) {
      const ativa = t >= c.ini && t < c.fim;
      c.el.style.visibility = ativa ? "visible" : "hidden";
      if (!ativa) continue;
      atual = c;
      const lt = t - c.ini;
      // câmera lenta ao longo da cena
      let s = 1, tx = 0, ty = 0, blur = 0, o = 1;
      const pc = clamp(lt / c.dur);
      if (c.camera === "push") s = 1 + 0.045 * pc;
      if (c.camera === "pull") s = 1.045 - 0.045 * pc;
      if (c.camera === "kenburns") { s = 1.02 + 0.12 * EASE.inout(pc); tx = -30 * pc; ty = -20 * pc; }
      if (c.camera === "kenburns-esq") { s = 1.02 + 0.12 * EASE.inout(pc); tx = 30 * pc; ty = -20 * pc; }
      if (c.camera === "tremida") { tx = Math.sin(lt * 37) * 6; ty = Math.cos(lt * 29) * 6; s = 1.03; }
      // Ken Burns mexe só na foto de fundo (o texto por cima fica firme)
      const foto = c.camera.startsWith("kenburns") ? c.el.querySelector(":scope > .foto-cheia") : null;
      if (foto) {
        foto.style.transform = `translate(${tx}px, ${ty}px) scale(${s})`;
        s = 1; tx = 0; ty = 0;
      }
      // transição de entrada
      const pe = EASE.out(clamp(lt / 0.28));
      if (c.entrada === "desliza") tx += (1 - pe) * 1080;
      if (c.entrada === "zoom") { s *= 1.18 - 0.18 * pe; blur = (1 - pe) * 14; }
      if (c.entrada === "fade") o = pe;
      c.el.style.transform = `translate(${tx}px, ${ty}px) scale(${s})`;
      c.el.style.filter = blur > 0.05 ? `blur(${blur}px)` : "";
      c.el.style.opacity = o;
      const flash = c.el.querySelector(":scope > .flash");
      if (c.entrada === "flash") {
        let f = flash;
        if (!f) { f = document.createElement("div"); f.className = "flash"; c.el.appendChild(f); }
        f.style.opacity = 1 - EASE.out(clamp(lt / 0.3));
      }
      for (const it of c.itens) aplica(it, c, lt);
    }
    desenhaLegenda(t, atual);
    const g = document.getElementById("gancho");
    if (g) {
      const ate = g.dataset.ate ? parseFloat(g.dataset.ate) : (cenas.length > 1 ? cenas[cenas.length - 1].ini : Infinity);
      const o = t < ate ? 1 : Math.max(0, 1 - (t - ate) / 0.25);
      const pul = t < 0.6 ? 1 + 0.04 * Math.sin(Math.min(1, t / 0.6) * Math.PI) : 1;   // leve pulso inicial
      g.style.opacity = o;
      g.style.transform = `translateX(-50%) scale(${pul})`;
    }
  };

  window.__pronto = (async () => {
    if (document.fonts) await document.fonts.ready;
    prepara();
    window.__seek(0);
    return true;
  })();
})();
