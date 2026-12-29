// "cx" - illustrated mini film scenes on the clean white card. Every scene is
// drawn as vectors (no photos, no emoji tiles) and keeps moving until the cut:
// kinetic headline, camera push, particles, physics. Same storyboard format.
(function () {
  const C = window.Clip, S = C.scenes, T = C.tr, k = C.k, R = C.rand;
  const X = { red: '#ff3b30', green: '#00b35f', blue: '#2563ff', gold: '#ff9500', purple: '#7c4dff', dark: '#111317', grey: '#8b9099', line: '#e3e6ec' };
  const TAU = Math.PI * 2;
  const mix = (a, b, u) => { const p = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16)), A = p(a), B = p(b); return '#' + A.map((v, i) => Math.round(v + (B[i] - v) * u).toString(16).padStart(2, '0')).join(''); };
  const spr = (t, at, d = 0.6) => { const x = (t - at) / d; return x <= 0 ? 0 : x >= 1.6 ? 1 : 1 - Math.exp(-7 * x) * Math.cos(13 * x); };
  const hit = (t, at, d = 0.5, amp = 10) => (t > at && t < at + d ? Math.sin((t - at) * 82) * amp * (1 - (t - at) / d) : 0);
  let uid = 0;

  // ---- drawing helpers ----
  const g = (p, a = {}) => C.s('g', a, p);
  const rect = (p, x, y, w, h, r, fill, a = {}) => C.s('rect', { x, y, width: w, height: h, rx: r, fill, ...a }, p);
  const circ = (p, x, y, r, fill, a = {}) => C.s('circle', { cx: x, cy: y, r, fill, ...a }, p);
  const path = (p, d, fill, a = {}) => C.s('path', { d, fill, ...a }, p);
  const line = (p, d, col, w, a = {}) => path(p, d, 'none', { stroke: col, 'stroke-width': w, 'stroke-linecap': 'round', 'stroke-linejoin': 'round', ...a });
  const text = (p, x, y, s, size, fill = X.dark, a = {}) => { const e = C.s('text', { x, y, 'font-size': size, 'font-weight': 900, fill, 'text-anchor': 'middle', 'letter-spacing': size > 60 ? -2 : -0.3, ...a }, p); e.textContent = s; return e; };
  const at = (e, x, y, s = 1, r = 0) => e.setAttribute('transform', `translate(${x} ${y}) rotate(${r}) scale(${s})`);
  const op = (e, v) => e.setAttribute('opacity', v);
  const grad = (F, a, b, vert = true) => { const id = 'cx' + ++uid; const l = C.s('linearGradient', { id, x1: 0, y1: 0, x2: vert ? 0 : 1, y2: vert ? 1 : 0 }, F.defs); C.s('stop', { offset: 0, 'stop-color': a }, l); C.s('stop', { offset: 1, 'stop-color': b }, l); return `url(#${id})`; };

  // Light pass: flat fills become lit materials (soft light from the top left).
  const light = (F) => {
    const memo = {}; F.svg.querySelectorAll('rect,circle,ellipse,path').forEach((e) => {
      let c = e.getAttribute('fill'); if (!c || c[0] !== '#' || +(e.getAttribute('opacity') ?? 1) < 0.5 && +e.getAttribute('opacity') > 0 || e.closest('defs')) return;
      if (c.length === 4) c = '#' + [...c.slice(1)].map((q) => q + q).join('');
      let b; try { b = e.getBBox(); } catch (_) { return; } if (Math.min(b.width, b.height) < 16) return;
      const ball = e.tagName === 'circle', wht = c === '#ffffff', id = memo[c + ball] = memo[c + ball] || (() => {
        const q = 'cxl' + ++uid, G = C.s(ball ? 'radialGradient' : 'linearGradient', ball ? { id: q, cx: 0.5, cy: 0.5, r: 0.62, fx: 0.36, fy: 0.28 } : { id: q, x1: 0.15, y1: 0, x2: 0.4, y2: 1 }, F.defs);
        (wht ? [[0, '#ffffff'], [0.6, '#ffffff'], [1, '#eef1f6']] : [[0, mix(c, '#ffffff', ball ? 0.34 : 0.2)], [0.5, c], [1, mix(c, '#000000', 0.17)]]).forEach(([o, h]) => C.s('stop', { offset: o, 'stop-color': h }, G)); return q; })();
      e.setAttribute('fill', `url(#${id})`);
    });
  };

  // ---- frame: header, word-by-word headline, big stage with camera ----
  const frame = (st, p, ctx, o = {}) => {
    const W = 924, SH = p.stageH || o.SH || 760, col = X[p.tone || o.tone || 'red'];
    const card = T.card(st, { pad: 30 });
    const head = C.h('div', { class: 'ctr', style: { justifyContent: 'space-between', gap: '16px', padding: '4px 6px 0' } }, card);
    const tag = C.h('div', { style: { display: 'inline-flex', alignItems: 'center', gap: '12px', padding: '8px 18px', borderRadius: '999px', background: col + '17', color: col, fontSize: '26px', fontWeight: 900, letterSpacing: '1.5px' } }, head);
    const dot = C.h('span', { style: { width: '14px', height: '14px', borderRadius: '50%', background: col } }, tag);
    tag.insertAdjacentHTML('beforeend', `<span>${p.tag || 'NEWS'}</span>`);
    if (p.right) C.h('div', { style: { fontSize: '28px', fontWeight: 800, color: X.grey } }, head, p.right);
    const hl = C.h('div', { style: { fontSize: (p.size || 76) + 'px', fontWeight: 900, color: X.dark, letterSpacing: '-2.5px', lineHeight: 1.04, margin: '16px 6px 18px' } }, card);
    hl.dataset.own = 1;
    const words = []; let on = false;
    String(p.title || '').split(/(\*|\s+)/).forEach((w) => {
      if (w === '*') { on = !on; return; }
      if (!w || /^\s+$/.test(w)) { if (w) hl.appendChild(document.createTextNode(' ')); return; }
      words.push(C.h('span', { style: { display: 'inline-block', color: on ? col : 'inherit' } }, hl, w));
    });
    const stage = C.h('div', { style: { position: 'relative', height: SH + 'px', borderRadius: '30px', overflow: 'hidden', background: 'radial-gradient(120% 90% at 50% 20%,#ffffff 0%,#fbfcfd 55%,#eef1f5 100%)' } }, card);
    stage.dataset.own = 1;
    const svg = C.s('svg', { viewBox: `0 0 ${W} ${SH}`, width: W, height: SH, style: 'position:absolute;left:0;top:0' }, stage);
    const defs = C.s('defs', {}, svg);
    defs.innerHTML = '<filter id="cxsh" x="-40%" y="-40%" width="180%" height="190%"><feDropShadow dx="0" dy="3" stdDeviation="3" flood-color="#101828" flood-opacity=".16"/><feDropShadow dx="0" dy="18" stdDeviation="16" flood-color="#101828" flood-opacity=".16"/></filter><filter id="cxgr" x="-30%" y="-150%" width="160%" height="400%"><feGaussianBlur stdDeviation="11"/></filter><filter id="cxgl" x="-80%" y="-80%" width="260%" height="260%"><feGaussianBlur stdDeviation="22"/></filter>';
    const F = { card, stage, svg, defs, W, SH, col, ctx, shake: 0, zoom: o.zoom ?? 0.05, fx: W / 2, fy: SH / 2, list: [] };
    const back = g(svg), world = (F.w = g(svg)); F.top = g(svg);
    const glow = circ(back, W / 2, SH * 0.45, 260, col, { filter: 'url(#cxgl)', opacity: 0 });
    // clean studio: no rays, no dust. Volume comes from light on the objects.
    F.ground = (x, y, rx, parent = world) => C.s('ellipse', { cx: x, cy: y, rx, ry: rx * 0.11, fill: '#101828', opacity: 0.22, filter: 'url(#cxgr)' }, parent);
    ctx.cue('whoosh', 0, 0.55);
    F.pill = (x, y, s, a, o2 = {}) => {
      const e = C.h('div', { style: { position: 'absolute', left: x + 'px', top: y + 'px', padding: '10px 22px', borderRadius: '16px', background: X[o2.tone || 'dark'], color: '#fff', fontSize: (o2.size || 34) + 'px', fontWeight: 900, whiteSpace: 'nowrap', opacity: 0, boxShadow: '0 12px 26px rgba(16,24,40,.24)', zIndex: 5 } }, stage, s);
      if (o2.cue !== '') ctx.cue(o2.cue || 'pop', a, o2.gain || 0.4);
      F.list.push((t) => { e.style.opacity = k(t, a, 0.1) * (o2.until ? 1 - k(t, o2.until, 0.15) : 1); e.style.transform = `translate(-50%,-50%) scale(${0.4 + 0.6 * spr(t, a)}) rotate(${o2.rot || 0}deg)`; });
      return e;
    };
    // big ink stamp
    F.seal = (x, y, s, a, o2 = {}) => {
      const c = X[o2.tone || 'red'];
      const e = C.h('div', { style: { position: 'absolute', left: x + 'px', top: y + 'px', padding: '8px 28px', border: `8px solid ${c}`, borderRadius: '18px', color: c, background: 'rgba(255,255,255,.94)', fontSize: (o2.size || 66) + 'px', fontWeight: 900, letterSpacing: '-1px', whiteSpace: 'nowrap', opacity: 0, zIndex: 6 } }, stage, s);
      ctx.cue('stamp', a, 0.8);
      F.list.push((t) => { e.style.opacity = k(t, a, 0.07); e.style.transform = `translate(-50%,-50%) rotate(${o2.rot ?? -7}deg) scale(${2.4 - 1.4 * k(t, a, 0.2, 'in')})`; F.shake += hit(t, a + 0.2, 0.4, 11); });
    };
    // short hot sparks with drag and gravity plus one shock ring
    F.burst = (x, y, a, c = col, n = 22, parent = F.top) => {
      const m = Math.max(6, Math.min(14, Math.round(n * 0.4))), ring = circ(parent, x, y, 10, 'none', { stroke: c, opacity: 0 });
      const els = [...Array(m)].map((_, i) => line(parent, '', i % 4 ? c : '#ffb340', 3 + R(i + 3) * 3, { opacity: 0 }));
      F.list.push((t) => {
        const u = (t - a) / 0.55, on = u > 0 && u < 1; op(ring, on ? 0.45 * (1 - u) : 0); if (on) { ring.setAttribute('r', 60 + 55 * (1 - (1 - u) ** 3)); ring.setAttribute('stroke-width', 9 * (1 - u) + 1); }
        els.forEach((e, i) => { if (!on) return op(e, 0); const q = i / m * TAU + R(i) * 0.5, v = 130 + R(i + 9) * 150, d = (z) => 70 + v * (1 - (1 - Math.max(0, z)) ** 3), P = (z) => `${x + Math.cos(q) * d(z)} ${y + Math.sin(q) * d(z) + 90 * z * z}`; e.setAttribute('d', `M${P(u - 0.1)}L${P(u)}`); op(e, 1 - u); });
      });
    };
    F.flag = (code, x, y, w, h, a = 0.2) => {
      const N = 24, pole = C.h('div', { style: { position: 'absolute', left: x - 9 + 'px', top: y - 14 + 'px', width: '9px', height: h * 1.75 + 'px', borderRadius: '5px', background: 'linear-gradient(90deg,#c3c8d1,#868d99)', zIndex: 3 } }, stage);
      const src = 'data:image/svg+xml,' + encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 60 40" width="${w}" height="${h}" preserveAspectRatio="none">${FLAG[code]}</svg>`);
      const sw = w / N, strips = [...Array(N)].map((_, i) => C.h('div', { style: { position: 'absolute', left: x + i * sw + 'px', top: y + 'px', width: sw + 0.8 + 'px', height: h + 'px', backgroundImage: `url("${src}")`, backgroundSize: `${w}px ${h}px`, backgroundPosition: `${-i * sw}px 0`, zIndex: 3 } }, stage));
      F.list.push((t) => { const o3 = k(t, a, 0.25); pole.style.opacity = o3; strips.forEach((e, i) => { const u = i / N, ph = t * 6 - u * 7; e.style.opacity = o3; e.style.transform = `translateY(${Math.sin(ph) * 9 * u}px)`; e.style.filter = `brightness(${1 + Math.cos(ph) * 0.13 * u})`; }); });
    };
    F.fin = (t) => {
      if (!F.lit) { F.lit = 1; light(F); }
      F.shake = 0; F.list.forEach((f) => f(t));
      T.enter(card, t);
      words.forEach((e, i) => { const a = 0.05 + i * 0.085, q = k(t, a, 0.26, 'out'); e.style.opacity = k(t, a, 0.08); e.style.transform = `translateY(${(1 - q) * 26}px) scale(${0.6 + 0.4 * q})`; e.style.filter = q < 1 ? `blur(${(1 - q) * 7}px)` : 'none'; });
      const z = 1 + F.zoom * k(t, 0, 8, 'inOut') + (F.punch || 0);
      world.setAttribute('transform', `translate(${F.fx + (F.shakeX || 0)} ${F.fy}) scale(${z}) translate(${-F.fx} ${-F.fy})`);
      const ph = (t * 1.8) % 1; dot.style.boxShadow = `0 0 0 ${ph * 10}px ${col}${Math.round(90 * (1 - ph)).toString(16).padStart(2, '0')}`;
      card.style.translate = `${(F.shake + (F.extra || 0)) * 0.55}px 0`;
    };
    return F;
  };
  const star = (cx, cy, r, rot = 0) => `<polygon fill="#ffde00" points="${[...Array(10)].map((_, i) => { const a = (i * 36 - 90 + rot) * Math.PI / 180, q = i % 2 ? r * 0.38 : r; return (cx + Math.cos(a) * q).toFixed(2) + ',' + (cy + Math.sin(a) * q).toFixed(2); }).join(' ')}"/>`;
  const FLAG = {
    DE: '<rect width="60" height="13.4" fill="#111"/><rect y="13.3" width="60" height="13.4" fill="#dd0000"/><rect y="26.7" width="60" height="13.3" fill="#ffce00"/>',
    EU: `<rect width="60" height="40" fill="#003399"/>${[...Array(12)].map((_, i) => star(30 + 12.5 * Math.sin(i * Math.PI / 6), 20 - 12.5 * Math.cos(i * Math.PI / 6), 2.7)).join('')}`,
    FR: '<rect width="60" height="40" fill="#fff"/><rect width="20" height="40" fill="#0055a4"/><rect x="40" width="20" height="40" fill="#ef4135"/>',
    UN: '<rect width="60" height="40" fill="#4b92db"/><g fill="none" stroke="#fff" stroke-width="1.1"><circle cx="30" cy="19" r="9"/><circle cx="30" cy="19" r="5.6"/><circle cx="30" cy="19" r="2.4"/><path d="M21 19H39M30 10V28M23.6 12.6L36.4 25.4M36.4 12.6L23.6 25.4"/><path d="M19 13Q14 25 28 32M41 13Q46 25 32 32" stroke-width="2.6"/></g>',
    SK: '<rect width="60" height="40" fill="#fff"/><rect y="13.3" width="60" height="13.4" fill="#0b4ea2"/><rect y="26.7" width="60" height="13.3" fill="#ee1c25"/><path d="M11 9H29V21Q29 29 20 32Q11 29 11 21Z" fill="#ee1c25" stroke="#fff" stroke-width="1.4"/><path d="M20 12V26M16 16H24M14.5 20.5H25.5" stroke="#fff" stroke-width="2"/><path d="M13.5 26Q16 23 18 25.500Q20 22 22 25.500Q24 23 26.500 26Q24 29.500 20 31Q16 29.500 13.500 26Z" fill="#0b4ea2"/>',
    CU: `<rect width="60" height="40" fill="#fff"/>${[0, 2, 4].map((i) => `<rect y="${i * 8}" width="60" height="8" fill="#002a8f"/>`).join('')}<path d="M0 0L34.6 20L0 40Z" fill="#cf142b"/>${star(11.5, 20, 7).replace('#ffde00', '#fff')}`,
    RU: '<rect width="60" height="14" fill="#fff"/><rect y="13.3" width="60" height="13.4" fill="#0039a6"/><rect y="26.7" width="60" height="13.3" fill="#d52b1e"/>',
    CN: `<rect width="60" height="40" fill="#ee1c25"/>${star(10, 10, 6)}${star(20, 4, 2, 20)}${star(24, 8, 2, 40)}${star(24, 14, 2)}${star(20, 18, 2, 20)}`,
    US: `<rect width="60" height="40" fill="#b22234"/>${[1, 3, 5, 7, 9, 11].map((i) => `<rect y="${i * 40 / 13}" width="60" height="${40 / 13}" fill="#fff"/>`).join('')}<rect width="26" height="21.5" fill="#3c3b6e"/>${[...Array(23)].map((_, i) => `<circle cx="${2.6 + (i % 6) * 4.1 + (Math.floor(i / 6) % 2) * 0}" cy="${3 + Math.floor(i / 6) * 5.1}" r=".95" fill="#fff"/>`).join('')}`,
  };

  // ---- props ----
  const coin = (F, p, r = 40, s = '€') => { const c = g(p); F.cg = F.cg || grad(F, '#ffd860', '#f3a100'); circ(c, 0, 5, r, '#c97f00'); circ(c, 0, 0, r, F.cg); circ(c, 0, 0, r * 0.76, 'none', { stroke: '#fff3c4', 'stroke-width': r * 0.08 }); text(c, 0, r * 0.36, s, r * 1.05, '#a56400', { 'letter-spacing': 0 }); return c; };
  const dev = {
    phone: (p) => { const a = g(p); rect(a, -42, -78, 84, 156, 16, X.dark); const s = rect(a, -35, -68, 70, 136, 9, '#4d8dff'); rect(a, -14, -64, 28, 7, 4, X.dark); [0, 1, 2, 3, 4, 5].forEach((i) => rect(a, -26 + (i % 3) * 19, -34 + Math.floor(i / 3) * 24, 14, 14, 4, '#fff', { opacity: 0.85 })); return [a, s]; },
    car: (p) => { const a = g(p); const s = path(a, 'M-100 22Q-98 -8 -66 -12L-40 -44Q-34 -52 -22 -52H26Q38 -52 46 -44L70 -14Q100 -8 102 22Q102 34 90 34H-90Q-100 34 -100 22Z', '#00b35f'); path(a, 'M-46 -13L-28 -38H-2V-13ZM8 -13V-38H26Q32 -38 36 -34L54 -13Z', '#e8f4ff'); [-56, 58].forEach((x) => { circ(a, x, 34, 23, X.dark); circ(a, x, 34, 11, '#cfd5de'); }); path(a, 'M6 -4L-10 14H0L-6 30L14 8H3Z', '#fff'); return [a, s]; },
    jet: (p) => { const a = g(p); const s = path(a, 'M0 -92Q12 -70 13 -34L88 30V46L14 26L12 52L36 72V84L0 74L-36 84V72L-12 52L-14 26L-88 46V30L-13 -34Q-12 -70 0 -92Z', '#5f6f86'); path(a, 'M0 -66Q7 -52 7 -34H-7Q-7 -52 0 -66Z', '#bfe0ff'); return [a, s]; },
    turbine: (p) => { const a = g(p); path(a, 'M-6 -30H6L12 92H-12Z', '#c6cdd8'); const r = g(a); const s = path(r, [0, 120, 240].map((d) => { const c = Math.cos(d * Math.PI / 180), n = Math.sin(d * Math.PI / 180), q = (x, y) => `${(x * c - y * n).toFixed(1)} ${(x * n + y * c).toFixed(1)}`; return `M${q(-7, 0)}L${q(-10, -26)}L${q(0, -82)}L${q(8, -10)}Z`; }).join(''), '#2563ff'); circ(r, 0, 0, 9, X.dark); a._spin = r; at(r, 0, -30); return [a, s]; },
    chip: (p, sc = 1) => { const a = g(p), q = g(a); at(q, 0, 0, sc); for (let i = -2; i <= 2; i++) { rect(q, i * 24 - 5, -76, 10, 152, 3, '#e0a526'); rect(q, -76, i * 24 - 5, 152, 10, 3, '#e0a526'); } const s = rect(q, -62, -62, 124, 124, 14, '#1b2433'); rect(q, -40, -40, 80, 80, 8, '#2c3a52'); text(q, 0, 13, 'KI', 38, '#7fe3b0'); return [a, s]; },
    ore: (p, sc = 1) => { const a = g(p), q = g(a); at(q, 0, 0, sc); path(q, 'M-84 58L-58 -22L-30 58Z', '#7c4dff'); path(q, 'M-58 -22L-30 58L-22 6Z', '#5a2fe0'); path(q, 'M-44 60L-8 -82L16 60Z', '#9d7bff'); path(q, 'M-8 -82L16 60L30 -30Z', '#6a3df0'); path(q, 'M12 60L48 -40L84 60Z', '#7c4dff'); path(q, 'M48 -40L84 60L66 -6Z', '#4f26cf'); path(q, 'M-96 60H96L82 82H-82Z', '#4a5364'); return [a]; },
  };
  const claw = (F, p) => {
    const c = g(p); rect(c, -7, -900, 14, 840, 0, '#6a7280'); rect(c, -74, -70, 148, 66, 18, X.dark, { filter: 'url(#cxsh)' }); text(c, 0, -26, 'STEUER', 32, '#fff');
    const arms = [-1, 1].map((s) => { const a = g(c); line(a, `M0 0Q${s * 74} 20 ${s * 66} 78L${s * 26} 122`, '#3b4351', 18); circ(a, 0, 0, 13, X.red); return a; });
    return { c, set: (x, y, o, r = 0) => { at(c, x, y, 1, r); arms.forEach((a, i) => a.setAttribute('transform', `translate(${i ? 34 : -34} 0) rotate(${(i ? -1 : 1) * o * 26})`)); } };
  };

  // ------------------------------------------------------------- cxDrain ---
  // Phone with the cash account next to a pile of coins. mode "grab": a tax
  // claw snatches coins again and again while the balance drops. "empty": pile
  // gone, balance goes red, letter from the tax office lands. "back": coins
  // rain back. "shield": a dome closes and the claw bounces off.
  S.cxDrain = (st, p, ctx) => {
    const mode = p.mode || 'grab', good = mode === 'back' || mode === 'shield';
    const F = frame(st, p, ctx, { SH: 780, tone: good ? 'green' : 'red' }), { w, SH } = F;
    const floor = SH - 96; path(w, `M-60 ${floor}H1000V${SH + 80}H-60Z`, '#dfe4ec'); path(w, `M-60 ${floor}H1000`, 'none', { stroke: '#c9d0db', 'stroke-width': 4 });
    // phone
    const ph = g(w), px = 232, py = 356; rect(ph, -156, -290, 312, 580, 46, X.dark, { filter: 'url(#cxsh)' }); rect(ph, -142, -276, 284, 552, 34, '#fff'); rect(ph, -46, -264, 92, 24, 12, X.dark);
    text(ph, 0, -186, 'Verrechnungskonto', 28, X.grey); const bal = text(ph, 0, -112, '', 68);
    const rows = [0, 1].map((i) => { const y = -62 + i * 74; rect(ph, -120, y, 240, 60, 14, '#f2f4f8'); circ(ph, -88, y + 30, 17, '#d5dbe5'); rect(ph, -58, y + 16, 104, 11, 5, '#c9d0db'); rect(ph, -58, y + 35, 70, 9, 4, '#dde2ea'); return y; });
    const bk = g(ph); rect(bk, -128, 96, 256, 104, 20, good ? X.green : X.red); text(bk, 0, 138, p.bookLabel || 'Steuer-Abbuchung', 27, '#fff'); text(bk, 0, 180, p.book || '−41 €', (p.book || '').length > 8 ? 34 : 42, '#fff');
    // coins
    const cx = 648, piles = []; [5, 4, 3, 2].forEach((n, r) => { for (let i = 0; i < n; i++) piles.push({ x: cx + (i - (n - 1) / 2) * 84, y: floor - 42 - r * 68, i: piles.length }); });
    const order = piles.map((q) => q.i).reverse(); const G = p.grabs || (mode === 'grab' ? [0.9, 2.7, 4.5] : mode === 'shield' ? [1.6, 3.6, 5.4] : []);
    piles.forEach((q) => { q.e = coin(F, w, 44); if (mode === 'grab') { const n = order.indexOf(q.i); q.g = n < 9 ? Math.floor(n / 3) : -1; q.n = n % 3; } });
    const dome = mode === 'shield' ? g(w) : null; const dAt = p.shieldAt ?? 0.7;
    if (dome) { path(dome, 'M-236 0A236 330 0 0 1 236 0Z', X.green, { opacity: 0.16 }); line(dome, 'M-236 0A236 330 0 0 1 236 0', X.green, 12); line(dome, 'M-190 -90A200 240 0 0 1 -60 -262', '#fff', 14, { opacity: 0.8 }); ctx.cue('lock', dAt, 0.8); ctx.cue('shine', dAt + 0.1, 0.5); }
    const cl = G.length ? claw(F, w) : null;
    const alarm = rect(F.top, 0, 0, F.W, SH, 30, 'none', { stroke: X.red, 'stroke-width': 26, opacity: 0 });
    const from = p.from ?? 500, to = p.to ?? 459, sg = (v) => (v < 0 ? '−' : '') + Math.abs(Math.round(v)).toLocaleString('de-DE') + ' €';
    const mv = p.moveAt ?? (G[0] ?? 0.8) + 0.55, bAt = p.bookAt ?? mv;
    G.forEach((a) => { ctx.cue('whoosh', a - 0.35, 0.5); ctx.cue(mode === 'shield' ? 'impact' : 'coins', a + 0.45, 0.8); if (mode === 'shield') F.burst(cx, floor - 330, a + 0.42, X.green, 20, w); else F.burst(cx, floor - 230, a + 0.5, X.gold, 14, w); });
    if (mode === 'grab') ctx.cue('alert', 0.15, 0.5); if (!good) ctx.cue('downer', bAt, 0.5); ctx.cue('stamp', bAt, 0.5);
    let env; const eAt = p.letterAt ?? 3.4;
    if (mode === 'empty') { piles.forEach((q) => q.e.remove()); env = g(w); rect(env, -170, -108, 340, 216, 18, '#fff', { filter: 'url(#cxsh)' }); line(env, 'M-160 -98L0 24L160 -98', '#c9d0db', 7); rect(env, -120, 40, 240, 46, 10, X.red); text(env, 0, 74, 'FINANZAMT', 30, '#fff'); ctx.cue('paper', eAt - 0.1, 0.8); ctx.cue('impact', eAt + 0.3, 0.7); ctx.cue('error', bAt + 0.1, 0.6); const web = g(w); line(web, `M${cx - 120} ${floor}Q${cx} ${floor - 26} ${cx + 120} ${floor}`, '#b8c0cc', 5); }
    if (mode === 'back') { ctx.cue('coins', 0.7, 0.8); ctx.cue('coins', 1.7, 0.7); ctx.cue('cash', mv + 0.9, 0.8); F.burst(cx, floor - 260, mv + 0.9, X.green, 26); }
    (p.pills || []).forEach((q) => F.pill(q.x ?? 660, q.y ?? 74, q.text, q.at, q));
    if (p.seal) F.seal(p.seal.x ?? 640, p.seal.y ?? 300, p.seal.text, p.seal.at, p.seal);
    return (t) => {
      F.extra = 0;
      at(ph, px, py + (1 - spr(t, 0.05, 0.7)) * 500 + Math.sin(t * 1.6) * 5, 1, -4 + Math.sin(t * 1.1) * 1.2 + (good ? 0 : hit(t, bAt, 0.6, 3)));
      const u = mode === 'grab' ? G.reduce((s, a) => s + k(t, a + 0.5, 0.5) / G.length, 0) : k(t, mv, 0.9);
      const v = from + (to - from) * u; bal.textContent = sg(mode === 'shield' ? from : v); bal.setAttribute('fill', good ? X.green : u > 0.02 ? X.red : X.dark);
      op(bk, k(t, bAt, 0.12)); at(bk, 0, (1 - spr(t, bAt)) * 130, 1);
      piles.forEach((q) => {
        if (mode === 'empty') return;
        const inn = spr(t, 0.1 + q.i * 0.025, 0.55); let x = q.x, y = q.y - (1 - inn) * 260, r = 0, o = k(t, 0.1 + q.i * 0.025, 0.08);
        if (mode === 'back') { const a = 0.5 + q.i * 0.11, f = k(t, a, 0.5, 'in'); y = q.y - (1 - f) * 760 - Math.abs(Math.sin((t - a - 0.5) * 9)) * 26 * (t > a + 0.5 ? Math.exp(-(t - a - 0.5) * 5) : 0); r = (1 - f) * 300; o = t > a ? 1 : 0; }
        if (q.g >= 0 && G[q.g] != null) { const a = G[q.g] + 0.5, s = t - a; if (s > 0) { const f = k(t, a, 0.8, 'in'); if (q.n < 2 || q.g !== 1) { x = q.x + (cx + (q.n - 1) * 46 - q.x) * k(t, a, 0.2); y = q.y - f * 900; r = Math.sin(s * 14) * 9; } else { x = q.x + s * 150; y = q.y - 420 * s + 900 * s * s; r = s * 420; } } }
        op(q.e, o); at(q.e, x, y, 1, r);
      });
      if (cl) {
        let y = -140, o = 1, r = Math.sin(t * 5) * 2, x = cx;
        G.forEach((a, i) => { const topY = mode === 'shield' ? floor - 440 : floor - 42 - (3 - Math.min(i, 3) * 0.9) * 68 - 110; const dn = k(t, a - 0.4, 0.75, 'in'), up = mode === 'shield' ? k(t, a + 0.4, 0.4, 'out') : k(t, a + 0.5, 0.8, 'in'); if (t > a - 0.45 && t < a + 1.35) { y = -140 + (topY + 140) * (dn - up); o = mode === 'shield' ? 1 : 1 - k(t, a + 0.32, 0.18); if (mode === 'shield' && up > 0) r = Math.sin((t - a) * 22) * 13 * (1 - k(t, a + 0.4, 0.9)); F.extra += hit(t, a + 0.4, 0.35, 9); } });
        cl.set(x, y, o, r);
      }
      if (dome) { op(dome, k(t, dAt, 0.12)); const b = 1 + G.reduce((s, a) => s + (t > a + 0.4 ? 0.035 * Math.exp(-(t - a - 0.4) * 7) * Math.sin((t - a) * 40) : 0), 0); at(dome, cx, floor, (0.5 + 0.5 * spr(t, dAt)) * b); }
      if (env) { const f = k(t, eAt, 0.35, 'in'); op(env, t > eAt ? 1 : 0); at(env, 660, -200 + f * (SH * 0.5 + 180), 1 + 0.5 * (1 - f), 6 + (1 - f) * -40); F.extra += hit(t, eAt + 0.33, 0.4, 10) + hit(t, bAt, 0.4, 8); }
      op(alarm, good ? 0 : (0.25 + 0.25 * Math.sin(t * 9)) * k(t, mode === 'grab' ? 0.2 : bAt, 0.2));
      F.fin(t);
    };
  };

  // ---------------------------------------------------------- cxTimeline ---
  // events: [{day, month, text, tone, at}] - calendar sheets slam onto a rail
  // and a glowing marker races from date to date.
  S.cxTimeline = (st, p, ctx) => {
    const F = frame(st, p, ctx, { SH: 620 }), { w, W, SH } = F, E = p.events, n = E.length, y = SH - 110;
    const xs = E.map((_, i) => W / 2 + (i - (n - 1) / 2) * (n > 2 ? 292 : 400)), PW = n > 2 ? 256 : 320;
    line(w, `M40 ${y}H${W - 40}`, '#d3d9e3', 16); const run = line(w, `M40 ${y}H${W - 40}`, F.col, 16); const L = W - 80; run.setAttribute('stroke-dasharray', L);
    const cal = E.map((e, i) => {
      const c = X[e.tone || 'red'], a = g(w); line(a, `M0 160V${y - 270}`, '#c9d0db', 6); circ(a, 0, y - 260, 20, c, { stroke: '#fff', 'stroke-width': 7 });
      rect(a, -PW / 2, -170, PW, 320, 28, '#fff', { filter: 'url(#cxsh)' }); path(a, `M${-PW / 2} -82V-142Q${-PW / 2} -170 ${-PW / 2 + 28} -170H${PW / 2 - 28}Q${PW / 2} -170 ${PW / 2} -142V-82Z`, c);
      [-60, 60].forEach((x) => rect(a, x - 8, -194, 16, 46, 8, X.dark)); text(a, 0, -106, e.month, 38, '#fff', { 'letter-spacing': 2 }); text(a, 0, 52, e.day, String(e.day).length > 3 ? 62 : 140); text(a, 0, 118, e.text, e.size || 29, c);
      const flip = g(a); rect(flip, -PW / 2, -82, PW, 232, 20, '#eef1f6'); text(flip, 0, 70, e.prev || '?', 120, '#c3cad6');
      ctx.cue('paper', e.at, 0.7); ctx.cue('impact', e.at + 0.35, 0.55); F.burst(xs[i], 260, e.at + 0.35, c, 16); return { a, flip };
    });
    const mk = circ(F.top, 0, y, 24, '#fff', { stroke: F.col, 'stroke-width': 12 });
    (p.pills || []).forEach((q) => F.pill(q.x ?? W / 2, q.y ?? SH - 42, q.text, q.at, q));
    return (t) => {
      let pos = 40; E.forEach((e, i) => { pos += ((i === n - 1 && p.toEnd ? W - 40 : xs[i]) - pos) * k(t, e.at - 0.3, 0.6, 'inOut'); });
      run.setAttribute('stroke-dashoffset', L - (pos - 40)); mk.setAttribute('cx', pos); mk.setAttribute('r', 22 + Math.sin(t * 8) * 4);
      F.extra = 0; E.forEach((e, i) => { const c = cal[i]; op(c.a, k(t, e.at - 0.1, 0.1)); at(c.a, xs[i], 270, 0.6 + 0.4 * spr(t, e.at - 0.1), Math.sin(t * 1.7 + i) * 1.4); const f = k(t, e.at + 0.15, 0.25, 'in'); c.flip.setAttribute('transform', `translate(0 -82) scale(1 ${1 - f}) translate(0 82)`); op(c.flip, f < 1 ? 1 : 0); F.extra += hit(t, e.at + 0.35, 0.3, 7); });
      F.fin(t);
    };
  };

  // ------------------------------------------------------------- cxGhost ---
  // A hologram coin that is not really there - then the tax stamp hits anyway.
  S.cxGhost = (st, p, ctx) => {
    const F = frame(st, p, ctx, { SH: 680, tone: 'purple' }), { w, W, SH } = F, y = 300, r = 190;
    path(w, `M${W / 2 - 90} ${SH - 70}L${W / 2 - 250} ${y}H${W / 2 + 250}L${W / 2 + 90} ${SH - 70}Z`, grad(F, '#7c4dff00', '#7c4dff'), { opacity: 0.22 });
    rect(w, W / 2 - 130, SH - 82, 260, 38, 19, X.dark); rect(w, W / 2 - 90, SH - 78, 180, 10, 5, X.purple);
    const c = g(w); circ(c, 0, 0, r, '#efe9ff', { opacity: 0.9 }); const ring = circ(c, 0, 0, r, 'none', { stroke: X.purple, 'stroke-width': 10, 'stroke-dasharray': '34 22' }); const ring2 = circ(c, 0, 0, r - 32, 'none', { stroke: X.purple, 'stroke-width': 4, 'stroke-dasharray': '8 14' });
    text(c, 0, 8, p.value || 'GEWINN', p.valueSize || 82, X.purple); text(c, 0, 62, p.label || 'nur auf dem Papier', 30, X.purple, { opacity: 0.8 });
    const scan = rect(c, -r, 0, r * 2, 14, 7, '#fff', { opacity: 0.8 });
    const chips = [...Array(6)].map((_, i) => { const e = coin(F, w, 34); return e; });
    ctx.cue('shine', 0.3, 0.5); ctx.cue('blip', 1.2, 0.4); const sA = p.sealAt ?? 2.4;
    F.burst(W / 2, y, sA + 0.2, X.red, 28); F.seal(W / 2, y + 128, p.seal || 'TROTZDEM STEUER', sA, { size: p.sealSize || 76 });
    (p.pills || []).forEach((q) => F.pill(q.x ?? W / 2, q.y ?? SH - 130, q.text, q.at, q));
    return (t) => {
      const fl = t < sA && Math.sin(t * 31) > 0.86 ? 0.45 : 1; op(c, k(t, 0.15, 0.25) * fl); at(c, W / 2, y + Math.sin(t * 2) * 12, 0.5 + 0.5 * spr(t, 0.15), 0);
      ring.setAttribute('transform', `rotate(${t * 40})`); ring2.setAttribute('transform', `rotate(${-t * 60})`); const q = (t * 0.7) % 1; const hh = Math.sqrt(Math.max(0, 1 - (q * 2 - 1) ** 2)) * r; scan.setAttribute('y', -r + q * 2 * r); scan.setAttribute('x', -hh); scan.setAttribute('width', hh * 2);
      chips.forEach((e, i) => { const a = i / 6 * TAU + t * 0.8; op(e, 0.35 * k(t, 0.5, 0.4)); at(e, W / 2 + Math.cos(a) * 350, y + Math.sin(a) * 120, 0.8 + Math.sin(a) * 0.35, Math.sin(t + i) * 20); });
      F.fin(t);
    };
  };

  // ----------------------------------------------------------- cxColumns ---
  // Solid 3D columns shoot out of the floor; the last/biggest one hits the
  // ceiling light. items: [{name, sub, value, text, tone, at}]
  S.cxColumns = (st, p, ctx) => {
    const F = frame(st, p, ctx, { SH: 760, tone: 'green' }), { w, W, SH } = F, I = p.items, n = I.length, base = SH - 130, max = p.max || Math.max(...I.map((q) => q.value)), H = base - 190;
    const cw = Math.min(170, 640 / n), gap = (W - 80) / n, d = 34;
    path(w, `M-60 ${base}H1000V${SH + 80}H-60Z`, '#e2e7ef'); for (let i = 1; i < 5; i++) line(w, `M40 ${base - i * H / 4}H${W - 40}`, '#dde2eb', 3, { 'stroke-dasharray': '4 14' });
    const cols = I.map((q, i) => {
      const c = X[q.tone || 'green'], x = 40 + gap * (i + 0.5) - d / 2, a = g(w);
      const sh = path(a, `M${x - cw / 2} ${base}h${cw}l120 60h${-cw}Z`, '#101828', { opacity: 0.08 });
      const side = path(a, '', mix(c, '#000000', 0.32)), top = path(a, '', mix(c, '#ffffff', 0.45)), fr = rect(a, x - cw / 2, base, cw, 0, 0, grad(F, mix(c, '#ffffff', 0.14), c)), gl = rect(a, x - cw / 2 + 14, base, 14, 0, 7, '#fff', { opacity: 0.35 });
      const v = text(a, x + d / 2, 0, '', q.size || (n > 3 ? 50 : 66), c); text(a, x, base + 52, q.name, q.nameSize || (n > 3 ? 30 : 38)); if (q.sub) text(a, x, base + 90, q.sub, 27, X.grey);
      ctx.cue('whoosh', q.at - 0.1, 0.4); ctx.cue('impact', q.at + 0.4, i === n - 1 ? 0.8 : 0.4); if (i === (p.hero ?? n - 1)) { F.burst(x + 20, base - H * q.value / max - 30, q.at + 0.4, c, 30); ctx.cue('success', q.at + 0.5, 0.5); }
      return { q, x, a, side, top, fr, gl, v, sh };
    });
    (p.pills || []).forEach((q) => F.pill(q.x ?? W / 2, q.y ?? 60, q.text, q.at, q));
    return (t) => {
      F.extra = 0; cols.forEach((c, i) => {
        const s = Math.max(0, spr(t, c.q.at, 0.85)), h = Math.max(2, H * c.q.value / max * s), x0 = c.x - cw / 2, y = base - h, o = k(t, c.q.at, 0.05);
        [c.side, c.top, c.fr, c.gl, c.sh].forEach((e) => op(e, e === c.gl ? o * 0.35 : e === c.sh ? o * 0.08 : o)); c.fr.setAttribute('y', y); c.fr.setAttribute('height', h); c.gl.setAttribute('y', y + 14); c.gl.setAttribute('height', Math.max(0, h - 28));
        c.side.setAttribute('d', `M${x0 + cw} ${y}l${d} ${-d * 0.7}V${base - d * 0.7}L${x0 + cw} ${base}Z`); c.top.setAttribute('d', `M${x0} ${y}l${d} ${-d * 0.7}h${cw}l${-d} ${d * 0.7}Z`);
        const u = k(t, c.q.at, 0.7); c.v.textContent = C.count(c.q.text, u); if (u >= 1) c.v.textContent = c.q.text; c.v.setAttribute('y', y - d * 0.7 - 22 - (i === (p.hero ?? n - 1) ? Math.abs(Math.sin(t * 4)) * 8 : 0)); op(c.v, o);
        F.extra += hit(t, c.q.at + 0.3, 0.3, i === n - 1 ? 10 : 4);
      });
      F.fin(t);
    };
  };

  // -------------------------------------------------------------- cxFlow ---
  // Calculation as a staircase: amount falls down step by step and shrinks.
  // steps: [{value, label, tone, op, at}] (op = chip on the way to this step)
  S.cxFlow = (st, p, ctx) => {
    const F = frame(st, p, ctx, { SH: 800, tone: 'red' }), { w, W, SH } = F, N = p.steps, n = N.length, bh = 138, gy = (SH - 60 - bh) / (n - 1), bw = 460, dx = (W - bw - 70) / (n - 1);
    const el = N.map((q, i) => {
      const x = 35 + dx * i, y = 30 + gy * i, c = X[q.tone || 'dark'], hero = i === n - 1; let ar;
      if (i) { ar = line(w, `M${x - dx + 70} ${y - gy + bh + 6}V${y + bh / 2 - 26}Q${x - dx + 70} ${y + bh / 2} ${x - dx + 96} ${y + bh / 2}H${x - 20}`, '#b9c1ce', 9, { 'stroke-dasharray': '2 20' }); }
      const a = g(w); rect(a, 0, 0, bw, bh, 28, hero ? c : '#fff', { filter: 'url(#cxsh)' }); rect(a, 0, 22, 12, bh - 44, 6, c); const v = text(a, bw / 2, 78, '', 64, hero ? '#fff' : c); text(a, bw / 2, 116, q.label, 29, hero ? '#fff' : X.grey);
      ctx.cue('tick', q.at - 0.2, 0.5); ctx.cue(hero ? 'impact' : 'pop', q.at, hero ? 0.9 : 0.5); if (hero) { ctx.cue('cash', q.at + 0.4, 0.8); F.burst(x + bw / 2, y + bh / 2, q.at + 0.1, X.gold, 30); }
      if (q.op) F.pill(x + bw / 2 + (hero ? -bw + 60 : 60) * 0, y - (gy - bh) / 2, q.op, q.at - 0.25, { tone: q.opTone || 'blue', size: 32, cue: 'blip' });
      return { a, v, x, y, ar, q };
    });
    const cn = coin(F, F.top, 34);
    return (t) => {
      F.extra = 0; let cx2 = el[0].x + 60, cy = el[0].y - 60, on = 0;
      el.forEach((e, i) => { const s = spr(t, e.q.at); op(e.a, k(t, e.q.at, 0.08)); at(e.a, e.x + (1 - s) * 90, e.y, 1); e.v.textContent = C.count(e.q.value, k(t, e.q.at, 0.5)); if (t > e.q.at + 0.5) e.v.textContent = e.q.value; if (e.ar) { op(e.ar, k(t, e.q.at - 0.4, 0.2)); e.ar.setAttribute('stroke-dashoffset', -t * 70); const f = k(t, e.q.at - 0.45, 0.45, 'inOut'); if (f > 0) { cx2 = e.x - dx + 70 + f * (dx - 60); cy = e.y - gy + bh + f * (gy - bh / 2); on = f < 1 ? 1 : 0; } } if (i === n - 1) F.extra += hit(t, e.q.at, 0.45, 12); });
      op(cn, on); at(cn, cx2, cy, 1, t * 400); F.fin(t);
    };
  };

  // -------------------------------------------------------------- cxDial ---
  // Speedometer: depot value sweeps up, the tax counter below runs with it.
  S.cxDial = (st, p, ctx) => {
    const F = frame(st, p, ctx, { SH: 760, tone: 'red' }), { w, W, SH } = F, cx = W / 2, cy = 420, r = 300, a0 = p.at ?? 0.6, d = p.dur ?? 2.2, L = Math.PI * r;
    const arc = `M${cx - r} ${cy}A${r} ${r} 0 0 1 ${cx + r} ${cy}`; line(w, arc, '#dfe4ec', 54); const f = line(w, arc, grad(F, X.gold, X.red, false), 54, { 'stroke-dasharray': `${L} ${L * 2}` });
    for (let i = 0; i <= 20; i++) { const a = Math.PI * (1 - i / 20), q = i % 5 ? 14 : 28; line(w, `M${cx + Math.cos(a) * (r - 44)} ${cy - Math.sin(a) * (r - 44)}L${cx + Math.cos(a) * (r - 44 - q)} ${cy - Math.sin(a) * (r - 44 - q)}`, '#aab3c0', 6); }
    const nd = g(w); path(nd, `M-13 0L0 ${-r + 66}L13 0Z`, X.dark); circ(nd, 0, 0, 34, X.dark); circ(nd, 0, 0, 13, X.red);
    const lab = text(w, cx, cy + 92, '', 50, X.dark); text(w, cx, cy + 128, p.label || 'im Aktien-ETF', 30, X.grey);
    const box = g(w); rect(box, -300, -66, 600, 118, 30, X.red, { filter: 'url(#cxsh)' }); const v = text(box, 0, 22, '', 76, '#fff');
    ctx.cue('riser', a0, 0.6); for (let i = 0; i < 12; i++) ctx.cue('tick', a0 + i * d / 12, 0.3); ctx.cue('impact', a0 + d, 0.9); ctx.cue('alert', a0 + d + 0.1, 0.4); F.burst(cx, cy + 200, a0 + d, X.red, 26);
    (p.pills || []).forEach((q) => F.pill(q.x ?? cx, q.y ?? 60, q.text, q.at, q));
    return (t) => { const u = k(t, a0, d, 'inOut'), jit = t > a0 + d ? Math.sin(t * 30) * 0.9 : 0, e = k(t, 0.05, 0.3); f.setAttribute('stroke-dashoffset', L * (1 - (0.04 + 0.92 * u))); at(nd, cx, cy, e, -86 + 172 * u * 0.96 + jit); lab.textContent = Math.round((p.max || 100000) * u / 1000) * 1000 ? (Math.round((p.max || 100000) * u / 1000) * 1000).toLocaleString('de-DE') + ' €' : '0 €'; v.textContent = (p.prefix || '') + Math.round((p.tax || 413) * u) + ' € Steuer'; at(box, cx, cy + 220, 0.9 + 0.1 * u + (t > a0 + d ? 0.07 * Math.exp(-(t - a0 - d) * 6) * Math.cos((t - a0 - d) * 24) : 0)); F.extra = hit(t, a0 + d, 0.45, 11) + (u > 0.3 && u < 1 ? Math.sin(t * 70) * 1.6 : 0); F.fin(t); };
  };

  // ------------------------------------------------------------- cxCheck ---
  // Clipboard with a pen ticking the points. items: [{text, sub, at}]
  S.cxCheck = (st, p, ctx) => {
    const F = frame(st, p, ctx, { SH: 700, tone: 'green' }), { w, W, SH } = F, I = p.items, rh = 440 / I.length;
    const b = g(w); rect(b, 70, 60, W - 140, SH + 40, 44, '#c98f55', { filter: 'url(#cxsh)' }); rect(b, 104, 112, W - 208, SH, 22, '#fff'); rect(b, W / 2 - 110, 26, 220, 84, 24, '#5f6875'); circ(b, W / 2, 52, 16, '#e8ecf2');
    const el = I.map((q, i) => { const y = 160 + i * (rh + 20), a = g(b); rect(a, 136, y, W - 272, rh, 24, '#f2f5f9'); rect(a, 164, y + rh / 2 - 42, 84, 84, 20, '#fff', { stroke: '#b9c1ce', 'stroke-width': 7 }); text(a, 282, y + rh / 2 + (q.sub ? -4 : 14), q.text, q.size || 42, X.dark, { 'text-anchor': 'start' }); if (q.sub) text(a, 282, y + rh / 2 + 40, q.sub, 30, X.grey, { 'text-anchor': 'start' }); const c = line(a, `M180 ${y + rh / 2}l26 26l56 -74`, X.green, 17, { 'stroke-dasharray': 140 }); ctx.cue('marker', q.at, 0.9); ctx.cue('ding', q.at + 0.35, 0.6); F.burst(206, y + rh / 2, q.at + 0.35, X.green, 14); return { a, c, y: y + rh / 2, q }; });
    const pen = g(F.top); path(pen, 'M0 0L-10 -34L10 -34Z', X.dark); rect(pen, -13, -204, 26, 170, 5, X.blue); rect(pen, -13, -226, 26, 26, 8, X.dark);
    return (t) => { let px = 720, py = 520; el.forEach((e, i) => { const s = spr(t, 0.25 + i * 0.18); op(e.a, k(t, 0.25 + i * 0.18, 0.1)); at(e.a, (1 - s) * 140, 0); const u = k(t, e.q.at, 0.35, 'inOut'); e.c.setAttribute('stroke-dashoffset', 140 * (1 - u)); op(e.c, u > 0 ? 1 : 0); const go = k(t, e.q.at - 0.35, 0.35, 'inOut'); px += (180 - px) * go; py += (e.y - py) * go; if (u > 0) { const v = u * 1; px = v < 0.3 ? 180 + v / 0.3 * 26 : 206 + (v - 0.3) / 0.7 * 56; py = v < 0.3 ? e.y + v / 0.3 * 26 : e.y + 26 - (v - 0.3) / 0.7 * 74; } const aw = k(t, e.q.at + 0.4, 0.4, 'inOut'); px += (700 - px) * aw; py += (e.y + 60 - py) * aw; }); at(pen, px, py, 1.1, 32 + Math.sin(t * 6) * 3); F.fin(t); };
  };

  // -------------------------------------------------------------- cxPoll ---
  // Two answers collide, comments fly up. a/b: {text, sub, tone}
  S.cxPoll = (st, p, ctx) => {
    const F = frame(st, p, ctx, { SH: 640, tone: 'blue' }), { w, W, SH } = F, A = p.a, B = p.b, hh = 330;
    const mk = (q, s) => { const a = g(w), c = X[q.tone]; const gf = grad(F, mix(c, '#ffffff', 0.18), c); path(a, s < 0 ? `M40 50H${W / 2 + 34}L${W / 2 - 46} ${50 + hh}H40Z` : `M${W / 2 + 50} 50H${W - 40}V${50 + hh}H${W / 2 - 30}Z`, gf, { 'stroke-linejoin': 'round', stroke: gf, 'stroke-width': 24 }); const x = s < 0 ? 235 : W - 235; text(a, x, 210, q.text, q.size || 84, '#fff'); if (q.sub) text(a, x, 268, q.sub, 32, '#fff'); return a; };
    const a = mk(A, -1), b = mk(B, 1), vs = g(w); circ(vs, 0, 0, 62, '#fff', { filter: 'url(#cxsh)' }); text(vs, 0, 17, p.vs || 'oder', 40);
    ctx.cue('impact', 0.75, 0.9); F.burst(W / 2, 215, 0.75, X.gold, 34);
    const bub = [...Array(7)].map((_, i) => { const l = i % 2, e = g(F.top); const bw = Math.max(144, ((l ? B : A).short || (l ? B : A).text).length * 25 + 40); rect(e, -bw / 2, -34, bw, 62, 26, '#fff', { filter: 'url(#cxsh)' }); path(e, 'M-34 20L-46 46L-10 26Z', '#fff'); text(e, 0, 9, (l ? B : A).short || (l ? B : A).text, 32, X[(l ? B : A).tone]); ctx.cue('pop', 1.5 + i * 0.42, 0.35); return e; });
    F.pill(W / 2, SH - 128, p.cta || 'Schreib’s in die Kommentare 👇', 1.2, { tone: 'dark', size: 38 }); F.pill(W / 2, SH - 48, p.note, 1.7, { tone: 'dark', size: 24, cue: 'tick' });
    return (t) => { const s = k(t, 0.3, 0.45, 'in'), o = t > 0.75 ? Math.exp(-(t - 0.75) * 6) * Math.sin((t - 0.75) * 26) * 26 : 0; at(a, -560 * (1 - s) - Math.abs(o), 0); at(b, 560 * (1 - s) + Math.abs(o), 0); at(vs, W / 2 + 2, 215, spr(t, 0.75) * (1 + Math.sin(t * 5) * 0.05), Math.sin(t * 3) * 6); F.extra = hit(t, 0.75, 0.45, 13); bub.forEach((e, i) => { const u = (t - 1.5 - i * 0.42) / 2.4; if (u < 0 || u > 1) return op(e, 0); op(e, Math.min(1, u * 12) * (1 - k(u, 0.7, 0.3))); at(e, (i % 2 ? W - 210 : 210) + Math.sin(u * 7 + i) * 60, 470 - u * 150, 0.6 + 0.4 * spr(t, 1.5 + i * 0.42), Math.sin(u * 9 + i) * 8); }); F.fin(t); };
  };

  // ------------------------------------------------------------ cxSwitch ---
  // China's kill switch: power runs to phone, car, jet, turbine - the lever
  // slams down and one device after another goes dark with sparks.
  S.cxSwitch = (st, p, ctx) => {
    const F = frame(st, p, ctx, { SH: 860, zoom: 0.05 }), { w, W, SH } = F, off = p.offAt ?? 2.6, X0 = 214, Y0 = 520;
    const P = [[570, 140, 'phone'], [780, 300, 'jet'], [560, 440, 'car'], [770, 610, 'turbine']];
    const wires = P.map(([x, y]) => { const d = `M${X0 + 120} ${Y0}C${X0 + 230} ${Y0} ${x - 200} ${y} ${x - 20} ${y}`; line(w, d, '#cfd6e1', 14); return line(w, d, X.gold, 8, { 'stroke-dasharray': '16 22' }); });
    const D = P.map(([x, y, n], i) => { const gl = circ(w, x, y, 104, X.gold, { filter: 'url(#cxgl)', opacity: 0.5 }), pl = circ(w, x, y, 104, '#fff', { filter: 'url(#cxsh)' }), rg = circ(w, x, y, 104, 'none', { 'stroke-width': 9 }); const [a, s] = dev[n](w); const a0 = off + 0.35 + i * 0.32; ctx.cue('crack', a0, 0.55); ctx.cue('downer', a0 + 0.05, 0.4); F.burst(x, y, a0, X.gold, 14, w); const xx = g(w); line(xx, 'M-52 -52L52 52M52 -52L-52 52', X.red, 20); return { x, y, a, s, pl, gl, rg, xx, a0, c: s.getAttribute('fill'), sc: n === 'car' || n === 'jet' ? 0.8 : 0.9 }; });
    const pn = g(w); rect(pn, X0 - 142, Y0 - 210, 284, 420, 40, '#2a3342', { filter: 'url(#cxsh)' }); rect(pn, X0 - 118, Y0 - 186, 236, 372, 28, '#3a4557'); [[-104, -172], [104, -172], [-104, 172], [104, 172]].forEach(([x, y]) => circ(pn, X0 + x, Y0 + y, 8, '#8995a8')); rect(pn, X0 - 24, Y0 - 120, 48, 230, 24, '#161c26'); const on = text(pn, X0, Y0 - 138, 'AN', 38, '#5df0a0'), of = text(pn, X0, Y0 + 160, 'AUS', 38, '#77839a');
    const lv = g(w); rect(lv, -92, -34, 184, 68, 24, grad(F, '#ff6a5f', '#d81f14'), { filter: 'url(#cxsh)' }); rect(lv, -70, -22, 140, 13, 6, '#fff', { opacity: 0.4 });
    const dark = rect(F.top, 0, 0, W, SH, 30, '#1a0b0b', { opacity: 0 }), fl = rect(F.top, 0, 0, W, SH, 30, '#fff', { opacity: 0 });
    F.flag('CN', 92, 36, 250, 166, 0.05); ctx.cue('alert', 0.1, 0.45); ctx.cue('riser', Math.max(0, off - 1.4), 0.6); ctx.cue('impact', off, 1); ctx.cue('lock', off, 0.8);
    if (p.seal) F.seal(p.seal.x ?? W / 2 + 130, p.seal.y ?? 390, p.seal.text, p.seal.at, p.seal);
    (p.pills || []).forEach((q) => F.pill(q.x ?? W / 2, q.y ?? SH - 50, q.text, q.at, q));
    return (t) => {
      const u = k(t, off - 0.12, 0.12, 'in'), tease = t < off ? Math.max(0, Math.sin(t * 7)) * 16 * k(t, 0.6, 0.6) : 0; at(lv, X0, Y0 - 88 + tease + u * (166 - tease) + hit(t, off, 0.3, 6), 1 + Math.sin(t * 6) * 0.02); on.setAttribute('fill', u ? '#77839a' : '#5df0a0'); of.setAttribute('fill', u ? '#ff6a5f' : '#77839a');
      D.forEach((d, i) => { const live = t < d.a0, fk = live && t > off && Math.sin(t * 60 + i) > 0 ? 0.3 : 1, e = spr(t, 0.08 + i * 0.09); const m = live ? 0 : 1; [d.pl, d.rg].forEach((q) => { q.setAttribute('transform', `translate(${d.x} ${d.y}) scale(${e}) translate(${-d.x} ${-d.y})`); }); d.pl.setAttribute('fill', m ? '#d5dae3' : '#fff'); d.rg.setAttribute('stroke', m ? '#8a93a1' : X.gold); op(d.gl, m ? 0 : (0.3 + 0.12 * Math.sin(t * 6 + i)) * fk * e); at(d.a, d.x, d.y + (live ? Math.sin(t * 3 + i) * 5 : 0), d.sc * e, m ? 5 : Math.sin(t * 2 + i) * 2); d.s.setAttribute('fill', m ? '#4d5663' : d.c); op(d.a, m ? 0.55 : fk); if (d.a._spin) at(d.a._spin, 0, -30, 1, live ? t * 260 : d.a0 * 260 + 60 * (1 - Math.exp(-(t - d.a0) * 2))); op(d.xx, k(t, d.a0 + 0.1, 0.08)); at(d.xx, d.x, d.y, 1.8 - 0.8 * k(t, d.a0 + 0.1, 0.18, 'out')); wires[i].setAttribute('stroke-dashoffset', -t * 170); op(wires[i], live ? fk : 0); });
      op(fl, t > off ? 0.8 * Math.exp(-(t - off) * 9) : 0); op(dark, t > off ? 0.12 + 0.08 * Math.sin(t * 8) : 0); F.punch = t > off ? 0.03 * Math.exp(-(t - off) * 4) : 0; F.extra = hit(t, off, 0.6, 16); F.fin(t);
    };
  };

  // -------------------------------------------------------------- cxVote ---
  // Parliament hemicycle, one dot per vote, lights up as a wave.
  S.cxVote = (st, p, ctx) => {
    const F = frame(st, p, ctx, { SH: 680, tone: 'green' }), { w, W, SH } = F, n = p.yes ?? 331, a0 = p.at ?? 0.7, d = p.dur ?? 1.9, cx = W / 2, cy = 520, rows = 10;
    const rs = [...Array(rows)].map((_, i) => 190 + i * 25), tot = rs.reduce((a, b) => a + b, 0), dots = []; let used = 0; rs.forEach((r, i) => { const m = i === rows - 1 ? n - used : Math.round(n * r / tot); used += m; for (let j = 0; j < m; j++) dots.push([Math.PI * (1 - j / (m - 1)), r]); });
    dots.sort((a, b) => b[0] - a[0] || a[1] - b[1]); const E = dots.map(([a, r]) => circ(w, cx + Math.cos(a) * r, cy - Math.sin(a) * r, 9, '#cfd6e1'));
    const v = text(w, cx - 4, cy - 40, '0', 150, X.green); text(w, cx, cy + 4, p.yesText || 'JA', 38, X.green); const no = g(w); rect(no, -170, -40, 340, 84, 26, X.red, { filter: 'url(#cxsh)' }); text(no, 0, 18, p.noText || 'NEIN: 0', 48, '#fff');
    for (let i = 0; i < 14; i++) ctx.cue('tick', a0 + i * d / 14, 0.35); ctx.cue('riser', a0, 0.4); ctx.cue('impact', a0 + d, 0.9); ctx.cue('error', a0 + d + 0.4, 0.5); F.burst(cx, cy - 90, a0 + d, X.green, 34);
    (p.pills || []).forEach((q) => F.pill(q.x ?? cx, q.y ?? 56, q.text, q.at, q));
    return (t) => { const u = k(t, a0, d, 'inOut'); E.forEach((e, i) => { const q = u * (n + 12) - i, on = q > 0; e.setAttribute('fill', on ? X.green : '#cfd6e1'); e.setAttribute('r', on ? 9 + 8 * Math.exp(-q / 9) + (u >= 1 ? Math.sin(t * 6 - i * 0.06) * 1.3 : 0) : 9 * k(t, 0.1 + i * 0.001, 0.2)); }); v.textContent = Math.round(n * u); at(no, cx, cy + 78, spr(t, a0 + d + 0.4), 0); F.extra = hit(t, a0 + d, 0.4, 10); F.fin(t); };
  };

  // ------------------------------------------------------------- cxScale ---
  // Balance: chips vs rare earths, tips over at tipAt.
  S.cxScale = (st, p, ctx) => {
    const F = frame(st, p, ctx, { SH: 760, tone: 'purple' }), { w, W, SH } = F, cx = W / 2, py = 250, L = 290, a1 = p.leftAt ?? 0.9, a2 = p.tipAt ?? 2.4;
    path(w, `M${cx - 14} ${py}H${cx + 14}L${cx + 26} ${SH - 90}H${cx - 26}Z`, '#6b7585'); rect(w, cx - 150, SH - 96, 300, 40, 18, X.dark); const beam = g(w); rect(beam, -L - 16, -12, L * 2 + 32, 24, 12, X.dark); circ(beam, 0, 0, 30, X.gold, { stroke: '#fff', 'stroke-width': 8 });
    const pan = [-1, 1].map((s) => { const a = g(w); line(a, 'M0 0L-118 210M0 0L118 210', '#8b95a5', 6); path(a, 'M-150 208H150Q132 262 0 262Q-132 262 -150 208Z', s < 0 ? X.blue : X.red, { filter: 'url(#cxsh)' }); const o = g(a); (s < 0 ? dev[p.leftDev || 'chip'](o, 1) : dev[p.rightDev || 'ore'](o, 1.2)); text(a, 0, 312, s < 0 ? (p.left || 'KI-CHIPS') : (p.rightText || 'SELTENE ERDEN'), 34, s < 0 ? X.blue : X.red); return { a, o }; });
    F.flag(p.leftFlag || 'US', 66, 34, 150, 100, 0.1); F.flag(p.rightFlag || 'CN', W - 206, 34, 150, 100, 0.2);
    ctx.cue('impact', a1, 0.6); ctx.cue('whoosh', a2 - 0.3, 0.5); ctx.cue('impact', a2, 1); ctx.cue('stamp', a2, 0.6); F.burst(cx + L, 560, a2, X.purple, 26);
    (p.pills || []).forEach((q) => F.pill(q.x ?? cx, q.y ?? SH - 34, q.text, q.at, q));
    return (t) => { const l = -11 * spr(t, a1, 0.9), r = 22 * spr(t, a2, 1), an = l + r + Math.sin(t * 2.2) * 0.8, rad = an * Math.PI / 180; at(beam, cx, py, k(t, 0.05, 0.3, 'out'), an); pan.forEach((q, i) => { const s = i ? 1 : -1; at(q.a, cx + Math.cos(rad) * L * s, py + Math.sin(rad) * L * s, k(t, 0.05, 0.3), Math.sin(t * 2.4 + i) * 1.6); const a = i ? a2 : a1; op(q.o, k(t, a - 0.3, 0.06)); at(q.o, 0, (i ? 130 : 138) - (1 - k(t, a - 0.3, 0.3, 'in')) * 420, 0.86); }); F.extra = hit(t, a1, 0.3, 6) + hit(t, a2, 0.5, 12); F.fin(t); };
  };

  // ------------------------------------------------------------- cxOrbit ---
  // Rare-earth crystal in the middle, dependent tech flies into orbit.
  S.cxOrbit = (st, p, ctx) => {
    const F = frame(st, p, ctx, { SH: 760, tone: 'purple' }), { w, W, SH } = F, cx = W / 2, cy = SH / 2 - 6, I = p.items;
    [210, 300].forEach((r) => C.s('ellipse', { cx, cy, rx: r * 1.12, ry: r, fill: 'none', stroke: '#d6dbe5', 'stroke-width': 5, 'stroke-dasharray': '6 18' }, w)); const gl = circ(w, cx, cy, 130, X.purple, { filter: 'url(#cxgl)', opacity: 0.4 });
    const ln = I.map(() => line(w, '', X.purple, 8, { 'stroke-dasharray': '10 18', opacity: 0.6 })), core = g(w); dev.ore(core, 1.25);
    const pos = [[200, 170], [724, 170], [200, 560], [724, 560]], el = I.map((q, i) => { const a = g(w); circ(a, 0, 0, 122, '#fff', { filter: 'url(#cxsh)' }); circ(a, 0, 0, 122, 'none', { stroke: X[q.tone || 'purple'], 'stroke-width': 9 }); const o = g(a); const [d] = dev[q.dev](o); rect(a, -100, 92, 200, 54, 18, X[q.tone || 'purple']); text(a, 0, 130, q.name, 34, '#fff'); ctx.cue('whoosh', q.at - 0.15, 0.4); ctx.cue('pop', q.at + 0.1, 0.6); F.burst(pos[i][0], pos[i][1], q.at + 0.12, X[q.tone || 'purple'], 14); return { a, o, d }; });
    ctx.cue('shine', 0.2, 0.5);
    return (t) => { at(core, cx, cy + Math.sin(t * 2) * 8, spr(t, 0.1) * (1 + 0.02 * Math.sin(t * 5)), Math.sin(t * 1.3) * 3); op(gl, 0.35 + 0.15 * Math.sin(t * 5)); el.forEach((e, i) => { const q = I[i], s = spr(t, q.at), x = cx + (pos[i][0] - cx) * s + Math.sin(t * 1.4 + i * 2) * 10, y = cy + (pos[i][1] - cy) * s + Math.cos(t * 1.7 + i) * 9; op(e.a, k(t, q.at, 0.06)); at(e.a, x, y, 0.3 + 0.7 * s); at(e.o, 0, -18, 0.88, Math.sin(t * 2 + i) * 3); if (e.d._spin) at(e.d._spin, 0, -30, 1, t * 240); ln[i].setAttribute('d', `M${cx} ${cy}L${x} ${y}`); ln[i].setAttribute('stroke-dashoffset', -t * 120); op(ln[i], 0.6 * k(t, q.at, 0.2)); }); F.fin(t); };
  };

  // -------------------------------------------------------------- cxGate ---
  // Containers roll towards the US - then the barrier slams and they pile up.
  S.cxGate = (st, p, ctx) => {
    const F = frame(st, p, ctx, { SH: 720 }), { w, W, SH } = F, by = SH - 170, gx = 590, a = p.at ?? 2.2, V = 210, cw = 210;
    rect(w, -80, by, W + 160, 34, 17, '#3b4454'); const rol = [...Array(14)].map((_, i) => { const e = g(w); circ(e, 0, 0, 25, '#232a36'); line(e, 'M-15 0H15', '#8b95a5', 6); return e; }); path(w, `M-80 ${by + 88}H1020V${SH + 60}H-80Z`, '#dfe4ec');
    const L = p.labels || ['Neodym', 'Dysprosium', 'Terbium', 'Samarium', 'Yttrium', 'Neodym'], cs = L.map((s, i) => { const e = g(w), c = [X.red, X.blue, X.gold, X.purple][i % 4]; rect(e, -cw / 2, -128, cw, 128, 10, c, { filter: 'url(#cxsh)' }); for (let j = 0; j < 7; j++) rect(e, -cw / 2 + 14 + j * 27, -116, 9, 104, 3, '#000', { opacity: 0.13 }); rect(e, -cw / 2 + 12, -88, cw - 24, 48, 8, '#fff'); text(e, 0, -54, s, 29, c); return e; });
    F.flag('CN', 60, 40, 190, 126, 0.1); F.flag('US', W - 240, 40, 190, 126, 0.15);
    const post = g(w); rect(post, gx + 92, by - 300, 44, 300, 10, X.dark); const bar = g(post); rect(bar, -20, -18, 40, 260, 12, '#fff', { stroke: X.red, 'stroke-width': 6 }); for (let i = 0; i < 4; i++) path(bar, `M-17 ${12 + i * 60}L17 ${-8 + i * 60}V${20 + i * 60}L-17 ${40 + i * 60}Z`, X.red); const lamp = circ(post, gx + 114, by - 318, 26, X.green);
    ctx.cue('impact', a, 1); ctx.cue('lock', a, 0.8); ctx.cue('alert', a + 0.15, 0.5); [0.3, 0.7, 1.1].forEach((q) => ctx.cue('stamp', a + q, 0.4)); F.burst(gx + 60, by - 80, a, X.red, 24);
    if (p.seal) F.seal(p.seal.x ?? W / 2, p.seal.y ?? 330, p.seal.text, p.seal.at, p.seal); (p.pills || []).forEach((q) => F.pill(q.x ?? W / 2, q.y ?? SH - 42, q.text, q.at, q));
    const T0 = Math.min.apply(null, [a]);
    return (t) => { const mv = Math.min(t, T0) * V; rol.forEach((e, i) => at(e, 20 + i * 70, by + 56, 1, Math.min(t, a + 0.2) * 420)); const adv = Math.max(0, t - a) * V; cs.forEach((e, i) => { const x0 = 470 - i * (cw + 90) + 0, x = x0 + mv; let q = x + adv; if (x > gx - 20) { q = x + adv * 1.8; at(e, q, by, 1); op(e, q > W + 200 ? 0 : 1); return; } const ahead = cs.filter((_, j) => j < i && 470 - j * (cw + 90) + mv <= gx - 20).length, lim = gx - 30 - ahead * (cw + 6); const over = q > lim; if (over) q = lim; const ti = a + (lim - x) / V; at(e, q, by - (t > ti ? Math.abs(Math.sin((t - ti) * 13)) * 26 * Math.exp(-(t - ti) * 4) : 0), 1, t > ti ? Math.sin((t - ti) * 16) * 5 * Math.exp(-(t - ti) * 4) : 0); }); at(bar, gx + 114, by - 268 - 0, 1, -96 * (1 - k(t, a - 0.15, 0.15, 'in'))); const r = t > a; lamp.setAttribute('fill', r ? (Math.sin(t * 14) > 0 ? X.red : '#ffb3ae') : X.green); F.extra = hit(t, a, 0.5, 13); F.fin(t); };
  };

  // ----------------------------------------------------------- cxCandles ---
  // Real price path, camera follows the tip; rises green, breaks red.
  // points: [{v, label, text, at}]
  S.cxCandles = (st, p, ctx) => {
    const F = frame(st, p, ctx, { SH: 760, tone: 'red' }), { w, W, SH } = F, P = p.points, lo = p.lo, hi = p.hi, Y = (v) => 150 + (hi - v) / (hi - lo) * (SH - 330), XX = P.map((_, i) => 110 + i * (W - 230) / (P.length - 1));
    for (let i = 0; i < 5; i++) line(w, `M50 ${150 + i * (SH - 330) / 4}H${W - 40}`, '#dde2eb', 3); const area = path(w, '', X.green, { opacity: 0.14 }), segs = P.slice(1).map((q, i) => line(w, '', q.v >= P[i].v ? X.green : X.red, 15));
    const nodes = P.map((q, i) => { const a = g(w); text(a, XX[i], SH - 98, q.label, 36, X.dark); line(a, `M${XX[i]} ${Y(q.v)}V${SH - 142}`, '#c9d0db', 4, { 'stroke-dasharray': '4 12' }); const c = i ? (q.v >= P[i - 1].v ? 'green' : 'red') : 'dark'; circ(a, XX[i], Y(q.v), 17, '#fff', { stroke: X[c], 'stroke-width': 9 }); text(a, XX[i], SH - 54, q.price || '', 32, X.grey); if (q.text) F.pill(XX[i] + (q.dx || 0), Y(q.v) - (q.dy ?? 66), q.text, q.at + 0.02, { tone: c, size: q.size || 46 }); ctx.cue(i ? (c === 'green' ? 'success' : 'downer') : 'pop', q.at, 0.6); if (i) { ctx.cue('whoosh', q.at - 0.5, 0.4); F.burst(XX[i], Y(q.v), q.at, X[c], q.text ? 24 : 10); } return a; });
    const tip = g(F.w); path(tip, 'M0 -46L20 8L8 4V24H-8V4L-20 8Z', X.dark); path(tip, 'M-8 26L0 56L8 26Z', X.gold);
    (p.pills || []).forEach((q) => F.pill(q.x ?? W / 2, q.y ?? 56, q.text, q.at, q));
    return (t) => { let x = XX[0], y = Y(P[0].v), an = 0, d = `M${x} ${y}`; F.extra = 0; segs.forEach((s, i) => { const u = k(t, P[i + 1].at - 0.6, 0.6, i ? 'in' : 'out'), a = [XX[i], Y(P[i].v)], b = [XX[i + 1], Y(P[i + 1].v)]; let q = `M${a[0]} ${a[1]}`; if (u > 0) { const m = 14; for (let j = 1; j <= m * u + 0.001; j++) { const z = j / m, wob = z < 1 ? (R(i * 31 + j) - 0.5) * 26 : 0; x = a[0] + (b[0] - a[0]) * z; y = a[1] + (b[1] - a[1]) * z + wob; q += `L${x} ${y}`; d += `L${x} ${y}`; } an = Math.atan2(b[1] - a[1], b[0] - a[0]) * 180 / Math.PI + 90; } s.setAttribute('d', q); op(s, u > 0 ? 1 : 0); if (P[i + 1].text) F.extra += hit(t, P[i + 1].at, 0.4, 9); }); area.setAttribute('d', d + `V${SH - 140}H${XX[0]}Z`); nodes.forEach((e, i) => op(e, k(t, P[i].at, 0.1))); at(tip, x, y, k(t, 0.2, 0.2) * (1 + Math.sin(t * 20) * 0.04), an); F.fin(t); };
  };

  // ----------------------------------------------------------- cxBalloon ---
  // Giant hype balloon over a tiny box of real revenue, a needle closes in.
  S.cxBalloon = (st, p, ctx) => {
    const F = frame(st, p, ctx, { SH: 800, tone: 'gold' }), { w, W, SH } = F, cx = 400, by = SH - 100, a = p.boxAt ?? 2;
    path(w, `M-60 ${by}H1000V${SH + 80}H-60Z`, '#dfe4ec'); const rope = line(w, '', '#8b95a5', 6), b = g(w); path(b, 'M0 210C-150 150 -215 40 -200 -60C-185 -160 -100 -215 0 -215C100 -215 185 -160 200 -60C215 40 150 150 0 210Z', grad(F, '#ff7a70', '#e0251a'), { filter: 'url(#cxsh)' }); path(b, 'M-14 206H14L24 236H-24Z', '#b5170e'); C.s('ellipse', { cx: -95, cy: -100, rx: 38, ry: 66, fill: '#fff', opacity: 0.35, transform: 'rotate(28 -95 -100)' }, b); text(b, 0, 8, p.big || 'HYPE', p.bigSize || 104, '#fff'); if (p.bigSub) text(b, 0, 58, p.bigSub, 34, '#fff');
    const box = g(w); rect(box, -165, -116, 330, 116, 18, '#fff', { filter: 'url(#cxsh)', stroke: X.dark, 'stroke-width': 6 }); text(box, 0, -58, p.value, 48); text(box, 0, -22, p.label, 27, X.grey); const nd = g(w); path(nd, 'M0 0L300 -11V11Z', '#59636f'); circ(nd, 300, 0, 22, X.dark);
    ctx.cue('riser', 0.2, 0.6); ctx.cue('pop', a, 0.6); ctx.cue('impact', a + 0.25, 0.6); [0.8, 1.8, 2.8].forEach((q) => ctx.cue('tick', a + q, 0.5)); (p.pills || []).forEach((q) => F.pill(q.x ?? 700, q.y ?? 90, q.text, q.at, q));
    return (t) => { const s = 0.25 + 0.75 * k(t, 0.1, 1.6, 'out') + Math.sin(t * 3) * 0.018, x = cx + Math.sin(t * 1.3) * 26, y = 290 + Math.cos(t * 1.7) * 12; at(b, x, y, s, Math.sin(t * 1.3) * 4); rope.setAttribute('d', `M${x} ${y + 232 * s}Q${cx - 30 + Math.sin(t * 2) * 20} ${by - 180} ${cx} ${by - 116}`); const f = k(t, a, 0.25, 'in'); op(box, t > a ? 1 : 0); at(box, cx, by, 1 + 0.6 * (1 - f)); op(rope, t > a ? 1 : 0.6); const near = k(t, 1.2, 5, 'inOut'); at(nd, 960 - near * 325 + Math.sin(t * 7) * 9, 300 + Math.sin(t * 2.2) * 10, 1, -4); F.extra = hit(t, a + 0.25, 0.35, 8); F.fin(t); };
  };

  // shared with cx2.js
  window.CX = { X, TAU, mix, spr, hit, g, rect, circ, path, line, text, at, op, grad, frame, coin, dev };

  // -------------------------------------------------------------- cxTA -----
  // Chart analysis rebuild. Traced from a published daily BTC/USD chart
  // (Investing.com data): candles, SMA 50/200, RSI, zones. A
  // camera flies between windows; all labels stick to chart coordinates.
  const TA = {"c":[[27,102545,102545,101554,102050],[33,102050,102050,99570,100562],[39,100562,100562,94612,95107],[45,95107,95934,93620,94777],[51,94777,94777,91636,93289],[57,93289,93289,89983,92298],[63,92298,92298,86678,89157],[69,89157,89157,81388,85686],[75,85686,87008,83702,86017],[81,86017,88661,85686,87292],[87,87292,89983,87292,89983],[93,89983,90314,87339,88826],[99,88826,91306,88826,91140],[105,91140,91140,90314,90479],[111,90479,90645,86678,86678],[117,86678,91306,84364,88826],[123,88826,93620,88826,92463],[129,92463,93289,89653,89818],[135,89818,91967,88992,89157],[141,89157,90314,88992,89653],[147,89653,90314,89653,90314],[153,90314,94281,89983,92132],[159,92132,92628,91967,92298],[165,92298,92298,89983,91140],[171,91140,91140,88992,89433],[177,89433,89983,86347,87174],[183,87174,87669,86347,87008],[189,87008,88000,86017,87008],[195,87008,88992,85025,86678],[201,86678,87754,86428,87504],[207,87504,88331,87504,88331],[213,88331,88911,88081,88496],[219,88496,88496,87339,87504],[225,87504,88000,87008,87504],[231,87504,87754,86758,87174],[237,87174,87919,86924,87669],[243,87669,89322,87008,88055],[249,88055,88331,87008,87835],[255,87835,88661,87339,88000],[261,88000,89653,88000,89102],[267,89102,91306,89102,91140],[273,91140,91306,90645,90975],[279,90975,93950,90975,93785],[285,93785,93785,91306,91306],[291,91306,91306,90645,90645],[297,90645,91306,90314,90314],[303,90314,90975,90314,90645],[309,90645,94942,90645,94942],[315,94942,96595,91306,95934],[321,95934,96595,95273,95934],[327,95934,95934,95273,95273],[333,95273,95273,93620,94281],[339,94281,94281,92298,92793],[345,92793,92793,88331,88826],[351,88826,89653,87669,88771],[357,88771,89653,88771,89653],[363,89653,89903,89072,89488],[369,89488,89488,86678,86678],[375,86678,88992,86678,88661],[381,88661,89322,88661,89157],[387,89157,89157,84364,84364],[393,84364,84694,78413,81223],[399,81223,81223,76760,77752],[405,77752,78744,75107,77201],[411,77201,78744,75769,77256],[417,77256,77256,62876,68000],[423,68000,70810,60562,65686],[429,65686,70810,65686,69653],[435,69653,71471,69157,70149],[441,70149,70149,68826,69488],[447,69488,69488,66512,66678],[453,66678,68826,65851,67504],[459,67504,69818,67504,69322],[465,69322,70149,68826,68826],[471,68826,69076,68576,68826],[477,68826,68826,66512,67008],[483,67008,67258,66262,66678],[489,66678,68165,66678,67669],[495,67669,68496,67669,68000],[501,68000,68000,64529,66017],[507,66017,66017,64198,65080],[513,65080,68165,64198,67835],[519,67835,67835,65851,66678],[525,66678,67174,63868,66347],[531,66347,68826,65521,67174],[537,67174,68826,65851,68661],[543,68661,73455,68165,72463],[549,72463,72793,70810,71802],[555,71802,71802,67504,67835],[561,67835,67835,65851,66512],[567,66512,69818,66182,69818],[573,69818,71471,68826,70369],[579,70369,70479,69488,70039],[585,70039,71140,70039,70810],[591,70810,72793,70810,71967],[597,71967,74777,71802,73785],[603,73785,75438,73785,74446],[609,74446,74446,70479,70645],[615,70645,71471,70149,70810],[621,70810,70810,68826,69653],[627,69653,70810,68165,69736],[633,69736,71140,67835,70810],[639,70810,71471,70479,70975],[645,70975,71471,66512,67504],[651,67504,68826,66182,66678],[657,66678,66678,65851,66182],[663,66182,66843,66182,66512],[669,66512,68496,66512,67669],[675,67669,68496,67174,67669],[681,67669,67669,66843,66843],[687,66843,68826,66843,68275],[693,68275,69818,67174,69267],[699,69267,72132,68165,70287],[705,70287,72132,70287,71471],[711,71471,73124,71140,72463],[717,72463,73124,71802,73124],[723,73124,73124,70810,72132],[729,72132,75438,70810,74777],[735,74777,74777,74116,74281],[741,74281,75107,74281,74942],[747,74942,77091,74942,76264],[753,76264,77091,73785,74777],[759,74777,76099,73785,74942],[765,74942,78083,74942,77587],[771,77587,78083,76430,77752],[777,77752,78083,77421,77752],[783,77752,78002,77171,77587],[789,77587,79074,77091,78083],[795,78083,78413,76430,76760],[801,76760,77421,75438,76231],[807,76231,78083,75769,77587],[813,77587,78744,76430,78579],[819,78579,78994,78163,78579],[825,78579,80727,78413,80397],[831,80397,82380,80066,81609],[837,81609,81609,80066,80727],[843,80727,80727,80066,80066],[849,80066,82050,80066,81223],[855,81223,82050,81223,81884],[861,81884,81884,80397,80893],[867,80893,80893,79074,79956],[873,79956,81058,79074,80066],[879,80066,80066,78083,78579],[885,78579,78579,76760,76926],[891,76926,77421,76760,76926],[897,76926,77421,76760,77091],[903,77091,77752,77091,77421],[909,77421,77752,75438,75934],[915,75934,76845,75684,76595],[921,76595,77421,76595,77256],[927,77256,77256,74446,75107],[933,75107,75107,73455,73950],[939,73950,73950,72793,73289],[945,73289,74035,73039,73620],[951,73620,73785,71140,72298],[957,72298,73455,66843,69157],[963,69157,69157,65190,66017],[969,66017,66017,60231,62215],[975,62215,63537,62215,63537],[981,63537,63537,60893,62215],[987,62215,63537,61884,62545],[993,62545,62545,61554,61719],[999,61719,63537,61719,62711],[1005,62711,64529,60300,62545],[1011,62545,65521,60300,64860],[1017,64860,66843,64860,66347],[1023,66347,66512,65521,66182],[1029,66182,66182,62876,63702],[1035,63702,64529,63207,63207],[1041,63207,64198,63207,63868],[1047,63868,65190,63537,64529],[1053,64529,64529,62545,63372],[1059,63372,63372,61223,62050],[1065,62050,62050,59901,60066],[1071,60066,60481,59816,60231],[1077,60231,60231,59570,59901],[1083,59901,60231,59570,60066],[1089,60066,60231,58579,59405],[1095,59405,61554,59405,61003],[1101,61003,62545,61003,62050],[1107,62050,63537,62050,63207],[1113,63207,64198,63207,63868],[1119,63868,64198,63207,63702],[1125,63702,63702,62215,62876],[1131,62876,64198,62876,63702],[1137,63702,64198,63537,64033],[1143,64033,64283,63618,63868],[1149,63868,65190,62215,63826],[1155,63826,65190,62545,65025],[1161,65025,65025,64198,64529],[1167,64529,64860,63868,64364],[1173,64364,65110,64114,64694],[1179,64694,65190,64198,64694],[1185,64694,66843,64694,66512],[1191,66512,66512,65190,65686],[1197,65686,65851,64198,64694],[1203,64694,64944,63948,64198],[1209,64198,65521,63868,64694],[1215,64694,65440,64444,65190],[1221,65190,65190,63868,64033],[1227,64033,65190,62876,64033],[1233,64033,64529,62876,62876],[1239,62876,63537,62876,63207],[1245,63207,64198,63207,63868],[1251,63868,64860,63868,64529],[1257,64529,64860,64198,64694],[1263,64694,65190,64529,64860],[1269,64860,65440,64610,65190],[1275,65190,65190,64198,64529],[1281,64529,64529,63868,63868],[1287,63868,64118,63370,63620],[1293,63620,63870,62957,63372],[1299,63372,63787,63122,63537],[1305,63537,64529,62876,63702],[1311,63702,64860,63702,64694],[1317,64694,69157,64529,66843],[1323,66843,77752,66843,77587],[1329,77587,78413,76760,77587],[1335,77587,78083,77091,77421],[1341,77421,79074,77421,78413],[1347,78413,79074,78083,78579],[1353,78579,80397,78579,79570],[1359,79570,80397,77752,79074],[1365,79074,79074,77752,78193],[1371,78193,78413,77752,78083],[1377,78083,78413,77421,77917],[1383,77917,77917,77091,77421],[1389,77421,81388,77421,80231],[1395,80231,80647,79981,80397],[1401,80397,80397,79736,79901],[1407,79901,80066,78413,78744],[1413,78744,78994,78163,78413],[1419,78413,78413,76760,77421],[1425,77421,77421,76760,77256],[1431,77256,77506,76510,76926],[1437,76926,78083,76760,77421],[1443,77421,78083,75438,75769],[1449,75769,76430,75769,76264],[1455,76264,80727,76264,78909],[1461,78909,81388,78909,81058],[1467,81058,86678,81058,83868],[1473,83868,86347,83868,86182],[1479,86182,86347,83702,85355],[1485,85355,85355,84033,84364],[1491,84364,84614,83783,84198],[1497,84198,84944,83948,84529],[1503,84529,84694,83372,83868],[1509,83868,84118,83122,83537],[1515,83537,84694,83537,84198],[1521,84198,86678,84198,84694],[1527,84694,86347,84694,85686],[1533,85686,86347,85686,86017],[1539,86017,86017,85355,85521],[1545,85521,85521,81058,82050],[1551,82050,82711,81719,82050],[1557,82050,82713,81800,82463],[1563,82463,83702,82463,82876],[1569,82876,83041,81719,82380],[1575,82380,83041,81719,82380],[1581,82380,82380,80397,81884],[1587,81884,82380,81719,82050],[1593,82050,82300,81469,81884],[1599,81884,82711,81719,82215],[1605,82215,84364,81719,83702],[1611,83702,84033,81388,82835],[1617,82835,83085,81366,81616],[1623,81616,81616,79736,80397],[1629,80397,80647,79816,80066],[1635,80066,80727,80066,80562],[1641,80562,81388,78413,79594],[1647,79594,81388,76760,77421],[1653,77421,77671,76841,77256],[1659,77256,78083,76760,77339],[1665,77339,78413,76760,77091],[1671,77091,80727,77091,78909],[1677,78909,78909,76430,76926],[1683,76926,76926,75769,75934],[1689,75934,75934,74777,75438],[1695,75438,75438,74777,74942],[1701,74942,75107,73124,73785],[1707,73785,74116,71471,72793],[1713,72793,72793,68496,69983],[1719,69983,69983,64198,64364],[1725,64364,65521,62545,64749],[1731,64749,65110,64499,64860],[1737,64860,65110,62295,62545],[1743,62545,63207,59570,60231],[1749,60231,60231,58909,59460],[1755,59460,61554,59460,60893],[1761,60893,61554,60562,60893],[1767,60893,61223,59901,60231],[1773,60231,60812,59981,60562],[1779,60562,61884,59570,59736],[1785,59736,59901,59240,59570],[1791,59570,60231,59570,59901],[1797,59901,61500,59240,59570],[1803,59570,59901,53620,54860],[1809,54860,54860,45686,49322],[1815,49322,49322,40832,43300],[1821,43300,47339,43300,47339],[1827,47339,48331,46347,47504],[1833,47504,50314,47339,48826],[1839,48826,50314,47339,49736],[1845,49736,49736,47008,47669],[1851,47669,47919,46097,46347],[1857,46347,47339,44364,45025],[1863,45025,45686,44033,44033],[1869,44033,45686,44033,44529],[1875,44529,46017,44529,45355],[1881,45355,47008,45355,47008],[1887,47008,47008,45025,45851],[1893,45851,48331,45355,46843],[1899,46843,48992,46843,48066],[1905,48066,49825,47339,49773]],"ma50":[[60.0,108496],[68.0,107709],[76.0,106598],[84.0,105302],[92.0,103960],[100.0,102711],[112.0,101554],[124.0,100397],[136.0,99240],[148.0,98083],[160.0,96926],[172.0,95710],[184.0,94437],[196.0,93193],[208.0,92065],[220.0,91140],[230.0,90428],[240.0,89868],[250.0,89451],[260.0,89162],[270.0,88992],[282.0,89018],[294.0,89250],[306.0,89567],[318.0,89851],[330.0,89983],[344.0,89977],[358.0,89911],[372.0,89765],[386.0,89521],[400.0,89157],[410.0,88648],[420.0,88007],[430.0,87273],[440.0,86486],[450.0,85686],[460.0,84873],[470.0,84020],[480.0,83127],[490.0,82195],[500.0,81223],[510.0,80193],[520.0,79105],[530.0,77986],[540.0,76865],[550.0,75769],[560.0,74642],[570.0,73466],[580.0,72325],[590.0,71302],[600.0,70479],[610.0,69890],[620.0,69477],[630.0,69194],[640.0,68993],[650.0,68826],[660.0,68694],[670.0,68628],[680.0,68628],[690.0,68694],[700.0,68826],[712.0,69051],[724.0,69369],[736.0,69739],[748.0,70122],[760.0,70479],[772.0,70789],[784.0,71077],[796.0,71376],[808.0,71717],[820.0,72132],[832.0,72664],[844.0,73291],[856.0,73949],[868.0,74576],[880.0,75107],[888.0,75544],[896.0,75927],[904.0,76258],[912.0,76536],[920.0,76760],[928.0,76938],[936.0,77067],[944.0,77141],[952.0,77152],[960.0,77091],[968.0,76975],[976.0,76808],[984.0,76567],[992.0,76229],[1000.0,75769],[1010.0,75155],[1020.0,74404],[1030.0,73563],[1040.0,72680],[1050.0,71802],[1060.0,70892],[1070.0,69919],[1080.0,68938],[1090.0,68004],[1100.0,67174],[1110.0,66441],[1120.0,65769],[1130.0,65166],[1140.0,64640],[1150.0,64198],[1160.0,63855],[1170.0,63603],[1180.0,63425],[1190.0,63299],[1200.0,63207],[1210.0,63163],[1220.0,63181],[1230.0,63238],[1240.0,63310],[1250.0,63372],[1262.0,63393],[1274.0,63389],[1286.0,63408],[1298.0,63496],[1310.0,63702],[1320.0,64042],[1330.0,64484],[1340.0,65004],[1350.0,65578],[1360.0,66182],[1372.0,66843],[1384.0,67577],[1396.0,68344],[1408.0,69104],[1420.0,69818],[1428.0,70473],[1436.0,71094],[1444.0,71702],[1452.0,72317],[1460.0,72959],[1468.0,73634],[1476.0,74331],[1484.0,75037],[1492.0,75741],[1500.0,76430],[1508.0,77133],[1516.0,77859],[1524.0,78564],[1532.0,79204],[1540.0,79736],[1548.0,80140],[1556.0,80447],[1564.0,80684],[1572.0,80878],[1580.0,81058],[1592.0,81213],[1604.0,81324],[1616.0,81407],[1628.0,81478],[1640.0,81554],[1650.0,81665],[1660.0,81801],[1670.0,81915],[1680.0,81958],[1690.0,81884],[1698.0,81716],[1706.0,81486],[1714.0,81158],[1722.0,80697],[1730.0,80066],[1740.0,79179],[1750.0,78059],[1760.0,76837],[1770.0,75644],[1780.0,74612],[1785.2,73818],[1790.4,73177],[1795.6,72569],[1800.8,71874],[1806.0,70975],[1814.8,69833],[1823.6,68527],[1832.4,67115],[1841.2,65653],[1850.0,64198],[1861.0,62619],[1872.0,60876],[1883.0,59170],[1894.0,57698],[1905,56661]],"ma200":[[60.0,110149],[88.0,109826],[116.0,109366],[144.0,108836],[172.0,108303],[200.0,107835],[220.0,107434],[240.0,107056],[260.0,106696],[280.0,106351],[300.0,106017],[316.0,105730],[332.0,105493],[348.0,105251],[364.0,104948],[380.0,104529],[394.0,103985],[408.0,103355],[422.0,102649],[436.0,101879],[450.0,101058],[470.0,100153],[490.0,99158],[510.0,98118],[530.0,97083],[550.0,96099],[570.0,95178],[590.0,94286],[610.0,93410],[630.0,92532],[650.0,91636],[670.0,90719],[690.0,89789],[710.0,88856],[730.0,87926],[750.0,87008],[770.0,86089],[790.0,85164],[810.0,84251],[830.0,83372],[850.0,82545],[870.0,81780],[890.0,81062],[910.0,80380],[930.0,79721],[950.0,79074],[970.0,78445],[990.0,77841],[1010.0,77254],[1030.0,76676],[1050.0,76099],[1070.0,75527],[1090.0,74963],[1110.0,74405],[1130.0,73849],[1150.0,73289],[1170.0,72706],[1190.0,72102],[1210.0,71508],[1230.0,70957],[1250.0,70479],[1264.0,70060],[1278.0,69678],[1292.0,69357],[1306.0,69120],[1320.0,68992],[1336.0,69001],[1352.0,69132],[1368.0,69341],[1384.0,69584],[1400.0,69818],[1420.0,70046],[1440.0,70296],[1460.0,70564],[1480.0,70847],[1500.0,71140],[1520.0,71468],[1540.0,71833],[1560.0,72200],[1580.0,72532],[1600.0,72793],[1612.0,72982],[1624.0,73123],[1636.0,73218],[1648.0,73272],[1660.0,73289],[1676.0,73275],[1692.0,73226],[1708.0,73135],[1724.0,72993],[1740.0,72793],[1753.2,72525],[1766.4,72193],[1779.6,71814],[1792.8,71402],[1806.0,70975],[1825.8,70482],[1845.6,69912],[1865.4,69341],[1885.2,68844],[1905,68496]],"rsi":[[16,46.0],[45,33.9],[68,21.8],[90,36.9],[120,47.8],[158,53.3],[185,44.8],[230,47.2],[255,52.1],[275,64.2],[290,52.1],[317,69.0],[345,53.3],[385,47.2],[418,17.5],[430,32.1],[460,38.7],[500,36.3],[525,39.9],[543,56.9],[560,44.8],[600,59.9],[625,44.8],[655,41.2],[690,47.2],[725,63.0],[760,60.5],[800,58.1],[830,67.8],[855,67.8],[885,52.1],[930,52.1],[955,27.8],[972,15.1],[995,30.8],[1018,42.4],[1050,36.9],[1085,32.1],[1110,50.8],[1150,52.1],[1185,60.5],[1225,46.0],[1260,50.2],[1302,43.0],[1325,85.4],[1352,81.2],[1370,69.0],[1410,65.4],[1450,50.8],[1470,73.3],[1500,63.0],[1533,68.4],[1550,49.6],[1580,47.2],[1607,53.9],[1630,39.9],[1655,36.9],[1672,49.0],[1690,36.9],[1706,32.7],[1722,21.8],[1745,18.1],[1765,27.8],[1800,27.8],[1814,10.8],[1835,33.9],[1865,30.2],[1885,38.7],[1905,48.4]],"trend":[[1525,87339],[1920,69322]],"months":[[114,"Dez"],[257,"2026"],[399,"Feb"],[529,"Mär"],[671,"Apr"],[811,"Mai"],[953,"Jun"],[1092,"Jul"],[1233,"Aug"],[1377,"Sep"],[1516,"Okt"],[1658,"Nov"],[1797,"Dez"]]};
  S.cxTA = (st, p, ctx) => {
    const F = frame(st, p, ctx, { SH: p.rsi ? 940 : 860, tone: 'blue', zoom: 0 }), { w, W, SH } = F, PR = W - 128, top = 26, bot = SH - 62 - (p.rsi ? 250 : 0);
    const cid = 'cx' + ++uid, cp = C.s('clipPath', { id: cid }, F.defs); C.s('rect', { x: 0, y: 0, width: PR, height: bot + 8 }, cp);
    rect(w, 0, 0, W, SH, 0, '#ffffff', { opacity: 0.62 });
    let V = { ...p.cam[0] }; const X1 = (x) => (x - V.x0) / (V.x1 - V.x0) * PR, Y1 = (v) => top + (V.hi - v) / (V.hi - V.lo) * (bot - top);
    const grid = [...Array(11)].map((_, i) => { const v = (i + 3) * 10000, a = g(w); return { v, a, l: line(a, '', '#e4e8ef', 2), t: text(a, W - 62, 0, (i + 3) + '0.000', 27, X.grey) }; });
    const mon = TA.months.map(([x, s]) => ({ x, e: text(w, 0, SH - 22, s, 30, X.grey) }));
    const plot = g(w, { 'clip-path': `url(#${cid})` });
    const zs = (p.zones || []).map((z) => { const a = g(plot), c = X[z.tone]; const o = { z, a, r: rect(a, 0, 0, 0, 0, 0, c, { opacity: 0.17 }), u: line(a, '', c, 6), d: line(a, '', c, 6), lab: F.pill(0, 0, z.text, z.at + 0.35, { tone: z.tone, size: z.size || 38 }) }; ctx.cue('whoosh', z.at, 0.5); return o; });
    const cs = TA.c.map((q) => { const up = q[4] >= q[1], c = up ? '#00a85a' : '#e8352b', a = g(plot); return { q, a, l: line(a, '', c, 2.5, { 'stroke-linecap': 'butt' }), b: rect(a, 0, 0, 4, 4, 1, c) }; });
    const mk = (pts, c, at0, wd = 7) => ({ pts, at0, e: line(plot, '', c, wd) });
    const lines = []; if (p.ma200) lines.push(mk(TA.ma200, '#3b8cff', p.ma200.at)); if (p.ma50) lines.push(mk(TA.ma50, X.gold, p.ma50.at)); if (p.trend) lines.push(mk(TA.trend, X.red, p.trend.at, 6));
    const curve = (pts, u, fx, fy) => { const e = pts[0][0] + (pts[pts.length - 1][0] - pts[0][0]) * u; let d = ''; for (let i = 0; i < pts.length; i++) { const [x, v] = pts[i]; if (x > e) { if (i) { const [a, b] = pts[i - 1], z = (e - a) / (x - a); d += `L${fx(e).toFixed(1)} ${fy(b + (v - b) * z).toFixed(1)}`; } break; } d += `${i ? 'L' : 'M'}${fx(x).toFixed(1)} ${fy(v).toFixed(1)}`; } return d; };
    const paths = (p.paths || []).map((q) => { ctx.cue('whoosh', q.at, 0.5); return { q, e: line(plot, '', X[q.tone], 11, { 'stroke-dasharray': '4 20' }), h: path(plot, 'M0 -26L22 16H-22Z', X[q.tone]) }; });
    const ring = p.cross ? circ(plot, 0, 0, 50, 'none', { stroke: X.red, 'stroke-width': 10 }) : null; if (ring) ctx.cue('impact', p.cross.at, 0.8);
    const now = p.now ? { l: line(plot, '', X.green, 4, { 'stroke-dasharray': '3 12' }), h: circ(plot, 0, 0, 12, X.green), d: circ(plot, 0, 0, 12, X.green) } : null; const nowTag = p.now ? F.pill(0, 0, '49.773', p.now.at, { tone: 'green', size: 28 }) : null;
    const labs = (p.marks || []).map((m) => ({ m, e: F.pill(0, 0, m.text, m.at, { tone: m.tone || 'dark', size: m.size || 38, until: m.until }) }));
    let rs = null; if (p.rsi) { const y0 = bot + 34, h = 206, a = g(w), RY = (v) => y0 + (90 - v) / 85 * h; rect(a, 8, y0, PR - 8, h, 14, '#f4efff'); rect(a, 8, RY(30), PR - 8, y0 + h - RY(30), 10, X.red, { opacity: 0.09 }); line(a, `M8 ${RY(30)}H${PR}`, '#c9b8f5', 3, { 'stroke-dasharray': '8 10' }); text(a, W - 62, RY(30) + 10, '30', 27, X.grey); text(a, W - 62, RY(70) + 10, 'RSI', 32, X.purple); const c2 = 'cx' + ++uid, q2 = C.s('clipPath', { id: c2 }, F.defs); C.s('rect', { x: 8, y: y0, width: PR - 8, height: h }, q2); const b = g(a, { 'clip-path': `url(#${c2})` }); rs = { RY, e: line(b, '', X.purple, 7) }; }
    const div = (p.links || []).map((q) => { ctx.cue('impact', q.at, 0.6); return { q, e: line(w, '', X[q.tone || 'red'], 10), a: circ(w, 0, 0, 16, '#fff', { stroke: X[q.tone || 'red'], 'stroke-width': 8 }), b: circ(w, 0, 0, 16, '#fff', { stroke: X[q.tone || 'red'], 'stroke-width': 8 }) }; });
    if (p.source !== false) { const s = C.h('div', { style: { padding: '14px 8px 0', fontSize: '25px', fontWeight: 800, color: X.grey, textAlign: 'center', whiteSpace: 'nowrap' } }, F.card, p.source || 'Kursdaten: Investing.com · Stand: 25.12.2026'); s.dataset.own = 1; }
    if (p.reveal) ctx.cue('riser', p.reveal.at, 0.4); if (p.seal) F.seal(p.seal.x || PR / 2, p.seal.y || SH / 2, p.seal.text, p.seal.at, p.seal);
    (p.pills || []).forEach((q) => F.pill(q.x ?? W / 2, q.y ?? 60, q.text, q.at, q)); (p.cam || []).slice(1).forEach((c) => ctx.cue('whoosh', c.at, 0.5));
    const Z = p.cam[p.cam.length - 1]; (p.hits || []).forEach((h) => { F.burst((h.x - Z.x0) / (Z.x1 - Z.x0) * PR, top + (Z.hi - h.v) / (Z.hi - Z.lo) * (bot - top), h.at, X[h.tone || 'red'], h.n || 34); ctx.cue('impact', h.at, h.gain || 0.8); F.list.push((t) => { F.shake += hit(t, h.at, 0.4, h.amp || 14); }); });
    return (t) => {
      V = { ...p.cam[0] }; p.cam.slice(1).forEach((c) => { const u = k(t, c.at, c.dur || 0.9, 'inOut'); ['x0', 'x1', 'lo', 'hi'].forEach((n) => { V[n] += (c[n] - V[n]) * u; }); });
      const br = Math.sin(t * 0.9) * 0.006 * (V.x1 - V.x0); V.x0 += br; V.x1 += br;
      const upTo = p.reveal ? (p.reveal.from || 14) + (1914 - (p.reveal.from || 14)) * k(t, p.reveal.at, p.reveal.dur, 'inOut') : 1e9, cw = Math.max(2.4, 6 / (V.x1 - V.x0) * PR * 0.66);
      grid.forEach((q) => { const y = Y1(q.v); op(q.a, y > top + 8 && y < bot + 4 ? 1 : 0); q.l.setAttribute('d', `M0 ${y}H${PR}`); q.t.setAttribute('y', y + 10); });
      mon.forEach((m) => { const x = X1(m.x); m.e.setAttribute('x', x); op(m.e, x > 45 && x < PR - 25 && !(V.x1 - V.x0 > 1300 && TA.months.findIndex((z) => z[0] === m.x) % 2 === 0) ? 1 : 0); });
      cs.forEach(({ q, a, l, b }) => { const x = X1(q[0]); if (q[0] > upTo || x < -20 || x > PR + 20) return a.setAttribute('display', 'none'); a.removeAttribute('display'); l.setAttribute('d', `M${x} ${Y1(q[2])}V${Y1(q[3])}`); l.setAttribute('stroke-width', Math.max(2, cw * 0.2)); const y1 = Y1(Math.max(q[1], q[4])), y2 = Y1(Math.min(q[1], q[4])); b.setAttribute('x', x - cw / 2); b.setAttribute('width', cw); b.setAttribute('y', y1); b.setAttribute('height', Math.max(3, y2 - y1)); });
      lines.forEach((q) => { const u = k(t, q.at0, 0.9, 'inOut'); op(q.e, u > 0 ? 1 : 0); q.e.setAttribute('d', curve(q.pts, Math.max(0.001, u), X1, Y1)); });
      zs.forEach(({ z, a, r, u, d, lab }) => { const q = k(t, z.at, 0.45, 'out'), y1 = Y1(z.hi), y2 = Y1(z.lo); op(a, q > 0 ? 1 : 0); r.setAttribute('width', PR * q); r.setAttribute('y', y1); r.setAttribute('height', y2 - y1); op(r, 0.17 + 0.07 * Math.sin(t * 5)); u.setAttribute('d', `M0 ${y1}H${PR * q}`); d.setAttribute('d', `M0 ${y2}H${PR * q}`); lab.style.left = (z.lx || 0.32) * PR + 'px'; lab.style.top = (y1 + y2) / 2 + (z.dy || 0) + 'px'; });
      paths.forEach(({ q, e, h }) => { const u = k(t, q.at, q.dur || 1.1, 'inOut'); op(e, u > 0 ? 1 : 0); op(h, u > 0 ? 1 : 0); if (!u) return; const dd = curve(q.pts, u, X1, Y1); e.setAttribute('d', dd); const n = dd.split(/[ML]/).slice(1).map((s) => s.split(' ').map(Number)), a = n[n.length - 1], b = n[n.length - 2] || a; at(h, a[0], a[1], 1 + 0.1 * Math.sin(t * 8), Math.atan2(a[1] - b[1], a[0] - b[0]) * 180 / Math.PI + 90); });
      if (ring) { const u = k(t, p.cross.at, 0.3, 'out'), x = X1(1806), y = Y1(71500); op(ring, u); ring.setAttribute('cx', x); ring.setAttribute('cy', y); ring.setAttribute('r', 160 - 105 * u + Math.sin(t * 7) * 5); F.shake += hit(t, p.cross.at + 0.25, 0.4, 10); }
      if (now) { const u = k(t, p.now.at, 0.4, 'out'), x = X1(1905), y = Y1(49773), f = (t * 1.4) % 1; now.l.setAttribute('d', `M0 ${y}H${PR * u}`); [now.h, now.d].forEach((e) => { e.setAttribute('cx', x); e.setAttribute('cy', y); op(e, u); }); now.h.setAttribute('r', 12 + 34 * f); op(now.h, 0.5 * (1 - f) * u); nowTag.style.left = W - 63 + 'px'; nowTag.style.top = y + 'px'; }
      labs.forEach(({ m, e }) => { e.style.left = Math.max(110, Math.min(W - 130, X1(m.x) + (m.dx || 0))) + 'px'; e.style.top = Y1(m.v) + (m.dy || -50) + 'px'; });
      if (rs) rs.e.setAttribute('d', curve(TA.rsi, p.reveal ? Math.max(0.001, (upTo - 14) / 1900) : 1, X1, rs.RY));
      div.forEach(({ q, e, a, b }) => { const u = k(t, q.at, 0.5, 'out'), f = q.on === 'rsi' ? rs.RY : Y1, [A, B] = q.pts, x1 = X1(A[0]), y1 = f(A[1]), x2 = x1 + (X1(B[0]) - x1) * u, y2 = y1 + (f(B[1]) - y1) * u; [e, a, b].forEach((z) => op(z, u > 0 ? 1 : 0)); e.setAttribute('d', `M${x1} ${y1}L${x2} ${y2}`); a.setAttribute('cx', x1); a.setAttribute('cy', y1); b.setAttribute('cx', x2); b.setAttribute('cy', y2); });
      F.fin(t);
    };
  };

  // ------------------------------------------------------------ cxBounce ---
  // Bitcoin smashes through the room onto a slab, bounces to the ceiling and
  // hangs there while the floor keeps cracking and chunks break away.
  S.cxBounce = (st, p, ctx) => {
    const F = frame(st, p, ctx, { SH: 860, tone: 'red', zoom: 0.05 }), { w, W, SH } = F, fy = 668, cy = 250, hitA = p.hitAt || 0.75, topA = hitA + 0.75, r = 98;
    const ceil = line(w, `M40 ${cy}H${W - 40}`, X.red, 8, { 'stroke-dasharray': '22 16' }); const cg = g(w); rect(cg, W - 268, cy - 70, 228, 58, 14, X.red); text(cg, W - 154, cy - 29, p.top || '50.000 $', 40, '#fff');
    const slab = [...Array(7)].map((_, i) => { const a = g(w), x = 30 + i * 124, j = (n) => (R(n) - 0.5) * 26; path(a, `M${x + (i ? j(i) : 0)} ${fy}H${x + 124 + (i < 6 ? j(i + 1) : 0)}L${x + 124 + (i < 6 ? j(i + 11) : 0)} ${fy + 92}H${x + (i ? j(i + 10) : 0)}Z`, i % 2 ? '#39414f' : '#414a5a'); return a; });
    const crack = [...Array(9)].map((_, i) => { const s = i % 2 ? 1 : -1, x = 400 + s * i * 12; let d = `M${x} ${fy}`, a = x, b = fy; for (let j = 0; j < 4; j++) { a += s * (18 + R(i * 7 + j) * 38); b += 11 + R(i + j * 5) * 9; d += `L${a} ${b}`; } return line(w, d, '#ffb0a8', 6, { pathLength: 1, 'stroke-dasharray': 1 }); });
    const fl = g(w); rect(fl, 40, fy + 108, 236, 60, 14, X.dark); text(fl, 158, fy + 151, p.floor || '40.800 $', 40, '#fff');
    const tr1 = line(w, '', X.red, 16), tr2 = line(w, '', X.green, 16), wave = circ(w, 400, fy, 10, 'none', { stroke: X.red, 'stroke-width': 14 });
    const co = g(w, { filter: 'url(#cxsh)' }); const gf = grad(F, '#ffb648', '#f07c00'); circ(co, 0, 7, r, '#b85a00'); circ(co, 0, 0, r, gf); circ(co, 0, 0, r * 0.8, 'none', { stroke: '#ffe0ac', 'stroke-width': 7 }); text(co, 0, 44, '₿', 124, '#fff', { 'letter-spacing': 0 });
    const num = C.h('div', { style: { position: 'absolute', right: '40px', top: '30px', fontSize: '92px', fontWeight: 900, letterSpacing: '-4px', fontVariantNumeric: 'tabular-nums', zIndex: 4 } }, F.stage);
    ctx.cue('whoosh', 0.05, 0.8); ctx.cue('impact', hitA, 1); ctx.cue('riser', hitA + 0.1, 0.5); ctx.cue('impact', topA, 0.6); [2.3, 2.9, 3.5].forEach((a) => ctx.cue('impact', a, 0.4));
    F.burst(400, fy, hitA, X.red, 46); F.burst(400, fy - 20, hitA + 0.05, X.gold, 26); F.burst(560, cy, topA, X.red, 22);
    if (p.seal) F.seal(p.seal.x || W / 2, p.seal.y || 480, p.seal.text, p.seal.at, p.seal);
    const pos = (t) => { if (t < hitA) { const u = Math.max(0, t / hitA); return [150 + 250 * u, 60 + (fy - r - 60) * u * u]; } if (t < topA) { const u = k(t, hitA, topA - hitA, 'out'); return [400 + 160 * u, fy - r + (cy + r - fy + r) * u]; } const z = t - topA; return [560 + Math.min(70, z * 14), cy + r + 26 - 26 * Math.abs(Math.cos(z * 4.2)) * Math.exp(-z * 0.25) + Math.min(34, z * 8)]; };
    return (t) => {
      const [x, y] = pos(t); let d1 = '', d2 = ''; for (let i = 0; i <= 22; i++) { const a = Math.min(t, hitA) * i / 22, q = pos(a); d1 += `${i ? 'L' : 'M'}${q[0]} ${q[1]}`; if (t > hitA) { const b = hitA + (Math.min(t, topA) - hitA) * i / 22, z = pos(b); d2 += `${i ? 'L' : 'M'}${z[0]} ${z[1]}`; } }
      tr1.setAttribute('d', d1); tr2.setAttribute('d', d2); op(tr1, 0.75); op(tr2, 0.85);
      const sq = Math.exp(-Math.abs(t - hitA) * 14) * 0.28; co.setAttribute('transform', `translate(${x} ${y + sq * r}) rotate(${t < topA ? t * 210 - 160 : Math.sin(t * 3) * 8}) scale(${1 + sq} ${1 - sq})`);
      const wv = (t - hitA) / 0.6; op(wave, wv > 0 && wv < 1 ? 1 - wv : 0); wave.setAttribute('r', 20 + 420 * Math.max(0, wv));
      crack.forEach((e, i) => { const u = k(t, hitA + (i < 5 ? 0 : 1.1 + (i - 5) * 0.45), 0.3, 'out'); op(e, u ? 1 : 0); e.setAttribute('stroke-dashoffset', 1 - u); });
      slab.forEach((e, i) => { const a = [9, 4.4, 2.9, 3.5, 2.3, 5, 9][i], u = Math.max(0, t - a), j = t > hitA && u === 0 ? Math.sin(t * 60 + i) * 1.6 : 0; e.setAttribute('transform', `translate(${j} ${Math.min(26, 60 * u * u)}) rotate(${Math.min(5, u * 12) * (i % 2 ? 1 : -1)} ${92 + i * 124} ${fy + 46})`); });
      const v = t < hitA ? 60000 - 19200 * Math.pow(t / hitA, 2) : 40800 + 9200 * k(t, hitA, topA - hitA + 0.15, 'out'); num.textContent = Math.round(v / 10).toLocaleString('de-DE').replace(/\./g, '') + '0'; num.textContent = (Math.round(v / 100) * 100).toLocaleString('de-DE') + ' $'; num.style.color = t < hitA + 0.05 ? X.red : t < topA + 0.4 ? X.green : X.dark; num.style.transform = `scale(${1 + 0.16 * Math.exp(-Math.abs(t - hitA) * 9)})`; num.style.transformOrigin = 'right center';
      op(ceil, k(t, hitA, 0.3) * (0.65 + 0.35 * Math.sin(t * 7))); op(cg, k(t, topA - 0.2, 0.15)); op(fl, k(t, hitA, 0.1));
      F.extra = hit(t, hitA, 0.6, 24) + hit(t, topA, 0.35, 9) + hit(t, 2.3, 0.3, 6) + hit(t, 2.9, 0.3, 6); F.punch = 0.1 * Math.exp(-Math.abs(t - hitA) * 7); F.fin(t);
    };
  };

  // ------------------------------------------------------------- cxWhale ---
  // A whale glides through the water and swallows a stream of bitcoins.
  S.cxWhale = (st, p, ctx) => {
    const F = frame(st, p, ctx, { SH: 860, tone: 'blue', zoom: 0.05 }), { w, W, SH } = F, sea = grad(F, '#dff1ff', '#7fbdf5'), surf = 250;
    const w1 = path(w, '', '#bfe2ff', { opacity: 0.75 }), w2 = path(w, '', sea);
    const bub = [...Array(18)].map((_, i) => circ(w, 0, 0, 5 + R(i) * 12, '#fff', { opacity: 0.55 }));
    const N = 26, cs = [...Array(N)].map((_, i) => coin(F, w, 30 + R(i) * 12, '₿'));
    const wh = g(w, { filter: 'url(#cxsh)' }), body = grad(F, '#3b7bea', '#1b3f9c');
    const tail = g(wh); path(tail, 'M0 -34Q90 -30 128 -8L206 -92Q226 -96 222 -70Q214 -26 178 6Q220 22 236 62Q236 84 212 78L124 34Q70 46 0 40Z', body);
    path(wh, 'M-330 -14Q-322 -128 -170 -150Q-10 -168 110 -92Q176 -52 214 -40V38Q150 88 40 116Q-120 146 -236 104Q-318 74 -330 -14Z', body);
    const belly = path(wh, '', '#e9f3ff'); [0, 1, 2, 3].forEach((i) => line(wh, `M${-262 + i * 8} ${62 + i * 13}Q-150 ${96 + i * 13} ${-20 - i * 16} ${84 + i * 9}`, '#b7cff5', 4)); const jaw = path(wh, '', '#12275f');
    circ(wh, -214, -34, 17, '#fff'); circ(wh, -219, -33, 10, X.dark); const fin = path(wh, 'M-70 66Q-20 150 60 186Q76 190 72 168Q56 96 14 52Z', '#16327f');
    const jet = [...Array(12)].map((_, i) => circ(w, 0, 0, 8 + R(i) * 10, '#5fb1ff')); const num = C.h('div', { style: { position: 'absolute', left: 0, right: 0, top: '26px', textAlign: 'center', fontSize: '128px', fontWeight: 900, letterSpacing: '-6px', color: X.dark, zIndex: 4, fontVariantNumeric: 'tabular-nums' } }, F.stage);
    const sub = C.h('div', { style: { position: 'absolute', left: 0, right: 0, top: '166px', textAlign: 'center', fontSize: '38px', fontWeight: 900, color: X.blue, zIndex: 4 } }, F.stage, p.unit);
    (p.pills || []).forEach((q) => F.pill(q.x ?? W / 2, q.y ?? 790, q.text, q.at, q)); [0, 1, 2, 3, 4, 5, 6, 7].forEach((i) => ctx.cue('coins', 0.6 + i * 0.45, 0.4)); ctx.cue('impact', p.at + p.dur, 0.8); F.burst(W / 2, 100, p.at + p.dur, X.blue, 34);
    return (t) => {
      const wave = (y, a, s, ph) => { let d = `M0 ${SH}V${y}`; for (let x = 0; x <= W; x += 33) d += `L${x} ${y + Math.sin(x / 90 + t * s + ph) * a}`; return d + `V${SH}Z`; }; w1.setAttribute('d', wave(surf - 14, 13, 2, 1)); w2.setAttribute('d', wave(surf + 8, 11, -2.4, 0));
      bub.forEach((e, i) => { const u = (t * (0.16 + R(i) * 0.2) + R(i + 7)) % 1; e.setAttribute('cx', R(i + 30) * W + Math.sin(t * 2 + i) * 14); e.setAttribute('cy', SH - u * (SH - surf - 40)); });
      const q = k(t, 0, 0.9, 'out'), wx = 1250 - 735 * q + Math.sin(t * 0.8) * 16, wy = 540 + Math.sin(t * 1.7) * 18, rot = Math.sin(t * 1.7 + 0.8) * 3.5; at(wh, wx, wy, 0.85, rot); at(tail, 176, 0, 1, Math.sin(t * 4.2) * 11); fin.setAttribute('transform', `rotate(${Math.sin(t * 3) * 9} -30 70)`);
      const m = 16 + 26 * Math.abs(Math.sin(t * 5)); jaw.setAttribute('d', `M-331 ${20 - m * 0.3}Q-270 ${26 - m * 0.4} -196 34Q-262 ${40 + m} -318 ${36 + m * 0.6}Z`); belly.setAttribute('d', `M-312 ${46 + m * 0.4}Q-250 60 -190 58Q-30 74 120 74Q-20 128 -140 122Q-280 112 -312 ${46 + m * 0.4}Z`);
      cs.forEach((e, i) => { const u = ((t * 0.62 + i / N) % 1), sx = -60 + R(i) * 120, sy = 330 + R(i + 11) * 430, mx = wx - 252, my = wy + 26, z = u * u; op(e, t < 0.35 ? 0 : u > 0.94 ? 0 : Math.min(1, u * 8)); at(e, sx + (mx - sx) * z + 40 * Math.sin(u * 7 + i) * (1 - u), sy + (my - sy) * z, 1 - 0.55 * z, u * 300); });
      jet.forEach((e, i) => { const u = (t * 1.1 + i / 12) % 1; op(e, t > 0.8 ? 0.85 * (1 - u) : 0); e.setAttribute('cx', wx - 76 + (R(i) - 0.5) * 150 * u); e.setAttribute('cy', wy - 126 - 330 * u + 330 * u * u); });
      const v = p.value * k(t, p.at, p.dur, 'out'); num.textContent = (p.pre || '') + (Math.round(v / 100) * 100).toLocaleString('de-DE'); num.style.transform = `scale(${1 + 0.12 * Math.exp(-Math.abs(t - p.at - p.dur) * 8)})`; op(sub, 1); F.extra = hit(t, p.at + p.dur, 0.4, 12); F.fin(t);
    };
  };

  // -------------------------------------------------------------- cxXmas ---
  // Snowy night-free Christmas room: price climbs to a coin with a Santa hat,
  // a dotted path runs on to a present for next year, guesses pop out of it.
  S.cxXmas = (st, p, ctx) => {
    const F = frame(st, p, ctx, { SH: 900, tone: 'red', zoom: 0.03 }), { w, W, SH } = F, G = 640, gA = p.giftAt;
    const tree = (x, y, s) => { const a = g(w); at(a, x, y, s); rect(a, -14, -20, 28, 50, 4, '#8a5a34'); [[0, 118], [-70, 96], [-132, 72]].forEach(([dy, r], i) => path(a, `M0 ${dy - 120}L${r} ${dy}Q0 ${dy + 22} ${-r} ${dy}Z`, ['#0b7f49', '#0f9a59', '#19b56b'][i])); const l = [[-60, -14], [0, -6], [58, -16], [-40, -78], [34, -82], [0, -142]].map(([q, z], i) => circ(a, q, z, 9, [X.red, X.gold, '#fff'][i % 3])); return l; };
    path(w, `M0 ${G + 6}Q230 ${G - 46} 470 ${G}T${W} ${G - 16}V${SH}H0Z`, '#ffffff'); path(w, `M0 ${G + 40}Q260 ${G + 4} 520 ${G + 40}T${W} ${G + 26}V${SH}H0Z`, '#e9f0fa'); const lights = [...tree(92, G + 10, 1.05), ...tree(W - 60, G - 4, 0.8)];
    const P0 = [[150, 560], [205, 520], [245, 538], [300, 470], [345, 488], [420, 372]], glow = line(w, '', '#b9efcf', 30, { opacity: 0.6 }), ln = line(w, '', X.green, 15);
    const dash = line(w, '', X.gold, 11, { 'stroke-dasharray': '3 22' }); const co = g(w, { filter: 'url(#cxsh)' }), gf = grad(F, '#ffb648', '#f07c00'), r = 82; circ(co, 0, 7, r, '#b85a00'); circ(co, 0, 0, r, gf); circ(co, 0, 0, r * 0.8, 'none', { stroke: '#ffe0ac', 'stroke-width': 6 }); text(co, 0, 38, '₿', 106, '#fff', { 'letter-spacing': 0 });
    const hat = g(co); path(hat, 'M-66 -58Q-40 -150 40 -158Q84 -156 104 -96Q70 -122 48 -104Q62 -78 66 -58Z', X.red); rect(hat, -80, -74, 160, 34, 17, '#fff'); circ(hat, 106, -92, 20, '#fff');
    const gift = g(w, { filter: 'url(#cxsh)' }), gx = 676, gy = 500, bx = grad(F, '#ff5a50', '#d81f16'); rect(gift, -98, -20, 196, 160, 14, bx); rect(gift, -17, -20, 34, 160, 0, X.gold); const lid = g(gift); rect(lid, -112, -66, 224, 52, 12, '#ff6d63'); rect(lid, -17, -66, 34, 52, 0, X.gold); path(lid, 'M0 -66Q-84 -140 -78 -84Q-70 -58 0 -66Q84 -140 78 -84Q70 -58 0 -66Z', 'none', { stroke: X.gold, 'stroke-width': 15, 'stroke-linejoin': 'round' });
    circ(gift, 0, 62, 54, '#fff'); const q0 = text(gift, 0, 92, '?', 88, X.red); const gs = p.guesses.map((s, i) => { const e = g(F.top), bw = 236, c = X[['green', 'red', 'purple', 'blue'][i % 4]]; rect(e, -bw / 2, -36, bw, 72, 24, '#fff', { filter: 'url(#cxsh)', stroke: c, 'stroke-width': 5 }); text(e, 0, 14, s, 40, c); ctx.cue('pop', gA + 0.55 + i * 0.6, 0.4); return e; });
    const snow = [...Array(46)].map((_, i) => circ(F.top, 0, 0, 3 + R(i) * 6, '#ffffff', { stroke: '#c9d9ee', 'stroke-width': 1.5 }));
    ctx.cue('riser', 0.1, 0.4); ctx.cue('success', 1.25, 0.6); F.burst(420, 372, 1.25, X.green, 26); ctx.cue('whoosh', gA - 0.9, 0.5); ctx.cue('impact', gA + 0.3, 0.8); F.burst(gx, gy - 60, gA + 0.3, X.gold, 44);
    F.pill(300, 70, p.left, 1.35, { tone: 'green', size: 38 }); F.pill(gx, 676, p.right2, gA, { tone: 'dark', size: 36 }); F.pill(W / 2, SH - 118, 'Schreib’s in die Kommentare 👇', p.ctaAt, { tone: 'dark', size: 38 }); F.pill(W / 2, SH - 44, p.note, p.ctaAt + 0.4, { tone: 'dark', size: 24, cue: 'tick' });
    return (t) => {
      const u = k(t, 0.1, 1.15, 'out') * (P0.length - 1); let d = `M${P0[0]}`, hx = P0[0][0], hy = P0[0][1]; for (let i = 1; i < P0.length; i++) { const z = Math.max(0, Math.min(1, u - i + 1)); if (!z) break; hx = P0[i - 1][0] + (P0[i][0] - P0[i - 1][0]) * z; hy = P0[i - 1][1] + (P0[i][1] - P0[i - 1][1]) * z; d += `L${hx} ${hy}`; } ln.setAttribute('d', d); glow.setAttribute('d', d);
      at(co, hx, hy - 30 + Math.sin(t * 2.6) * 7, 0.7 + 0.3 * spr(t, 0.1) + 0.12 * Math.exp(-Math.abs(t - 1.25) * 8), Math.sin(t * 2.2) * 7); hat.setAttribute('transform', `rotate(${Math.sin(t * 5) * 4} 0 -58)`);
      const v = k(t, gA - 0.9, 0.9, 'inOut'); let e = ''; for (let i = 0; i <= 24 * v; i++) { const z = i / 24; e += `${i ? 'L' : 'M'}${490 + 120 * z} ${360 + 70 * z - Math.sin(z * Math.PI) * 60}`; } dash.setAttribute('d', e || 'M0 0'); op(dash, v ? 1 : 0); dash.setAttribute('stroke-dashoffset', -t * 40);
      const o = k(t, gA + 0.3, 0.35, 'out'), sh = t > gA && t < gA + 0.3 ? Math.sin(t * 90) * 5 : 0; gift.setAttribute('transform', `translate(${gx} ${gy}) rotate(${sh}) scale(${spr(t, 0.6)})`); lid.setAttribute('transform', `translate(${92 * o} ${-46 * o}) rotate(${26 * o})`);
      q0.setAttribute('font-size', 88 + 8 * Math.sin(t * 5));
      gs.forEach((b, i) => { const c = gs.length * 0.6, a = gA + 0.55 + i * 0.6, z = t - a; if (z < 0) return op(b, 0); const y = ((z / (c + 0.3)) % 1); op(b, Math.min(1, y * 8) * (1 - k(y, 0.78, 0.22))); at(b, gx + [-70, 74, -40, 60][i % 4] + Math.sin(z * 2 + i) * 16, gy - 110 - 330 * y, 0.6 + 0.4 * Math.min(1, y * 6), Math.sin(z * 3 + i) * 5); });
      lights.forEach((b, i) => op(b, 0.45 + 0.55 * Math.abs(Math.sin(t * 4 + i * 1.3)))); snow.forEach((b, i) => { b.setAttribute('cx', R(i + 5) * W + Math.sin(t * 1.2 + i) * 24); b.setAttribute('cy', ((R(i + 60) * SH + t * (55 + R(i) * 80)) % (SH + 20)) - 10); }); F.extra = hit(t, gA + 0.3, 0.4, 10); F.fin(t);
    };
  };

  // -------------------------------------------------------------- cxLock ---
  // An AI chip fires beams at a padlock. Key slots flip to red, cracks spread.
  S.cxLock = (st, p, ctx) => {
    const F = frame(st, p, ctx, { SH: 800, tone: 'purple' }), { w, W, SH } = F, lx = W - 270, ly = 360;
    const bits = [...Array(54)].map((_, i) => text(w, 30 + (i % 18) * 51, 0, R(i) > 0.5 ? '1' : '0', 34, X.purple, { opacity: 0.15 }));
    const beams = [...Array(4)].map(() => line(w, '', X.red, 8, { 'stroke-dasharray': '26 18' }));
    const [chip] = dev.chip(w, 1.35), lock = g(w, { filter: 'url(#cxsh)' }); line(lock, 'M-72 -40V-104A72 72 0 0 1 72 -104V-40', '#7b8596', 32); const bf = grad(F, '#ffcf55', '#f09a00'); rect(lock, -130, -50, 260, 210, 34, bf); circ(lock, 0, 36, 28, X.dark); path(lock, 'M-13 44H13L20 100H-20Z', X.dark);
    const cr = ['M-60 -50L-40 -8L-74 34L-46 82L-70 160', 'M70 -50L52 0L88 50L60 96', 'M-130 70L-88 60L-46 82'].map((d) => line(lock, d, '#7a3d00', 8, { pathLength: 1, 'stroke-dasharray': 1 }));
    const slots = [...Array(6)].map((_, i) => { const a = g(w), x = 74 + i * 131; return { a, b: rect(a, x, SH - 190, 118, 112, 20, '#fff', { filter: 'url(#cxsh)' }), t: text(a, x + 59, SH - 112, '#', 64, X.dark) }; });
    const A = p.crackAt || 2; [0, 1, 2, 3].forEach((i) => ctx.cue(i < 3 ? 'tick' : 'impact', A + i * 0.45, 0.6)); F.burst(lx, ly, A + 1.35, X.gold, 26);
    F.pill(228, 90, p.left || 'KI', 0.5, { tone: 'purple', size: 32 }); F.pill(lx, 90, p.lock || 'Verschlüsselung', 0.8, { tone: 'dark', size: 40 });
    if (p.seal) F.seal(p.seal.x || W / 2, p.seal.y || 520, p.seal.text, p.seal.at, p.seal);
    return (t) => {
      bits.forEach((e, i) => e.setAttribute('y', ((R(i + 60) * SH + t * (70 + R(i) * 120)) % (SH + 40))));
      at(chip, 250, 340 + Math.sin(t * 2) * 8, spr(t, 0.2)); const u = k(t, 0.9, 0.4); beams.forEach((e, i) => { op(e, u * (0.5 + 0.5 * Math.abs(Math.sin(t * 9 + i)))); e.setAttribute('d', `M365 ${300 + i * 28}L${365 + (lx - 145 - 365) * u} ${330 + i * 34 + Math.sin(t * 8 + i) * 14}`); e.setAttribute('stroke-dashoffset', -t * 260); });
      at(lock, lx + (t > 1.3 ? Math.sin(t * 48) * 3 : 0), ly, spr(t, 0.35), t > 1.3 ? Math.sin(t * 31) * 1.6 : 0); cr.forEach((e, i) => { const q = k(t, A + i * 0.45, 0.3); op(e, q ? 1 : 0); e.setAttribute('stroke-dashoffset', 1 - q); });
      slots.forEach((s, i) => { const open = t > A + i * 0.32; op(s.a, k(t, 0.5 + i * 0.07, 0.15)); s.t.textContent = open ? '4F9A2C'[i] : '0123456789ABCDEF'[Math.floor(R(Math.floor(t * 14) * 7 + i) * 16)]; s.t.setAttribute('fill', open ? '#fff' : X.dark); s.b.setAttribute('fill', open ? X.red : '#fff'); }); F.extra = hit(t, A + 1.35, 0.4, 11); F.fin(t);
    };
  };

  // ------------------------------------------------------------- cxLight ---
  // Traffic light that never makes it to green, checklist next to it.
  S.cxLight = (st, p, ctx) => {
    const F = frame(st, p, ctx, { SH: 760, tone: 'gold' }), { w, W } = F, ls = [X.red, X.gold, X.green], body = g(w, { filter: 'url(#cxsh)' }); rect(body, 135, 640, 30, 130, 0, '#7b8596'); rect(body, 40, 40, 220, 610, 50, '#262d39');
    const L = ls.map((c, i) => { const y = 145 + i * 200; circ(body, 150, y, 84, '#151a22'); const gl = circ(w, 150, y, 96, c, { filter: 'url(#cxgl)', opacity: 0 }), on = circ(w, 150, y, 78, c), hi = path(w, `M104 ${y - 26}Q124 ${y - 62} 164 ${y - 62}`, 'none', { stroke: '#fff', 'stroke-width': 9, 'stroke-linecap': 'round', opacity: 0.5 }); return { gl, on, hi }; });
    const rows = p.items.map((q, i) => { const a = g(w), y = 60 + i * 188, c = q.ask ? X.gold : q.ok ? X.green : X.red; rect(a, 0, y, W - 330, 160, 28, '#fff', { filter: 'url(#cxsh)' }); circ(a, 74, y + 80, 44, c); if (q.ask) text(a, 74, y + 101, '?', 62, '#fff'); else line(a, q.ok ? `M52 ${y + 82}L68 ${y + 99}L97 ${y + 63}` : `M57 ${y + 63}L91 ${y + 97}M91 ${y + 63}L57 ${y + 97}`, '#fff', 13); text(a, 140, y + 72, q.text, 38, X.dark, { 'text-anchor': 'start' }); text(a, 140, y + 118, q.sub, 29, c, { 'text-anchor': 'start' }); ctx.cue(q.ok ? 'success' : 'downer', q.at, 0.5); return a; });
    ctx.cue('click', p.yellowAt, 0.8); F.pill(300 + (W - 330) / 2, 672, p.note, p.noteAt, { tone: 'gold', size: 44 });
    return (t) => { const y = t > p.yellowAt; [!y, y, false].forEach((v, i) => { const f = v ? 0.88 + 0.12 * Math.sin(t * 8) : 0.13; op(L[i].on, f); op(L[i].gl, v ? 0.5 : 0); op(L[i].hi, v ? 0.6 : 0.1); }); rows.forEach((e, i) => { const q = spr(t, p.items[i].at, 0.7); op(e, k(t, p.items[i].at, 0.12)); e.setAttribute('transform', `translate(${300 + 420 * (1 - q)} 0)`); }); F.fin(t); };
  };
})();
