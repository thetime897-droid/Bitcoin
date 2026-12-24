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

  // ---- frame: header, word-by-word headline, big stage with camera ----
  const frame = (st, p, ctx, o = {}) => {
    const W = 924, SH = p.stageH || o.SH || 760, col = X[p.tone || o.tone || 'red'];
    const card = T.card(st, { pad: 30 });
    const head = C.h('div', { class: 'ctr', style: { justifyContent: 'space-between', gap: '16px', padding: '4px 6px 0' } }, card);
    const tag = C.h('div', { style: { display: 'inline-flex', alignItems: 'center', gap: '12px', padding: '9px 20px', borderRadius: '12px', background: col, color: '#fff', fontSize: '28px', fontWeight: 900, letterSpacing: '2px' } }, head);
    const dot = C.h('span', { style: { width: '14px', height: '14px', borderRadius: '50%', background: '#fff' } }, tag);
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
    const stage = C.h('div', { style: { position: 'relative', height: SH + 'px', borderRadius: '30px', overflow: 'hidden', background: 'linear-gradient(180deg,#ffffff 0%,#f3f5f9 62%,#e6eaf1 100%)', boxShadow: 'inset 0 0 0 2px #e9ecf1' } }, card);
    stage.dataset.own = 1;
    const svg = C.s('svg', { viewBox: `0 0 ${W} ${SH}`, width: W, height: SH, style: 'position:absolute;left:0;top:0' }, stage);
    const defs = C.s('defs', {}, svg);
    defs.innerHTML = '<filter id="cxsh" x="-40%" y="-40%" width="180%" height="190%"><feDropShadow dx="0" dy="12" stdDeviation="12" flood-color="#101828" flood-opacity=".18"/></filter><filter id="cxgl" x="-80%" y="-80%" width="260%" height="260%"><feGaussianBlur stdDeviation="22"/></filter>';
    const F = { card, stage, svg, defs, W, SH, col, ctx, shake: 0, zoom: o.zoom ?? 0.05, fx: W / 2, fy: SH / 2, list: [] };
    const back = g(svg), world = (F.w = g(svg)); F.top = g(svg);
    const glow = circ(back, W / 2, SH * 0.45, 260, col, { filter: 'url(#cxgl)', opacity: 0.1 });
    // slow light rays and floating dust give the white room some depth
    const rays = g(back); for (let i = 0; i < 9; i++) path(rays, `M0 0L${Math.cos(i / 9 * TAU) * 1000} ${Math.sin(i / 9 * TAU) * 1000}L${Math.cos((i + 0.42) / 9 * TAU) * 1000} ${Math.sin((i + 0.42) / 9 * TAU) * 1000}Z`, col, { opacity: 0.035 });
    const dust = [...Array(16)].map((_, i) => circ(back, 0, 0, 3 + R(i) * 5, i % 3 ? col : X.dark, { opacity: 0.13 }));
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
    F.burst = (x, y, a, c = col, n = 22, parent = F.top) => {
      const els = [...Array(n)].map((_, i) => i % 2 ? circ(parent, 0, 0, 5 + R(i + 3) * 6, i % 3 ? c : X.dark) : rect(parent, -9, -4, 18, 8, 3, i % 4 ? c : X.gold));
      els.forEach((e) => op(e, 0));
      F.list.push((t) => els.forEach((e, i) => { const u = t - a; if (u < 0 || u > 1) return op(e, 0); const an = (i / n) * TAU + R(i) * 0.6, v = 260 + R(i + 9) * 330; op(e, 1 - u); at(e, x + Math.cos(an) * v * u, y + Math.sin(an) * v * u + 520 * u * u, 1 - u * 0.5, u * 500); }));
    };
    F.flag = (code, x, y, w, h, a = 0.2) => {
      const N = 24, pole = C.h('div', { style: { position: 'absolute', left: x - 9 + 'px', top: y - 14 + 'px', width: '9px', height: h * 1.75 + 'px', borderRadius: '5px', background: 'linear-gradient(90deg,#c3c8d1,#868d99)', zIndex: 3 } }, stage);
      const src = 'data:image/svg+xml,' + encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 60 40" width="${w}" height="${h}" preserveAspectRatio="none">${FLAG[code]}</svg>`);
      const sw = w / N, strips = [...Array(N)].map((_, i) => C.h('div', { style: { position: 'absolute', left: x + i * sw + 'px', top: y + 'px', width: sw + 0.8 + 'px', height: h + 'px', backgroundImage: `url("${src}")`, backgroundSize: `${w}px ${h}px`, backgroundPosition: `${-i * sw}px 0`, zIndex: 3 } }, stage));
      F.list.push((t) => { const o3 = k(t, a, 0.25); pole.style.opacity = o3; strips.forEach((e, i) => { const u = i / N, ph = t * 6 - u * 7; e.style.opacity = o3; e.style.transform = `translateY(${Math.sin(ph) * 9 * u}px)`; e.style.filter = `brightness(${1 + Math.cos(ph) * 0.13 * u})`; }); });
    };
    F.fin = (t) => {
      F.shake = 0; F.list.forEach((f) => f(t));
      T.enter(card, t);
      words.forEach((e, i) => { const a = 0.05 + i * 0.085, q = k(t, a, 0.26, 'out'); e.style.opacity = k(t, a, 0.08); e.style.transform = `translateY(${(1 - q) * 26}px) scale(${0.6 + 0.4 * q})`; e.style.filter = q < 1 ? `blur(${(1 - q) * 7}px)` : 'none'; });
      const z = 1 + F.zoom * k(t, 0, 8, 'inOut') + (F.punch || 0);
      world.setAttribute('transform', `translate(${F.fx + (F.shakeX || 0)} ${F.fy}) scale(${z}) translate(${-F.fx} ${-F.fy})`);
      rays.setAttribute('transform', `translate(${W / 2} ${SH * 0.45}) rotate(${t * 5})`);
      op(glow, 0.1 + 0.04 * Math.sin(t * 3));
      dust.forEach((e, i) => { e.setAttribute('cx', (R(i + 20) * W + Math.sin(t * 0.5 + i) * 26)); e.setAttribute('cy', SH - ((R(i + 40) * SH + t * (16 + R(i) * 26)) % SH)); });
      const ph = (t * 1.8) % 1; dot.style.boxShadow = `0 0 0 ${ph * 12}px rgba(255,255,255,${0.6 * (1 - ph)})`;
      card.style.translate = `${F.shake + (F.extra || 0)}px 0`;
    };
    return F;
  };
  const star = (cx, cy, r, rot = 0) => `<polygon fill="#ffde00" points="${[...Array(10)].map((_, i) => { const a = (i * 36 - 90 + rot) * Math.PI / 180, q = i % 2 ? r * 0.38 : r; return (cx + Math.cos(a) * q).toFixed(2) + ',' + (cy + Math.sin(a) * q).toFixed(2); }).join(' ')}"/>`;
  const FLAG = {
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
    const bub = [...Array(7)].map((_, i) => { const l = i % 2, e = g(F.top); rect(e, -72, -34, 144, 62, 26, '#fff', { filter: 'url(#cxsh)' }); path(e, 'M-34 20L-46 46L-10 26Z', '#fff'); text(e, 0, 9, (l ? B : A).short || (l ? B : A).text, 32, X[(l ? B : A).tone]); ctx.cue('pop', 1.5 + i * 0.42, 0.35); return e; });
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
    const pan = [-1, 1].map((s) => { const a = g(w); line(a, 'M0 0L-118 210M0 0L118 210', '#8b95a5', 6); path(a, 'M-150 208H150Q132 262 0 262Q-132 262 -150 208Z', s < 0 ? X.blue : X.red, { filter: 'url(#cxsh)' }); const o = g(a); (s < 0 ? dev.chip(o, 1) : dev.ore(o, 1.2)); text(a, 0, 312, s < 0 ? (p.left || 'KI-CHIPS') : (p.rightText || 'SELTENE ERDEN'), 34, s < 0 ? X.blue : X.red); return { a, o }; });
    F.flag('US', 66, 34, 150, 100, 0.1); F.flag('CN', W - 206, 34, 150, 100, 0.2);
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
})();
