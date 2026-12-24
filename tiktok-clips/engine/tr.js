// Broker-app look ("theme": "tr"): white rounded cards at the top of the
// frame, heavy black type with green accents, app-style charts and lists.
// Built to sit over a phone screen recording (render with --alpha).
(function () {
  const C = window.Clip, S = C.scenes;
  const G = '#0d7d4d', GL = '#18a565', CHK = '#2fbf68', RD = '#e5392f', INK = '#111317', GR = '#8b9099';
  const T = (C.tr = {});

  // Tone colours: green (default), red, gold - gold gets a darker ink for
  // contrast on white and a warm tint for tiles.
  const GD = '#b8860b', GDL = '#fbf1d6';
  T.tone = (t) => (t === 'red' ? RD : t === 'gold' ? GD : G);
  T.tint = (t) => (t === 'red' ? '#fde6e3' : t === 'gold' ? GDL : '#ddf4e8');
  T.rich = (text, col = GL) => String(text || '').replace(/\*([^*]+)\*/g, `<span style="color:${col}">$1</span>`).replace(/\n/g, '<br>');

  // White card pinned to the top; enters with a short drop and settles.
  T.card = (st, { y = 120, w = 984, pad = 46, minH = 0 } = {}) =>
    C.h('div', { class: 'trcard', style: { left: (1080 - w) / 2 + 'px', top: y + 'px', width: w + 'px', padding: pad + 'px', minHeight: minH + 'px' } }, st);
  // Card drops in with a little overshoot, then its rows rise in one after
  // another (70 ms apart) - the layered build editors do by hand in CapCut.
  T.enter = (card, t, at = 0.05) => {
    // In key/TikTok exports the card must stay inside its final bounds (no
    // drop from above), so the crop has no black band: scale + fade only.
    const flat = document.body.classList.contains('key');
    const k = C.k(t, at, 0.55, 'expo');
    card.style.opacity = C.k(t, at, 0.22);
    card.style.transform = `translateY(${flat ? 0 : (1 - k) * -34}px) scale(${0.93 + 0.07 * k})`;
    if (!card._kids) card._kids = [...card.children].filter((c) => !c.dataset.own);
    card._kids.forEach((el, i) => {
      const kc = C.k(t, at + 0.12 + i * 0.08, 0.55, 'expo');
      el.style.opacity = C.k(t, at + 0.12 + i * 0.08, 0.3);
      el.style.translate = `0 ${(1 - kc) * 22}px`;
    });
  };
  // Sound design for a count-up: soft ticks that speed up while the digits
  // roll, then one accent on landing - cash for money, a pop otherwise.
  T.countSfx = (ctx, value, at, dur) => {
    const n = Math.max(3, Math.min(6, Math.round(dur * 5)));
    for (let i = 0; i < n; i++) ctx.cue('tick', at + dur * Math.pow(i / n, 1.6), 0.38);
    ctx.cue(/[€$¥£]|mrd|mio|euro|dollar|yuan/i.test(String(value)) ? 'cash' : 'pop', at + dur, 0.6);
  };
  T.pillSfx = (ctx, n, at, step) => { if (n) ctx.cue('whoosh', at - 0.08, 0.3); for (let i = 0; i < n; i++) ctx.cue('tick', at + i * step + 0.05, 0.55); };
  // Small row above the headline: brand mark (or a ticker tile) + context.
  T.header = (card, brand = 'Trade Republic', context = '') => {
    const h = C.h('div', { class: 'ctr', style: { justifyContent: 'flex-start', gap: '12px', fontSize: '28px', fontWeight: 800, color: INK, marginBottom: '14px' } }, card);
    if (typeof brand === 'object' || (brand && C.BRANDS[String(brand).toUpperCase()])) {
      C.chip(brand, 40, h);
      h.insertAdjacentHTML('beforeend', `<span>${C.brand(brand).name}</span>`);
    } else if (brand) {
      h.insertAdjacentHTML('beforeend', `<svg width="40" height="30" viewBox="0 0 40 30"><path d="M2 7 C10 1 18 13 27 7 C31 4 35 4 38 6 L38 25 C35 23 31 23 27 26 C18 32 10 20 2 26 Z" fill="${INK}"/></svg><span>${brand}</span>`);
    }
    if (context) h.insertAdjacentHTML('beforeend', `<span style="color:${GR};font-weight:600">· ${context}</span>`);
    return h;
  };
  T.pills = (parent, items, dark = true) => {
    const row = C.h('div', { class: 'ctr', style: { justifyContent: 'flex-start', gap: '12px', flexWrap: 'wrap', marginTop: '22px' } }, parent);
    return (items || []).map((p) => C.h('div', { style: { padding: '10px 22px', borderRadius: '30px', background: dark ? INK : '#eef0f2', color: dark ? '#fff' : INK, fontSize: '26px', fontWeight: 800 } }, row, p));
  };
  // Rotated outline sticker ("Pro & Contra", "NEU bei TR").
  T.sticker = (st, sp, ctx) => {
    if (!sp) return () => {};
    const col = C.color(sp.color || RD);
    const el = C.place(C.h('div', { style: { padding: '10px 24px', borderRadius: '16px', border: `4px solid ${col}`, background: '#fff', color: col, fontSize: (sp.size || 38) + 'px', fontWeight: 900, whiteSpace: 'nowrap', boxShadow: '0 8px 20px rgba(0,0,0,.18)' } }, st, (sp.icon ? sp.icon + ' ' : '') + sp.text), sp.x ?? 760, sp.y ?? 560);
    ctx.cue('pop', (sp.at ?? 1.5) + 0.05, 0.7);
    return (t) => {
      const k = C.k(t, sp.at ?? 1.5, 0.35, 'back');
      C.tf(el, { s: Math.max(0, k) * (1 + Math.sin(t * 2.4) * 0.012), r: (sp.rotate ?? -6) + Math.sin(t * 1.7) * 0.6, o: C.k(t, sp.at ?? 1.5, 0.12) });
    };
  };
  const big = (parent, text, col, size = 150) => C.h('div', { style: { fontSize: size + 'px', fontWeight: 900, color: col, lineHeight: 1, letterSpacing: '-5px', whiteSpace: 'nowrap' } }, parent, text);
  const countable = (s) => /\d/.test(String(s));

  // ---------------------------------------------------------- trHeadline ---
  S.trHeadline = (st, p, ctx) => {
    const card = T.card(st, p.card);
    if (p.brand !== false) T.header(card, p.brand ?? 'Trade Republic', p.context);
    const hl = C.h('div', { style: { fontSize: (p.size || 56) + 'px', fontWeight: 900, color: INK, lineHeight: 1.12, letterSpacing: '-1px' } }, card);
    hl.innerHTML = T.rich(p.text, p.accent ? C.color(p.accent) : GL);
    let bigEl, bigAt = p.bigAt ?? 0.4;
    if (p.big) {
      const row = C.h('div', { class: 'ctr', style: { justifyContent: 'flex-start', gap: '22px', marginTop: '18px' } }, card);
      bigEl = big(row, p.big, C.color(p.bigColor || G));
      if (p.bigSide) C.h('div', { style: { fontSize: '30px', fontWeight: 800, color: INK, lineHeight: 1.15 } }, row, String(p.bigSide).replace(/\n/g, '<br>'));
    }
    const pills = p.pills ? T.pills(card, p.pills, p.pillsDark !== false) : [];
    const stick = T.sticker(st, p.sticker, ctx);
    ctx.cue('whoosh', 0, 0.8);
    if (bigEl && countable(p.big) && (p.countDur ?? 0.8) > 0.05) T.countSfx(ctx, p.big, bigAt, p.countDur ?? 0.8);
    T.pillSfx(ctx, pills.length, p.pillsAt ?? 0.9, 0.15);
    return (t) => {
      T.enter(card, t);
      if (bigEl && countable(p.big)) bigEl.textContent = C.count(p.big, C.k(t, bigAt, p.countDur ?? 0.8, 'out'));
      pills.forEach((el, i) => (el.style.transform = `scale(${Math.max(0, C.k(t, (p.pillsAt ?? 0.9) + i * 0.15, 0.32, 'back'))})`));
      stick(t);
    };
  };

  // -------------------------------------------------------------- trStat ---
  S.trStat = (st, p, ctx) => {
    const red = p.tone === 'red';
    const col = T.tone(p.tone);
    const card = T.card(st, p.card);
    if (p.brand) T.header(card, p.brand, p.context);
    if (p.label) C.h('div', { style: { fontSize: '30px', fontWeight: 800, color: INK, marginBottom: '20px' } }, card, p.label);
    const row = C.h('div', { class: 'ctr', style: { justifyContent: 'flex-start', gap: '28px' } }, card);
    const tile = C.h('div', { class: 'ctr', style: { width: '128px', height: '128px', borderRadius: '30px', background: T.tint(p.tone), flex: 'none' } }, row);
    C.h('div', { class: 'ctr', style: { width: '64px', height: '64px', borderRadius: '50%', background: col, color: '#fff', fontSize: p.icon && p.icon.length > 1 ? '30px' : '38px', fontWeight: 900 } }, tile, p.icon || '%');
    const num = big(row, p.value || '', col, p.size || 170);
    if (p.sub) C.h('div', { style: { fontSize: '32px', fontWeight: 700, color: '#4b5058', marginTop: '22px' } }, card, T.rich(p.sub, p.subAccent ? C.color(p.subAccent) : col));
    const pills = p.pills ? T.pills(card, p.pills) : [];
    const stick = T.sticker(st, p.sticker, ctx);
    const at = p.at ?? 0.35;
    if (p.tone === 'gold') ctx.cue('shine', at + (p.countDur ?? 0.9) - 0.1, 0.45);
    ctx.cue('whoosh', 0, 0.8);
    if (countable(p.value) && p.countUp !== false) T.countSfx(ctx, p.cashAt != null ? '' : p.value, at, p.countDur ?? 0.9);
    else ctx.cue('pop', at, 0.6);
    if (p.cashAt != null) ctx.cue('cash', p.cashAt, 0.6);
    T.pillSfx(ctx, pills.length, p.pillsAt ?? 1.2, 0.18);
    return (t) => {
      T.enter(card, t);
      tile.style.transform = `scale(${Math.max(0, C.k(t, 0.15, 0.4, 'back'))}) rotate(${(1 - C.k(t, 0.15, 0.4)) * -20}deg)`;
      num.textContent = countable(p.value) && p.countUp !== false ? C.count(p.value, C.k(t, at, p.countDur ?? 0.9, 'out')) : p.value;
      pills.forEach((el, i) => (el.style.transform = `scale(${Math.max(0, C.k(t, (p.pillsAt ?? 1.2) + i * 0.18, 0.32, 'back'))})`));
      stick(t);
    };
  };

  // ------------------------------------------------------------ trNumber ---
  // "Nummer 2 von 3" with a progress ring around the numeral.
  S.trNumber = (st, p, ctx) => {
    const n = p.n || 1, of = p.of || 3;
    const card = T.card(st, { pad: 40, ...p.card });
    const row = C.h('div', { class: 'ctr', style: { justifyContent: 'flex-start', gap: '34px' } }, card);
    const sv = C.svg(row, 170, 170); sv.style.position = 'static';
    C.s('circle', { cx: 85, cy: 85, r: 70, fill: 'none', stroke: '#e6e8eb', 'stroke-width': 12 }, sv);
    const arc = C.s('circle', { cx: 85, cy: 85, r: 70, fill: 'none', stroke: GL, 'stroke-width': 12, 'stroke-linecap': 'round', pathLength: 100, transform: 'rotate(-90 85 85)' }, sv);
    const num = C.s('text', { x: 85, y: 112, 'text-anchor': 'middle', 'font-size': 84, 'font-weight': 900, fill: G, 'font-family': 'Inter, sans-serif' }, sv);
    num.textContent = n;
    ctx.cue('pop', 0.2, 0.6);
    for (let i = 0; i < 4; i++) ctx.cue('tick', 0.3 + i * 0.16, 0.4);
    const txt = C.h('div', {}, row);
    C.h('div', { style: { fontSize: '30px', fontWeight: 700, color: GR } }, txt, `Nummer ${n} von ${of}`);
    const ttl = C.h('div', { style: { fontSize: '60px', fontWeight: 900, color: INK, lineHeight: 1.05, letterSpacing: '-1px' } }, txt);
    ttl.innerHTML = T.rich(p.title);
    ctx.cue('whoosh', 0);
    return (t) => {
      T.enter(card, t);
      arc.setAttribute('stroke-dasharray', `${C.k(t, 0.25, 0.8, 'out') * (n / of) * 100} 100`);
      num.setAttribute('transform', `translate(85 85) scale(${Math.max(0, C.k(t, 0.2, 0.4, 'back'))}) translate(-85 -85)`);
    };
  };

  // -------------------------------------------------------------- trList ---
  // "So geht's" rows; each gets a green check (or red cross) on its beat.
  S.trList = (st, p, ctx) => {
    const card = T.card(st, p.card);
    if (p.brand) T.header(card, p.brand, p.context);
    if (p.title) C.h('div', { style: { fontSize: '50px', fontWeight: 900, color: INK, marginBottom: '22px' } }, card, T.rich(p.title, p.accent ? C.color(p.accent) : GL));
    const rows = (p.items || []).map((it, i) => {
      const r = C.h('div', { class: 'ctr', style: { justifyContent: 'flex-start', gap: '20px', padding: '20px 24px', borderRadius: '20px', background: '#f2f3f5', marginTop: i ? '14px' : 0 } }, card);
      C.h('div', { class: 'ctr', style: { width: '44px', height: '44px', borderRadius: '50%', background: INK, color: '#fff', fontSize: '24px', fontWeight: 900, flex: 'none' } }, r, String(i + 1));
      const tx = C.h('div', { style: { flex: 1 } }, r);
      C.h('div', { style: { fontSize: '34px', fontWeight: 800, color: INK } }, tx, T.rich(it.text, it.ok === false ? RD : p.accent ? C.color(p.accent) : GL));
      if (it.sub) C.h('div', { style: { fontSize: '24px', fontWeight: 600, color: GR, marginTop: '4px' } }, tx, it.sub);
      if (it.value) C.h('div', { style: { fontSize: '34px', fontWeight: 900, color: it.ok === false ? RD : G } }, r, it.value);
      const mark = it.brand ? C.chip(it.brand, 50, r) : C.h('div', { class: 'ctr', style: { width: '50px', height: '50px', borderRadius: '50%', background: it.mark ? C.color(it.markColor || INK) : it.ok === false ? RD : CHK, color: '#fff', fontSize: '28px', fontWeight: 900, flex: 'none' } }, r, it.mark || (it.ok === false ? '✕' : '✓'));
      if (it.brand) mark.style.flex = 'none';
      const at = it.at ?? 0.6 + i * 0.6;
      r.dataset.own = 1;
      ctx.cue('whoosh', at - 0.38, 0.32); ctx.cue('tick', at - 0.3, 0.5);
      ctx.cue(it.ok === false ? 'error' : 'pop', at + 0.02, it.ok === false ? 0.35 : 0.55);
      return { r, mark, at, i };
    });
    ctx.cue('whoosh', 0);
    return (t) => {
      T.enter(card, t);
      rows.forEach((rw) => {
        const k = C.k(t, rw.at - 0.35, 0.35, 'out');
        rw.r.style.opacity = 0.35 + 0.65 * k;
        rw.r.style.transform = `translateX(${(1 - k) * 20}px)`;
        rw.mark.style.transform = `scale(${Math.max(0, C.k(t, rw.at, 0.35, 'back'))})`;
        rw.r.style.boxShadow = t > rw.at && t < rw.at + 0.5 ? `0 0 0 3px ${CHK}55` : '';
      });
    };
  };

  // -------------------------------------------------------------- trWarn ---
  S.trWarn = (st, p, ctx) => {
    const card = T.card(st, p.card);
    if (p.brand) T.header(card, p.brand, p.context);
    const tag = C.h('div', { style: { display: 'inline-flex', alignItems: 'center', gap: '10px', padding: '8px 18px', borderRadius: '12px', background: '#fde6e3', color: RD, fontSize: '26px', fontWeight: 800, marginBottom: '22px' } }, card);
    const dot = p.live ? C.h('span', { style: { width: '14px', height: '14px', borderRadius: '50%', background: RD } }, tag) : null;
    tag.insertAdjacentHTML('beforeend', `<span>${p.tag || 'Achtung'}</span>`);
    const row = C.h('div', { class: 'ctr', style: { justifyContent: 'flex-start', gap: '28px' } }, card);
    const tile = C.h('div', { class: 'ctr', style: { width: '120px', height: '120px', borderRadius: '30px', background: '#fde6e3', flex: 'none' } }, row);
    tile.innerHTML = `<svg width="64" height="58" viewBox="0 0 64 58"><path d="M32 3 L61 54 H3 Z" fill="${RD}" stroke="${RD}" stroke-width="5" stroke-linejoin="round"/><rect x="29" y="20" width="6" height="18" rx="3" fill="#fff"/><circle cx="32" cy="45" r="3.6" fill="#fff"/></svg>`;
    const tx = C.h('div', { style: { fontSize: (p.size || 54) + 'px', fontWeight: 900, color: INK, lineHeight: 1.08, letterSpacing: '-1px' } }, row);
    tx.innerHTML = T.rich(p.text, RD);
    if (p.sub) C.h('div', { style: { fontSize: '30px', fontWeight: 700, color: '#4b5058', marginTop: '22px', lineHeight: 1.3 } }, card, T.rich(p.sub, RD));
    const pills = p.pills ? T.pills(card, p.pills) : [];
    const stick = T.sticker(st, p.sticker, ctx);
    ctx.cue('whoosh', 0, 0.8); ctx.cue('downer', 0.25, 0.3);
    T.pillSfx(ctx, pills.length, p.pillsAt ?? 1.2, 0.18);
    return (t) => {
      T.enter(card, t);
      const kt = C.k(t, 0.2, 0.4, 'back');
      tile.style.transform = `scale(${Math.max(0, kt)}) rotate(${t > 0.6 && t < 1.1 ? Math.sin(t * 40) * 6 * (1.1 - t) * 2 : 0}deg)`;
      tag.style.transform = `scale(${Math.max(0, C.k(t, 0.1, 0.3, 'back'))})`;
      if (dot) { const ph = (t * 1.4) % 1; dot.style.boxShadow = `0 0 0 ${ph * 12}px rgba(229,57,47,${0.45 * (1 - ph)})`; dot.style.opacity = 0.6 + 0.4 * Math.abs(Math.sin(t * 3)); }
      stick(t);
      pills.forEach((el, i) => (el.style.transform = `scale(${Math.max(0, C.k(t, (p.pillsAt ?? 1.2) + i * 0.18, 0.32, 'back'))})`));
    };
  };

  // ------------------------------------------------------------- trChart ---
  // App-style instrument card: name, price, change, range tabs and a line
  // that draws in with a dotted start-price baseline.
  S.trChart = (st, p, ctx) => {
    const up = !(String(p.change || '').trim().startsWith('-') || String(p.change || '').trim().startsWith('−') || String(p.change || '').includes('▼'));
    const col = p.color ? C.color(p.color) : up ? CHK : RD;
    const card = T.card(st, { pad: 40, ...p.card });
    if (p.brand) T.header(card, p.brand, p.context);
    const head = C.h('div', { class: 'ctr', style: { justifyContent: 'flex-start', gap: '18px' } }, card);
    if (p.ticker) C.chip(p.ticker, 64, head);
    const hn = C.h('div', {}, head);
    C.h('div', { style: { fontSize: '26px', fontWeight: 700, color: GR } }, hn, p.name || '');
    const pr = C.h('div', { class: 'ctr', style: { justifyContent: 'flex-start', gap: '16px' } }, hn);
    const price = C.h('div', { style: { fontSize: '62px', fontWeight: 900, color: INK, letterSpacing: '-1px' } }, pr, p.price || '');
    const chg = C.h('div', { style: { fontSize: '30px', fontWeight: 800, color: up ? CHK : RD } }, pr, (up ? '▲ ' : '▼ ') + String(p.change || '').replace(/^[-−+▲▼\s]+/, ''));
    const W = 904, H = p.height || 400, X0 = 6, X1 = W - 6, Y0 = 30, Y1 = H - 20;
    const sv = C.svg(card, W, H); Object.assign(sv.style, { position: 'relative', display: 'block', marginTop: '18px' });
    const data = Array.isArray(p.data) ? p.data : C.walk(p.data || { from: 100, to: 94, points: 70, vol: 0.01, seed: 2 });
    let lo = Math.min(...data), hi = Math.max(...data);
    if (p.threshold) hi = Math.max(hi, p.threshold.value * 1.06);
    const pad = (hi - lo) * 0.1; lo -= pad; hi += pad;
    const xAt = (i) => X0 + ((X1 - X0) * i) / (data.length - 1), yAt = (v) => Y1 - ((v - lo) / (hi - lo)) * (Y1 - Y0);
    C.s('line', { x1: X0, x2: X1, y1: yAt(data[0]), y2: yAt(data[0]), stroke: '#c5c9cf', 'stroke-width': 3, 'stroke-dasharray': '2 9', 'stroke-linecap': 'round' }, sv);
    let thr, thrLab;
    if (p.threshold) {
      const ty = yAt(p.threshold.value);
      thr = C.s('line', { x1: X0, x2: X1, y1: ty, y2: ty, stroke: RD, 'stroke-width': 4, 'stroke-dasharray': '14 10' }, sv);
      thrLab = C.h('div', { style: { position: 'absolute', left: '40px', top: 40 + 64 + 18 + ty - 20 + 'px', padding: '6px 14px', borderRadius: '10px', background: RD, color: '#fff', fontSize: '24px', fontWeight: 800 } }, card, p.threshold.label || '');
    }
    const gid = 'trg' + Math.round(C.rand(data.length) * 1e6);
    const lg = C.s('linearGradient', { id: gid, x1: 0, y1: 0, x2: 0, y2: 1 }, C.s('defs', {}, sv));
    C.s('stop', { offset: 0, 'stop-color': col, 'stop-opacity': 0.16 }, lg);
    C.s('stop', { offset: 1, 'stop-color': col, 'stop-opacity': 0 }, lg);
    const area = C.s('path', { fill: `url(#${gid})` }, sv);
    const line = C.s('path', { fill: 'none', stroke: col, 'stroke-width': 4.5, 'stroke-linejoin': 'round' }, sv);
    const ring = C.s('circle', { r: 8, fill: 'none', stroke: col, 'stroke-width': 3 }, sv);
    const dot = C.s('circle', { r: 8, fill: col }, sv);
    const tabs = C.h('div', { class: 'ctr', style: { justifyContent: 'space-around', marginTop: '18px', fontSize: '26px', fontWeight: 800, color: GR } }, card);
    (p.ranges || ['1T', '1W', '1M', '1J', 'Max']).forEach((r) => C.h('div', { style: { padding: '6px 18px', borderRadius: '12px', ...(r === (p.range || '1M') ? { color: col, background: up ? '#e3f6ec' : '#fde6e3' } : {}) } }, tabs, r));
    const stick = T.sticker(st, p.sticker, ctx);
    const drawAt = p.drawAt ?? 0.3, drawDur = p.drawDur ?? 1.4;
    ctx.cue('whoosh', 0, 0.8); ctx.cue('whoosh', drawAt + 0.1, 0.45); ctx.cue('pop', drawAt + drawDur, 0.5);
    if (p.threshold) ctx.cue('whoosh-down', p.threshold.at ?? drawAt + drawDur + 0.3, 0.5);
    return (t) => {
      T.enter(card, t);
      const f = C.k(t, drawAt, drawDur, 'inOut') * (data.length - 1);
      const n = Math.floor(f), r = f - n;
      const pts = [];
      for (let i = 0; i <= n; i++) pts.push([xAt(i), yAt(data[i])]);
      if (n < data.length - 1) pts.push([xAt(n + r), yAt(C.lerp(data[n], data[n + 1], r))]);
      const d = pts.map((q, i) => (i ? 'L' : 'M') + q[0].toFixed(1) + ',' + q[1].toFixed(1)).join('');
      line.setAttribute('d', d); area.setAttribute('d', d + `L${pts[pts.length - 1][0]},${Y1}L${X0},${Y1}Z`);
      const [hx, hy] = pts[pts.length - 1];
      [dot, ring].forEach((c) => { c.setAttribute('cx', hx); c.setAttribute('cy', hy); });
      const ph = (t * 1.1) % 1;
      ring.setAttribute('r', 8 + ph * 20); ring.style.opacity = (1 - ph) * C.k(t, drawAt + drawDur, 0.2);
      if (p.countPrice !== false && countable(p.price)) price.textContent = C.count(p.price, C.k(t, drawAt, drawDur, 'inOut'), p.priceFrom ?? parseFloat(String(p.price).replace(',', '.')) * 0.95);
      chg.style.opacity = C.k(t, drawAt + drawDur - 0.2, 0.3);
      if (thr) { const kt = C.k(t, p.threshold.at ?? drawAt + drawDur + 0.3, 0.5, 'inOut'); thr.setAttribute('x2', C.lerp(X0, X1, kt)); thr.style.opacity = kt > 0 ? 1 : 0; thrLab.style.transform = `scale(${Math.max(0, C.k(t, (p.threshold.at ?? drawAt + drawDur + 0.3) + 0.3, 0.3, 'back'))})`; }
      stick(t);
    };
  };
  // -------------------------------------------------------------- trBars ---
  // Holdings / ranking: logo tile, name, bar that grows to its share.
  S.trBars = (st, p, ctx) => {
    const card = T.card(st, p.card);
    if (p.brand) T.header(card, p.brand, p.context);
    if (p.title) C.h('div', { style: { fontSize: '50px', fontWeight: 900, color: INK, marginBottom: '24px' } }, card, T.rich(p.title, p.accent ? C.color(p.accent) : GL));
    const items = p.items || [];
    const mx = p.max || Math.max(...items.map((i) => i.value));
    const rows = items.map((it, i) => {
      const r = C.h('div', { class: 'ctr', style: { justifyContent: 'flex-start', gap: '18px', marginTop: i ? '20px' : 0 } }, card);
      if (it.icon) C.h('div', { class: 'ctr', style: { width: '64px', height: '64px', flex: '0 0 64px', borderRadius: '50%', background: (it.iconBg || '#eef0f3'), fontSize: '36px', justifyContent: 'center' } }, r, it.icon);
      else C.chip(it.brand || it.name, 64, r);
      const col = C.h('div', { style: { flex: 1 } }, r);
      const top = C.h('div', { class: 'ctr', style: { justifyContent: 'space-between', fontSize: '32px', fontWeight: 800, color: INK } }, col);
      C.h('span', {}, top, it.name);
      const val = C.h('span', { style: { color: it.color ? C.color(it.color) : G, fontWeight: 900 } }, top, '');
      const track = C.h('div', { style: { height: '18px', borderRadius: '9px', background: '#eef0f2', marginTop: '10px', overflow: 'hidden' } }, col);
      const bar = C.h('div', { style: { height: '100%', width: '0%', borderRadius: '9px', background: it.barColor ? C.color(it.barColor) : i === 0 ? GL : '#7fd3a6' } }, track);
      return { it, val, bar, at: it.at ?? 0.5 + i * 0.35 };
    });
    const note = p.note ? C.h('div', { style: { fontSize: '24px', fontWeight: 600, color: GR, marginTop: '22px' } }, card, p.note) : null;
    if (note) note.dataset.own = 1;
    rows.forEach((rw) => { ctx.cue('tick', rw.at, 0.5); ctx.cue('pop', rw.at + 0.75, 0.35); });
    ctx.cue('whoosh', 0);
    return (t) => {
      T.enter(card, t);
      rows.forEach((rw) => {
        const k = C.k(t, rw.at, 0.8, 'out');
        rw.bar.style.width = (rw.it.value / mx) * 100 * k + '%';
        rw.val.textContent = C.count(rw.it.label || String(rw.it.value), k);
      });
      if (note) note.style.opacity = C.k(t, (rows[rows.length - 1]?.at ?? 0) + 0.6, 0.3);
    };
  };
  // ------------------------------------------------------------ trVersus ---
  // "Google vs Amazon": two logo columns, a black VS badge drops between them.
  S.trVersus = (st, p, ctx) => {
    const card = T.card(st, p.card);
    if (p.title) C.h('div', { style: { fontSize: '52px', fontWeight: 900, color: INK, marginBottom: '26px', letterSpacing: '-1px' } }, card, T.rich(p.title, p.titleAccent ? C.color(p.titleAccent) : GL));
    const row = C.h('div', { class: 'ctr', style: { justifyContent: 'space-around', position: 'relative' } }, card);
    const sides = [p.left || {}, p.right || {}].map((sd, i) => {
      const col = C.h('div', { class: 'ctr', style: { flexDirection: 'column', gap: '12px', width: '360px', padding: '22px 0', borderRadius: '28px', background: '#f6f7f8' } }, row);
      if (sd.brands) { const lr = C.h('div', { class: 'ctr', style: { gap: '10px' } }, col); sd.brands.forEach((b) => C.chip(b, sd.chip || 92, lr)); }
      else if (sd.icon) C.h('div', { class: 'ctr', style: { width: '110px', height: '110px', borderRadius: '50%', background: '#fff', fontSize: '64px', justifyContent: 'center' } }, col, sd.icon);
      else C.chip(sd.brand || sd.name, 110, col);
      C.h('div', { style: { fontSize: (sd.nameSize || 46) + 'px', fontWeight: 900, color: INK, textAlign: 'center' } }, col, sd.name || C.brand(sd.brand).name);
      if (sd.sub) C.h('div', { style: { fontSize: '26px', fontWeight: 700, color: GR, textAlign: 'center' } }, col, sd.sub);
      if (sd.value) C.h('div', { style: { fontSize: '44px', fontWeight: 900, color: sd.tone === 'red' ? RD : G } }, col, sd.value);
      return { col, at: p.at?.[i] ?? 0.35 + i * 0.5 };
    });
    const vs = C.h('div', { class: 'ctr', style: { position: 'absolute', left: '50%', top: '50%', width: '110px', height: '110px', margin: '-55px 0 0 -55px', borderRadius: '50%', background: INK, color: '#fff', fontSize: '42px', fontWeight: 900, boxShadow: '0 0 0 10px #fff' } }, row, 'VS');
    const vsAt = p.vsAt ?? sides[1].at + 0.45;
    sides.forEach((sd) => { sd.col.dataset.k = 1; ctx.cue('whoosh', sd.at, 0.5); ctx.cue('pop', sd.at + 0.2, 0.45); });
    ctx.cue('whoosh', 0, 0.7); ctx.cue('impact', vsAt + 0.05, 0.3); ctx.cue('pop', vsAt + 0.05, 0.6);
    const stick = T.sticker(st, p.sticker, ctx);
    return (t) => {
      T.enter(card, t);
      sides.forEach((sd, i) => {
        const k = C.k(t, sd.at, 0.5, 'expo');
        sd.col.style.opacity = C.k(t, sd.at, 0.2);
        sd.col.style.transform = `translateX(${(1 - k) * (i ? 120 : -120)}px) translateY(${Math.sin(t * 1.6 + i * 2) * 3}px)`;
      });
      vs.style.transform = `scale(${Math.max(0, C.k(t, vsAt, 0.4, 'back')) * (1 + Math.sin(t * 3) * 0.02)}) rotate(${(1 - C.k(t, vsAt, 0.4)) * -90}deg)`;
      stick(t);
    };
  };

  // ------------------------------------------------------------ trMetric ---
  // Earnings-style card: title + logo top right, small grey label, big
  // figure, sub label; an optional second figure (delta) lands later.
  S.trMetric = (st, p, ctx) => {
    const card = T.card(st, { pad: 40, ...p.card });
    const tone = T.tone(p.tone);
    const top = C.h('div', { class: 'ctr', style: { justifyContent: 'space-between', alignItems: 'flex-start' } }, card);
    const tl = C.h('div', {}, top);
    C.h('div', { style: { fontSize: '40px', fontWeight: 900, color: INK } }, tl, T.rich(p.title, p.accent ? C.color(p.accent) : GL));
    if (p.label) C.h('div', { style: { fontSize: '28px', fontWeight: 700, color: GR, marginTop: '4px' } }, tl, p.label);
    const logos = C.h('div', { class: 'ctr', style: { gap: '10px' } }, top);
    (p.logos || (p.brand ? [p.brand] : [])).forEach((b) => C.chip(b, 70, logos));
    const num = big(card, p.value || '', tone, p.size || 120);
    num.style.margin = '10px 0 4px';
    if (p.sub) C.h('div', { style: { fontSize: '30px', fontWeight: 700, color: '#4b5058' } }, card, T.rich(p.sub, tone));
    let d2;
    if (p.second) {
      d2 = big(card, p.second.value, C.color(p.second.tone === 'red' ? RD : p.second.color || G), p.second.size || 96);
      d2.style.marginTop = '8px'; d2.dataset.own = 1;
      if ((p.second.size || 96) < 80) d2.style.letterSpacing = '-1px';
    }
    const pills = p.pills ? T.pills(card, p.pills) : [];
    const at = p.at ?? 0.4, d2At = p.second?.at ?? at + 1.6;
    ctx.cue('whoosh', 0, 0.8);
    if (p.value) T.countSfx(ctx, p.value, at, p.countDur ?? 0.9);
    if (d2) { ctx.cue('whoosh', d2At - 0.1, 0.4); T.countSfx(ctx, p.second.value, d2At, 0.6); }
    T.pillSfx(ctx, pills.length, p.pillsAt ?? at + 1.4, 0.18);
    const stick = T.sticker(st, p.sticker, ctx);
    return (t) => {
      T.enter(card, t);
      if (p.value) num.textContent = countable(p.value) && p.countUp !== false ? C.count(p.value, C.k(t, at, p.countDur ?? 0.9, 'out')) : p.value;
      num.style.opacity = C.k(t, at - 0.05, 0.15);
      if (d2) {
        const k = C.k(t, d2At, 0.4, 'back');
        d2.style.opacity = C.k(t, d2At, 0.12);
        d2.style.transform = `translateY(${(1 - Math.min(1, k)) * 30}px) scale(${0.8 + 0.2 * Math.max(0, k)})`;
        d2.style.transformOrigin = '0 50%';
        d2.textContent = C.count(p.second.value, C.k(t, d2At, 0.6, 'out'));
      }
      pills.forEach((el, i) => (el.style.transform = `scale(${Math.max(0, C.k(t, (p.pillsAt ?? at + 1.4) + i * 0.18, 0.32, 'back'))})`));
      stick(t);
    };
  };

  // --------------------------------------------------------------- trBuy ---
  // Portfolio card: logo tile, name, black date pill, big green amount,
  // one-line pitch and green tag pills ("Gekauft 30. Okt.").
  S.trBuy = (st, p, ctx) => {
    const card = T.card(st, { pad: 40, ...p.card });
    const head = C.h('div', { class: 'ctr', style: { justifyContent: 'flex-start', gap: '22px' } }, card);
    C.chip(p.brand, 96, head);
    const hn = C.h('div', {}, head);
    C.h('div', { style: { fontSize: '46px', fontWeight: 900, color: INK, lineHeight: 1 } }, hn, p.name || C.brand(p.brand).name);
    if (p.badge) C.h('div', { style: { display: 'inline-block', marginTop: '10px', padding: '6px 18px', borderRadius: '14px', background: INK, color: '#fff', fontSize: '24px', fontWeight: 800 } }, hn, p.badge);
    const num = big(card, p.value || '', T.tone(p.tone), p.size || 130);
    num.style.margin = '18px 0 6px';
    if (p.sub) C.h('div', { style: { fontSize: '32px', fontWeight: 800, color: INK } }, card, T.rich(p.sub));
    const row = C.h('div', { class: 'ctr', style: { justifyContent: 'flex-start', gap: '12px', marginTop: '20px' } }, card);
    const tags = (p.tags || []).map((tg, i) => C.h('div', { style: { padding: '8px 20px', borderRadius: '14px', background: i % 2 ? INK : '#ddf4e8', color: i % 2 ? '#fff' : G, fontSize: '26px', fontWeight: 800 } }, row, tg));
    const at = p.at ?? 0.4, tagsAt = p.tagsAt ?? at + 1.3;
    ctx.cue('whoosh', 0, 0.8);
    T.countSfx(ctx, p.value, at, p.countDur ?? 0.9);
    T.pillSfx(ctx, tags.length, tagsAt, 0.2);
    const stick = T.sticker(st, p.sticker, ctx);
    return (t) => {
      T.enter(card, t);
      num.textContent = countable(p.value) ? C.count(p.value, C.k(t, at, p.countDur ?? 0.9, 'out')) : p.value;
      tags.forEach((el, i) => (el.style.transform = `scale(${Math.max(0, C.k(t, tagsAt + i * 0.2, 0.32, 'back'))})`));
      stick(t);
    };
  };

  // -------------------------------------------------------------- trPoll ---
  // Comment-bait question with numbered red answers ticking in.
  S.trPoll = (st, p, ctx) => {
    const card = T.card(st, p.card);
    const q = C.h('div', { style: { fontSize: '54px', fontWeight: 900, color: INK, lineHeight: 1.1, letterSpacing: '-1px', marginBottom: '26px' } }, card);
    q.innerHTML = T.rich(p.question);
    const opts = (p.options || []).map((o, i) => {
      const r = C.h('div', { class: 'ctr', style: { justifyContent: 'flex-start', gap: '18px', marginTop: i ? '16px' : 0, fontSize: '36px', fontWeight: 800, color: INK } }, card);
      C.h('div', { class: 'ctr', style: { width: '48px', height: '48px', borderRadius: '50%', background: RD, color: '#fff', fontSize: '26px', fontWeight: 900, flex: 'none' } }, r, String(i + 1));
      r.insertAdjacentHTML('beforeend', `<span>${o}</span>`);
      r.dataset.own = 1;
      const at = (p.at ?? 0.7) + i * (p.step ?? 0.35);
      ctx.cue('tick', at, 0.6);
      return { r, at };
    });
    let note;
    if (p.note) { note = C.h('div', { style: { fontSize: '24px', fontWeight: 600, color: GR, marginTop: '24px' } }, card, p.note); note.dataset.own = 1; }
    ctx.cue('whoosh', 0, 0.8);
    return (t) => {
      T.enter(card, t);
      opts.forEach((o) => {
        const k = C.k(t, o.at, 0.4, 'back');
        o.r.style.opacity = C.k(t, o.at, 0.15);
        o.r.style.transform = `translateX(${(1 - Math.min(1, k)) * -40}px)`;
      });
      if (note) note.style.opacity = C.k(t, (opts[opts.length - 1]?.at ?? 0.5) + 0.4, 0.3);
    };
  };

  // -------------------------------------------------------------- trRule ---
  // "Meine Faustregel": two outlined columns, the chosen one ticked green.
  S.trRule = (st, p, ctx) => {
    const card = T.card(st, p.card);
    C.h('div', { style: { fontSize: '52px', fontWeight: 900, color: INK, marginBottom: '24px' } }, card, T.rich(p.title || 'Meine *Faustregel*'));
    const row = C.h('div', { class: 'ctr', style: { gap: '22px', alignItems: 'stretch' } }, card);
    const cols = [p.left || {}, p.right || {}].map((c, i) => {
      const good = c.good !== false && i === 0 || c.good === true;
      const col = good ? GL : RD;
      const d = C.h('div', { style: { flex: 1, padding: '24px', borderRadius: '26px', border: `4px solid ${col}55`, background: good ? '#f2fbf6' : '#fff' } }, row);
      C.h('div', { style: { fontSize: '28px', fontWeight: 700, color: GR } }, d, c.label || '');
      C.h('div', { style: { fontSize: '42px', fontWeight: 900, color: col, lineHeight: 1.1, margin: '6px 0 14px' } }, d, c.title || '');
      const res = C.h('div', { style: { fontSize: '26px', fontWeight: 800, color: good ? INK : GR } }, d, (good ? '✓ ' : '✕ ') + (c.result || ''));
      const at = c.at ?? 0.5 + i * 0.9;
      d.dataset.own = 1;
      ctx.cue('whoosh', at, 0.4); ctx.cue(good ? 'pop' : 'tick', at + 0.45, 0.55);
      return { d, res, at };
    });
    ctx.cue('whoosh', 0, 0.8);
    return (t) => {
      T.enter(card, t);
      cols.forEach((c, i) => {
        const k = C.k(t, c.at, 0.5, 'expo');
        c.d.style.opacity = C.k(t, c.at, 0.2);
        c.d.style.transform = `translateY(${(1 - k) * 40}px)`;
        c.res.style.transform = `scale(${Math.max(0, C.k(t, c.at + 0.45, 0.35, 'back'))})`;
        c.res.style.transformOrigin = '0 50%';
      });
    };
  };
  // -------------------------------------------------------------- trPost ---
  // Social video statement: avatar, name, verified tick, quote, a video
  // thumbnail with play button and a live time stamp. Neutral card, no
  // platform logo - the platform is only named in the meta line.
  S.trPost = (st, p, ctx) => {
    const card = T.card(st, { pad: 40, ...p.card });
    const head = C.h('div', { class: 'ctr', style: { justifyContent: 'flex-start', gap: '18px' } }, card);
    C.chip(p.avatar || { name: p.name, glyph: (p.name || '?').split(/\s+/).map((w) => w[0]).join('').slice(0, 2), color: '#1c3d6e' }, 84, head);
    const hn = C.h('div', {}, head);
    C.h('div', { class: 'ctr', style: { justifyContent: 'flex-start', gap: '10px', fontSize: '38px', fontWeight: 900, color: INK } }, hn, `${p.name || ''}<span style="display:inline-flex;width:34px;height:34px;border-radius:50%;background:#1d9bf0;color:#fff;font-size:22px;align-items:center;justify-content:center">✓</span>`);
    C.h('div', { style: { fontSize: '26px', fontWeight: 600, color: GR } }, hn, p.role || '');
    const q = C.h('div', { style: { fontSize: '40px', fontWeight: 800, color: INK, lineHeight: 1.25, margin: '24px 0 20px' } }, card);
    q.innerHTML = T.rich(p.quote, p.accent ? C.color(p.accent) : GL);
    const vid = C.h('div', { class: 'ctr', style: { position: 'relative', height: '250px', borderRadius: '26px', background: 'linear-gradient(135deg,#1b2430,#0d1218)', overflow: 'hidden' } }, card);
    C.h('div', { style: { position: 'absolute', left: '22px', top: '18px', padding: '6px 14px', borderRadius: '10px', background: 'rgba(255,255,255,.12)', color: '#fff', fontSize: '22px', fontWeight: 800 } }, vid, p.videoLabel || 'Video-Statement');
    const play = C.h('div', { class: 'ctr', style: { width: '104px', height: '104px', borderRadius: '50%', background: 'rgba(255,255,255,.95)', color: INK, fontSize: '44px', paddingLeft: '8px' } }, vid, '▶');
    const bar = C.h('div', { style: { position: 'absolute', left: '22px', right: '22px', bottom: '20px', height: '8px', borderRadius: '4px', background: 'rgba(255,255,255,.2)' } }, vid);
    const prog = C.h('div', { style: { height: '100%', width: '0%', borderRadius: '4px', background: RD } }, bar);
    const meta = C.h('div', { style: { fontSize: '24px', fontWeight: 600, color: GR, marginTop: '16px' } }, card, p.meta || '');
    const stick = T.sticker(st, p.sticker, ctx);
    const qAt = p.quoteAt ?? 0.6;
    ctx.cue('whoosh', 0, 0.8); ctx.cue('pop', 0.35, 0.5); ctx.cue('tick', p.playAt ?? 1.6, 0.6);
    return (t) => {
      T.enter(card, t);
      play.style.transform = `scale(${Math.max(0, C.k(t, 0.5, 0.4, 'back')) * (1 + Math.sin(t * 3) * 0.03)})`;
      prog.style.width = Math.min(100, Math.max(0, (t - (p.playAt ?? 1.6)) * 9)) + '%';
      q.style.clipPath = `inset(0 ${100 - C.k(t, qAt, 0.9, 'inOut') * 100}% 0 0)`;
      stick(t);
    };
  };

  // ---------------------------------------------------------- tr icons ---
  const BL = '#2f6bff';
  T.icon = (name, col = G, size = 120) => {
    const w = size, h = size;
    if (name === 'tower') return `<svg width="${w}" height="${h}" viewBox="0 0 100 120"><path d="M50 26 L28 116 M50 26 L72 116 M36 86 H64 M40 62 H60 M31 104 L60 74 M69 104 L40 74" stroke="${INK}" stroke-width="6" fill="none" stroke-linecap="round" stroke-linejoin="round"/><circle cx="50" cy="20" r="8" fill="${col}"/><path d="M33 8 A24 24 0 0 0 33 32 M67 8 A24 24 0 0 1 67 32" stroke="${col}" stroke-width="5" fill="none" stroke-linecap="round"/></svg>`;
    if (name === 'sat') return `<svg width="${w}" height="${h}" viewBox="0 0 120 100"><rect x="4" y="32" width="34" height="28" rx="3" fill="${col}"/><rect x="82" y="32" width="34" height="28" rx="3" fill="${col}"/><path d="M15 32 V60 M27 32 V60 M93 32 V60 M105 32 V60 M4 46 H38 M82 46 H116" stroke="#fff" stroke-width="2.5"/><line x1="38" y1="46" x2="82" y2="46" stroke="${INK}" stroke-width="5"/><rect x="46" y="28" width="28" height="36" rx="7" fill="${INK}"/><path d="M60 64 V78" stroke="${INK}" stroke-width="5"/><path d="M48 86 A14 10 0 0 0 72 86" stroke="${INK}" stroke-width="5" fill="none"/></svg>`;
    if (name === 'phone') return `<svg width="${w * 0.6}" height="${h}" viewBox="0 0 60 100"><rect x="4" y="3" width="52" height="94" rx="11" fill="#f6f7f8" stroke="${INK}" stroke-width="5"/>${[0, 1, 2, 3].map((i) => `<rect x="${13 + i * 9.5}" y="${70 - i * 12}" width="7" height="${16 + i * 12}" rx="2" fill="${col}"/>`).join('')}</svg>`;
    return '';
  };
  // Stamp label ("KEIN NETZ", "NICHT FERTIG") placed on the card.
  const stampEl = (parent, text, col, x, y, size = 46) => {
    const el = C.h('div', { style: { position: 'absolute', left: x + 'px', top: y + 'px', padding: '8px 24px', borderRadius: '14px', border: `5px solid ${col}`, background: '#fff', color: col, fontSize: size + 'px', fontWeight: 900, whiteSpace: 'nowrap', letterSpacing: '1px' } }, parent, text);
    el.dataset.own = 1; el.style.opacity = 0;
    return el;
  };

  // ------------------------------------------------------------ trSignal ---
  // Funkmast + Handy: the phone drifts out of range, bars die one by one,
  // "KEIN NETZ" stamps in. Optional: a satellite flies in, beams down and
  // the bars come back (Starlink-style rescue).
  S.trSignal = (st, p, ctx) => {
    const card = T.card(st, { pad: 40, ...p.card });
    if (p.brand) T.header(card, p.brand, p.context);
    const ttl = C.h('div', { style: { fontSize: (p.size || 52) + 'px', fontWeight: 900, color: INK, lineHeight: 1.1, letterSpacing: '-1px' } }, card);
    ttl.innerHTML = T.rich(p.title || 'Außer *Reichweite*', p.accent ? C.color(p.accent) : RD);
    const W = 904, H = 470;
    const box = C.h('div', { style: { position: 'relative', width: W + 'px', height: H + 'px', marginTop: '10px' } }, card);
    const sv = C.svg(box, W, H); sv.style.position = 'absolute';
    // tower
    const tw = C.s('g', { transform: 'translate(120 120)' }, sv);
    tw.innerHTML = `<path d="M90 50 L44 330 M90 50 L136 330 M62 240 H118 M70 160 H110 M52 290 L112 200 M128 290 L68 200" stroke="${INK}" stroke-width="10" fill="none" stroke-linecap="round" stroke-linejoin="round"/><circle cx="90" cy="40" r="15" fill="${G}" class="tip"/>`;
    const tip = tw.querySelector('.tip');
    const arcs = [0, 1, 2].map(() => C.s('circle', { cx: 210, cy: 160, r: 30, fill: 'none', stroke: G, 'stroke-width': 5 }, sv));
    // phone
    const ph = C.s('g', {}, sv);
    ph.innerHTML = `<rect x="0" y="0" width="170" height="300" rx="30" fill="#f6f7f8" stroke="${INK}" stroke-width="9"/><rect x="62" y="16" width="46" height="10" rx="5" fill="${INK}"/>`;
    const bars = [0, 1, 2, 3].map((i) => C.s('rect', { x: 34 + i * 28, y: 240 - (40 + i * 34), width: 20, height: 40 + i * 34, rx: 5, fill: G }, ph));
    // satellite + beam
    const beam = C.s('polygon', { points: '0,0 0,0 0,0', fill: GL, opacity: 0 }, sv);
    const sat = C.s('g', { style: p.satellite ? '' : 'display:none' }, sv);
    sat.innerHTML = `<g transform="translate(-60 -50)">${T.icon('sat', BL, 120).replace(/<\/?svg[^>]*>/g, '')}</g>`;
    sat.firstChild.setAttribute('transform', 'translate(-75 -62) scale(1.25)');
    const lost = stampEl(box, p.lostText || 'KEIN NETZ', RD, 520, 330, 48);
    const okEl = p.satellite ? stampEl(box, p.okText || 'Netz per Satellit', G, 470, 330, 42) : null;
    const dropAt = p.dropAt ?? 0.7, stepB = 0.2, lostAt = dropAt + 4 * stepB + 0.05;
    const satAt = p.satAt ?? lostAt + 0.7, fillAt = satAt + 0.55;
    ctx.cue('whoosh', 0, 0.8);
    ctx.cue('whoosh-down', dropAt - 0.05, 0.4);
    for (let i = 0; i < 4; i++) ctx.cue('tick', dropAt + i * stepB, 0.55);
    ctx.cue('stamp', lostAt, 0.7); ctx.cue('error', lostAt + 0.02, 0.3);
    if (p.satellite) {
      ctx.cue('whoosh', satAt - 0.1, 0.6); ctx.cue('shine', fillAt - 0.15, 0.4);
      for (let i = 0; i < 4; i++) ctx.cue('tick', fillAt + i * 0.14, 0.55);
      ctx.cue('success', fillAt + 0.65, 0.45);
    }
    const stick = T.sticker(st, p.sticker, ctx);
    return (t) => {
      T.enter(card, t);
      const away = C.k(t, dropAt - 0.3, 1.0, 'inOut');
      const px = 560 + away * 120, py = 150;
      ph.setAttribute('transform', `translate(${px} ${py + Math.sin(t * 2) * 3})`);
      const sOn = p.satellite ? C.k(t, satAt, 0.6, 'expo') : 0;
      let lvl = 4 - Math.min(4, Math.max(0, Math.floor((t - dropAt) / stepB + 1)));
      if (t < dropAt) lvl = 4;
      let fill = 0;
      if (p.satellite && t >= fillAt) fill = Math.min(4, Math.floor((t - fillAt) / 0.14) + 1);
      bars.forEach((b, i) => {
        const on = fill ? i < fill : i < lvl;
        b.setAttribute('fill', on ? (fill ? BL : G) : '#d5d8dc');
      });
      const live = 1 - C.k(t, dropAt, 0.8);
      tip.setAttribute('fill', live > 0.3 ? G : RD);
      arcs.forEach((a, i) => {
        const ph2 = ((t * 0.9 + i / 3) % 1);
        const reach = 30 + ph2 * (120 + live * 260);
        a.setAttribute('r', reach);
        a.setAttribute('stroke', live > 0.3 ? G : '#c5c9cf');
        a.style.opacity = (1 - ph2) * (0.25 + 0.65 * live);
      });
      const kL = C.k(t, lostAt, 0.35, 'back');
      const lostOut = p.satellite ? C.k(t, fillAt + 0.3, 0.25) : 0;
      lost.style.opacity = C.k(t, lostAt, 0.1) * (1 - lostOut);
      lost.style.transform = `scale(${Math.max(0, kL) * (1 + 0.6 * (1 - Math.min(1, kL)))}) rotate(-8deg)`;
      if (p.satellite) {
        const sx = C.lerp(1000, 470, sOn), sy = C.lerp(-80, 70, sOn);
        sat.setAttribute('transform', `translate(${sx} ${sy + Math.sin(t * 2.2) * 4}) rotate(${(1 - sOn) * 25})`);
        sat.style.opacity = C.k(t, satAt, 0.15);
        const kb = C.k(t, fillAt - 0.25, 0.35);
        beam.setAttribute('points', `${sx - 10},${sy + 40} ${sx + 10},${sy + 40} ${px + 170},${py + 10} ${px},${py + 10}`);
        beam.setAttribute('opacity', kb * (0.22 + Math.sin(t * 6) * 0.05));
        beam.setAttribute('fill', BL);
        const kO = C.k(t, fillAt + 0.6, 0.35, 'back');
        okEl.style.opacity = C.k(t, fillAt + 0.6, 0.12);
        okEl.style.transform = `scale(${Math.max(0, kO)}) rotate(-5deg)`;
      }
      stick(t);
    };
  };

  // ------------------------------------------------------------ trStrike ---
  // "Nur Satelliten-Internet" gets a red strike, the new label slides in.
  S.trStrike = (st, p, ctx) => {
    const card = T.card(st, p.card);
    if (p.brand) T.header(card, p.brand, p.context);
    C.h('div', { style: { fontSize: (p.size || 64) + 'px', fontWeight: 900, color: INK, letterSpacing: '-1px', marginBottom: '22px' } }, card, T.rich(p.title, p.accent ? C.color(p.accent) : BL));
    const oldRow = C.h('div', { style: { position: 'relative', display: 'inline-block', padding: '14px 28px', borderRadius: '18px', background: '#eef0f2', color: INK, fontSize: '40px', fontWeight: 800 } }, card, p.old || '');
    const line = C.h('div', { style: { position: 'absolute', left: '-8px', top: '50%', height: '8px', marginTop: '-4px', width: '0%', borderRadius: '4px', background: RD } }, oldRow);
    const nw = C.h('div', { style: { marginTop: '24px', padding: '22px 30px', borderRadius: '24px', border: `5px solid ${p.newTone === 'red' ? RD : GL}`, background: p.newTone === 'red' ? '#fff1ef' : '#f2fbf6', color: p.newTone === 'red' ? RD : G, fontSize: (p.newSize || 50) + 'px', fontWeight: 900, letterSpacing: '-1px', lineHeight: 1.1 } }, card, T.rich(p.new || '', INK));
    nw.dataset.own = 1;
    if (p.sub) { const sb = C.h('div', { style: { fontSize: '30px', fontWeight: 700, color: '#4b5058', marginTop: '20px' } }, card, T.rich(p.sub, p.subAccent)); sb.dataset.own = 1; sb.className = 'trsub'; }
    const subEl = card.querySelector('.trsub');
    const pills = p.pills ? T.pills(card, p.pills) : [];
    pills.forEach((x) => (x.parentNode.dataset.own = 1));
    const strikeAt = p.strikeAt ?? 0.8, newAt = p.newAt ?? strikeAt + 0.6, pillsAt = p.pillsAt ?? newAt + 0.7;
    ctx.cue('whoosh', 0, 0.8); ctx.cue('marker', strikeAt, 0.6); ctx.cue('error', strikeAt + 0.25, 0.25);
    ctx.cue('whoosh', newAt - 0.1, 0.55); ctx.cue('pop', newAt + 0.2, 0.6);
    T.pillSfx(ctx, pills.length, pillsAt, 0.18);
    const stick = T.sticker(st, p.sticker, ctx);
    return (t) => {
      T.enter(card, t);
      line.style.width = C.k(t, strikeAt, 0.4, 'inOut') * 106 + '%';
      oldRow.style.opacity = 1 - 0.5 * C.k(t, strikeAt + 0.4, 0.3);
      oldRow.style.transform = `rotate(${C.k(t, strikeAt + 0.3, 0.3, 'back') * -2}deg)`;
      const k = C.k(t, newAt, 0.5, 'back');
      nw.style.opacity = C.k(t, newAt, 0.15);
      nw.style.transform = `translateX(${(1 - Math.min(1, k)) * 80}px) scale(${0.9 + 0.1 * Math.max(0, k)})`;
      if (subEl) subEl.style.opacity = C.k(t, newAt + 0.4, 0.3);
      if (pills.length) pills[0].parentNode.style.opacity = C.k(t, pillsAt - 0.1, 0.1);
      pills.forEach((el, i) => (el.style.transform = `scale(${Math.max(0, C.k(t, pillsAt + i * 0.18, 0.32, 'back'))})`));
      stick(t);
    };
  };

  // -------------------------------------------------------------- trDots ---
  // Grid of red dots ("Funklöcher") that flip to blue/green in a wave.
  S.trDots = (st, p, ctx) => {
    const card = T.card(st, p.card);
    C.h('div', { style: { fontSize: (p.size || 58) + 'px', fontWeight: 900, color: INK, letterSpacing: '-1px', marginBottom: '26px' } }, card, T.rich(p.title || '*Funklöcher*', RD));
    const cols = p.cols || 9, rows = p.rows || 5, D = 64, gap = 30;
    const grid = C.h('div', { style: { display: 'grid', gridTemplateColumns: `repeat(${cols}, ${D}px)`, gap: gap + 'px', justifyContent: 'center' } }, card);
    const to = C.color(p.to || BL);
    const dots = [];
    for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
      const d = C.h('div', { style: { width: D + 'px', height: D + 'px', borderRadius: '50%', background: RD } }, grid);
      dots.push({ d, at: (p.flipAt ?? 1.0) + (c / cols) * 0.9 + C.rand(r * 31 + c) * 0.35 });
    }
    const cap = C.h('div', { class: 'ctr', style: { justifyContent: 'space-between', marginTop: '28px', fontSize: '34px', fontWeight: 900 } }, card);
    const capL = C.h('span', { style: { color: RD } }, cap, p.before || 'Kein Netz');
    const capR = C.h('span', { style: { color: to } }, cap, p.after || 'Netz');
    const flipAt = p.flipAt ?? 1.0;
    ctx.cue('whoosh', 0, 0.8); ctx.cue('alert', 0.4, 0.25);
    ctx.cue('whoosh', flipAt - 0.1, 0.5);
    for (let i = 0; i < 8; i++) ctx.cue('tick', flipAt + i * 0.16, 0.45);
    ctx.cue('success', flipAt + 1.35, 0.5);
    const stick = T.sticker(st, p.sticker, ctx);
    return (t) => {
      T.enter(card, t);
      dots.forEach((o, i) => {
        const k = C.k(t, o.at, 0.25, 'back');
        const on = t >= o.at;
        o.d.style.background = on ? to : RD;
        const pulse = on ? 0 : Math.sin(t * 5 + i) * 0.06;
        o.d.style.transform = `scale(${(on ? 0.6 + 0.4 * Math.max(0, k) : 1) + pulse})`;
        o.d.style.opacity = on ? 1 : 0.85;
      });
      const kC = C.k(t, flipAt + 1.2, 0.3);
      capL.style.opacity = 1 - 0.6 * kC;
      capL.style.textDecoration = kC > 0.5 ? 'line-through' : 'none';
      capR.style.opacity = 0.25 + 0.75 * kC;
      capR.style.transform = `scale(${1 + 0.15 * Math.sin(Math.PI * Math.min(1, kC))})`;
      stick(t);
    };
  };

  // -------------------------------------------------------------- trYear ---
  // Rollout card: small label, big year that rolls (2026 -> 2027), progress
  // bar that only gets part of the way, then a "NICHT FERTIG" stamp.
  S.trYear = (st, p, ctx) => {
    const card = T.card(st, p.card);
    C.h('div', { style: { fontSize: (p.size || 58) + 'px', fontWeight: 900, color: INK, letterSpacing: '-1px', textAlign: 'center' } }, card, T.rich(p.title || 'Der *Rollout*', BL));
    if (p.label) C.h('div', { style: { fontSize: '30px', fontWeight: 800, color: GR, letterSpacing: '8px', textAlign: 'center', marginTop: '14px' } }, card, p.label);
    const win = C.h('div', { style: { position: 'relative', height: '190px', overflow: 'hidden', marginTop: '6px' } }, card);
    const mk = (txt) => C.h('div', { style: { position: 'absolute', left: 0, right: 0, textAlign: 'center', fontSize: '180px', fontWeight: 900, color: BL, lineHeight: '190px', letterSpacing: '-4px' } }, win, txt);
    const y1 = mk(String(p.from ?? 2026)), y2 = mk(String(p.to ?? 2027));
    const track = C.h('div', { style: { position: 'relative', height: '16px', borderRadius: '8px', marginTop: '18px', backgroundImage: `repeating-linear-gradient(90deg, #c5c9cf 0 14px, transparent 14px 26px)`, backgroundSize: '100% 4px', backgroundRepeat: 'no-repeat', backgroundPosition: '0 50%' } }, card);
    const bar = C.h('div', { style: { height: '100%', width: '0%', borderRadius: '8px', background: BL } }, track);
    if (p.sub) C.h('div', { style: { fontSize: '30px', fontWeight: 700, color: '#4b5058', marginTop: '24px', textAlign: 'center', lineHeight: 1.3 } }, card, T.rich(p.sub, BL));
    const rollAt = p.rollAt ?? 0.8, barAt = p.barAt ?? rollAt + 0.4;
    ctx.cue('whoosh', 0, 0.8); ctx.cue('tick', 0.45, 0.5);
    ctx.cue('whoosh', rollAt - 0.05, 0.45); ctx.cue('pop', rollAt + 0.3, 0.6);
    for (let i = 0; i < 5; i++) ctx.cue('tick', barAt + i * 0.17, 0.4);
    const stick = T.sticker(st, p.sticker, ctx);
    return (t) => {
      T.enter(card, t);
      const k = C.k(t, rollAt, 0.45, 'back');
      y1.style.transform = `translateY(${-Math.min(1.2, k) * 190}px)`;
      y2.style.transform = `translateY(${(1 - k) * 190}px)`;
      bar.style.width = C.k(t, barAt, 0.9, 'out') * (p.progress ?? 0.3) * 100 + '%';
      stick(t);
    };
  };

  // ------------------------------------------------------------ trHybrid ---
  // "Stadt = 5G-Mast  +  Nirgendwo = Satellit" -> result pill.
  S.trHybrid = (st, p, ctx) => {
    const card = T.card(st, p.card);
    if (p.title) C.h('div', { style: { fontSize: '54px', fontWeight: 900, color: INK, letterSpacing: '-1px', marginBottom: '26px' } }, card, T.rich(p.title, p.accent ? C.color(p.accent) : BL));
    const row = C.h('div', { class: 'ctr', style: { gap: '18px', alignItems: 'stretch', position: 'relative' } }, card);
    const items = (p.items || []).map((it, i) => {
      const d = C.h('div', { class: 'ctr', style: { flex: 1, flexDirection: 'column', gap: '10px', padding: '26px 16px', borderRadius: '28px', background: '#f6f7f8' } }, row);
      const ic = C.h('div', { class: 'ctr', style: { height: '150px' } }, d); ic.innerHTML = T.icon(it.icon, C.color(it.color || (i ? BL : G)), 140);
      C.h('div', { style: { fontSize: '28px', fontWeight: 700, color: GR } }, d, it.label || '');
      C.h('div', { style: { fontSize: '44px', fontWeight: 900, color: INK, textAlign: 'center', lineHeight: 1.05 } }, d, T.rich(it.title || ''));
      const at = it.at ?? 0.45 + i * 0.8;
      ctx.cue('whoosh', at - 0.05, 0.5); ctx.cue('pop', at + 0.25, 0.5);
      return { d, ic, at, i };
    });
    const plus = C.h('div', { class: 'ctr', style: { position: 'absolute', left: '50%', top: '50%', width: '84px', height: '84px', margin: '-42px 0 0 -42px', borderRadius: '50%', background: INK, color: '#fff', fontSize: '52px', fontWeight: 900, boxShadow: '0 0 0 9px #fff' } }, row, '+');
    const plusAt = p.plusAt ?? (items[1]?.at ?? 1) + 0.4;
    ctx.cue('impact', plusAt + 0.05, 0.25); ctx.cue('pop', plusAt + 0.05, 0.55);
    let res;
    const resAt = p.resultAt ?? plusAt + 0.6;
    if (p.result) {
      res = C.h('div', { style: { marginTop: '24px', padding: '18px 26px', borderRadius: '20px', background: INK, color: '#fff', fontSize: '36px', fontWeight: 900, textAlign: 'center' } }, card, T.rich(p.result, '#5fe39a'));
      res.dataset.own = 1;
      ctx.cue('whoosh', resAt - 0.1, 0.45); ctx.cue('ding', resAt + 0.2, 0.45);
    }
    ctx.cue('whoosh', 0, 0.8);
    const stick = T.sticker(st, p.sticker, ctx);
    return (t) => {
      T.enter(card, t);
      items.forEach((o) => {
        const k = C.k(t, o.at, 0.5, 'expo');
        o.d.style.opacity = C.k(t, o.at, 0.2);
        o.d.style.transform = `translateY(${(1 - k) * 50}px)`;
        o.ic.style.transform = `translateY(${Math.sin(t * 2 + o.i * 2) * 5}px) scale(${Math.max(0, C.k(t, o.at + 0.1, 0.45, 'back'))})`;
      });
      plus.style.transform = `scale(${Math.max(0, C.k(t, plusAt, 0.4, 'back'))}) rotate(${(1 - C.k(t, plusAt, 0.4)) * 180}deg)`;
      if (res) { const k = C.k(t, resAt, 0.45, 'back'); res.style.opacity = C.k(t, resAt, 0.15); res.style.transform = `scale(${0.85 + 0.15 * Math.max(0, k)})`; }
      stick(t);
    };
  };

  // ----------------------------------------------------------- trPartner ---
  // "Qualcomm × SpaceX": two logo tiles (chip + wordmark) slide in from the
  // sides, an × badge slams between them, a line connects them, then the
  // purpose line and date pills land. Wordmarks are typeset, not logo files
  // (pass `logo` on a side to use a real image).
  S.trPartner = (st, p, ctx) => {
    const card = T.card(st, { pad: 40, ...p.card });
    const tag = C.h('div', { style: { display: 'inline-flex', alignItems: 'center', gap: '10px', padding: '8px 18px', borderRadius: '12px', background: '#e6eeff', color: BL, fontSize: '26px', fontWeight: 800, marginBottom: '18px' } }, card);
    const dot = C.h('span', { style: { width: '14px', height: '14px', borderRadius: '50%', background: BL } }, tag);
    tag.insertAdjacentHTML('beforeend', `<span>${p.tag || 'Offizielle Partnerschaft'}</span>`);
    if (p.title) C.h('div', { style: { fontSize: (p.size || 56) + 'px', fontWeight: 900, color: INK, letterSpacing: '-1px', lineHeight: 1.1, marginBottom: '26px' } }, card, T.rich(p.title, p.accent ? C.color(p.accent) : BL));
    const row = C.h('div', { class: 'ctr', style: { justifyContent: 'space-between', position: 'relative', height: '250px' } }, card);
    const link = C.h('div', { style: { position: 'absolute', left: '200px', right: '200px', top: '50%', height: '6px', marginTop: '-3px', borderRadius: '3px', background: `linear-gradient(90deg, ${C.brand(p.left?.brand).color}, ${C.brand(p.right?.brand).color})`, transformOrigin: '50% 50%' } }, row);
    const sides = [p.left || {}, p.right || {}].map((sd, i) => {
      const b = C.brand(sd.brand);
      const col = C.h('div', { class: 'ctr', style: { flexDirection: 'column', gap: '14px', width: '400px', height: '250px', borderRadius: '30px', background: '#f6f7f8', border: `4px solid ${b.color}22`, position: 'relative', zIndex: 1 } }, row);
      C.chip(sd.logo ? { ...b, logo: sd.logo } : sd.brand, 110, col);
      const wm = C.h('div', { style: { fontSize: (sd.wordSize || 54) + 'px', fontWeight: 900, color: sd.wordColor || b.color, letterSpacing: sd.spacing ?? '-1px', lineHeight: 1 } }, col, sd.word || b.name);
      if (sd.sub) C.h('div', { style: { fontSize: '24px', fontWeight: 700, color: GR } }, col, sd.sub);
      return { col, wm, at: p.at?.[i] ?? 0.3 + i * 0.35 };
    });
    const x = C.h('div', { class: 'ctr', style: { position: 'absolute', left: '50%', top: '50%', width: '104px', height: '104px', margin: '-52px 0 0 -52px', borderRadius: '50%', background: INK, color: '#fff', fontSize: '60px', fontWeight: 900, boxShadow: '0 0 0 10px #fff', zIndex: 2 } }, row, p.joiner || '×');
    const xAt = p.xAt ?? sides[1].at + 0.45;
    let line;
    if (p.line) { line = C.h('div', { style: { fontSize: '40px', fontWeight: 900, color: INK, marginTop: '26px', lineHeight: 1.15 } }, card, T.rich(p.line, p.accent ? C.color(p.accent) : BL)); line.dataset.own = 1; }
    const pills = p.pills ? T.pills(card, p.pills) : [];
    if (pills.length) pills[0].parentNode.dataset.own = 1;
    const lineAt = p.lineAt ?? xAt + 0.5, pillsAt = p.pillsAt ?? lineAt + 0.6;
    ctx.cue('whoosh', 0, 0.8);
    sides.forEach((sd) => { ctx.cue('whoosh', sd.at - 0.05, 0.55); ctx.cue('pop', sd.at + 0.25, 0.5); });
    ctx.cue('impact', xAt + 0.05, 0.35); ctx.cue('pop', xAt + 0.05, 0.6); ctx.cue('shine', xAt + 0.25, 0.4);
    if (line) { ctx.cue('whoosh', lineAt - 0.1, 0.45); ctx.cue('tick', lineAt + 0.1, 0.5); }
    T.pillSfx(ctx, pills.length, pillsAt, 0.18);
    const stick = T.sticker(st, p.sticker, ctx);
    return (t) => {
      T.enter(card, t);
      const ph = (t * 1.3) % 1;
      dot.style.boxShadow = `0 0 0 ${ph * 12}px rgba(47,107,255,${0.45 * (1 - ph)})`;
      sides.forEach((sd, i) => {
        const k = C.k(t, sd.at, 0.55, 'expo');
        sd.col.style.opacity = C.k(t, sd.at, 0.15);
        sd.col.style.transform = `translateX(${(1 - k) * (i ? 260 : -260)}px) translateY(${Math.sin(t * 1.6 + i * 2) * 3}px)`;
        sd.wm.style.clipPath = `inset(0 ${100 - C.k(t, sd.at + 0.2, 0.45, 'inOut') * 100}% 0 0)`;
      });
      link.style.transform = `scaleX(${C.k(t, xAt - 0.1, 0.4, 'out')})`;
      const kx = C.k(t, xAt, 0.4, 'back');
      x.style.transform = `scale(${Math.max(0, kx) * (1 + Math.sin(t * 3) * 0.02)}) rotate(${(1 - C.k(t, xAt, 0.4)) * -180}deg)`;
      x.style.boxShadow = `0 0 0 10px #fff, 0 0 0 ${10 + C.k(t, xAt + 0.1, 0.6) * 30}px rgba(47,107,255,${0.35 * (1 - C.k(t, xAt + 0.1, 0.6))})`;
      if (line) { line.style.opacity = C.k(t, lineAt, 0.15); line.style.transform = `translateY(${(1 - C.k(t, lineAt, 0.4, 'expo')) * 24}px)`; }
      if (pills.length) pills[0].parentNode.style.opacity = C.k(t, pillsAt - 0.1, 0.1);
      pills.forEach((el, i) => (el.style.transform = `scale(${Math.max(0, C.k(t, pillsAt + i * 0.18, 0.32, 'back'))})`));
      stick(t);
    };
  };

  // ----------------------------------------------------------- trInsider ---
  // Directors' Dealings: live tag, person + company chip, big amount that
  // counts up, three fact tiles, green "KAUF" stamp.
  S.trInsider = (st, p, ctx) => {
    const card = T.card(st, { pad: 44, ...p.card });
    const tone = T.tone(p.tone);
    const tag = C.h('div', { style: { display: 'inline-flex', alignItems: 'center', gap: '10px', padding: '8px 18px', borderRadius: '12px', background: T.tint(p.tone), color: tone, fontSize: '28px', fontWeight: 800, marginBottom: '22px' } }, card);
    const dot = C.h('span', { style: { width: '14px', height: '14px', borderRadius: '50%', background: tone } }, tag);
    tag.insertAdjacentHTML('beforeend', `<span>${p.tag || 'Insider-Kauf'}</span>`);
    const head = C.h('div', { class: 'ctr', style: { justifyContent: 'flex-start', gap: '20px' } }, card);
    C.chip(p.brand || 'RHM', 104, head);
    const hn = C.h('div', {}, head);
    C.h('div', { style: { fontSize: '46px', fontWeight: 900, color: INK, lineHeight: 1.05 } }, hn, p.name || '');
    C.h('div', { style: { fontSize: '28px', fontWeight: 700, color: GR, marginTop: '4px' } }, hn, p.role || '');
    if (p.label) C.h('div', { style: { fontSize: '30px', fontWeight: 800, color: '#4b5058', marginTop: '28px' } }, card, p.label);
    const num = big(card, p.value || '', tone, p.size || 160);
    num.style.marginTop = '4px';
    const grid = C.h('div', { class: 'ctr', style: { gap: '14px', marginTop: '26px', alignItems: 'stretch' } }, card);
    grid.dataset.own = 1;
    const tiles = (p.facts || []).map((f, i) => {
      const d = C.h('div', { style: { flex: 1, padding: '18px 20px', borderRadius: '22px', background: '#f2f3f5' } }, grid);
      C.h('div', { style: { fontSize: '24px', fontWeight: 700, color: GR } }, d, f.label);
      C.h('div', { style: { fontSize: (f.size || 44) + 'px', fontWeight: 900, color: INK, letterSpacing: '-1px', whiteSpace: 'nowrap' } }, d, f.value);
      return { d, at: (p.factsAt ?? 2.0) + i * 0.22 };
    });
    const stamp = stampEl(card, p.stamp || 'KAUF', tone, 700, 40, 52);
    const at = p.at ?? 0.6, stampAt = p.stampAt ?? at + (p.countDur ?? 1.1) + 0.1;
    ctx.cue('whoosh', 0, 0.8); ctx.cue('pop', 0.3, 0.45);
    T.countSfx(ctx, p.value, at, p.countDur ?? 1.1);
    ctx.cue('stamp', stampAt, 0.7);
    if (tiles.length) ctx.cue('whoosh', tiles[0].at - 0.08, 0.4);
    tiles.forEach((tl) => ctx.cue('tick', tl.at + 0.05, 0.55));
    const stick = T.sticker(st, p.sticker, ctx);
    return (t) => {
      T.enter(card, t);
      const ph = (t * 1.4) % 1;
      dot.style.boxShadow = `0 0 0 ${ph * 12}px ${tone}${Math.round(0x70 * (1 - ph)).toString(16).padStart(2, '0')}`;
      num.textContent = countable(p.value) ? C.count(p.value, C.k(t, at, p.countDur ?? 1.1, 'out')) : p.value;
      num.style.transform = `scale(${1 + 0.06 * Math.sin(Math.PI * C.k(t, at + (p.countDur ?? 1.1) - 0.05, 0.3))})`;
      num.style.transformOrigin = '0 50%';
      const kS = C.k(t, stampAt, 0.35, 'back');
      stamp.style.opacity = C.k(t, stampAt, 0.1);
      stamp.style.transform = `scale(${Math.max(0, kS) * (1 + 0.7 * (1 - Math.min(1, kS)))}) rotate(-10deg)`;
      tiles.forEach((tl) => {
        const k = C.k(t, tl.at, 0.45, 'back');
        tl.d.style.opacity = C.k(t, tl.at, 0.12);
        tl.d.style.transform = `translateY(${(1 - Math.min(1, k)) * 30}px) scale(${0.9 + 0.1 * Math.max(0, k)})`;
      });
      stick(t);
    };
  };

  // ------------------------------------------------------------ trWallet ---
  // Phone-wallet card: EU-star badge, balance counts up, payments slide in,
  // then everything greys out, a red lock drops in and a stamp hits
  // ("EINGEFROREN?") with a shake.
  T.euStars = (size = 64) => {
    const st = [...Array(12)].map((_, i) => { const a = (i / 12) * Math.PI * 2; return `<text x="${50 + Math.sin(a) * 32}" y="${50 - Math.cos(a) * 32 + 5}" text-anchor="middle" font-size="15" fill="#ffcc00">★</text>`; }).join('');
    return `<svg width="${size}" height="${size}" viewBox="0 0 100 100"><rect width="100" height="100" rx="24" fill="#003399"/>${st}<text x="50" y="62" text-anchor="middle" font-size="34" font-weight="900" fill="#fff" font-family="Inter, sans-serif">€</text></svg>`;
  };
  S.trWallet = (st, p, ctx) => {
    const card = T.card(st, { pad: 40, ...p.card });
    const inner = C.h('div', {}, card);
    const head = C.h('div', { class: 'ctr', style: { justifyContent: 'flex-start', gap: '18px' } }, inner);
    C.h('div', {}, head).innerHTML = T.euStars(84);
    const hn = C.h('div', {}, head);
    C.h('div', { style: { fontSize: '40px', fontWeight: 900, color: INK } }, hn, p.title || 'Digitaler Euro');
    C.h('div', { style: { fontSize: '26px', fontWeight: 700, color: GR } }, hn, p.subtitle || 'Wallet');
    C.h('div', { style: { fontSize: '30px', fontWeight: 800, color: GR, marginTop: '28px' } }, inner, p.label || 'Guthaben');
    const num = big(inner, p.balance || '0 €', INK, p.size || 150);
    const rows = (p.rows || []).map((r, i) => {
      const el = C.h('div', { class: 'ctr', style: { justifyContent: 'space-between', padding: '18px 22px', borderRadius: '18px', background: '#f2f3f5', marginTop: i ? '12px' : '24px', fontSize: '32px', fontWeight: 800, color: INK } }, inner);
      el.innerHTML = `<span>${r.icon ? r.icon + ' ' : ''}${r.text}</span><span style="color:${r.value && String(r.value).trim().startsWith('+') ? G : INK}">${r.value || ''}</span>`;
      return { el, at: (p.rowsAt ?? 1.3) + i * (p.rowStep ?? 0.35) };
    });
    const lock = C.h('div', { class: 'ctr', style: { position: 'absolute', left: p.lockX || '50%', top: p.lockY || '42%', width: '170px', height: '170px', margin: '-85px 0 0 -85px', borderRadius: '50%', background: RD, boxShadow: '0 0 0 14px rgba(229,57,47,.18)', opacity: 0 } }, card);
    lock.innerHTML = `<svg width="90" height="100" viewBox="0 0 90 100"><path d="M22 44 V30 a23 23 0 0 1 46 0 V44" fill="none" stroke="#fff" stroke-width="11" stroke-linecap="round" class="shackle"/><rect x="8" y="42" width="74" height="54" rx="12" fill="#fff"/><circle cx="45" cy="64" r="8" fill="${RD}"/><rect x="41" y="66" width="8" height="16" rx="3" fill="${RD}"/></svg>`;
    lock.dataset.own = 1;
    const shackle = lock.querySelector('.shackle');
    const stamp = stampEl(card, p.lockText || 'EINGEFROREN?', RD, 0, 0, 62);
    stamp.style.left = '50%'; stamp.style.top = '68%';
    const at = p.at ?? 0.4, lockAt = p.lockAt ?? 3.0, stampAt = lockAt + 0.45;
    ctx.cue('whoosh', 0, 0.8);
    T.countSfx(ctx, p.balance, at, p.countDur ?? 0.8);
    if (rows.length) ctx.cue('whoosh', rows[0].at - 0.1, 0.35);
    rows.forEach((r) => ctx.cue('tick', r.at + 0.05, 0.5));
    ctx.cue('whoosh-down', lockAt - 0.1, 0.55); ctx.cue('lock', lockAt + 0.3, 0.8);
    ctx.cue('stamp', stampAt, 0.8); ctx.cue('error', stampAt + 0.05, 0.35);
    const stick = T.sticker(st, p.sticker, ctx);
    return (t) => {
      T.enter(card, t);
      num.textContent = countable(p.balance) ? C.count(p.balance, C.k(t, at, p.countDur ?? 0.8, 'out'), p.from) : p.balance;
      rows.forEach((r) => { const k = C.k(t, r.at, 0.4, 'expo'); r.el.style.opacity = C.k(t, r.at, 0.12); r.el.style.transform = `translateX(${(1 - k) * 60}px)`; });
      const kG = C.k(t, lockAt, 0.4);
      inner.style.filter = `grayscale(${kG}) blur(${kG * 3}px)`;
      inner.style.opacity = 1 - 0.45 * kG;
      const kL = C.k(t, lockAt, 0.45, 'back');
      lock.style.opacity = C.k(t, lockAt, 0.12);
      const shake = t > stampAt && t < stampAt + 0.4 ? Math.sin(t * 70) * 10 * (stampAt + 0.4 - t) / 0.4 : 0;
      lock.style.transform = `translateY(${(1 - Math.min(1, kL)) * -120}px) scale(${Math.max(0, kL)}) rotate(${shake}deg)`;
      shackle.setAttribute('transform', `translate(0 ${C.k(t, lockAt + 0.25, 0.15) * 8 - 8 + 8})`);
      const kS = C.k(t, stampAt, 0.35, 'back');
      stamp.style.opacity = C.k(t, stampAt, 0.1);
      stamp.style.transform = `translate(-50%, -50%) scale(${Math.max(0, kS) * (1 + 0.7 * (1 - Math.min(1, kS)))}) rotate(-8deg)`;
      card.style.translate = shake ? `${shake * 0.8}px 0` : '0 0';
      stick(t);
    };
  };

  // ------------------------------------------------------------ trVanish ---
  // Broker watchlist: the target row glitches, gets struck through, collapses
  // ("VERSCHWINDET?" stamp) and an optional replacement row slides into its
  // place (TSLA -> SPCX).
  S.trVanish = (st, p, ctx) => {
    const card = T.card(st, { pad: 40, ...p.card });
    C.h('div', { style: { fontSize: '30px', fontWeight: 800, color: GR, marginBottom: '6px' } }, card, p.label || 'Meine Watchlist');
    if (p.title) C.h('div', { style: { fontSize: (p.size || 58) + 'px', fontWeight: 900, color: INK, letterSpacing: '-1px', lineHeight: 1.08, marginBottom: '22px' } }, card, T.rich(p.title, p.accent ? C.color(p.accent) : RD));
    const list = C.h('div', { style: { position: 'relative' } }, card);
    const mkRow = (r, parent) => {
      const el = C.h('div', { class: 'ctr', style: { justifyContent: 'flex-start', gap: '20px', padding: '18px 22px', borderRadius: '22px', background: '#f2f3f5', marginTop: '12px', position: 'relative', overflow: 'hidden' } }, parent);
      C.chip(r.brand, 84, el);
      const tx = C.h('div', { style: { flex: 1 } }, el);
      const nm = C.h('div', { style: { fontSize: '40px', fontWeight: 900, color: INK } }, tx, r.name || C.brand(r.brand).name);
      C.h('div', { style: { fontSize: '24px', fontWeight: 700, color: GR } }, tx, r.sub || '');
      const pill = C.h('div', { style: { padding: '8px 18px', borderRadius: '14px', background: '#ddf4e8', color: G, fontSize: '26px', fontWeight: 800, whiteSpace: 'nowrap' } }, el, r.status || 'handelbar');
      const strike = C.h('div', { style: { position: 'absolute', left: '14px', top: '50%', height: '7px', marginTop: '-3px', width: '0%', borderRadius: '4px', background: RD } }, el);
      return { el, nm, pill, strike };
    };
    const rows = (p.rows || []).map((r) => ({ ...mkRow(r, list), r }));
    const tgt = rows[p.target ?? 0];
    let rep;
    if (p.replace) { rep = mkRow(p.replace, list); rep.el.style.position = 'absolute'; rep.el.style.left = 0; rep.el.style.right = 0; rep.el.style.marginTop = 0; rep.el.style.border = `4px solid ${BL}`; rep.el.style.background = '#eef3ff'; rep.pill.style.background = '#e6eeff'; rep.pill.style.color = BL; }
    const stamp = stampEl(card, p.stamp || 'VERSCHWINDET?', RD, 0, 0, 60);
    const at = p.at ?? 0.5, glitchAt = p.glitchAt ?? 1.3, goneAt = glitchAt + 0.9, repAt = p.replaceAt ?? goneAt + 0.9;
    ctx.cue('whoosh', 0, 0.8);
    rows.forEach((_, i) => ctx.cue('tick', at + i * 0.15, 0.45));
    ctx.cue('alert', glitchAt, 0.35); ctx.cue('crack', glitchAt + 0.25, 0.4); ctx.cue('marker', glitchAt + 0.45, 0.5);
    ctx.cue('whoosh-down', goneAt - 0.1, 0.55); ctx.cue('stamp', goneAt + 0.15, 0.85); ctx.cue('error', goneAt + 0.2, 0.3);
    if (rep) { ctx.cue('whoosh', repAt - 0.1, 0.55); ctx.cue('pop', repAt + 0.25, 0.6); }
    const stick = T.sticker(st, p.sticker, ctx);
    return (t) => {
      T.enter(card, t);
      rows.forEach((rw, i) => { const k = C.k(t, at + i * 0.15, 0.4, 'expo'); rw.el.style.opacity = C.k(t, at + i * 0.15, 0.12) * (rw === tgt ? 1 : 1 - 0.45 * C.k(t, glitchAt, 0.3)); rw.el.style.transform = `translateX(${(1 - k) * 50}px)`; });
      // glitch: jitter + RGB split, status flips red
      const g = t > glitchAt && t < goneAt ? 1 : 0;
      const j = g ? (C.rand(Math.floor(t * 30)) - 0.5) * 18 : 0;
      tgt.el.style.translate = `${j}px 0`;
      tgt.nm.style.textShadow = g ? `${-j * 0.4}px 0 rgba(229,57,47,.8), ${j * 0.4}px 0 rgba(47,107,255,.8)` : 'none';
      if (t > glitchAt + 0.2) { tgt.pill.textContent = p.lostStatus || 'Delisting?'; tgt.pill.style.background = '#fde6e3'; tgt.pill.style.color = RD; }
      tgt.strike.style.width = C.k(t, glitchAt + 0.45, 0.35, 'inOut') * 92 + '%';
      const kG = C.k(t, goneAt, 0.45, 'inOut');
      tgt.el.style.opacity = 1 - 0.85 * kG;
      tgt.el.style.filter = `grayscale(${kG}) blur(${kG * 2}px)`;
      tgt.el.style.transform = `scale(${1 - 0.06 * kG})`;
      const kS = C.k(t, goneAt + 0.15, 0.35, 'back');
      stamp.style.left = '50%'; stamp.style.top = (tgt.el.offsetTop + list.offsetTop + tgt.el.offsetHeight / 2) + 'px';
      stamp.style.opacity = C.k(t, goneAt + 0.15, 0.1) * (rep && !p.keepStamp ? 1 - C.k(t, repAt - 0.05, 0.25) : 1);
      if (rep && p.keepStamp && t > repAt) { const kk = C.k(t, repAt, 0.4, 'inOut'); stamp.style.top = (tgt.el.offsetTop + list.offsetTop + tgt.el.offsetHeight / 2 + kk * (list.offsetHeight - tgt.el.offsetHeight / 2 - 10)) + 'px'; stamp.style.left = (50 + kk * 14) + '%'; }
      stamp.style.transform = `translate(-50%, -50%) scale(${Math.max(0, kS) * (1 + 0.7 * (1 - Math.min(1, kS)))}) rotate(-8deg)`;
      if (rep) {
        rep.el.style.top = tgt.el.offsetTop + 'px';
        const kR = C.k(t, repAt, 0.5, 'back');
        rep.el.style.opacity = C.k(t, repAt, 0.15);
        rep.el.style.transform = `translateY(${(1 - Math.min(1, kR)) * 70}px) scale(${0.9 + 0.1 * Math.max(0, kR)})`;
      }
      stick(t);
    };
  };

  // ------------------------------------------------------------ trPrompt ---
  // Hook card: AI chip + name, a dark prompt bubble that types itself, then
  // two tiles - the stake (green, counts up) and the result, which spins
  // through red/green numbers like a slot machine and lands on "+ ??? €".
  S.trPrompt = (st, p, ctx) => {
    const card = T.card(st, { pad: 44, ...p.card });
    const col = C.brand(p.brand || 'ANT').color;
    const head = C.h('div', { class: 'ctr', style: { justifyContent: 'flex-start', gap: '20px' } }, card);
    const chip = C.chip(p.brand || 'ANT', 104, head);
    const hn = C.h('div', { style: { flex: 1 } }, head);
    C.h('div', { style: { fontSize: '64px', fontWeight: 900, color: col, lineHeight: 1, letterSpacing: '-2px' } }, hn, p.name || 'Claude');
    C.h('div', { style: { fontSize: '28px', fontWeight: 700, color: GR, marginTop: '4px' } }, hn, p.role || 'KI · 1 Prompt');
    const tag = C.h('div', { style: { display: 'inline-flex', alignItems: 'center', gap: '10px', padding: '10px 20px', borderRadius: '14px', background: RD, color: '#fff', fontSize: '28px', fontWeight: 900, letterSpacing: '1px' } }, head);
    const dot = C.h('span', { style: { width: '14px', height: '14px', borderRadius: '50%', background: '#fff' } }, tag);
    tag.insertAdjacentHTML('beforeend', `<span>${p.tag || 'EXPERIMENT'}</span>`);
    const bub = C.h('div', { style: { marginTop: '26px', padding: '26px 30px', borderRadius: '30px', background: INK, color: '#fff', fontSize: '40px', fontWeight: 800, lineHeight: 1.25, minHeight: '152px', boxShadow: `0 0 0 5px ${col}55` } }, card);
    const txt = C.h('span', {}, bub), cur = C.h('span', { style: { color: col } }, bub, '▌');
    const full = p.prompt || '';
    const row = C.h('div', { class: 'ctr', style: { gap: '16px', marginTop: '26px', alignItems: 'stretch' } }, card);
    row.dataset.own = 1;
    const mkTile = (label, bg, bd) => { const d = C.h('div', { style: { flex: 1, padding: '20px 24px', borderRadius: '28px', background: bg, border: `5px solid ${bd}` } }, row); C.h('div', { style: { fontSize: '28px', fontWeight: 800, color: '#4b5058' } }, d, label); const v = C.h('div', { style: { fontSize: (p.tileSize || 104) + 'px', fontWeight: 900, lineHeight: 1.05, letterSpacing: '-4px', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'clip' } }, d, ''); d.style.minWidth = 0; return { d, v }; };
    const a = mkTile(p.stakeLabel || 'Investiert', '#ddf4e8', CHK);
    const arrow = C.h('div', { class: 'ctr', style: { fontSize: '64px', fontWeight: 900, color: INK, flex: 'none' } }, row, '→');
    const b = mkTile(p.resultLabel || 'Nach 1 Woche', '#f2f3f5', '#d5d8dc');
    a.v.style.color = G;
    const foot = C.h('div', { class: 'ctr', style: { gap: '14px', marginTop: '22px', fontSize: '34px', fontWeight: 900 } }, card);
    foot.dataset.own = 1;
    foot.innerHTML = p.foot ? T.rich(p.foot, G) : `<span style="color:${G}">▲ Gewinn</span><span style="color:${GR}">oder</span><span style="color:${RD}">▼ Verlust?</span>`;
    const typeAt = p.typeAt ?? 0.5, typeDur = p.typeDur ?? 1.8, stakeAt = p.stakeAt ?? typeAt + typeDur + 0.2, spinAt = p.spinAt ?? stakeAt + 1.0, landAt = p.landAt ?? spinAt + 1.5;
    ctx.cue('whoosh', 0, 0.8); ctx.cue('pop', 0.25, 0.5);
    for (let i = 0; i < 6; i++) ctx.cue('tick', typeAt + (typeDur * i) / 6, 0.32);
    ctx.cue('whoosh', stakeAt - 0.1, 0.5); ctx.cue('cash', stakeAt + 0.5, 0.7);
    ctx.cue('whoosh', spinAt - 0.1, 0.45);
    for (let i = 0; i < 7; i++) ctx.cue('tick', spinAt + (landAt - spinAt) * Math.pow(i / 7, 0.8), 0.45);
    ctx.cue('stamp', landAt, 0.8); ctx.cue('shine', landAt + 0.1, 0.5);
    return (t) => {
      T.enter(card, t);
      chip.style.transform = `scale(${Math.max(0, C.k(t, 0.15, 0.45, 'back')) * (1 + Math.sin(t * 3) * 0.03)}) rotate(${Math.sin(t * 2) * 3}deg)`;
      const ph = (t * 1.5) % 1; dot.style.boxShadow = `0 0 0 ${ph * 12}px rgba(255,255,255,${0.6 * (1 - ph)})`;
      tag.style.transform = `scale(${Math.max(0, C.k(t, 0.3, 0.35, 'back'))})`;
      const n = Math.round(C.k(t, typeAt, typeDur) * full.length);
      txt.innerHTML = T.rich(full.slice(0, n), '#5fe39a').replace(/\*/g, '');
      cur.style.opacity = n < full.length || Math.floor(t * 3) % 2 ? 1 : 0;
      const kA = C.k(t, stakeAt, 0.45, 'back');
      [a.d, arrow].forEach((el) => { el.style.opacity = C.k(t, stakeAt, 0.12); });
      a.d.style.transform = `scale(${0.8 + 0.2 * Math.max(0, kA)})`;
      a.v.textContent = C.count(p.stake || '3.000 €', C.k(t, stakeAt + 0.05, 0.5, 'out'));
      arrow.style.transform = `translateX(${Math.sin(t * 5) * 5}px)`;
      const kB = C.k(t, spinAt, 0.4, 'back');
      b.d.style.opacity = C.k(t, spinAt, 0.12);
      if (t < landAt) {
        const step = Math.floor((t - spinAt) * 14), up = step % 2 === 0;
        b.v.textContent = (up ? '+' : '−') + (100 + Math.floor(C.rand(step + 7) * 880)) + ' €';
        b.v.style.color = up ? G : RD; b.d.style.borderColor = up ? CHK : RD; b.d.style.background = up ? '#ddf4e8' : '#fde6e3';
        b.d.style.transform = `scale(${0.8 + 0.2 * Math.max(0, kB)})`;
      } else {
        const kL = C.k(t, landAt, 0.4, 'back');
        b.v.textContent = p.result || '+ ??? €'; b.v.style.color = GD; b.d.style.borderColor = GD; b.d.style.background = GDL;
        b.d.style.transform = `scale(${(1.18 - 0.18 * Math.min(1, kL)) * (1 + Math.sin(t * 4) * 0.012)})`;
        b.d.style.boxShadow = `0 0 0 ${C.k(t, landAt, 0.7) * 26}px rgba(184,134,11,${0.3 * (1 - C.k(t, landAt, 0.7))})`;
      }
      foot.style.opacity = C.k(t, spinAt + 0.2, 0.3);
    };
  };

  // ------------------------------------------------------------- trCoins ---
  // Hook card for crypto news: live tag, a row of coin chips that pop in one
  // after another and keep bobbing, a big title that gets struck through and
  // a stamp ("VOM TISCH?") that slams on top.
  S.trCoins = (st, p, ctx) => {
    const card = T.card(st, { pad: 44, ...p.card });
    const tag = C.h('div', { style: { display: 'inline-flex', alignItems: 'center', gap: '10px', padding: '10px 20px', borderRadius: '14px', background: RD, color: '#fff', fontSize: '28px', fontWeight: 900, letterSpacing: '1px' } }, card);
    const dot = C.h('span', { style: { width: '14px', height: '14px', borderRadius: '50%', background: '#fff' } }, tag);
    tag.insertAdjacentHTML('beforeend', `<span>${p.tag || 'BREAKING'}</span>`);
    const row = C.h('div', { class: 'ctr', style: { justifyContent: 'space-between', margin: '30px 6px 26px' } }, card);
    row.dataset.own = 1;
    const coins = (p.coins || ['BTC', 'ETH', 'XRP', 'SOL']).map((b, i) => {
      const w = C.h('div', { class: 'ctr', style: { flexDirection: 'column', gap: '10px' } }, row);
      const br = C.brand(b);
      const c = C.h('div', { class: 'ctr', style: { width: '170px', height: '170px', borderRadius: '50%', background: br.color, color: '#fff', fontSize: '92px', fontWeight: 900, boxShadow: `0 0 0 8px ${br.color}33` } }, w, br.glyph);
      const l = C.h('div', { style: { fontSize: '28px', fontWeight: 900, color: INK } }, w, br.ticker || b);
      const at = (p.coinsAt ?? 0.35) + i * (p.coinStep ?? 0.22);
      ctx.cue('pop', at + 0.05, 0.6); if (i === 0) ctx.cue('whoosh', at - 0.1, 0.45); ctx.cue('coins', at + 0.1, 0.3);
      return { w, c, l, at, i };
    });
    const tw = C.h('div', { style: { position: 'relative', display: 'inline-block' } }, card);
    tw.dataset.own = 1;
    const ttl = C.h('div', { style: { fontSize: (p.size || 104) + 'px', fontWeight: 900, color: INK, letterSpacing: '-4px', lineHeight: 1, whiteSpace: 'nowrap' } }, tw, p.title || 'Krypto-Steuer');
    const line = C.h('div', { style: { position: 'absolute', left: '-10px', top: '54%', height: '14px', width: '0%', borderRadius: '7px', background: RD } }, tw);
    const sub = C.h('div', { style: { fontSize: '34px', fontWeight: 800, color: '#4b5058', marginTop: '18px', marginBottom: '130px' } }, card, T.rich(p.sub || '', p.subAccent ? C.color(p.subAccent) : G));
    sub.dataset.own = 1;
    const stamp = stampEl(card, p.stamp || 'VOM TISCH?', C.color(p.stampColor || G), 0, 0, p.stampSize || 76);
    stamp.style.left = p.stampX || '50%'; stamp.style.top = p.stampY || '87%'; stamp.style.borderWidth = '7px';
    const titleAt = p.titleAt ?? 1.3, strikeAt = p.strikeAt ?? 2.2, stampAt = p.stampAt ?? strikeAt + 0.55;
    ctx.cue('whoosh', 0, 0.8);
    ctx.cue('whoosh', titleAt - 0.1, 0.4); ctx.cue('marker', strikeAt, 0.7);
    ctx.cue('stamp', stampAt, 0.9); ctx.cue('success', stampAt + 0.15, 0.5);
    return (t) => {
      T.enter(card, t);
      const ph = (t * 1.5) % 1; dot.style.boxShadow = `0 0 0 ${ph * 12}px rgba(255,255,255,${0.6 * (1 - ph)})`;
      coins.forEach((o) => {
        const k = C.k(t, o.at, 0.5, 'back');
        o.w.style.opacity = C.k(t, o.at, 0.1);
        o.c.style.transform = `translateY(${(1 - Math.min(1, k)) * 60 + Math.sin(t * 2.4 + o.i * 1.3) * 7}px) scale(${Math.max(0, k)}) rotate(${(1 - Math.min(1, k)) * -120 + Math.sin(t * 1.7 + o.i) * 5}deg)`;
        o.l.style.opacity = C.k(t, o.at + 0.2, 0.2);
      });
      const kT = C.k(t, titleAt, 0.45, 'expo');
      tw.style.opacity = C.k(t, titleAt, 0.15); tw.style.transform = `translateY(${(1 - kT) * 24}px)`;
      line.style.width = C.k(t, strikeAt, 0.35, 'inOut') * 103 + '%';
      ttl.style.color = t > strikeAt + 0.3 ? '#9aa0a8' : INK;
      sub.style.opacity = C.k(t, stampAt + 0.3, 0.3);
      const kS = C.k(t, stampAt, 0.35, 'back');
      stamp.style.opacity = C.k(t, stampAt, 0.1);
      stamp.style.transform = `translate(-50%, -50%) scale(${Math.max(0, kS) * (1 + 0.8 * (1 - Math.min(1, kS))) * (1 + Math.sin(t * 3) * 0.012)}) rotate(-7deg)`;
      const shake = t > stampAt && t < stampAt + 0.3 ? Math.sin(t * 80) * 8 * (stampAt + 0.3 - t) / 0.3 : 0;
      card.style.translate = `${shake}px 0`;
    };
  };

  // ------------------------------------------------------------ trOutage ---
  // Status board: service tiles start green ("online"), then flip to red
  // "DOWN" one after another with a glitch, and an "AUSFALL" stamp lands.
  S.trOutage = (st, p, ctx) => {
    const card = T.card(st, { pad: 44, ...p.card });
    const tag = C.h('div', { style: { display: 'inline-flex', alignItems: 'center', gap: '10px', padding: '10px 20px', borderRadius: '14px', background: RD, color: '#fff', fontSize: '28px', fontWeight: 900, letterSpacing: '1px' } }, card);
    const dot = C.h('span', { style: { width: '14px', height: '14px', borderRadius: '50%', background: '#fff' } }, tag);
    tag.insertAdjacentHTML('beforeend', `<span>${p.tag || 'STÖRUNG'}</span>`);
    C.h('div', { style: { fontSize: (p.size || 68) + 'px', fontWeight: 900, color: INK, letterSpacing: '-2px', lineHeight: 1.05, margin: '18px 0 24px' } }, card, T.rich(p.title || '', RD));
    const grid = C.h('div', { style: { display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '16px' } }, card);
    grid.dataset.own = 1;
    const flipAt = p.flipAt ?? 1.0, step = p.step ?? 0.28;
    const tiles = (p.services || []).map((sv, i) => {
      const d = C.h('div', { style: { padding: '22px 14px', borderRadius: '26px', background: '#ddf4e8', border: `5px solid ${CHK}`, textAlign: 'center' } }, grid);
      const ic = C.h('div', { style: { fontSize: '64px', lineHeight: 1 } }, d, sv.icon || '☁️');
      const nm = C.h('div', { style: { fontSize: '34px', fontWeight: 900, color: INK, marginTop: '8px' } }, d, sv.name);
      const stt = C.h('div', { style: { fontSize: '26px', fontWeight: 900, color: G, marginTop: '4px' } }, d, p.okText || '● online');
      const at = flipAt + i * step, keep = !!sv.keep;
      if (keep) { d.style.boxShadow = `0 0 0 0 rgba(24,165,101,0)`; ctx.cue('success', at, 0.5); }
      else { ctx.cue('error', at, 0.4); ctx.cue('tick', at + 0.02, 0.5); }
      return { d, ic, nm, stt, at, i, keep };
    });
    const stamp = stampEl(card, p.stamp || 'AUSFALL', RD, 0, 0, p.stampSize || 96);
    stamp.style.left = '50%'; stamp.style.top = '66%'; stamp.style.borderWidth = '8px';
    const stampAt = p.stampAt ?? flipAt + tiles.length * step + 0.3;
    ctx.cue('whoosh', 0, 0.8); ctx.cue('alert', flipAt - 0.25, 0.45); ctx.cue('whoosh-down', stampAt - 0.15, 0.5); ctx.cue('stamp', stampAt, 0.95); ctx.cue('downer', stampAt + 0.1, 0.4);
    return (t) => {
      T.enter(card, t);
      const ph = (t * 1.6) % 1; dot.style.boxShadow = `0 0 0 ${ph * 12}px rgba(255,255,255,${0.6 * (1 - ph)})`;
      tiles.forEach((o) => {
        const k = C.k(t, 0.3 + o.i * 0.07, 0.4, 'back');
        const down = !o.keep && t >= o.at, g = !o.keep && t >= o.at && t < o.at + 0.3;
        if (o.keep) { const ph2 = t >= o.at ? (t * 1.4) % 1 : 0; o.d.style.boxShadow = t >= o.at ? `0 0 0 ${ph2 * 14}px rgba(24,165,101,${0.5 * (1 - ph2)})` : 'none'; }
        o.d.style.opacity = C.k(t, 0.3 + o.i * 0.07, 0.12);
        const j = g ? (C.rand(Math.floor(t * 40) + o.i) - 0.5) * 16 : 0;
        o.d.style.transform = `translate(${j}px, ${g ? -j * 0.4 : 0}px) scale(${Math.max(0, k) * (down ? 1 - 0.03 * Math.abs(Math.sin(t * 4 + o.i)) : 1)})`;
        o.d.style.background = down ? '#fde6e3' : '#ddf4e8'; o.d.style.borderColor = down ? RD : CHK;
        o.stt.textContent = down ? ((p.services[o.i] || {}).bad || p.badText || '✕ DOWN') : (o.keep && t >= o.at ? ((p.services[o.i] || {}).ok || p.okText || '● online') : (p.okText || '● online')); o.stt.style.color = down ? RD : G;
        o.ic.style.filter = down ? 'grayscale(1)' : 'none'; o.ic.style.opacity = down ? 0.55 : 1;
        o.nm.style.textShadow = g ? `${-j * 0.3}px 0 rgba(229,57,47,.8), ${j * 0.3}px 0 rgba(47,107,255,.8)` : 'none';
      });
      const kS = C.k(t, stampAt, 0.35, 'back');
      stamp.style.opacity = C.k(t, stampAt, 0.1);
      stamp.style.transform = `translate(-50%, -50%) scale(${Math.max(0, kS) * (1 + 0.8 * (1 - Math.min(1, kS))) * (1 + Math.sin(t * 3) * 0.012)}) rotate(-8deg)`;
      const shake = t > stampAt && t < stampAt + 0.3 ? Math.sin(t * 80) * 9 * (stampAt + 0.3 - t) / 0.3 : 0;
      card.style.translate = `${shake}px 0`;
    };
  };

  // ----------------------------------------------------------- trComeback ---
  // Breaking-news hook with a friendly cartoon CEO: red BREAKING tag, the
  // headline, a stage where a door marked "CEO" opens and a caricature (big
  // head, glasses, black leather jacket) walks back in and waves, a speech
  // bubble, confetti, a green +X % badge, a stamp and a news ticker. Every
  // moving part stays inside the stage (overflow hidden) / inside the card.
  S.trComeback = (st, p, ctx) => {
    const card = T.card(st, { pad: 40, ...p.card });
    const head = C.h('div', { class: 'ctr', style: { justifyContent: 'space-between', gap: '16px' } }, card);
    const tag = C.h('div', { style: { display: 'inline-flex', alignItems: 'center', gap: '12px', padding: '10px 22px', borderRadius: '14px', background: RD, color: '#fff', fontSize: '32px', fontWeight: 900, letterSpacing: '2px' } }, head);
    const dot = C.h('span', { style: { width: '16px', height: '16px', borderRadius: '50%', background: '#fff' } }, tag);
    tag.insertAdjacentHTML('beforeend', `<span>${p.tag || 'BREAKING NEWS'}</span>`);
    if (p.brand) { const b = C.h('div', { class: 'ctr', style: { gap: '12px' } }, head); C.chip(p.brand, 64, b); C.h('div', { style: { fontSize: '34px', fontWeight: 900, color: INK } }, b, p.name || C.brand(p.brand).name); }
    const hl = C.h('div', { style: { fontSize: (p.size || 66) + 'px', fontWeight: 900, color: INK, letterSpacing: '-1.5px', lineHeight: 1.06, margin: '20px 0 22px' } }, card);
    hl.innerHTML = T.rich(p.title || '', G);
    const SH = p.stageH || 560;
    const stage = C.h('div', { style: { position: 'relative', height: SH + 'px', borderRadius: '30px', overflow: 'hidden', background: 'linear-gradient(180deg,#eef7f1 0%,#dff1e6 70%,#cfe8d8 100%)' } }, card);
    stage.dataset.own = 1;
    // floor + wall sign
    C.h('div', { style: { position: 'absolute', left: 0, right: 0, bottom: 0, height: '90px', background: '#c3dfcc' } }, stage);
    const sign = p.sign === false ? null : C.h('div', { class: 'ctr', style: { position: 'absolute', right: '34px', top: '30px', gap: '10px', padding: '10px 18px', borderRadius: '16px', background: '#fff', boxShadow: '0 6px 18px rgba(0,0,0,.08)' } }, stage);
    if (sign) { if (p.brand) C.chip(p.brand, 44, sign); C.h('div', { style: { fontSize: '26px', fontWeight: 900, color: INK } }, sign, p.sign || 'HQ · Santa Clara'); }
    // door
    const doorWrap = C.h('div', { style: { position: 'absolute', left: '40px', bottom: '90px', width: '190px', height: '330px', background: '#20242b', borderRadius: '14px 14px 0 0', boxShadow: 'inset 0 0 0 8px #3a3f48' } }, stage);
    const door = C.h('div', { style: { position: 'absolute', inset: '8px 8px 0 8px', background: '#76b900', borderRadius: '8px 8px 0 0', transformOrigin: '0 50%' } }, doorWrap);
    C.h('div', { style: { position: 'absolute', left: '50%', top: '40px', transform: 'translateX(-50%)', padding: '6px 16px', borderRadius: '10px', background: '#fff', fontSize: '30px', fontWeight: 900, color: INK } }, door, p.door || 'CEO');
    C.h('div', { style: { position: 'absolute', right: '16px', top: '50%', width: '16px', height: '16px', borderRadius: '50%', background: '#e9eef2' } }, door);
    // cartoon figure (original drawing, friendly caricature)
    const fig = C.h('div', { style: { position: 'absolute', left: '50%', bottom: '40px', width: '300px', height: '470px', marginLeft: '-150px' } }, stage);
    fig.innerHTML = `<svg viewBox="0 0 300 470" width="300" height="470" style="overflow:visible">
      <ellipse cx="150" cy="462" rx="96" ry="10" fill="rgba(0,0,0,.12)"/>
      <g class="legL"><rect x="112" y="330" width="34" height="112" rx="14" fill="#2b2f36"/><ellipse cx="124" cy="448" rx="28" ry="12" fill="#0e0f12"/></g>
      <g class="legR"><rect x="154" y="330" width="34" height="112" rx="14" fill="#2b2f36"/><ellipse cx="178" cy="448" rx="28" ry="12" fill="#0e0f12"/></g>
      <g class="armL"><path d="M88 232 Q66 290 76 344" stroke="#15171b" stroke-width="34" stroke-linecap="round" fill="none"/><circle cx="77" cy="352" r="17" fill="#f1c7a1"/></g>
      <path d="M86 226 Q150 196 214 226 L224 344 Q150 360 76 344 Z" fill="#15171b"/>
      <path d="M128 210 L150 262 L172 210 Z" fill="#0b0c0e"/>
      <path d="M126 212 L104 238 L120 252 L144 250 Z" fill="#2d3139"/><path d="M174 212 L196 238 L180 252 L156 250 Z" fill="#2d3139"/>
      <line x1="150" y1="262" x2="150" y2="348" stroke="#8b9099" stroke-width="3"/>
      <path d="M96 250 Q92 300 100 330" stroke="#2d3139" stroke-width="4" fill="none"/><path d="M204 250 Q208 300 200 330" stroke="#2d3139" stroke-width="4" fill="none"/>
      <g class="armR"><path d="M212 230 Q246 200 254 150" stroke="#15171b" stroke-width="34" stroke-linecap="round" fill="none"/><circle cx="256" cy="138" r="19" fill="#f1c7a1"/><rect x="246" y="112" width="8" height="20" rx="4" fill="#f1c7a1"/><rect x="256" y="108" width="8" height="22" rx="4" fill="#f1c7a1"/><rect x="266" y="114" width="8" height="20" rx="4" fill="#f1c7a1"/></g>
      <rect x="134" y="180" width="32" height="34" rx="10" fill="#e6b890"/>
      <g class="head">
        <ellipse cx="72" cy="120" rx="14" ry="20" fill="#e9bc95"/><ellipse cx="228" cy="120" rx="14" ry="20" fill="#e9bc95"/>
        <ellipse cx="150" cy="112" rx="80" ry="88" fill="#f1c7a1"/>
        <path d="M70 104 Q66 36 132 24 Q196 14 228 64 Q238 84 230 108 Q218 70 186 62 Q150 56 118 70 Q92 80 78 112 Z" fill="#2a2a2c"/>
        <path d="M120 40 Q150 30 186 40" stroke="#7a7d83" stroke-width="5" fill="none" stroke-linecap="round"/><path d="M98 66 Q112 50 136 46" stroke="#7a7d83" stroke-width="4" fill="none" stroke-linecap="round"/>
        <path d="M100 98 Q118 88 136 96" stroke="#2a2a2c" stroke-width="7" stroke-linecap="round" fill="none"/><path d="M164 96 Q182 88 200 98" stroke="#2a2a2c" stroke-width="7" stroke-linecap="round" fill="none"/>
        <rect x="94" y="106" width="50" height="38" rx="12" fill="rgba(255,255,255,.35)" stroke="#111317" stroke-width="6"/><rect x="156" y="106" width="50" height="38" rx="12" fill="rgba(255,255,255,.35)" stroke="#111317" stroke-width="6"/>
        <line x1="144" y1="122" x2="156" y2="122" stroke="#111317" stroke-width="6"/>
        <circle class="eyeL" cx="120" cy="125" r="6" fill="#111317"/><circle class="eyeR" cx="180" cy="125" r="6" fill="#111317"/>
        <path d="M148 132 Q144 152 152 156" stroke="#d9a47c" stroke-width="5" fill="none" stroke-linecap="round"/>
        <ellipse cx="104" cy="160" rx="14" ry="8" fill="rgba(229,57,47,.18)"/><ellipse cx="196" cy="160" rx="14" ry="8" fill="rgba(229,57,47,.18)"/>
        <path d="M112 166 Q150 204 188 166 Q150 180 112 166 Z" fill="#7a2a24"/><path d="M118 168 Q150 180 182 168 L180 174 Q150 184 120 174 Z" fill="#fff"/>
      </g></svg>`;
    const q = (s) => fig.querySelector(s);
    const legL = q('.legL'), legR = q('.legR'), armR = q('.armR'), headG = q('.head');
    [legL, legR, armR, headG].forEach((g) => (g.style.transformBox = 'view-box'));
    legL.style.transformOrigin = '129px 334px'; legR.style.transformOrigin = '171px 334px'; armR.style.transformOrigin = '212px 230px'; headG.style.transformOrigin = '150px 196px';
    // speech bubble
    const bub = C.h('div', { style: { position: 'absolute', left: '50%', top: '26px', marginLeft: '120px', padding: '14px 22px', borderRadius: '22px', background: '#fff', fontSize: '34px', fontWeight: 900, color: INK, whiteSpace: 'nowrap', boxShadow: '0 8px 20px rgba(0,0,0,.12)', transformOrigin: '0 100%', opacity: 0 } }, stage, p.bubble || 'Ich bin zurück! 👋');
    bub.style.maxWidth = '300px';
    // confetti
    const conf = [...Array(26)].map((_, i) => C.h('div', { style: { position: 'absolute', left: 6 + C.rand(i * 5 + 2) * 88 + '%', top: '-20px', width: '14px', height: '22px', borderRadius: '3px', background: ['#76b900', '#18a565', '#2f6bff', '#ffd23f', '#e5392f'][i % 5], opacity: 0 } }, stage));
    // big % badge
    const badge = C.h('div', { style: { position: 'absolute', left: '40px', top: '28px', padding: '12px 24px', borderRadius: '20px', background: G, color: '#fff', fontSize: (p.badgeSize || 84) + 'px', fontWeight: 900, letterSpacing: '-2px', boxShadow: '0 10px 24px rgba(13,125,77,.35)', opacity: 0, transformOrigin: '0 0' } }, stage, '');
    const stamp = stampEl(stage, p.stamp || 'ZURÜCK AN BORD', G, 0, 0, p.stampSize || 60);
    stamp.style.left = '50%'; stamp.style.top = (p.stampY || 84) + '%'; stamp.style.borderWidth = '7px';
    // ticker
    const tk = C.h('div', { style: { position: 'relative', marginTop: '22px', height: '64px', borderRadius: '16px', overflow: 'hidden', background: INK } }, card);
    const tkIn = C.h('div', { style: { position: 'absolute', left: 0, top: 0, height: '64px', lineHeight: '64px', whiteSpace: 'nowrap', color: '#fff', fontSize: '30px', fontWeight: 800 } }, tk);
    const tkt = (p.ticker || ['Nvidia holt Jensen Huang zurück', 'Aktie springt', 'einstimmig']).map((s) => `<span style="color:#ff5a4f">+++</span> ${s} `).join('');
    tkIn.innerHTML = tkt + tkt + tkt;
    const doorAt = p.doorAt ?? 0.4, walkAt = p.walkAt ?? 0.7, walkDur = p.walkDur ?? 1.4, arrive = walkAt + walkDur;
    const bubAt = p.bubbleAt ?? arrive + 0.2, badgeAt = p.badgeAt ?? arrive + 0.9, stampAt = p.stampAt ?? badgeAt + 0.9;
    ctx.cue('whoosh', 0, 0.8); ctx.cue('alert', 0.15, 0.45); ctx.cue('whoosh', doorAt, 0.5); ctx.cue('whoosh', walkAt, 0.6);
    [0, 1, 2, 3].forEach((i) => ctx.cue('tick', walkAt + 0.2 + i * 0.32, 0.35));
    ctx.cue('pop', bubAt, 0.6); ctx.cue('shine', bubAt + 0.1, 0.4); ctx.cue('cash', badgeAt, 0.6); ctx.cue('success', badgeAt + 0.05, 0.5);
    ctx.cue('stamp', stampAt, 0.9); ctx.cue('ding', stampAt + 0.1, 0.4);
    const val = p.value || '+27 %';
    return (t) => {
      T.enter(card, t);
      const ph = (t * 1.6) % 1; dot.style.boxShadow = `0 0 0 ${ph * 12}px rgba(255,255,255,${0.6 * (1 - ph)})`;
      tag.style.transform = `scale(${1 + 0.04 * Math.max(0, Math.sin(t * 9)) * (t < 1.2 ? 1 : 0)})`;
      tkIn.style.transform = `translateX(${-((t * 170) % (tkIn.scrollWidth / 3 || 900))}px)`;
      door.style.transform = `perspective(600px) rotateY(${-70 * C.k(t, doorAt, 0.5, 'out')}deg)`;
      const kw = C.k(t, walkAt, walkDur, 'out');
      const walking = t > walkAt && t < arrive;
      const x = -260 * (1 - kw) + 30;
      const bob = walking ? -Math.abs(Math.sin((t - walkAt) * 9)) * 12 : 0;
      fig.style.opacity = C.k(t, walkAt, 0.2);
      fig.style.transform = `translate(${x}px, ${bob}px) scale(${0.9 + 0.1 * kw})`;
      const sw = walking ? Math.sin((t - walkAt) * 9) * 18 : 0;
      legL.style.transform = `rotate(${sw}deg)`; legR.style.transform = `rotate(${-sw}deg)`;
      const wave = t > arrive ? Math.sin((t - arrive) * 8) * 16 : (walking ? -Math.sin((t - walkAt) * 9) * 10 : 0);
      armR.style.transform = `rotate(${wave}deg)`;
      headG.style.transform = `rotate(${t > arrive ? Math.sin((t - arrive) * 3) * 3 : 0}deg)`;
      const kb = C.k(t, bubAt, 0.35, 'back');
      bub.style.opacity = C.k(t, bubAt, 0.1); bub.style.transform = `scale(${Math.max(0, kb)})`;
      conf.forEach((c, i) => {
        const t0 = bubAt + C.rand(i * 3 + 1) * 0.8, k = t - t0;
        if (k < 0) { c.style.opacity = 0; return; }
        const y = (k * (260 + C.rand(i) * 180)) % (SH + 40);
        c.style.opacity = 0.95; c.style.transform = `translate(${Math.sin(k * 3 + i) * 22}px, ${y}px) rotate(${k * 300 + i * 40}deg)`;
      });
      const kB = C.k(t, badgeAt, 0.4, 'back');
      badge.style.opacity = C.k(t, badgeAt, 0.1); badge.style.transform = `scale(${Math.max(0, kB)}) rotate(-4deg)`;
      badge.textContent = C.count(val, C.k(t, badgeAt, 0.8, 'out'));
      const kS = C.k(t, stampAt, 0.35, 'back');
      stamp.style.opacity = C.k(t, stampAt, 0.1);
      stamp.style.transform = `translate(-50%, -50%) scale(${Math.max(0, kS) * (1 + 0.8 * (1 - Math.min(1, kS)))}) rotate(-7deg)`;
      const shake = t > stampAt && t < stampAt + 0.3 ? Math.sin(t * 80) * 8 * (stampAt + 0.3 - t) / 0.3 : 0;
      card.style.translate = `${shake}px 0`;
    };
  };

  // ----------------------------------------------------------- trTakeover ---
  // M&A hook: BREAKING tag, buyer tile (left) and target tile (right), a
  // "KAUFT" arrow shoots across, the target slides into the buyer and gets
  // swallowed (shrinks + flash), then the deal value counts up, pills and a
  // stamp land. Everything stays inside the card.
  S.trTakeover = (st, p, ctx) => {
    const card = T.card(st, { pad: 40, ...p.card });
    const tag = C.h('div', { style: { display: 'inline-flex', alignItems: 'center', gap: '12px', padding: '10px 22px', borderRadius: '14px', background: RD, color: '#fff', fontSize: '32px', fontWeight: 900, letterSpacing: '2px' } }, card);
    const dot = C.h('span', { style: { width: '16px', height: '16px', borderRadius: '50%', background: '#fff' } }, tag);
    tag.insertAdjacentHTML('beforeend', `<span>${p.tag || 'MEGA-ÜBERNAHME'}</span>`);
    if (p.title) { const h = C.h('div', { style: { fontSize: (p.size || 60) + 'px', fontWeight: 900, color: INK, letterSpacing: '-1.5px', lineHeight: 1.06, margin: '18px 0 20px' } }, card); h.innerHTML = T.rich(p.title, RD); }
    const row = C.h('div', { style: { position: 'relative', height: '330px' } }, card); row.dataset.own = 1;
    const tile = (b, left, lab) => {
      const br = C.brand(b);
      const d = C.h('div', { style: { position: 'absolute', top: '10px', [left ? 'left' : 'right']: '0', width: '360px', height: '300px', borderRadius: '34px', background: '#fff', border: `6px solid ${br.color}`, boxShadow: '0 14px 30px rgba(0,0,0,.10)', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: '14px' } }, row);
      C.chip(b, 130, d);
      const nm = C.h('div', { style: { fontSize: '44px', fontWeight: 900, color: INK, letterSpacing: '-1px', whiteSpace: 'nowrap' } }, d, br.name || '');
      const lb = C.h('div', { style: { fontSize: '26px', fontWeight: 800, color: '#fff', background: br.color, padding: '6px 16px', borderRadius: '10px' } }, d, lab);
      d._nm = nm; d._lb = lb;
      return d;
    };
    const buyer = tile(p.buyer, true, p.buyerLabel || 'KÄUFER'), target = tile(p.target, false, p.targetLabel || 'ZIEL');
    const arrow = C.h('div', { style: { position: 'absolute', left: '50%', top: '50%', transform: 'translate(-50%,-50%)', padding: '12px 22px', borderRadius: '18px', background: INK, color: '#fff', fontSize: '38px', fontWeight: 900, whiteSpace: 'nowrap', zIndex: 2, opacity: 0 } }, row, p.verb || 'KAUFT ➜');
    const flash = C.h('div', { style: { position: 'absolute', left: '0', top: '10px', width: '360px', height: '300px', borderRadius: '34px', background: '#fff', opacity: 0, zIndex: 3 } }, row);
    const num = C.h('div', { style: { fontSize: (p.valueSize || 150) + 'px', fontWeight: 900, color: p.valueColor ? C.color(p.valueColor) : INK, letterSpacing: '-4px', lineHeight: 1.05, marginTop: '14px', whiteSpace: 'nowrap', transformOrigin: '0 50%' } }, card, '');
    if (p.sub) { const s = C.h('div', { style: { fontSize: '36px', fontWeight: 800, color: '#4b5058', marginTop: '6px' } }, card); s.innerHTML = T.rich(p.sub, RD); }
    const pills = p.pills ? T.pills(card, p.pills, true) : [];
    const stamp = stampEl(card, p.stamp || 'MEGA-DEAL', RD, 0, 0, p.stampSize || 64);
    stamp.style.right = '40px'; stamp.style.left = 'auto'; stamp.style.bottom = (p.stampBottom ?? 150) + 'px'; stamp.style.top = 'auto';
    const inAt = 0.25, arrowAt = p.arrowAt ?? 1.0, eatAt = p.eatAt ?? 1.7, numAt = p.valueAt ?? 2.4, pillsAt = p.pillsAt ?? 3.4, stampAt = p.stampAt ?? 4.2;
    ctx.cue('whoosh', 0, 0.8); ctx.cue('alert', 0.15, 0.45); ctx.cue('pop', inAt + 0.1, 0.5); ctx.cue('pop', inAt + 0.35, 0.5);
    ctx.cue('whoosh', arrowAt, 0.6); ctx.cue('whoosh-down', eatAt, 0.6); ctx.cue('impact', eatAt + 0.45, 0.6);
    T.countSfx(ctx, p.value || '43,9 Mrd. $', numAt, 1.1); ctx.cue('cash', numAt + 1.1, 0.6);
    T.pillSfx(ctx, pills.length, pillsAt, 0.18);
    ctx.cue('stamp', stampAt, 0.95);
    return (t) => {
      T.enter(card, t);
      const ph = (t * 1.6) % 1; dot.style.boxShadow = `0 0 0 ${ph * 12}px rgba(255,255,255,${0.6 * (1 - ph)})`;
      const kb = C.k(t, inAt, 0.45, 'back'), kt = C.k(t, inAt + 0.25, 0.45, 'back');
      const ke = C.k(t, eatAt, 0.55, 'in');
      buyer.style.transform = `scale(${Math.max(0, kb) * (1 + 0.08 * Math.sin(Math.min(1, C.k(t, eatAt + 0.45, 0.4)) * Math.PI))})`;
      target.style.transform = `translateX(${-ke * 544}px) scale(${Math.max(0, kt) * (1 - 0.75 * ke)}) rotate(${-ke * 25}deg)`;
      target.style.opacity = ke >= 1 ? 0 : 1;
      const ka = C.k(t, arrowAt, 0.35, 'back');
      arrow.style.opacity = t < eatAt + 0.2 ? C.k(t, arrowAt, 0.1) : Math.max(0, 1 - C.k(t, eatAt + 0.2, 0.25));
      arrow.style.transform = `translate(-50%,-50%) scale(${Math.max(0, ka)}) translateX(${Math.sin(t * 10) * 4 * (t > arrowAt && t < eatAt ? 1 : 0)}px)`;
      flash.style.opacity = Math.max(0, 0.85 - C.k(t, eatAt + 0.45, 0.35) * 0.85) * (t > eatAt + 0.45 ? 1 : 0);
      if (p.mergeName) { const m = t > eatAt + 0.45; buyer._nm.textContent = m ? p.mergeName : (C.brand(p.buyer).name || ''); buyer._nm.style.fontSize = m ? (p.mergeSize || 36) + 'px' : '44px'; if (p.mergeLabel) buyer._lb.textContent = m ? p.mergeLabel : (p.buyerLabel || 'KÄUFER'); if (m) { buyer.style.width = (p.mergeW || 420) + 'px'; } }
      num.style.opacity = C.k(t, numAt, 0.1);
      num.textContent = C.count(p.value || '43,9 Mrd. $', C.k(t, numAt, 1.1, 'out'));
      num.style.transform = `scale(${1 + 0.05 * Math.max(0, Math.sin((t - numAt - 1.1) * 6)) * (t > numAt + 1.1 && t < numAt + 1.7 ? 1 : 0)})`;
      pills.forEach((el, i) => (el.style.transform = `scale(${Math.max(0, C.k(t, pillsAt + i * 0.18, 0.32, 'back'))})`));
      const kS = C.k(t, stampAt, 0.35, 'back');
      stamp.style.opacity = C.k(t, stampAt, 0.1);
      stamp.style.transform = `scale(${Math.max(0, kS) * (1 + 0.8 * (1 - Math.min(1, kS)))}) rotate(-8deg)`;
      const shake = (t > eatAt + 0.45 && t < eatAt + 0.7) || (t > stampAt && t < stampAt + 0.3) ? Math.sin(t * 80) * 8 : 0;
      card.style.translate = `${shake}px 0`;
    };
  };

  // ---------------------------------------------------------- trCountdown ---
  // Ticking countdown hook: red live tag + brand, title, four clock tiles
  // (Tage/Std/Min/Sek) whose seconds run down live (with a tick each second
  // and a short card pulse), a progress bar burning down, a "fällt es?" line
  // with a strike-able target and a stamp. All inside the card.
  S.trCountdown = (st, p, ctx) => {
    const card = T.card(st, { pad: 42, ...p.card });
    const head = C.h('div', { class: 'ctr', style: { justifyContent: 'space-between', gap: '16px' } }, card);
    const tag = C.h('div', { style: { display: 'inline-flex', alignItems: 'center', gap: '12px', padding: '10px 22px', borderRadius: '14px', background: RD, color: '#fff', fontSize: '30px', fontWeight: 900, letterSpacing: '2px' } }, head);
    const dot = C.h('span', { style: { width: '16px', height: '16px', borderRadius: '50%', background: '#fff' } }, tag);
    tag.insertAdjacentHTML('beforeend', `<span>${p.tag || 'COUNTDOWN'}</span>`);
    if (p.brand) { const b = C.h('div', { class: 'ctr', style: { gap: '12px' } }, head); C.chip(p.brand, 64, b); C.h('div', { style: { fontSize: '34px', fontWeight: 900, color: INK } }, b, p.name || C.brand(p.brand).name); }
    const hl = C.h('div', { style: { fontSize: (p.size || 64) + 'px', fontWeight: 900, color: INK, letterSpacing: '-1.5px', lineHeight: 1.06, margin: '20px 0 24px' } }, card);
    hl.innerHTML = T.rich(p.title || '', RD);
    const clock = C.h('div', { style: { display: 'grid', gridTemplateColumns: 'repeat(4,1fr)', gap: '16px' } }, card); clock.dataset.own = 1;
    const labs = p.labels || ['TAGE', 'STD', 'MIN', 'SEK'];
    const tiles = labs.map((l) => {
      const d = C.h('div', { style: { borderRadius: '26px', background: INK, padding: '20px 0 14px', textAlign: 'center', boxShadow: 'inset 0 -10px 0 rgba(255,255,255,.06)' } }, clock);
      const n = C.h('div', { style: { fontSize: '118px', fontWeight: 900, color: '#fff', lineHeight: 1, fontVariantNumeric: 'tabular-nums', letterSpacing: '-2px' } }, d, '00');
      C.h('div', { style: { fontSize: '24px', fontWeight: 800, color: '#9aa0a8', letterSpacing: '3px', marginTop: '8px' } }, d, l);
      return { d, n };
    });
    const track = C.h('div', { style: { height: '22px', borderRadius: '11px', background: '#e6e8eb', marginTop: '22px', overflow: 'hidden' } }, card);
    const fill = C.h('div', { style: { height: '100%', width: '100%', borderRadius: '11px', background: `linear-gradient(90deg, ${RD}, #ff8a3d)` } }, track);
    const ev = C.h('div', { class: 'ctr', style: { justifyContent: 'space-between', fontSize: '30px', fontWeight: 800, color: '#4b5058', marginTop: '12px' } }, card);
    ev.innerHTML = `<span>${p.from || 'Heute'}</span><span style="color:${RD}">${p.to || 'Donnerstag'}</span>`;
    let q;
    if (p.question) { q = C.h('div', { style: { fontSize: (p.qSize || 52) + 'px', fontWeight: 900, color: INK, marginTop: '20px', letterSpacing: '-1px', opacity: 0 } }, card); q.innerHTML = T.rich(p.question, RD); }
    if (p.stampRow) C.h('div', { style: { height: (p.stampRow === true ? 110 : p.stampRow) + 'px' } }, card);
    const stamp = stampEl(card, p.stamp || 'SCHICKSALSTAG', RD, 0, 0, p.stampSize || 64);
    stamp.style.right = '44px'; stamp.style.left = 'auto';
    if (p.stampRow) { stamp.style.top = 'auto'; stamp.style.bottom = '34px'; stamp.style.right = 'auto'; stamp.style.left = '50%'; stamp.style.marginLeft = '-' + (p.stampHalf || 190) + 'px'; } else stamp.style.top = (p.stampTop ?? 150) + 'px';
    const start = (p.start || [2, 9, 14, 37]).slice(), speed = p.speed ?? 1;
    const total0 = ((start[0] * 24 + start[1]) * 60 + start[2]) * 60 + start[3];
    const qAt = p.questionAt ?? 2.4, stampAt = p.stampAt ?? 3.6;
    ctx.cue('whoosh', 0, 0.8); ctx.cue('alert', 0.2, 0.45);
    const fastTo = p.fastTo, fAt = p.fastAt ?? 0.6, fDur = p.fastDur ?? 3;
    if (fastTo != null) { for (let s = fAt; s < fAt + fDur; s += 0.14) ctx.cue('tick', s, 0.4); ctx.cue('alert', fAt + fDur, 0.5); }
    else for (let s = 1; s < (p.dur || 6); s += 1 / speed) ctx.cue('tick', s, 0.55);
    if (q) { ctx.cue('whoosh', qAt - 0.1, 0.4); ctx.cue('pop', qAt, 0.5); }
    ctx.cue('stamp', stampAt, 0.95); ctx.cue('downer', stampAt + 0.1, 0.35);
    const pad = (v) => String(Math.max(0, Math.floor(v))).padStart(2, '0');
    return (t) => {
      T.enter(card, t);
      const ph = (t * 1.6) % 1; dot.style.boxShadow = `0 0 0 ${ph * 12}px rgba(255,255,255,${0.6 * (1 - ph)})`;
      const left = fastTo != null ? Math.round(total0 - (total0 - fastTo) * C.k(t, fAt, fDur, 'inOut')) : total0 - Math.floor(Math.max(0, t - 0.3) * speed);
      const over = fastTo != null && t >= fAt + fDur;
      const v = [Math.floor(left / 86400), Math.floor(left / 3600) % 24, Math.floor(left / 60) % 60, left % 60];
      tiles.forEach((o, i) => {
        o.n.textContent = pad(v[i]);
        o.d.style.transform = `scale(${Math.max(0, C.k(t, 0.25 + i * 0.1, 0.4, 'back'))})`;
      });
      const fr = (t * (fastTo != null ? 7 : speed)) % 1, beat = fr < 0.15 ? 1 - fr / 0.15 : 0;
      if (fastTo != null) {
        const blink = over && Math.floor(t * 4) % 2 === 0;
        tiles.forEach((o) => { o.d.style.background = over ? (blink ? RD : INK) : INK; });
        if (!over) { tiles[3].d.style.background = beat > 0 && t > fAt ? RD : INK; }
        tiles[0].n.style.transform = `scale(${over ? 1 : 1 + 0.06 * beat})`;
        fill.style.width = `${100 * (left / total0)}%`;
      } else {
        tiles[3].d.style.background = beat > 0 && t > 0.6 ? RD : INK;
        tiles[3].n.style.transform = `scale(${1 + 0.08 * beat})`;
        fill.style.width = `${100 - 22 * C.k(t, 0.4, 5, 'out')}%`;
      }
      if (q) { q.style.opacity = C.k(t, qAt, 0.15); q.style.transform = `translateY(${(1 - C.k(t, qAt, 0.35, 'out')) * 30}px)`; }
      const kS = C.k(t, stampAt, 0.35, 'back');
      stamp.style.opacity = C.k(t, stampAt, 0.1);
      stamp.style.transform = `scale(${Math.max(0, kS) * (1 + 0.8 * (1 - Math.min(1, kS)))}) rotate(-8deg)`;
      const shake = t > stampAt && t < stampAt + 0.3 ? Math.sin(t * 80) * 8 : 0;
      card.style.translate = `${shake}px 0`;
    };
  };

  // ------------------------------------------------------------- trTariff ---
  // Breaking-news hook with a friendly cartoon politician (blond swoosh,
  // dark suit, long red tie) who pops up and slams a sign ("ZÖLLE bis
  // 20 %") into frame, while a wall screen draws a red crash line and a
  // red % badge pops. Stamp + news ticker. Everything stays in the stage.
  S.trTariff = (st, p, ctx) => {
    const card = T.card(st, { pad: 40, ...p.card });
    const head = C.h('div', { class: 'ctr', style: { justifyContent: 'space-between', gap: '16px' } }, card);
    const tag = C.h('div', { style: { display: 'inline-flex', alignItems: 'center', gap: '12px', padding: '10px 22px', borderRadius: '14px', background: RD, color: '#fff', fontSize: '32px', fontWeight: 900, letterSpacing: '2px' } }, head);
    const dot = C.h('span', { style: { width: '16px', height: '16px', borderRadius: '50%', background: '#fff' } }, tag);
    tag.insertAdjacentHTML('beforeend', `<span>${p.tag || 'BREAKING NEWS'}</span>`);
    if (p.flag) C.h('div', { style: { fontSize: '30px', fontWeight: 900, color: INK } }, head, p.flag);
    const hl = C.h('div', { style: { fontSize: (p.size || 66) + 'px', fontWeight: 900, color: INK, letterSpacing: '-1.5px', lineHeight: 1.06, margin: '20px 0 22px' } }, card);
    hl.innerHTML = T.rich(p.title || '', RD);
    const SH = p.stageH || 560;
    const stage = C.h('div', { style: { position: 'relative', height: SH + 'px', borderRadius: '30px', overflow: 'hidden', background: 'linear-gradient(180deg,#eef1f7 0%,#e2e7f1 75%,#d5dbe8 100%)' } }, card);
    stage.dataset.own = 1;
    C.h('div', { style: { position: 'absolute', left: 0, right: 0, bottom: 0, height: '80px', background: '#c9d1e0' } }, stage);
    // wall screen with crash line
    const scr = C.h('div', { style: { position: 'absolute', right: '28px', top: '150px', width: '330px', height: '230px', borderRadius: '20px', background: INK, boxShadow: '0 10px 24px rgba(0,0,0,.18)', overflow: 'hidden' } }, stage);
    C.h('div', { style: { position: 'absolute', left: '18px', bottom: '12px', fontSize: '24px', fontWeight: 900, color: '#9aa0a8', letterSpacing: '2px' } }, scr, p.screen || 'NASDAQ');
    const pts = [[10, 40], [45, 52], [80, 44], [115, 70], [150, 62], [185, 100], [220, 92], [255, 140], [290, 175], [320, 205]];
    scr.insertAdjacentHTML('beforeend', `<svg viewBox="0 0 330 230" width="330" height="230" style="position:absolute;left:0;top:0"><polyline class="ln" points="${pts.map((q) => q.join(',')).join(' ')}" fill="none" stroke="${RD}" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/></svg>`);
    const ln = scr.querySelector('.ln'); const L = 520; ln.style.strokeDasharray = L; ln.style.strokeDashoffset = L;
    const badge = C.h('div', { style: { position: 'absolute', right: '40px', top: '96px', padding: '10px 20px', borderRadius: '18px', background: RD, color: '#fff', fontSize: (p.badgeSize || 64) + 'px', fontWeight: 900, letterSpacing: '-1px', boxShadow: '0 10px 24px rgba(229,57,47,.35)', opacity: 0, transformOrigin: '100% 0' } }, stage, '');
    // cartoon figure (original drawing, friendly caricature)
    const fig = C.h('div', { style: { position: 'absolute', left: '40px', bottom: '30px', width: '300px', height: '470px' } }, stage);
    fig.innerHTML = `<svg viewBox="0 0 300 470" width="300" height="470" style="overflow:visible">
      <ellipse cx="150" cy="462" rx="100" ry="10" fill="rgba(0,0,0,.12)"/>
      <rect x="108" y="336" width="38" height="112" rx="14" fill="#1c2a4a"/><rect x="154" y="336" width="38" height="112" rx="14" fill="#1c2a4a"/>
      <ellipse cx="122" cy="450" rx="30" ry="12" fill="#0e0f12"/><ellipse cx="180" cy="450" rx="30" ry="12" fill="#0e0f12"/>
      <g class="armL"><path d="M86 232 Q58 270 66 330" stroke="#1c2a4a" stroke-width="36" stroke-linecap="round" fill="none"/><circle cx="66" cy="340" r="18" fill="#f2b27c"/></g>
      <path d="M80 222 Q150 194 220 222 L232 350 Q150 366 68 350 Z" fill="#1c2a4a"/>
      <path d="M124 206 L150 250 L176 206 Z" fill="#fff"/>
      <path d="M143 214 L157 214 L162 236 L156 330 L150 342 L144 330 L138 236 Z" fill="#d7261e"/>
      <path d="M122 208 L98 236 L116 254 L142 248 Z" fill="#26375e"/><path d="M178 208 L202 236 L184 254 L158 248 Z" fill="#26375e"/>
      <circle cx="190" cy="262" r="6" fill="#c9d1e0"/>
      <g class="armR"><path d="M214 228 Q252 190 268 120" stroke="#1c2a4a" stroke-width="36" stroke-linecap="round" fill="none"/><circle cx="270" cy="108" r="20" fill="#f2b27c"/></g>
      <rect x="132" y="178" width="36" height="34" rx="10" fill="#e8a36d"/>
      <g class="head">
        <ellipse cx="70" cy="122" rx="14" ry="20" fill="#e8a36d"/><ellipse cx="230" cy="122" rx="14" ry="20" fill="#e8a36d"/>
        <ellipse cx="150" cy="118" rx="80" ry="84" fill="#f2b27c"/>
        <path d="M66 104 Q60 40 128 30 Q206 18 238 70 Q248 92 236 104 Q220 74 176 70 Q206 58 196 46 Q160 70 104 72 Q80 78 74 110 Z" fill="#f3d27a"/>
        <path d="M96 52 Q150 22 214 52" stroke="#e6bd55" stroke-width="6" fill="none" stroke-linecap="round"/>
        <path d="M98 100 Q118 90 138 98" stroke="#e6bd55" stroke-width="8" stroke-linecap="round" fill="none"/><path d="M162 98 Q182 90 202 100" stroke="#e6bd55" stroke-width="8" stroke-linecap="round" fill="none"/>
        <ellipse cx="118" cy="120" rx="10" ry="8" fill="#fff"/><ellipse cx="182" cy="120" rx="10" ry="8" fill="#fff"/>
        <circle cx="120" cy="121" r="5" fill="#2b4a8a"/><circle cx="184" cy="121" r="5" fill="#2b4a8a"/>
        <path d="M146 126 Q140 150 152 154" stroke="#d98f5c" stroke-width="5" fill="none" stroke-linecap="round"/>
        <ellipse cx="100" cy="150" rx="14" ry="8" fill="rgba(229,57,47,.18)"/><ellipse cx="200" cy="150" rx="14" ry="8" fill="rgba(229,57,47,.18)"/>
        <ellipse class="mouth" cx="150" cy="172" rx="16" ry="12" fill="#7a2a24"/>
      </g></svg>`;
    const armR = fig.querySelector('.armR'), headG = fig.querySelector('.head'), mouth = fig.querySelector('.mouth');
    [armR, headG].forEach((g) => (g.style.transformBox = 'view-box'));
    armR.style.transformOrigin = '214px 228px'; headG.style.transformOrigin = '150px 196px';
    // sign
    const sign = C.h('div', { style: { position: 'absolute', left: '268px', top: '24px', padding: '16px 26px', borderRadius: '20px', background: '#fff', border: `8px solid ${RD}`, textAlign: 'center', boxShadow: '0 12px 26px rgba(0,0,0,.18)', transformOrigin: '0 100%', opacity: 0 } }, stage);
    C.h('div', { style: { fontSize: '30px', fontWeight: 900, color: INK, letterSpacing: '3px' } }, sign, p.signTop || 'ZÖLLE');
    C.h('div', { style: { fontSize: '68px', fontWeight: 900, color: RD, letterSpacing: '-2px', lineHeight: 1 } }, sign, p.sign || 'bis 20 %');
    const stamp = stampEl(stage, p.stamp || 'ZOLL-HAMMER', RD, 0, 0, p.stampSize || 58);
    stamp.style.left = '50%'; stamp.style.top = (p.stampY || 86) + '%'; stamp.style.borderWidth = '7px';
    const tk = C.h('div', { style: { position: 'relative', marginTop: '22px', height: '64px', borderRadius: '16px', overflow: 'hidden', background: INK } }, card);
    const tkIn = C.h('div', { style: { position: 'absolute', left: 0, top: 0, height: '64px', lineHeight: '64px', whiteSpace: 'nowrap', color: '#fff', fontSize: '30px', fontWeight: 800 } }, tk);
    const tkt = (p.ticker || ['USA kündigen neue Zölle an']).map((s) => `<span style="color:#ff5a4f">+++</span> ${s} `).join('');
    tkIn.innerHTML = tkt + tkt + tkt;
    const figAt = p.figAt ?? 0.35, signAt = p.signAt ?? 1.1, chartAt = p.chartAt ?? 1.8, badgeAt = p.badgeAt ?? 2.8, stampAt = p.stampAt ?? 3.6;
    ctx.cue('whoosh', 0, 0.8); ctx.cue('alert', 0.15, 0.45); ctx.cue('pop', figAt + 0.1, 0.6); ctx.cue('whoosh-down', signAt - 0.05, 0.5); ctx.cue('impact', signAt + 0.25, 0.65);
    ctx.cue('downer', chartAt, 0.5); ctx.cue('error', badgeAt, 0.45); ctx.cue('pop', badgeAt + 0.05, 0.5); ctx.cue('stamp', stampAt, 0.95);
    return (t) => {
      T.enter(card, t);
      const ph = (t * 1.6) % 1; dot.style.boxShadow = `0 0 0 ${ph * 12}px rgba(255,255,255,${0.6 * (1 - ph)})`;
      tkIn.style.transform = `translateX(${-((t * 170) % (tkIn.scrollWidth / 3 || 900))}px)`;
      const kf = C.k(t, figAt, 0.5, 'back');
      fig.style.transform = `translateY(${(1 - Math.min(1, Math.max(0, kf))) * 480}px)`;
      const talk = t > figAt + 0.4 ? Math.abs(Math.sin(t * 11)) : 0.3;
      mouth.setAttribute('ry', 6 + 10 * talk);
      headG.style.transform = `rotate(${Math.sin(t * 3.2) * 4}deg)`;
      const ks = C.k(t, signAt, 0.35, 'back');
      sign.style.opacity = C.k(t, signAt, 0.08);
      sign.style.transform = `translateY(${(1 - Math.min(1, ks)) * -200}px) rotate(${-6 + Math.sin(t * 4) * 3 * (t > signAt + 0.4 ? 1 : 0)}deg)`;
      armR.style.transform = `rotate(${t > signAt + 0.4 ? Math.sin(t * 4) * 4 : 0}deg)`;
      ln.style.strokeDashoffset = L * (1 - C.k(t, chartAt, 1.0, 'out'));
      const kb = C.k(t, badgeAt, 0.35, 'back');
      badge.style.opacity = C.k(t, badgeAt, 0.1); badge.style.transform = `scale(${Math.max(0, kb)}) rotate(4deg)`;
      badge.textContent = C.count(p.badge || '−4 %', C.k(t, badgeAt, 0.6, 'out'));
      const kS = C.k(t, stampAt, 0.35, 'back');
      stamp.style.opacity = C.k(t, stampAt, 0.1);
      stamp.style.transform = `translate(-50%, -50%) scale(${Math.max(0, kS) * (1 + 0.8 * (1 - Math.min(1, kS)))}) rotate(-7deg)`;
      const shake = (t > signAt + 0.25 && t < signAt + 0.5) || (t > stampAt && t < stampAt + 0.3) ? Math.sin(t * 80) * 8 : 0;
      card.style.translate = `${shake}px 0`;
    };
  };

  // ----------------------------------------------------------- trDossier ---
  // "Leaked files" hook: red tag, title, a manila folder stamped
  // VERTRAULICH opens, a document slides out, rows type in one by one,
  // a marker highlights the total, then a big number + stamp. All inside.
  S.trDossier = (st, p, ctx) => {
    const card = T.card(st, { pad: 40, ...p.card });
    const head = C.h('div', { class: 'ctr', style: { justifyContent: 'space-between', gap: '16px' } }, card);
    const tag = C.h('div', { style: { display: 'inline-flex', alignItems: 'center', gap: '12px', padding: '10px 22px', borderRadius: '14px', background: RD, color: '#fff', fontSize: '30px', fontWeight: 900, letterSpacing: '2px' } }, head);
    const dot = C.h('span', { style: { width: '16px', height: '16px', borderRadius: '50%', background: '#fff' } }, tag);
    tag.insertAdjacentHTML('beforeend', `<span>${p.tag || 'EXKLUSIV'}</span>`);
    if (p.brand) { const b = C.h('div', { class: 'ctr', style: { gap: '12px' } }, head); C.chip(p.brand, 60, b); C.h('div', { style: { fontSize: '32px', fontWeight: 900, color: INK } }, b, p.name || C.brand(p.brand).name); }
    const hl = C.h('div', { style: { fontSize: (p.size || 62) + 'px', fontWeight: 900, color: INK, letterSpacing: '-1.5px', lineHeight: 1.06, margin: '18px 0 20px' } }, card);
    hl.innerHTML = T.rich(p.title || '', RD);
    const SH = p.stageH || 540;
    const stage = C.h('div', { style: { position: 'relative', height: SH + 'px', borderRadius: '30px', overflow: 'hidden', background: 'linear-gradient(180deg,#f3efe6,#e9e2d2)' } }, card);
    stage.dataset.own = 1;
    const back = C.h('div', { style: { position: 'absolute', left: '60px', right: '60px', bottom: '24px', height: '300px', borderRadius: '18px', background: '#d9a441' } }, stage);
    C.h('div', { style: { position: 'absolute', left: '0', top: '-26px', width: '220px', height: '40px', borderRadius: '14px 14px 0 0', background: '#d9a441' } }, back);
    const doc = C.h('div', { style: { position: 'absolute', left: '100px', right: '100px', bottom: '40px', height: (SH - 70) + 'px', borderRadius: '14px', background: '#fff', boxShadow: '0 10px 26px rgba(0,0,0,.15)', padding: '26px 30px', boxSizing: 'border-box' } }, stage);
    C.h('div', { style: { fontSize: '22px', fontWeight: 900, color: '#8b9099', letterSpacing: '3px', marginBottom: '14px' } }, doc, p.docTitle || 'KREDITREGISTER · AUSZUG');
    const rows = (p.rows || []).map((r, i) => {
      const d = C.h('div', { class: 'ctr', style: { position: 'relative', justifyContent: 'space-between', padding: '9px 10px', borderBottom: '2px dashed #e3e5e8', fontSize: '28px', fontWeight: 800, color: INK, opacity: 0 } }, doc);
      const mk = C.h('div', { style: { position: 'absolute', left: '-4px', top: '4px', bottom: '4px', width: '0%', background: 'rgba(255,214,0,.55)', borderRadius: '6px' } }, d);
      C.h('span', { style: { position: 'relative' } }, d, r.l); C.h('span', { style: { position: 'relative', color: r.red ? RD : INK } }, d, r.r || '');
      return { d, mk, hl: !!r.hl };
    });
    const front = C.h('div', { style: { position: 'absolute', left: '60px', right: '60px', bottom: '24px', height: '230px', borderRadius: '18px', background: '#e8b84f', boxShadow: '0 -6px 16px rgba(0,0,0,.10)', transformOrigin: '50% 100%' } }, stage);
    const conf = C.h('div', { style: { position: 'absolute', left: '50%', top: '50%', transform: 'translate(-50%,-50%) rotate(-8deg)', padding: '8px 22px', border: `6px solid ${RD}`, borderRadius: '12px', color: RD, fontSize: '46px', fontWeight: 900, letterSpacing: '3px', whiteSpace: 'nowrap' } }, front, p.secret || 'VERTRAULICH');
    const num = C.h('div', { style: { fontSize: (p.valueSize || 140) + 'px', fontWeight: 900, color: p.valueColor ? C.color(p.valueColor) : RD, letterSpacing: '-4px', lineHeight: 1.05, marginTop: '16px', whiteSpace: 'nowrap', opacity: 0 } }, card, '');
    if (p.sub) { const s = C.h('div', { style: { fontSize: '34px', fontWeight: 800, color: '#4b5058', marginTop: '4px' } }, card); s.innerHTML = T.rich(p.sub, RD); }
    const stamp = stampEl(card, p.stamp || 'LEAK', RD, 0, 0, p.stampSize || 66);
    stamp.style.right = '44px'; stamp.style.left = 'auto'; stamp.style.bottom = (p.stampBottom ?? 60) + 'px'; stamp.style.top = 'auto';
    const openAt = p.openAt ?? 0.9, rowAt = p.rowAt ?? 1.6, rowStep = p.rowStep ?? 0.32, hlAt = p.hlAt ?? rowAt + rows.length * rowStep + 0.2, numAt = p.valueAt ?? hlAt + 0.7, stampAt = p.stampAt ?? numAt + 1.2;
    ctx.cue('whoosh', 0, 0.8); ctx.cue('alert', 0.15, 0.4); ctx.cue('stamp', 0.45, 0.6); ctx.cue('whoosh', openAt, 0.6);
    rows.forEach((_, i) => ctx.cue('tick', rowAt + i * rowStep, 0.6));
    ctx.cue('marker', hlAt, 0.6); T.countSfx(ctx, p.value || '300 Mio. $', numAt, 1.0); ctx.cue('stamp', stampAt, 0.95);
    return (t) => {
      T.enter(card, t);
      const ph = (t * 1.6) % 1; dot.style.boxShadow = `0 0 0 ${ph * 12}px rgba(255,255,255,${0.6 * (1 - ph)})`;
      const kc = C.k(t, 0.45, 0.3, 'back'); conf.style.transform = `translate(-50%,-50%) rotate(-8deg) scale(${t < 0.45 ? 0 : Math.max(0, kc) * (1 + 0.6 * (1 - Math.min(1, kc)))})`;
      const ko = C.k(t, openAt, 0.6, 'out');
      front.style.transform = `perspective(900px) rotateX(${ko * 62}deg)`; front.style.opacity = 1 - ko * 0.15;
      doc.style.transform = `translateY(${(1 - C.k(t, openAt + 0.1, 0.6, 'out')) * 330}px)`;
      rows.forEach((o, i) => { const k = C.k(t, rowAt + i * rowStep, 0.25); o.d.style.opacity = k; o.d.style.transform = `translateX(${(1 - k) * -20}px)`; if (o.hl) o.mk.style.width = 100 * C.k(t, hlAt, 0.45, 'out') + '%'; });
      num.style.opacity = C.k(t, numAt, 0.1); num.textContent = C.count(p.value || '300 Mio. $', C.k(t, numAt, 1.0, 'out'));
      const kS = C.k(t, stampAt, 0.35, 'back');
      stamp.style.opacity = C.k(t, stampAt, 0.1);
      stamp.style.transform = `scale(${Math.max(0, kS) * (1 + 0.8 * (1 - Math.min(1, kS)))}) rotate(-8deg)`;
      const shake = t > stampAt && t < stampAt + 0.3 ? Math.sin(t * 80) * 8 : 0;
      card.style.translate = `${shake}px 0`;
    };
  };

  // ------------------------------------------------------------- trDrain ---
  // Hook card for "money gone": live tag, title, a huge red number that
  // counts up while the card trembles, banknotes falling through the card,
  // an optional value bar draining from green to red, and a stamp.
  S.trDrain = (st, p, ctx) => {
    const card = T.card(st, { pad: 44, ...p.card });
    card.style.overflow = 'hidden';
    const rain = C.h('div', { style: { position: 'absolute', inset: 0, pointerEvents: 'none' } }, card); rain.dataset.own = 1;
    const UP = !!p.up, TC = UP ? G : RD;
    const notes = [...Array(p.notes ?? 8)].map((_, i) => ({ el: C.h('div', { style: { position: 'absolute', left: 4 + C.rand(i * 7 + 1) * 88 + '%', top: 0, fontSize: 40 + C.rand(i + 3) * 30 + 'px', opacity: 0 } }, rain, p.note || (UP ? '🚀' : '💸')), sp: 0.55 + C.rand(i * 3) * 0.5, ph: C.rand(i * 11), rot: (C.rand(i) - 0.5) * 90 }));
    const I = p.intro ? (p.intro.dur ?? 2.6) : 0;
    const head = C.h('div', { class: 'ctr', style: { position: 'relative', justifyContent: 'flex-start', gap: '18px' } }, card);
    let chip;
    if (p.brand) { chip = C.chip(p.brand, 96, head); C.h('div', { style: { fontSize: '52px', fontWeight: 900, color: INK, letterSpacing: '-1px', flex: 1 } }, head, p.name || C.brand(p.brand).name); }
    const tag = C.h('div', { style: { display: 'inline-flex', alignItems: 'center', gap: '10px', padding: '10px 20px', borderRadius: '14px', background: TC, color: '#fff', fontSize: '28px', fontWeight: 900, letterSpacing: '1px' } }, head);
    const dot = C.h('span', { style: { width: '14px', height: '14px', borderRadius: '50%', background: '#fff' } }, tag);
    tag.insertAdjacentHTML('beforeend', `<span>${p.tag || 'ALARM'}</span>`);
    C.h('div', { style: { position: 'relative', fontSize: (p.titleSize || 58) + 'px', fontWeight: 900, color: INK, letterSpacing: '-1px', lineHeight: 1.1, margin: '22px 0 4px' } }, card, T.rich(p.title || '', TC));
    const num = C.h('div', { style: { position: 'relative', fontSize: (p.size || 160) + 'px', fontWeight: 900, color: TC, lineHeight: 1.08, letterSpacing: '-4px', whiteSpace: 'nowrap', transformOrigin: '0 50%' } }, card, '');
    let fill, lab;
    if (p.bar !== false) {
      const track = C.h('div', { style: { position: 'relative', height: '36px', borderRadius: '18px', background: '#e6e8eb', marginTop: '22px', overflow: 'hidden' } }, card);
      fill = C.h('div', { style: { height: '100%', width: '100%', borderRadius: '18px', background: CHK } }, track);
      lab = C.h('div', { class: 'ctr', style: { position: 'relative', justifyContent: 'space-between', fontSize: '30px', fontWeight: 800, color: '#4b5058', marginTop: '12px' } }, card);
      lab.innerHTML = `<span>${p.barFrom || ''}</span><span style="color:${TC}">${p.barTo || ''}</span>`;
    }
    const sub = C.h('div', { style: { position: 'relative', fontSize: '36px', fontWeight: 800, color: '#4b5058', marginTop: '18px', marginBottom: '160px' } }, card, T.rich(p.sub || '', TC));
    sub.dataset.own = 1;
    const stamp = stampEl(card, p.stamp || 'WEG', TC, 0, 0, p.stampSize || 84);
    stamp.style.left = p.stampX || '50%'; stamp.style.top = p.stampY || '89%'; stamp.style.borderWidth = '7px';
    // Optional first phase: a full-card "BREAKING NEWS" panel that owns the
    // focus, then lifts away to reveal the drain underneath.
    let ov, ovTag, ovDot, ovTxt, ovSub;
    if (p.intro) {
      ov = C.h('div', { class: 'ctr', style: { position: 'absolute', inset: 0, flexDirection: 'column', gap: '22px', background: 'linear-gradient(180deg,#ffffff,#f3f5f8)', borderRadius: '46px', padding: '40px', textAlign: 'center', zIndex: 5 } }, card); ov.dataset.own = 1;
      ovTag = C.h('div', { style: { display: 'inline-flex', alignItems: 'center', gap: '14px', padding: '14px 30px', borderRadius: '18px', background: p.intro.green ? G : RD, color: '#fff', fontSize: '46px', fontWeight: 900, letterSpacing: '2px' } }, ov);
      ovDot = C.h('span', { style: { width: '20px', height: '20px', borderRadius: '50%', background: '#fff' } }, ovTag);
      ovTag.insertAdjacentHTML('beforeend', `<span>${p.intro.tag || 'BREAKING NEWS'}</span>`);
      ovTxt = C.h('div', { style: { fontSize: (p.intro.size || 92) + 'px', fontWeight: 900, color: INK, letterSpacing: '-3px', lineHeight: 1.05 } }, ov, T.rich(p.intro.text || '', p.intro.green === false ? RD : G));
      ovSub = C.h('div', { style: { padding: '12px 28px', borderRadius: '30px', background: p.intro.green === false ? '#fde6e3' : '#ddf4e8', color: p.intro.green === false ? RD : G, fontSize: '38px', fontWeight: 900 } }, ov, p.intro.sub || '');
      ctx.cue('alert', 0.2, 0.5); ctx.cue('pop', 0.55, 0.6); ctx.cue('success', 1.0, 0.45); ctx.cue('whoosh', I - 0.25, 0.7);
    }
    const at = I + (p.at ?? 0.4), dur = p.countDur ?? 1.6, stampAt = p.stampAt != null ? I + p.stampAt : at + dur + 0.25;
    ctx.cue('whoosh', 0, 0.8); if (!p.intro) ctx.cue('alert', 0.25, 0.4); ctx.cue(UP ? 'whoosh' : 'whoosh-down', at, 0.5);
    for (let i = 0; i < 7; i++) ctx.cue('tick', at + dur * Math.pow(i / 7, 1.5), 0.42);
    ctx.cue('impact', at + dur, 0.5); ctx.cue('stamp', stampAt, 0.95); ctx.cue(UP ? 'cash' : 'downer', stampAt + 0.1, UP ? 0.6 : 0.4); if (UP) ctx.cue('riser', at, 0.35);
    return (t) => {
      T.enter(card, t);
      const ph = (t * 1.6) % 1; dot.style.boxShadow = `0 0 0 ${ph * 12}px rgba(255,255,255,${0.6 * (1 - ph)})`;
      if (chip) chip.style.transform = `scale(${Math.max(0, C.k(t, I + 0.1, 0.45, 'back')) * (1 + Math.sin(t * 3) * 0.03)})`;
      if (ov) {
        ovDot.style.boxShadow = `0 0 0 ${ph * 16}px rgba(255,255,255,${0.6 * (1 - ph)})`;
        ovTag.style.transform = `scale(${Math.max(0, C.k(t, 0.2, 0.4, 'back')) * (1 + Math.sin(t * 6) * 0.02)})`;
        const kt = C.k(t, 0.5, 0.5, 'back'); ovTxt.style.opacity = C.k(t, 0.5, 0.15); ovTxt.style.transform = `scale(${0.8 + 0.2 * Math.max(0, kt)})`;
        ovSub.style.transform = `scale(${Math.max(0, C.k(t, 1.0, 0.4, 'back'))})`;
        const out = C.k(t, I - 0.3, 0.4, 'inOut'); ov.style.transform = `translateY(${-out * 105}%)`; ov.style.opacity = 1 - 0.2 * out;
      }
      const k = C.k(t, at, dur, 'out');
      num.textContent = countable(p.value) ? C.count(p.value, k) : p.value;
      const run = t > at && t < at + dur ? 1 : 0;
      num.style.transform = `translate(${run * (C.rand(Math.floor(t * 40)) - 0.5) * 10}px, 0) scale(${1 + 0.06 * Math.sin(Math.PI * C.k(t, at + dur - 0.05, 0.35))})`;
      if (fill) { const d = UP ? (p.fillFrom ?? 0.3) + (1 - (p.fillFrom ?? 0.3)) * k : 1 - (1 - (p.drainTo ?? 0.71)) * k; fill.style.width = d * 100 + '%'; fill.style.background = UP ? (k > 0.35 ? CHK : '#c5c9cf') : (k > 0.35 ? RD : CHK); lab.style.opacity = C.k(t, at + 0.2, 0.3); }
      const H = card.offsetHeight;
      notes.forEach((n, i) => { const q = ((t * n.sp * 0.45 + n.ph) % 1); n.el.style.opacity = C.k(t, at, 0.3) * 0.3 * Math.sin(Math.PI * q); n.el.style.transform = `translateY(${UP ? H + 20 - q * (H + 80) : q * (H + 80) - 60}px) rotate(${n.rot + t * 40 * (i % 2 ? 1 : -1)}deg)`; });
      sub.style.opacity = C.k(t, at + dur, 0.3);
      const kS = C.k(t, stampAt, 0.35, 'back');
      stamp.style.opacity = C.k(t, stampAt, 0.1);
      stamp.style.transform = `translate(-50%, -50%) scale(${Math.max(0, kS) * (1 + 0.8 * (1 - Math.min(1, kS))) * (1 + Math.sin(t * 3) * 0.012)}) rotate(-7deg)`;
      const shake = t > stampAt && t < stampAt + 0.3 ? Math.sin(t * 80) * 9 * (stampAt + 0.3 - t) / 0.3 : 0;
      card.style.translate = `${shake}px 0`;
    };
  };

  // ------------------------------------------------------------ trLaunch ---
  // Product-launch hook: big Trade Republic logo tile, pulsing "NEUE
  // FUNKTION" tag, headline, a mini toggle that switches on, pills and a
  // question stamp.
  S.trLaunch = (st, p, ctx) => {
    const card = T.card(st, { pad: 44, ...p.card });
    const head = C.h('div', { class: 'ctr', style: { justifyContent: 'flex-start', gap: '24px' } }, card);
    const logo = C.h('div', { class: 'ctr', style: { width: '150px', height: '150px', borderRadius: '40px', background: INK, flex: 'none' } }, head);
    logo.innerHTML = `<svg width="96" height="72" viewBox="0 0 40 30"><path d="M2 7 C10 1 18 13 27 7 C31 4 35 4 38 6 L38 25 C35 23 31 23 27 26 C18 32 10 20 2 26 Z" fill="#fff"/></svg>`;
    const hn = C.h('div', {}, head);
    C.h('div', { style: { fontSize: '60px', fontWeight: 900, color: INK, letterSpacing: '-2px', lineHeight: 1 } }, hn, p.brandName || 'Trade Republic');
    const tag = C.h('div', { style: { display: 'inline-flex', alignItems: 'center', gap: '10px', marginTop: '12px', padding: '10px 20px', borderRadius: '14px', background: RD, color: '#fff', fontSize: '30px', fontWeight: 900, letterSpacing: '1px' } }, hn);
    const dot = C.h('span', { style: { width: '14px', height: '14px', borderRadius: '50%', background: '#fff' } }, tag);
    tag.insertAdjacentHTML('beforeend', `<span>${p.tag || 'NEUE FUNKTION'}</span>`);
    const row = C.h('div', { class: 'ctr', style: { justifyContent: 'space-between', gap: '24px', marginTop: '30px', padding: '26px 30px', borderRadius: '30px', background: '#f2f3f5' } }, card);
    const ttl = C.h('div', { style: { fontSize: (p.size || 58) + 'px', fontWeight: 900, color: INK, letterSpacing: '-1px', lineHeight: 1.08 } }, row, T.rich(p.title || '', GL));
    const sw = C.h('div', { style: { position: 'relative', width: '150px', height: '84px', borderRadius: '42px', background: '#c5c9cf', flex: 'none' } }, row);
    const knob = C.h('div', { style: { position: 'absolute', top: '7px', left: '7px', width: '70px', height: '70px', borderRadius: '50%', background: '#fff', boxShadow: '0 4px 10px rgba(0,0,0,.2)' } }, sw);
    const pills = p.pills ? T.pills(card, p.pills) : [];
    if (pills.length) pills[0].parentNode.style.marginBottom = '130px';
    const stamp = stampEl(card, p.stamp || 'LOHNT SICH DAS?', RD, 0, 0, p.stampSize || 64);
    stamp.style.left = '50%'; stamp.style.top = '87%'; stamp.style.borderWidth = '7px';
    const onAt = p.onAt ?? 1.4, pillsAt = p.pillsAt ?? onAt + 0.6, stampAt = p.stampAt ?? pillsAt + 0.8;
    ctx.cue('whoosh', 0, 0.8); ctx.cue('pop', 0.25, 0.6); ctx.cue('alert', 0.45, 0.35);
    ctx.cue('tick', onAt, 0.7); ctx.cue('success', onAt + 0.1, 0.45);
    T.pillSfx(ctx, pills.length, pillsAt, 0.18);
    ctx.cue('stamp', stampAt, 0.9);
    return (t) => {
      T.enter(card, t);
      logo.style.transform = `scale(${Math.max(0, C.k(t, 0.15, 0.5, 'back')) * (1 + Math.sin(t * 2.5) * 0.02)}) rotate(${(1 - C.k(t, 0.15, 0.5)) * -25}deg)`;
      const ph = (t * 1.6) % 1; dot.style.boxShadow = `0 0 0 ${ph * 12}px rgba(255,255,255,${0.6 * (1 - ph)})`;
      tag.style.transform = `scale(${Math.max(0, C.k(t, 0.4, 0.35, 'back')) * (1 + Math.sin(t * 5) * 0.02)})`;
      const k = C.k(t, onAt, 0.25, 'out');
      knob.style.left = 7 + k * 66 + 'px'; sw.style.background = k > 0.5 ? CHK : '#c5c9cf';
      sw.style.boxShadow = `0 0 0 ${C.k(t, onAt, 0.6) * 18}px rgba(47,191,104,${0.35 * (1 - C.k(t, onAt, 0.6))})`;
      pills.forEach((el, i) => (el.style.transform = `scale(${Math.max(0, C.k(t, pillsAt + i * 0.18, 0.32, 'back'))})`));
      const kS = C.k(t, stampAt, 0.35, 'back');
      stamp.style.opacity = C.k(t, stampAt, 0.1);
      stamp.style.transform = `translate(-50%, -50%) scale(${Math.max(0, kS) * (1 + 0.8 * (1 - Math.min(1, kS))) * (1 + Math.sin(t * 3) * 0.012)}) rotate(-6deg)`;
      const shake = t > stampAt && t < stampAt + 0.3 ? Math.sin(t * 80) * 8 * (stampAt + 0.3 - t) / 0.3 : 0;
      card.style.translate = `${shake}px 0`;
    };
  };

  // ----------------------------------------------------------- trMystery ---
  // Teaser hook: N covered "?" tiles pop up and wobble. Tiles with
  // revealAt flip over to show logo, name and label; revealed:true tiles
  // are shown open from the start.
  S.trMystery = (st, p, ctx) => {
    const card = T.card(st, { pad: 40, ...p.card });
    const head = C.h('div', { class: 'ctr', style: { justifyContent: 'space-between', gap: '16px' } }, card);
    const tag = C.h('div', { style: { display: 'inline-flex', alignItems: 'center', gap: '12px', padding: '10px 22px', borderRadius: '14px', background: p.tagColor ? C.color(p.tagColor) : RD, color: '#fff', fontSize: '30px', fontWeight: 900, letterSpacing: '2px' } }, head);
    const dot = C.h('span', { style: { width: '16px', height: '16px', borderRadius: '50%', background: '#fff' } }, tag);
    tag.insertAdjacentHTML('beforeend', `<span>${p.tag || 'TOP 3'}</span>`);
    if (p.right) C.h('div', { style: { fontSize: '30px', fontWeight: 800, color: GR } }, head, p.right);
    const hl = C.h('div', { style: { fontSize: (p.size || 64) + 'px', fontWeight: 900, color: INK, letterSpacing: '-1.5px', lineHeight: 1.06, margin: '20px 0 26px' } }, card);
    hl.innerHTML = T.rich(p.title || '', p.accent ? C.color(p.accent) : RD);
    const items = p.items || [];
    const grid = C.h('div', { style: { display: 'grid', gridTemplateColumns: `repeat(${items.length},1fr)`, gap: '20px' } }, card); grid.dataset.own = 1;
    const TH = p.tileH || 400;
    const popAt = p.popAt ?? 0.5, popStep = p.popStep ?? 0.35;
    const tiles = items.map((it, i) => {
      const w = C.h('div', { style: { position: 'relative', height: TH + 'px' } }, grid);
      const back = C.h('div', { class: 'ctr', style: { position: 'absolute', inset: 0, flexDirection: 'column', borderRadius: '30px', background: 'linear-gradient(160deg,#23262d,#0c0d10)', overflow: 'hidden', boxShadow: '0 12px 28px rgba(0,0,0,.25)' } }, w);
      const sheen = C.h('div', { style: { position: 'absolute', top: '-20%', bottom: '-20%', width: '40%', background: 'linear-gradient(90deg,transparent,rgba(255,255,255,.14),transparent)', transform: 'skewX(-18deg)' } }, back);
      const q = C.h('div', { style: { position: 'relative', fontSize: '200px', fontWeight: 900, color: '#fff', lineHeight: 1 } }, back, '?');
      C.h('div', { style: { position: 'relative', fontSize: '26px', fontWeight: 900, color: '#9aa0a8', letterSpacing: '3px', marginTop: '10px' } }, back, it.hint || `AKTIE ${i + 1}`);
      const front = C.h('div', { class: 'ctr', style: { position: 'absolute', inset: 0, flexDirection: 'column', gap: '16px', borderRadius: '30px', background: '#fff', border: `6px solid ${C.color(it.color || C.brand(it.brand).color)}`, boxSizing: 'border-box', padding: '16px', textAlign: 'center', overflow: 'hidden' } }, w);
      C.chip(it.brand, it.chipSize || 130, front);
      C.h('div', { style: { fontSize: (it.nameSize || 36) + 'px', fontWeight: 900, color: INK, letterSpacing: '-0.5px', lineHeight: 1.05, whiteSpace: 'nowrap' } }, front, it.name || C.brand(it.brand).name);
      if (it.label) { const l = C.h('div', { style: { fontSize: '26px', fontWeight: 800, color: '#fff', background: C.color(it.labelColor || INK), padding: '8px 16px', borderRadius: '12px', whiteSpace: 'nowrap' } }, front); l.innerHTML = it.label; }
      const flash = C.h('div', { style: { position: 'absolute', inset: 0, borderRadius: '30px', background: '#fff', opacity: 0, pointerEvents: 'none' } }, w);
      const at = popAt + i * popStep;
      ctx.cue('pop', at, 0.6);
      if (it.revealAt != null) { ctx.cue('whoosh', it.revealAt - 0.1, 0.5); ctx.cue('impact', it.revealAt + 0.15, 0.55); ctx.cue('success', it.revealAt + 0.2, 0.4); }
      return { w, back, front, sheen, q, flash, at, it };
    });
    let sub;
    if (p.sub) { sub = C.h('div', { style: { fontSize: (p.subSize || 40) + 'px', fontWeight: 900, color: INK, marginTop: '26px', textAlign: 'center', opacity: 0 } }, card); sub.innerHTML = T.rich(p.sub, C.color(p.subAccent || p.accent || RD)); }
    if (p.stamp) C.h('div', { style: { height: (p.stampRow || 120) + 'px' } }, card);
    const stamp = p.stamp ? stampEl(card, p.stamp, p.stampColor ? C.color(p.stampColor) : RD, 0, 0, p.stampSize || 60) : null;
    if (stamp) { stamp.style.left = '50%'; stamp.style.top = 'auto'; stamp.style.bottom = '34px'; }
    const subAt = p.subAt ?? popAt + items.length * popStep + 0.3, stampAt = p.stampAt ?? subAt + 0.8;
    ctx.cue('whoosh', 0, 0.8); ctx.cue('alert', 0.2, 0.4);
    if (sub) ctx.cue('pop', subAt, 0.45);
    if (stamp) ctx.cue('stamp', stampAt, 0.9);
    return (t) => {
      T.enter(card, t);
      const ph = (t * 1.6) % 1; dot.style.boxShadow = `0 0 0 ${ph * 12}px rgba(255,255,255,${0.6 * (1 - ph)})`;
      tiles.forEach((o, i) => {
        const kIn = o.it.revealed ? 1 : C.k(t, o.at, 0.4, 'back');
        const open = o.it.revealed ? 1 : o.it.revealAt != null ? C.k(t, o.it.revealAt, 0.5, 'inOut') : 0;
        const wob = open > 0 ? 0 : Math.sin(t * 6 + i * 1.7) * 2.5 * Math.min(1, Math.max(0, t - o.at));
        const big = o.it.revealAt != null ? 1 + 0.06 * Math.sin(Math.PI * Math.min(1, C.k(t, o.it.revealAt + 0.25, 0.6))) : 1;
        o.w.style.transform = `scale(${Math.max(0, kIn) * big}) rotate(${wob}deg)`;
        const sx = Math.abs(Math.cos(open * Math.PI));
        o.back.style.transform = `scaleX(${open < 0.5 ? sx : 0})`;
        o.front.style.transform = `scaleX(${open >= 0.5 ? sx : 0})`;
        o.sheen.style.left = `${-50 + ((t * 0.6 + i * 0.3) % 1.4) * 140}%`;
        o.q.style.transform = `scale(${1 + 0.05 * Math.sin(t * 5 + i)})`;
        o.flash.style.opacity = o.it.revealAt != null ? 0.85 * (1 - C.k(t, o.it.revealAt + 0.25, 0.4)) * C.k(t, o.it.revealAt + 0.2, 0.05) : 0;
      });
      if (sub) { sub.style.opacity = C.k(t, subAt, 0.15); sub.style.transform = `translateY(${(1 - C.k(t, subAt, 0.35, 'out')) * 24}px)`; }
      if (stamp) {
        const kS = C.k(t, stampAt, 0.35, 'back');
        stamp.style.opacity = C.k(t, stampAt, 0.1);
        stamp.style.transform = `translateX(-50%) scale(${Math.max(0, kS) * (1 + 0.8 * (1 - Math.min(1, kS)))}) rotate(-6deg)`;
      }
      const shake = stamp && t > stampAt && t < stampAt + 0.3 ? Math.sin(t * 80) * 8 * (stampAt + 0.3 - t) / 0.3 : 0;
      card.style.translate = `${shake}px 0`;
    };
  };

  // ------------------------------------------------------------ trLetter ---
  // Farewell / legacy hook: dark tag with a black ribbon, name + years, an
  // envelope ("AN ALLE ANLEGER") opens, a letter slides up and the quote
  // types in, signature, then a stamp.
  S.trLetter = (st, p, ctx) => {
    const card = T.card(st, { pad: 40, ...p.card });
    const head = C.h('div', { class: 'ctr', style: { justifyContent: 'space-between', gap: '16px' } }, card);
    const tag = C.h('div', { style: { display: 'inline-flex', alignItems: 'center', gap: '12px', padding: '10px 22px', borderRadius: '14px', background: INK, color: '#fff', fontSize: '30px', fontWeight: 900, letterSpacing: '2px' } }, head);
    const dot = C.h('span', { style: { width: '16px', height: '16px', borderRadius: '50%', background: RD } }, tag);
    tag.insertAdjacentHTML('beforeend', `<span>${p.tag || 'EILMELDUNG'}</span>`);
    if (p.brand) { const b = C.h('div', { class: 'ctr', style: { gap: '12px' } }, head); C.chip(p.brand, 60, b); C.h('div', { style: { fontSize: '32px', fontWeight: 900, color: INK } }, b, p.brandName || C.brand(p.brand).name); }
    const nm = C.h('div', { class: 'ctr', style: { justifyContent: 'flex-start', gap: '18px', margin: '22px 0 6px' } }, card);
    const ribbon = C.h('div', { style: { width: '54px', height: '74px', flex: 'none', position: 'relative' } }, nm);
    ribbon.innerHTML = `<svg width="54" height="74" viewBox="0 0 54 74"><path d="M14 70 L33 30 C39 17 36 5 27 5 C18 5 15 17 21 30 L40 70" fill="none" stroke="${INK}" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
    const nmT = C.h('div', {}, nm);
    C.h('div', { style: { fontSize: (p.size || 70) + 'px', fontWeight: 900, color: INK, letterSpacing: '-2px', lineHeight: 1 } }, nmT, p.name || '');
    if (p.years) C.h('div', { style: { fontSize: '34px', fontWeight: 800, color: GR, marginTop: '8px' } }, nmT, p.years);
    const SH = p.stageH || 600;
    const stage = C.h('div', { style: { position: 'relative', height: SH + 'px', borderRadius: '30px', overflow: 'hidden', background: 'linear-gradient(180deg,#f4f1ea,#e7e1d3)', marginTop: '18px' } }, card); stage.dataset.own = 1;
    const EW = 760, EH = 300, ex = (904 - EW) / 2;
    const env = C.h('div', { style: { position: 'absolute', left: ex + 'px', bottom: '30px', width: EW + 'px', height: EH + 'px' } }, stage);
    C.h('div', { style: { position: 'absolute', inset: 0, borderRadius: '16px', background: '#d8cbb0' } }, env);
    const letter = C.h('div', { style: { position: 'absolute', left: '40px', right: '40px', bottom: '20px', height: (SH - 70) + 'px', borderRadius: '10px', background: '#fffdf7', boxShadow: '0 8px 22px rgba(0,0,0,.14)', padding: '30px 34px', boxSizing: 'border-box', overflow: 'hidden' } }, env);
    C.h('div', { style: { fontSize: '22px', fontWeight: 900, color: GR, letterSpacing: '3px', marginBottom: '16px' } }, letter, p.letterHead || 'AN ALLE ANLEGER');
    const qEl = C.h('div', { style: { fontSize: (p.quoteSize || 44) + 'px', fontWeight: 800, color: INK, lineHeight: 1.18, fontFamily: 'Georgia, serif', fontStyle: 'italic' } }, letter);
    const sig = C.h('div', { style: { fontSize: '40px', color: '#1d3b8f', fontFamily: '"Brush Script MT", "Segoe Script", cursive', marginTop: '18px', opacity: 0 } }, letter, p.sign || '');
    const front = C.h('div', { style: { position: 'absolute', left: 0, right: 0, bottom: 0, height: (EH - 60) + 'px', borderRadius: '0 0 16px 16px', background: '#e9dcc0', boxShadow: '0 -4px 12px rgba(0,0,0,.08)' } }, env);
    C.h('div', { style: { position: 'absolute', left: 0, right: 0, top: 0, height: 0, borderLeft: `${EW / 2}px solid transparent`, borderRight: `${EW / 2}px solid transparent`, borderTop: '110px solid #dccfb3' } }, front);
    const lab = C.h('div', { style: { position: 'absolute', left: '50%', bottom: '40px', transform: 'translateX(-50%)', fontSize: '34px', fontWeight: 900, color: '#6b5a3a', letterSpacing: '3px', whiteSpace: 'nowrap' } }, front, p.envLabel || 'LETZTE WORTE');
    const flap = C.h('div', { style: { position: 'absolute', left: 0, top: 0, width: 0, height: 0, borderLeft: `${EW / 2}px solid transparent`, borderRight: `${EW / 2}px solid transparent`, borderTop: '170px solid #cdbd9c', transformOrigin: '50% 0' } }, env);
    const seal = C.h('div', { class: 'ctr', style: { position: 'absolute', left: (EW / 2 - 40) + 'px', top: '120px', width: '80px', height: '80px', borderRadius: '50%', background: '#9b1c1c', color: '#f3d7c0', fontSize: '30px', fontWeight: 900, fontFamily: 'Georgia, serif' } }, env, p.seal || 'WB');
    const stamp = stampEl(card, p.stamp || 'LETZTE WARNUNG', RD, 0, 0, p.stampSize || 60);
    stamp.style.left = 'auto'; stamp.style.right = '60px'; stamp.style.top = 'auto'; stamp.style.bottom = (p.stampBottom ?? 70) + 'px'; stamp.style.zIndex = 10;
    const openAt = p.openAt ?? 1.0, upAt = p.upAt ?? openAt + 0.5, typeAt = p.typeAt ?? upAt + 0.6, typeDur = p.typeDur ?? 2.2, sigAt = p.sigAt ?? typeAt + typeDur + 0.1, stampAt = p.stampAt ?? sigAt + 0.5;
    const quote = String(p.quote || '');
    ctx.cue('whoosh', 0, 0.7); ctx.cue('downer', 0.3, 0.35); ctx.cue('pop', openAt, 0.5); ctx.cue('whoosh', upAt, 0.5);
    for (let s = 0; s < typeDur; s += 0.12) ctx.cue('tick', typeAt + s, 0.25);
    ctx.cue('stamp', stampAt, 0.9);
    const rise = p.rise ?? (SH - 140);
    return (t) => {
      T.enter(card, t);
      const ph = (t * 1.2) % 1; dot.style.boxShadow = `0 0 0 ${ph * 10}px rgba(229,57,47,${0.6 * (1 - ph)})`;
      ribbon.style.transform = `scale(${Math.max(0, C.k(t, 0.3, 0.4, 'back'))})`;
      const kO = C.k(t, openAt, 0.45, 'inOut');
      flap.style.transform = `scaleY(${1 - 2 * kO})`; flap.style.zIndex = kO > 0.5 ? 0 : 3;
      seal.style.opacity = 1 - C.k(t, openAt, 0.15); seal.style.transform = `scale(${1 + 0.4 * C.k(t, openAt, 0.15)})`;
      const kU = C.k(t, upAt, 0.6, 'out');
      letter.style.transform = `translateY(${(1 - kU) * rise}px)`; letter.style.zIndex = 1; front.style.zIndex = 2; letter.style.clipPath = `inset(0 0 ${(1 - kU) * rise}px 0)`; seal.style.zIndex = 4;
      lab.style.opacity = 1 - kU;
      const n = Math.floor(quote.length * C.k(t, typeAt, typeDur));
      const part = quote.slice(0, n); qEl.innerHTML = T.rich((part.split('*').length % 2 === 0) ? part.replace(/\*([^*]*)$/, '$1') : part, RD) + (t > typeAt && n < quote.length && Math.floor(t * 4) % 2 ? '|' : '');
      sig.style.opacity = C.k(t, sigAt, 0.4);
      const kS = C.k(t, stampAt, 0.35, 'back');
      stamp.style.opacity = C.k(t, stampAt, 0.1);
      stamp.style.transform = `scale(${Math.max(0, kS) * (1 + 0.8 * (1 - Math.min(1, kS)))}) rotate(-7deg)`;
      const shake = t > stampAt && t < stampAt + 0.3 ? Math.sin(t * 80) * 8 * (stampAt + 0.3 - t) / 0.3 : 0;
      card.style.translate = `${shake}px 0`;
    };
  };

  // -------------------------------------------------------------- trLoop ---
  // "Schuldenfalle" hook: N nodes on a ring with arrows, a glowing dot races
  // around the loop faster and faster, the centre label pulses red, the
  // nodes light up in turn, then a stamp.
  S.trLoop = (st, p, ctx) => {
    const card = T.card(st, { pad: 40, ...p.card });
    const head = C.h('div', { class: 'ctr', style: { justifyContent: 'space-between', gap: '16px' } }, card);
    const tag = C.h('div', { style: { display: 'inline-flex', alignItems: 'center', gap: '12px', padding: '10px 22px', borderRadius: '14px', background: RD, color: '#fff', fontSize: '30px', fontWeight: 900, letterSpacing: '2px' } }, head);
    const dot = C.h('span', { style: { width: '16px', height: '16px', borderRadius: '50%', background: '#fff' } }, tag);
    tag.insertAdjacentHTML('beforeend', `<span>${p.tag || 'BREAKING'}</span>`);
    if (p.brand) { const b = C.h('div', { class: 'ctr', style: { gap: '12px' } }, head); C.chip(p.brand, 60, b); C.h('div', { style: { fontSize: '32px', fontWeight: 900, color: INK } }, b, p.brandName || C.brand(p.brand).name); }
    const hl = C.h('div', { style: { fontSize: (p.size || 62) + 'px', fontWeight: 900, color: INK, letterSpacing: '-1.5px', lineHeight: 1.06, margin: '18px 0 14px' } }, card);
    hl.innerHTML = T.rich(p.title || '', RD);
    const SH = p.stageH || 640, W = 904;
    const stage = C.h('div', { style: { position: 'relative', height: SH + 'px', borderRadius: '30px', overflow: 'hidden', background: '#f2f3f5' } }, card); stage.dataset.own = 1;
    const cx = W / 2, cy = SH / 2, RX = p.rx || 300, RY = p.ry || Math.min(SH / 2 - 70, 220), R = (RX + RY) / 2;
    const svg = C.s('svg', { width: W, height: SH, style: 'position:absolute;left:0;top:0' }, stage);
    const ring = C.s('ellipse', { cx, cy, rx: RX, ry: RY, fill: 'none', stroke: '#d5d8dd', 'stroke-width': 14, 'stroke-dasharray': '26 18' }, svg);
    const prog = C.s('path', { d: `M ${cx} ${cy - RY} A ${RX} ${RY} 0 1 1 ${cx} ${cy + RY} A ${RX} ${RY} 0 1 1 ${cx} ${cy - RY}`, fill: 'none', stroke: RD, 'stroke-width': 14, 'stroke-linecap': 'round', 'stroke-dasharray': '0 9999' }, svg);
    const ball = C.s('circle', { r: 18, fill: RD }, svg);
    const bill = p.ballIcon ? C.h('div', { style: { position: 'absolute', left: 0, top: 0, fontSize: (p.ballSize || 64) + 'px', lineHeight: 1, zIndex: 5, filter: 'drop-shadow(0 6px 10px rgba(0,0,0,.25))' } }, stage, p.ballIcon) : null;
    const nodes = (p.nodes || []).map((n, i, a) => {
      const ang = -Math.PI / 2 + (i / a.length) * Math.PI * 2;
      const x = cx + RX * Math.cos(ang), y = cy + RY * Math.sin(ang);
      const el = C.h('div', { class: 'ctr', style: { position: 'absolute', left: x + 'px', top: y + 'px', transform: 'translate(-50%,-50%)', gap: '12px', padding: '14px 22px', borderRadius: '22px', background: '#fff', border: '5px solid #d5d8dd', boxShadow: '0 8px 20px rgba(0,0,0,.10)', whiteSpace: 'nowrap', fontSize: (p.nodeSize || 32) + 'px', fontWeight: 900, color: INK } }, stage);
      if (n.brand) C.chip(n.brand, 54, el);
      const tx = C.h('span', {}, el); tx.innerHTML = T.rich(n.text || '', RD);
      return { el, frac: i / a.length, at: (p.nodesAt ?? 0.6) + i * (p.nodeStep ?? 0.35) };
    });
    const center = C.h('div', { style: { position: 'absolute', left: cx + 'px', top: cy + 'px', transform: 'translate(-50%,-50%)', textAlign: 'center' } }, stage);
    const cBig = C.h('div', { style: { fontSize: (p.centerSize || 56) + 'px', fontWeight: 900, color: RD, letterSpacing: '-1px', lineHeight: 1, whiteSpace: 'nowrap' } }, center, p.center || '');
    if (p.centerSub) C.h('div', { style: { fontSize: '28px', fontWeight: 800, color: GR, marginTop: '8px', whiteSpace: 'nowrap' } }, center, p.centerSub);
    if (p.stamp) C.h('div', { style: { height: (p.stampRow || 110) + 'px' } }, card);
    const stamp = p.stamp ? stampEl(card, p.stamp, RD, 0, 0, p.stampSize || 60) : null;
    if (stamp) { stamp.style.left = '50%'; stamp.style.top = 'auto'; stamp.style.bottom = (p.stampBottom ?? 34) + 'px'; stamp.style.zIndex = 10; }
    const loopAt = p.loopAt ?? 1.6, centerAt = p.centerAt ?? loopAt + 0.4, stampAt = p.stampAt ?? loopAt + 2.6;
    ctx.cue('whoosh', 0, 0.8); ctx.cue('alert', 0.2, 0.4);
    nodes.forEach((n) => ctx.cue('pop', n.at, 0.55));
    ctx.cue('whoosh', loopAt, 0.5); ctx.cue('downer', centerAt, 0.4);
    if (stamp) ctx.cue('stamp', stampAt, 0.9);
    const pos = (tt) => { const u = Math.max(0, tt - loopAt); return (p.speed ?? 0.35) * u + (p.accel ?? 0.12) * u * u; };
    let last = -1;
    for (let tt = loopAt; tt < (p.dur || 7); tt += 1 / 30) { const lap = Math.floor(pos(tt) * nodes.length); if (lap !== last && lap > 0) { ctx.cue('tick', tt, 0.5); last = lap; } else if (lap === 0) last = 0; }
    return (t) => {
      T.enter(card, t);
      const ph = (t * 1.6) % 1; dot.style.boxShadow = `0 0 0 ${ph * 12}px rgba(255,255,255,${0.6 * (1 - ph)})`;
      const f = pos(t), fr = f % 1, L = Math.PI * (3 * (RX + RY) - Math.sqrt((3 * RX + RY) * (RX + 3 * RY)));
      ring.setAttribute('stroke-dashoffset', -t * 30);
      const draw = Math.min(1, f);
      prog.setAttribute('stroke-dasharray', `${draw * L} ${L}`);
      const a = -Math.PI / 2 + fr * Math.PI * 2;
      ball.setAttribute('cx', cx + RX * Math.cos(a)); ball.setAttribute('cy', cy + RY * Math.sin(a));
      ball.setAttribute('opacity', t > loopAt ? 1 : 0);
      if (bill) { ball.setAttribute('opacity', 0); const bx = cx + RX * Math.cos(a), by = cy + RY * Math.sin(a); bill.style.opacity = t > loopAt ? 1 : 0; bill.style.transform = `translate(${bx}px, ${by}px) translate(-50%,-50%) rotate(${Math.sin(t * 9) * 18}deg)`; }
      nodes.forEach((n) => {
        const kIn = C.k(t, n.at, 0.4, 'back');
        const d = Math.abs(((fr - n.frac + 1.5) % 1) - 0.5);
        const hot = t > loopAt && d < 0.06;
        n.el.style.transform = `translate(-50%,-50%) scale(${Math.max(0, kIn) * (hot ? 1.08 : 1)})`;
        n.el.style.borderColor = hot ? RD : f > n.frac + 0.02 && t > loopAt ? '#f3b3ae' : '#d5d8dd';
      });
      const kC = C.k(t, centerAt, 0.4, 'back');
      center.style.opacity = C.k(t, centerAt, 0.1);
      center.style.transform = `translate(-50%,-50%) scale(${Math.max(0, kC) * (1 + 0.05 * Math.sin(t * 7))})`;
      if (stamp) {
        const kS = C.k(t, stampAt, 0.35, 'back');
        stamp.style.opacity = C.k(t, stampAt, 0.1);
        stamp.style.transform = `translateX(-50%) scale(${Math.max(0, kS) * (1 + 0.8 * (1 - Math.min(1, kS)))}) rotate(-6deg)`;
      }
      const shake = stamp && t > stampAt && t < stampAt + 0.3 ? Math.sin(t * 80) * 8 * (stampAt + 0.3 - t) / 0.3 : 0;
      card.style.translate = `${shake}px 0`;
    };
  };

  // ------------------------------------------------------------- trPanic ---
  // Crash hook: alarm tag, a giant coin that shakes, cracks and drops while
  // the card flashes red, the price counts down, a % badge slams in, a
  // falling red candle stream, then a stamp.
  S.trPanic = (st, p, ctx) => {
    const card = T.card(st, { pad: 40, ...p.card });
    const head = C.h('div', { class: 'ctr', style: { justifyContent: 'space-between', gap: '16px' } }, card);
    const tag = C.h('div', { style: { display: 'inline-flex', alignItems: 'center', gap: '12px', padding: '10px 22px', borderRadius: '14px', background: RD, color: '#fff', fontSize: '30px', fontWeight: 900, letterSpacing: '2px' } }, head);
    const dot = C.h('span', { style: { width: '16px', height: '16px', borderRadius: '50%', background: '#fff' } }, tag);
    tag.insertAdjacentHTML('beforeend', `<span>${p.tag || 'CRASH'}</span>`);
    if (p.right) C.h('div', { style: { fontSize: '32px', fontWeight: 900, color: INK } }, head, p.right);
    const hl = C.h('div', { style: { fontSize: (p.size || 64) + 'px', fontWeight: 900, color: INK, letterSpacing: '-1.5px', lineHeight: 1.06, margin: '18px 0 16px' } }, card);
    hl.innerHTML = T.rich(p.title || '', RD);
    const SH = p.stageH || 560, W = 904;
    const stage = C.h('div', { style: { position: 'relative', height: SH + 'px', borderRadius: '30px', overflow: 'hidden', background: '#16181d' } }, card); stage.dataset.own = 1;
    const flash = C.h('div', { style: { position: 'absolute', inset: 0, background: 'radial-gradient(circle at 50% 45%, rgba(229,57,47,.55), rgba(229,57,47,0) 70%)', opacity: 0 } }, stage);
    const candles = [];
    for (let i = 0; i < 14; i++) {
      const h = 40 + ((i * 37) % 90);
      const c = C.h('div', { style: { position: 'absolute', left: (20 + i * 63) + 'px', top: 0, width: '22px', height: h + 'px', borderRadius: '4px', background: 'rgba(229,57,47,.35)' } }, stage);
      candles.push({ c, h, sp: 160 + ((i * 53) % 140), off: (i * 71) % SH });
    }
    const CS = p.coinSize || 300;
    const coinW = C.h('div', { style: { position: 'absolute', left: (W - CS) / 2 + 'px', top: (SH - CS) / 2 - 40 + 'px', width: CS + 'px', height: CS + 'px' } }, stage);
    coinW.innerHTML = `<svg width="${CS}" height="${CS}" viewBox="0 0 100 100"><defs><radialGradient id="pcg" cx="35%" cy="30%"><stop offset="0" stop-color="#ffc469"/><stop offset="1" stop-color="#f7931a"/></radialGradient></defs><circle cx="50" cy="50" r="48" fill="url(#pcg)" stroke="#d97a0a" stroke-width="3"/><text x="50" y="68" text-anchor="middle" font-size="56" font-weight="900" fill="#fff" font-family="Arial">₿</text><path class="crack" d="M50 4 L44 26 L56 38 L42 56 L58 70 L48 96" fill="none" stroke="#16181d" stroke-width="3.5" stroke-linejoin="round" stroke-dasharray="120" stroke-dashoffset="120"/><path class="crack2" d="M44 26 L24 30 M56 38 L80 34 M42 56 L18 64 M58 70 L82 76" fill="none" stroke="#16181d" stroke-width="2.5" stroke-dasharray="120" stroke-dashoffset="120"/></svg>`;
    const crack = coinW.querySelector('.crack'), crack2 = coinW.querySelector('.crack2');
    const price = C.h('div', { style: { position: 'absolute', left: 0, right: 0, bottom: '34px', textAlign: 'center', fontSize: (p.priceSize || 96) + 'px', fontWeight: 900, color: '#fff', letterSpacing: '-3px', fontVariantNumeric: 'tabular-nums', whiteSpace: 'nowrap' } }, stage, '');
    const badge = C.h('div', { style: { position: 'absolute', right: '30px', top: '30px', padding: '12px 24px', borderRadius: '18px', background: RD, color: '#fff', fontSize: (p.badgeSize || 64) + 'px', fontWeight: 900, letterSpacing: '-1px', opacity: 0, boxShadow: '0 10px 30px rgba(229,57,47,.5)' } }, stage, p.badge || '−10 %');
    let sub;
    if (p.sub) { sub = C.h('div', { style: { fontSize: (p.subSize || 40) + 'px', fontWeight: 900, color: INK, marginTop: '20px', textAlign: 'center', opacity: 0 } }, card); sub.innerHTML = T.rich(p.sub, RD); }
    if (p.stamp) C.h('div', { style: { height: (p.stampRow || 110) + 'px' } }, card);
    const stamp = p.stamp ? stampEl(card, p.stamp, RD, 0, 0, p.stampSize || 66) : null;
    if (stamp) { stamp.style.left = '50%'; stamp.style.top = 'auto'; stamp.style.bottom = '30px'; stamp.style.zIndex = 10; }
    const crashAt = p.crashAt ?? 0.5, crashDur = p.crashDur ?? 1.6, badgeAt = p.badgeAt ?? crashAt + 0.5, subAt = p.subAt ?? crashAt + crashDur + 0.2, stampAt = p.stampAt ?? subAt + 0.5;
    const from = p.from ?? 58900, to = p.to ?? 52200;
    const fmt = (v) => Math.round(v).toLocaleString('de-DE') + ' $';
    ctx.cue('alert', 0, 0.6); ctx.cue('whoosh', 0.1, 0.7); ctx.cue('downer', crashAt, 0.6); ctx.cue('impact', crashAt + 0.4, 0.7);
    for (let s = 0; s < crashDur; s += 0.1) ctx.cue('tick', crashAt + s, 0.3);
    ctx.cue('stamp', badgeAt, 0.6); if (sub) ctx.cue('pop', subAt, 0.5); if (stamp) ctx.cue('stamp', stampAt, 0.95);
    return (t) => {
      T.enter(card, t);
      const ph = (t * 2.2) % 1; dot.style.boxShadow = `0 0 0 ${ph * 12}px rgba(255,255,255,${0.6 * (1 - ph)})`;
      const k = C.k(t, crashAt, crashDur, 'out');
      price.textContent = fmt(from + (to - from) * k);
      price.style.color = k > 0.02 ? '#ff5a4f' : '#fff';
      const sh = t > crashAt && t < crashAt + crashDur + 0.3 ? 1 : 0.25;
      const jx = Math.sin(t * 61) * 7 * sh, jy = Math.cos(t * 47) * 5 * sh;
      const drop = 40 * C.k(t, crashAt + 0.3, 1.2, 'out');
      coinW.style.transform = `translate(${jx}px, ${jy + drop}px) rotate(${-8 * C.k(t, crashAt + 0.3, 1.2, 'out') + Math.sin(t * 30) * 2 * sh}deg) scale(${Math.max(0, C.k(t, 0, 0.4, 'back'))})`;
      crack.setAttribute('stroke-dashoffset', 120 * (1 - C.k(t, crashAt + 0.35, 0.35)));
      crack2.setAttribute('stroke-dashoffset', 120 * (1 - C.k(t, crashAt + 0.6, 0.4)));
      flash.style.opacity = t > crashAt ? 0.55 + 0.45 * Math.max(0, Math.sin(t * 9)) : 0;
      candles.forEach((o) => { o.c.style.transform = `translateY(${((o.off + t * o.sp) % (SH + 200)) - 150}px)`; });
      const kB = C.k(t, badgeAt, 0.3, 'back');
      badge.style.opacity = C.k(t, badgeAt, 0.08);
      badge.style.transform = `scale(${Math.max(0, kB) * (1 + 0.6 * (1 - Math.min(1, kB))) * (1 + 0.04 * Math.sin(t * 8))}) rotate(4deg)`;
      if (sub) { sub.style.opacity = C.k(t, subAt, 0.15); sub.style.transform = `translateY(${(1 - C.k(t, subAt, 0.3, 'out')) * 24}px)`; }
      if (stamp) { const kS = C.k(t, stampAt, 0.35, 'back'); stamp.style.opacity = C.k(t, stampAt, 0.1); stamp.style.transform = `translateX(-50%) scale(${Math.max(0, kS) * (1 + 0.8 * (1 - Math.min(1, kS)))}) rotate(-6deg)`; }
      const shake = (stamp && t > stampAt && t < stampAt + 0.3 ? Math.sin(t * 80) * 8 * (stampAt + 0.3 - t) / 0.3 : 0) + (t > crashAt + 0.35 && t < crashAt + 0.7 ? Math.sin(t * 90) * 6 : 0);
      card.style.translate = `${shake}px 0`;
    };
  };

  // -------------------------------------------------------------- trWake ---
  // Dormant wallets wake up: N grey dusty wallet tiles ("seit 2010") light
  // up one after another and each fires a coin with an amount across to a
  // new locked address tile. Sub line + stamp at the end.
  S.trWake = (st, p, ctx) => {
    const card = T.card(st, { pad: 40, ...p.card });
    const head = C.h('div', { class: 'ctr', style: { justifyContent: 'space-between', gap: '16px' } }, card);
    const tag = C.h('div', { style: { display: 'inline-flex', alignItems: 'center', gap: '12px', padding: '10px 22px', borderRadius: '14px', background: INK, color: '#fff', fontSize: '30px', fontWeight: 900, letterSpacing: '2px' } }, head);
    const dot = C.h('span', { style: { width: '16px', height: '16px', borderRadius: '50%', background: '#f7931a' } }, tag);
    tag.insertAdjacentHTML('beforeend', `<span>${p.tag || 'ON-CHAIN'}</span>`);
    if (p.right) C.h('div', { style: { fontSize: '30px', fontWeight: 800, color: GR } }, head, p.right);
    const hl = C.h('div', { style: { fontSize: (p.size || 60) + 'px', fontWeight: 900, color: INK, letterSpacing: '-1.5px', lineHeight: 1.06, margin: '18px 0 18px' } }, card);
    hl.innerHTML = T.rich(p.title || '', '#e8830c');
    const N = p.count || 4, RH = p.rowH || 108, gap = 16, SH = N * RH + (N - 1) * gap + 40, W = 904;
    const stage = C.h('div', { style: { position: 'relative', height: SH + 'px', borderRadius: '30px', overflow: 'hidden', background: '#f2f3f5' } }, card); stage.dataset.own = 1;
    const LW = p.leftW || 300, RW = p.rightW || 350;
    const rows = [];
    const wakeAt = p.wakeAt ?? 0.9, step = p.step ?? 0.75, fly = p.fly ?? 0.7;
    for (let i = 0; i < N; i++) {
      const y = 20 + i * (RH + gap);
      const L = C.h('div', { class: 'ctr', style: { position: 'absolute', left: '20px', top: y + 'px', width: LW + 'px', height: RH + 'px', gap: '14px', justifyContent: 'flex-start', padding: '0 18px', boxSizing: 'border-box', borderRadius: '22px', background: '#d9dbe0', border: '4px solid #c5c9cf', filter: 'grayscale(1)' } }, stage);
      const ic = C.h('div', { class: 'ctr', style: { width: '64px', height: '64px', borderRadius: '50%', background: '#f7931a', color: '#fff', fontSize: '38px', fontWeight: 900, flex: 'none' } }, L, '₿');
      const lt = C.h('div', {}, L);
      C.h('div', { style: { fontSize: '28px', fontWeight: 900, color: INK, whiteSpace: 'nowrap' } }, lt, (p.labels && p.labels[i]) || `Wallet ${i + 1}`);
      const zz = C.h('div', { style: { fontSize: '22px', fontWeight: 800, color: GR, whiteSpace: 'nowrap' } }, lt, p.since || '💤 seit 2010');
      const R = C.h('div', { class: 'ctr', style: { position: 'absolute', right: '20px', top: y + 'px', width: RW + 'px', height: RH + 'px', gap: '12px', justifyContent: 'flex-start', padding: '0 18px', boxSizing: 'border-box', borderRadius: '22px', background: '#fff', border: '4px dashed #c5c9cf', opacity: 0.35 } }, stage);
      C.h('div', { style: { fontSize: '40px' } }, R, '🔒');
      const rt = C.h('div', {}, R);
      C.h('div', { style: { fontSize: '26px', fontWeight: 900, color: INK, whiteSpace: 'nowrap' } }, rt, p.target || 'Neue Adresse');
      const amt = C.h('div', { style: { fontSize: '22px', fontWeight: 800, color: GR, whiteSpace: 'nowrap' } }, rt, p.targetSub || 'Schlüssel verborgen');
      const coin = C.h('div', { class: 'ctr', style: { position: 'absolute', left: (20 + LW - 40) + 'px', top: (y + RH / 2 - 34) + 'px', height: '68px', padding: '0 18px', gap: '8px', borderRadius: '34px', background: '#f7931a', color: '#fff', fontSize: '30px', fontWeight: 900, whiteSpace: 'nowrap', opacity: 0, boxShadow: '0 8px 20px rgba(247,147,26,.45)', zIndex: 3 } }, stage, p.amount || '50 BTC');
      const at = wakeAt + i * step;
      ctx.cue('alert', at, 0.35); ctx.cue('whoosh', at + 0.25, 0.45); ctx.cue('pop', at + 0.25 + fly, 0.5);
      rows.push({ L, R, ic, zz, coin, at, y });
    }
    let sub;
    if (p.sub) { sub = C.h('div', { style: { fontSize: (p.subSize || 36) + 'px', fontWeight: 900, color: INK, marginTop: '20px', lineHeight: 1.2, opacity: 0 } }, card); sub.innerHTML = T.rich(p.sub, RD); }
    if (p.stamp) C.h('div', { style: { height: (p.stampRow || 110) + 'px' } }, card);
    const stamp = p.stamp ? stampEl(card, p.stamp, RD, 0, 0, p.stampSize || 64) : null;
    if (stamp) { stamp.style.left = '50%'; stamp.style.top = 'auto'; stamp.style.bottom = '30px'; stamp.style.zIndex = 10; }
    const last = wakeAt + (N - 1) * step + fly + 0.4, subAt = p.subAt ?? last + 0.2, stampAt = p.stampAt ?? subAt + 1.2;
    ctx.cue('whoosh', 0, 0.7);
    if (sub) ctx.cue('pop', subAt, 0.5); if (stamp) ctx.cue('stamp', stampAt, 0.9);
    const x0 = 20 + LW - 60, x1 = W - 20 - RW + 30;
    return (t) => {
      T.enter(card, t);
      const ph = (t * 1.6) % 1; dot.style.boxShadow = `0 0 0 ${ph * 12}px rgba(247,147,26,${0.6 * (1 - ph)})`;
      rows.forEach((o, i) => {
        const kIn = C.k(t, 0.2 + i * 0.1, 0.4, 'back');
        const w = C.k(t, o.at, 0.25);
        o.L.style.filter = `grayscale(${1 - w})`;
        o.L.style.background = w > 0.5 ? '#fff4e5' : '#d9dbe0';
        o.L.style.borderColor = w > 0.5 ? '#f7931a' : '#c5c9cf';
        o.L.style.boxShadow = w > 0.5 ? `0 0 ${18 + 10 * Math.sin(t * 8)}px rgba(247,147,26,.55)` : 'none';
        const shake = t > o.at && t < o.at + 0.35 ? Math.sin(t * 70) * 6 : 0;
        o.L.style.transform = `translateX(${shake}px) scale(${Math.max(0, kIn)})`;
        o.zz.textContent = w > 0.5 ? (p.awake || '⚡ AKTIV!') : (p.since || '💤 seit 2010');
        o.zz.style.color = w > 0.5 ? '#e8830c' : GR;
        const kF = C.k(t, o.at + 0.25, fly, 'inOut');
        o.coin.style.opacity = t > o.at + 0.2 && kF < 1 ? 1 : 0;
        o.coin.style.left = (x0 + (x1 - x0 - 160) * kF) + 'px';
        o.coin.style.transform = `translateY(${-Math.sin(kF * Math.PI) * 40}px)`;
        const arr = C.k(t, o.at + 0.25 + fly, 0.3, 'back');
        o.R.style.opacity = 0.35 + 0.65 * C.k(t, o.at + 0.25 + fly, 0.1);
        o.R.style.borderStyle = arr > 0.5 ? 'solid' : 'dashed';
        o.R.style.borderColor = arr > 0.5 ? RD : '#c5c9cf';
        o.R.style.transform = `scale(${1 + 0.08 * Math.sin(Math.PI * Math.min(1, Math.max(0, arr)))})`;
      });
      if (sub) { sub.style.opacity = C.k(t, subAt, 0.15); sub.style.transform = `translateY(${(1 - C.k(t, subAt, 0.3, 'out')) * 24}px)`; }
      if (stamp) { const kS = C.k(t, stampAt, 0.35, 'back'); stamp.style.opacity = C.k(t, stampAt, 0.1); stamp.style.transform = `translateX(-50%) scale(${Math.max(0, kS) * (1 + 0.8 * (1 - Math.min(1, kS)))}) rotate(-6deg)`; }
      const sh2 = stamp && t > stampAt && t < stampAt + 0.3 ? Math.sin(t * 80) * 8 * (stampAt + 0.3 - t) / 0.3 : 0;
      card.style.translate = `${sh2}px 0`;
    };
  };

  // ----------------------------------------------------------- trUpgrade ---
  // Migration card: a progress bar that speeds up ("SCHNELLER"), then rows
  // of systems flip one after another from a red open lock ("old") to a
  // green shield ("new"). Sub line + stamp.
  S.trUpgrade = (st, p, ctx) => {
    const card = T.card(st, { pad: 40, ...p.card });
    const head = C.h('div', { class: 'ctr', style: { justifyContent: 'space-between', gap: '16px' } }, card);
    const tag = C.h('div', { style: { display: 'inline-flex', alignItems: 'center', gap: '12px', padding: '10px 22px', borderRadius: '14px', background: p.tagColor ? C.color(p.tagColor) : RD, color: '#fff', fontSize: '30px', fontWeight: 900, letterSpacing: '2px' } }, head);
    const dot = C.h('span', { style: { width: '16px', height: '16px', borderRadius: '50%', background: '#fff' } }, tag);
    tag.insertAdjacentHTML('beforeend', `<span>${p.tag || 'UPDATE'}</span>`);
    if (p.brand) { const b = C.h('div', { class: 'ctr', style: { gap: '12px' } }, head); C.chip(p.brand, 60, b); C.h('div', { style: { fontSize: '32px', fontWeight: 900, color: INK } }, b, p.brandName || C.brand(p.brand).name); }
    const hl = C.h('div', { style: { fontSize: (p.size || 62) + 'px', fontWeight: 900, color: INK, letterSpacing: '-1.5px', lineHeight: 1.06, margin: '18px 0 22px' } }, card);
    hl.innerHTML = T.rich(p.title || '', G);
    const barW = C.h('div', { style: { position: 'relative', height: '64px', borderRadius: '32px', background: '#e6e8eb', overflow: 'hidden' } }, card);
    const fill = C.h('div', { style: { position: 'absolute', left: 0, top: 0, bottom: 0, width: '0%', borderRadius: '32px', background: `repeating-linear-gradient(-45deg, ${CHK} 0 26px, #27a85a 26px 52px)` } }, barW);
    const bt = C.h('div', { class: 'ctr', style: { position: 'absolute', inset: 0, justifyContent: 'space-between', padding: '0 26px', fontSize: '28px', fontWeight: 900, color: INK } }, barW);
    const btL = C.h('span', {}, bt, p.barLabel || 'Umstieg'); const btR = C.h('span', {}, bt, '0 %');
    const fast = C.h('div', { style: { alignSelf: 'flex-end', marginTop: '12px', padding: '8px 18px', borderRadius: '12px', background: INK, color: '#fff', fontSize: '28px', fontWeight: 900, opacity: 0, width: 'fit-content', marginLeft: 'auto' } }, card, p.fast || '⏩ SCHNELLER');
    const list = C.h('div', { style: { display: 'flex', flexDirection: 'column', gap: '14px', marginTop: '14px' } }, card); list.dataset.own = 1;
    const rowAt = p.rowAt ?? 1.6, step = p.step ?? 0.7;
    const rows = (p.rows || []).map((r, i) => {
      const d = C.h('div', { class: 'ctr', style: { justifyContent: 'space-between', gap: '14px', padding: '18px 22px', borderRadius: '22px', background: '#f2f3f5', border: '4px solid transparent' } }, list);
      const l = C.h('div', { class: 'ctr', style: { gap: '16px', justifyContent: 'flex-start' } }, d);
      C.h('div', { style: { fontSize: '46px' } }, l, r.icon || '🏛');
      C.h('div', { style: { fontSize: '32px', fontWeight: 900, color: INK, whiteSpace: 'nowrap' } }, l, r.text || '');
      const pill = C.h('div', { class: 'ctr', style: { gap: '10px', padding: '10px 18px', borderRadius: '14px', fontSize: '26px', fontWeight: 900, whiteSpace: 'nowrap', color: '#fff', background: RD } }, d);
      const ic = C.h('span', {}, pill, '🔓'); const tx = C.h('span', {}, pill, p.old || 'angreifbar?');
      const at = rowAt + i * step;
      ctx.cue('pop', 0.4 + i * 0.12, 0.4); ctx.cue('success', at, 0.45); ctx.cue('tick', at, 0.5);
      return { d, pill, ic, tx, at, i };
    });
    let sub;
    if (p.sub) { sub = C.h('div', { style: { fontSize: (p.subSize || 36) + 'px', fontWeight: 900, color: INK, marginTop: '22px', lineHeight: 1.2, opacity: 0 } }, card); sub.innerHTML = T.rich(p.sub, G); }
    if (p.stamp) C.h('div', { style: { height: (p.stampRow || 110) + 'px' } }, card);
    const stamp = p.stamp ? stampEl(card, p.stamp, p.stampColor ? C.color(p.stampColor) : G, 0, 0, p.stampSize || 60) : null;
    if (stamp) { stamp.style.left = '50%'; stamp.style.top = 'auto'; stamp.style.bottom = '30px'; stamp.style.zIndex = 10; }
    const fastAt = p.fastAt ?? 1.0, last = rowAt + (rows.length - 1) * step, subAt = p.subAt ?? last + 0.6, stampAt = p.stampAt ?? subAt + 0.8;
    ctx.cue('whoosh', 0, 0.8); ctx.cue('alert', 0.2, 0.4); ctx.cue('whoosh', fastAt, 0.6);
    if (sub) ctx.cue('pop', subAt, 0.5); if (stamp) ctx.cue('stamp', stampAt, 0.9);
    return (t) => {
      T.enter(card, t);
      const ph = (t * 1.6) % 1; dot.style.boxShadow = `0 0 0 ${ph * 12}px rgba(255,255,255,${0.6 * (1 - ph)})`;
      const slow = 0.12 * C.k(t, 0.3, 0.7, 'out'), quick = 0.88 * C.k(t, fastAt, last + 0.4 - fastAt, 'inOut');
      const v = Math.min(1, slow + quick) * (p.barMax ?? 1);
      fill.style.width = (v * 100) + '%'; fill.style.backgroundPosition = `${t * 120}px 0`;
      btR.textContent = Math.round(v * 100) + ' %';
      const kF = C.k(t, fastAt, 0.3, 'back');
      fast.style.opacity = C.k(t, fastAt, 0.1); fast.style.transform = `scale(${Math.max(0, kF) * (1 + 0.05 * Math.sin(t * 10))})`;
      rows.forEach((o) => {
        const kIn = C.k(t, 0.4 + o.i * 0.12, 0.35, 'back');
        const on = t >= o.at;
        const pop = 1 + 0.08 * Math.sin(Math.PI * Math.min(1, C.k(t, o.at, 0.35)));
        o.d.style.transform = `scale(${Math.max(0, kIn) * (on ? pop : 1)})`;
        o.d.style.borderColor = on ? CHK : 'transparent'; o.d.style.background = on ? '#e9f8ef' : '#f2f3f5';
        o.pill.style.background = on ? G : RD; o.ic.textContent = on ? '🛡' : '🔓'; o.tx.textContent = on ? (p.new || 'quantensicher') : (p.old || 'angreifbar?');
      });
      if (sub) { sub.style.opacity = C.k(t, subAt, 0.15); sub.style.transform = `translateY(${(1 - C.k(t, subAt, 0.3, 'out')) * 24}px)`; }
      if (stamp) { const kS = C.k(t, stampAt, 0.35, 'back'); stamp.style.opacity = C.k(t, stampAt, 0.1); stamp.style.transform = `translateX(-50%) scale(${Math.max(0, kS) * (1 + 0.8 * (1 - Math.min(1, kS)))}) rotate(-6deg)`; }
      const sh = stamp && t > stampAt && t < stampAt + 0.3 ? Math.sin(t * 80) * 8 * (stampAt + 0.3 - t) / 0.3 : 0;
      card.style.translate = `${sh}px 0`;
    };
  };

  // ----------------------------------------------------------- trBarrier ---
  // Import-ban hook: cars with brand chips race in from the right, a steel
  // gate with a flag plate slams down, the cars crash into it and bounce
  // back, ⛔ badges pop on each chip, red flash, badge, sub and stamp row.
  // Everything lives inside the stage (overflow hidden, cars rest inside).
  S.trBarrier = (st, p, ctx) => {
    const card = T.card(st, { pad: 40, ...p.card });
    const head = C.h('div', { class: 'ctr', style: { justifyContent: 'space-between', gap: '16px' } }, card);
    const tag = C.h('div', { style: { display: 'inline-flex', alignItems: 'center', gap: '12px', padding: '10px 22px', borderRadius: '14px', background: RD, color: '#fff', fontSize: '32px', fontWeight: 900, letterSpacing: '2px' } }, head);
    const dot = C.h('span', { style: { width: '16px', height: '16px', borderRadius: '50%', background: '#fff' } }, tag);
    tag.insertAdjacentHTML('beforeend', `<span>${p.tag || 'BREAKING'}</span>`);
    if (p.right) C.h('div', { style: { fontSize: '30px', fontWeight: 800, color: GR } }, head, p.right);
    const hl = C.h('div', { style: { fontSize: (p.size || 66) + 'px', fontWeight: 900, color: INK, letterSpacing: '-1.5px', lineHeight: 1.06, margin: '20px 0 24px' } }, card);
    hl.innerHTML = T.rich(p.title || '', RD);
    const SH = p.stageH || 540, RH = 130, roadTop = SH - RH;
    const stage = C.h('div', { style: { position: 'relative', height: SH + 'px', borderRadius: '30px', overflow: 'hidden', background: 'linear-gradient(180deg,#dfe8f5 0%,#eef2f8 70%)' } }, card);
    stage.dataset.own = 1;
    const road = C.h('div', { style: { position: 'absolute', left: 0, right: 0, bottom: 0, height: RH + 'px', background: 'linear-gradient(180deg,#3a3f48,#23272e)' } }, stage);
    const lane = C.h('div', { style: { position: 'absolute', left: '-80px', right: '-80px', top: RH / 2 + 18 + 'px', height: '8px', backgroundImage: 'repeating-linear-gradient(90deg,#f5f6f8 0 50px,transparent 50px 90px)', opacity: 0.8 } }, road);
    // gate: two posts + a falling shutter with a flag plate
    const GX = 18, GW = p.gateW || 210, GT = 30;
    const posts = [GX - 4, GX + GW - 10].map((x) => C.h('div', { style: { position: 'absolute', left: x + 'px', top: GT - 10 + 'px', width: '14px', height: roadTop - GT + 30 + 'px', borderRadius: '6px', background: 'linear-gradient(90deg,#7d838b,#d7dade,#6d737b)', zIndex: 3 } }, stage));
    C.h('div', { style: { position: 'absolute', left: GX - 10 + 'px', top: GT - 22 + 'px', width: GW + 14 + 'px', height: '22px', borderRadius: '8px', background: 'linear-gradient(180deg,#9aa0a8,#5d636b)', zIndex: 4 } }, stage);
    const gateWrap = C.h('div', { style: { position: 'absolute', left: GX + 6 + 'px', top: GT + 'px', width: GW - 18 + 'px', height: roadTop - GT + 14 + 'px', overflow: 'hidden', zIndex: 2 } }, stage);
    const gate = C.h('div', { class: 'ctr', style: { position: 'absolute', inset: 0, flexDirection: 'column', gap: '14px', background: 'repeating-linear-gradient(180deg,#b9bec6 0 26px,#9aa0a9 26px 30px)', boxShadow: 'inset 0 -10px 0 #6d737b' } }, gateWrap);
    const plate = C.h('div', { style: { padding: '8px', borderRadius: '10px', background: '#fff', boxShadow: '0 6px 14px rgba(0,0,0,.25)' } }, gate);
    plate.innerHTML = p.flagSvg || `<svg viewBox="0 0 190 100" width="140" height="74"><rect width="190" height="100" fill="#b22234"/>${[1, 3, 5, 7, 9, 11].map((i) => `<rect y="${i * 100 / 13}" width="190" height="${100 / 13}" fill="#fff"/>`).join('')}<rect width="76" height="54" fill="#3c3b6e"/>${[...Array(20)].map((_, i) => `<circle cx="${8 + (i % 5) * 15}" cy="${8 + Math.floor(i / 5) * 13}" r="3" fill="#fff"/>`).join('')}</svg>`;
    C.h('div', { style: { padding: '6px 12px', borderRadius: '10px', background: RD, color: '#fff', fontSize: '28px', fontWeight: 900, letterSpacing: '1px' } }, gate, p.gateLabel || 'GESPERRT');
    const flash = C.h('div', { style: { position: 'absolute', inset: 0, background: 'radial-gradient(circle at 25% 70%, rgba(229,57,47,.5), rgba(229,57,47,0) 65%)', opacity: 0, zIndex: 5, pointerEvents: 'none' } }, stage);
    // cars
    const cars = (p.cars || [{ brand: 'BYD' }]).slice(0, 3);
    const CW = p.carW || 196, CH = 104, gap = 14, x0 = GX + GW + 8;
    const carEls = cars.map((c, i) => {
      const b = C.brand(c.brand), col = c.color || b.color;
      const w = C.h('div', { style: { position: 'absolute', left: x0 + i * (CW + gap) + 'px', top: roadTop + 34 - CH + 'px', width: CW + 'px', height: CH + 'px', zIndex: 4, transformOrigin: '20% 100%' } }, stage);
      w.innerHTML = `<svg viewBox="0 0 196 104" width="${CW}" height="${CH}" style="overflow:visible">
        <ellipse cx="98" cy="100" rx="88" ry="6" fill="rgba(0,0,0,.35)"/>
        <path d="M8 70 Q6 52 24 48 L56 44 L80 20 Q88 14 100 14 L150 14 Q162 14 170 24 L186 46 Q194 50 192 70 L190 80 L10 80 Z" fill="${col}"/>
        <path d="M64 44 L86 22 Q90 19 96 19 L120 19 L120 44 Z" fill="#cfe3f7"/><path d="M126 19 L150 19 Q158 19 164 26 L176 44 L126 44 Z" fill="#cfe3f7"/>
        <rect x="8" y="58" width="14" height="8" rx="3" fill="#fff3b0"/><rect x="180" y="56" width="10" height="9" rx="3" fill="#e5392f"/>
        <path d="M10 70 L190 70" stroke="rgba(0,0,0,.18)" stroke-width="3"/>
        <g class="wh" data-cx="48"><circle cx="48" cy="80" r="19" fill="#15171b"/><circle cx="48" cy="80" r="9" fill="#9aa0a8"/><path d="M48 70 V90 M38 80 H58" stroke="#15171b" stroke-width="3"/></g>
        <g class="wh" data-cx="150"><circle cx="150" cy="80" r="19" fill="#15171b"/><circle cx="150" cy="80" r="9" fill="#9aa0a8"/><path d="M150 70 V90 M140 80 H160" stroke="#15171b" stroke-width="3"/></g></svg>`;
      const wh = [...w.querySelectorAll('.wh')];
      wh.forEach((g) => { g.style.transformBox = 'fill-box'; g.style.transformOrigin = '50% 50%'; });
      const chipW = C.h('div', { style: { position: 'absolute', left: '50%', top: -(p.chipSize || 76) - 12 + 'px', transform: 'translateX(-50%)' } }, w);
      C.chip(c.brand, p.chipSize || 76, chipW);
      const ban = C.h('div', { class: 'ctr', style: { position: 'absolute', right: '-26px', top: '-22px', fontSize: Math.round((p.chipSize || 76) * 0.62) + 'px', lineHeight: 1, opacity: 0, filter: 'drop-shadow(0 3px 6px rgba(0,0,0,.3))' } }, chipW, '⛔');
      const boom = C.h('div', { style: { position: 'absolute', left: '-34px', top: '18px', fontSize: '64px', opacity: 0 } }, w, '💥');
      return { w, wh, ban, boom, i };
    });
    const badge = p.badge ? C.h('div', { style: { position: 'absolute', right: '24px', top: '24px', padding: '10px 22px', borderRadius: '18px', background: RD, color: '#fff', fontSize: (p.badgeSize || 60) + 'px', fontWeight: 900, letterSpacing: '-1px', boxShadow: '0 10px 24px rgba(229,57,47,.4)', opacity: 0, zIndex: 6 } }, stage, p.badge) : null;
    let sub;
    if (p.sub) { sub = C.h('div', { style: { fontSize: (p.subSize || 40) + 'px', fontWeight: 900, color: INK, marginTop: '24px', textAlign: 'center', opacity: 0 } }, card); sub.innerHTML = T.rich(p.sub, RD); }
    if (p.stamp) C.h('div', { style: { height: (p.stampRow || 120) + 'px' } }, card);
    const stamp = p.stamp ? stampEl(card, p.stamp, RD, 0, 0, p.stampSize || 66) : null;
    if (stamp) { stamp.style.left = '50%'; stamp.style.top = 'auto'; stamp.style.bottom = '30px'; stamp.style.zIndex = 10; }
    const driveAt = p.driveAt ?? 0.25, slamAt = p.slamAt ?? 1.15, hit0 = slamAt + 0.12, banAt = p.banAt ?? hit0 + 0.6, badgeAt = p.badgeAt ?? banAt + 0.7;
    const subAt = p.subAt ?? badgeAt + 0.5, stampAt = p.stampAt ?? subAt + 0.6;
    ctx.cue('whoosh', 0, 0.8); ctx.cue('alert', 0.15, 0.4); ctx.cue('whoosh', driveAt, 0.6);
    ctx.cue('whoosh-down', slamAt - 0.3, 0.6); ctx.cue('impact', slamAt, 0.9); ctx.cue('impact', hit0 + 0.05, 0.5);
    carEls.forEach((o) => ctx.cue('error', banAt + o.i * 0.25, 0.4));
    if (badge) ctx.cue('pop', badgeAt, 0.6); if (sub) ctx.cue('pop', subAt, 0.5); if (stamp) ctx.cue('stamp', stampAt, 0.95);
    return (t) => {
      T.enter(card, t);
      const ph = (t * 1.6) % 1; dot.style.boxShadow = `0 0 0 ${ph * 12}px rgba(255,255,255,${0.6 * (1 - ph)})`;
      const kg = C.k(t, slamAt - 0.28, 0.28, 'in');
      const gb = t > slamAt ? Math.exp(-(t - slamAt) * 9) * Math.sin((t - slamAt) * 30) * 10 : 0;
      gate.style.transform = `translateY(${-(1 - kg) * (roadTop - GT + 20) - Math.abs(gb)}px)`;
      flash.style.opacity = t > slamAt ? 0.9 * Math.exp(-(t - slamAt) * 3) + (t > banAt ? 0.25 + 0.2 * Math.max(0, Math.sin(t * 8)) : 0) : 0;
      let moving = false;
      carEls.forEach((o) => {
        const hit = hit0 + o.i * 0.07, start = driveAt + o.i * 0.05;
        let x, rot = 0;
        if (t < hit) { const u = C.k(t, start, hit - start, 'in'); x = (1 - u) * 1000; moving = true; }
        else { const d = t - hit; x = 46 * Math.exp(-d * 4) * Math.abs(Math.sin(d * 9)) * (1 - o.i * 0.25); rot = -5 * Math.exp(-d * 6) * Math.sin(d * 16); }
        o.w.style.transform = `translateX(${x}px) rotate(${rot}deg)`;
        const spin = t < hit ? C.k(t, start, hit - start, 'in') * 1400 : 1400;
        o.wh.forEach((g) => (g.style.transform = `rotate(${spin}deg)`));
        const kb = C.k(t, banAt + o.i * 0.25, 0.3, 'back');
        o.ban.style.opacity = C.k(t, banAt + o.i * 0.25, 0.08);
        o.ban.style.transform = `scale(${Math.max(0, kb) * (1 + 0.04 * Math.sin(t * 6 + o.i))})`;
        o.w.style.filter = t > banAt + o.i * 0.25 ? `grayscale(${0.55 * C.k(t, banAt + o.i * 0.25, 0.4)})` : 'none';
        o.boom.style.opacity = o.i === 0 && t > hit ? Math.max(0, 1 - (t - hit) / 0.6) : 0;
        o.boom.style.transform = `scale(${0.6 + C.k(t, hit, 0.3, 'out') * 0.8})`;
      });
      lane.style.transform = `translateX(${moving ? -((t * 900) % 90) : 0}px)`;
      if (badge) { const k = C.k(t, badgeAt, 0.35, 'back'); badge.style.opacity = C.k(t, badgeAt, 0.1); badge.style.transform = `scale(${Math.max(0, k)}) rotate(4deg)`; }
      if (sub) { sub.style.opacity = C.k(t, subAt, 0.15); sub.style.transform = `translateY(${(1 - C.k(t, subAt, 0.3, 'out')) * 24}px)`; }
      if (stamp) { const kS = C.k(t, stampAt, 0.35, 'back'); stamp.style.opacity = C.k(t, stampAt, 0.1); stamp.style.transform = `translateX(-50%) scale(${Math.max(0, kS) * (1 + 0.8 * (1 - Math.min(1, kS)))}) rotate(-6deg)`; }
      const shake = (t > slamAt && t < slamAt + 0.35 ? Math.sin(t * 90) * 10 * (slamAt + 0.35 - t) / 0.35 : 0) + (stamp && t > stampAt && t < stampAt + 0.3 ? Math.sin(t * 80) * 8 * (stampAt + 0.3 - t) / 0.3 : 0);
      card.style.translate = `${shake}px 0`;
    };
  };

  // -------------------------------------------------------------- trJoin ---
  // Index-entry hook: a night "hall" grid of member logos with one empty,
  // glowing slot; a rocket carrying the new brand launches from below,
  // flies into the slot, flash + sparks, members get shoved, the new tile
  // glows with a NEU badge, then badge, sub and stamp row. All inside.
  S.trJoin = (st, p, ctx) => {
    const card = T.card(st, { pad: 40, ...p.card });
    const head = C.h('div', { class: 'ctr', style: { justifyContent: 'space-between', gap: '16px' } }, card);
    const tag = C.h('div', { style: { display: 'inline-flex', alignItems: 'center', gap: '12px', padding: '10px 22px', borderRadius: '14px', background: RD, color: '#fff', fontSize: '32px', fontWeight: 900, letterSpacing: '2px' } }, head);
    const dot = C.h('span', { style: { width: '16px', height: '16px', borderRadius: '50%', background: '#fff' } }, tag);
    tag.insertAdjacentHTML('beforeend', `<span>${p.tag || 'NEU IM INDEX'}</span>`);
    if (p.right) C.h('div', { style: { fontSize: '30px', fontWeight: 800, color: GR } }, head, p.right);
    const hl = C.h('div', { style: { fontSize: (p.size || 66) + 'px', fontWeight: 900, color: INK, letterSpacing: '-1.5px', lineHeight: 1.06, margin: '20px 0 24px' } }, card);
    hl.innerHTML = T.rich(p.title || '', RD);
    const SH = p.stageH || 560;
    const stage = C.h('div', { style: { position: 'relative', height: SH + 'px', borderRadius: '30px', overflow: 'hidden', background: 'radial-gradient(circle at 50% 30%,#22304a 0%,#0e1424 70%)' } }, card);
    stage.dataset.own = 1;
    [...Array(26)].forEach((_, i) => C.h('div', { style: { position: 'absolute', left: C.rand(i * 3 + 1) * 100 + '%', top: C.rand(i * 5 + 2) * 100 + '%', width: '3px', height: '3px', borderRadius: '50%', background: '#fff', opacity: 0.15 + C.rand(i) * 0.4 } }, stage));
    C.h('div', { style: { position: 'absolute', left: '22px', top: '16px', fontSize: '24px', fontWeight: 900, letterSpacing: '3px', color: '#8fa3c7' } }, stage, p.indexLabel || 'NASDAQ 100');
    const COLS = 4, TW = 180, TH = 140, GX = 24, GY = 18, X0 = Math.round((904 - (COLS * TW + (COLS - 1) * GX)) / 2), Y0 = 56;
    const slot = p.slot ?? 5;
    const members = (p.members || []).slice(0, 11);
    const tiles = [];
    let mi = 0;
    for (let k = 0; k < 12; k++) {
      const c = k % COLS, r = Math.floor(k / COLS), x = X0 + c * (TW + GX), y = Y0 + r * (TH + GY);
      const el = C.h('div', { class: 'ctr', style: { position: 'absolute', left: x + 'px', top: y + 'px', width: TW + 'px', height: TH + 'px', flexDirection: 'column', gap: '8px', borderRadius: '22px', background: 'rgba(255,255,255,.08)', border: '2px solid rgba(255,255,255,.12)' } }, stage);
      if (k === slot) {
        el.style.border = '4px dashed rgba(255,170,90,.8)'; el.style.background = 'rgba(255,140,60,.08)';
        const q = C.h('div', { style: { fontSize: '70px', fontWeight: 900, color: '#ffb36b' } }, el, '?');
        tiles.push({ el, x, y, k, slot: true, q });
      } else {
        const b = members[mi++]; if (b) { C.chip(b, 70, el); C.h('div', { style: { fontSize: '20px', fontWeight: 800, color: '#c9d3e6', whiteSpace: 'nowrap' } }, el, C.brand(b).name.split(' ')[0]); }
        el.style.opacity = 0.75;
        tiles.push({ el, x, y, k });
      }
    }
    const S0 = tiles[slot], cx = S0.x + TW / 2, cy = S0.y + TH / 2;
    const front = C.h('div', { class: 'ctr', style: { position: 'absolute', left: S0.x + 'px', top: S0.y + 'px', width: TW + 'px', height: TH + 'px', flexDirection: 'column', gap: '6px', borderRadius: '22px', background: '#fff', border: '5px solid #ff8a3d', opacity: 0, zIndex: 4 } }, stage);
    C.chip(p.brand, 74, front);
    C.h('div', { style: { fontSize: '22px', fontWeight: 900, color: INK } }, front, p.brandName || C.brand(p.brand).name);
    const neu = C.h('div', { style: { position: 'absolute', right: '-14px', top: '-16px', padding: '4px 12px', borderRadius: '10px', background: RD, color: '#fff', fontSize: '22px', fontWeight: 900, opacity: 0 } }, front, 'NEU');
    const glow = C.h('div', { style: { position: 'absolute', left: cx - 160 + 'px', top: cy - 160 + 'px', width: '320px', height: '320px', borderRadius: '50%', background: 'radial-gradient(circle,rgba(255,170,90,.75),rgba(255,140,60,0) 65%)', opacity: 0, zIndex: 3 } }, stage);
    // rocket
    const rk = C.h('div', { style: { position: 'absolute', left: 0, top: 0, width: '120px', height: '230px', zIndex: 5 } }, stage);
    rk.innerHTML = `<svg viewBox="0 0 120 230" width="120" height="230" style="position:absolute;left:0;top:0;overflow:visible">
      <path class="fl" d="M38 186 Q60 280 82 186 Z" fill="#ffb02e"/><path class="fl2" d="M48 186 Q60 245 72 186 Z" fill="#fff3b0"/>
      <path d="M60 4 Q100 50 96 150 L96 186 L24 186 L24 150 Q20 50 60 4 Z" fill="#f4f6f9"/>
      <path d="M24 140 L2 190 L24 182 Z M96 140 L118 190 L96 182 Z" fill="#e5392f"/>
      <path d="M60 4 Q80 24 88 48 L32 48 Q40 24 60 4 Z" fill="#e5392f"/></svg>`;
    const chipW = C.h('div', { style: { position: 'absolute', left: '15px', top: '62px' } }, rk); C.chip(p.brand, 90, chipW);
    const fl = rk.querySelector('.fl'), fl2 = rk.querySelector('.fl2');
    const puffs = [...Array(12)].map((_, i) => C.h('div', { style: { position: 'absolute', width: '60px', height: '60px', borderRadius: '50%', background: 'rgba(220,226,236,.55)', opacity: 0, zIndex: 2 } }, stage));
    const sp = [...Array(16)].map((_, i) => ({ el: C.h('div', { style: { position: 'absolute', left: cx + 'px', top: cy + 'px', fontSize: 26 + C.rand(i + 9) * 30 + 'px', color: i % 3 ? '#ffd84d' : '#fff', textShadow: '0 0 14px rgba(255,216,77,.9)', opacity: 0, zIndex: 6 } }, stage, i % 2 ? '✦' : '✧'), a: (i / 16) * Math.PI * 2 + C.rand(i) * 0.3, d: 120 + C.rand(i * 3) * 180 }));
    const badge = p.badge ? C.h('div', { style: { position: 'absolute', right: '20px', top: '10px', padding: '8px 18px', borderRadius: '16px', background: RD, color: '#fff', fontSize: (p.badgeSize || 44) + 'px', fontWeight: 900, boxShadow: '0 10px 24px rgba(229,57,47,.45)', opacity: 0, zIndex: 7 } }, stage, p.badge) : null;
    let sub;
    if (p.sub) { sub = C.h('div', { style: { fontSize: (p.subSize || 42) + 'px', fontWeight: 900, color: INK, marginTop: '24px', textAlign: 'center', opacity: 0 } }, card); sub.innerHTML = T.rich(p.sub, RD); }
    if (p.stamp) C.h('div', { style: { height: (p.stampRow || 120) + 'px' } }, card);
    const stamp = p.stamp ? stampEl(card, p.stamp, RD, 0, 0, p.stampSize || 64) : null;
    if (stamp) { stamp.style.left = '50%'; stamp.style.top = 'auto'; stamp.style.bottom = '30px'; stamp.style.zIndex = 10; }
    const launch = p.launchAt ?? 0.35, hit = p.hitAt ?? 1.45, badgeAt = p.badgeAt ?? hit + 0.7, subAt = p.subAt ?? badgeAt + 0.6, stampAt = p.stampAt ?? subAt + 0.7;
    const sx = 452, sy = SH + 90;
    ctx.cue('whoosh', 0, 0.7); ctx.cue('alert', 0.15, 0.35); ctx.cue('whoosh', launch, 0.8); ctx.cue('whoosh-down', hit - 0.4, 0.4);
    ctx.cue('impact', hit, 0.9); ctx.cue('shine', hit + 0.05, 0.7); ctx.cue('success', hit + 0.3, 0.5);
    if (badge) ctx.cue('pop', badgeAt, 0.6); if (sub) ctx.cue('pop', subAt, 0.5); if (stamp) ctx.cue('stamp', stampAt, 0.95);
    const pos = (u) => { const x = sx + (cx - sx) * u + Math.sin(u * Math.PI) * 120, y = sy + (cy - sy) * u; return [x, y]; };
    return (t) => {
      T.enter(card, t);
      const ph = (t * 1.6) % 1; dot.style.boxShadow = `0 0 0 ${ph * 12}px rgba(255,255,255,${0.6 * (1 - ph)})`;
      const u = C.k(t, launch, hit - launch, 'inOut');
      const [x, y] = pos(u), [x2, y2] = pos(Math.min(1, u + 0.02));
      const ang = Math.atan2(y2 - y, x2 - x) * 180 / Math.PI + 90;
      const sc = 1.6 - 0.9 * u;
      rk.style.opacity = t < hit ? 1 : 0;
      rk.style.transform = `translate(${x - 60}px, ${y - 115}px) rotate(${t < launch ? 0 : ang}deg) scale(${sc})`;
      const f = 0.8 + 0.3 * Math.sin(t * 40); fl.setAttribute('transform', `translate(60 186) scale(1 ${f}) translate(-60 -186)`); fl2.setAttribute('transform', `translate(60 186) scale(1 ${f * 0.9}) translate(-60 -186)`);
      puffs.forEach((o, i) => {
        const tb = launch + (i / puffs.length) * (hit - launch), age = t - tb;
        if (age < 0 || t < launch) { o.style.opacity = 0; return; }
        const [px, py] = pos(C.k(tb, launch, hit - launch, 'inOut'));
        o.style.opacity = Math.max(0, 0.7 - age * 0.6);
        o.style.transform = `translate(${px - 30}px, ${py + 60}px) scale(${0.6 + age * 1.4})`;
      });
      const kh = t > hit ? 1 : 0;
      tiles.forEach((o) => {
        if (o.slot) { o.el.style.opacity = 1 - kh; o.q.style.transform = `scale(${1 + 0.12 * Math.sin(t * 6)})`; o.el.style.boxShadow = `0 0 ${20 + 16 * Math.sin(t * 5)}px rgba(255,150,70,.6)`; return; }
        const dx = o.x + TW / 2 - cx, dy = o.y + TH / 2 - cy, d = Math.hypot(dx, dy) || 1;
        const push = t > hit ? 34 * Math.exp(-(t - hit) * 4) * Math.abs(Math.sin((t - hit) * 10)) * (220 / Math.max(160, d)) : 0;
        o.el.style.transform = `translate(${dx / d * push}px, ${dy / d * push}px)`;
      });
      const kf = C.k(t, hit, 0.35, 'back');
      front.style.opacity = kh; front.style.transform = `scale(${t > hit ? Math.max(0, kf) * (1 + 0.04 * Math.sin(t * 5)) : 0})`;
      front.style.boxShadow = `0 0 ${30 + 20 * Math.sin(t * 5)}px rgba(255,140,60,.8)`;
      neu.style.opacity = C.k(t, hit + 0.3, 0.1); neu.style.transform = `scale(${Math.max(0, C.k(t, hit + 0.3, 0.3, 'back'))}) rotate(8deg)`;
      glow.style.opacity = t > hit ? 0.4 + 0.6 * Math.exp(-(t - hit) * 2.5) : 0;
      sp.forEach((o) => { const k = C.k(t, hit, 0.9, 'out'); o.el.style.opacity = t < hit ? 0 : 1 - C.k(t, hit + 0.6, 0.6); o.el.style.transform = `translate(-50%,-50%) translate(${Math.cos(o.a) * o.d * k}px, ${Math.sin(o.a) * o.d * 0.7 * k}px) rotate(${t * 120}deg)`; });
      if (badge) { const k = C.k(t, badgeAt, 0.35, 'back'); badge.style.opacity = C.k(t, badgeAt, 0.1); badge.style.transform = `scale(${Math.max(0, k)}) rotate(4deg)`; }
      if (sub) { sub.style.opacity = C.k(t, subAt, 0.15); sub.style.transform = `translateY(${(1 - C.k(t, subAt, 0.3, 'out')) * 24}px)`; }
      if (stamp) { const kS = C.k(t, stampAt, 0.35, 'back'); stamp.style.opacity = C.k(t, stampAt, 0.1); stamp.style.transform = `translateX(-50%) scale(${Math.max(0, kS) * (1 + 0.8 * (1 - Math.min(1, kS)))}) rotate(-6deg)`; }
      const shake = (t > hit && t < hit + 0.35 ? Math.sin(t * 90) * 9 * (hit + 0.35 - t) / 0.35 : 0) + (stamp && t > stampAt && t < stampAt + 0.3 ? Math.sin(t * 80) * 8 * (stampAt + 0.3 - t) / 0.3 : 0);
      card.style.translate = `${shake}px 0`;
    };
  };

  // --------------------------------------------------------- trBaustelle ---
  // Crisis hook: dark stage, two rotating amber warning beacons, a big
  // glowing chip with the brand logo; striped barriers with labels slam
  // down one after another, the chip glow turns red and flickers, a %
  // badge pops, then sub + stamp row. Everything stays inside the stage.
  S.trBaustelle = (st, p, ctx) => {
    const card = T.card(st, { pad: 40, ...p.card });
    const head = C.h('div', { class: 'ctr', style: { justifyContent: 'space-between', gap: '16px' } }, card);
    const tag = C.h('div', { style: { display: 'inline-flex', alignItems: 'center', gap: '12px', padding: '10px 22px', borderRadius: '14px', background: RD, color: '#fff', fontSize: '32px', fontWeight: 900, letterSpacing: '2px' } }, head);
    const dot = C.h('span', { style: { width: '16px', height: '16px', borderRadius: '50%', background: '#fff' } }, tag);
    tag.insertAdjacentHTML('beforeend', `<span>${p.tag || 'ALARM'}</span>`);
    if (p.right) C.h('div', { style: { fontSize: '30px', fontWeight: 800, color: GR } }, head, p.right);
    const hl = C.h('div', { style: { fontSize: (p.size || 66) + 'px', fontWeight: 900, color: INK, letterSpacing: '-1.5px', lineHeight: 1.06, margin: '20px 0 24px' } }, card);
    hl.innerHTML = T.rich(p.title || '', RD);
    const SH = p.stageH || 580;
    const stage = C.h('div', { style: { position: 'relative', height: SH + 'px', borderRadius: '30px', overflow: 'hidden', background: 'radial-gradient(circle at 50% 35%,#1d2430 0%,#0b0d12 75%)' } }, card);
    stage.dataset.own = 1;
    const tint = C.h('div', { style: { position: 'absolute', inset: 0, background: 'radial-gradient(circle at 50% 35%, rgba(229,57,47,.45), rgba(229,57,47,0) 65%)', opacity: 0 } }, stage);
    const lamps = [40, 864 - 40].map((x) => {
      const w = C.h('div', { style: { position: 'absolute', left: x - 40 + 'px', top: '18px', width: '80px', height: '80px', zIndex: 3 } }, stage);
      const beam = C.h('div', { style: { position: 'absolute', left: '-120px', top: '-120px', width: '320px', height: '320px', borderRadius: '50%', background: 'conic-gradient(from 0deg, rgba(255,176,46,.55) 0deg, rgba(255,176,46,0) 50deg, rgba(255,176,46,0) 180deg, rgba(255,176,46,.55) 180deg, rgba(255,176,46,0) 230deg, rgba(255,176,46,0) 360deg)' } }, w);
      const bulb = C.h('div', { style: { position: 'absolute', left: '14px', top: '10px', width: '52px', height: '52px', borderRadius: '50% 50% 10px 10px', background: 'radial-gradient(circle at 40% 35%,#fff3b0,#ffb02e 60%,#c77700)' } }, w);
      C.h('div', { style: { position: 'absolute', left: '8px', top: '58px', width: '64px', height: '14px', borderRadius: '4px', background: '#2b2f36' } }, w);
      return { beam, bulb };
    });
    // chip
    const CS = 250, chipX = 452 - CS / 2, chipY = 50;
    const chip = C.h('div', { class: 'ctr', style: { position: 'absolute', left: chipX + 'px', top: chipY + 'px', width: CS + 'px', height: CS + 'px', borderRadius: '34px', background: 'linear-gradient(145deg,#2a2f38,#15181d)', border: '6px solid #76b900', zIndex: 2 } }, stage);
    const pins = C.h('div', { style: { position: 'absolute', inset: '-30px', zIndex: -1 } }, chip);
    pins.innerHTML = `<svg viewBox="0 0 310 310" width="310" height="310" style="position:absolute;left:0;top:0">${[...Array(6)].map((_, i) => { const o = 60 + i * 38; return `<rect x="${o}" y="0" width="14" height="34" rx="4" fill="#c9a227"/><rect x="${o}" y="276" width="14" height="34" rx="4" fill="#c9a227"/><rect x="0" y="${o}" width="34" height="14" rx="4" fill="#c9a227"/><rect x="276" y="${o}" width="34" height="14" rx="4" fill="#c9a227"/>`; }).join('')}</svg>`;
    C.chip(p.brand || 'NVDA', 130, chip);
    const crack = C.h('div', { style: { position: 'absolute', inset: 0, opacity: 0 } }, chip);
    crack.innerHTML = `<svg viewBox="0 0 250 250" width="${CS - 12}" height="${CS - 12}"><path d="M120 0 L108 70 L140 110 L100 160 L130 250" stroke="#e5392f" stroke-width="6" fill="none" stroke-linecap="round"/><path d="M140 110 L210 130 M108 70 L40 50" stroke="#e5392f" stroke-width="5" fill="none" stroke-linecap="round"/></svg>`;
    // barriers
    const labels = p.barriers || ['SKANDAL', 'BEHÖRDEN', 'KUNDEN'];
    const BW = 270, BGap = Math.round((904 - 40 - labels.length * BW) / Math.max(1, labels.length - 1));
    const bars = labels.map((lb, i) => {
      const x = 20 + i * (BW + BGap);
      const w = C.h('div', { style: { position: 'absolute', left: x + 'px', bottom: '22px', width: BW + 'px', height: '150px', zIndex: 4 } }, stage);
      [22, BW - 36].forEach((lx) => C.h('div', { style: { position: 'absolute', left: lx + 'px', top: '60px', width: '14px', height: '90px', background: 'linear-gradient(90deg,#8a9099,#d7dade,#6d737b)', borderRadius: '4px' } }, w));
      [6, BW - 52].forEach((lx) => C.h('div', { style: { position: 'absolute', left: lx + 'px', bottom: 0, width: '46px', height: '12px', background: '#2b2f36', borderRadius: '4px' } }, w));
      const board = C.h('div', { class: 'ctr', style: { position: 'absolute', left: 0, top: 0, width: BW + 'px', height: '78px', borderRadius: '10px', background: 'repeating-linear-gradient(45deg,#e5392f 0 26px,#ffffff 26px 52px)', boxShadow: '0 8px 18px rgba(0,0,0,.45)' } }, w);
      C.h('div', { style: { padding: '4px 14px', borderRadius: '8px', background: '#fff', color: INK, fontSize: '30px', fontWeight: 900, letterSpacing: '1px', boxShadow: '0 2px 6px rgba(0,0,0,.25)' } }, board, lb);
      const dust = C.h('div', { style: { position: 'absolute', left: '-10px', right: '-10px', bottom: '-6px', height: '40px', borderRadius: '50%', background: 'radial-gradient(ellipse,rgba(200,200,210,.55),rgba(200,200,210,0) 70%)', opacity: 0 } }, w);
      return { w, dust, at: (p.dropAt ?? 0.8) + i * (p.dropStep ?? 0.5) };
    });
    const badge = p.badge ? C.h('div', { style: { position: 'absolute', right: '22px', top: '120px', padding: '10px 22px', borderRadius: '18px', background: RD, color: '#fff', fontSize: (p.badgeSize || 60) + 'px', fontWeight: 900, letterSpacing: '-1px', boxShadow: '0 10px 24px rgba(229,57,47,.5)', opacity: 0, zIndex: 6 } }, stage, p.badge) : null;
    let sub;
    if (p.sub) { sub = C.h('div', { style: { fontSize: (p.subSize || 42) + 'px', fontWeight: 900, color: INK, marginTop: '24px', textAlign: 'center', opacity: 0 } }, card); sub.innerHTML = T.rich(p.sub, RD); }
    if (p.stamp) C.h('div', { style: { height: (p.stampRow || 120) + 'px' } }, card);
    const stamp = p.stamp ? stampEl(card, p.stamp, RD, 0, 0, p.stampSize || 64) : null;
    if (stamp) { stamp.style.left = '50%'; stamp.style.top = 'auto'; stamp.style.bottom = '30px'; stamp.style.zIndex = 10; }
    const last = bars[bars.length - 1].at, redAt = last + 0.1, badgeAt = p.badgeAt ?? last + 0.5, subAt = p.subAt ?? badgeAt + 0.6, stampAt = p.stampAt ?? subAt + 0.7;
    ctx.cue('alert', 0.1, 0.5); ctx.cue('whoosh', 0.2, 0.6);
    if (p.popVol) ctx.cue('pop-hell', p.popAt ?? 0.12, p.popVol);
    bars.forEach((b) => { ctx.cue('whoosh-down', b.at - 0.25, 0.4); ctx.cue('impact', b.at, 0.75); });
    ctx.cue('error', redAt, 0.5);
    if (badge) { ctx.cue('downer', badgeAt, 0.5); ctx.cue('pop', badgeAt, 0.5); } if (sub) ctx.cue('pop', subAt, 0.5); if (stamp) ctx.cue('stamp', stampAt, 0.95);
    return (t) => {
      T.enter(card, t);
      const ph = (t * 1.6) % 1; dot.style.boxShadow = `0 0 0 ${ph * 12}px rgba(255,255,255,${0.6 * (1 - ph)})`;
      lamps.forEach((l, i) => { l.beam.style.transform = `rotate(${t * 260 + i * 90}deg)`; l.bulb.style.filter = `brightness(${0.8 + 0.5 * Math.max(0, Math.sin(t * 12 + i * 3))})`; });
      const red = t > redAt;
      const flick = red ? 0.6 + 0.4 * Math.max(0, Math.sin(t * 9)) * (Math.sin(t * 31) > -0.6 ? 1 : 0.3) : 0;
      chip.style.borderColor = red ? RD : '#76b900';
      chip.style.boxShadow = red ? `0 0 ${30 + 40 * flick}px rgba(229,57,47,${0.5 + 0.4 * flick})` : `0 0 ${40 + 14 * Math.sin(t * 4)}px rgba(118,185,0,.6)`;
      chip.style.transform = `scale(${C.k(t, 0.15, 0.4, 'back') || 0.001}) rotate(${red ? Math.sin(t * 50) * 1.2 * Math.exp(-(t - redAt) * 3) : 0}deg)`;
      crack.style.opacity = C.k(t, redAt, 0.2);
      tint.style.opacity = red ? 0.5 * flick : 0;
      bars.forEach((b) => {
        const k = C.k(t, b.at - 0.25, 0.25, 'in');
        const bounce = t > b.at ? Math.exp(-(t - b.at) * 9) * Math.abs(Math.sin((t - b.at) * 26)) * 16 : 0;
        b.w.style.transform = `translateY(${-(1 - k) * (SH + 40) - bounce}px)`;
        b.w.style.opacity = t < b.at - 0.25 ? 0 : 1;
        b.dust.style.opacity = t > b.at ? Math.max(0, 0.9 - (t - b.at) * 1.5) : 0;
        b.dust.style.transform = `scaleX(${1 + Math.max(0, t - b.at) * 0.8})`;
      });
      if (badge) { const k = C.k(t, badgeAt, 0.35, 'back'); badge.style.opacity = C.k(t, badgeAt, 0.1); badge.style.transform = `scale(${Math.max(0, k)}) rotate(4deg)`; }
      if (sub) { sub.style.opacity = C.k(t, subAt, 0.15); sub.style.transform = `translateY(${(1 - C.k(t, subAt, 0.3, 'out')) * 24}px)`; }
      if (stamp) { const kS = C.k(t, stampAt, 0.35, 'back'); stamp.style.opacity = C.k(t, stampAt, 0.1); stamp.style.transform = `translateX(-50%) scale(${Math.max(0, kS) * (1 + 0.8 * (1 - Math.min(1, kS)))}) rotate(-6deg)`; }
      let shake = stamp && t > stampAt && t < stampAt + 0.3 ? Math.sin(t * 80) * 8 * (stampAt + 0.3 - t) / 0.3 : 0;
      bars.forEach((b) => { if (t > b.at && t < b.at + 0.25) shake += Math.sin(t * 90) * 8 * (b.at + 0.25 - t) / 0.25; });
      card.style.translate = `${shake}px 0`;
    };
  };

  // ------------------------------------------------------------- trVault ---
  // Bitcoin-treasury hook: a steel vault door swings open on a glowing pile of
  // BTC coins, coins start pouring out (they fall and fade inside the stage),
  // a ledger counts the value down (e.g. 64 → 38 Mrd. $), red flash, badge,
  // sub and stamp. Everything is clipped by the stage (overflow hidden).
  S.trVault = (st, p, ctx) => {
    const card = T.card(st, { pad: 40, ...p.card });
    const head = C.h('div', { class: 'ctr', style: { justifyContent: 'space-between', gap: '16px' } }, card);
    const tag = C.h('div', { style: { display: 'inline-flex', alignItems: 'center', gap: '12px', padding: '10px 22px', borderRadius: '14px', background: RD, color: '#fff', fontSize: '32px', fontWeight: 900, letterSpacing: '2px' } }, head);
    const dot = C.h('span', { style: { width: '16px', height: '16px', borderRadius: '50%', background: '#fff' } }, tag);
    tag.insertAdjacentHTML('beforeend', `<span>${p.tag || 'ALARM'}</span>`);
    if (p.right) C.h('div', { style: { fontSize: '30px', fontWeight: 800, color: GR } }, head, p.right);
    const hl = C.h('div', { style: { fontSize: (p.size || 66) + 'px', fontWeight: 900, color: INK, letterSpacing: '-1.5px', lineHeight: 1.06, margin: '20px 0 24px' } }, card);
    hl.innerHTML = T.rich(p.title || '', RD);
    const SH = p.stageH || 600, W = 904;
    const stage = C.h('div', { style: { position: 'relative', height: SH + 'px', borderRadius: '30px', overflow: 'hidden', background: 'radial-gradient(circle at 28% 42%,#2a2418 0%,#0d0e12 70%)' } }, card);
    stage.dataset.own = 1;
    const tint = C.h('div', { style: { position: 'absolute', inset: 0, background: 'radial-gradient(circle at 50% 50%, rgba(229,57,47,.5), rgba(229,57,47,0) 70%)', opacity: 0, zIndex: 1 } }, stage);
    // vault
    const VR = 175, vx = 230, vy = SH / 2 - 20;
    const frame = C.h('div', { style: { position: 'absolute', left: vx - VR - 22 + 'px', top: vy - VR - 22 + 'px', width: 2 * VR + 44 + 'px', height: 2 * VR + 44 + 'px', borderRadius: '50%', background: 'linear-gradient(145deg,#8d939b,#3c4148)', boxShadow: '0 20px 50px rgba(0,0,0,.6)', zIndex: 2 } }, stage);
    const inside = C.h('div', { style: { position: 'absolute', left: '22px', top: '22px', width: 2 * VR + 'px', height: 2 * VR + 'px', borderRadius: '50%', overflow: 'hidden', background: 'radial-gradient(circle at 50% 70%,#5a4310,#1a140a 75%)' } }, frame);
    const glow = C.h('div', { style: { position: 'absolute', inset: 0, background: 'radial-gradient(circle at 50% 75%,rgba(255,190,60,.75),rgba(255,190,60,0) 60%)', opacity: 0 } }, inside);
    const pile = C.h('div', { style: { position: 'absolute', left: 0, right: 0, bottom: 0, height: '100%', transformOrigin: '50% 100%' } }, inside);
    const coinHTML = (s) => `<div style="width:${s}px;height:${s}px;border-radius:50%;background:radial-gradient(circle at 35% 30%,#ffe7a3,#f7931a 55%,#b86400);border:${Math.max(2, s * 0.06)}px solid #ffcf6b;display:flex;align-items:center;justify-content:center;color:#fff;font-weight:900;font-size:${s * 0.62}px;box-shadow:0 3px 8px rgba(0,0,0,.45)">₿</div>`;
    const rows = [[7, 60, 300], [6, 62, 250], [5, 64, 200], [4, 66, 152], [3, 68, 106]];
    rows.forEach(([n, s, y], r) => { for (let i = 0; i < n; i++) { const c = C.h('div', { style: { position: 'absolute', left: VR - (n * (s - 14)) / 2 + i * (s - 14) - 7 + 'px', top: y + 'px' } }, pile); c.innerHTML = coinHTML(s); c.style.transform = `rotate(${(C.rand(r * 9 + i) - 0.5) * 40}deg)`; } });
    // door (swings open around its left edge)
    const door = C.h('div', { class: 'ctr', style: { position: 'absolute', left: '22px', top: '22px', width: 2 * VR + 'px', height: 2 * VR + 'px', borderRadius: '50%', background: 'radial-gradient(circle at 38% 32%,#d9dde2,#7f868f 70%,#5b616a)', border: '8px solid #4a5058', boxSizing: 'border-box', transformOrigin: '0% 50%', zIndex: 3 } }, frame);
    const wheel = C.h('div', { style: { width: '170px', height: '170px', position: 'relative' } }, door);
    wheel.innerHTML = `<svg viewBox="0 0 170 170" width="170" height="170"><circle cx="85" cy="85" r="70" fill="none" stroke="#3b4047" stroke-width="12"/><circle cx="85" cy="85" r="22" fill="#3b4047"/>${[0, 60, 120].map((a) => `<rect x="79" y="5" width="12" height="160" rx="6" fill="#3b4047" transform="rotate(${a} 85 85)"/>`).join('')}</svg>`;
    [0, 1, 2, 3].forEach((i) => C.h('div', { style: { position: 'absolute', left: i % 2 ? 2 * VR - 44 + 'px' : '20px', top: i < 2 ? '60px' : 2 * VR - 84 + 'px', width: '24px', height: '24px', borderRadius: '50%', background: '#4a5058' } }, door));
    const logo = C.h('div', { style: { position: 'absolute', left: vx - 40 + 'px', top: vy + VR + 6 + 'px', zIndex: 4 } }, stage);
    C.chip(p.brand || 'MSTR', 80, logo);
    // falling coins
    const fall = C.h('div', { style: { position: 'absolute', inset: 0, zIndex: 5, pointerEvents: 'none' } }, stage);
    const NF = p.coins || 18, P = 1.25;
    const fcoins = [...Array(NF)].map((_, i) => { const e = C.h('div', { style: { position: 'absolute', left: 0, top: 0, opacity: 0 } }, fall); e.innerHTML = coinHTML(40 + C.rand(i + 3) * 20); return { e, off: (i / NF) * P, vx: 60 + C.rand(i * 5) * 170, sp: (C.rand(i * 7) - 0.5) * 720 }; });
    // ledger
    const LX = 470, LW = W - LX - 24;
    const led = C.h('div', { style: { position: 'absolute', left: LX + 'px', top: '50px', width: LW + 'px', padding: '26px 26px', boxSizing: 'border-box', borderRadius: '24px', background: '#fff', boxShadow: '0 14px 30px rgba(0,0,0,.45)', zIndex: 6 } }, stage);
    C.h('div', { style: { fontSize: '28px', fontWeight: 800, color: GR } }, led, p.buyLabel || 'Eingekauft für');
    C.h('div', { style: { fontSize: '62px', fontWeight: 900, color: INK, letterSpacing: '-1.5px', whiteSpace: 'nowrap' } }, led, p.buy || '64 Mrd. $');
    C.h('div', { style: { height: '3px', background: '#e6e8eb', margin: '16px 0' } }, led);
    C.h('div', { style: { fontSize: '28px', fontWeight: 800, color: GR } }, led, p.nowLabel || 'Heute wert');
    const now = C.h('div', { style: { fontSize: '62px', fontWeight: 900, color: INK, letterSpacing: '-1.5px', whiteSpace: 'nowrap' } }, led, '');
    const arrow = C.h('div', { style: { fontSize: '30px', fontWeight: 900, color: RD, marginTop: '6px', opacity: 0 } }, led, '▼ fällt weiter');
    const badge = p.badge ? C.h('div', { style: { position: 'absolute', left: LX + LW / 2 + 'px', top: SH - 150 + 'px', padding: '12px 26px', borderRadius: '20px', background: RD, color: '#fff', fontSize: (p.badgeSize || 72) + 'px', fontWeight: 900, letterSpacing: '-1px', whiteSpace: 'nowrap', boxShadow: '0 10px 28px rgba(229,57,47,.6)', opacity: 0, zIndex: 7 } }, stage, p.badge) : null;
    let sub;
    if (p.sub) { sub = C.h('div', { style: { fontSize: (p.subSize || 42) + 'px', fontWeight: 900, color: INK, marginTop: '24px', textAlign: 'center', opacity: 0 } }, card); sub.innerHTML = T.rich(p.sub, RD); }
    if (p.stamp) C.h('div', { style: { height: (p.stampRow || 120) + 'px' } }, card);
    const stamp = p.stamp ? stampEl(card, p.stamp, RD, 0, 0, p.stampSize || 64) : null;
    if (stamp) { stamp.style.left = '50%'; stamp.style.top = 'auto'; stamp.style.bottom = '30px'; stamp.style.zIndex = 10; }
    const openAt = p.openAt ?? 0.5, pourAt = p.pourAt ?? openAt + 0.7, countAt = p.countAt ?? pourAt + 0.1, cd = p.countDur ?? 1.8;
    const badgeAt = p.badgeAt ?? countAt + cd + 0.1, subAt = p.subAt ?? badgeAt + 0.6, stampAt = p.stampAt ?? subAt + 0.6;
    const from = p.from ?? 64, to = p.to ?? 38, unit = p.unit || ' Mrd. $';
    ctx.cue('whoosh', 0, 0.8); ctx.cue('lock', openAt - 0.05, 0.7); ctx.cue('shine', openAt + 0.25, 0.55);
    if (p.popVol) ctx.cue('pop-hell', p.popAt ?? 0.12, p.popVol);
    ctx.cue('coins', pourAt, 0.6); ctx.cue('coins', pourAt + 1.0, 0.45);
    for (let i = 0; i < 7; i++) ctx.cue('tick', countAt + cd * Math.pow(i / 7, 1.3), 0.4);
    ctx.cue('downer', countAt + cd - 0.1, 0.55);
    if (badge) { ctx.cue('impact', badgeAt, 0.7); ctx.cue('error', badgeAt + 0.05, 0.4); }
    if (sub) ctx.cue('pop', subAt, 0.5); if (stamp) ctx.cue('stamp', stampAt, 0.95);
    return (t) => {
      T.enter(card, t);
      const ph = (t * 1.6) % 1; dot.style.boxShadow = `0 0 0 ${ph * 12}px rgba(255,255,255,${0.6 * (1 - ph)})`;
      frame.style.transform = `scale(${Math.max(0.001, C.k(t, 0.05, 0.45, 'back'))})`;
      wheel.style.transform = `rotate(${C.k(t, 0.15, openAt - 0.1, 'inOut') * 300}deg)`;
      const ko = C.k(t, openAt, 0.55, 'out');
      door.style.transform = `perspective(900px) rotateY(${-ko * 112}deg)`;
      glow.style.opacity = ko * (0.75 + 0.25 * Math.sin(t * 5));
      const kc = C.k(t, countAt, cd, 'inOut');
      pile.style.transform = `scaleY(${1 - 0.42 * kc})`;
      fcoins.forEach((o) => {
        const tt = t - pourAt - o.off;
        if (tt < 0) { o.e.style.opacity = 0; return; }
        const u = tt % P, x = vx + 40 + o.vx * u, y = vy + 40 - 120 * u + 0.5 * 1100 * u * u;
        o.e.style.opacity = y > SH - 70 ? Math.max(0, 1 - (y - SH + 70) / 50) : 1;
        o.e.style.transform = `translate(${x - 25}px, ${y - 25}px) rotate(${o.sp * u}deg)`;
      });
      led.style.opacity = C.k(t, 0.35, 0.2); led.style.transform = `translateX(${(1 - C.k(t, 0.35, 0.45, 'out')) * 60}px)`;
      now.textContent = Math.round(from + (to - from) * kc) + unit;
      const red = kc > 0.02;
      now.style.color = red ? RD : INK;
      arrow.style.opacity = kc > 0.3 ? 0.6 + 0.4 * Math.sin(t * 8) : 0;
      tint.style.opacity = t > badgeAt ? 0.6 * Math.exp(-(t - badgeAt) * 2.5) + 0.15 * (0.5 + 0.5 * Math.sin(t * 4)) : 0;
      if (badge) { const k = C.k(t, badgeAt, 0.35, 'back'); badge.style.opacity = C.k(t, badgeAt, 0.1); badge.style.transform = `translateX(-50%) scale(${Math.max(0, k) * (1 + 0.03 * Math.sin(t * 5))}) rotate(-4deg)`; }
      if (sub) { sub.style.opacity = C.k(t, subAt, 0.15); sub.style.transform = `translateY(${(1 - C.k(t, subAt, 0.3, 'out')) * 24}px)`; }
      if (stamp) { const kS = C.k(t, stampAt, 0.35, 'back'); stamp.style.opacity = C.k(t, stampAt, 0.1); stamp.style.transform = `translateX(-50%) scale(${Math.max(0, kS) * (1 + 0.8 * (1 - Math.min(1, kS)))}) rotate(-6deg)`; }
      let shake = stamp && t > stampAt && t < stampAt + 0.3 ? Math.sin(t * 80) * 8 * (stampAt + 0.3 - t) / 0.3 : 0;
      if (badge && t > badgeAt && t < badgeAt + 0.3) shake += Math.sin(t * 90) * 9 * (badgeAt + 0.3 - t) / 0.3;
      card.style.translate = `${shake}px 0`;
    };
  };

  // ------------------------------------------------------------- trNight ---
  // Night-trading hook: night sky with moon and twinkling stars, a bedside
  // flip clock jumps 02:59 → 03:00, a phone lights up with a trading
  // notification and a mini chart, sub + stamp. All inside the stage.
  S.trNight = (st, p, ctx) => {
    const card = T.card(st, { pad: 40, ...p.card });
    const head = C.h('div', { class: 'ctr', style: { justifyContent: 'space-between', gap: '16px' } }, card);
    const tag = C.h('div', { style: { display: 'inline-flex', alignItems: 'center', gap: '12px', padding: '10px 22px', borderRadius: '14px', background: RD, color: '#fff', fontSize: '32px', fontWeight: 900, letterSpacing: '2px' } }, head);
    const dot = C.h('span', { style: { width: '16px', height: '16px', borderRadius: '50%', background: '#fff' } }, tag);
    tag.insertAdjacentHTML('beforeend', `<span>${p.tag || 'NEU'}</span>`);
    if (p.right) C.h('div', { style: { fontSize: '30px', fontWeight: 800, color: GR } }, head, p.right);
    const hl = C.h('div', { style: { fontSize: (p.size || 70) + 'px', fontWeight: 900, color: INK, letterSpacing: '-1.5px', lineHeight: 1.06, margin: '20px 0 24px' } }, card);
    hl.innerHTML = T.rich(p.title || '', RD);
    const SH = p.stageH || 620, W = 904;
    const stage = C.h('div', { style: { position: 'relative', height: SH + 'px', borderRadius: '30px', overflow: 'hidden', background: 'linear-gradient(180deg,#060b1f 0%,#122149 70%,#1d2f5e 100%)' } }, card);
    stage.dataset.own = 1;
    const stars = [...Array(34)].map((_, i) => ({ e: C.h('div', { style: { position: 'absolute', left: 20 + C.rand(i * 3 + 1) * (W - 40) + 'px', top: 14 + C.rand(i * 5 + 2) * (SH * 0.55) + 'px', width: 3 + C.rand(i) * 5 + 'px', height: 3 + C.rand(i) * 5 + 'px', borderRadius: '50%', background: '#fff' } }, stage), ph: C.rand(i * 11) * 6 }));
    const moon = C.h('div', { style: { position: 'absolute', left: '60px', top: '50px', width: '130px', height: '130px', borderRadius: '50%', background: 'radial-gradient(circle at 40% 40%,#fffbe6,#f3e3a1 70%)', boxShadow: '0 0 60px 18px rgba(255,240,180,.35)' } }, stage);
    C.h('div', { style: { position: 'absolute', left: '44px', top: '-14px', width: '120px', height: '120px', borderRadius: '50%', background: '#0a1430' } }, moon);
    // skyline silhouette
    const sky = C.h('div', { style: { position: 'absolute', left: 0, right: 0, bottom: 0, height: '170px', zIndex: 1 } }, stage);
    sky.innerHTML = `<svg viewBox="0 0 904 170" width="904" height="170" preserveAspectRatio="none"><path d="M0 170 V110 h50 v-40 h40 v60 h30 v-90 h46 v90 h24 v-50 h50 v-30 h30 v80 h40 v-110 h20 v-20 h12 v20 h20 v110 h36 v-60 h60 v70 h30 v-100 h50 v100 h40 v-40 h46 v-60 h40 v100 h50 v-70 h44 v90 h40 V170 Z" fill="#050815"/></svg>`;
    const wins = [...Array(26)].map((_, i) => C.h('div', { style: { position: 'absolute', left: 30 + C.rand(i * 13) * 840 + 'px', bottom: 14 + C.rand(i * 17) * 70 + 'px', width: '10px', height: '12px', background: '#ffd76a', opacity: 0, zIndex: 2 } }, stage));
    // clock
    const clock = C.h('div', { style: { position: 'absolute', left: '40px', top: '230px', width: '420px', padding: '20px 0', borderRadius: '26px', background: '#0b0d12', border: '4px solid #2d3340', boxShadow: '0 16px 40px rgba(0,0,0,.6)', textAlign: 'center', zIndex: 3 } }, stage);
    const clT = C.h('div', { style: { fontFamily: 'ui-monospace,Menlo,Consolas,monospace', fontSize: '120px', fontWeight: 800, color: '#ff4a3d', letterSpacing: '4px', lineHeight: 1, textShadow: '0 0 24px rgba(255,74,61,.8)' } }, clock, p.clockFrom || '02:59');
    C.h('div', { style: { fontSize: '26px', fontWeight: 800, color: '#8b93a3', marginTop: '8px', letterSpacing: '2px' } }, clock, p.clockLabel || 'DEUTSCHE ZEIT · NACHTS');
    // phone
    const PW = 330, PH = 520, px = W - PW - 40, py = 40;
    const phone = C.h('div', { style: { position: 'absolute', left: px + 'px', top: py + 'px', width: PW + 'px', height: PH + 'px', borderRadius: '46px', background: '#111', border: '10px solid #2b2e35', boxSizing: 'border-box', overflow: 'hidden', zIndex: 4, boxShadow: '0 20px 50px rgba(0,0,0,.6)' } }, stage);
    const scr = C.h('div', { style: { position: 'absolute', inset: 0, background: 'linear-gradient(180deg,#1a2a55,#0e1530)', opacity: 0 } }, phone);
    C.h('div', { style: { position: 'absolute', left: '50%', top: '12px', width: '90px', height: '22px', borderRadius: '12px', background: '#000', transform: 'translateX(-50%)' } }, phone);
    const pT = C.h('div', { style: { position: 'absolute', left: 0, right: 0, top: '56px', textAlign: 'center', fontSize: '64px', fontWeight: 800, color: '#fff' } }, scr, p.clockTo || '03:00');
    const nt = C.h('div', { style: { position: 'absolute', left: '14px', right: '14px', top: '150px', padding: '16px 16px', borderRadius: '20px', background: 'rgba(255,255,255,.95)', opacity: 0 } }, scr);
    C.h('div', { style: { fontSize: '24px', fontWeight: 900, color: INK, lineHeight: 1.2 } }, nt, p.notif || '🔔 US-Börse geöffnet');
    C.h('div', { style: { fontSize: '19px', fontWeight: 700, color: GR, marginTop: '6px', lineHeight: 1.25 } }, nt, p.notifSub || '');
    const ch = C.h('div', { style: { position: 'absolute', left: '14px', right: '14px', top: '300px', height: '150px', opacity: 0 } }, scr);
    ch.innerHTML = `<svg viewBox="0 0 280 150" width="${PW - 48}" height="150"><path id="nl" d="M0 110 L30 100 L55 115 L85 80 L110 92 L140 60 L165 75 L195 40 L220 70 L250 30 L280 50" fill="none" stroke="#e5392f" stroke-width="6" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="420" stroke-dashoffset="420"/></svg>`;
    const line = ch.querySelector('path');
    const ring = C.h('div', { style: { position: 'absolute', left: px + PW / 2 - 200 + 'px', top: py + PH / 2 - 200 + 'px', width: '400px', height: '400px', borderRadius: '50%', border: '6px solid rgba(120,170,255,.6)', opacity: 0, zIndex: 3 } }, stage);
    let sub;
    if (p.sub) { sub = C.h('div', { style: { fontSize: (p.subSize || 44) + 'px', fontWeight: 900, color: INK, marginTop: '24px', textAlign: 'center', opacity: 0 } }, card); sub.innerHTML = T.rich(p.sub, RD); }
    if (p.stamp) C.h('div', { style: { height: (p.stampRow || 120) + 'px' } }, card);
    const stamp = p.stamp ? stampEl(card, p.stamp, RD, 0, 0, p.stampSize || 60) : null;
    if (stamp) { stamp.style.left = '50%'; stamp.style.top = 'auto'; stamp.style.bottom = '30px'; stamp.style.zIndex = 10; }
    const flipAt = p.flipAt ?? 1.1, lightAt = p.lightAt ?? flipAt + 0.25, notifAt = p.notifAt ?? lightAt + 0.45, chartAt = notifAt + 0.5;
    const subAt = p.subAt ?? chartAt + 1.1, stampAt = p.stampAt ?? subAt + 0.7;
    ctx.cue('whoosh', 0, 0.8); ctx.cue('shine', 0.3, 0.35);
    if (p.popVol) ctx.cue('pop-hell', p.popAt ?? 0.12, p.popVol);
    ctx.cue('tick', flipAt - 0.6, 0.5); ctx.cue('tick', flipAt - 0.3, 0.5); ctx.cue('impact', flipAt, 0.6); ctx.cue('alert', flipAt + 0.05, 0.5);
    ctx.cue('ding', notifAt, 0.7); ctx.cue('blip', chartAt, 0.4); ctx.cue('riser', chartAt, 0.35);
    if (sub) ctx.cue('pop', subAt, 0.5); if (stamp) ctx.cue('stamp', stampAt, 0.95);
    return (t) => {
      T.enter(card, t);
      const ph = (t * 1.6) % 1; dot.style.boxShadow = `0 0 0 ${ph * 12}px rgba(255,255,255,${0.6 * (1 - ph)})`;
      stars.forEach((s) => (s.e.style.opacity = 0.35 + 0.65 * (0.5 + 0.5 * Math.sin(t * 3 + s.ph))));
      moon.style.transform = `translateY(${(1 - C.k(t, 0.05, 0.7, 'out')) * 120}px)`;
      const flip = t >= flipAt;
      clT.textContent = flip ? (p.clockTo || '03:00') : (p.clockFrom || '02:59');
      const kf = C.k(t, flipAt, 0.25, 'back');
      clT.style.transform = flip ? `scaleY(${0.3 + 0.7 * kf})` : 'none';
      clock.style.transform = `translateY(${(1 - C.k(t, 0.15, 0.5, 'back')) * 80}px) rotate(${flip && t < flipAt + 0.6 ? Math.sin(t * 60) * 3 * (flipAt + 0.6 - t) : 0}deg)`;
      clock.style.opacity = C.k(t, 0.15, 0.15);
      const kl = C.k(t, lightAt, 0.3);
      scr.style.opacity = kl;
      phone.style.boxShadow = `0 20px 50px rgba(0,0,0,.6), 0 0 ${kl * (60 + 20 * Math.sin(t * 5))}px ${kl * 14}px rgba(110,160,255,.45)`;
      const buzz = t > notifAt && t < notifAt + 0.5 ? Math.sin(t * 90) * 6 * (notifAt + 0.5 - t) / 0.5 : 0;
      phone.style.transform = `translate(${buzz}px, ${(1 - C.k(t, 0.3, 0.55, 'back')) * (SH)}px)`;
      const kr = (t - notifAt) % 1.2;
      ring.style.opacity = t > notifAt ? Math.max(0, 0.7 * (1 - kr / 1.2)) : 0;
      ring.style.transform = `scale(${0.8 + kr * 0.5})`;
      nt.style.opacity = C.k(t, notifAt, 0.15); nt.style.transform = `translateY(${(1 - C.k(t, notifAt, 0.4, 'back')) * -60}px)`;
      pT.style.opacity = kl;
      ch.style.opacity = C.k(t, chartAt, 0.2);
      line.setAttribute('stroke-dashoffset', 420 * (1 - C.k(t, chartAt, 1.0, 'out')));
      wins.forEach((w, i) => (w.style.opacity = t > flipAt + 0.1 + C.rand(i * 3) * 1.5 ? 0.9 : 0));
      if (sub) { sub.style.opacity = C.k(t, subAt, 0.15); sub.style.transform = `translateY(${(1 - C.k(t, subAt, 0.3, 'out')) * 24}px)`; }
      if (stamp) { const kS = C.k(t, stampAt, 0.35, 'back'); stamp.style.opacity = C.k(t, stampAt, 0.1); stamp.style.transform = `translateX(-50%) scale(${Math.max(0, kS) * (1 + 0.8 * (1 - Math.min(1, kS)))}) rotate(-6deg)`; }
      const shake = stamp && t > stampAt && t < stampAt + 0.3 ? Math.sin(t * 80) * 8 * (stampAt + 0.3 - t) / 0.3 : 0;
      card.style.translate = `${shake}px 0`;
    };
  };

  // ------------------------------------------------------------- trSplit ---
  // Broken-deal hook: two brand chips rush together, a merge glow builds,
  // a lightning bolt splits them, the left one tumbles red with a loss badge,
  // the right one glows green with a blinking "GEWINNER?" tag. All in-stage.
  S.trSplit = (st, p, ctx) => {
    const card = T.card(st, { pad: 40, ...p.card });
    const head = C.h('div', { class: 'ctr', style: { justifyContent: 'space-between', gap: '16px' } }, card);
    const tag = C.h('div', { style: { display: 'inline-flex', alignItems: 'center', gap: '12px', padding: '10px 22px', borderRadius: '14px', background: RD, color: '#fff', fontSize: '32px', fontWeight: 900, letterSpacing: '2px' } }, head);
    const dot = C.h('span', { style: { width: '16px', height: '16px', borderRadius: '50%', background: '#fff' } }, tag);
    tag.insertAdjacentHTML('beforeend', `<span>${p.tag || 'GEPLATZT'}</span>`);
    if (p.right) C.h('div', { style: { fontSize: '30px', fontWeight: 800, color: GR } }, head, p.right);
    const hl = C.h('div', { style: { fontSize: (p.size || 68) + 'px', fontWeight: 900, color: INK, letterSpacing: '-1.5px', lineHeight: 1.06, margin: '20px 0 24px' } }, card);
    hl.innerHTML = T.rich(p.title || '', RD);
    const SH = p.stageH || 560, W = 904, cy = SH / 2 - 30;
    const stage = C.h('div', { style: { position: 'relative', height: SH + 'px', borderRadius: '30px', overflow: 'hidden', background: 'radial-gradient(circle at 50% 45%,#1c2540 0%,#0a0d16 75%)' } }, card);
    stage.dataset.own = 1;
    const glow = C.h('div', { style: { position: 'absolute', left: W / 2 - 220 + 'px', top: cy - 220 + 'px', width: '440px', height: '440px', borderRadius: '50%', background: 'radial-gradient(circle,rgba(120,170,255,.75),rgba(120,170,255,0) 65%)', opacity: 0 } }, stage);
    const plus = C.h('div', { class: 'ctr', style: { position: 'absolute', left: W / 2 - 40 + 'px', top: cy - 40 + 'px', width: '80px', height: '80px', borderRadius: '50%', background: '#fff', color: BL, fontSize: '60px', fontWeight: 900, opacity: 0, zIndex: 3 } }, stage, '+');
    const flash = C.h('div', { style: { position: 'absolute', inset: 0, background: '#fff', opacity: 0, zIndex: 6 } }, stage);
    const mk = (brand) => {
      const w = C.h('div', { style: { position: 'absolute', left: 0, top: 0, width: '220px', height: '260px', zIndex: 4 } }, stage);
      const ring = C.h('div', { class: 'ctr', style: { width: '220px', height: '220px', borderRadius: '50%', background: '#fff', border: '8px solid #d5d8dd', boxSizing: 'border-box' } }, w);
      C.chip(brand, 140, ring);
      const nm = C.h('div', { style: { textAlign: 'center', fontSize: '30px', fontWeight: 900, color: '#fff', marginTop: '10px', letterSpacing: '1px' } }, w, (C.brand(brand) || {}).name || brand);
      return { w, ring, nm };
    };
    const L = mk(p.left || 'TSLA'), Rr = mk(p.rightBrand || 'SPACEX');
    const bolt = C.h('div', { style: { position: 'absolute', left: W / 2 - 60 + 'px', top: 0, width: '120px', height: SH + 'px', opacity: 0, zIndex: 5 } }, stage);
    bolt.innerHTML = `<svg viewBox="0 0 120 ${SH}" width="120" height="${SH}"><path d="M70 0 L40 ${SH * 0.3} L80 ${SH * 0.36} L35 ${SH * 0.66} L75 ${SH * 0.7} L50 ${SH}" fill="none" stroke="#fff" stroke-width="14" stroke-linejoin="round" style="filter:drop-shadow(0 0 18px #ffd84d) drop-shadow(0 0 30px #ff4a3d)"/><path d="M70 0 L40 ${SH * 0.3} L80 ${SH * 0.36} L35 ${SH * 0.66} L75 ${SH * 0.7} L50 ${SH}" fill="none" stroke="#ffd84d" stroke-width="5" stroke-linejoin="round"/></svg>`;
    const sparks = [...Array(16)].map((_, i) => ({ e: C.h('div', { style: { position: 'absolute', left: W / 2 + 'px', top: cy + 'px', width: '12px', height: '12px', borderRadius: '50%', background: i % 2 ? '#ffd84d' : '#ff7a3d', boxShadow: '0 0 12px #ffd84d', opacity: 0, zIndex: 5 } }, stage), a: (i / 16) * Math.PI * 2, d: 120 + C.rand(i * 3) * 160 }));
    const badge = p.badge ? C.h('div', { style: { position: 'absolute', left: '30px', top: '22px', padding: '10px 22px', borderRadius: '18px', background: RD, color: '#fff', fontSize: (p.badgeSize || 60) + 'px', fontWeight: 900, whiteSpace: 'nowrap', boxShadow: '0 10px 26px rgba(229,57,47,.55)', opacity: 0, zIndex: 7 } }, stage, p.badge) : null;
    const win = p.winner ? C.h('div', { style: { position: 'absolute', right: '40px', top: '26px', padding: '8px 20px', borderRadius: '14px', background: G, color: '#fff', fontSize: '34px', fontWeight: 900, letterSpacing: '1px', whiteSpace: 'nowrap', opacity: 0, zIndex: 7 } }, stage, p.winner) : null;
    let sub;
    if (p.sub) { sub = C.h('div', { style: { fontSize: (p.subSize || 42) + 'px', fontWeight: 900, color: INK, marginTop: '24px', textAlign: 'center', opacity: 0 } }, card); sub.innerHTML = T.rich(p.sub, RD); }
    if (p.stamp) C.h('div', { style: { height: (p.stampRow || 120) + 'px' } }, card);
    const stamp = p.stamp ? stampEl(card, p.stamp, RD, 0, 0, p.stampSize || 64) : null;
    if (stamp) { stamp.style.left = '50%'; stamp.style.top = 'auto'; stamp.style.bottom = '30px'; stamp.style.zIndex = 10; }
    const meetAt = p.meetAt ?? 0.85, breakAt = p.breakAt ?? 1.7, badgeAt = p.badgeAt ?? breakAt + 0.7, winAt = p.winAt ?? badgeAt + 0.5, subAt = p.subAt ?? winAt + 0.6, stampAt = p.stampAt ?? subAt + 0.6;
    ctx.cue('whoosh', 0.05, 0.8); ctx.cue('riser', 0.4, 0.45); ctx.cue('shine', meetAt, 0.5);
    ctx.cue('crack', breakAt, 0.9); ctx.cue('impact', breakAt, 0.9); ctx.cue('whoosh-down', breakAt + 0.2, 0.5);
    if (badge) { ctx.cue('downer', badgeAt, 0.55); ctx.cue('pop', badgeAt, 0.5); }
    if (win) ctx.cue('ding', winAt, 0.6); if (sub) ctx.cue('pop', subAt, 0.5); if (stamp) ctx.cue('stamp', stampAt, 0.95);
    return (t) => {
      T.enter(card, t);
      const ph = (t * 1.6) % 1; dot.style.boxShadow = `0 0 0 ${ph * 12}px rgba(255,255,255,${0.6 * (1 - ph)})`;
      const ka = C.k(t, 0.05, meetAt - 0.05, 'expo');
      const kb = C.k(t, breakAt, 0.5, 'out');
      const broke = t >= breakAt;
      const pull = broke ? 0 : 6 * Math.sin(t * 40) * C.k(t, meetAt, 0.6);
      // left chip
      const lx0 = -260, lxM = W / 2 - 230, lxE = 50;
      const lx = broke ? lxM + (lxE - lxM) * kb : lx0 + (lxM - lx0) * ka + pull;
      const ly = cy - 110 + (broke ? kb * 60 + C.k(t, breakAt + 0.4, 1.2, 'inOut') * 20 : 0);
      L.w.style.transform = `translate(${lx}px, ${ly}px) rotate(${broke ? -16 * kb + Math.sin(t * 3) * 2 : 0}deg)`;
      L.ring.style.borderColor = broke ? RD : '#d5d8dd';
      L.ring.style.boxShadow = broke ? `0 0 ${30 + 20 * Math.sin(t * 6)}px rgba(229,57,47,.7)` : '0 10px 30px rgba(0,0,0,.4)';
      L.w.style.filter = broke ? `saturate(${1 - 0.5 * kb})` : 'none';
      // right chip
      const rx0 = W + 40, rxM = W / 2 + 10, rxE = W - 270;
      const rx = broke ? rxM + (rxE - rxM) * kb : rx0 + (rxM - rx0) * ka - pull;
      const ry = cy - 110 - (broke ? kb * 20 + Math.sin(t * 2.4) * 8 : 0);
      Rr.w.style.transform = `translate(${rx}px, ${ry}px)`;
      Rr.ring.style.borderColor = t > winAt ? G : '#d5d8dd';
      Rr.ring.style.boxShadow = t > winAt ? `0 0 ${30 + 20 * Math.sin(t * 5)}px rgba(13,159,92,.75)` : '0 10px 30px rgba(0,0,0,.4)';
      glow.style.opacity = broke ? Math.max(0, 1 - (t - breakAt) * 4) : C.k(t, meetAt - 0.2, 0.6) * (0.7 + 0.3 * Math.sin(t * 14));
      plus.style.opacity = broke ? 0 : C.k(t, meetAt, 0.15);
      plus.style.transform = `scale(${Math.max(0, C.k(t, meetAt, 0.35, 'back'))})`;
      bolt.style.opacity = t > breakAt - 0.05 && t < breakAt + 0.5 ? (Math.sin(t * 70) > -0.3 ? 1 : 0.3) : 0;
      flash.style.opacity = t > breakAt - 0.05 ? Math.max(0, 0.85 - (t - breakAt) * 4) : 0;
      sparks.forEach((s) => { const u = C.k(t, breakAt, 0.8, 'out'); s.e.style.opacity = t < breakAt ? 0 : 1 - C.k(t, breakAt + 0.4, 0.5); s.e.style.transform = `translate(${Math.cos(s.a) * s.d * u}px, ${Math.sin(s.a) * s.d * u + 80 * u * u}px)`; });
      if (badge) { const k = C.k(t, badgeAt, 0.35, 'back'); badge.style.opacity = C.k(t, badgeAt, 0.1); badge.style.transform = `scale(${Math.max(0, k)}) rotate(-4deg)`; }
      if (win) { win.style.opacity = t < winAt ? 0 : 0.75 + 0.25 * Math.sin(t * 8); win.style.transform = `scale(${Math.max(0, C.k(t, winAt, 0.35, 'back'))})`; }
      if (sub) { sub.style.opacity = C.k(t, subAt, 0.15); sub.style.transform = `translateY(${(1 - C.k(t, subAt, 0.3, 'out')) * 24}px)`; }
      if (stamp) { const kS = C.k(t, stampAt, 0.35, 'back'); stamp.style.opacity = C.k(t, stampAt, 0.1); stamp.style.transform = `translateX(-50%) scale(${Math.max(0, kS) * (1 + 0.8 * (1 - Math.min(1, kS)))}) rotate(-6deg)`; }
      let shake = stamp && t > stampAt && t < stampAt + 0.3 ? Math.sin(t * 80) * 8 * (stampAt + 0.3 - t) / 0.3 : 0;
      if (t > breakAt && t < breakAt + 0.4) shake += Math.sin(t * 95) * 12 * (breakAt + 0.4 - t) / 0.4;
      card.style.translate = `${shake}px 0`;
    };
  };

  // -------------------------------------------------------------- trFuse ---
  // Deadline hook: a bomb carrying a brand chip, a burning fuse that runs from
  // a calendar page (e.g. MITTWOCH 9. DEZ) toward the bomb, a racing countdown
  // timer, red flash, badge, sub and stamp. Everything stays in the stage.
  S.trFuse = (st, p, ctx) => {
    const card = T.card(st, { pad: 40, ...p.card });
    const head = C.h('div', { class: 'ctr', style: { justifyContent: 'space-between', gap: '16px' } }, card);
    const tag = C.h('div', { style: { display: 'inline-flex', alignItems: 'center', gap: '12px', padding: '10px 22px', borderRadius: '14px', background: RD, color: '#fff', fontSize: '32px', fontWeight: 900, letterSpacing: '2px' } }, head);
    const dot = C.h('span', { style: { width: '16px', height: '16px', borderRadius: '50%', background: '#fff' } }, tag);
    tag.insertAdjacentHTML('beforeend', `<span>${p.tag || 'COUNTDOWN'}</span>`);
    if (p.right) C.h('div', { style: { fontSize: '30px', fontWeight: 800, color: GR } }, head, p.right);
    const hl = C.h('div', { style: { fontSize: (p.size || 68) + 'px', fontWeight: 900, color: INK, letterSpacing: '-1.5px', lineHeight: 1.06, margin: '20px 0 24px' } }, card);
    hl.innerHTML = T.rich(p.title || '', RD);
    const SH = p.stageH || 580, W = 904;
    const stage = C.h('div', { style: { position: 'relative', height: SH + 'px', borderRadius: '30px', overflow: 'hidden', background: 'radial-gradient(circle at 30% 60%,#2a1d14 0%,#0b0c10 75%)' } }, card);
    stage.dataset.own = 1;
    const tint = C.h('div', { style: { position: 'absolute', inset: 0, background: 'radial-gradient(circle at 30% 60%, rgba(229,57,47,.55), rgba(229,57,47,0) 70%)', opacity: 0 } }, stage);
    // bomb
    const BX = 230, BY = SH - 230, BR = 140;
    const bomb = C.h('div', { style: { position: 'absolute', left: BX - BR + 'px', top: BY - BR + 'px', width: 2 * BR + 'px', height: 2 * BR + 'px', zIndex: 3 } }, stage);
    C.h('div', { style: { position: 'absolute', left: BR - 34 + 'px', top: '-30px', width: '68px', height: '50px', borderRadius: '10px', background: 'linear-gradient(90deg,#4a4f57,#8b9099,#3c4048)' } }, bomb);
    const ball = C.h('div', { class: 'ctr', style: { position: 'absolute', inset: 0, borderRadius: '50%', background: 'radial-gradient(circle at 35% 30%,#5b606a,#15171b 60%,#050506)', boxShadow: '0 20px 40px rgba(0,0,0,.6)' } }, bomb);
    C.chip(p.brand || 'NVDA', 110, ball);
    // calendar
    const CX = W - 300, CY = 36;
    const cal = C.h('div', { style: { position: 'absolute', left: CX + 'px', top: CY + 'px', width: '260px', borderRadius: '22px', overflow: 'hidden', background: '#fff', boxShadow: '0 14px 30px rgba(0,0,0,.5)', textAlign: 'center', zIndex: 4 } }, stage);
    C.h('div', { style: { background: RD, color: '#fff', fontSize: '32px', fontWeight: 900, padding: '10px 0', letterSpacing: '2px' } }, cal, p.day || 'MITTWOCH');
    C.h('div', { style: { fontSize: '76px', fontWeight: 900, color: INK, padding: '8px 0 14px', letterSpacing: '-2px' } }, cal, p.date || '9. DEZ');
    // timer
    const tm = C.h('div', { style: { position: 'absolute', left: CX - 20 + 'px', top: CY + 210 + 'px', width: '300px', padding: '12px 0', borderRadius: '18px', background: '#0b0d12', border: '4px solid #3a2020', textAlign: 'center', fontFamily: 'ui-monospace,Menlo,Consolas,monospace', fontSize: '58px', fontWeight: 800, color: '#ff4a3d', textShadow: '0 0 18px rgba(255,74,61,.8)', zIndex: 4 } }, stage, '48:00:00');
    // fuse
    const fz = C.h('div', { style: { position: 'absolute', inset: 0, zIndex: 2 } }, stage);
    const fx0 = CX + 130, fy0 = CY + 330, fx1 = BX + 10, fy1 = BY - BR - 26;
    fz.innerHTML = `<svg viewBox="0 0 ${W} ${SH}" width="${W}" height="${SH}" style="position:absolute;left:0;top:0"><path d="M${fx0} ${fy0} C ${fx0 - 40} ${fy0 + 140}, ${fx0 - 260} ${fy0 + 20}, ${(fx0 + fx1) / 2} ${fy1 - 30} S ${fx1 + 60} ${fy1 - 90}, ${fx1} ${fy1}" fill="none" stroke="#c9a46a" stroke-width="10" stroke-linecap="round" stroke-dasharray="6 6" opacity=".9"/></svg>`;
    const path = fz.querySelector('path');
    const FL = path.getTotalLength();
    path.setAttribute('stroke-dasharray', `${FL} ${FL}`);
    const spark = C.h('div', { style: { position: 'absolute', left: 0, top: 0, width: '44px', height: '44px', borderRadius: '50%', background: 'radial-gradient(circle,#fff 0%,#ffd84d 35%,rgba(255,122,61,.6) 60%,rgba(255,122,61,0) 72%)', opacity: 0, zIndex: 5 } }, stage);
    const bits = [...Array(10)].map((_, i) => ({ e: C.h('div', { style: { position: 'absolute', left: 0, top: 0, width: '6px', height: '6px', borderRadius: '50%', background: i % 2 ? '#ffd84d' : '#fff', opacity: 0, zIndex: 5 } }, stage), a: C.rand(i * 7) * Math.PI * 2, s: 0.6 + C.rand(i * 3) }));
    const badge = p.badge ? C.h('div', { style: { position: 'absolute', right: '24px', top: SH - 120 + 'px', padding: '10px 22px', borderRadius: '18px', background: RD, color: '#fff', fontSize: (p.badgeSize || 54) + 'px', fontWeight: 900, whiteSpace: 'nowrap', boxShadow: '0 10px 26px rgba(229,57,47,.55)', opacity: 0, zIndex: 7 } }, stage, p.badge) : null;
    let sub;
    if (p.sub) { sub = C.h('div', { style: { fontSize: (p.subSize || 42) + 'px', fontWeight: 900, color: INK, marginTop: '24px', textAlign: 'center', opacity: 0 } }, card); sub.innerHTML = T.rich(p.sub, RD); }
    if (p.stamp) C.h('div', { style: { height: (p.stampRow || 120) + 'px' } }, card);
    const stamp = p.stamp ? stampEl(card, p.stamp, RD, 0, 0, p.stampSize || 64) : null;
    if (stamp) { stamp.style.left = '50%'; stamp.style.top = 'auto'; stamp.style.bottom = '30px'; stamp.style.zIndex = 10; }
    const lightAt = p.lightAt ?? 0.7, burnDur = p.burnDur ?? 2.6, hitAt = lightAt + burnDur, badgeAt = p.badgeAt ?? hitAt + 0.1, subAt = p.subAt ?? badgeAt + 0.6, stampAt = p.stampAt ?? subAt + 0.6;
    const H0 = (p.timerFrom ?? 48) * 3600, H1 = p.timerTo ?? 36 * 3600 + 47 * 60 + 12;
    const fmt = (s) => [Math.floor(s / 3600), Math.floor(s / 60) % 60, Math.floor(s) % 60].map((v) => String(v).padStart(2, '0')).join(':');
    ctx.cue('whoosh', 0, 0.8); ctx.cue('alert', 0.3, 0.45); ctx.cue('ping', lightAt, 0.5); ctx.cue('riser', lightAt, 0.45);
    for (let i = 0; i < 10; i++) ctx.cue('tick', lightAt + i * (burnDur / 10), 0.5);
    ctx.cue('impact', hitAt, 0.95); ctx.cue('error', hitAt + 0.05, 0.45);
    if (badge) ctx.cue('downer', badgeAt, 0.55); if (sub) ctx.cue('pop', subAt, 0.5); if (stamp) ctx.cue('stamp', stampAt, 0.95);
    return (t) => {
      T.enter(card, t);
      const ph = (t * 1.6) % 1; dot.style.boxShadow = `0 0 0 ${ph * 12}px rgba(255,255,255,${0.6 * (1 - ph)})`;
      const hit = t >= hitAt;
      const wob = hit ? Math.sin(t * 40) * 6 * Math.exp(-(t - hitAt) * 2) + Math.sin(t * 9) * 1.5 : Math.sin(t * 18) * C.k(t, lightAt + burnDur * 0.6, 0.8) * 3;
      bomb.style.transform = `translateY(${(1 - C.k(t, 0.05, 0.5, 'back')) * 300}px) rotate(${wob}deg) scale(${hit ? 1 + 0.05 * Math.sin(t * 10) : 1})`;
      ball.style.boxShadow = hit ? `0 0 ${40 + 30 * Math.sin(t * 9)}px rgba(229,57,47,.8)` : '0 20px 40px rgba(0,0,0,.6)';
      cal.style.transform = `translateY(${(1 - C.k(t, 0.2, 0.5, 'back')) * -260}px) rotate(${hit ? Math.sin(t * 30) * 2 * Math.exp(-(t - hitAt) * 2) : 3}deg)`;
      tm.style.opacity = C.k(t, 0.35, 0.2);
      const kt = C.k(t, lightAt, burnDur + 0.4, 'out');
      tm.textContent = fmt(H0 - (H0 - H1) * kt);
      tm.style.borderColor = hit && Math.sin(t * 10) > 0 ? RD : '#3a2020';
      const kb = C.k(t, lightAt, burnDur, 'inOut');
      const burnt = FL * kb;
      path.setAttribute('stroke-dashoffset', -burnt);
      path.style.opacity = C.k(t, 0.3, 0.3) * 0.9;
      const pt = path.getPointAtLength(Math.min(FL, burnt));
      const on = t > lightAt && !hit;
      spark.style.opacity = on ? 0.8 + 0.2 * Math.sin(t * 50) : 0;
      spark.style.transform = `translate(${pt.x - 22}px, ${pt.y - 22}px) scale(${0.85 + 0.3 * Math.sin(t * 37)})`;
      bits.forEach((b, i) => { const u = (t * 3 * b.s + i * 0.1) % 1; b.e.style.opacity = on ? 1 - u : 0; b.e.style.transform = `translate(${pt.x + Math.cos(b.a + t) * 40 * u}px, ${pt.y + Math.sin(b.a + t) * 40 * u - 20 * u}px)`; });
      tint.style.opacity = hit ? 0.5 * Math.exp(-(t - hitAt) * 2.5) + 0.25 * (0.5 + 0.5 * Math.sin(t * 5)) : 0;
      if (badge) { const k = C.k(t, badgeAt, 0.35, 'back'); badge.style.opacity = C.k(t, badgeAt, 0.1); badge.style.transform = `scale(${Math.max(0, k)}) rotate(-4deg)`; }
      if (sub) { sub.style.opacity = C.k(t, subAt, 0.15); sub.style.transform = `translateY(${(1 - C.k(t, subAt, 0.3, 'out')) * 24}px)`; }
      if (stamp) { const kS = C.k(t, stampAt, 0.35, 'back'); stamp.style.opacity = C.k(t, stampAt, 0.1); stamp.style.transform = `translateX(-50%) scale(${Math.max(0, kS) * (1 + 0.8 * (1 - Math.min(1, kS)))}) rotate(-6deg)`; }
      let shake = stamp && t > stampAt && t < stampAt + 0.3 ? Math.sin(t * 80) * 8 * (stampAt + 0.3 - t) / 0.3 : 0;
      if (t > hitAt && t < hitAt + 0.35) shake += Math.sin(t * 95) * 11 * (hitAt + 0.35 - t) / 0.35;
      card.style.translate = `${shake}px 0`;
    };
  };

  // --------------------------------------------------------------- trDuo ---
  // Joint-account hook: the old bank rate gets struck through in red, two
  // broker cards ("DU" / "PARTNER") fly in and dock onto one shared account,
  // a green rate counts up, coins rain, sub + stamp. Everything in-stage.
  S.trDuo = (st, p, ctx) => {
    const card = T.card(st, { pad: 40, ...p.card });
    const head = C.h('div', { class: 'ctr', style: { justifyContent: 'space-between', gap: '16px' } }, card);
    const tag = C.h('div', { style: { display: 'inline-flex', alignItems: 'center', gap: '12px', padding: '10px 22px', borderRadius: '14px', background: G, color: '#fff', fontSize: '32px', fontWeight: 900, letterSpacing: '2px' } }, head);
    const dot = C.h('span', { style: { width: '16px', height: '16px', borderRadius: '50%', background: '#fff' } }, tag);
    tag.insertAdjacentHTML('beforeend', `<span>${p.tag || 'NEU'}</span>`);
    if (p.right) C.h('div', { style: { fontSize: '30px', fontWeight: 800, color: GR } }, head, p.right);
    const hl = C.h('div', { style: { fontSize: (p.size || 70) + 'px', fontWeight: 900, color: INK, letterSpacing: '-1.5px', lineHeight: 1.06, margin: '20px 0 24px' } }, card);
    hl.innerHTML = T.rich(p.title || '', G);
    const SH = p.stageH || 560, W = 904;
    const stage = C.h('div', { style: { position: 'relative', height: SH + 'px', borderRadius: '30px', overflow: 'hidden', background: 'radial-gradient(circle at 50% 70%,#123a2a 0%,#0a1210 75%)' } }, card);
    stage.dataset.own = 1;
    const glow = C.h('div', { style: { position: 'absolute', left: W / 2 - 300 + 'px', top: SH - 420 + 'px', width: '600px', height: '420px', borderRadius: '50%', background: 'radial-gradient(ellipse,rgba(13,159,92,.7),rgba(13,159,92,0) 65%)', opacity: 0 } }, stage);
    // old bank tile
    const old = C.h('div', { style: { position: 'absolute', left: '30px', top: '30px', width: '300px', padding: '18px 22px', boxSizing: 'border-box', borderRadius: '22px', background: '#fff', zIndex: 3 } }, stage);
    C.h('div', { style: { fontSize: '28px', fontWeight: 800, color: GR } }, old, '🏦 ' + (p.oldLabel || 'Ø Bank'));
    const oldV = C.h('div', { style: { fontSize: '84px', fontWeight: 900, color: INK, letterSpacing: '-2px', lineHeight: 1.05 } }, old, p.old || '0,5 %');
    const strike = C.h('div', { style: { position: 'absolute', left: '14px', right: '14px', top: '50%', height: '10px', borderRadius: '5px', background: RD, transformOrigin: '0 50%', transform: 'rotate(-12deg) scaleX(0)' } }, old);
    // new rate
    const rate = C.h('div', { style: { position: 'absolute', right: '30px', top: '18px', textAlign: 'right', zIndex: 3 } }, stage);
    C.h('div', { style: { fontSize: '28px', fontWeight: 800, color: '#9fe3c0' } }, rate, 'Zinsen p. a.');
    const rateV = C.h('div', { style: { fontSize: '150px', fontWeight: 900, color: '#2fd17f', letterSpacing: '-4px', lineHeight: 1, whiteSpace: 'nowrap', textShadow: '0 0 30px rgba(47,209,127,.5)' } }, rate, '');
    // shared account
    const acc = C.h('div', { style: { position: 'absolute', left: W / 2 - 210 + 'px', top: SH - 200 + 'px', width: '420px', height: '170px', borderRadius: '26px', background: '#fff', boxShadow: '0 16px 40px rgba(0,0,0,.5)', padding: '70px 24px 0', boxSizing: 'border-box', textAlign: 'center', zIndex: 2 } }, stage);
    C.h('div', { style: { fontSize: '34px', fontWeight: 900, color: INK } }, acc, 'Gemeinsames Konto');
    C.h('div', { style: { fontSize: '24px', fontWeight: 800, color: GR, marginTop: '4px', letterSpacing: '1px' } }, acc, '1 IBAN · DE•• •••• ••••');
    const mkCard = (name, side) => {
      const c = C.h('div', { style: { position: 'absolute', left: 0, top: 0, width: '250px', height: '158px', borderRadius: '18px', background: 'linear-gradient(135deg,#2a2d33,#0d0e11)', border: '2px solid #4a4f57', boxShadow: '0 14px 30px rgba(0,0,0,.6)', zIndex: 4 } }, stage);
      const lg = C.h('div', { style: { position: 'absolute', left: '16px', top: '14px' } }, c); C.chip(p.brand || 'TR', 44, lg);
      C.h('div', { style: { position: 'absolute', left: '18px', top: '72px', width: '46px', height: '34px', borderRadius: '7px', background: 'linear-gradient(135deg,#f4d58d,#b8902f)' } }, c);
      C.h('div', { style: { position: 'absolute', right: '18px', bottom: '14px', fontSize: '28px', fontWeight: 900, color: '#fff', letterSpacing: '2px' } }, c, name);
      return { c, side };
    };
    const A = mkCard(p.nameA || 'DU', -1), Bc = mkCard(p.nameB || 'PARTNER', 1);
    const coins = [...Array(14)].map((_, i) => ({ e: C.h('div', { class: 'ctr', style: { position: 'absolute', left: 30 + C.rand(i * 5 + 1) * (W - 90) + 'px', top: 0, width: '46px', height: '46px', borderRadius: '50%', background: 'radial-gradient(circle at 35% 30%,#fff1b8,#f2c230 55%,#b98a10)', color: '#7a5a00', fontSize: '28px', fontWeight: 900, opacity: 0, zIndex: 1 } }, stage, '€'), off: C.rand(i * 9) * 1.4, sp: 0.8 + C.rand(i * 3) * 0.6 }));
    let sub;
    if (p.sub) { sub = C.h('div', { style: { fontSize: (p.subSize || 42) + 'px', fontWeight: 900, color: INK, marginTop: '24px', textAlign: 'center', opacity: 0 } }, card); sub.innerHTML = T.rich(p.sub, RD); }
    if (p.stamp) C.h('div', { style: { height: (p.stampRow || 120) + 'px' } }, card);
    const stamp = p.stamp ? stampEl(card, p.stamp, G, 0, 0, p.stampSize || 64) : null;
    if (stamp) { stamp.style.left = '50%'; stamp.style.top = 'auto'; stamp.style.bottom = '30px'; stamp.style.zIndex = 10; }
    const oldAt = 0.2, strikeAt = p.strikeAt ?? 0.9, cardAt = p.cardAt ?? 1.2, dockAt = cardAt + 0.55, rateAt = p.rateAt ?? dockAt + 0.15, rd = 0.9;
    const subAt = p.subAt ?? rateAt + rd + 0.8, stampAt = p.stampAt ?? subAt + 0.7;
    const target = parseFloat(String(p.rate || '2,5 %').replace(',', '.')) || 2.5;
    ctx.cue('whoosh', 0, 0.7); ctx.cue('pop', oldAt + 0.1, 0.4); ctx.cue('marker', strikeAt, 0.7); ctx.cue('error', strikeAt + 0.05, 0.4);
    ctx.cue('whoosh', cardAt, 0.6); ctx.cue('lock', dockAt, 0.6); ctx.cue('shine', dockAt + 0.05, 0.5);
    for (let i = 0; i < 5; i++) ctx.cue('tick', rateAt + i * rd / 5, 0.4);
    ctx.cue('success', rateAt + rd, 0.6); ctx.cue('coins', rateAt + rd, 0.5);
    if (sub) ctx.cue('pop', subAt, 0.5); if (stamp) ctx.cue('stamp', stampAt, 0.95);
    return (t) => {
      T.enter(card, t);
      const ph = (t * 1.6) % 1; dot.style.boxShadow = `0 0 0 ${ph * 12}px rgba(255,255,255,${0.6 * (1 - ph)})`;
      old.style.transform = `scale(${Math.max(0.001, C.k(t, oldAt, 0.35, 'back'))}) rotate(${t > strikeAt && t < strikeAt + 0.4 ? Math.sin(t * 70) * 3 : 0}deg)`;
      strike.style.transform = `rotate(-12deg) scaleX(${C.k(t, strikeAt, 0.25, 'out')})`;
      oldV.style.color = t > strikeAt ? RD : INK; old.style.opacity = t > strikeAt + 0.6 ? 0.75 : 1;
      [A, Bc].forEach((o) => {
        const k = C.k(t, cardAt, 0.55, 'expo');
        const x0 = o.side < 0 ? -300 : W + 50, x1 = o.side < 0 ? W / 2 - 262 : W / 2 + 12;
        const y = SH - 322 + (t > dockAt ? -Math.abs(Math.sin((t - dockAt) * 3)) * 6 * Math.exp(-(t - dockAt) * 1.5) : 0);
        o.c.style.transform = `translate(${x0 + (x1 - x0) * k}px, ${y}px) rotate(${o.side * (8 + (1 - k) * 20)}deg)`;
      });
      acc.style.transform = `translateY(${(1 - C.k(t, cardAt - 0.2, 0.5, 'back')) * 260}px)`;
      acc.style.boxShadow = t > dockAt ? `0 16px 40px rgba(0,0,0,.5), 0 0 ${30 + 14 * Math.sin(t * 5)}px rgba(47,209,127,.7)` : '0 16px 40px rgba(0,0,0,.5)';
      glow.style.opacity = C.k(t, dockAt, 0.4) * (0.7 + 0.3 * Math.sin(t * 4));
      const kr = C.k(t, rateAt, rd, 'out');
      rateV.textContent = t < rateAt ? '' : (target * kr).toFixed(1).replace('.', ',') + ' %';
      rateV.style.transform = `scale(${1 + 0.08 * Math.sin(Math.PI * C.k(t, rateAt + rd - 0.05, 0.35))})`;
      coins.forEach((c) => { const tt = t - rateAt - rd - c.off; if (tt < 0) { c.e.style.opacity = 0; return; } const u = (tt * c.sp) % 1.6 / 1.6; const y = 190 + u * (SH - 170); c.e.style.opacity = y > SH - 90 ? Math.max(0, (SH - 40 - y) / 50) : Math.min(0.95, (y - 190) / 40); c.e.style.transform = `translateY(${y}px) rotate(${u * 360}deg)`; });
      if (sub) { sub.style.opacity = C.k(t, subAt, 0.15); sub.style.transform = `translateY(${(1 - C.k(t, subAt, 0.3, 'out')) * 24}px)`; }
      if (stamp) { const kS = C.k(t, stampAt, 0.35, 'back'); stamp.style.opacity = C.k(t, stampAt, 0.1); stamp.style.transform = `translateX(-50%) scale(${Math.max(0, kS) * (1 + 0.8 * (1 - Math.min(1, kS)))}) rotate(-6deg)`; }
      let shake = stamp && t > stampAt && t < stampAt + 0.3 ? Math.sin(t * 80) * 8 * (stampAt + 0.3 - t) / 0.3 : 0;
      if (t > dockAt && t < dockAt + 0.25) shake += Math.sin(t * 90) * 6 * (dockAt + 0.25 - t) / 0.25;
      card.style.translate = `${shake}px 0`;
    };
  };

  // -------------------------------------------------------------- trTwin ---
  // Two-mystery-stocks hook: two hidden tiles ("?"), in each a red price line
  // crashes (drop badge), then a green arrow shoots up to an analyst-target
  // badge. No names revealed. Everything stays inside the tiles.
  S.trTwin = (st, p, ctx) => {
    const card = T.card(st, { pad: 40, ...p.card });
    const head = C.h('div', { class: 'ctr', style: { justifyContent: 'space-between', gap: '16px' } }, card);
    const tag = C.h('div', { style: { display: 'inline-flex', alignItems: 'center', gap: '12px', padding: '10px 22px', borderRadius: '14px', background: INK, color: '#fff', fontSize: '32px', fontWeight: 900, letterSpacing: '2px' } }, head);
    const dot = C.h('span', { style: { width: '16px', height: '16px', borderRadius: '50%', background: '#fff' } }, tag);
    tag.insertAdjacentHTML('beforeend', `<span>${p.tag || '2 AKTIEN'}</span>`);
    if (p.right) C.h('div', { style: { fontSize: '30px', fontWeight: 800, color: GR } }, head, p.right);
    const hl = C.h('div', { style: { fontSize: (p.size || 64) + 'px', fontWeight: 900, color: INK, letterSpacing: '-1.5px', lineHeight: 1.06, margin: '20px 0 24px' } }, card);
    hl.innerHTML = T.rich(p.title || '', G);
    const TH = p.tileH || 580;
    const grid = C.h('div', { style: { display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '24px' } }, card); grid.dataset.own = 1;
    const RED = 'M14 34 L62 52 L104 42 L150 96 L196 84 L246 146 L292 132 L346 196';
    const tiles = (p.items || [{}, {}]).map((it, i) => {
      const w = C.h('div', { style: { position: 'relative', height: TH + 'px', borderRadius: '30px', overflow: 'hidden', background: 'linear-gradient(160deg,#23262d,#0b0c0f)', boxShadow: '0 12px 28px rgba(0,0,0,.3)' } }, grid);
      const sheen = C.h('div', { style: { position: 'absolute', top: '-20%', bottom: '-20%', width: '40%', background: 'linear-gradient(90deg,transparent,rgba(255,255,255,.13),transparent)', transform: 'skewX(-18deg)' } }, w);
      const q = C.h('div', { style: { position: 'absolute', left: 0, right: 0, top: '22px', textAlign: 'center', fontSize: '150px', fontWeight: 900, color: '#fff', lineHeight: 1, textShadow: '0 0 30px rgba(255,255,255,.35)' } }, w, '?');
      C.h('div', { style: { position: 'absolute', left: 0, right: 0, top: '178px', textAlign: 'center', fontSize: '26px', fontWeight: 900, color: '#9aa0a8', letterSpacing: '3px' } }, w, it.hint || `AKTIE ${i + 1}`);
      const ch = C.h('div', { style: { position: 'absolute', left: '20px', right: '20px', top: '236px', height: '230px' } }, w);
      ch.innerHTML = `<svg viewBox="0 0 380 230" width="100%" height="230" preserveAspectRatio="none"><path class="r" d="${RED}" fill="none" stroke="${RD}" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/><path class="g" d="M346 196 C 360 150, 330 80, 356 22" fill="none" stroke="#2fd17f" stroke-width="9" stroke-linecap="round" stroke-dasharray="14 10"/><path class="h" d="M338 40 L356 14 L372 42" fill="none" stroke="#2fd17f" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
      const red = ch.querySelector('.r'), grn = ch.querySelector('.g'), hd = ch.querySelector('.h');
      const RL = red.getTotalLength(), GL = grn.getTotalLength();
      red.setAttribute('stroke-dasharray', `${RL} ${RL}`);
      const drop = C.h('div', { style: { position: 'absolute', left: '22px', bottom: '22px', padding: '8px 18px', borderRadius: '14px', background: RD, color: '#fff', fontSize: '46px', fontWeight: 900, whiteSpace: 'nowrap', opacity: 0 } }, w, it.drop || '−40 %');
      const upB = C.h('div', { style: { position: 'absolute', right: '62px', top: '236px', padding: '6px 16px', borderRadius: '14px', background: '#2fd17f', color: '#06331d', fontSize: '42px', fontWeight: 900, whiteSpace: 'nowrap', opacity: 0, boxShadow: '0 0 24px rgba(47,209,127,.6)' } }, w, it.up || '+50 %?');
      const upL = p.upLabel ? C.h('div', { style: { position: 'absolute', right: '20px', bottom: '30px', fontSize: '20px', fontWeight: 800, color: '#9fe3c0', textAlign: 'right', opacity: 0, maxWidth: '170px', lineHeight: 1.2 } }, w, p.upLabel) : null;
      const d = i * 0.25;
      return { w, sheen, q, red, grn, hd, RL, GL, drop, upB, upL, popAt: 0.1 + d, redAt: 0.6 + d, upAt: 2.2 + d * 1.4 };
    });
    let sub;
    if (p.sub) { sub = C.h('div', { style: { fontSize: (p.subSize || 42) + 'px', fontWeight: 900, color: INK, marginTop: '24px', textAlign: 'center', opacity: 0 } }, card); sub.innerHTML = T.rich(p.sub, G); }
    if (p.stamp) C.h('div', { style: { height: (p.stampRow || 120) + 'px' } }, card);
    const stamp = p.stamp ? stampEl(card, p.stamp, RD, 0, 0, p.stampSize || 60) : null;
    if (stamp) { stamp.style.left = '50%'; stamp.style.top = 'auto'; stamp.style.bottom = '30px'; stamp.style.zIndex = 10; }
    const last = tiles[tiles.length - 1], subAt = p.subAt ?? last.upAt + 1.0, stampAt = p.stampAt ?? subAt + 0.7;
    ctx.cue('whoosh', 0, 0.8); ctx.cue('alert', 0.25, 0.4);
    tiles.forEach((o) => { ctx.cue('whoosh-down', o.redAt, 0.45); ctx.cue('downer', o.redAt + 0.9, 0.45); ctx.cue('riser', o.upAt - 0.1, 0.4); ctx.cue('ding', o.upAt + 0.6, 0.5); });
    if (sub) ctx.cue('pop', subAt, 0.5); if (stamp) ctx.cue('stamp', stampAt, 0.95);
    return (t) => {
      T.enter(card, t);
      const ph = (t * 1.6) % 1; dot.style.boxShadow = `0 0 0 ${ph * 12}px rgba(255,255,255,${0.6 * (1 - ph)})`;
      tiles.forEach((o, i) => {
        o.w.style.transform = `scale(${Math.max(0.001, C.k(t, o.popAt, 0.4, 'back'))}) rotate(${Math.sin(t * 5 + i * 2) * 1.2}deg)`;
        o.sheen.style.left = `${-50 + ((t * 0.45 + i * 0.3) % 1) * 200}%`;
        o.q.style.transform = `scale(${1 + 0.05 * Math.sin(t * 4 + i)})`;
        const kr = C.k(t, o.redAt, 0.9, 'inOut');
        o.red.setAttribute('stroke-dashoffset', o.RL * (1 - kr));
        o.drop.style.opacity = C.k(t, o.redAt + 0.8, 0.12); o.drop.style.transform = `scale(${Math.max(0, C.k(t, o.redAt + 0.8, 0.35, 'back'))}) rotate(-4deg)`;
        const kg = C.k(t, o.upAt, 0.6, 'out');
        o.grn.style.opacity = t > o.upAt ? 1 : 0;
        o.grn.setAttribute('stroke-dashoffset', 0);
        o.grn.style.clipPath = `inset(${(1 - kg) * 100}% 0 0 0)`;
        o.hd.style.opacity = C.k(t, o.upAt + 0.5, 0.1);
        o.upB.style.opacity = C.k(t, o.upAt + 0.55, 0.12); o.upB.style.transform = `scale(${Math.max(0, C.k(t, o.upAt + 0.55, 0.35, 'back')) * (1 + 0.04 * Math.sin(t * 6))})`;
        if (o.upL) o.upL.style.opacity = C.k(t, o.upAt + 0.8, 0.3);
        o.w.style.boxShadow = t > o.upAt + 0.55 ? `0 12px 28px rgba(0,0,0,.3), 0 0 0 4px rgba(47,209,127,${0.4 + 0.3 * Math.sin(t * 5)})` : '0 12px 28px rgba(0,0,0,.3)';
      });
      if (sub) { sub.style.opacity = C.k(t, subAt, 0.15); sub.style.transform = `translateY(${(1 - C.k(t, subAt, 0.3, 'out')) * 24}px)`; }
      if (stamp) { const kS = C.k(t, stampAt, 0.35, 'back'); stamp.style.opacity = C.k(t, stampAt, 0.1); stamp.style.transform = `translateX(-50%) scale(${Math.max(0, kS) * (1 + 0.8 * (1 - Math.min(1, kS)))}) rotate(-6deg)`; }
      const shake = stamp && t > stampAt && t < stampAt + 0.3 ? Math.sin(t * 80) * 8 * (stampAt + 0.3 - t) / 0.3 : 0;
      card.style.translate = `${shake}px 0`;
    };
  };

  // -------------------------------------------------------------- trFlip ---
  // Trend-reversal hook: a big red arrow points down ("Normal −2,0 %"),
  // trembles, then flips 180° to green with a spark burst ("Jetzt +1,6 %"),
  // streak dots light up ("3× in Folge"), sub + stamp. All in-stage.
  S.trFlip = (st, p, ctx) => {
    const card = T.card(st, { pad: 40, ...p.card });
    const head = C.h('div', { class: 'ctr', style: { justifyContent: 'space-between', gap: '16px' } }, card);
    const tag = C.h('div', { style: { display: 'inline-flex', alignItems: 'center', gap: '12px', padding: '10px 22px', borderRadius: '14px', background: G, color: '#fff', fontSize: '32px', fontWeight: 900, letterSpacing: '2px' } }, head);
    const dot = C.h('span', { style: { width: '16px', height: '16px', borderRadius: '50%', background: '#fff' } }, tag);
    tag.insertAdjacentHTML('beforeend', `<span>${p.tag || 'SIGNAL'}</span>`);
    if (p.right) C.h('div', { style: { fontSize: '30px', fontWeight: 800, color: GR } }, head, p.right);
    const hl = C.h('div', { style: { fontSize: (p.size || 66) + 'px', fontWeight: 900, color: INK, letterSpacing: '-1.5px', lineHeight: 1.06, margin: '20px 0 24px' } }, card);
    hl.innerHTML = T.rich(p.title || '', G);
    const SH = p.stageH || 580, W = 904;
    const stage = C.h('div', { style: { position: 'relative', height: SH + 'px', borderRadius: '30px', overflow: 'hidden', background: 'radial-gradient(circle at 50% 55%,#1b2333 0%,#0a0c11 75%)' } }, card);
    stage.dataset.own = 1;
    const tintR = C.h('div', { style: { position: 'absolute', inset: 0, background: 'radial-gradient(circle at 50% 55%,rgba(229,57,47,.45),rgba(229,57,47,0) 60%)' } }, stage);
    const tintG = C.h('div', { style: { position: 'absolute', inset: 0, background: 'radial-gradient(circle at 50% 55%,rgba(47,209,127,.5),rgba(47,209,127,0) 60%)', opacity: 0 } }, stage);
    const panel = (x, label, val, col) => {
      const b = C.h('div', { style: { position: 'absolute', left: x + 'px', top: '26px', width: '270px', padding: '14px 20px', boxSizing: 'border-box', borderRadius: '20px', background: '#fff', textAlign: 'center', zIndex: 3, opacity: 0 } }, stage);
      C.h('div', { style: { fontSize: '26px', fontWeight: 800, color: GR } }, b, label);
      C.h('div', { style: { fontSize: '68px', fontWeight: 900, color: col, letterSpacing: '-2px', lineHeight: 1.05 } }, b, val);
      return b;
    };
    const pOld = panel(26, p.oldLabel || 'Normal', p.old || '−2,0 %', RD), pNew = panel(W - 296, p.newLabel || 'Jetzt', p.new || '+1,6 %', G);
    const chipW = C.h('div', { style: { position: 'absolute', left: W / 2 - 36 + 'px', top: '40px', zIndex: 3 } }, stage); C.chip(p.brand || 'SPX', 72, chipW);
    const arrow = C.h('div', { style: { position: 'absolute', left: W / 2 - 120 + 'px', top: '150px', width: '240px', height: '290px', zIndex: 2 } }, stage);
    arrow.innerHTML = `<svg viewBox="0 0 240 290" width="240" height="290"><path d="M120 8 L232 132 L162 132 L162 282 L78 282 L78 132 L8 132 Z" stroke-linejoin="round" stroke-width="10"/></svg>`;
    const ap = arrow.querySelector('path');
    const sparks = [...Array(18)].map((_, i) => ({ e: C.h('div', { style: { position: 'absolute', left: W / 2 + 'px', top: '295px', fontSize: 22 + C.rand(i + 2) * 26 + 'px', color: i % 3 ? '#ffd84d' : '#2fd17f', opacity: 0, zIndex: 4 } }, stage, i % 2 ? '✦' : '✧'), a: (i / 18) * Math.PI * 2, d: 150 + C.rand(i * 3) * 170 }));
    const N = p.streak || 3;
    const row = C.h('div', { class: 'ctr', style: { position: 'absolute', left: 0, right: 0, bottom: '26px', gap: '18px', zIndex: 3 } }, stage);
    const dots = [...Array(N)].map(() => C.h('div', { class: 'ctr', style: { width: '58px', height: '58px', borderRadius: '50%', background: '#2b303a', color: '#fff', fontSize: '34px', fontWeight: 900 } }, row, '✓'));
    const sl = C.h('div', { style: { fontSize: '34px', fontWeight: 900, color: '#fff', marginLeft: '8px', opacity: 0 } }, row, p.streakLabel || `${N}× in Folge`);
    let sub;
    if (p.sub) { sub = C.h('div', { style: { fontSize: (p.subSize || 42) + 'px', fontWeight: 900, color: INK, marginTop: '24px', textAlign: 'center', opacity: 0 } }, card); sub.innerHTML = T.rich(p.sub, G); }
    if (p.stamp) C.h('div', { style: { height: (p.stampRow || 120) + 'px' } }, card);
    const stamp = p.stamp ? stampEl(card, p.stamp, G, 0, 0, p.stampSize || 60) : null;
    if (stamp) { stamp.style.left = '50%'; stamp.style.top = 'auto'; stamp.style.bottom = '30px'; stamp.style.zIndex = 10; }
    const oldAt = 0.35, flipAt = p.flipAt ?? 1.7, newAt = flipAt + 0.35, dotAt = flipAt + 0.7, step = 0.3, subAt = p.subAt ?? dotAt + N * step + 0.6, stampAt = p.stampAt ?? subAt + 0.7;
    ctx.cue('whoosh', 0, 0.8); ctx.cue('downer', oldAt, 0.5); ctx.cue('pop', oldAt, 0.4);
    ctx.cue('riser', flipAt - 0.6, 0.45); ctx.cue('whoosh', flipAt, 0.7); ctx.cue('impact', flipAt + 0.3, 0.7); ctx.cue('shine', flipAt + 0.3, 0.6); ctx.cue('success', newAt, 0.5);
    for (let i = 0; i < N; i++) ctx.cue('ping', dotAt + i * step, 0.5);
    if (sub) ctx.cue('pop', subAt, 0.5); if (stamp) ctx.cue('stamp', stampAt, 0.95);
    return (t) => {
      T.enter(card, t);
      const ph = (t * 1.6) % 1; dot.style.boxShadow = `0 0 0 ${ph * 12}px rgba(255,255,255,${0.6 * (1 - ph)})`;
      const kf = C.k(t, flipAt, 0.6, 'back');
      const flipped = t > flipAt + 0.25;
      const tremble = t < flipAt ? Math.sin(t * 50) * 4 * C.k(t, flipAt - 0.7, 0.6) : 0;
      arrow.style.transform = `scale(${Math.max(0.001, C.k(t, 0.1, 0.45, 'back')) * (1 + (flipped ? 0.04 * Math.sin(t * 5) : 0))}) rotate(${180 + 180 * kf + tremble}deg)`;
      const col = flipped ? '#2fd17f' : RD;
      ap.setAttribute('fill', col); ap.setAttribute('stroke', flipped ? '#bff5da' : '#ffb3ad');
      arrow.style.filter = `drop-shadow(0 0 ${24 + 10 * Math.sin(t * 6)}px ${flipped ? 'rgba(47,209,127,.8)' : 'rgba(229,57,47,.7)'})`;
      tintR.style.opacity = flipped ? 0 : 0.6 + 0.3 * Math.sin(t * 6);
      tintG.style.opacity = flipped ? 0.7 + 0.3 * Math.sin(t * 4) : 0;
      pOld.style.opacity = C.k(t, oldAt, 0.15) * (flipped ? 0.55 : 1); pOld.style.transform = `scale(${Math.max(0, C.k(t, oldAt, 0.35, 'back'))})`;
      pNew.style.opacity = C.k(t, newAt, 0.15); pNew.style.transform = `scale(${Math.max(0, C.k(t, newAt, 0.35, 'back'))})`;
      sparks.forEach((s) => { const u = C.k(t, flipAt + 0.3, 0.9, 'out'); s.e.style.opacity = t < flipAt + 0.3 ? 0 : 1 - C.k(t, flipAt + 0.9, 0.5); s.e.style.transform = `translate(-50%,-50%) translate(${Math.cos(s.a) * s.d * u}px, ${Math.sin(s.a) * s.d * 0.6 * u}px) rotate(${t * 120}deg)`; });
      dots.forEach((d, i) => { const on = t > dotAt + i * step; d.style.background = on ? G : '#2b303a'; d.style.transform = `scale(${on ? Math.max(0, C.k(t, dotAt + i * step, 0.3, 'back')) : 1})`; d.style.boxShadow = on ? '0 0 18px rgba(47,209,127,.7)' : 'none'; });
      sl.style.opacity = C.k(t, dotAt + (N - 1) * step + 0.2, 0.2);
      if (sub) { sub.style.opacity = C.k(t, subAt, 0.15); sub.style.transform = `translateY(${(1 - C.k(t, subAt, 0.3, 'out')) * 24}px)`; }
      if (stamp) { const kS = C.k(t, stampAt, 0.35, 'back'); stamp.style.opacity = C.k(t, stampAt, 0.1); stamp.style.transform = `translateX(-50%) scale(${Math.max(0, kS) * (1 + 0.8 * (1 - Math.min(1, kS)))}) rotate(-6deg)`; }
      let shake = stamp && t > stampAt && t < stampAt + 0.3 ? Math.sin(t * 80) * 8 * (stampAt + 0.3 - t) / 0.3 : 0;
      if (t > flipAt + 0.3 && t < flipAt + 0.6) shake += Math.sin(t * 90) * 8 * (flipAt + 0.6 - t) / 0.3;
      card.style.translate = `${shake}px 0`;
    };
  };

  // ----------------------------------------------------------- card skins --
  // Stylised debit-card visuals (own artwork, not a photo): 'mirror' chrome,
  // 'classic' frosted white, 'virtual' dark. Returns { el, sheen }.
  const cardSkin = (parent, kind, w, brand) => {
    const h = Math.round(w * 0.63), r = Math.round(w * 0.06);
    const bg = kind === 'mirror' ? 'linear-gradient(125deg,#f7f9fb 0%,#b9c0c8 22%,#eef1f4 42%,#8e959e 62%,#e3e7eb 82%,#a9b0b8 100%)'
      : kind === 'classic' ? 'linear-gradient(135deg,rgba(255,255,255,.97),rgba(214,220,227,.92))'
      : 'linear-gradient(135deg,#2a2e35,#0c0d10)';
    const dark = kind === 'virtual';
    const el = C.h('div', { style: { position: 'relative', width: w + 'px', height: h + 'px', borderRadius: r + 'px', background: bg, overflow: 'hidden', border: dark ? '2px solid #3d424a' : '2px solid rgba(255,255,255,.7)', boxShadow: '0 18px 40px rgba(0,0,0,.45)', boxSizing: 'border-box' } }, parent);
    const lg = C.h('div', { style: { position: 'absolute', left: w * 0.07 + 'px', top: w * 0.07 + 'px' } }, el); C.chip(brand || 'TR', Math.round(w * 0.16), lg);
    C.h('div', { style: { position: 'absolute', left: w * 0.08 + 'px', top: h * 0.44 + 'px', width: w * 0.16 + 'px', height: w * 0.12 + 'px', borderRadius: w * 0.025 + 'px', background: 'linear-gradient(135deg,#f6dc95,#c19a3a 55%,#e8c770)', boxShadow: 'inset 0 0 0 1px rgba(0,0,0,.15)' } }, el);
    const nfc = C.h('div', { style: { position: 'absolute', left: w * 0.27 + 'px', top: h * 0.45 + 'px', fontSize: w * 0.08 + 'px', color: dark ? '#9aa0a8' : '#5b616a', transform: 'rotate(90deg)' } }, el, ')))');
    C.h('div', { style: { position: 'absolute', right: w * 0.07 + 'px', bottom: w * 0.05 + 'px', fontSize: w * 0.13 + 'px', fontWeight: 900, fontStyle: 'italic', letterSpacing: '-1px', color: dark ? '#fff' : '#1a1f71' } }, el, 'VISA');
    C.h('div', { style: { position: 'absolute', right: w * 0.07 + 'px', top: w * 0.08 + 'px', fontSize: w * 0.05 + 'px', fontWeight: 800, letterSpacing: '2px', color: dark ? '#9aa0a8' : '#4b5058' } }, el, 'DEBIT');
    const sheen = C.h('div', { style: { position: 'absolute', top: '-30%', bottom: '-30%', width: '35%', background: 'linear-gradient(90deg,transparent,rgba(255,255,255,.75),transparent)', transform: 'skewX(-20deg)', left: '-60%' } }, el);
    return { el, sheen, nfc };
  };

  // ---------------------------------------------------------- trCardHook ---
  // Card hook: a debit card spins in (3D), a light sheen sweeps over it, coins
  // burst out ("1 % zurück"), counters run to "pro Monat" and "pro Jahr",
  // sub + stamp. Everything is clipped by the stage.
  S.trCardHook = (st, p, ctx) => {
    const card = T.card(st, { pad: 40, ...p.card });
    const head = C.h('div', { class: 'ctr', style: { justifyContent: 'space-between', gap: '16px' } }, card);
    const tag = C.h('div', { style: { display: 'inline-flex', alignItems: 'center', gap: '12px', padding: '10px 22px', borderRadius: '14px', background: G, color: '#fff', fontSize: '32px', fontWeight: 900, letterSpacing: '2px' } }, head);
    const dot = C.h('span', { style: { width: '16px', height: '16px', borderRadius: '50%', background: '#fff' } }, tag);
    tag.insertAdjacentHTML('beforeend', `<span>${p.tag || 'CASHBACK'}</span>`);
    if (p.right) C.h('div', { style: { fontSize: '30px', fontWeight: 800, color: GR } }, head, p.right);
    const hl = C.h('div', { style: { fontSize: (p.size || 70) + 'px', fontWeight: 900, color: INK, letterSpacing: '-1.5px', lineHeight: 1.06, margin: '20px 0 24px' } }, card);
    hl.innerHTML = T.rich(p.title || '', G);
    const SH = p.stageH || 600, W = 904, CW = 500;
    const stage = C.h('div', { style: { position: 'relative', height: SH + 'px', borderRadius: '30px', overflow: 'hidden', background: 'radial-gradient(circle at 50% 35%,#1d3a2d 0%,#0a0f0d 72%)', perspective: '1200px' } }, card);
    stage.dataset.own = 1;
    const glow = C.h('div', { style: { position: 'absolute', left: W / 2 - 330 + 'px', top: '-60px', width: '660px', height: '520px', borderRadius: '50%', background: 'radial-gradient(ellipse,rgba(47,209,127,.55),rgba(47,209,127,0) 65%)', opacity: 0 } }, stage);
    const coinsL = C.h('div', { style: { position: 'absolute', inset: 0, zIndex: 1 } }, stage);
    const coins = [...Array(22)].map((_, i) => ({ e: C.h('div', { class: 'ctr', style: { position: 'absolute', left: W / 2 - 22 + 'px', top: '180px', width: '44px', height: '44px', borderRadius: '50%', background: 'radial-gradient(circle at 35% 30%,#fff1b8,#f2c230 55%,#b98a10)', color: '#7a5a00', fontSize: '26px', fontWeight: 900, opacity: 0 } }, coinsL, '€'), a: -Math.PI * (0.08 + 0.84 * (i / 21)) + (C.rand(i) - 0.5) * 0.3, v: 380 + C.rand(i * 7) * 260, sp: (C.rand(i * 3) - 0.5) * 900 }));
    const holder = C.h('div', { style: { position: 'absolute', left: W / 2 - CW / 2 + 'px', top: '34px', width: CW + 'px', zIndex: 2, transformStyle: 'preserve-3d' } }, stage);
    const sk = cardSkin(holder, p.skin || 'mirror', CW, p.brand);
    const pct = C.h('div', { style: { position: 'absolute', right: W / 2 - CW / 2 - 30 + 'px', top: '270px', padding: '10px 24px', borderRadius: '18px', background: '#2fd17f', color: '#06331d', fontSize: '50px', fontWeight: 900, whiteSpace: 'nowrap', boxShadow: '0 0 30px rgba(47,209,127,.7)', opacity: 0, zIndex: 3 } }, stage, (p.pct || '1 %') + ' zurück');
    const box = (x, label) => {
      const b = C.h('div', { style: { position: 'absolute', left: x + 'px', top: SH - 190 + 'px', width: '400px', height: '160px', borderRadius: '24px', background: '#fff', textAlign: 'center', padding: '20px 0 0', boxSizing: 'border-box', zIndex: 3, opacity: 0 } }, stage);
      C.h('div', { style: { fontSize: '28px', fontWeight: 800, color: GR } }, b, label);
      const v = C.h('div', { style: { fontSize: '84px', fontWeight: 900, color: G, letterSpacing: '-2px', lineHeight: 1.05 } }, b, '');
      return { b, v };
    };
    const bm = box(36, 'bis zu pro Monat'), by = box(W - 436, 'bis zu pro Jahr');
    let sub;
    if (p.sub) { sub = C.h('div', { style: { fontSize: (p.subSize || 42) + 'px', fontWeight: 900, color: INK, marginTop: '24px', textAlign: 'center', opacity: 0 } }, card); sub.innerHTML = T.rich(p.sub, RD); }
    if (p.stamp) C.h('div', { style: { height: (p.stampRow || 120) + 'px' } }, card);
    const stamp = p.stamp ? stampEl(card, p.stamp, G, 0, 0, p.stampSize || 60) : null;
    if (stamp) { stamp.style.left = '50%'; stamp.style.top = 'auto'; stamp.style.bottom = '30px'; stamp.style.zIndex = 10; }
    const inAt = 0.1, landAt = 1.0, burstAt = 1.1, pctAt = 1.3, mAt = 1.7, yAt = 2.8, subAt = p.subAt ?? 4.1, stampAt = p.stampAt ?? 4.8;
    const num = (s) => parseFloat(String(s).replace(/[^\d,.]/g, '').replace(',', '.')) || 0;
    const mV = num(p.month || '15 €'), yV = num(p.year || '180 €');
    ctx.cue('whoosh', inAt, 0.9); ctx.cue('riser', inAt + 0.1, 0.35); ctx.cue('impact', landAt, 0.6); ctx.cue('shine', landAt + 0.05, 0.6);
    ctx.cue('coins', burstAt, 0.7); ctx.cue('cash', burstAt + 0.15, 0.5); ctx.cue('pop', pctAt, 0.5);
    for (let i = 0; i < 5; i++) ctx.cue('tick', mAt + i * 0.14, 0.4);
    ctx.cue('ding', mAt + 0.75, 0.5);
    for (let i = 0; i < 6; i++) ctx.cue('tick', yAt + i * 0.12, 0.4);
    ctx.cue('success', yAt + 0.8, 0.6); ctx.cue('cash', yAt + 0.8, 0.5);
    if (sub) ctx.cue('pop', subAt, 0.5); if (stamp) ctx.cue('stamp', stampAt, 0.95);
    return (t) => {
      T.enter(card, t);
      const ph = (t * 1.6) % 1; dot.style.boxShadow = `0 0 0 ${ph * 12}px rgba(255,255,255,${0.6 * (1 - ph)})`;
      const k = C.k(t, inAt, landAt - inAt, 'expo');
      const floatY = t > landAt ? Math.sin((t - landAt) * 2.2) * 6 : 0;
      holder.style.transform = `translateY(${(1 - k) * -520 + floatY}px) rotateY(${(1 - k) * 540 + (t > landAt ? Math.sin(t * 1.4) * 8 : 0)}deg) rotateX(${(1 - k) * 25 + 6}deg) scale(${0.6 + 0.4 * k})`;
      holder.style.opacity = t < inAt ? 0 : 1;
      sk.sheen.style.left = `${-60 + (((t - landAt + 0.2) * 0.55) % 1.4) * 140}%`;
      glow.style.opacity = C.k(t, landAt, 0.4) * (0.75 + 0.25 * Math.sin(t * 3));
      coins.forEach((c) => { const tt = t - burstAt; if (tt < 0) { c.e.style.opacity = 0; return; } const u = tt % 1.6; const x = Math.cos(c.a) * c.v * u, y = Math.sin(c.a) * c.v * u + 0.5 * 900 * u * u; c.e.style.opacity = y > SH - 330 ? Math.max(0, 1 - (y - SH + 330) / 60) : (tt > 1.6 ? 0.8 : 1); c.e.style.transform = `translate(${x}px, ${y}px) rotate(${c.sp * u}deg)`; });
      pct.style.opacity = C.k(t, pctAt, 0.12); pct.style.transform = `scale(${Math.max(0, C.k(t, pctAt, 0.35, 'back')) * (1 + 0.04 * Math.sin(t * 6))}) rotate(-4deg)`;
      [[bm, mAt, mV, ' €'], [by, yAt, yV, ' €']].forEach(([o, at, v, u]) => { o.b.style.opacity = C.k(t, at - 0.1, 0.15); o.b.style.transform = `translateY(${(1 - C.k(t, at - 0.1, 0.4, 'back')) * 60}px)`; o.v.textContent = Math.round(v * C.k(t, at, 0.75, 'out')) + u; });
      by.b.style.boxShadow = t > yAt + 0.8 ? `0 0 ${24 + 12 * Math.sin(t * 5)}px rgba(47,209,127,.8)` : 'none';
      if (sub) { sub.style.opacity = C.k(t, subAt, 0.15); sub.style.transform = `translateY(${(1 - C.k(t, subAt, 0.3, 'out')) * 24}px)`; }
      if (stamp) { const kS = C.k(t, stampAt, 0.35, 'back'); stamp.style.opacity = C.k(t, stampAt, 0.1); stamp.style.transform = `translateX(-50%) scale(${Math.max(0, kS) * (1 + 0.8 * (1 - Math.min(1, kS)))}) rotate(-6deg)`; }
      let shake = stamp && t > stampAt && t < stampAt + 0.3 ? Math.sin(t * 80) * 8 * (stampAt + 0.3 - t) / 0.3 : 0;
      if (t > landAt && t < landAt + 0.25) shake += Math.sin(t * 90) * 7 * (landAt + 0.25 - t) / 0.25;
      card.style.translate = `${shake}px 0`;
    };
  };

  // ---------------------------------------------------------- trVariants ---
  // Three card variants side by side: virtual (card inside a phone), classic,
  // mirror – each flips in with name, price pill and note.
  S.trVariants = (st, p, ctx) => {
    const card = T.card(st, { pad: 40, ...p.card });
    const hl = C.h('div', { style: { fontSize: (p.size || 64) + 'px', fontWeight: 900, color: INK, letterSpacing: '-1.5px', lineHeight: 1.06, margin: '0 0 24px' } }, card);
    hl.innerHTML = T.rich(p.title || '', p.accent ? C.color(p.accent) : G);
    const SH = p.stageH || 560;
    const stage = C.h('div', { style: { position: 'relative', height: SH + 'px', borderRadius: '30px', overflow: 'hidden', background: 'radial-gradient(circle at 50% 40%,#22262e 0%,#0c0d10 75%)', display: 'grid', gridTemplateColumns: 'repeat(3,1fr)' } }, card);
    stage.dataset.own = 1;
    const cols = (p.items || []).map((it, i) => {
      const col = C.h('div', { style: { position: 'relative', display: 'flex', flexDirection: 'column', alignItems: 'center', paddingTop: '30px', perspective: '900px' } }, stage);
      const vis = C.h('div', { class: 'ctr', style: { height: '320px', width: '100%' } }, col);
      let sk;
      if (it.skin === 'virtual') {
        const ph = C.h('div', { style: { position: 'relative', width: '180px', height: '310px', borderRadius: '30px', background: '#0b0c0f', border: '7px solid #3a3f47', boxSizing: 'border-box', overflow: 'hidden', boxShadow: '0 16px 36px rgba(0,0,0,.5)' } }, vis);
        C.h('div', { style: { position: 'absolute', left: '50%', top: '8px', width: '56px', height: '14px', borderRadius: '8px', background: '#000', transform: 'translateX(-50%)' } }, ph);
        C.h('div', { style: { position: 'absolute', left: 0, right: 0, top: '36px', textAlign: 'center', fontSize: '18px', fontWeight: 800, color: '#9aa0a8' } }, ph, 'Wallet');
        const cw = C.h('div', { style: { position: 'absolute', left: '10px', top: '72px' } }, ph);
        sk = cardSkin(cw, 'virtual', 146, p.brand);
        C.h('div', { style: { position: 'absolute', left: 0, right: 0, bottom: '30px', textAlign: 'center', fontSize: '17px', fontWeight: 800, color: '#2fd17f' } }, ph, 'Apple / Google Pay');
        sk.wrap = ph;
      } else {
        const cw = C.h('div', {}, vis);
        sk = cardSkin(cw, it.skin, 250, p.brand); sk.wrap = cw; sk.tilt = -8;
      }
      C.h('div', { style: { fontSize: '40px', fontWeight: 900, color: '#fff', marginTop: '14px' } }, col, it.name);
      const free = /^0\s?€/.test(it.price || '');
      const pr = C.h('div', { style: { marginTop: '10px', padding: '8px 22px', borderRadius: '14px', background: free ? '#2fd17f' : '#fff', color: free ? '#06331d' : INK, fontSize: '44px', fontWeight: 900, whiteSpace: 'nowrap' } }, col, it.price);
      C.h('div', { style: { fontSize: '24px', fontWeight: 800, color: '#9aa0a8', marginTop: '10px', textAlign: 'center' } }, col, it.sub || '');
      ctx.cue('whoosh', (it.at ?? 0.8 + i * 1.4) - 0.1, 0.45); ctx.cue('pop', it.at ?? 0.8 + i * 1.4, 0.55);
      if (it.skin === 'mirror') ctx.cue('shine', (it.at ?? 4) + 0.3, 0.55);
      return { col, sk, pr, at: it.at ?? 0.8 + i * 1.4 };
    });
    ctx.cue('whoosh', 0, 0.7);
    return (t) => {
      T.enter(card, t);
      cols.forEach((o, i) => {
        const k = C.k(t, o.at, 0.6, 'back');
        o.col.style.opacity = C.k(t, o.at - 0.05, 0.15);
        o.sk.wrap.style.transform = `rotateY(${(1 - Math.min(1, k)) * 180}deg) scale(${Math.max(0.001, k)}) translateY(${t > o.at + 0.6 ? Math.sin(t * 2 + i) * 5 : 0}px) rotate(${o.sk.tilt || 0}deg)`;
        o.sk.sheen.style.left = `${-60 + (((t - o.at) * 0.5 + i * 0.3) % 1.4) * 140}%`;
        o.pr.style.transform = `scale(${Math.max(0, C.k(t, o.at + 0.35, 0.35, 'back'))})`;
      });
    };
  };

  // -------------------------------------------------------------- trBail ---
  // "Bailed out just in time": a price line draws from the buy point down to
  // the sell point, the company chip jumps off on a parachute, a loss badge
  // lands, then the line keeps crashing in red to the new low. Big live price
  // at the bottom, green "out" pill, sub line + stamp. All inside the stage.
  S.trBail = (st, p, ctx) => {
    const card = T.card(st, { pad: 40, ...p.card });
    const head = C.h('div', { class: 'ctr', style: { justifyContent: 'space-between', gap: '16px' } }, card);
    const tag = C.h('div', { style: { display: 'inline-flex', alignItems: 'center', gap: '12px', padding: '10px 22px', borderRadius: '14px', background: INK, color: '#fff', fontSize: '30px', fontWeight: 900, letterSpacing: '2px' } }, head);
    const dot = C.h('span', { style: { width: '16px', height: '16px', borderRadius: '50%', background: '#f7931a' } }, tag);
    tag.insertAdjacentHTML('beforeend', `<span>${p.tag || 'VERKAUFT'}</span>`);
    if (p.right) C.h('div', { style: { fontSize: '30px', fontWeight: 800, color: GR } }, head, p.right);
    const hl = C.h('div', { style: { fontSize: (p.size || 62) + 'px', fontWeight: 900, color: INK, letterSpacing: '-1.5px', lineHeight: 1.06, margin: '18px 0 18px' } }, card);
    hl.innerHTML = T.rich(p.title || '', RD);
    const SH = p.stageH || 500, W = 904;
    const stage = C.h('div', { style: { position: 'relative', height: SH + 'px', borderRadius: '30px', overflow: 'hidden', background: '#16181d' } }, card); stage.dataset.own = 1;
    const flash = C.h('div', { style: { position: 'absolute', inset: 0, background: 'radial-gradient(circle at 80% 85%, rgba(229,57,47,.5), rgba(229,57,47,0) 65%)', opacity: 0 } }, stage);
    const svg = C.s('svg', { width: W, height: SH, viewBox: `0 0 ${W} ${SH}`, style: 'position:absolute;left:0;top:0' }, stage);
    for (let i = 1; i < 5; i++) C.s('line', { x1: 0, x2: W, y1: i * SH / 5, y2: i * SH / 5, stroke: 'rgba(255,255,255,.07)', 'stroke-width': 2 }, svg);
    const lo = p.lo ?? 30000, hi = p.hi ?? 118000;
    const Y = (v) => 40 + (hi - v) / (hi - lo) * (SH - 80);
    const before = p.before || [106157, 110500, 103000, 108000, 99000, 95500, 98000, 90500, 92000, 85200];
    const after = p.after || [85200, 79000, 71000, 74000, 61000, 54000, 57000, 46000, 40900];
    const XS = 60, XM = p.sellX ?? 470, XE = 820;
    const P1 = before.map((v, i) => [XS + (XM - XS) * i / (before.length - 1), Y(v)]);
    const P2 = after.map((v, i) => [XM + (XE - XM) * i / (after.length - 1), Y(v)]);
    const pl1 = C.s('polyline', { fill: 'none', stroke: '#e8eaee', 'stroke-width': 7, 'stroke-linejoin': 'round', 'stroke-linecap': 'round' }, svg);
    const pl2 = C.s('polyline', { fill: 'none', stroke: '#ff4a3d', 'stroke-width': 9, 'stroke-linejoin': 'round', 'stroke-linecap': 'round', style: 'filter:drop-shadow(0 0 10px rgba(255,74,61,.8))' }, svg);
    const partial = (P, k) => {
      const n = P.length - 1, f = Math.max(0, Math.min(1, k)) * n, i = Math.floor(f), r = f - i;
      const out = P.slice(0, i + 1);
      if (i < n) out.push([P[i][0] + (P[i + 1][0] - P[i][0]) * r, P[i][1] + (P[i + 1][1] - P[i][1]) * r]);
      return out;
    };
    const dotAt = (x, y, col) => C.h('div', { style: { position: 'absolute', left: x - 13 + 'px', top: y - 13 + 'px', width: '26px', height: '26px', borderRadius: '50%', background: col, border: '5px solid #16181d', boxSizing: 'border-box', opacity: 0, zIndex: 2 } }, stage);
    const dBuy = dotAt(P1[0][0], P1[0][1], '#fff'), dSell = dotAt(XM, P1[P1.length - 1][1], '#fff'), dEnd = dotAt(XE, P2[P2.length - 1][1], '#ff4a3d');
    const lab = (x, y, txt, col, bg) => C.h('div', { style: { position: 'absolute', left: x + 'px', top: y + 'px', padding: '6px 14px', borderRadius: '12px', background: bg, color: col, fontSize: '26px', fontWeight: 900, whiteSpace: 'nowrap', opacity: 0, zIndex: 2 } }, stage, txt);
    const lBuy = lab(34, P1[0][1] + 26, p.buyLabel || 'KAUF ≈ 106.000 $', INK, '#fff');
    // Jumper: chip + SVG parachute, starts on the sell point.
    const CH = 74, sx = XM, sy = P1[P1.length - 1][1];
    const jump = C.h('div', { style: { position: 'absolute', left: sx - CH / 2 + 'px', top: sy - CH / 2 + 'px', width: CH + 'px', height: CH + 'px', zIndex: 4 } }, stage);
    const chute = C.h('div', { style: { position: 'absolute', left: '-38px', top: '-118px', width: '150px', height: '120px', transformOrigin: '50% 100%', opacity: 0 } }, jump);
    chute.innerHTML = '<svg width="150" height="120" viewBox="0 0 150 120"><path d="M8 52 Q75 -18 142 52 Q125 42 108 52 Q91 42 75 52 Q59 42 42 52 Q25 42 8 52Z" fill="#2fd17f" stroke="#0d7d4d" stroke-width="4"/><path d="M42 52 Q75 8 108 52" fill="none" stroke="#0d7d4d" stroke-width="3" opacity=".5"/><path d="M10 52 L66 116 M42 52 L70 116 M108 52 L80 116 M140 52 L84 116" stroke="#e8eaee" stroke-width="3"/></svg>';
    const chip = C.chip(p.brand || 'GME', CH, jump);
    chip.style.position = 'absolute'; chip.style.left = 0; chip.style.top = 0;
    const tx = p.jumpX ?? 600, ty = p.jumpY ?? 175;
    const outPill = C.h('div', { style: { position: 'absolute', left: tx + 52 + 'px', top: ty - 64 + 'px', padding: '8px 16px', borderRadius: '14px', background: '#2fd17f', color: '#06331d', fontSize: '26px', fontWeight: 900, whiteSpace: 'nowrap', opacity: 0, zIndex: 3, boxShadow: '0 0 24px rgba(47,209,127,.6)' } }, stage, p.outLabel || 'RAUS bei 85.000 $');
    const badge = C.h('div', { style: { position: 'absolute', left: (p.badgeX ?? 150) + 'px', top: (p.badgeY ?? 262) + 'px', padding: '10px 22px', borderRadius: '16px', background: RD, color: '#fff', fontSize: (p.badgeSize || 50) + 'px', fontWeight: 900, whiteSpace: 'nowrap', opacity: 0, zIndex: 3, boxShadow: '0 10px 30px rgba(229,57,47,.45)' } }, stage, p.badge || '−150 Mio. $');
    const price = C.h('div', { style: { position: 'absolute', right: '30px', bottom: '22px', fontSize: (p.priceSize || 64) + 'px', fontWeight: 900, color: '#fff', letterSpacing: '-2px', fontVariantNumeric: 'tabular-nums', whiteSpace: 'nowrap', zIndex: 3, opacity: 0 } }, stage, '');
    const pLab = C.h('div', { style: { position: 'absolute', left: '30px', bottom: '34px', fontSize: '26px', fontWeight: 800, color: '#9aa0a8', whiteSpace: 'nowrap', opacity: 0 } }, stage, p.priceLabel || 'Bitcoin danach');
    let sub;
    if (p.sub) { sub = C.h('div', { style: { fontSize: (p.subSize || 40) + 'px', fontWeight: 900, color: INK, marginTop: '20px', textAlign: 'center', opacity: 0 } }, card); sub.innerHTML = T.rich(p.sub, G); }
    if (p.stamp) C.h('div', { style: { height: (p.stampRow || 110) + 'px' } }, card);
    const stamp = p.stamp ? stampEl(card, p.stamp, p.stampColor || G, 0, 0, p.stampSize || 64) : null;
    if (stamp) { stamp.style.left = '50%'; stamp.style.top = 'auto'; stamp.style.bottom = '30px'; stamp.style.zIndex = 10; }
    const d1 = p.drawAt ?? 0.25, d1d = p.drawDur ?? 1.1, jumpAt = d1 + d1d + 0.1, badgeAt = jumpAt + 0.35, crashAt = p.crashAt ?? jumpAt + 0.6, crashDur = p.crashDur ?? 1.4, outAt = crashAt + crashDur + 0.15, subAt = p.subAt ?? outAt + 0.45, stampAt = p.stampAt ?? subAt + 0.55;
    const from = after[0], to = after[after.length - 1];
    ctx.cue('whoosh', d1, 0.5); for (let s = 0; s < d1d; s += 0.18) ctx.cue('tick', d1 + s, 0.25);
    ctx.cue('pop', jumpAt, 0.7); ctx.cue('whoosh', jumpAt + 0.05, 0.6); ctx.cue('stamp', badgeAt, 0.6);
    ctx.cue('downer', crashAt, 0.6); for (let s = 0; s < crashDur; s += 0.12) ctx.cue('tick', crashAt + s, 0.3); ctx.cue('impact', crashAt + crashDur, 0.7);
    ctx.cue('success', outAt, 0.55); if (sub) ctx.cue('pop', subAt, 0.5); if (stamp) ctx.cue('stamp', stampAt, 0.95);
    return (t) => {
      T.enter(card, t);
      const ph = (t * 2) % 1; dot.style.boxShadow = `0 0 0 ${ph * 12}px rgba(247,147,26,${0.6 * (1 - ph)})`;
      pl1.setAttribute('points', partial(P1, C.k(t, d1, d1d, 'inOut')).map((q) => q.join(',')).join(' '));
      pl2.setAttribute('points', t < crashAt ? '' : partial(P2, C.k(t, crashAt, crashDur, 'in')).map((q) => q.join(',')).join(' '));
      dBuy.style.opacity = C.k(t, d1, 0.1); lBuy.style.opacity = C.k(t, d1 + 0.1, 0.2);
      dSell.style.opacity = C.k(t, jumpAt - 0.05, 0.1); dEnd.style.opacity = C.k(t, crashAt + crashDur - 0.05, 0.1);
      dEnd.style.transform = `scale(${1 + 0.25 * Math.max(0, Math.sin(t * 7)) * C.k(t, crashAt + crashDur, 0.1)})`;
      // Jump: hop up, parachute opens, glide to (tx, ty) and sway.
      const kJ = C.k(t, jumpAt, 1.1, 'out'), hop = Math.sin(Math.PI * C.k(t, jumpAt, 0.45)) * 60;
      const jx = (tx - sx) * kJ, jy = (ty - sy) * kJ - hop;
      const sway = Math.sin(t * 2.6) * 6 * C.k(t, jumpAt + 0.4, 0.4);
      jump.style.opacity = C.k(t, d1 + d1d - 0.15, 0.15);
      jump.style.transform = `translate(${jx}px, ${jy + Math.sin(t * 2.2) * 5 * kJ}px) rotate(${sway}deg)`;
      const kC = C.k(t, jumpAt + 0.15, 0.35, 'back');
      chute.style.opacity = C.k(t, jumpAt + 0.15, 0.1); chute.style.transform = `scale(${Math.max(0, kC)}, ${Math.max(0, kC)})`;
      const kB = C.k(t, badgeAt, 0.3, 'back');
      badge.style.opacity = C.k(t, badgeAt, 0.08); badge.style.transform = `scale(${Math.max(0, kB) * (1 + 0.5 * (1 - Math.min(1, kB)))}) rotate(-3deg)`;
      const kc = C.k(t, crashAt, crashDur, 'in');
      price.style.opacity = C.k(t, crashAt - 0.1, 0.15); pLab.style.opacity = C.k(t, crashAt - 0.1, 0.15);
      price.textContent = Math.round(from + (to - from) * kc).toLocaleString('de-DE') + ' $';
      price.style.color = kc > 0.02 ? '#ff5a4f' : '#fff';
      flash.style.opacity = t > crashAt ? (0.4 + 0.4 * Math.max(0, Math.sin(t * 8))) * (t < crashAt + crashDur + 0.4 ? 1 : 0.5) : 0;
      const kO = C.k(t, outAt, 0.3, 'back');
      outPill.style.opacity = C.k(t, outAt, 0.1); outPill.style.transform = `scale(${Math.max(0, kO)})`;
      if (sub) { sub.style.opacity = C.k(t, subAt, 0.15); sub.style.transform = `translateY(${(1 - C.k(t, subAt, 0.3, 'out')) * 24}px)`; }
      if (stamp) { const kS = C.k(t, stampAt, 0.35, 'back'); stamp.style.opacity = C.k(t, stampAt, 0.1); stamp.style.transform = `translateX(-50%) scale(${Math.max(0, kS) * (1 + 0.8 * (1 - Math.min(1, kS)))}) rotate(-6deg)`; }
      const shake = (stamp && t > stampAt && t < stampAt + 0.3 ? Math.sin(t * 80) * 8 * (stampAt + 0.3 - t) / 0.3 : 0) + (t > crashAt + crashDur && t < crashAt + crashDur + 0.3 ? Math.sin(t * 90) * 6 : 0);
      card.style.translate = `${shake}px 0`;
    };
  };

  // ------------------------------------------------------------ trSeabed ---
  // Treasure under the sea: waves on top, a survey ship pings sonar rings
  // down, a scan light sweeps the seabed and ore nuggets (copper, gold,
  // silver, cobalt) light up. Two white boxes count up the tonnage, a green
  // "x mehr als gedacht" pill, sub line + stamp. Everything inside the stage.
  S.trSeabed = (st, p, ctx) => {
    const card = T.card(st, { pad: 40, ...p.card });
    const AC = p.accent || '#c8900a', BLU = '#1f5fbf';
    const head = C.h('div', { class: 'ctr', style: { justifyContent: 'space-between', gap: '16px' } }, card);
    const tag = C.h('div', { style: { display: 'inline-flex', alignItems: 'center', gap: '12px', padding: '10px 22px', borderRadius: '14px', background: BLU, color: '#fff', fontSize: '30px', fontWeight: 900, letterSpacing: '2px' } }, head);
    const dot = C.h('span', { style: { width: '16px', height: '16px', borderRadius: '50%', background: '#fff' } }, tag);
    tag.insertAdjacentHTML('beforeend', `<span>${p.tag || 'RIESENFUND'}</span>`);
    if (p.right) C.h('div', { style: { fontSize: '30px', fontWeight: 800, color: GR } }, head, p.right);
    const hl = C.h('div', { style: { fontSize: (p.size || 64) + 'px', fontWeight: 900, color: INK, letterSpacing: '-1.5px', lineHeight: 1.06, margin: '18px 0 18px' } }, card);
    hl.innerHTML = T.rich(p.title || '', AC);
    const SH = p.stageH || 540, W = 904, SEA = 92, BED = SH - 120;
    const stage = C.h('div', { style: { position: 'relative', height: SH + 'px', borderRadius: '30px', overflow: 'hidden', background: 'linear-gradient(180deg,#cfe6fb 0,#cfe6fb 90px,#1d6fb8 92px,#0c3b6e 55%,#061c38 100%)' } }, card); stage.dataset.own = 1;
    // light rays
    const rays = [...Array(5)].map((_, i) => C.h('div', { style: { position: 'absolute', left: 120 + i * 170 + 'px', top: SEA + 'px', width: '70px', height: BED - SEA + 'px', background: 'linear-gradient(180deg,rgba(255,255,255,.14),rgba(255,255,255,0))', transformOrigin: '50% 0', transform: 'skewX(-12deg)' } }, stage));
    const svg = C.s('svg', { width: W, height: SH, viewBox: `0 0 ${W} ${SH}`, style: 'position:absolute;left:0;top:0' }, stage);
    const wave1 = C.s('path', { fill: '#2a86d1', opacity: 0.9 }, svg), wave2 = C.s('path', { fill: '#1d6fb8' }, svg);
    const wpath = (t, ph, amp, y0) => { let d = `M0 ${y0}`; for (let x = 0; x <= W; x += 24) d += ` L${x} ${y0 + Math.sin(x / 70 + t * 2.4 + ph) * amp}`; return d + ` L${W} ${y0 + 30} L0 ${y0 + 30}Z`; };
    // seabed rock
    let bd = `M0 ${BED}`; for (let x = 0; x <= W; x += 40) bd += ` L${x} ${BED + Math.sin(x / 55) * 10 + Math.sin(x / 23) * 5}`; bd += ` L${W} ${SH} L0 ${SH}Z`;
    C.s('path', { d: bd, fill: '#2b2420' }, svg);
    C.s('path', { d: bd, fill: 'none', stroke: '#4a3d33', 'stroke-width': 4 }, svg);
    // ship
    const ship = C.h('div', { style: { position: 'absolute', left: '70px', top: SEA - 46 + 'px', width: '150px', height: '70px', zIndex: 2 } }, stage);
    ship.innerHTML = '<svg width="150" height="70" viewBox="0 0 150 70"><rect x="52" y="6" width="44" height="26" rx="4" fill="#f4f6f8"/><rect x="60" y="12" width="10" height="8" fill="#1f5fbf"/><rect x="76" y="12" width="10" height="8" fill="#1f5fbf"/><rect x="88" y="0" width="6" height="12" fill="#e5392f"/><path d="M4 30 L146 30 L128 58 L20 58Z" fill="#e5392f"/><path d="M14 44 L138 44" stroke="#fff" stroke-width="4"/></svg>';
    const rings = [...Array(4)].map(() => C.h('div', { style: { position: 'absolute', left: '145px', top: SEA + 12 + 'px', width: '10px', height: '10px', marginLeft: '-5px', borderRadius: '50%', border: '4px solid rgba(120,220,255,.9)', boxSizing: 'border-box', opacity: 0 } }, stage));
    // ores
    const ORE = [['#d9733b', '#ffb07a'], ['#f2c230', '#fff1a8'], ['#cfd6de', '#ffffff'], ['#3c6fe0', '#9fc0ff']];
    const ores = [];
    for (let i = 0; i < (p.ores ?? 14); i++) {
      const x = 40 + i * (W - 80) / ((p.ores ?? 14) - 1) + (C.rand(i + 3) - 0.5) * 30, y = BED + 26 + C.rand(i + 11) * 60, s = 22 + C.rand(i + 7) * 22;
      const c = ORE[i % 4];
      const el = C.h('div', { style: { position: 'absolute', left: x - s / 2 + 'px', top: y - s / 2 + 'px', width: s + 'px', height: s + 'px', borderRadius: '30% 50% 40% 55%', background: `radial-gradient(circle at 35% 30%, ${c[1]}, ${c[0]})`, filter: 'brightness(.35)', zIndex: 1 } }, stage);
      ores.push({ el, x, c });
    }
    const scan = C.h('div', { style: { position: 'absolute', top: BED - 30 + 'px', height: SH - BED + 30 + 'px', width: '90px', marginLeft: '-45px', background: 'linear-gradient(90deg,rgba(120,220,255,0),rgba(120,220,255,.55),rgba(120,220,255,0))', opacity: 0, zIndex: 2 } }, stage);
    const bubbles = [...Array(12)].map((_, i) => ({ el: C.h('div', { style: { position: 'absolute', left: 60 + C.rand(i + 21) * (W - 120) + 'px', top: 0, width: 8 + C.rand(i + 4) * 10 + 'px', height: 8 + C.rand(i + 4) * 10 + 'px', borderRadius: '50%', border: '2px solid rgba(255,255,255,.5)' } }, stage), sp: 40 + C.rand(i + 9) * 50, off: C.rand(i + 13) * (BED - SEA) }));
    // boxes
    const box = (x, label, col) => {
      const b = C.h('div', { style: { position: 'absolute', left: x + 'px', top: SEA + 70 + 'px', width: '400px', height: '160px', borderRadius: '24px', background: '#fff', textAlign: 'center', padding: '18px 0 0', boxSizing: 'border-box', zIndex: 3, opacity: 0, boxShadow: '0 14px 40px rgba(0,0,0,.35)' } }, stage);
      C.h('div', { style: { fontSize: '28px', fontWeight: 800, color: GR } }, b, label);
      const v = C.h('div', { style: { fontSize: (p.boxSize || 70) + 'px', fontWeight: 900, color: col, letterSpacing: '-2px', whiteSpace: 'nowrap' } }, b, '');
      return { b, v };
    };
    const items = p.items || [{ label: 'Gold', value: '4.971 t', color: '#b8860b' }, { label: 'Kupfer', value: '141,5 Mio. t', color: '#c0581f' }];
    const bx = items.map((it, i) => ({ ...box(i ? W - 436 : 36, it.label, it.color), it, at: it.at ?? (p.countAt ?? 2.4) + i * 1.0 }));
    const pill = p.pill ? C.h('div', { style: { position: 'absolute', right: '30px', top: SEA + 252 + 'px', padding: '10px 22px', borderRadius: '16px', background: '#2fd17f', color: '#06331d', fontSize: '36px', fontWeight: 900, whiteSpace: 'nowrap', opacity: 0, zIndex: 3, boxShadow: '0 0 26px rgba(47,209,127,.7)' } }, stage, p.pill) : null;
    let sub;
    if (p.sub) { sub = C.h('div', { style: { fontSize: (p.subSize || 40) + 'px', fontWeight: 900, color: INK, marginTop: '20px', textAlign: 'center', opacity: 0 } }, card); sub.innerHTML = T.rich(p.sub, AC); }
    if (p.stamp) C.h('div', { style: { height: (p.stampRow || 110) + 'px' } }, card);
    const stamp = p.stamp ? stampEl(card, p.stamp, p.stampColor || G, 0, 0, p.stampSize || 64) : null;
    if (stamp) { stamp.style.left = '50%'; stamp.style.top = 'auto'; stamp.style.bottom = '30px'; stamp.style.zIndex = 10; }
    const pingAt = p.pingAt ?? 0.4, scanAt = p.scanAt ?? 0.9, scanDur = p.scanDur ?? 1.3;
    const last = bx.length ? bx[bx.length - 1].at + (p.countDur ?? 1.0) : scanAt + scanDur;
    const pillAt = p.pillAt ?? last + 0.2, subAt = p.subAt ?? (pill ? pillAt + 0.5 : last + 0.3), stampAt = p.stampAt ?? subAt + 0.55;
    ctx.cue('whoosh', 0, 0.6);
    for (let i = 0; i < 3; i++) ctx.cue('blip', pingAt + i * 0.45, 0.45);
    ctx.cue('riser', scanAt, 0.4); ores.forEach((o, i) => { if (i % 3 === 0) ctx.cue('ping', scanAt + scanDur * (o.x / W), 0.3); }); ctx.cue('shine', scanAt + scanDur, 0.55);
    bx.forEach((o) => { ctx.cue('whoosh', o.at - 0.15, 0.35); T.countSfx(ctx, o.it.value, o.at, p.countDur ?? 1.0); });
    if (pill) ctx.cue('success', pillAt, 0.55); if (sub) ctx.cue('pop', subAt, 0.5); if (stamp) ctx.cue('stamp', stampAt, 0.95);
    return (t) => {
      T.enter(card, t);
      const ph = (t * 1.6) % 1; dot.style.boxShadow = `0 0 0 ${ph * 12}px rgba(255,255,255,${0.6 * (1 - ph)})`;
      wave1.setAttribute('d', wpath(t, 0, 9, SEA - 6)); wave2.setAttribute('d', wpath(t, 2, 7, SEA));
      ship.style.transform = `translate(${Math.sin(t * 0.6) * 10}px, ${Math.sin(t * 2.4 + 1) * 5}px) rotate(${Math.sin(t * 2.4) * 3}deg)`;
      rays.forEach((r, i) => { r.style.opacity = 0.5 + 0.5 * Math.sin(t * 1.3 + i * 1.7); });
      rings.forEach((r, i) => {
        const u = ((t - pingAt - i * 0.45) % 1.8) / 1.8, on = t > pingAt + i * 0.45;
        const s = (BED - SEA) * 1.6 * u;
        r.style.opacity = on ? (1 - u) * 0.9 : 0; r.style.width = s + 'px'; r.style.height = s + 'px'; r.style.marginLeft = -s / 2 + 'px'; r.style.top = SEA + 12 - s / 2 + 'px';
        r.style.clipPath = 'inset(50% 0 0 0)';
      });
      const ks = C.k(t, scanAt, scanDur, 'inOut'), sxp = ks * W;
      scan.style.left = sxp + 'px'; scan.style.opacity = t > scanAt && t < scanAt + scanDur + 0.2 ? 1 - C.k(t, scanAt + scanDur, 0.2) : 0;
      ores.forEach((o, i) => {
        const lit = t > scanAt && sxp >= o.x ? C.k(t, scanAt + scanDur * (o.x / W), 0.3) : 0;
        o.el.style.filter = `brightness(${0.35 + 0.75 * lit})`;
        o.el.style.boxShadow = lit ? `0 0 ${14 + 8 * Math.sin(t * 4 + i)}px ${o.c[1]}` : 'none';
        o.el.style.transform = `scale(${1 + 0.25 * Math.sin(Math.PI * C.k(t, scanAt + scanDur * (o.x / W), 0.35))})`;
      });
      bubbles.forEach((o) => { o.el.style.transform = `translateY(${BED - ((o.off + t * o.sp) % (BED - SEA - 20))}px)`; });
      bx.forEach((o) => {
        const k = C.k(t, o.at, 0.35, 'back');
        o.b.style.opacity = C.k(t, o.at - 0.1, 0.12); o.b.style.transform = `translateY(${(1 - Math.min(1, Math.max(0, k))) * 40}px) scale(${0.9 + 0.1 * Math.max(0, k)})`;
        o.v.textContent = C.count(o.it.value, C.k(t, o.at, p.countDur ?? 1.0, 'out'));
      });
      if (pill) { const kP = C.k(t, pillAt, 0.3, 'back'); pill.style.opacity = C.k(t, pillAt, 0.1); pill.style.transform = `scale(${Math.max(0, kP) * (1 + 0.03 * Math.sin(t * 6))}) rotate(-2deg)`; }
      if (sub) { sub.style.opacity = C.k(t, subAt, 0.15); sub.style.transform = `translateY(${(1 - C.k(t, subAt, 0.3, 'out')) * 24}px)`; }
      if (stamp) { const kS = C.k(t, stampAt, 0.35, 'back'); stamp.style.opacity = C.k(t, stampAt, 0.1); stamp.style.transform = `translateX(-50%) scale(${Math.max(0, kS) * (1 + 0.8 * (1 - Math.min(1, kS)))}) rotate(-6deg)`; }
      const shake = stamp && t > stampAt && t < stampAt + 0.3 ? Math.sin(t * 80) * 8 * (stampAt + 0.3 - t) / 0.3 : 0;
      card.style.translate = `${shake}px 0`;
    };
  };

  // ------------------------------------------------------------ trStairs ---
  // Rate staircase: solid steps (past / now) and dashed ghost steps (future,
  // pulsing "?"). A brand chip hops up step by step; a red pill and a stamp
  // close it. Everything stays inside the dark stage.
  S.trStairs = (st, p, ctx) => {
    const card = T.card(st, { pad: 40, ...p.card });
    const head = C.h('div', { class: 'ctr', style: { justifyContent: 'space-between', gap: '16px' } }, card);
    const tag = C.h('div', { style: { display: 'inline-flex', alignItems: 'center', gap: '12px', padding: '10px 22px', borderRadius: '14px', background: RD, color: '#fff', fontSize: '30px', fontWeight: 900, letterSpacing: '2px' } }, head);
    const dot = C.h('span', { style: { width: '16px', height: '16px', borderRadius: '50%', background: '#fff' } }, tag);
    tag.insertAdjacentHTML('beforeend', `<span>${p.tag || 'ZINS-ALARM'}</span>`);
    if (p.right) C.h('div', { style: { fontSize: '30px', fontWeight: 800, color: GR } }, head, p.right);
    const hl = C.h('div', { style: { fontSize: (p.size || 62) + 'px', fontWeight: 900, color: INK, letterSpacing: '-1.5px', lineHeight: 1.06, margin: '18px 0 18px' } }, card);
    hl.innerHTML = T.rich(p.title || '', RD);
    const SH = p.stageH || 540, W = 904;
    const stage = C.h('div', { style: { position: 'relative', height: SH + 'px', borderRadius: '30px', overflow: 'hidden', background: 'radial-gradient(circle at 80% 20%, #3a1714, #16181d 60%)' } }, card); stage.dataset.own = 1;
    for (let i = 1; i < 6; i++) C.h('div', { style: { position: 'absolute', left: 0, right: 0, top: i * SH / 6 + 'px', height: '2px', background: 'rgba(255,255,255,.05)' } }, stage);
    const steps = p.steps || [{ rate: '3,75–4 %', cap: 'vorher' }, { rate: '4–4,25 %', cap: 'JETZT', hot: true }, { rate: '+0,25 ?', cap: '2027', ghost: true }, { rate: '+0,25 ?', cap: '2027', ghost: true }];
    const N = steps.length, gap = 16, SW = (W - 40 - gap * (N - 1)) / N, H0 = p.h0 || 110, DH = p.dh || 82;
    const st2 = steps.map((s, i) => {
      const h = H0 + i * DH, x = 20 + i * (SW + gap), at = s.at ?? (s.ghost ? 1.7 + (i - 2) * 0.35 : 0.3 + i * 0.3);
      const el = C.h('div', { style: { position: 'absolute', left: x + 'px', bottom: 0, width: SW + 'px', height: h + 'px', borderRadius: '18px 18px 0 0', boxSizing: 'border-box', background: s.ghost ? 'rgba(229,57,47,.08)' : s.hot ? 'linear-gradient(180deg,#ff5a4f,#b3261e)' : 'linear-gradient(180deg,#5b616b,#373b42)', border: s.ghost ? '4px dashed rgba(255,110,100,.75)' : 'none', borderBottom: 'none', transformOrigin: '50% 100%', textAlign: 'center', paddingTop: '16px' } }, stage);
      const rt = C.h('div', { style: { fontSize: (p.rateSize || 32) + 'px', fontWeight: 900, color: s.ghost ? '#ff8a80' : '#fff', whiteSpace: 'nowrap', letterSpacing: '-0.5px' } }, el, s.rate);
      C.h('div', { style: { fontSize: '24px', fontWeight: 800, color: s.ghost ? 'rgba(255,138,128,.8)' : s.hot ? '#ffe1de' : '#c9ccd2', marginTop: '4px', letterSpacing: '1px' } }, el, s.cap);
      ctx.cue(s.ghost ? 'blip' : 'pop', at, s.ghost ? 0.45 : 0.5);
      return { el, rt, h, x, at, s };
    });
    const CH = p.chipSize || 84;
    const chip = C.chip(p.brand || 'FED', CH, stage);
    chip.style.position = 'absolute'; chip.style.zIndex = 4; chip.style.left = 0; chip.style.top = 0;
    const hops = p.hops || [st2[0].at + 0.35, 1.2, 2.6, 3.1].slice(0, N);
    hops.forEach((h, i) => { if (i) { ctx.cue('whoosh', h - 0.05, 0.4); ctx.cue(st2[i].s.ghost ? 'alert' : 'impact', h + 0.35, st2[i].s.ghost ? 0.35 : 0.55); } });
    const pos = (i) => [st2[i].x + SW / 2 - CH / 2, SH - st2[i].h - CH - 4];
    const pill = p.pill ? C.h('div', { style: { position: 'absolute', left: '26px', top: '26px', padding: '10px 22px', borderRadius: '16px', background: RD, color: '#fff', fontSize: '34px', fontWeight: 900, whiteSpace: 'nowrap', opacity: 0, zIndex: 3, boxShadow: '0 10px 30px rgba(229,57,47,.5)' } }, stage, p.pill) : null;
    let sub;
    if (p.sub) { sub = C.h('div', { style: { fontSize: (p.subSize || 40) + 'px', fontWeight: 900, color: INK, marginTop: '20px', textAlign: 'center', opacity: 0 } }, card); sub.innerHTML = T.rich(p.sub, RD); }
    if (p.stamp) C.h('div', { style: { height: (p.stampRow || 110) + 'px' } }, card);
    const stamp = p.stamp ? stampEl(card, p.stamp, RD, 0, 0, p.stampSize || 64) : null;
    if (stamp) { stamp.style.left = '50%'; stamp.style.top = 'auto'; stamp.style.bottom = '30px'; stamp.style.zIndex = 10; }
    const pillAt = p.pillAt ?? hops[hops.length - 1] + 0.6, subAt = p.subAt ?? pillAt + 0.5, stampAt = p.stampAt ?? subAt + 0.55;
    if (pill) ctx.cue('downer', pillAt, 0.5); if (sub) ctx.cue('pop', subAt, 0.5); if (stamp) ctx.cue('stamp', stampAt, 0.95);
    return (t) => {
      T.enter(card, t);
      const ph = (t * 1.8) % 1; dot.style.boxShadow = `0 0 0 ${ph * 12}px rgba(255,255,255,${0.6 * (1 - ph)})`;
      st2.forEach((o) => {
        const k = C.k(t, o.at, 0.4, 'back');
        o.el.style.opacity = C.k(t, o.at, 0.1);
        o.el.style.transform = `scaleY(${Math.max(0.001, k)})`;
        if (o.s.ghost) o.rt.style.transform = `scale(${1 + 0.08 * Math.sin(t * 6 + o.x)})`;
        if (o.s.hot) o.el.style.boxShadow = `0 0 ${20 + 14 * Math.sin(t * 5)}px rgba(255,90,79,.6)`;
      });
      // chip: find current segment
      let i = 0; while (i < hops.length - 1 && t >= hops[i + 1]) i++;
      const [x0, y0] = pos(i);
      let x = x0, y = y0;
      if (i < hops.length - 1) {
        const k = C.k(t, hops[i + 1], 0.4, 'inOut');
        if (k > 0) { const [x1, y1] = pos(i + 1); x = x0 + (x1 - x0) * k; y = y0 + (y1 - y0) * k - Math.sin(Math.PI * k) * 70; }
      }
      const kA = C.k(t, hops[0], 0.35, 'back');
      chip.style.opacity = C.k(t, hops[0], 0.1);
      chip.style.transform = `translate(${x}px, ${y + Math.sin(t * 3) * 3}px) scale(${Math.max(0, kA)})`;
      if (pill) { const kP = C.k(t, pillAt, 0.3, 'back'); pill.style.opacity = C.k(t, pillAt, 0.1); pill.style.transform = `scale(${Math.max(0, kP) * (1 + 0.03 * Math.sin(t * 6))}) rotate(-2deg)`; }
      if (sub) { sub.style.opacity = C.k(t, subAt, 0.15); sub.style.transform = `translateY(${(1 - C.k(t, subAt, 0.3, 'out')) * 24}px)`; }
      if (stamp) { const kS = C.k(t, stampAt, 0.35, 'back'); stamp.style.opacity = C.k(t, stampAt, 0.1); stamp.style.transform = `translateX(-50%) scale(${Math.max(0, kS) * (1 + 0.8 * (1 - Math.min(1, kS)))}) rotate(-6deg)`; }
      const shake = stamp && t > stampAt && t < stampAt + 0.3 ? Math.sin(t * 80) * 8 * (stampAt + 0.3 - t) / 0.3 : 0;
      card.style.translate = `${shake}px 0`;
    };
  };

  // -------------------------------------------------------------- trWeek ---
  // Week-in-review hook: 2x2 dark tiles (day, brand chip, name, big value)
  // flip in one after another and glow in their tone; a red news ticker
  // scrolls along the bottom of the stage. Sub line + stamp.
  S.trWeek = (st, p, ctx) => {
    const card = T.card(st, { pad: 40, ...p.card });
    const head = C.h('div', { class: 'ctr', style: { justifyContent: 'space-between', gap: '16px' } }, card);
    const tag = C.h('div', { style: { display: 'inline-flex', alignItems: 'center', gap: '12px', padding: '10px 22px', borderRadius: '14px', background: INK, color: '#fff', fontSize: '30px', fontWeight: 900, letterSpacing: '2px' } }, head);
    const dot = C.h('span', { style: { width: '16px', height: '16px', borderRadius: '50%', background: RD } }, tag);
    tag.insertAdjacentHTML('beforeend', `<span>${p.tag || 'WOCHENRÜCKBLICK'}</span>`);
    if (p.right) C.h('div', { style: { fontSize: '30px', fontWeight: 800, color: GR } }, head, p.right);
    const hl = C.h('div', { style: { fontSize: (p.size || 64) + 'px', fontWeight: 900, color: INK, letterSpacing: '-1.5px', lineHeight: 1.06, margin: '18px 0 18px' } }, card);
    hl.innerHTML = T.rich(p.title || '', RD);
    const TH = p.tileH || 196, TK = 64, W = 904, gap = 18, SH = 20 + TH * 2 + gap + 20 + TK;
    const stage = C.h('div', { style: { position: 'relative', height: SH + 'px', borderRadius: '30px', overflow: 'hidden', background: '#16181d', perspective: '900px' } }, card); stage.dataset.own = 1;
    const TW = (W - 40 - gap) / 2;
    const items = p.items || [];
    const tiles = items.map((it, i) => {
      const x = 20 + (i % 2) * (TW + gap), y = 20 + Math.floor(i / 2) * (TH + gap);
      const col = it.tone === 'green' ? '#2fd17f' : it.tone === 'gold' ? '#f2c230' : '#ff5a4f';
      const el = C.h('div', { style: { position: 'absolute', left: x + 'px', top: y + 'px', width: TW + 'px', height: TH + 'px', borderRadius: '22px', background: '#23262d', borderLeft: `8px solid ${col}`, boxSizing: 'border-box', padding: '16px 22px', opacity: 0, transformOrigin: '50% 0' } }, stage);
      C.h('div', { style: { fontSize: '22px', fontWeight: 900, color: '#9aa0a8', letterSpacing: '2px' } }, el, it.day);
      const row = C.h('div', { class: 'ctr', style: { justifyContent: 'flex-start', gap: '12px', marginTop: '8px' } }, el);
      C.chip(it.brand, 50, row);
      C.h('div', { style: { fontSize: '30px', fontWeight: 900, color: '#fff', whiteSpace: 'nowrap' } }, row, it.name);
      const v = C.h('div', { style: { fontSize: (it.size || 58) + 'px', fontWeight: 900, color: col, letterSpacing: '-1.5px', whiteSpace: 'nowrap', marginTop: '6px' } }, el, it.value);
      const at = it.at ?? 0.5 + i * 0.75;
      ctx.cue('whoosh', at - 0.08, 0.4); ctx.cue(it.tone === 'green' ? 'ding' : 'impact', at + 0.25, 0.5);
      return { el, v, at, col };
    });
    const tk = C.h('div', { style: { position: 'absolute', left: 0, right: 0, bottom: 0, height: TK + 'px', background: RD, overflow: 'hidden', opacity: 0 } }, stage);
    const txt = (p.ticker || ['BREAKING']).map((s) => '+++ ' + s + ' ').join('') + '+++ ';
    const run = C.h('div', { style: { position: 'absolute', left: 0, top: 0, height: TK + 'px', lineHeight: TK + 'px', whiteSpace: 'nowrap', fontSize: '30px', fontWeight: 900, color: '#fff', letterSpacing: '1px' } }, tk, txt + txt + txt);
    let sub;
    if (p.sub) { sub = C.h('div', { style: { fontSize: (p.subSize || 40) + 'px', fontWeight: 900, color: INK, marginTop: '20px', textAlign: 'center', opacity: 0 } }, card); sub.innerHTML = T.rich(p.sub, RD); }
    if (p.stamp) C.h('div', { style: { height: (p.stampRow || 110) + 'px' } }, card);
    const stamp = p.stamp ? stampEl(card, p.stamp, RD, 0, 0, p.stampSize || 64) : null;
    if (stamp) { stamp.style.left = '50%'; stamp.style.top = 'auto'; stamp.style.bottom = '30px'; stamp.style.zIndex = 10; }
    const tkAt = p.tickerAt ?? 0.2, last = tiles.length ? tiles[tiles.length - 1].at : 1, subAt = p.subAt ?? last + 0.8, stampAt = p.stampAt ?? subAt + 0.55;
    ctx.cue('alert', tkAt, 0.4); if (sub) ctx.cue('pop', subAt, 0.5); if (stamp) ctx.cue('stamp', stampAt, 0.95);
    let runW = 0;
    return (t) => {
      T.enter(card, t);
      const ph = (t * 1.8) % 1; dot.style.boxShadow = `0 0 0 ${ph * 12}px rgba(229,57,47,${0.6 * (1 - ph)})`;
      tiles.forEach((o) => {
        const k = C.k(t, o.at, 0.45, 'back');
        o.el.style.opacity = C.k(t, o.at, 0.1);
        o.el.style.transform = `rotateX(${(1 - Math.min(1, Math.max(0, k))) * -90}deg) scale(${0.92 + 0.08 * Math.max(0, Math.min(1.1, k))})`;
        o.el.style.boxShadow = t > o.at + 0.4 ? `0 0 ${16 + 10 * Math.sin(t * 4 + o.at * 3)}px ${o.col}55` : 'none';
        o.v.style.transform = `scale(${1 + 0.12 * Math.sin(Math.PI * C.k(t, o.at + 0.25, 0.3))})`;
        o.v.style.transformOrigin = '0 50%';
      });
      tk.style.opacity = C.k(t, tkAt, 0.2);
      if (!runW) runW = run.scrollWidth / 3 || 1;
      run.style.transform = `translateX(${-((t * (p.tickerSpeed || 170)) % runW)}px)`;
      if (sub) { sub.style.opacity = C.k(t, subAt, 0.15); sub.style.transform = `translateY(${(1 - C.k(t, subAt, 0.3, 'out')) * 24}px)`; }
      if (stamp) { const kS = C.k(t, stampAt, 0.35, 'back'); stamp.style.opacity = C.k(t, stampAt, 0.1); stamp.style.transform = `translateX(-50%) scale(${Math.max(0, kS) * (1 + 0.8 * (1 - Math.min(1, kS)))}) rotate(-6deg)`; }
      const shake = stamp && t > stampAt && t < stampAt + 0.3 ? Math.sin(t * 80) * 8 * (stampAt + 0.3 - t) / 0.3 : 0;
      card.style.translate = `${shake}px 0`;
    };
  };

  // ------------------------------------------------------------ hookFrame ---
  // Shared frame for hook cards: tag + right text, title, own stage, optional
  // sub line and bottom stamp. fin(t) handles entrance, dot pulse, sub,
  // stamp and stamp shake.
  const hookFrame = (st, p, ctx, o = {}) => {
    const card = T.card(st, { pad: 40, ...p.card });
    const head = C.h('div', { class: 'ctr', style: { justifyContent: 'space-between', gap: '16px' } }, card);
    const tag = C.h('div', { style: { display: 'inline-flex', alignItems: 'center', gap: '12px', padding: '10px 22px', borderRadius: '14px', background: o.tagBg || INK, color: '#fff', fontSize: '30px', fontWeight: 900, letterSpacing: '2px' } }, head);
    const dot = C.h('span', { style: { width: '16px', height: '16px', borderRadius: '50%', background: o.dot || '#fff' } }, tag);
    tag.insertAdjacentHTML('beforeend', `<span>${p.tag || o.tag || 'BREAKING'}</span>`);
    if (p.right) C.h('div', { style: { fontSize: '30px', fontWeight: 800, color: GR } }, head, p.right);
    const hl = C.h('div', { style: { fontSize: (p.size || 62) + 'px', fontWeight: 900, color: INK, letterSpacing: '-1.5px', lineHeight: 1.06, margin: '18px 0 18px' } }, card);
    hl.innerHTML = T.rich(p.title || '', p.accent || o.accent || RD);
    const SH = p.stageH || o.SH || 540, W = 904;
    const stage = C.h('div', { style: { position: 'relative', height: SH + 'px', borderRadius: '30px', overflow: 'hidden', background: o.bg || '#16181d' } }, card); stage.dataset.own = 1;
    let sub;
    if (p.sub) { sub = C.h('div', { style: { fontSize: (p.subSize || 40) + 'px', fontWeight: 900, color: INK, marginTop: '20px', textAlign: 'center', opacity: 0 } }, card); sub.innerHTML = T.rich(p.sub, p.subAccent || o.subAccent || RD); }
    if (p.stamp) C.h('div', { style: { height: (p.stampRow || 110) + 'px' } }, card);
    const stamp = p.stamp ? stampEl(card, p.stamp, p.stampColor || o.stampColor || RD, 0, 0, p.stampSize || 60) : null;
    if (stamp) { stamp.style.left = '50%'; stamp.style.top = 'auto'; stamp.style.bottom = '30px'; stamp.style.zIndex = 10; }
    const F = { card, stage, SH, W, sub, stamp, subAt: 99, stampAt: 99, extraShake: 0 };
    F.cues = (subAt, stampAt) => { F.subAt = p.subAt ?? subAt; F.stampAt = p.stampAt ?? stampAt; if (sub) ctx.cue('pop', F.subAt, 0.5); if (stamp) ctx.cue('stamp', F.stampAt, 0.95); };
    const dc = o.pulse || '255,255,255';
    F.fin = (t) => {
      const ph = (t * 1.8) % 1; dot.style.boxShadow = `0 0 0 ${ph * 12}px rgba(${dc},${0.6 * (1 - ph)})`;
      if (sub) { sub.style.opacity = C.k(t, F.subAt, 0.15); sub.style.transform = `translateY(${(1 - C.k(t, F.subAt, 0.3, 'out')) * 24}px)`; }
      if (stamp) { const kS = C.k(t, F.stampAt, 0.35, 'back'); stamp.style.opacity = C.k(t, F.stampAt, 0.1); stamp.style.transform = `translateX(-50%) scale(${Math.max(0, kS) * (1 + 0.8 * (1 - Math.min(1, kS)))}) rotate(-6deg)`; }
      const shake = (stamp && t > F.stampAt && t < F.stampAt + 0.3 ? Math.sin(t * 80) * 8 * (F.stampAt + 0.3 - t) / 0.3 : 0) + F.extraShake;
      card.style.translate = `${shake}px 0`;
    };
    return F;
  };
  const pillEl = (parent, txt, bg, col, size, extra = {}) => C.h('div', { style: { position: 'absolute', padding: '8px 18px', borderRadius: '14px', background: bg, color: col, fontSize: size + 'px', fontWeight: 900, whiteSpace: 'nowrap', opacity: 0, zIndex: 4, ...extra } }, parent, txt);
  const popIn = (el, t, at, rot = 0, base = '') => { const k = C.k(t, at, 0.3, 'back'); el.style.opacity = C.k(t, at, 0.08); el.style.transform = `${base} scale(${Math.max(0, k)}) rotate(${rot}deg)`; };

  // ------------------------------------------------------------ trTarget ---
  // Price-target crash: a price scale, the bank's target flag sits high and
  // then drops (old level struck through, "−35 %"), the current price line
  // sits far below; a green arrow then grows from "now" to the new target
  // with an upside pill ("+122 %?").
  S.trTarget = (st, p, ctx) => {
    const F = hookFrame(st, p, ctx, { tag: 'KURSZIEL', dot: '#f7931a', pulse: '247,147,26' });
    const { stage, SH, W } = F;
    const lo = p.lo ?? 30000, hi = p.hi ?? 175000, Y = (v) => 30 + (hi - v) / (hi - lo) * (SH - 60);
    (p.grid || [50000, 100000, 150000]).forEach((g) => {
      C.h('div', { style: { position: 'absolute', left: '110px', right: '20px', top: Y(g) + 'px', height: '2px', background: 'rgba(255,255,255,.07)' } }, stage);
      C.h('div', { style: { position: 'absolute', left: '22px', top: Y(g) - 16 + 'px', fontSize: '24px', fontWeight: 800, color: '#5d636c' } }, stage, Math.round(g / 1000) + 'k $');
    });
    const oldV = p.old ?? 159159, newV = p.new ?? 104038, now = p.now ?? 46757;
    const fmt = (v) => Math.round(v).toLocaleString('de-DE') + ' $';
    // current price line + coin
    const yN = Y(now);
    const nowLine = C.h('div', { style: { position: 'absolute', left: '110px', right: '20px', top: yN + 'px', height: '0', borderTop: '4px dashed #f7931a', opacity: 0 } }, stage);
    const coin = C.chip(p.coin || 'BTC', 64, stage); Object.assign(coin.style, { position: 'absolute', left: W - 110 + 'px', top: yN - 32 + 'px', opacity: 0, zIndex: 3 });
    const nowLab = pillEl(stage, p.nowLabel || 'JETZT ≈ ' + fmt(now), '#f7931a', '#2b1600', 28, { left: '120px', top: yN - 62 + 'px' });
    // ghost of the old target
    const yO = Y(oldV), yNew = Y(newV);
    const ghost = C.h('div', { style: { position: 'absolute', left: '110px', right: '20px', top: yO + 'px', height: '0', borderTop: '3px dashed rgba(255,255,255,.25)', opacity: 0 } }, stage);
    const ghostTxt = C.h('div', { style: { position: 'absolute', right: '30px', top: yO - 44 + 'px', fontSize: '30px', fontWeight: 900, color: 'rgba(255,255,255,.4)', opacity: 0 } }, stage, fmt(oldV));
    const strike = C.h('div', { style: { position: 'absolute', right: '22px', top: yO - 26 + 'px', height: '5px', width: '0px', background: RD, borderRadius: '3px', transform: 'rotate(-6deg)', zIndex: 2 } }, stage);
    // target group
    const grp = C.h('div', { style: { position: 'absolute', left: '110px', right: '20px', top: yO + 'px', height: 0, zIndex: 3, opacity: 0 } }, stage);
    C.h('div', { style: { position: 'absolute', left: 0, right: 0, top: '-2px', height: '5px', background: '#fff', borderRadius: '3px', boxShadow: '0 0 14px rgba(255,255,255,.6)' } }, grp);
    const flag = C.h('div', { class: 'ctr', style: { position: 'absolute', left: (p.flagX ?? 150) + 'px', top: '-74px', gap: '12px', padding: '8px 18px 8px 10px', borderRadius: '16px', background: '#fff', boxShadow: '0 8px 24px rgba(0,0,0,.4)' } }, grp);
    C.chip(p.brand || 'TDC', 48, flag);
    const fl = C.h('div', {}, flag);
    C.h('div', { style: { fontSize: '20px', fontWeight: 800, color: GR, whiteSpace: 'nowrap' } }, fl, p.flagLabel || 'Ziel Ende 2027');
    const fv = C.h('div', { style: { fontSize: '36px', fontWeight: 900, color: INK, whiteSpace: 'nowrap', fontVariantNumeric: 'tabular-nums' } }, fl, fmt(oldV));
    const badge = pillEl(stage, p.badge || '−35 %', RD, '#fff', 48, { left: (p.badgeX ?? 560) + 'px', top: (yO + yNew) / 2 - 30 + 'px', boxShadow: '0 10px 30px rgba(229,57,47,.5)' });
    // up arrow now -> new target
    const AX = p.arrowX ?? 470;
    const svg = C.s('svg', { width: W, height: SH, viewBox: `0 0 ${W} ${SH}`, style: 'position:absolute;left:0;top:0;z-index:2' }, stage);
    const shaft = C.s('line', { x1: AX, x2: AX, y1: yN - 8, y2: yN - 8, stroke: '#2fd17f', 'stroke-width': 10, 'stroke-linecap': 'round', style: 'filter:drop-shadow(0 0 10px rgba(47,209,127,.8))' }, svg);
    const head = C.s('path', { d: '', fill: '#2fd17f', style: 'filter:drop-shadow(0 0 10px rgba(47,209,127,.8))' }, svg);
    const up = pillEl(stage, p.upside || '+122 % ?', '#2fd17f', '#06331d', 40, { left: AX + 30 + 'px', top: (yN + yNew) / 2 - 30 + 'px', boxShadow: '0 0 26px rgba(47,209,127,.7)' });
    const showAt = 0.2, nowAt = p.nowAt ?? 0.6, dropAt = p.dropAt ?? 1.3, dropDur = 0.9, arrowAt = p.arrowAt ?? 2.8, upAt = arrowAt + 0.7;
    ctx.cue('whoosh', showAt, 0.5); ctx.cue('pop', nowAt, 0.45);
    ctx.cue('alert', dropAt - 0.15, 0.4); ctx.cue('downer', dropAt, 0.6); for (let s = 0; s < dropDur; s += 0.12) ctx.cue('tick', dropAt + s, 0.3); ctx.cue('impact', dropAt + dropDur, 0.65); ctx.cue('stamp', dropAt + dropDur + 0.1, 0.55);
    ctx.cue('riser', arrowAt - 0.2, 0.4); ctx.cue('success', upAt, 0.6);
    F.cues(upAt + 0.6, upAt + 1.15);
    return (t) => {
      T.enter(F.card, t);
      grp.style.opacity = C.k(t, showAt, 0.15);
      const kd = C.k(t, dropAt, dropDur, 'out'), bounce = t > dropAt + dropDur ? Math.sin((t - dropAt - dropDur) * 18) * 6 * Math.max(0, 1 - (t - dropAt - dropDur) * 2.5) : 0;
      const y = yO + (yNew - yO) * kd + bounce;
      grp.style.top = y + 'px';
      fv.textContent = fmt(oldV + (newV - oldV) * kd); fv.style.color = kd > 0.02 ? RD : INK;
      grp.style.transform = `translateY(${Math.sin(t * 2) * 2}px)`;
      ghost.style.opacity = t > dropAt ? 1 : 0; ghostTxt.style.opacity = C.k(t, dropAt + 0.1, 0.2);
      strike.style.width = 190 * C.k(t, dropAt + dropDur, 0.25) + 'px';
      popIn(badge, t, dropAt + dropDur + 0.1, -4);
      nowLine.style.opacity = C.k(t, nowAt, 0.2); popIn(nowLab, t, nowAt, -2); popIn(coin, t, nowAt + 0.1);
      coin.style.transform += ` translateY(${Math.sin(t * 3) * 3}px)`;
      const ka = C.k(t, arrowAt, 0.7, 'out'), ty = yN - 8 + (yNew + 26 - (yN - 8)) * ka;
      shaft.setAttribute('y2', ty);
      head.setAttribute('d', ka > 0 ? `M${AX - 22} ${ty + 6} L${AX} ${ty - 22} L${AX + 22} ${ty + 6}Z` : '');
      popIn(up, t, upAt, -3);
      if (t > upAt + 0.3) up.style.transform += ` scale(${1 + 0.04 * Math.sin(t * 6)})`;
      F.extraShake = t > dropAt + dropDur && t < dropAt + dropDur + 0.25 ? Math.sin(t * 90) * 6 : 0;
      F.fin(t);
    };
  };

  // -------------------------------------------------------------- trPill ---
  // Pharma hook: a pill bottle shakes, the cap pops off and tablets burst
  // out and rain down; a white box counts prescriptions up, a green "+x %"
  // pill lands, then a navy analyst verdict badge slams in at the top.
  S.trPill = (st, p, ctx) => {
    const F = hookFrame(st, p, ctx, { tag: 'ABNEHMPILLE', tagBg: '#001965', bg: 'linear-gradient(160deg,#e7f0ff,#f7faff 60%,#e9f1fb)', accent: '#e8830c', subAccent: '#e8830c' });
    const { stage, SH, W } = F;
    const BX = 70, BY = 170, BW = 210, BH = 300;
    const bottle = C.h('div', { style: { position: 'absolute', left: BX + 'px', top: BY + 'px', width: BW + 'px', height: BH + 'px', zIndex: 3, transformOrigin: '50% 100%' } }, stage);
    bottle.innerHTML = `<svg width="${BW}" height="${BH}" viewBox="0 0 210 300"><defs><linearGradient id="btl" x1="0" x2="1"><stop offset="0" stop-color="#ffffff"/><stop offset=".55" stop-color="#eef2f8"/><stop offset="1" stop-color="#cfd8e6"/></linearGradient></defs><rect x="20" y="22" width="170" height="270" rx="34" fill="url(#btl)" stroke="#b9c4d4" stroke-width="4"/><rect x="34" y="96" width="142" height="130" rx="14" fill="${p.labelColor || '#001965'}"/><text x="105" y="150" text-anchor="middle" font-family="Arial" font-weight="900" font-size="30" fill="#fff">${p.label || 'Wegovy'}</text><text x="105" y="186" text-anchor="middle" font-family="Arial" font-weight="700" font-size="20" fill="#9fc0ff">${p.label2 || 'Tablette'}</text><rect x="50" y="40" width="18" height="230" rx="9" fill="#fff" opacity=".55"/></svg>`;
    const cap = C.h('div', { style: { position: 'absolute', left: BX + 22 + 'px', top: BY - 24 + 'px', width: BW - 44 + 'px', height: '54px', borderRadius: '14px', background: 'linear-gradient(180deg,#2f6bff,#1340b8)', zIndex: 4, boxShadow: 'inset 0 -6px 0 rgba(0,0,0,.2)' } }, stage);
    for (let i = 0; i < 7; i++) C.h('div', { style: { position: 'absolute', left: 14 + i * 20 + 'px', top: '8px', width: '6px', height: '38px', borderRadius: '3px', background: 'rgba(255,255,255,.25)' } }, cap);
    const pills = [...Array(p.count ?? 26)].map((_, i) => {
      const w = 46, h = 22, c = i % 3 === 0 ? ['#ffffff', '#2f6bff'] : i % 3 === 1 ? ['#ffffff', '#9fc0ff'] : ['#e8f0ff', '#1340b8'];
      const el = C.h('div', { style: { position: 'absolute', left: BX + BW / 2 - w / 2 + 'px', top: BY + 'px', width: w + 'px', height: h + 'px', borderRadius: h / 2 + 'px', background: `linear-gradient(90deg, ${c[0]} 50%, ${c[1]} 50%)`, boxShadow: '0 3px 6px rgba(0,30,90,.3)', opacity: 0, zIndex: 2 } }, stage);
      return { el, vx: 120 + C.rand(i + 3) * 640, vy: -(380 + C.rand(i + 9) * 300), rot: C.rand(i + 5) * 720 - 360, d: C.rand(i + 1) * 0.35, floor: SH - 28 - C.rand(i + 7) * 40 };
    });
    const box = C.h('div', { style: { position: 'absolute', left: '380px', top: '160px', width: '490px', height: '180px', borderRadius: '26px', background: '#fff', boxShadow: '0 16px 40px rgba(0,25,101,.18)', textAlign: 'center', padding: '22px 0 0', boxSizing: 'border-box', zIndex: 5, opacity: 0 } }, stage);
    C.h('div', { style: { fontSize: '28px', fontWeight: 800, color: GR } }, box, p.boxLabel || 'Rezepte pro Woche (USA)');
    const num = C.h('div', { style: { fontSize: '92px', fontWeight: 900, color: '#001965', letterSpacing: '-3px', fontVariantNumeric: 'tabular-nums' } }, box, '0');
    const up = pillEl(stage, p.up || '▲ +22 % in 1 Woche', '#2fd17f', '#06331d', 40, { left: '400px', top: '362px', boxShadow: '0 0 24px rgba(47,209,127,.6)' });
    const verdict = C.h('div', { class: 'ctr', style: { position: 'absolute', right: '24px', top: '22px', gap: '12px', padding: '10px 20px 10px 10px', borderRadius: '18px', background: '#003b70', color: '#fff', fontSize: '32px', fontWeight: 900, whiteSpace: 'nowrap', opacity: 0, zIndex: 6, boxShadow: '0 12px 30px rgba(0,30,80,.35)' } }, stage);
    C.chip(p.bank || 'CITI', 50, verdict);
    verdict.insertAdjacentHTML('beforeend', `<span>${p.verdict || 'Citi: NEUTRAL'}</span>`);
    const vTxt = pillEl(stage, p.verdictSub || 'Kursziel 298 DKK', '#fff', '#003b70', 28, { left: '30px', top: '28px', border: '3px solid #003b70' });
    const shakeAt = 0.2, popAt = p.popAt ?? 0.8, cntAt = p.countAt ?? 1.3, cntDur = 1.1, upAt = cntAt + cntDur + 0.15, vAt = p.verdictAt ?? upAt + 0.8;
    ctx.cue('blip', shakeAt, 0.4); ctx.cue('blip', shakeAt + 0.25, 0.4); ctx.cue('pop', popAt, 0.8); ctx.cue('whoosh', popAt + 0.05, 0.5);
    for (let i = 0; i < 6; i++) ctx.cue('tick', popAt + 0.5 + i * 0.09, 0.25);
    ctx.cue('whoosh', cntAt - 0.15, 0.35); T.countSfx(ctx, '', cntAt, cntDur); ctx.cue('success', upAt, 0.55);
    ctx.cue('impact', vAt, 0.6); ctx.cue('stamp', vAt + 0.05, 0.5);
    F.cues(vAt + 0.7, vAt + 1.25);
    const val = p.value || '185.187';
    return (t) => {
      T.enter(F.card, t);
      const sh = t > shakeAt && t < popAt ? Math.sin(t * 60) * 5 : 0;
      bottle.style.transform = `rotate(${sh * 0.6}deg) translateY(${Math.sin(t * 2) * 3}px)`;
      const kc = C.k(t, popAt, 0.7, 'out');
      cap.style.transform = `translate(${sh + kc * 150}px, ${-kc * 140 + Math.pow(kc, 2) * 60}px) rotate(${kc * 200}deg)`;
      cap.style.opacity = 1 - C.k(t, popAt + 0.55, 0.2);
      pills.forEach((o) => {
        const tt = t - popAt - o.d; if (tt < 0) { o.el.style.opacity = 0; return; }
        const x = o.vx * Math.min(tt, 1.2) * 0.9, yRaw = BY + o.vy * tt + 900 * tt * tt, y = Math.min(yRaw, o.floor);
        o.el.style.opacity = 1; o.el.style.transform = `translate(${x}px, ${y - BY}px) rotate(${o.rot * Math.min(tt, 1)}deg)`;
      });
      const kb = C.k(t, cntAt - 0.15, 0.35, 'back'); box.style.opacity = C.k(t, cntAt - 0.15, 0.1); box.style.transform = `scale(${0.9 + 0.1 * Math.max(0, kb)})`;
      num.textContent = C.count(val, C.k(t, cntAt, cntDur, 'out'));
      popIn(up, t, upAt, -2);
      const kv = C.k(t, vAt, 0.3, 'back');
      verdict.style.opacity = C.k(t, vAt, 0.08); verdict.style.transform = `translateY(${(1 - Math.min(1, Math.max(0, kv))) * -60}px) scale(${1 + 0.3 * (1 - Math.min(1, Math.max(0, kv)))})`;
      popIn(vTxt, t, vAt + 0.25, 0);
      F.extraShake = t > vAt && t < vAt + 0.25 ? Math.sin(t * 90) * 6 : 0;
      F.fin(t);
    };
  };

  // ------------------------------------------------------------ trFiling ---
  // Last-minute filing: a deadline clock races down and freezes when the
  // document is stamped "EINGEREICHT"; a highlighter then marks the
  // revelations one by one (red text), while "who investigates" chips pop
  // in on the left. Ends with sub + stamp.
  S.trFiling = (st, p, ctx) => {
    const F = hookFrame(st, p, ctx, { tag: 'ENTHÜLLT', tagBg: RD, bg: 'radial-gradient(circle at 75% 30%, #1f2a12, #16181d 65%)' });
    const { stage, SH, W } = F;
    const clock = C.h('div', { style: { position: 'absolute', left: '20px', top: '20px', width: '280px', height: '150px', borderRadius: '22px', background: '#23262d', border: '3px solid #3a3f48', textAlign: 'center', paddingTop: '16px', boxSizing: 'border-box', zIndex: 3 } }, stage);
    C.h('div', { style: { fontSize: '22px', fontWeight: 900, color: '#9aa0a8', letterSpacing: '2px' } }, clock, p.clockLabel || 'FRIST ENDET IN');
    const cnum = C.h('div', { style: { fontSize: '58px', fontWeight: 900, color: '#ff5a4f', fontVariantNumeric: 'tabular-nums', letterSpacing: '-1px', marginTop: '6px' } }, clock, '');
    const who = C.h('div', { style: { position: 'absolute', left: '20px', top: '196px', width: '280px', zIndex: 3 } }, stage);
    C.h('div', { style: { fontSize: '24px', fontWeight: 900, color: '#9aa0a8', letterSpacing: '1px', marginBottom: '10px', opacity: 0 } }, who, p.whoLabel || 'ES ERMITTELN:');
    const whoH = who.firstChild;
    const chips = (p.who || ['SEC', 'Justizministerium', 'Handelsministerium', 'US-Staaten']).map((w) => C.h('div', { style: { display: 'block', width: 'fit-content', padding: '8px 16px', borderRadius: '12px', background: 'rgba(229,57,47,.18)', border: '2px solid #ff5a4f', color: '#ffb3ad', fontSize: '26px', fontWeight: 900, marginBottom: '10px', opacity: 0, whiteSpace: 'nowrap' } }, who, w));
    const doc = C.h('div', { style: { position: 'absolute', left: '330px', top: '22px', width: '550px', height: SH - 44 + 'px', borderRadius: '14px', background: '#fbfbf8', boxShadow: '0 20px 50px rgba(0,0,0,.5)', padding: '24px 28px', boxSizing: 'border-box', zIndex: 2, transformOrigin: '50% 100%' } }, stage);
    const dh = C.h('div', { class: 'ctr', style: { justifyContent: 'flex-start', gap: '12px', borderBottom: '3px solid #e2e4e8', paddingBottom: '14px', marginBottom: '14px' } }, doc);
    C.chip(p.brand || 'NVDA', 50, dh);
    const dht = C.h('div', {}, dh);
    C.h('div', { style: { fontSize: '30px', fontWeight: 900, color: INK } }, dht, p.docTitle || 'FORM 10-Q');
    C.h('div', { style: { fontSize: '20px', fontWeight: 700, color: GR } }, dht, p.docSub || 'Quartalsbericht an die SEC');
    const rows = (p.rows || ['Vorladung: Grand Jury', 'Export-Strafen möglich', 'Kontrollen nicht wirksam', 'CEO-Gehalt: 1 $']).map((r, i) => {
      const wrap = C.h('div', { style: { position: 'relative', height: '62px', marginBottom: '8px' } }, doc);
      const bar = C.h('div', { style: { position: 'absolute', left: 0, top: '22px', height: '16px', width: (70 + (i * 37) % 25) + '%', borderRadius: '8px', background: '#e3e5e9' } }, wrap);
      const hi = C.h('div', { style: { position: 'absolute', left: '-6px', top: '6px', height: '50px', width: '0%', borderRadius: '8px', background: 'rgba(255,214,0,.75)' } }, wrap);
      const tx = C.h('div', { style: { position: 'absolute', left: '6px', top: '8px', fontSize: (i === 3 ? 36 : 30) + 'px', fontWeight: 900, color: RD, whiteSpace: 'nowrap', opacity: 0 } }, wrap, r);
      return { bar, hi, tx };
    });
    for (let i = 0; i < 2; i++) C.h('div', { style: { height: '16px', width: (60 - i * 15) + '%', borderRadius: '8px', background: '#eceef1', marginTop: '18px' } }, doc);
    const ok = C.h('div', { style: { position: 'absolute', right: '40px', bottom: '40px', padding: '6px 18px', border: '6px solid #0d7d4d', borderRadius: '12px', color: '#0d7d4d', fontSize: '40px', fontWeight: 900, letterSpacing: '2px', opacity: 0, zIndex: 4, background: 'rgba(255,255,255,.85)' } }, stage, p.filed || 'EINGEREICHT');
    const docAt = 0.15, tickDur = p.tickDur ?? 1.2, fileAt = docAt + tickDur + 0.1, hiAt = p.hiAt ?? fileAt + 0.55, hiStep = p.hiStep ?? 0.55;
    const from = p.fromSec ?? 3 * 3600, to = p.toSec ?? 49 * 60 + 12;
    const hms = (s) => [Math.floor(s / 3600), Math.floor(s / 60) % 60, Math.floor(s % 60)].map((v) => String(v).padStart(2, '0')).join(':');
    ctx.cue('whoosh', docAt, 0.55); for (let s = 0; s < tickDur; s += 0.1) ctx.cue('tick', docAt + s, 0.3);
    ctx.cue('stamp', fileAt, 0.8); ctx.cue('ding', fileAt + 0.1, 0.4);
    rows.forEach((r, i) => { ctx.cue('marker', hiAt + i * hiStep, 0.6); ctx.cue(i === rows.length - 1 ? 'cash' : 'alert', hiAt + i * hiStep + 0.25, i === rows.length - 1 ? 0.6 : 0.3); });
    const whoAt = hiAt + 0.2;
    chips.forEach((c, i) => ctx.cue('blip', whoAt + i * 0.45, 0.35));
    const lastAt = hiAt + (rows.length - 1) * hiStep;
    F.cues(lastAt + 0.7, lastAt + 1.25);
    return (t) => {
      T.enter(F.card, t);
      const kd = C.k(t, docAt, 0.5, 'back');
      doc.style.transform = `translateY(${(1 - Math.min(1, Math.max(0, kd))) * SH}px) rotate(${1.5 - kd * 2.5}deg)`;
      const kt = C.k(t, docAt, tickDur, 'out');
      cnum.textContent = hms(from + (to - from) * kt);
      clock.style.borderColor = t > fileAt ? '#2fd17f' : t % 0.5 < 0.25 ? '#ff5a4f' : '#3a3f48';
      cnum.style.color = t > fileAt ? '#2fd17f' : '#ff5a4f';
      const kO = C.k(t, fileAt, 0.3, 'back'); ok.style.opacity = C.k(t, fileAt, 0.08) * (1 - 0.65 * C.k(t, hiAt - 0.1, 0.3));
      ok.style.transform = `scale(${Math.max(0, kO) * (1 + 0.8 * (1 - Math.min(1, Math.max(0, kO))))}) rotate(-8deg)`;
      rows.forEach((r, i) => {
        const a = hiAt + i * hiStep, kh = C.k(t, a, 0.3, 'out');
        r.hi.style.width = (kh * 102) + '%'; r.bar.style.opacity = 1 - C.k(t, a + 0.1, 0.15); r.tx.style.opacity = C.k(t, a + 0.12, 0.15);
        r.tx.style.transform = `scale(${1 + 0.1 * Math.sin(Math.PI * C.k(t, a + 0.12, 0.3))})`; r.tx.style.transformOrigin = '0 50%';
      });
      whoH.style.opacity = C.k(t, whoAt - 0.1, 0.2);
      chips.forEach((c, i) => popIn(c, t, whoAt + i * 0.45, 0));
      F.extraShake = t > fileAt && t < fileAt + 0.2 ? Math.sin(t * 90) * 5 : 0;
      F.fin(t);
    };
  };

  // ------------------------------------------------------------ trUnlock ---
  // Lock-up expiry: a big padlock (date on the body) shakes, the shackle
  // springs open and share tiles pour out and pile up on the floor; two
  // white boxes count shares and dollar value; a red "Ausverkauf?" badge.
  S.trUnlock = (st, p, ctx) => {
    const F = hookFrame(st, p, ctx, { tag: 'SPERRFRIST', SH: 590, tagBg: '#c96442', bg: 'radial-gradient(circle at 50% 60%, #3a2219, #16181d 70%)' });
    const { stage, SH, W } = F;
    const LX = W / 2, BW = 250, BH = 190, BT = p.lockTop ?? 350;
    const shackle = C.h('div', { style: { position: 'absolute', left: LX - 90 + 'px', top: BT - 130 + 'px', width: '180px', height: '170px', zIndex: 2, transformOrigin: '86% 100%' } }, stage);
    shackle.innerHTML = '<svg width="180" height="170" viewBox="0 0 180 170"><path d="M22 170 L22 80 A68 68 0 0 1 158 80 L158 170" fill="none" stroke="#c9ced6" stroke-width="30" stroke-linecap="round"/><path d="M22 170 L22 80 A68 68 0 0 1 158 80 L158 170" fill="none" stroke="#eef1f4" stroke-width="10" stroke-linecap="round" opacity=".6"/></svg>';
    const body = C.h('div', { style: { position: 'absolute', left: LX - BW / 2 + 'px', top: BT + 'px', width: BW + 'px', height: BH + 'px', borderRadius: '30px', background: 'linear-gradient(160deg,#e9a17d,#c96442 55%,#9c4528)', boxShadow: '0 18px 40px rgba(0,0,0,.5), inset 0 -10px 0 rgba(0,0,0,.15)', zIndex: 3, textAlign: 'center', paddingTop: '22px', boxSizing: 'border-box' } }, stage);
    C.h('div', { style: { fontSize: '24px', fontWeight: 900, color: '#ffe8dc', letterSpacing: '3px' } }, body, p.lockLabel || 'LOCK-UP ENDET');
    C.h('div', { style: { fontSize: '64px', fontWeight: 900, color: '#fff', letterSpacing: '-1px', lineHeight: 1.1 } }, body, p.date || '15.12.');
    const kh = C.h('div', { style: { width: '22px', height: '34px', borderRadius: '11px', background: '#5a2614', margin: '4px auto 0' } }, body);
    const tiles = [...Array(p.count ?? 34)].map((_, i) => {
      const el = C.h('div', { class: 'ctr', style: { position: 'absolute', left: LX - 34 + 'px', top: BT + 60 + 'px', width: '68px', height: '44px', borderRadius: '10px', background: i % 4 ? '#f4e9e1' : '#ffffff', color: '#c96442', fontSize: '20px', fontWeight: 900, boxShadow: '0 4px 10px rgba(0,0,0,.35)', opacity: 0, zIndex: 1 } }, stage, p.tile || 'ANT');
      const side = i % 2 ? 1 : -1, dist = 160 + C.rand(i + 2) * 260;
      return { el, tx: side * dist, d: C.rand(i + 7) * 0.9, floor: SH - 50 - (Math.floor(i / 6) % 3) * 30 - C.rand(i + 4) * 10, rot: (C.rand(i + 1) - 0.5) * 70 };
    });
    const mkBox = (x, label) => {
      const b = C.h('div', { style: { position: 'absolute', left: x + 'px', top: '22px', width: '400px', height: '130px', borderRadius: '22px', background: '#fff', textAlign: 'center', paddingTop: '14px', boxSizing: 'border-box', zIndex: 5, opacity: 0, boxShadow: '0 12px 30px rgba(0,0,0,.35)' } }, stage);
      C.h('div', { style: { fontSize: '24px', fontWeight: 800, color: GR } }, b, label);
      const v = C.h('div', { style: { fontSize: '62px', fontWeight: 900, color: INK, letterSpacing: '-2px', whiteSpace: 'nowrap' } }, b, '');
      return { b, v };
    };
    const b1 = mkBox(30, p.label1 || 'Aktien werden frei'), b2 = mkBox(W - 430, p.label2 || 'Wert');
    const badge = pillEl(stage, p.badge || 'Ausverkauf?', RD, '#fff', 40, { right: '30px', top: BT + 40 + 'px', boxShadow: '0 10px 30px rgba(229,57,47,.5)' });
    const v1 = p.value1 || '303 Mio.', v2 = p.value2 || '≈ 35 Mrd. $';
    const shakeAt = 0.3, openAt = p.openAt ?? 1.0, c1 = p.count1At ?? 1.6, c2 = p.count2At ?? 2.5, bAt = p.badgeAt ?? 3.5;
    ctx.cue('lock', shakeAt, 0.5); ctx.cue('crack', openAt, 0.7); ctx.cue('impact', openAt + 0.05, 0.5); ctx.cue('whoosh', openAt + 0.1, 0.5);
    for (let i = 0; i < 8; i++) ctx.cue('tick', openAt + 0.2 + i * 0.12, 0.25);
    ctx.cue('whoosh', c1 - 0.15, 0.35); T.countSfx(ctx, '', c1, 0.9); ctx.cue('whoosh', c2 - 0.15, 0.35); T.countSfx(ctx, v2, c2, 0.9);
    ctx.cue('alert', bAt, 0.5);
    F.cues(bAt + 0.6, bAt + 1.15);
    return (t) => {
      T.enter(F.card, t);
      const sh = t > shakeAt && t < openAt ? Math.sin(t * 70) * 6 * C.k(t, shakeAt, 0.3) : 0;
      const ko = C.k(t, openAt, 0.45, 'back');
      shackle.style.transform = `translate(${sh}px, ${-ko * 46}px) rotate(${ko * 28}deg)`;
      body.style.transform = `translateX(${sh}px) rotate(${sh * 0.4}deg) scale(${1 + 0.06 * Math.sin(Math.PI * C.k(t, openAt, 0.25))})`;
      kh.style.background = t > openAt ? '#2fd17f' : '#5a2614';
      tiles.forEach((o) => {
        const tt = t - openAt - 0.1 - o.d; if (tt < 0) { o.el.style.opacity = 0; return; }
        const k = Math.min(1, tt / 0.8), x = o.tx * k, yUp = -200 * Math.sin(Math.PI * Math.min(1, tt / 0.6)) * (1 - k * 0.3);
        const y = Math.min(BT + 60 + yUp + 700 * Math.max(0, tt - 0.3) * Math.max(0, tt - 0.3), o.floor);
        o.el.style.opacity = 1; o.el.style.transform = `translate(${x}px, ${y - BT - 60}px) rotate(${o.rot * k}deg)`;
      });
      [[b1, c1, v1], [b2, c2, v2]].forEach(([b, at, v]) => { const k = C.k(t, at - 0.15, 0.35, 'back'); b.b.style.opacity = C.k(t, at - 0.15, 0.1); b.b.style.transform = `translateY(${(1 - Math.min(1, Math.max(0, k))) * -30}px)`; b.v.textContent = C.count(v, C.k(t, at, 0.9, 'out')); });
      b2.v.style.color = t > c2 + 0.9 ? RD : INK;
      popIn(badge, t, bAt, 4);
      if (t > bAt + 0.3) badge.style.transform += ` scale(${1 + 0.05 * Math.sin(t * 7)})`;
      F.extraShake = t > openAt && t < openAt + 0.25 ? Math.sin(t * 90) * 6 : 0;
      F.fin(t);
    };
  };

  // -------------------------------------------------------------- trGift ---
  // Christmas-present hook: snow falls in a dark festive stage, a red gift
  // box with gold ribbon and a "5.000 €" tag shakes, a "?" glows through the
  // lid gap; two boxes show a paradox (green / red). With p.reveal the lid
  // flies off, light rays burst and the stock card rises out with confetti.
  S.trGift = (st, p, ctx) => {
    const F = hookFrame(st, p, ctx, { tag: p.reveal ? 'REVEAL' : 'GESCHENK', SH: 600, tagBg: '#b3122a', dot: '#ffd34d', pulse: '255,211,77', bg: 'radial-gradient(circle at 50% 75%, #1f4a33, #0f2219 60%, #0b140f)' });
    const { stage, SH, W } = F;
    const LX = W / 2, BW = 330, BH = 220, BT = SH - 40 - BH;
    // snow (inside the stage only)
    const flakes = [...Array(46)].map((_, i) => ({ el: C.h('div', { style: { position: 'absolute', left: 0, top: 0, width: 4 + C.rand(i + 3) * 8 + 'px', height: 4 + C.rand(i + 3) * 8 + 'px', borderRadius: '50%', background: '#fff', opacity: 0.35 + C.rand(i + 9) * 0.5, zIndex: 0 } }, stage), x: C.rand(i + 1) * W, sp: 40 + C.rand(i + 5) * 70, ph: C.rand(i + 11) * SH, sw: 10 + C.rand(i + 13) * 20 }));
    // light rays (reveal)
    const rays = C.h('div', { style: { position: 'absolute', left: LX - 420 + 'px', top: BT - 420 + 'px', width: '840px', height: '840px', borderRadius: '50%', background: 'repeating-conic-gradient(rgba(255,226,120,.28) 0deg 9deg, rgba(255,226,120,0) 9deg 22deg)', opacity: 0, zIndex: 1, WebkitMaskImage: 'radial-gradient(circle, #000 25%, transparent 68%)' } }, stage);
    const glow = C.h('div', { style: { position: 'absolute', left: LX - 150 + 'px', top: BT - 40 + 'px', width: '300px', height: '80px', borderRadius: '50%', background: 'radial-gradient(ellipse, rgba(255,226,120,.95), rgba(255,226,120,0) 70%)', opacity: 0, zIndex: 2 } }, stage);
    // box
    const box = C.h('div', { style: { position: 'absolute', left: LX - BW / 2 + 'px', top: BT + 'px', width: BW + 'px', height: BH + 'px', borderRadius: '14px', background: 'linear-gradient(160deg,#e23a4e,#b3122a 60%,#7d0b1c)', boxShadow: '0 22px 40px rgba(0,0,0,.55), inset 0 -12px 0 rgba(0,0,0,.18)', zIndex: 4, transformOrigin: '50% 100%' } }, stage);
    C.h('div', { style: { position: 'absolute', left: BW / 2 - 24 + 'px', top: 0, width: '48px', height: '100%', background: 'linear-gradient(90deg,#d9a520,#ffe27a,#d9a520)' } }, box);
    const lid = C.h('div', { style: { position: 'absolute', left: LX - BW / 2 - 18 + 'px', top: BT - 62 + 'px', width: BW + 36 + 'px', height: '66px', zIndex: 5, transformOrigin: '50% 100%' } }, stage);
    C.h('div', { style: { position: 'absolute', inset: 0, borderRadius: '12px', background: 'linear-gradient(160deg,#ef4b5f,#c3162f 60%,#8e0d20)', boxShadow: '0 8px 16px rgba(0,0,0,.35)' } }, lid);
    C.h('div', { style: { position: 'absolute', left: (BW + 36) / 2 - 24 + 'px', top: 0, width: '48px', height: '100%', background: 'linear-gradient(90deg,#d9a520,#ffe27a,#d9a520)' } }, lid);
    const bow = C.h('div', { style: { position: 'absolute', left: (BW + 36) / 2 - 90 + 'px', top: '-74px', width: '180px', height: '80px' } }, lid);
    bow.innerHTML = '<svg width="180" height="80" viewBox="0 0 180 80"><path d="M90 66 C60 10 8 8 14 40 C18 64 60 66 90 66Z" fill="#f2c232" stroke="#b88a10" stroke-width="4"/><path d="M90 66 C120 10 172 8 166 40 C162 64 120 66 90 66Z" fill="#f2c232" stroke="#b88a10" stroke-width="4"/><circle cx="90" cy="64" r="15" fill="#ffe27a" stroke="#b88a10" stroke-width="4"/></svg>';
    // "?" peeking through lid gap
    const q = C.h('div', { style: { position: 'absolute', left: LX - 40 + 'px', top: BT - 150 + 'px', width: '80px', textAlign: 'center', fontSize: '110px', fontWeight: 900, color: '#ffe27a', textShadow: '0 0 30px rgba(255,226,120,.9)', opacity: 0, zIndex: 3 } }, stage, '?');
    // gift tag
    const tagEl = C.h('div', { style: { position: 'absolute', left: LX - BW / 2 - 205 + 'px', top: BT + 40 + 'px', padding: '14px 22px 14px 34px', borderRadius: '12px 22px 22px 12px', background: '#fffaf0', boxShadow: '0 10px 24px rgba(0,0,0,.45)', zIndex: 6, opacity: 0, transformOrigin: '100% 50%', textAlign: 'center' } }, stage);
    C.h('div', { style: { position: 'absolute', left: '10px', top: '50%', width: '14px', height: '14px', marginTop: '-7px', borderRadius: '50%', background: '#0f2219' } }, tagEl);
    C.h('div', { style: { fontSize: '20px', fontWeight: 800, color: GR, whiteSpace: 'nowrap' } }, tagEl, p.tagLabel || 'Einsatz');
    const tagV = C.h('div', { style: { fontSize: '46px', fontWeight: 900, color: '#b3122a', whiteSpace: 'nowrap', letterSpacing: '-1px' } }, tagEl, '');
    const tagValue = p.stake || '5.000 €';
    const date = pillEl(stage, p.date || 'bis 31.12.', '#ffd34d', '#3a2a00', 34, { right: '34px', top: BT + 60 + 'px', boxShadow: '0 10px 26px rgba(255,211,77,.45)' });
    // paradox boxes (teaser) or stock card (reveal)
    const mkBox = (x, label, col) => {
      const b = C.h('div', { style: { position: 'absolute', left: x + 'px', top: '22px', width: '400px', height: '130px', borderRadius: '22px', background: '#fff', textAlign: 'center', paddingTop: '14px', boxSizing: 'border-box', zIndex: 7, opacity: 0, boxShadow: '0 12px 30px rgba(0,0,0,.35)', borderBottom: `8px solid ${col}` } }, stage);
      C.h('div', { style: { fontSize: '24px', fontWeight: 800, color: GR, whiteSpace: 'nowrap' } }, b, label);
      const v = C.h('div', { style: { fontSize: '64px', fontWeight: 900, color: col, letterSpacing: '-2px', whiteSpace: 'nowrap' } }, b, '');
      return { b, v };
    };
    let b1, b2, card, conf = [];
    if (!p.reveal) {
      b1 = mkBox(30, p.label1 || 'Umsatz', '#0d9f5a'); b2 = mkBox(W - 430, p.label2 || 'Aktie 2026', RD);
    } else {
      card = C.h('div', { class: 'ctr', style: { position: 'absolute', left: LX - 260 + 'px', top: BT - 40 + 'px', width: '520px', gap: '20px', padding: '22px 26px', borderRadius: '26px', background: '#fff', boxShadow: '0 0 60px rgba(255,226,120,.75), 0 20px 40px rgba(0,0,0,.4)', zIndex: 3, opacity: 0, boxSizing: 'border-box' } }, stage);
      C.chip(p.brand || 'ALNY', 92, card);
      const ct = C.h('div', {}, card);
      C.h('div', { style: { fontSize: '62px', fontWeight: 900, color: INK, letterSpacing: '-1.5px', lineHeight: 1 } }, ct, p.stock || 'Alnylam');
      C.h('div', { style: { fontSize: '26px', fontWeight: 800, color: GR, marginTop: '6px', whiteSpace: 'nowrap' } }, ct, p.stockSub || 'Ticker: ALNY · Biotech');
      const cols = ['#ffd34d', '#e23a4e', '#2fd17f', '#ffffff', '#4aa3ff'];
      conf = [...Array(40)].map((_, i) => ({ el: C.h('div', { style: { position: 'absolute', left: 0, top: 0, width: '12px', height: '20px', borderRadius: '3px', background: cols[i % 5], opacity: 0, zIndex: 8 } }, stage), vx: (C.rand(i + 21) - 0.5) * 700, vy: -380 - C.rand(i + 31) * 360, r: (C.rand(i + 41) - 0.5) * 900, d: C.rand(i + 51) * 0.25 }));
    }
    const v1 = p.value1 || '+52 %', v2 = p.value2 || '−55 %';
    const tagAt = p.tagAt ?? 0.4, shakeAt = p.shakeAt ?? 0.9, qAt = p.qAt ?? 1.3, c1 = p.count1At ?? 2.2, c2 = p.count2At ?? 3.3, dAt = p.dateAt ?? 4.2;
    const openAt = p.openAt ?? 1.2, cardAt = openAt + 0.25;
    ctx.cue('whoosh', tagAt - 0.1, 0.4); T.countSfx(ctx, tagValue, tagAt + 0.1, 0.6);
    if (!p.reveal) {
      ctx.cue('lock', shakeAt, 0.4); for (let i = 0; i < 5; i++) ctx.cue('tick', shakeAt + 0.05 + i * 0.1, 0.25);
      ctx.cue('shine', qAt, 0.5);
      ctx.cue('whoosh', c1 - 0.15, 0.35); T.countSfx(ctx, v1, c1, 0.9); ctx.cue('success', c1 + 0.9, 0.4);
      ctx.cue('whoosh', c2 - 0.15, 0.35); T.countSfx(ctx, v2, c2, 0.9); ctx.cue('downer', c2 + 0.9, 0.45);
      ctx.cue('pop', dAt, 0.45);
      F.cues(dAt + 0.7, dAt + 1.2);
    } else {
      ctx.cue('riser', openAt - 0.5, 0.4); ctx.cue('crack', openAt, 0.5); ctx.cue('whoosh', openAt + 0.05, 0.5);
      ctx.cue('shine', cardAt, 0.6); ctx.cue('success', cardAt + 0.5, 0.55); ctx.cue('pop', cardAt + 0.55, 0.4);
      ctx.cue('pop', dAt, 0.4);
      F.cues(cardAt + 1.4, cardAt + 2.0);
    }
    return (t) => {
      T.enter(F.card, t);
      flakes.forEach((f) => { const y = (f.ph + t * f.sp) % (SH + 20) - 10; f.el.style.transform = `translate(${f.x + Math.sin(t * 1.3 + f.ph) * f.sw}px, ${y}px)`; });
      popIn(tagEl, t, tagAt, -8 + Math.sin(t * 2.2) * 3);
      tagV.textContent = C.count(tagValue, C.k(t, tagAt + 0.1, 0.6, 'out'));
      if (!p.reveal) {
        const sh = t > shakeAt ? Math.sin(t * 38) * 5 * (0.4 + 0.6 * Math.abs(Math.sin(t * 1.7))) : 0;
        const hop = t > shakeAt ? Math.max(0, Math.sin(t * 6.5)) * 14 : 0;
        box.style.transform = `rotate(${sh * 0.5}deg)`;
        lid.style.transform = `translateY(${-hop}px) rotate(${sh * 0.7}deg)`;
        q.style.opacity = t > qAt ? (0.55 + 0.45 * Math.sin(t * 5)) * Math.min(1, hop / 8) : 0;
        q.style.transform = `translateY(${-hop * 2.5}px) scale(${0.8 + hop / 50})`;
        glow.style.opacity = t > qAt ? Math.min(1, hop / 10) : 0;
        [[b1, c1, v1], [b2, c2, v2]].forEach(([b, at, v]) => { const k = C.k(t, at - 0.15, 0.35, 'back'); b.b.style.opacity = C.k(t, at - 0.15, 0.1); b.b.style.transform = `translateY(${(1 - Math.min(1, Math.max(0, k))) * -30}px)`; b.v.textContent = C.count(v, C.k(t, at, 0.9, 'out')); });
        if (t > c2 + 0.9) b2.b.style.transform += ` rotate(${Math.sin(t * 9) * 1.5}deg)`;
      } else {
        const pre = t < openAt ? Math.sin(t * 40) * 6 * C.k(t, openAt - 0.6, 0.4) : 0;
        box.style.transform = `rotate(${pre * 0.4}deg)`;
        const ko = C.k(t, openAt, 0.7, 'out');
        lid.style.transform = `translate(${pre + ko * 330}px, ${-ko * 260 + ko * ko * 120}px) rotate(${ko * 65}deg)`;
        lid.style.opacity = 1 - C.k(t, openAt + 0.45, 0.25);
        rays.style.opacity = C.k(t, openAt, 0.3) * 0.95; rays.style.transform = `rotate(${t * 18}deg) scale(${0.6 + 0.4 * C.k(t, openAt, 0.5, 'out')})`;
        glow.style.opacity = C.k(t, openAt, 0.2);
        const kc = C.k(t, cardAt, 0.6, 'back');
        card.style.opacity = C.k(t, cardAt, 0.12);
        card.style.transform = `translateY(${-kc * 250 + Math.sin(t * 2.4) * 4}px) scale(${0.5 + 0.5 * Math.max(0, kc)})`;
        conf.forEach((c, i) => {
          const tt = t - cardAt - c.d; if (tt < 0) { c.el.style.opacity = 0; return; }
          const x = LX + c.vx * tt, y = BT - 20 + c.vy * tt + 620 * tt * tt;
          c.el.style.opacity = y > SH - 30 ? 0 : 1;
          c.el.style.transform = `translate(${Math.min(W - 20, Math.max(8, x))}px, ${Math.max(6, y)}px) rotate(${c.r * tt}deg)`;
        });
      }
      popIn(date, t, dAt, 4);
      F.extraShake = p.reveal && t > openAt && t < openAt + 0.25 ? Math.sin(t * 90) * 6 : 0;
      F.fin(t);
    };
  };

  // ------------------------------------------------------------ flagIcon ---
  // Small flat SVG flags (no emoji, so they render everywhere).
  const flagIcon = (code, w = 96, h = 64) => {
    const F = {
      EU: `<rect width="60" height="40" fill="#003399"/>${[...Array(12)].map((_, i) => { const a = i / 12 * Math.PI * 2; return `<circle cx="${30 + Math.cos(a) * 12}" cy="${20 + Math.sin(a) * 12}" r="1.9" fill="#ffcc00"/>`; }).join('')}`,
      UK: `<rect width="60" height="40" fill="#012169"/><path d="M0 0L60 40M60 0L0 40" stroke="#fff" stroke-width="8"/><path d="M0 0L60 40M60 0L0 40" stroke="#c8102e" stroke-width="3"/><path d="M30 0V40M0 20H60" stroke="#fff" stroke-width="12"/><path d="M30 0V40M0 20H60" stroke="#c8102e" stroke-width="7"/>`,
      JP: `<rect width="60" height="40" fill="#fff"/><circle cx="30" cy="20" r="11" fill="#bc002d"/>`,
      US: `<rect width="60" height="40" fill="#b22234"/>${[1, 3, 5, 7, 9, 11].map((i) => `<rect y="${i * 40 / 13}" width="60" height="${40 / 13}" fill="#fff"/>`).join('')}<rect width="26" height="21.5" fill="#3c3b6e"/>`,
      IN: `<rect width="60" height="13.4" fill="#ff9933"/><rect y="13.3" width="60" height="13.4" fill="#fff"/><rect y="26.6" width="60" height="13.4" fill="#138808"/><circle cx="30" cy="20" r="5" fill="none" stroke="#000080" stroke-width="1.2"/><circle cx="30" cy="20" r="1" fill="#000080"/>`,
      UA: `<rect width="60" height="20" fill="#0057b7"/><rect y="20" width="60" height="20" fill="#ffd700"/>`,
      TR: `<rect width="60" height="40" fill="#e30a17"/><circle cx="22.5" cy="20" r="10" fill="#fff"/><circle cx="25" cy="20" r="8" fill="#e30a17"/><polygon points="34.00,20.00 30.62,21.10 30.62,24.65 28.53,21.78 25.15,22.88 27.24,20.00 25.15,17.12 28.53,18.22 30.62,15.35 30.62,18.90" fill="#fff"/>`,
      LI: `<rect width="60" height="20" fill="#002b7f"/><rect y="20" width="60" height="20" fill="#ce1126"/><path d="M9 12 L8 6.5 L11 8.6 L13 5.5 L15 8.6 L18 6.5 L17 12 Z" fill="#ffd83d"/><rect x="8.5" y="12" width="9" height="2" fill="#ffd83d"/>`,
      SE: `<rect width="60" height="40" fill="#006aa7"/><rect x="18" width="8" height="40" fill="#fecc00"/><rect y="16" width="60" height="8" fill="#fecc00"/>`,
      CN: `<rect width="60" height="40" fill="#de2910"/><polygon points="10.00,4.00 11.41,8.06 15.71,8.15 12.28,10.74 13.53,14.85 10.00,12.40 6.47,14.85 7.72,10.74 4.29,8.15 8.59,8.06" fill="#ffde00"/><polygon points="20.00,2.20 20.42,3.42 21.71,3.44 20.68,4.22 21.06,5.46 20.00,4.72 18.94,5.46 19.32,4.22 18.29,3.44 19.58,3.42" fill="#ffde00"/><polygon points="23.00,6.20 23.42,7.42 24.71,7.44 23.68,8.22 24.06,9.46 23.00,8.72 21.94,9.46 22.32,8.22 21.29,7.44 22.58,7.42" fill="#ffde00"/><polygon points="23.00,11.20 23.42,12.42 24.71,12.44 23.68,13.22 24.06,14.46 23.00,13.72 21.94,14.46 22.32,13.22 21.29,12.44 22.58,12.42" fill="#ffde00"/><polygon points="20.00,15.20 20.42,16.42 21.71,16.44 20.68,17.22 21.06,18.46 20.00,17.72 18.94,18.46 19.32,17.22 18.29,16.44 19.58,16.42" fill="#ffde00"/>`,
      VN: `<rect width="60" height="40" fill="#da251d"/><polygon points="30.00,10.00 32.35,16.76 39.51,16.91 33.80,21.24 35.88,28.09 30.00,24.00 24.12,28.09 26.20,21.24 20.49,16.91 27.65,16.76" fill="#ffff00"/>`,
      BD: `<rect width="60" height="40" fill="#006a4e"/><circle cx="27" cy="20" r="10" fill="#f42a41"/>`,
      ID: `<rect width="60" height="20" fill="#ce1126"/><rect y="20" width="60" height="20" fill="#fff"/>`,
      DE: `<rect width="60" height="13.4" fill="#000"/><rect y="13.3" width="60" height="13.4" fill="#dd0000"/><rect y="26.6" width="60" height="13.4" fill="#ffce00"/>`,
    };
    return `<svg width="${w}" height="${h}" viewBox="0 0 60 40" style="border-radius:8px;box-shadow:0 4px 12px rgba(0,0,0,.35);display:block">${F[code] || F.EU}</svg>`;
  };

  // ---------------------------------------------------------- trStopwatch ---
  // "Week in 60 seconds" hook: a big stopwatch counts down with a draining
  // red ring; five day rows (MO–FR) slide in one by one with brand chip,
  // headline and a coloured value pill; a red news ticker runs at the bottom.
  S.trStopwatch = (st, p, ctx) => {
    const F = hookFrame(st, p, ctx, { tag: p.tag || 'KW 51', SH: 600, tagBg: RD, bg: 'radial-gradient(circle at 22% 40%, #2a1a1d, #16181d 60%)' });
    const { stage, SH, W } = F;
    const TK = 60, CX = 175, CY = 250, R0 = 132;
    // stopwatch
    const sw = C.h('div', { style: { position: 'absolute', left: CX - R0 - 14 + 'px', top: CY - R0 - 14 + 'px', width: (R0 + 14) * 2 + 'px', height: (R0 + 14) * 2 + 'px', zIndex: 2, opacity: 0 } }, stage);
    C.h('div', { style: { position: 'absolute', left: R0 + 14 - 22 + 'px', top: '-30px', width: '44px', height: '34px', borderRadius: '10px 10px 4px 4px', background: 'linear-gradient(180deg,#d7dbe0,#8d939b)' } }, sw);
    C.h('div', { style: { position: 'absolute', left: R0 + 14 - 9 + 'px', top: '-44px', width: '18px', height: '18px', borderRadius: '50%', background: RD } }, sw);
    C.h('div', { style: { position: 'absolute', inset: 0, borderRadius: '50%', background: 'linear-gradient(160deg,#eef1f4,#9aa0a8)', boxShadow: '0 18px 40px rgba(0,0,0,.55)' } }, sw);
    const ring = C.h('div', { style: { position: 'absolute', inset: '12px', borderRadius: '50%' } }, sw);
    const face = C.h('div', { style: { position: 'absolute', inset: '30px', borderRadius: '50%', background: '#111317', textAlign: 'center', boxSizing: 'border-box', paddingTop: R0 - 16 - 62 + 'px' } }, sw);
    const dig = C.h('div', { style: { fontSize: '92px', fontWeight: 900, color: '#fff', letterSpacing: '-3px', lineHeight: 1, fontVariantNumeric: 'tabular-nums' } }, face, '60');
    C.h('div', { style: { fontSize: '22px', fontWeight: 900, color: '#ff8a80', letterSpacing: '3px', marginTop: '4px' } }, face, 'SEKUNDEN');
    const below = pillEl(stage, p.watchPill || '5 Tage · 1 Video', '#ffffff', INK, 28, { left: CX - 125 + 'px', top: CY + R0 + 34 + 'px', width: '250px', textAlign: 'center', boxSizing: 'border-box' });
    // day rows
    const RX = 372, RW = W - RX - 22, RH = 80, RG = 12, RT = 22;
    const rows = (p.days || []).map((d, i) => {
      const col = d.tone === 'green' ? '#2fd17f' : d.tone === 'gold' ? '#f2c230' : d.tone === 'blue' ? '#4aa3ff' : '#ff5a4f';
      const el = C.h('div', { class: 'ctr', style: { position: 'absolute', left: RX + 'px', top: RT + i * (RH + RG) + 'px', width: RW + 'px', height: RH + 'px', borderRadius: '18px', background: '#23262d', borderLeft: `7px solid ${col}`, boxSizing: 'border-box', padding: '0 14px', gap: '12px', justifyContent: 'flex-start', opacity: 0, zIndex: 3 } }, stage);
      C.h('div', { style: { width: '54px', fontSize: '24px', fontWeight: 900, color: '#9aa0a8', letterSpacing: '1px' } }, el, d.day);
      if (d.flag) { const f = C.h('div', {}, el); f.innerHTML = flagIcon(d.flag, 54, 36); } else C.chip(d.brand, 50, el);
      C.h('div', { style: { fontSize: (p.rowSize || 26) + 'px', fontWeight: 900, color: '#fff', whiteSpace: 'nowrap', flex: 1, overflow: 'hidden', textOverflow: 'ellipsis' } }, el, d.name);
      const v = C.h('div', { style: { padding: '6px 14px', borderRadius: '12px', background: col, color: d.tone === 'gold' ? '#2b2100' : '#fff', fontSize: '26px', fontWeight: 900, whiteSpace: 'nowrap' } }, el, d.value);
      const at = d.at ?? 0.7 + i * 0.55;
      ctx.cue('whoosh', at - 0.06, 0.35); ctx.cue(i === (p.days.length - 1) ? 'impact' : 'tick', at + 0.18, 0.45);
      return { el, v, at, col };
    });
    const tk = C.h('div', { style: { position: 'absolute', left: 0, right: 0, bottom: 0, height: TK + 'px', background: RD, overflow: 'hidden', opacity: 0, zIndex: 4 } }, stage);
    const txt = (p.ticker || ['BREAKING']).map((x) => '+++ ' + x + ' ').join('');
    const run = C.h('div', { style: { position: 'absolute', left: 0, top: 0, height: TK + 'px', lineHeight: TK + 'px', whiteSpace: 'nowrap', fontSize: '28px', fontWeight: 900, color: '#fff', letterSpacing: '1px' } }, tk, txt + txt + txt);
    const swAt = 0.2, tkAt = 0.35, last = rows.length ? rows[rows.length - 1].at : 1;
    ctx.cue('whoosh', swAt, 0.45); ctx.cue('alert', tkAt, 0.35);
    for (let s = 1; s < 7; s++) ctx.cue('tick', swAt + s * 1.0, 0.18);
    ctx.cue('pop', swAt + 0.9, 0.4);
    F.cues(last + 0.7, last + 1.25);
    let runW = 0;
    return (t) => {
      T.enter(F.card, t);
      const ks = C.k(t, swAt, 0.4, 'back');
      sw.style.opacity = C.k(t, swAt, 0.1); sw.style.transform = `scale(${Math.max(0, ks)}) rotate(${Math.sin(t * 9) * (t > swAt + 0.4 ? 1.2 : 0)}deg)`;
      const el = Math.max(0, t - swAt - 0.3), left = Math.max(0, 60 - el);
      dig.textContent = String(Math.ceil(left));
      const frac = left / 60;
      ring.style.background = `conic-gradient(${RD} 0turn ${frac}turn, #2a2d34 ${frac}turn 1turn)`;
      popIn(below, t, swAt + 0.9, -2);
      rows.forEach((o) => {
        const k = C.k(t, o.at, 0.4, 'back');
        o.el.style.opacity = C.k(t, o.at, 0.1);
        o.el.style.transform = `translateX(${(1 - Math.min(1, Math.max(0, k))) * 120}px)`;
        o.el.style.boxShadow = t > o.at + 0.4 ? `0 0 ${12 + 8 * Math.sin(t * 4 + o.at * 3)}px ${o.col}55` : 'none';
        o.v.style.transform = `scale(${1 + 0.15 * Math.sin(Math.PI * C.k(t, o.at + 0.2, 0.3))})`;
      });
      tk.style.opacity = C.k(t, tkAt, 0.2);
      if (!runW) runW = run.scrollWidth / 3 || 1;
      run.style.transform = `translateX(${-((t * (p.tickerSpeed || 170)) % runW)}px)`;
      F.fin(t);
    };
  };

  // -------------------------------------------------------------- trSwing ---
  // Earnings swing: the current price line in the middle, a green band up to
  // +X % and a red band down to −X % grow out of it; a glowing ball swings
  // between both edges like a pendulum; a dashed ghost band shows the
  // "normal" move for comparison; a pill names the record.
  S.trSwing = (st, p, ctx) => {
    const F = hookFrame(st, p, ctx, { tag: p.tag || 'ZAHLEN', SH: p.stageH || 560, tagBg: INK, bg: 'radial-gradient(circle at 50% 50%, #20242c, #121418 70%)' });
    const { stage, SH, W } = F;
    const yC = SH / 2 + 10, AMP = p.amp ?? 190, BX = p.bandX ?? 330, BW = 250;
    const gAmp = AMP * (p.ghost ?? 0) / (p.move || 15);
    // grid
    for (let i = -3; i <= 3; i++) if (i) C.h('div', { style: { position: 'absolute', left: '20px', right: '20px', top: yC + i * AMP / 3 + 'px', height: '2px', background: 'rgba(255,255,255,.05)' } }, stage);
    const up = C.h('div', { style: { position: 'absolute', left: BX + 'px', width: BW + 'px', top: yC - AMP + 'px', height: AMP + 'px', borderRadius: '18px 18px 0 0', background: 'linear-gradient(0deg,rgba(47,209,127,.12),rgba(47,209,127,.45))', borderTop: '5px solid #2fd17f', boxSizing: 'border-box', transformOrigin: '50% 100%', zIndex: 1 } }, stage);
    const dn = C.h('div', { style: { position: 'absolute', left: BX + 'px', width: BW + 'px', top: yC + 'px', height: AMP + 'px', borderRadius: '0 0 18px 18px', background: 'linear-gradient(180deg,rgba(255,90,79,.12),rgba(255,90,79,.45))', borderBottom: '5px solid #ff5a4f', boxSizing: 'border-box', transformOrigin: '50% 0', zIndex: 1 } }, stage);
    const upL = pillEl(stage, p.upLabel || '+15 %', '#2fd17f', '#06331d', 34, { left: BX + BW + 18 + 'px', top: yC - AMP - 26 + 'px' });
    const dnL = pillEl(stage, p.downLabel || '−15 %', '#ff5a4f', '#fff', 34, { left: BX + BW + 18 + 'px', top: yC + AMP - 26 + 'px' });
    const line = C.h('div', { style: { position: 'absolute', left: '20px', right: '20px', top: yC - 2 + 'px', height: '4px', background: '#fff', boxShadow: '0 0 14px rgba(255,255,255,.6)', transformOrigin: '0 50%', zIndex: 2 } }, stage);
    const nowL = pillEl(stage, p.nowLabel || 'JETZT', '#ffffff', INK, 28, { left: '28px', top: yC - 58 + 'px' });
    // brand chip + date at left
    const chip = C.chip(p.brand || 'ORCL', 110, stage); Object.assign(chip.style, { position: 'absolute', left: '60px', top: yC + 40 + 'px', opacity: 0, zIndex: 3 });
    const when = C.h('div', { style: { position: 'absolute', left: '26px', top: yC + 162 + 'px', width: '180px', textAlign: 'center', fontSize: '24px', fontWeight: 900, color: '#c9ccd2', opacity: 0, zIndex: 3, lineHeight: 1.15 } }, stage, p.when || '');
    // ghost band (normal move)
    let ghost, ghostL;
    if (gAmp) {
      ghost = C.h('div', { style: { position: 'absolute', left: W - 170 + 'px', width: '120px', top: yC - gAmp + 'px', height: gAmp * 2 + 'px', borderRadius: '14px', border: '4px dashed rgba(255,255,255,.4)', boxSizing: 'border-box', opacity: 0, zIndex: 1 } }, stage);
      ghostL = C.h('div', { style: { position: 'absolute', left: W - 200 + 'px', width: '180px', top: yC + gAmp + 12 + 'px', textAlign: 'center', fontSize: '22px', fontWeight: 900, color: '#c9ccd2', opacity: 0, lineHeight: 1.15 } }, stage, p.ghostLabel || 'sonst');
    }
    // pendulum ball + trail
    const trail = [...Array(7)].map((_, i) => C.h('div', { style: { position: 'absolute', left: BX + BW / 2 - 20 + 'px', top: 0, width: '40px', height: '40px', borderRadius: '50%', background: '#fff', opacity: 0, zIndex: 3 } }, stage));
    const ball = C.h('div', { style: { position: 'absolute', left: BX + BW / 2 - 26 + 'px', top: 0, width: '52px', height: '52px', borderRadius: '50%', background: 'radial-gradient(circle at 35% 35%,#fff,#ffd34d 60%,#e8a400)', boxShadow: '0 0 30px rgba(255,211,77,.9)', opacity: 0, zIndex: 4 } }, stage);
    const rec = p.record ? pillEl(stage, p.record, '#ffd34d', '#2b2100', 30, { left: '24px', top: '22px', boxShadow: '0 10px 26px rgba(255,211,77,.45)' }) : null;
    const lineAt = 0.2, bandAt = p.bandAt ?? 0.7, ballAt = bandAt + 0.6, ghostAt = p.ghostAt ?? 2.6, recAt = p.recordAt ?? 3.3;
    ctx.cue('whoosh', lineAt, 0.4); ctx.cue('pop', lineAt + 0.35, 0.4);
    ctx.cue('riser', bandAt - 0.1, 0.35); ctx.cue('success', bandAt + 0.45, 0.35); ctx.cue('downer', bandAt + 0.6, 0.35);
    for (let s = 0; s < 6; s++) ctx.cue('whoosh', ballAt + 0.35 + s * (Math.PI / (p.speed || 2.6)), 0.18);
    if (gAmp) ctx.cue('blip', ghostAt, 0.45);
    if (rec) ctx.cue('alert', recAt, 0.45);
    F.cues(recAt + 0.7, recAt + 1.25);
    return (t) => {
      T.enter(F.card, t);
      line.style.transform = `scaleX(${C.k(t, lineAt, 0.4, 'out')})`;
      popIn(nowL, t, lineAt + 0.35, -2); popIn(chip, t, lineAt + 0.3);
      chip.style.transform += ` translateY(${Math.sin(t * 2.6) * 3}px)`;
      when.style.opacity = C.k(t, lineAt + 0.6, 0.2);
      const kb = C.k(t, bandAt, 0.55, 'back');
      up.style.transform = `scaleY(${Math.max(0.001, kb)})`; dn.style.transform = `scaleY(${Math.max(0.001, C.k(t, bandAt + 0.15, 0.55, 'back'))})`;
      popIn(upL, t, bandAt + 0.45, -3); popIn(dnL, t, bandAt + 0.6, 3);
      const sp = p.speed || 2.6, ph = (t - ballAt) * sp, a = t > ballAt ? Math.sin(ph) * Math.min(1, (t - ballAt) * 1.5) : 0;
      ball.style.opacity = C.k(t, ballAt, 0.15);
      ball.style.transform = `translateY(${yC - 26 - a * (AMP - 30)}px)`;
      trail.forEach((tr, i) => { const tt = t - (i + 1) * 0.035, ph2 = (tt - ballAt) * sp, a2 = tt > ballAt ? Math.sin(ph2) * Math.min(1, (tt - ballAt) * 1.5) : 0; tr.style.opacity = t > ballAt ? 0.22 * (1 - i / 7) : 0; tr.style.transform = `translateY(${yC - 20 - a2 * (AMP - 30)}px) scale(${1 - i * 0.08})`; tr.style.background = a2 >= 0 ? '#2fd17f' : '#ff5a4f'; });
      if (ghost) { ghost.style.opacity = C.k(t, ghostAt, 0.2); ghostL.style.opacity = C.k(t, ghostAt + 0.1, 0.2); }
      if (rec) { popIn(rec, t, recAt, -3); if (t > recAt + 0.3) rec.style.transform += ` scale(${1 + 0.04 * Math.sin(t * 6)})`; }
      F.fin(t);
    };
  };

  // -------------------------------------------------------------- trBanks ---
  // Central-bank board: 2x2 tiles with a flat flag, bank name, decision day,
  // "old → new" rate (the new value flips in with an up arrow) and a
  // probability bar that fills; a done tile gets a green check instead.
  S.trBanks = (st, p, ctx) => {
    const F = hookFrame(st, p, ctx, { tag: p.tag || 'ZINS-WOCHE', SH: p.stageH || 560, tagBg: RD, bg: 'radial-gradient(circle at 50% 30%, #23262f, #14161b 70%)' });
    const { stage, SH, W } = F;
    const gap = 18, TW = (W - 40 - gap) / 2, TH = (SH - 40 - gap) / 2;
    const tiles = (p.banks || []).map((b, i) => {
      const x = 20 + (i % 2) * (TW + gap), y = 20 + Math.floor(i / 2) * (TH + gap);
      const col = b.done ? '#8b9099' : '#ff5a4f';
      const el = C.h('div', { style: { position: 'absolute', left: x + 'px', top: y + 'px', width: TW + 'px', height: TH + 'px', borderRadius: '22px', background: b.done ? '#1d2026' : '#262a32', border: `3px solid ${b.done ? '#30343c' : 'rgba(255,90,79,.45)'}`, boxSizing: 'border-box', padding: '18px 20px', opacity: 0, transformOrigin: '50% 50%' } }, stage);
      const top = C.h('div', { class: 'ctr', style: { justifyContent: 'flex-start', gap: '14px' } }, el);
      const f = C.h('div', {}, top); f.innerHTML = flagIcon(b.flag, 66, 44);
      const nm = C.h('div', { style: { flex: 1 } }, top);
      C.h('div', { style: { fontSize: '32px', fontWeight: 900, color: '#fff', whiteSpace: 'nowrap', lineHeight: 1 } }, nm, b.name);
      C.h('div', { style: { fontSize: '21px', fontWeight: 800, color: '#9aa0a8', whiteSpace: 'nowrap', marginTop: '4px' } }, nm, b.day);
      const rate = C.h('div', { class: 'ctr', style: { justifyContent: 'flex-start', gap: '12px', marginTop: '18px' } }, el);
      C.h('div', { style: { fontSize: '34px', fontWeight: 900, color: '#8b9099', whiteSpace: 'nowrap' } }, rate, b.from);
      const arr = C.h('div', { style: { fontSize: '34px', fontWeight: 900, color: b.done ? '#2fd17f' : '#ff5a4f' } }, rate, '→');
      const nv = C.h('div', { style: { fontSize: '50px', fontWeight: 900, color: b.done ? '#fff' : '#ff5a4f', whiteSpace: 'nowrap', letterSpacing: '-1px', opacity: 0 } }, rate, b.to);
      const barW = TW - 44;
      const bar = C.h('div', { style: { position: 'relative', marginTop: '16px', height: '16px', width: barW + 'px', borderRadius: '8px', background: 'rgba(255,255,255,.1)', overflow: 'hidden' } }, el);
      const fill = C.h('div', { style: { position: 'absolute', left: 0, top: 0, bottom: 0, width: '0px', borderRadius: '8px', background: b.done ? '#2fd17f' : 'linear-gradient(90deg,#ff8a80,#ff5a4f)' } }, bar);
      const pl = C.h('div', { style: { fontSize: '21px', fontWeight: 800, color: b.done ? '#2fd17f' : '#ffb0a8', marginTop: '8px', whiteSpace: 'nowrap', opacity: 0 } }, el, b.note || '');
      const at = b.at ?? 0.4 + i * 0.6;
      ctx.cue('whoosh', at - 0.06, 0.35); ctx.cue(b.done ? 'ding' : 'impact', at + 0.45, 0.45);
      return { el, nv, fill, pl, at, b, barW, arr };
    });
    const last = tiles.length ? tiles[tiles.length - 1].at : 1;
    F.cues(last + 1.0, last + 1.55);
    return (t) => {
      T.enter(F.card, t);
      tiles.forEach((o) => {
        const k = C.k(t, o.at, 0.4, 'back');
        o.el.style.opacity = C.k(t, o.at, 0.1);
        o.el.style.transform = `scale(${0.85 + 0.15 * Math.max(0, Math.min(1.1, k))})`;
        const kn = C.k(t, o.at + 0.4, 0.3, 'back');
        o.nv.style.opacity = C.k(t, o.at + 0.4, 0.1);
        o.nv.style.transform = `translateY(${(1 - Math.min(1, Math.max(0, kn))) * 30}px) scale(${Math.max(0, kn)})`;
        o.arr.style.transform = `translateX(${Math.sin(t * 6) * 3}px)`;
        o.fill.style.width = o.barW * (o.b.prob ?? 1) * C.k(t, o.at + 0.5, 0.7, 'out') + 'px';
        o.pl.style.opacity = C.k(t, o.at + 0.7, 0.2);
        if (!o.b.done && t > o.at + 0.8) o.el.style.boxShadow = `0 0 ${14 + 10 * Math.sin(t * 4 + o.at * 2)}px rgba(255,90,79,.35)`;
      });
      F.fin(t);
    };
  };

  // ------------------------------------------------------------- trExpiry ---
  // Expiry day ("Hexensabbat"): a tear-off calendar page (red header, big
  // day) pops in; four contract tiles (futures, options …) get crossed out
  // one after another with a "VERFALLEN" mark; an orange volatility zigzag
  // draws along the bottom with a pulsing "Volatilität" pill.
  S.trExpiry = (st, p, ctx) => {
    const F = hookFrame(st, p, ctx, { tag: p.tag || 'FREITAG', SH: p.stageH || 560, tagBg: '#6b2fd1', dot: '#ffd34d', pulse: '255,211,77', bg: 'radial-gradient(circle at 25% 35%, #2b1d40, #16181d 65%)' });
    const { stage, SH, W } = F;
    const cal = C.h('div', { style: { position: 'absolute', left: '40px', top: '36px', width: '250px', height: '270px', borderRadius: '24px', background: '#fff', overflow: 'hidden', boxShadow: '0 18px 40px rgba(0,0,0,.5)', textAlign: 'center', opacity: 0, zIndex: 2 } }, stage);
    C.h('div', { style: { height: '70px', lineHeight: '70px', background: RD, color: '#fff', fontSize: '30px', fontWeight: 900, letterSpacing: '3px' } }, cal, p.weekday || 'FREITAG');
    C.h('div', { style: { fontSize: '150px', fontWeight: 900, color: INK, lineHeight: '150px', letterSpacing: '-6px', marginTop: '8px' } }, cal, p.dayNum || '18');
    C.h('div', { style: { fontSize: '28px', fontWeight: 900, color: GR, letterSpacing: '2px' } }, cal, p.month || 'DEZEMBER');
    for (let i = 0; i < 2; i++) C.h('div', { style: { position: 'absolute', top: '-8px', left: 60 + i * 110 + 'px', width: '20px', height: '30px', borderRadius: '10px', background: '#9aa0a8' } }, cal);
    const items = p.items || ['Index-Futures', 'Index-Optionen', 'Aktien-Optionen', 'Aktien-Futures'];
    const TX = 330, TW = W - TX - 30, TH = 58, TG = 14;
    const tiles = items.map((it, i) => {
      const el = C.h('div', { class: 'ctr', style: { position: 'absolute', left: TX + 'px', top: 36 + i * (TH + TG) + 'px', width: TW + 'px', height: TH + 'px', borderRadius: '16px', background: '#2a2d36', boxSizing: 'border-box', padding: '0 18px', justifyContent: 'space-between', opacity: 0, zIndex: 2, overflow: 'hidden' } }, stage);
      const nm = C.h('div', { style: { fontSize: '30px', fontWeight: 900, color: '#fff', whiteSpace: 'nowrap' } }, el, it);
      const mk = C.h('div', { style: { padding: '4px 12px', borderRadius: '10px', border: '3px solid #ffd34d', color: '#ffd34d', fontSize: '20px', fontWeight: 900, letterSpacing: '1px', opacity: 0, transform: 'rotate(-6deg)' } }, el, 'VERFALLEN');
      const strike = C.h('div', { style: { position: 'absolute', left: '14px', top: '50%', height: '4px', width: '0px', background: '#ffd34d', borderRadius: '2px' } }, el);
      const at = (p.itemsAt ?? 0.9) + i * 0.45;
      ctx.cue('whoosh', at - 0.05, 0.3); ctx.cue('stamp', at + 0.4, 0.4);
      return { el, nm, mk, strike, at, w: nm.offsetWidth };
    });
    // volatility zigzag
    const ZY = 36 + 270 + 50, ZH = SH - ZY - 30;
    const svg = C.s('svg', { width: W, height: SH, viewBox: `0 0 ${W} ${SH}`, style: 'position:absolute;left:0;top:0;z-index:1' }, stage);
    const N = 34, pts = [...Array(N + 1)].map((_, i) => { const x = 30 + i * (W - 60) / N, amp = (0.25 + 0.75 * Math.sin(Math.PI * i / N)) * ZH / 2; return [x, ZY + ZH / 2 + (i % 2 ? -1 : 1) * amp * (0.5 + 0.5 * C.rand(i + 3))]; });
    const path = C.s('path', { d: 'M' + pts.map((q) => q.join(' ')).join(' L'), fill: 'none', stroke: '#ff9f1c', 'stroke-width': 6, 'stroke-linejoin': 'round', style: 'filter:drop-shadow(0 0 10px rgba(255,159,28,.8))' }, svg);
    const len = pts.reduce((a, q, i) => i ? a + Math.hypot(q[0] - pts[i - 1][0], q[1] - pts[i - 1][1]) : 0, 0);
    path.setAttribute('stroke-dasharray', len); path.setAttribute('stroke-dashoffset', len);
    const vol = pillEl(stage, p.volLabel || 'Volatilität ↑', '#ff9f1c', '#2b1600', 34, { right: '30px', top: ZY - 26 + 'px', boxShadow: '0 10px 26px rgba(255,159,28,.5)' });
    const calAt = 0.25, zAt = p.zigAt ?? 2.6, vAt = zAt + 1.0;
    ctx.cue('whoosh', calAt, 0.45); ctx.cue('pop', calAt + 0.3, 0.45);
    ctx.cue('riser', zAt, 0.35); for (let i = 0; i < 6; i++) ctx.cue('tick', zAt + i * 0.15, 0.22); ctx.cue('alert', vAt, 0.45);
    F.cues(vAt + 0.6, vAt + 1.15);
    return (t) => {
      T.enter(F.card, t);
      const kc = C.k(t, calAt, 0.45, 'back');
      cal.style.opacity = C.k(t, calAt, 0.1); cal.style.transform = `translateY(${(1 - Math.min(1, Math.max(0, kc))) * -60}px) rotate(${-4 + Math.sin(t * 2) * 1.5}deg)`;
      tiles.forEach((o) => {
        const k = C.k(t, o.at, 0.35, 'back');
        o.el.style.opacity = C.k(t, o.at, 0.1); o.el.style.transform = `translateX(${(1 - Math.min(1, Math.max(0, k))) * 80}px)`;
        const ks = C.k(t, o.at + 0.3, 0.2);
        o.strike.style.width = (o.nm.offsetWidth + 8) * ks + 'px';
        o.nm.style.color = ks > 0.5 ? '#8b9099' : '#fff';
        const km = C.k(t, o.at + 0.4, 0.25, 'back'); o.mk.style.opacity = C.k(t, o.at + 0.4, 0.08); o.mk.style.transform = `rotate(-6deg) scale(${Math.max(0, km) * (1 + 0.5 * (1 - Math.min(1, km)))})`;
      });
      path.setAttribute('stroke-dashoffset', len * (1 - C.k(t, zAt, 1.0, 'inOut')));
      popIn(vol, t, vAt, 3); if (t > vAt + 0.3) vol.style.transform += ` scale(${1 + 0.05 * Math.sin(t * 7)})`;
      F.fin(t);
    };
  };

  // ------------------------------------------------------------ trGoldBar ---
  // Gold crash hook: two price boxes (record vs. now, now counts down and
  // turns red), a shiny gold bar shakes, a crack draws through it and the two
  // halves break apart with gold dust; a red "−30 %" badge and a green
  // counter-pill (e.g. central-bank buying) pop in.
  S.trGoldBar = (st, p, ctx) => {
    const F = hookFrame(st, p, ctx, { tag: p.tag || 'GOLD', SH: 600, tagBg: '#b8860b', dot: '#ffe27a', pulse: '255,226,122', bg: 'radial-gradient(circle at 50% 62%, #3d3214, #17150f 62%, #0f0e0b)' });
    const { stage, SH, W } = F;
    const mkBox = (x, label) => {
      const b = C.h('div', { style: { position: 'absolute', left: x + 'px', top: '22px', width: '400px', height: '130px', borderRadius: '22px', background: '#fff', textAlign: 'center', paddingTop: '14px', boxSizing: 'border-box', zIndex: 5, opacity: 0, boxShadow: '0 12px 30px rgba(0,0,0,.4)' } }, stage);
      C.h('div', { style: { fontSize: '24px', fontWeight: 800, color: GR, whiteSpace: 'nowrap' } }, b, label);
      const v = C.h('div', { style: { fontSize: '62px', fontWeight: 900, color: INK, letterSpacing: '-2px', whiteSpace: 'nowrap', fontVariantNumeric: 'tabular-nums' } }, b, '');
      return { b, v };
    };
    const hi = p.high ?? 5318, now = p.now ?? 3720, fmt = (v) => Math.round(v).toLocaleString('de-DE') + ' $';
    const b1 = mkBox(30, p.label1 || 'Rekord · 29. Januar'), b2 = mkBox(W - 430, p.label2 || 'Heute');
    const BW = 440, BH = 170, BX = W / 2 - BW / 2, BY = 255;
    const mkHalf = (poly) => {
      const h = C.h('div', { style: { position: 'absolute', left: BX + 'px', top: BY + 'px', width: BW + 'px', height: BH + 'px', clipPath: `polygon(${poly})`, zIndex: 3, transformOrigin: '50% 100%' } }, stage);
      const bar = C.h('div', { style: { position: 'absolute', inset: 0, clipPath: 'polygon(12% 0, 88% 0, 100% 100%, 0 100%)', background: 'linear-gradient(180deg,#fff3b0 0%,#f2c232 28%,#d4a017 60%,#9c7410 100%)' } }, h);
      C.h('div', { style: { position: 'absolute', left: '22%', right: '22%', top: '16%', height: '22%', borderRadius: '6px', background: 'rgba(255,255,255,.25)' } }, bar);
      C.h('div', { style: { position: 'absolute', left: 0, right: 0, top: '52%', textAlign: 'center', fontSize: '30px', fontWeight: 900, color: '#7a5a08', letterSpacing: '3px' } }, bar, p.barText || 'FINE GOLD 999.9');
      const sh = C.h('div', { style: { position: 'absolute', top: 0, bottom: 0, width: '90px', left: '-120px', background: 'linear-gradient(90deg,rgba(255,255,255,0),rgba(255,255,255,.75),rgba(255,255,255,0))', transform: 'skewX(-20deg)' } }, bar);
      return { h, sh };
    };
    const L = mkHalf('0 0, 52% 0, 46% 30%, 55% 55%, 47% 80%, 52% 100%, 0 100%');
    const Rh = mkHalf('52% 0, 100% 0, 100% 100%, 52% 100%, 47% 80%, 55% 55%, 46% 30%');
    const shadow = C.h('div', { style: { position: 'absolute', left: BX - 20 + 'px', top: BY + BH + 4 + 'px', width: BW + 40 + 'px', height: '30px', borderRadius: '50%', background: 'radial-gradient(ellipse, rgba(0,0,0,.6), rgba(0,0,0,0) 70%)', zIndex: 1 } }, stage);
    const svg = C.s('svg', { width: BW, height: BH, viewBox: `0 0 ${BW} ${BH}`, style: `position:absolute;left:${BX}px;top:${BY}px;z-index:4;overflow:visible` }, stage);
    const cp = [[0.52, 0], [0.46, 0.3], [0.55, 0.55], [0.47, 0.8], [0.52, 1]].map(([x, y]) => [x * BW, y * BH]);
    const crack = C.s('polyline', { points: cp.map((q) => q.join(',')).join(' '), fill: 'none', stroke: '#2b1d00', 'stroke-width': 6, 'stroke-linejoin': 'round' }, svg);
    const clen = cp.reduce((a, q, i) => i ? a + Math.hypot(q[0] - cp[i - 1][0], q[1] - cp[i - 1][1]) : 0, 0);
    crack.setAttribute('stroke-dasharray', clen); crack.setAttribute('stroke-dashoffset', clen);
    const dust = [...Array(26)].map((_, i) => ({ el: C.h('div', { style: { position: 'absolute', left: W / 2 + 'px', top: BY + BH / 2 + 'px', width: 6 + C.rand(i + 2) * 10 + 'px', height: 6 + C.rand(i + 2) * 10 + 'px', borderRadius: '2px', background: i % 3 ? '#f2c232' : '#fff3b0', opacity: 0, zIndex: 5 } }, stage), vx: (C.rand(i + 5) - 0.5) * 520, vy: -160 - C.rand(i + 9) * 260 }));
    const badge = pillEl(stage, p.badge || '−30 %', RD, '#fff', 54, { left: W / 2 - 80 + 'px', top: BY - 74 + 'px', boxShadow: '0 10px 30px rgba(229,57,47,.55)', zIndex: 6 });
    const green = p.green ? pillEl(stage, p.green, '#2fd17f', '#06331d', 32, { left: '30px', bottom: '26px', boxShadow: '0 0 26px rgba(47,209,127,.55)' }) : null;
    const extra = p.extra ? pillEl(stage, p.extra, '#ffd34d', '#2b2100', 32, { right: '30px', bottom: '26px', boxShadow: '0 0 26px rgba(255,211,77,.5)' }) : null;
    const boxAt = 0.3, dropAt = p.dropAt ?? 0.9, shakeAt = 1.3, crackAt = p.crackAt ?? 2.0, splitAt = crackAt + 0.45, gAt = p.greenAt ?? 3.5, eAt = gAt + 0.6;
    ctx.cue('whoosh', boxAt, 0.4); ctx.cue('pop', boxAt + 0.1, 0.4);
    ctx.cue('downer', dropAt, 0.5); for (let s = 0; s < 1.0; s += 0.12) ctx.cue('tick', dropAt + s, 0.25);
    ctx.cue('lock', shakeAt, 0.35); ctx.cue('crack', crackAt, 0.75); ctx.cue('impact', splitAt, 0.6); ctx.cue('stamp', splitAt + 0.15, 0.45);
    if (green) ctx.cue('success', gAt, 0.45); if (extra) ctx.cue('alert', eAt, 0.4);
    F.cues((extra ? eAt : gAt) + 0.7, (extra ? eAt : gAt) + 1.25);
    return (t) => {
      T.enter(F.card, t);
      [[b1, boxAt], [b2, boxAt + 0.2]].forEach(([b, at]) => { const k = C.k(t, at, 0.35, 'back'); b.b.style.opacity = C.k(t, at, 0.1); b.b.style.transform = `translateY(${(1 - Math.min(1, Math.max(0, k))) * -30}px)`; });
      b1.v.textContent = fmt(hi);
      const kd = C.k(t, dropAt, 1.0, 'out'); b2.v.textContent = fmt(hi + (now - hi) * kd); b2.v.style.color = kd > 0.05 ? RD : INK;
      const sh = t > shakeAt && t < splitAt ? Math.sin(t * 60) * 5 * C.k(t, shakeAt, 0.5) : 0;
      const ks = C.k(t, splitAt, 0.5, 'out'), fall = C.k(t, splitAt, 0.6, 'back');
      L.h.style.transform = `translate(${sh - ks * 40}px, ${fall * 22}px) rotate(${-ks * 9}deg)`;
      Rh.h.style.transform = `translate(${sh + ks * 40}px, ${fall * 22}px) rotate(${ks * 9}deg)`;
      [L, Rh].forEach((o) => { const x = ((t * 0.9) % 2.2) * (BW + 240) - 120; o.sh.style.left = x + 'px'; });
      crack.setAttribute('stroke-dashoffset', clen * (1 - C.k(t, crackAt, 0.35, 'out')));
      svg.style.opacity = t > splitAt + 0.1 ? 0 : 1;
      dust.forEach((d) => { const tt = t - splitAt; if (tt < 0) { d.el.style.opacity = 0; return; } const y = d.vy * tt + 700 * tt * tt; d.el.style.opacity = Math.max(0, 1 - tt * 0.9); d.el.style.transform = `translate(${d.vx * tt}px, ${Math.min(y, BH / 2 + 30)}px)`; });
      popIn(badge, t, splitAt + 0.15, -4); if (t > splitAt + 0.5) badge.style.transform += ` scale(${1 + 0.05 * Math.sin(t * 7)})`;
      if (green) popIn(green, t, gAt, -2); if (extra) popIn(extra, t, eAt, 2);
      F.extraShake = t > splitAt && t < splitAt + 0.25 ? Math.sin(t * 90) * 7 : 0;
      F.fin(t);
    };
  };

  // --------------------------------------------------------------- trFeed ---
  // Social-to-AI hook: a phone with an endlessly scrolling feed; an "AI"
  // bubble pops over the screen; three stat panels on the right (users,
  // AI spend with a flickering burn bar, free cash flow in red); a green
  // stock pill pops on the phone.
  S.trFeed = (st, p, ctx) => {
    const F = hookFrame(st, p, ctx, { tag: p.tag || 'META', SH: 600, tagBg: '#0a7cff', bg: 'radial-gradient(circle at 25% 45%, #14264a, #121620 65%)' });
    const { stage, SH, W } = F;
    const PX = 34, PY = 30, PW = 260, PH = SH - 60;
    const phone = C.h('div', { style: { position: 'absolute', left: PX + 'px', top: PY + 'px', width: PW + 'px', height: PH + 'px', borderRadius: '40px', background: '#0b0d12', border: '6px solid #3a3f4a', boxSizing: 'border-box', overflow: 'hidden', zIndex: 2, opacity: 0 } }, stage);
    const scr = C.h('div', { style: { position: 'absolute', inset: '10px', borderRadius: '30px', overflow: 'hidden', background: '#f2f4f7' } }, phone);
    const feed = C.h('div', { style: { position: 'absolute', left: '10px', right: '10px', top: 0 } }, scr);
    const cols = ['#0a7cff', '#e1306c', '#25d366', '#f2994a', '#8e44ad', '#16a085'];
    const postH = 196, NP = 8;
    for (let k = 0; k < NP * 2; k++) {
      const i = k % NP, po = C.h('div', { style: { position: 'absolute', left: 0, right: 0, top: k * postH + 'px', height: postH - 12 + 'px', borderRadius: '16px', background: '#fff', padding: '10px', boxSizing: 'border-box', boxShadow: '0 2px 6px rgba(0,0,0,.08)' } }, feed);
      const hd = C.h('div', { class: 'ctr', style: { justifyContent: 'flex-start', gap: '8px' } }, po);
      C.h('div', { style: { width: '28px', height: '28px', borderRadius: '50%', background: cols[i % 6] } }, hd);
      C.h('div', { style: { width: 60 + (i * 23) % 60 + 'px', height: '10px', borderRadius: '5px', background: '#d5d9df' } }, hd);
      C.h('div', { style: { marginTop: '10px', height: '106px', borderRadius: '10px', background: `linear-gradient(135deg, ${cols[(i + 2) % 6]}, ${cols[(i + 4) % 6]})`, opacity: 0.85 } }, po);
      C.h('div', { style: { marginTop: '8px', width: 90 + (i * 31) % 70 + 'px', height: '10px', borderRadius: '5px', background: '#e3e6ea' } }, po);
    }
    const ai = C.h('div', { class: 'ctr', style: { position: 'absolute', left: PX + 18 + 'px', top: PY + PH / 2 - 60 + 'px', width: PW - 36 + 'px', gap: '10px', padding: '16px 14px', borderRadius: '22px', background: 'linear-gradient(135deg,#0a7cff,#8e44ad,#e1306c)', color: '#fff', fontSize: '28px', fontWeight: 900, boxShadow: '0 0 40px rgba(142,68,173,.8)', zIndex: 4, opacity: 0, boxSizing: 'border-box', justifyContent: 'center' } }, stage, p.aiText || '✦ Meta AI');
    const stock = pillEl(stage, p.stock || '+10 % in 1 Woche', '#2fd17f', '#06331d', 30, { left: PX + 20 + 'px', top: PY + PH - 80 + 'px', boxShadow: '0 0 26px rgba(47,209,127,.6)', zIndex: 5 });
    const RX = PX + PW + 26, RW = W - RX - 22, RH = 160, RG = 20;
    const panels = (p.panels || []).map((q, i) => {
      const col = q.tone === 'red' ? RD : q.tone === 'orange' ? '#e8830c' : '#0a7cff';
      const el = C.h('div', { style: { position: 'absolute', left: RX + 'px', top: 30 + i * (RH + RG) + 'px', width: RW + 'px', height: RH + 'px', borderRadius: '22px', background: '#fff', padding: '16px 22px', boxSizing: 'border-box', opacity: 0, zIndex: 3, borderLeft: `10px solid ${col}`, overflow: 'hidden' } }, stage);
      C.h('div', { style: { fontSize: '24px', fontWeight: 800, color: GR, whiteSpace: 'nowrap' } }, el, q.label);
      const v = C.h('div', { style: { fontSize: (q.size || 60) + 'px', fontWeight: 900, color: col, letterSpacing: '-2px', whiteSpace: 'nowrap', fontVariantNumeric: 'tabular-nums' } }, el, '');
      let bar = null;
      if (q.burn) { const bb = C.h('div', { style: { position: 'relative', height: '14px', borderRadius: '7px', background: '#f1e2d2', overflow: 'hidden', marginTop: '6px' } }, el); bar = C.h('div', { style: { position: 'absolute', left: 0, top: 0, bottom: 0, width: '0%', borderRadius: '7px', background: 'linear-gradient(90deg,#ffd34d,#e8830c,#e5392f)' } }, bb); }
      const at = q.at ?? 1.0 + i * 0.9;
      ctx.cue('whoosh', at - 0.08, 0.35); T.countSfx(ctx, q.value, at + 0.05, 0.8);
      if (q.tone === 'red') ctx.cue('downer', at + 0.85, 0.45); else if (q.burn) ctx.cue('riser', at + 0.2, 0.3);
      return { el, v, at, q, bar };
    });
    const phAt = 0.2, aiAt = p.aiAt ?? 1.6, sAt = p.stockAt ?? 3.9;
    ctx.cue('whoosh', phAt, 0.45); ctx.cue('shine', aiAt, 0.5); ctx.cue('pop', aiAt + 0.05, 0.45); ctx.cue('success', sAt, 0.5);
    F.cues(sAt + 0.7, sAt + 1.25);
    return (t) => {
      T.enter(F.card, t);
      const kp = C.k(t, phAt, 0.45, 'back');
      phone.style.opacity = C.k(t, phAt, 0.1); phone.style.transform = `translateY(${(1 - Math.min(1, Math.max(0, kp))) * 80}px)`;
      const sp = t < aiAt ? 260 : 260 + 380 * C.k(t, aiAt, 1.0);
      feed.style.transform = `translateY(${-((t * sp) % (postH * NP))}px)`;
      popIn(ai, t, aiAt, 0); if (t > aiAt + 0.3) ai.style.transform += ` scale(${1 + 0.04 * Math.sin(t * 5)})`;
      ai.style.boxShadow = `0 0 ${30 + 16 * Math.sin(t * 4)}px rgba(142,68,173,.85)`;
      panels.forEach((o) => {
        const k = C.k(t, o.at, 0.4, 'back');
        o.el.style.opacity = C.k(t, o.at, 0.1); o.el.style.transform = `translateX(${(1 - Math.min(1, Math.max(0, k))) * 80}px)`;
        o.v.textContent = C.count(o.q.value, C.k(t, o.at + 0.05, 0.8, 'out'));
        if (o.bar) { o.bar.style.width = 100 * C.k(t, o.at + 0.2, 1.0, 'out') + '%'; o.bar.style.filter = `brightness(${1 + 0.25 * Math.sin(t * 18)})`; }
        if (o.q.tone === 'red' && t > o.at + 0.9) o.el.style.transform += ` rotate(${Math.sin(t * 9) * 0.8}deg)`;
      });
      popIn(stock, t, sAt, -3); if (t > sAt + 0.3) stock.style.transform += ` scale(${1 + 0.04 * Math.sin(t * 6)})`;
      F.fin(t);
    };
  };

  // -------------------------------------------------------------- trQuake ---
  // "AI quake" hook: a row of chip tiles (e.g. Nvidia, AMD, Broadcom) sits
  // on top; below, a seismograph paper scrolls and a pen draws a trace that
  // is calm first and explodes at quakeAt (clamped inside the band); the
  // tiles shake with the quake; a big brand chip with time label at left and
  // a magnitude pill.
  S.trQuake = (st, p, ctx) => {
    const F = hookFrame(st, p, ctx, { tag: p.tag || 'KI-BEBEN', SH: 600, tagBg: RD, bg: 'radial-gradient(circle at 50% 40%, #2a1416, #141518 65%)' });
    const { stage, SH, W } = F;
    const tl = (p.tiles || ['NVDA', 'AMD', 'AVGO']).map((b, i, a) => {
      const TW = 240, gap = (W - 40 - TW * a.length) / (a.length - 1), x = 20 + i * (TW + gap);
      const el = C.h('div', { class: 'ctr', style: { position: 'absolute', left: x + 'px', top: '24px', width: TW + 'px', height: '96px', borderRadius: '20px', background: '#23262d', gap: '12px', padding: '0 16px', boxSizing: 'border-box', justifyContent: 'flex-start', opacity: 0, zIndex: 3, border: '3px solid rgba(255,255,255,.08)' } }, stage);
      C.chip(b, 60, el);
      C.h('div', { style: { fontSize: '28px', fontWeight: 900, color: '#fff', whiteSpace: 'nowrap' } }, el, (p.tileNames || [])[i] || C.brand?.(b)?.name || b);
      return { el, at: 0.3 + i * 0.25, ph: i * 1.7 };
    });
    // seismograph band
    const BY = 150, BH = SH - BY - 30, BX = 250, BWd = W - BX - 22;
    const band = C.h('div', { style: { position: 'absolute', left: BX + 'px', top: BY + 'px', width: BWd + 'px', height: BH + 'px', borderRadius: '20px', background: '#f6f1e6', overflow: 'hidden', zIndex: 1 } }, stage);
    const grid = C.h('div', { style: { position: 'absolute', left: 0, top: 0, bottom: 0, width: BWd * 2 + 'px', backgroundImage: 'linear-gradient(90deg, rgba(229,57,47,.15) 2px, transparent 2px), linear-gradient(0deg, rgba(229,57,47,.12) 2px, transparent 2px)', backgroundSize: '40px 40px' } }, band);
    const svg = C.s('svg', { width: BWd, height: BH, viewBox: `0 0 ${BWd} ${BH}`, style: 'position:absolute;left:0;top:0' }, band);
    const trace = C.s('polyline', { points: '', fill: 'none', stroke: '#111317', 'stroke-width': 3.5, 'stroke-linejoin': 'round' }, svg);
    const penX = BWd * 0.78, mid = BH / 2;
    const pen = C.h('div', { style: { position: 'absolute', left: penX - 9 + 'px', top: 0, width: '18px', height: '18px', borderRadius: '50%', background: RD, boxShadow: '0 0 12px rgba(229,57,47,.9)', zIndex: 2 } }, band);
    C.h('div', { style: { position: 'absolute', left: penX + 'px', top: 0, width: '3px', height: '100%', background: 'rgba(0,0,0,.12)' } }, band);
    const chip = C.chip(p.brand || 'ORCL', 120, stage); Object.assign(chip.style, { position: 'absolute', left: '62px', top: BY + 40 + 'px', opacity: 0, zIndex: 3 });
    const when = C.h('div', { style: { position: 'absolute', left: '20px', top: BY + 176 + 'px', width: '210px', textAlign: 'center', fontSize: '26px', fontWeight: 900, color: '#fff', opacity: 0, lineHeight: 1.2 } }, stage, p.when || 'heute Nacht');
    const mag = pillEl(stage, p.mag || 'erwartet: ±15 %', RD, '#fff', 30, { left: '20px', top: BY + 270 + 'px', boxShadow: '0 10px 26px rgba(229,57,47,.55)' });
    const quakeAt = p.quakeAt ?? 2.2, magAt = quakeAt + 0.5, SPD = 230;
    const amp = (tau) => tau < quakeAt ? 6 + 4 * Math.sin(tau * 3) : Math.min(1, (tau - quakeAt) * 3) * (mid - 14) * (0.75 + 0.25 * Math.sin(tau * 2.3));
    const sig = (tau) => { const a = amp(tau); return mid + a * (Math.sin(tau * 37) * 0.6 + Math.sin(tau * 61 + 1) * 0.4); };
    ctx.cue('whoosh', 0.2, 0.4); tl.forEach((o) => ctx.cue('pop', o.at, 0.35));
    ctx.cue('alert', quakeAt - 0.4, 0.4); ctx.cue('impact', quakeAt, 0.7); ctx.cue('crack', quakeAt + 0.05, 0.55);
    for (let i = 0; i < 8; i++) ctx.cue('tick', quakeAt + 0.1 + i * 0.1, 0.3);
    ctx.cue('stamp', magAt, 0.5);
    F.cues(magAt + 0.8, magAt + 1.35);
    return (t) => {
      T.enter(F.card, t);
      const pts = [];
      for (let x = 0; x <= penX; x += 4) { const tau = t - (penX - x) / SPD; if (tau < 0.3) continue; pts.push(x.toFixed(1) + ',' + Math.max(6, Math.min(BH - 6, sig(tau))).toFixed(1)); }
      trace.setAttribute('points', pts.join(' '));
      const py = t > 0.3 ? Math.max(6, Math.min(BH - 6, sig(t))) : mid;
      pen.style.transform = `translateY(${py - 9}px)`;
      grid.style.transform = `translateX(${-((t * SPD) % 40)}px)`;
      trace.setAttribute('stroke', t > quakeAt ? RD : '#111317');
      const q = t > quakeAt ? Math.min(1, (t - quakeAt) * 3) : 0;
      tl.forEach((o) => {
        const k = C.k(t, o.at, 0.35, 'back');
        o.el.style.opacity = C.k(t, o.at, 0.1);
        const sh = q * 7 * Math.sin(t * 47 + o.ph), rot = q * 2.5 * Math.sin(t * 31 + o.ph);
        o.el.style.transform = `translate(${sh}px, ${Math.abs(sh) * 0.4}px) rotate(${rot}deg) scale(${Math.max(0, k)})`;
        o.el.style.borderColor = q > 0 ? `rgba(255,90,79,${0.4 + 0.4 * Math.abs(Math.sin(t * 8))})` : 'rgba(255,255,255,.08)';
      });
      popIn(chip, t, 0.5); chip.style.transform += ` translate(${q * 4 * Math.sin(t * 53)}px, 0)`;
      when.style.opacity = C.k(t, 0.8, 0.2);
      popIn(mag, t, magAt, -3); if (t > magAt + 0.3) mag.style.transform += ` scale(${1 + 0.05 * Math.sin(t * 7)})`;
      F.extraShake = q > 0 && t < quakeAt + 0.6 ? Math.sin(t * 90) * 6 * (1 - (t - quakeAt) / 0.6) : 0;
      F.fin(t);
    };
  };

  // ----------------------------------------------------------- trNewYear ---
  // Series hook "Das ändert sich 2027": a big year odometer rolls 2026 ->
  // 2027 with fireworks bursts, then the most important change flies in as
  // a white tile (#1 ribbon, icon, counting value, shine sweep); below it
  // two dark locked tiles ("Änderung 2/3", lock + "???") wiggle to tease.
  S.trNewYear = (st, p, ctx) => {
    const acc = p.accent || '#1fae5b';
    const F = hookFrame(st, { right: p.part, ...p }, ctx, { tag: p.tag || 'DAS ÄNDERT SICH 2027', SH: 610, tagBg: INK, dot: '#ffd34d', pulse: '255,211,77', bg: 'radial-gradient(circle at 50% 18%, #2a2f45, #141722 60%, #0e1017)' });
    const { stage, W } = F;
    const from = String(p.from ?? 2026), to = String(p.to ?? 2027);
    // year odometer
    const yr = C.h('div', { class: 'ctr', style: { position: 'absolute', left: 0, right: 0, top: '22px', gap: '6px', zIndex: 3, opacity: 0 } }, stage);
    const DH = 170;
    const digits = [...to].map((d, i) => {
      const box = C.h('div', { style: { position: 'relative', width: '128px', height: DH + 'px', borderRadius: '22px', background: 'linear-gradient(180deg,#2b3040,#1b1f2b)', overflow: 'hidden', boxShadow: 'inset 0 -8px 0 rgba(0,0,0,.25), 0 10px 30px rgba(0,0,0,.4)' } }, yr);
      C.h('div', { style: { position: 'absolute', left: 0, right: 0, top: '50%', height: '3px', background: 'rgba(0,0,0,.35)', zIndex: 2 } }, box);
      const mk = (txt) => C.h('div', { style: { position: 'absolute', left: 0, right: 0, textAlign: 'center', fontSize: '140px', fontWeight: 900, lineHeight: DH + 'px', color: '#fff', letterSpacing: '-4px' } }, box, txt);
      const a = mk(from[i]), b = from[i] === d ? null : mk(d);
      return { box, a, b };
    });
    const glow = C.h('div', { style: { position: 'absolute', left: '50%', top: 22 + DH / 2 + 'px', width: '620px', height: '260px', marginLeft: '-310px', marginTop: '-130px', borderRadius: '50%', background: 'radial-gradient(ellipse, rgba(255,211,77,.45), rgba(255,211,77,0) 70%)', zIndex: 1, opacity: 0 } }, stage);
    // fireworks
    const cols = ['#ffd34d', acc, '#ff5b8a', '#5bc8ff', '#ffffff'];
    const bursts = [[140, 70, 0], [W - 140, 90, 0.25], [W / 2, 30, 0.5]].map(([x, y, dt], bi) => [...Array(18)].map((_, i) => {
      const ang = (i / 18) * Math.PI * 2, sp = 120 + C.rand(i + bi * 31) * 70;
      return { el: C.h('div', { style: { position: 'absolute', left: x + 'px', top: y + 'px', width: '9px', height: '9px', borderRadius: '50%', background: cols[(i + bi) % cols.length], boxShadow: `0 0 10px ${cols[(i + bi) % cols.length]}`, opacity: 0, zIndex: 2 } }, stage), vx: Math.cos(ang) * sp, vy: Math.sin(ang) * sp, dt };
    }));
    // change tile
    const ch = p.change || {};
    const tone = ch.tone === 'red' ? RD : ch.tone === 'blue' ? BL : '#1fae5b';
    const TY = 228, TH = 190;
    const tile = C.h('div', { class: 'ctr', style: { position: 'absolute', left: '34px', right: '34px', top: TY + 'px', height: TH + 'px', borderRadius: '28px', background: '#fff', padding: '0 30px', boxSizing: 'border-box', gap: '24px', justifyContent: 'flex-start', zIndex: 4, opacity: 0, overflow: 'hidden', boxShadow: `0 0 0 5px ${tone}, 0 18px 40px rgba(0,0,0,.45)` } }, stage);
    const ic = C.h('div', { class: 'ctr', style: { width: '116px', height: '116px', flex: '0 0 116px', borderRadius: '50%', background: tone + '22', fontSize: '66px', justifyContent: 'center' } }, tile, ch.icon || '📈');
    const tx = C.h('div', { style: { minWidth: 0 } }, tile);
    C.h('div', { style: { fontSize: '28px', fontWeight: 800, color: GR, whiteSpace: 'nowrap' } }, tx, ch.label || '');
    const val = C.h('div', { style: { fontSize: (ch.size || 92) + 'px', fontWeight: 900, color: tone, letterSpacing: '-3px', whiteSpace: 'nowrap', lineHeight: 1.05, fontVariantNumeric: 'tabular-nums' } }, tx, '');
    const shine = C.h('div', { style: { position: 'absolute', top: 0, bottom: 0, width: '110px', left: '-160px', background: 'linear-gradient(90deg,rgba(255,255,255,0),rgba(255,255,255,.8),rgba(255,255,255,0))', transform: 'skewX(-20deg)' } }, tile);
    const rib = pillEl(stage, p.ribbon || '#1 · WICHTIGSTE ÄNDERUNG', '#ffd34d', '#2b2100', 28, { left: '60px', top: TY - 24 + 'px', zIndex: 5, boxShadow: '0 6px 20px rgba(255,211,77,.5)' });
    const vs = String(ch.value || ''), m = vs.match(/\d[\d.]*(,\d+)?/), num = m ? parseFloat(m[0].replace(/\./g, '').replace(',', '.')) : null;
    const dec = m && m[1] ? m[1].length - 1 : 0;
    // locked tiles
    const LY = TY + TH + 34, LW = (W - 68 - 24) / 2;
    const locks = (p.locked || ['Änderung 2', 'Änderung 3']).slice(0, 2).map((lab, i) => {
      const el = C.h('div', { class: 'ctr', style: { position: 'absolute', left: 34 + i * (LW + 24) + 'px', top: LY + 'px', width: LW + 'px', height: '124px', borderRadius: '24px', background: 'rgba(255,255,255,.07)', border: '3px dashed rgba(255,255,255,.28)', boxSizing: 'border-box', gap: '16px', justifyContent: 'center', zIndex: 3, opacity: 0 } }, stage);
      const lk = C.h('div', { style: { fontSize: '50px' } }, el, '🔒');
      const tt = C.h('div', {}, el);
      C.h('div', { style: { fontSize: '26px', fontWeight: 800, color: 'rgba(255,255,255,.6)', whiteSpace: 'nowrap' } }, tt, lab);
      const q = C.h('div', { style: { fontSize: '48px', fontWeight: 900, color: '#fff', letterSpacing: '4px', lineHeight: 1 } }, tt, '???');
      return { el, lk, q, at: (p.lockAt ?? 3.3) + i * 0.3 };
    });
    const yAt = 0.25, rollAt = p.rollAt ?? 0.75, fwAt = rollAt + 0.35, tAt = p.tileAt ?? 1.8, wigAt = (p.lockAt ?? 3.3) + 0.9;
    ctx.cue('whoosh', yAt, 0.4); ctx.cue('tick', yAt + 0.15, 0.4);
    ctx.cue('riser', rollAt - 0.3, 0.3); ctx.cue('whoosh', rollAt, 0.45); ctx.cue('impact', rollAt + 0.3, 0.55);
    [0, 0.25, 0.5].forEach((d) => ctx.cue('pop', fwAt + d, 0.5)); ctx.cue('shine', fwAt + 0.1, 0.4);
    ctx.cue('whoosh', tAt - 0.1, 0.45); ctx.cue('stamp', tAt + 0.15, 0.5);
    if (num != null) T.countSfx(ctx, vs, tAt + 0.3, 0.9);
    ctx.cue(ch.tone === 'red' ? 'alert' : 'success', tAt + 1.25, 0.45);
    locks.forEach((l) => { ctx.cue('lock', l.at, 0.45); });
    ctx.cue('blip', wigAt, 0.35);
    F.cues(p.subAt ?? 4.7, p.stampAt ?? 5.4);
    return (t) => {
      T.enter(F.card, t);
      yr.style.opacity = C.k(t, yAt, 0.15); yr.style.transform = `scale(${0.85 + 0.15 * C.k(t, yAt, 0.35, 'back')})`;
      const kr = C.k(t, rollAt, 0.45, 'back');
      digits.forEach((d, i) => {
        if (!d.b) return;
        d.a.style.transform = `translateY(${-Math.min(1.2, kr) * DH}px)`; d.b.style.transform = `translateY(${(1 - kr) * DH}px)`;
        d.b.style.color = t > rollAt + 0.3 ? '#ffd34d' : '#fff';
        d.box.style.boxShadow = t > rollAt + 0.3 ? `0 0 ${30 + 12 * Math.sin(t * 5)}px rgba(255,211,77,.7), inset 0 -8px 0 rgba(0,0,0,.25)` : '';
      });
      glow.style.opacity = C.k(t, rollAt + 0.25, 0.3) * (0.75 + 0.25 * Math.sin(t * 4));
      bursts.forEach((b) => b.forEach((q) => {
        const tt = t - fwAt - q.dt; if (tt < 0 || tt > 1.6) { q.el.style.opacity = 0; return; }
        const e = 1 - Math.pow(1 - Math.min(1, tt / 0.9), 3);
        q.el.style.opacity = Math.max(0, 1 - tt / 1.6);
        q.el.style.transform = `translate(${q.vx * e}px, ${q.vy * e + 40 * tt * tt}px)`;
      }));
      const kt = C.k(t, tAt, 0.4, 'back');
      tile.style.opacity = C.k(t, tAt, 0.1);
      tile.style.transform = `translateY(${(1 - Math.min(1, Math.max(0, kt))) * 120}px) scale(${0.7 + 0.3 * Math.max(0, kt)}) rotate(${(1 - Math.min(1, Math.max(0, kt))) * -6}deg)`;
      popIn(rib, t, tAt + 0.35, -3);
      if (num != null) { const v = num * C.k(t, tAt + 0.3, 0.9, 'out'); val.textContent = vs.replace(m[0], v.toLocaleString('de-DE', { minimumFractionDigits: dec, maximumFractionDigits: dec })); } else val.textContent = vs;
      val.style.transform = `scale(${1 + 0.1 * Math.sin(Math.PI * C.k(t, tAt + 1.2, 0.3))})`; val.style.transformOrigin = '0 50%';
      shine.style.left = (t > tAt + 1.3 ? ((t - tAt - 1.3) * 700) % 1900 - 160 : -160) + 'px';
      ic.style.transform = `scale(${1 + 0.06 * Math.sin(t * 5)})`;
      locks.forEach((l, i) => {
        const k = C.k(t, l.at, 0.35, 'back');
        l.el.style.opacity = C.k(t, l.at, 0.1);
        const wig = t > wigAt && t < wigAt + 0.5 ? Math.sin((t - wigAt) * 60) * 5 * (wigAt + 0.5 - t) / 0.5 : 0;
        l.el.style.transform = `translateY(${(1 - Math.min(1, Math.max(0, k))) * 40}px) rotate(${wig * (i ? -1 : 1)}deg)`;
        l.lk.style.transform = `rotate(${Math.sin(t * 6 + i) * 8}deg)`;
        l.q.style.opacity = 0.55 + 0.45 * Math.abs(Math.sin(t * 3 + i));
      });
      F.fin(t);
    };
  };

  // ----------------------------------------------------------- trBlackBox ---
  // "Black box" AI hook: a dark 3D cube with a glowing neural net inside
  // (nodes pulse, question marks drift out), a scanner beam sweeps over it,
  // a readout panel glitches through random characters and lands on a red
  // "???"; then a quote bubble types out the key sentence with its speaker.
  S.trBlackBox = (st, p, ctx) => {
    const F = hookFrame(st, p, ctx, { tag: p.tag || 'KI', SH: 600, tagBg: RD, bg: 'radial-gradient(circle at 25% 40%, #2a1d4a, #13121c 62%, #0d0c12)' });
    const { stage, W } = F;
    const PU = '#9b7bff';
    // cube
    const CX = 40, CY = 46, CS = 290, D = 46;
    const cube = C.h('div', { style: { position: 'absolute', left: CX + 'px', top: CY + 'px', width: CS + D + 'px', height: CS + D + 'px', zIndex: 2, opacity: 0 } }, stage);
    C.h('div', { style: { position: 'absolute', left: D + 'px', top: 0, width: CS + 'px', height: D + 'px', background: 'linear-gradient(90deg,#2b2740,#3a3456)', clipPath: `polygon(0 100%, ${D}px 0, 100% 0, calc(100% - ${D}px) 100%)`, transform: `translateX(-${D}px)` } }, cube);
    C.h('div', { style: { position: 'absolute', left: CS + 'px', top: 0, width: D + 'px', height: CS + 'px', background: 'linear-gradient(180deg,#221e33,#15131f)', clipPath: `polygon(0 ${D}px, 100% 0, 100% calc(100% - ${D}px), 0 100%)` } }, cube);
    const face = C.h('div', { style: { position: 'absolute', left: 0, top: D + 'px', width: CS + 'px', height: CS + 'px', background: 'linear-gradient(145deg,#1d1a2b,#0b0a10)', borderRadius: '6px', overflow: 'hidden', boxShadow: `0 0 40px rgba(155,123,255,.25), inset 0 0 0 2px rgba(155,123,255,.35)` } }, cube);
    const svg = C.s('svg', { width: CS, height: CS, viewBox: `0 0 ${CS} ${CS}`, style: 'position:absolute;left:0;top:0' }, face);
    const nodes = [...Array(14)].map((_, i) => [26 + C.rand(i + 3) * (CS - 52), 26 + C.rand(i + 41) * (CS - 52)]);
    const lines = [];
    nodes.forEach((a, i) => nodes.forEach((b, j) => { if (j > i && Math.hypot(a[0] - b[0], a[1] - b[1]) < 120) lines.push(C.s('line', { x1: a[0], y1: a[1], x2: b[0], y2: b[1], stroke: PU, 'stroke-width': 2, opacity: 0.25 }, svg)); }));
    const dots = nodes.map(([x, y]) => C.s('circle', { cx: x, cy: y, r: 7, fill: PU, style: 'filter:drop-shadow(0 0 6px #9b7bff)' }, svg));
    const beam = C.h('div', { style: { position: 'absolute', left: '-10px', right: '-10px', height: '6px', top: '0px', background: '#5bc8ff', boxShadow: '0 0 24px 6px rgba(91,200,255,.7)', opacity: 0, zIndex: 3 } }, face);
    const qs = [...Array(6)].map((_, i) => C.h('div', { style: { position: 'absolute', left: CX + 40 + C.rand(i + 7) * (CS - 60) + 'px', top: CY + D + 120 + 'px', fontSize: 34 + (i % 3) * 10 + 'px', fontWeight: 900, color: i % 2 ? '#fff' : PU, opacity: 0, zIndex: 4 } }, stage, '?'));
    // readout panel
    const RX = CX + CS + D + 30, RW = W - RX - 30;
    const panel = C.h('div', { style: { position: 'absolute', left: RX + 'px', top: '46px', width: RW + 'px', borderRadius: '24px', background: '#fff', padding: '18px 22px', boxSizing: 'border-box', zIndex: 3, opacity: 0 } }, stage);
    const ph = C.h('div', { class: 'ctr', style: { justifyContent: 'flex-start', gap: '12px' } }, panel);
    if (p.brand) C.chip(p.brand, 48, ph);
    C.h('div', { style: { fontSize: '24px', fontWeight: 800, color: GR, lineHeight: 1.15 } }, ph, p.readLabel || 'Wie funktioniert es?');
    const rv = C.h('div', { style: { fontSize: '92px', fontWeight: 900, color: INK, letterSpacing: '4px', fontFamily: 'ui-monospace, Menlo, monospace', marginTop: '6px', whiteSpace: 'nowrap', overflow: 'hidden' } }, panel, '');
    const bar = C.h('div', { style: { height: '12px', borderRadius: '6px', background: '#eceef1', overflow: 'hidden', marginTop: '8px' } }, panel);
    const fill = C.h('div', { style: { height: '100%', width: '0%', background: '#5bc8ff', borderRadius: '6px' } }, bar);
    const res = pillEl(stage, p.result || 'ANALYSE FEHLGESCHLAGEN', RD, '#fff', 26, { left: RX + 'px', top: '300px', boxShadow: '0 8px 24px rgba(229,57,47,.5)' });
    // quote bubble
    const QY = 380;
    const bub = C.h('div', { style: { position: 'absolute', left: '30px', right: '30px', top: QY + 'px', borderRadius: '28px', background: '#fff', padding: '20px 28px', boxSizing: 'border-box', zIndex: 5, opacity: 0, borderLeft: `12px solid ${RD}` } }, stage);
    const qt = C.h('div', { style: { fontSize: (p.quoteSize || 54) + 'px', fontWeight: 900, color: INK, letterSpacing: '-1px', lineHeight: 1.1, whiteSpace: 'nowrap', minHeight: '60px' } }, bub, '');
    C.h('div', { style: { fontSize: '26px', fontWeight: 800, color: GR, marginTop: '8px' } }, bub, '— ' + (p.who || ''));
    const qtxt = p.quote || '„We don\'t know how they work.“';
    const cAt = 0.25, scanAt = p.scanAt ?? 1.0, scanD = 1.4, rAt = 1.1, doneAt = scanAt + scanD, qAt = p.quoteAt ?? 3.2, typeD = 1.1;
    ctx.cue('whoosh', cAt, 0.45); ctx.cue('impact', cAt + 0.25, 0.4);
    ctx.cue('riser', scanAt, 0.35); for (let s = 0; s < scanD; s += 0.14) ctx.cue('tick', scanAt + s, 0.25);
    ctx.cue('whoosh', rAt, 0.35); ctx.cue('alert', doneAt + 0.05, 0.5); ctx.cue('stamp', doneAt + 0.35, 0.45);
    ctx.cue('whoosh', qAt - 0.1, 0.45); for (let s = 0; s < typeD; s += 0.09) ctx.cue('tick', qAt + s, 0.22); ctx.cue('downer', qAt + typeD + 0.1, 0.45);
    F.cues(p.subAt ?? 5.2, p.stampAt ?? 5.9);
    const GL = '#%&$@!?01XZ<>/';
    return (t) => {
      T.enter(F.card, t);
      cube.style.opacity = C.k(t, cAt, 0.12);
      const kc = C.k(t, cAt, 0.45, 'back'); cube.style.transform = `translateY(${(1 - Math.min(1, Math.max(0, kc))) * 60}px) rotate(${Math.sin(t * 1.3) * 1.5}deg)`;
      dots.forEach((d, i) => { const v = 0.5 + 0.5 * Math.sin(t * 4 + i * 1.7); d.setAttribute('r', 5 + 4 * v); d.setAttribute('opacity', 0.35 + 0.65 * v); });
      lines.forEach((l, i) => l.setAttribute('opacity', 0.12 + 0.3 * (0.5 + 0.5 * Math.sin(t * 3 + i))));
      const sc = t >= scanAt && t <= doneAt; beam.style.opacity = sc ? 1 : 0;
      if (sc) beam.style.top = ((((t - scanAt) / scanD) * 2) % 1) * CS + 'px';
      qs.forEach((q, i) => { const tt = (t - 0.6 - i * 0.35) % 2.4; if (t < 0.6 + i * 0.35) { q.style.opacity = 0; return; } q.style.opacity = Math.max(0, Math.sin(Math.PI * tt / 2.4)); q.style.transform = `translate(${Math.sin(tt * 2 + i) * 20}px, ${-tt * 70}px)`; });
      panel.style.opacity = C.k(t, rAt, 0.12); panel.style.transform = `translateX(${(1 - C.k(t, rAt, 0.35, 'out')) * 60}px)`;
      fill.style.width = Math.min(1, Math.max(0, (t - scanAt) / scanD)) * 100 + '%';
      fill.style.background = t > doneAt ? RD : '#5bc8ff';
      if (t < doneAt) { let s = ''; for (let k = 0; k < 3; k++) s += GL[Math.floor(C.rand(Math.floor(t * 18) * 3 + k) * GL.length)]; rv.textContent = t < scanAt ? '…' : s; rv.style.color = INK; }
      else { rv.textContent = '???'; rv.style.color = RD; rv.style.transform = `translateX(${t < doneAt + 0.3 ? Math.sin(t * 90) * 6 : 0}px)`; }
      popIn(res, t, doneAt + 0.35, -3);
      bub.style.opacity = C.k(t, qAt - 0.1, 0.12); bub.style.transform = `translateY(${(1 - C.k(t, qAt - 0.1, 0.35, 'back')) * 50}px)`;
      const n = Math.round(qtxt.length * C.k(t, qAt, typeD)); qt.textContent = qtxt.slice(0, n) + (n < qtxt.length && t > qAt ? '▍' : '');
      F.extraShake = t > doneAt && t < doneAt + 0.2 ? Math.sin(t * 90) * 5 : 0;
      F.fin(t);
    };
  };

  // -------------------------------------------------------------- trDeal ---
  // Trade-deal hook: two big flags slide in from the sides and wave, a
  // handshake pops between them with golden burst rings, a contract sheet
  // drops in and a signature draws itself, then a golden deal value counts
  // up with a shine; a green and a red pill pop at the bottom.
  S.trDeal = (st, p, ctx) => {
    const F = hookFrame(st, p, ctx, { tag: p.tag || 'DEAL', SH: 610, tagBg: '#b8860b', dot: '#ffe27a', pulse: '255,226,122', bg: 'radial-gradient(circle at 50% 30%, #2c2a1a, #15161c 62%, #0e0f13)' });
    const { stage, W } = F;
    const FW = 230, FH = 154;
    const mkFlag = (code, side) => {
      const w = C.h('div', { style: { position: 'absolute', top: '34px', [side]: '40px', width: FW + 'px', height: FH + 20 + 'px', zIndex: 3, opacity: 0 } }, stage);
      C.h('div', { style: { position: 'absolute', [side === 'left' ? 'left' : 'right']: '-8px', top: '-10px', width: '8px', height: FH + 60 + 'px', borderRadius: '4px', background: 'linear-gradient(90deg,#c9ccd2,#7d828b)' } }, w);
      const f = C.h('div', { style: { position: 'absolute', inset: 0, transformOrigin: side === 'left' ? '0 50%' : '100% 50%' } }, w);
      if (typeof code === 'object' && code.brand) {
        w.firstChild.style.display = 'none';
        const tile = C.h('div', { class: 'ctr', style: { position: 'absolute', inset: '0 0 20px 0', flexDirection: 'column', justifyContent: 'center', gap: '10px', borderRadius: '28px', background: '#fff', border: `5px solid ${C.color(code.color || C.brand(code.brand).color)}`, boxShadow: '0 12px 30px rgba(0,0,0,.45)' } }, f);
        C.chip(code.brand, 92, tile);
        C.h('div', { style: { fontSize: '30px', fontWeight: 900, color: INK, whiteSpace: 'nowrap' } }, tile, code.name || C.brand(code.brand).name);
      } else f.innerHTML = flagIcon(code, FW, FH);
      return { w, f };
    };
    const fl = mkFlag(p.brandL || p.flagL || 'US', 'left'), fr = mkFlag(p.brandR || p.flagR || 'IN', 'right');
    const hs = C.h('div', { style: { position: 'absolute', left: W / 2 - 70 + 'px', top: '40px', width: '140px', height: '140px', fontSize: '110px', textAlign: 'center', lineHeight: '140px', zIndex: 5, opacity: 0 } }, stage, '🤝');
    const rings = [0, 1, 2].map(() => C.h('div', { style: { position: 'absolute', left: W / 2 + 'px', top: '110px', width: '10px', height: '10px', marginLeft: '-5px', marginTop: '-5px', borderRadius: '50%', border: '4px solid #ffd34d', opacity: 0, zIndex: 4 } }, stage));
    // contract
    const PY = 214, PW = 600, PH = 176;
    const paper = C.h('div', { style: { position: 'absolute', left: W / 2 - PW / 2 + 'px', top: PY + 'px', width: PW + 'px', height: PH + 'px', borderRadius: '14px', background: '#fffdf6', boxShadow: '0 16px 40px rgba(0,0,0,.5)', padding: '18px 26px', boxSizing: 'border-box', zIndex: 2, opacity: 0 } }, stage);
    C.h('div', { style: { fontSize: '24px', fontWeight: 900, color: INK, letterSpacing: '2px', textAlign: 'center', whiteSpace: 'nowrap' } }, paper, p.doc || 'HANDELSABKOMMEN');
    [0, 1, 2].forEach((i) => C.h('div', { style: { height: '8px', borderRadius: '4px', background: '#e7e2d3', margin: '12px 0 0', width: [100, 92, 78][i] + '%' } }, paper));
    const sg = C.s('svg', { width: 300, height: 70, viewBox: '0 0 300 70', style: 'position:absolute;left:40px;bottom:12px;overflow:visible' }, paper);
    C.s('line', { x1: 0, y1: 58, x2: 300, y2: 58, stroke: '#c9c2ad', 'stroke-width': 2 }, sg);
    const sig = C.s('path', { d: 'M6 46 C 30 10, 44 60, 62 30 S 92 10, 104 44 C 116 66, 134 14, 156 34 S 196 58, 214 26 C 228 6, 250 50, 292 30', fill: 'none', stroke: '#1a3c8f', 'stroke-width': 5, 'stroke-linecap': 'round' }, sg);
    const SL = 520; sig.setAttribute('stroke-dasharray', SL); sig.setAttribute('stroke-dashoffset', SL);
    const seal = C.h('div', { class: 'ctr', style: { position: 'absolute', right: '22px', bottom: '16px', width: '96px', height: '96px', borderRadius: '50%', background: 'radial-gradient(circle at 35% 35%, #ff6b5b, #b3221a)', color: '#fff', fontSize: '22px', fontWeight: 900, justifyContent: 'center', textAlign: 'center', lineHeight: 1, opacity: 0, boxShadow: '0 6px 16px rgba(179,34,26,.5)' } }, paper, p.seal || 'DEAL');
    // value
    const val = C.h('div', { style: { position: 'absolute', left: 0, right: 0, top: PY + PH + 34 + 'px', textAlign: 'center', fontSize: '92px', fontWeight: 900, letterSpacing: '-3px', color: '#ffd34d', textShadow: '0 0 30px rgba(255,211,77,.55)', zIndex: 3, opacity: 0, whiteSpace: 'nowrap' } }, stage, '');
    const vlab = p.valueLabel ? pillEl(stage, p.valueLabel, 'rgba(255,255,255,.12)', '#fff', 24, { right: '40px', top: PY + PH + 14 + 'px', zIndex: 4 }) : null;
    const pg = p.green ? pillEl(stage, p.green, '#2fd17f', '#06331d', 30, { left: '30px', bottom: '22px', boxShadow: '0 0 26px rgba(47,209,127,.55)' }) : null;
    const pr = p.red ? pillEl(stage, p.red, RD, '#fff', 30, { right: '30px', bottom: '22px', boxShadow: '0 0 26px rgba(229,57,47,.55)' }) : null;
    const fAt = 0.2, hAt = 0.95, pAt = 1.45, sAt = 1.75, vAt = p.valueAt ?? 2.7, gAt = p.greenAt ?? 3.9, rAt = gAt + 0.55;
    ctx.cue('whoosh', fAt, 0.45); ctx.cue('whoosh', fAt + 0.2, 0.4);
    ctx.cue('impact', hAt, 0.5); ctx.cue('shine', hAt + 0.05, 0.4);
    ctx.cue('whoosh', pAt, 0.35); for (let s = 0; s < 0.7; s += 0.12) ctx.cue('tick', sAt + s, 0.22); ctx.cue('stamp', sAt + 0.8, 0.55);
    T.countSfx(ctx, p.value || '500 Mrd. $', vAt, 0.9); ctx.cue('cash', vAt + 0.95, 0.5);
    if (pg) ctx.cue('success', gAt, 0.45); if (pr) ctx.cue('downer', rAt, 0.45);
    F.cues(rAt + 0.7, rAt + 1.25);
    return (t) => {
      T.enter(F.card, t);
      [[fl, -1, fAt], [fr, 1, fAt + 0.2]].forEach(([o, d, at]) => {
        const k = C.k(t, at, 0.55, 'back'); o.w.style.opacity = C.k(t, at, 0.1);
        o.w.style.transform = `translateX(${d * (1 - Math.min(1, Math.max(0, k))) * 300}px)`;
        o.f.style.transform = `skewY(${Math.sin(t * 5 + d) * 3}deg) scaleX(${0.96 + 0.04 * Math.sin(t * 5 + d)})`;
      });
      const kh = C.k(t, hAt, 0.35, 'back'); hs.style.opacity = C.k(t, hAt, 0.08);
      hs.style.transform = `scale(${Math.max(0, kh) * (1 + 0.05 * Math.sin(t * 6))}) rotate(${Math.sin(t * 3) * 4}deg)`;
      rings.forEach((r, i) => { const tt = t - hAt - i * 0.18; if (tt < 0 || tt > 0.9) { r.style.opacity = 0; return; } const sz = 20 + tt * 420; r.style.width = r.style.height = sz + 'px'; r.style.marginLeft = r.style.marginTop = -sz / 2 + 'px'; r.style.opacity = 1 - tt / 0.9; });
      paper.style.opacity = C.k(t, pAt, 0.1); paper.style.transform = `translateY(${(1 - C.k(t, pAt, 0.4, 'back')) * 80}px) rotate(${(1 - C.k(t, pAt, 0.5, 'out')) * -4}deg)`;
      sig.setAttribute('stroke-dashoffset', SL * (1 - C.k(t, sAt, 0.75, 'inOut')));
      popIn(seal, t, sAt + 0.8, -10);
      val.style.opacity = C.k(t, vAt, 0.1); val.textContent = C.count(p.value || '500 Mrd. $', C.k(t, vAt, 0.9, 'out'));
      val.style.transform = `scale(${0.8 + 0.2 * C.k(t, vAt, 0.4, 'back') + 0.06 * Math.sin(Math.PI * C.k(t, vAt + 0.9, 0.3))})`;
      if (vlab) popIn(vlab, t, vAt + 1.0, 0);
      if (pg) popIn(pg, t, gAt, -2); if (pr) popIn(pr, t, rAt, 2);
      F.extraShake = t > hAt && t < hAt + 0.2 ? Math.sin(t * 90) * 5 : 0;
      F.fin(t);
    };
  };

  // --------------------------------------------------------- trTariffDrop ---
  // Tariff thermometer: a tall tube with a flag on top fills to the first
  // level, then drops step by step (colour red -> orange -> green) with a
  // value bubble riding the level; on the right, step cards (date, value,
  // note) stack in with down-arrows between them.
  S.trTariffDrop = (st, p, ctx) => {
    const F = hookFrame(st, p, ctx, { tag: p.tag || 'ZÖLLE', SH: 600, tagBg: RD, bg: 'radial-gradient(circle at 20% 50%, #2a1f22, #15161c 62%)' });
    const { stage, SH, W } = F;
    const steps = p.steps || [];
    const max = p.max ?? 55, TX = 70, TW = 96, TY = 96, TH = SH - TY - 40;
    const Y = (v) => TY + TH - (v / max) * TH;
    const tube = C.h('div', { style: { position: 'absolute', left: TX + 'px', top: TY + 'px', width: TW + 'px', height: TH + 'px', borderRadius: '48px', background: 'rgba(255,255,255,.08)', border: '4px solid rgba(255,255,255,.25)', boxSizing: 'border-box', overflow: 'hidden', zIndex: 2 } }, stage);
    const liq = C.h('div', { style: { position: 'absolute', left: 0, right: 0, bottom: 0, height: '0px', background: RD, boxShadow: 'inset 0 10px 18px rgba(255,255,255,.25)' } }, tube);
    if (p.flag) { const fw = C.h('div', { style: { position: 'absolute', left: TX + TW / 2 - 45 + 'px', top: '22px', zIndex: 3 } }, stage); fw.innerHTML = flagIcon(p.flag, 90, 60); }
    [0, 10, 20, 30, 40, 50].filter((v) => v <= max).forEach((v) => {
      C.h('div', { style: { position: 'absolute', left: TX + TW + 6 + 'px', top: Y(v) + 'px', width: '16px', height: '3px', background: 'rgba(255,255,255,.3)' } }, stage);
      C.h('div', { style: { position: 'absolute', left: TX - 54 + 'px', top: Y(v) - 14 + 'px', width: '46px', textAlign: 'right', fontSize: '22px', fontWeight: 800, color: 'rgba(255,255,255,.45)' } }, stage, v + '%');
    });
    const bub = C.h('div', { style: { position: 'absolute', left: TX + TW + 28 + 'px', top: 0, padding: '6px 16px', borderRadius: '14px', background: RD, color: '#fff', fontSize: '40px', fontWeight: 900, zIndex: 4, opacity: 0, whiteSpace: 'nowrap', fontVariantNumeric: 'tabular-nums' } }, stage, '');
    const RX = TX + TW + 170, RW = W - RX - 26;
    const tones = { red: RD, orange: '#e8830c', green: '#1fae5b' };
    const cards = steps.map((s, i) => {
      const col = tones[s.tone] || RD;
      const el = C.h('div', { style: { position: 'absolute', left: RX + 'px', top: 30 + i * 186 + 'px', width: RW + 'px', height: '150px', borderRadius: '22px', background: '#fff', padding: '14px 20px', boxSizing: 'border-box', borderLeft: `10px solid ${col}`, zIndex: 3, opacity: 0 } }, stage);
      C.h('div', { style: { fontSize: '24px', fontWeight: 800, color: GR, whiteSpace: 'nowrap' } }, el, s.date);
      C.h('div', { style: { fontSize: '62px', fontWeight: 900, color: col, letterSpacing: '-2px', lineHeight: 1.05 } }, el, s.label || s.value + ' %');
      if (s.sub) C.h('div', { style: { fontSize: '22px', fontWeight: 700, color: '#4b5058', whiteSpace: 'nowrap' } }, el, s.sub);
      const ar = i ? C.h('div', { style: { position: 'absolute', left: RX + RW / 2 - 18 + 'px', top: 30 + i * 186 - 36 + 'px', fontSize: '32px', color: '#fff', opacity: 0, zIndex: 3 } }, stage, '▼') : null;
      return { el, ar, s, col, at: s.at ?? 0.6 + i * 1.6 };
    });
    cards.forEach((c, i) => { ctx.cue('whoosh', c.at - 0.05, 0.4); ctx.cue(i ? 'downer' : 'alert', c.at + 0.25, 0.45); for (let k = 0; k < 4; k++) ctx.cue('tick', c.at + k * 0.12, 0.22); });
    if (cards.length) ctx.cue('success', cards[cards.length - 1].at + 0.7, 0.45);
    F.cues(cards.length ? cards[cards.length - 1].at + 1.2 : 3, 99);
    return (t) => {
      T.enter(F.card, t);
      let lv = 0, col = RD;
      cards.forEach((c, i) => {
        const k = C.k(t, c.at, 0.7, 'out');
        if (t >= c.at) { const prev = i ? cards[i - 1].s.value : 0; lv = prev + (c.s.value - prev) * k; col = c.col; }
        c.el.style.opacity = C.k(t, c.at, 0.12); c.el.style.transform = `translateX(${(1 - C.k(t, c.at, 0.4, 'back')) * 80}px)`;
        if (c.ar) { c.ar.style.opacity = C.k(t, c.at, 0.2); c.ar.style.transform = `translateY(${Math.sin(t * 6) * 4}px)`; }
      });
      liq.style.height = (lv / max) * (TH - 8) + 'px'; liq.style.background = col;
      bub.style.opacity = t > (cards[0]?.at ?? 99) ? 1 : 0; bub.style.background = col;
      bub.style.top = Y(lv) - 26 + 'px'; bub.textContent = (p.decimals ? lv.toFixed(p.decimals) : (Math.round(lv * 10) / 10).toString()).replace('.', ',') + ' %';
      F.fin(t);
    };
  };

  // --------------------------------------------------------------- trRace ---
  // Flag race: one row per country (flag, name, bar, value); bars grow in
  // turn; the highlighted row glows gold and gets a crown badge.
  S.trRace = (st, p, ctx) => {
    const F = hookFrame(st, p, ctx, { tag: p.tag || 'VERGLEICH', SH: p.stageH || 560, tagBg: INK, bg: 'radial-gradient(circle at 30% 30%, #1d2435, #13151b 65%)' });
    const { stage, SH, W } = F;
    const rows = p.rows || [], n = rows.length, RH = Math.min(100, (SH - 40) / n), max = p.max ?? Math.max(...rows.map((r) => r.value)) * 1.15;
    const BX = p.barX ?? 340, BW = W - BX - 150;
    const R = rows.map((r, i) => {
      const y = 20 + i * RH;
      const row = C.h('div', { style: { position: 'absolute', left: '16px', right: '16px', top: y + 'px', height: RH - 14 + 'px', borderRadius: '18px', background: r.hi ? 'rgba(255,211,77,.14)' : 'rgba(255,255,255,.05)', border: r.hi ? '3px solid #ffd34d' : '3px solid transparent', boxSizing: 'border-box', opacity: 0, zIndex: 2 } }, stage);
      const fw = C.h('div', { style: { position: 'absolute', left: '14px', top: (RH - 14) / 2 - 24 + 'px' } }, row); fw.innerHTML = flagIcon(r.flag, 72, 48);
      C.h('div', { style: { position: 'absolute', left: '100px', top: 0, lineHeight: RH - 20 + 'px', fontSize: (p.nameSize || 30) + 'px', fontWeight: 900, color: r.hi ? '#ffd34d' : '#fff', whiteSpace: 'nowrap' } }, row, r.name);
      const bar = C.h('div', { style: { position: 'absolute', left: BX - 16 + 'px', top: (RH - 14) / 2 - 14 + 'px', height: '28px', width: '0px', borderRadius: '14px', background: r.hi ? 'linear-gradient(90deg,#ffd34d,#ffb100)' : r.color || '#e5392f', boxShadow: r.hi ? '0 0 20px rgba(255,211,77,.6)' : 'none' } }, row);
      const v = C.h('div', { style: { position: 'absolute', right: '18px', top: 0, lineHeight: RH - 20 + 'px', fontSize: '40px', fontWeight: 900, color: r.hi ? '#ffd34d' : '#fff', fontVariantNumeric: 'tabular-nums' } }, row, '');
      const at = r.at ?? 0.5 + i * 0.45;
      ctx.cue('whoosh', at, 0.3); ctx.cue('tick', at + 0.3, 0.35);
      return { row, bar, v, r, at };
    });
    const hi = R.find((x) => x.r.hi);
    const badge = hi ? pillEl(stage, p.badge || '👑 GÜNSTIGSTER', '#ffd34d', '#2b2100', 28, { left: W / 2 - 120 + 'px', top: 20 + R.indexOf(hi) * RH - 26 + 'px', zIndex: 5, boxShadow: '0 6px 20px rgba(255,211,77,.5)' }) : null;
    const bAt = p.badgeAt ?? (R.length ? R[R.length - 1].at + 0.8 : 2);
    if (badge) { ctx.cue('success', bAt, 0.5); ctx.cue('shine', bAt + 0.1, 0.4); }
    F.cues(bAt + 0.8, 99);
    return (t) => {
      T.enter(F.card, t);
      R.forEach((x) => {
        x.row.style.opacity = C.k(t, x.at, 0.12); x.row.style.transform = `translateX(${(1 - C.k(t, x.at, 0.35, 'out')) * -60}px)`;
        const k = C.k(t, x.at + 0.1, 0.7, 'out');
        x.bar.style.width = (x.r.value / max) * BW * k + 'px';
        x.v.textContent = Math.round(x.r.value * k) + ' %';
        if (x.r.hi && t > bAt) x.row.style.boxShadow = `0 0 ${18 + 10 * Math.sin(t * 5)}px rgba(255,211,77,.45)`;
      });
      if (badge) popIn(badge, t, bAt, -3);
      F.fin(t);
    };
  };

  // ------------------------------------------------------------- trMovers ---
  // Stock movers board: 2x2 dark glass tiles, each with sector emoji, name,
  // a sparkline that draws itself and a counting % (green or red glow); the
  // first green tile launches a rocket.
  S.trMovers = (st, p, ctx) => {
    const F = hookFrame(st, p, ctx, { tag: p.tag || 'TOP-GEWINNER', SH: p.stageH || 600, tagBg: '#1fae5b', dot: '#c8ffe0', pulse: '200,255,224', bg: 'radial-gradient(circle at 30% 20%, #15301f, #121619 65%)' });
    const { stage, SH, W } = F;
    const tiles = (p.tiles || []).slice(0, 4), NR = Math.ceil(tiles.length / 2), GW = (W - 30 * 2 - 22) / 2, GH = (SH - 30 * 2 - 22 * (NR - 1)) / NR;
    const T4 = tiles.map((q, i) => {
      const x = 30 + (i % 2) * (GW + 22), y = 30 + Math.floor(i / 2) * (GH + 22);
      const red = q.tone === 'red', col = red ? '#ff5b4f' : q.tone === 'gold' ? '#ffd34d' : q.tone === 'blue' ? '#6f9bff' : '#2fd17f';
      const el = C.h('div', { style: { position: 'absolute', left: x + 'px', top: y + 'px', width: GW + 'px', height: GH + 'px', borderRadius: '26px', background: 'rgba(255,255,255,.06)', border: `3px solid ${col}55`, boxSizing: 'border-box', padding: '18px 20px', opacity: 0, zIndex: 2, overflow: 'hidden' } }, stage);
      const hd = C.h('div', { class: 'ctr', style: { justifyContent: 'flex-start', gap: '12px' } }, el);
      if (q.flag) { const f = C.h('div', {}, hd); f.innerHTML = flagIcon(q.flag, 54, 36); }
      else if (q.brand) C.chip(q.brand, q.chipSize || 52, hd);
      else C.h('div', { style: { fontSize: '40px' } }, hd, q.icon || '📈');
      const tt = C.h('div', { style: { minWidth: 0 } }, hd);
      C.h('div', { style: { fontSize: (q.nameSize || 30) + 'px', fontWeight: 900, color: '#fff', whiteSpace: 'nowrap', lineHeight: 1.05 } }, tt, q.name);
      if (q.sub) C.h('div', { style: { fontSize: '21px', fontWeight: 700, color: 'rgba(255,255,255,.55)', whiteSpace: 'nowrap' } }, tt, q.sub);
      const SW = GW - 40, SHh = 70;
      const sv = C.s('svg', { width: SW, height: SHh, viewBox: `0 0 ${SW} ${SHh}`, style: 'position:absolute;left:20px;bottom:74px;overflow:visible' + (q.spark === false ? ';display:none' : '') }, el);
      if (q.spark === false && q.big) C.h('div', { style: { position: 'absolute', right: '22px', top: '70px', fontSize: '84px', opacity: 0.9 } }, el, q.big);
      const data = (q.spark !== false && q.spark) || (red ? [6, 7, 6, 8, 6, 5, 6, 4, 3, 4, 2] : [2, 3, 2, 4, 3, 5, 6, 5, 8, 9, 11]);
      const mn = Math.min(...data), mx = Math.max(...data);
      const pts = data.map((v, j) => [j / (data.length - 1) * SW, SHh - 6 - (v - mn) / (mx - mn || 1) * (SHh - 12)]);
      const d = 'M' + pts.map((q2) => q2.map((z) => z.toFixed(1)).join(' ')).join(' L');
      C.s('path', { d: d + ` L${SW} ${SHh} L0 ${SHh} Z`, fill: col, opacity: 0.12 }, sv);
      const line = C.s('path', { d, fill: 'none', stroke: col, 'stroke-width': 5, 'stroke-linejoin': 'round', 'stroke-linecap': 'round', style: `filter:drop-shadow(0 0 6px ${col})` }, sv);
      const L = pts.reduce((a, q2, j) => j ? a + Math.hypot(q2[0] - pts[j - 1][0], q2[1] - pts[j - 1][1]) : 0, 0);
      line.setAttribute('stroke-dasharray', L); line.setAttribute('stroke-dashoffset', L);
      const v = C.h('div', { style: { position: 'absolute', left: '20px', bottom: '14px', fontSize: (q.size || 56) + 'px', fontWeight: 900, color: col, letterSpacing: '-1px', textShadow: `0 0 20px ${col}88`, fontVariantNumeric: 'tabular-nums', whiteSpace: 'nowrap' } }, el, '');
      const at = q.at ?? 0.4 + i * 0.7;
      ctx.cue('whoosh', at, 0.35); T.countSfx(ctx, q.value, at + 0.3, 0.7); ctx.cue(red ? 'downer' : 'blip', at + 1.0, 0.4);
      return { el, line, L, v, q, at, x, y, red };
    });
    const first = p.rocket === false ? null : T4.find((z) => !z.red);
    const rocket = first ? C.h('div', { style: { position: 'absolute', left: first.x + GW - 90 + 'px', top: first.y + 20 + 'px', fontSize: '60px', zIndex: 5, opacity: 0 } }, stage, '🚀') : null;
    const rAt = first ? first.at + 1.1 : 99;
    if (rocket) ctx.cue('riser', rAt, 0.4);
    F.cues((T4.length ? T4[T4.length - 1].at : 1) + 1.2, (T4.length ? T4[T4.length - 1].at : 1) + 1.8);
    return (t) => {
      T.enter(F.card, t);
      T4.forEach((z) => {
        z.el.style.opacity = C.k(t, z.at, 0.12); z.el.style.transform = `scale(${0.85 + 0.15 * Math.max(0, C.k(t, z.at, 0.35, 'back'))})`;
        z.line.setAttribute('stroke-dashoffset', z.L * (1 - C.k(t, z.at + 0.2, 0.9, 'inOut')));
        z.v.textContent = C.count(z.q.value, C.k(t, z.at + 0.3, 0.7, 'out'));
        if (t > z.at + 1.0) z.el.style.boxShadow = `0 0 ${16 + 8 * Math.sin(t * 4 + z.at)}px ${z.red ? 'rgba(255,91,79,.35)' : 'rgba(47,209,127,.35)'}`;
      });
      if (rocket) { const tt = t - rAt; rocket.style.opacity = tt < 0 ? 0 : 1; const yy = tt < 0 ? 0 : Math.min(tt, 0.9) * -30 + Math.sin(t * 9) * 3; rocket.style.transform = `translateY(${yy}px) rotate(${Math.sin(t * 7) * 6}deg)`; }
      F.fin(t);
    };
  };

  // --------------------------------------------------------------- trGoal ---
  // "Not what it sounds like": top shows what it sounds like (struck
  // through in red), then a route from "HEUTE" to a goal flag (year + goal
  // value); a cargo ship sails along the dashed route; a green pill names
  // what it really is, an optional red pill adds the catch.
  S.trGoal = (st, p, ctx) => {
    const F = hookFrame(st, p, ctx, { tag: p.tag || 'FAKTENCHECK', SH: 560, tagBg: BL, bg: 'radial-gradient(circle at 70% 60%, #10304a, #121620 65%)' });
    const { stage, W } = F;
    const sounds = C.h('div', { style: { position: 'absolute', left: '30px', right: '30px', top: '26px', borderRadius: '22px', background: '#fff', padding: '14px 22px', boxSizing: 'border-box', zIndex: 3, opacity: 0 } }, stage);
    C.h('div', { style: { fontSize: '24px', fontWeight: 800, color: GR } }, sounds, p.soundsLabel || 'Klingt wie');
    const sw = C.h('div', { style: { position: 'relative', display: 'inline-block', fontSize: (p.soundsSize || 44) + 'px', fontWeight: 900, color: INK, whiteSpace: 'nowrap' } }, sounds, p.sounds || '');
    const strike = C.h('div', { style: { position: 'absolute', left: '-6px', top: '50%', height: '7px', width: '0%', background: RD, borderRadius: '4px', transform: 'rotate(-3deg)' } }, sw);
    const RY = 300, X0 = 80, X1 = W - 110;
    const svg = C.s('svg', { width: W, height: 120, viewBox: `0 0 ${W} 120`, style: `position:absolute;left:0;top:${RY - 60}px;z-index:2` }, stage);
    const path = C.s('path', { d: `M${X0} 60 C ${X0 + 200} 0, ${X1 - 300} 120, ${X1} 50`, fill: 'none', stroke: 'rgba(255,255,255,.55)', 'stroke-width': 6, 'stroke-dasharray': '18 14', 'stroke-linecap': 'round' }, svg);
    C.h('div', { style: { position: 'absolute', left: X0 - 50 + 'px', top: RY + 26 + 'px', width: '100px', textAlign: 'center', fontSize: '24px', fontWeight: 900, color: '#fff' } }, stage, p.from || 'HEUTE');
    C.h('div', { style: { position: 'absolute', left: X0 - 12 + 'px', top: RY - 12 + 'px', width: '24px', height: '24px', borderRadius: '50%', background: '#fff', zIndex: 3 } }, stage);
    const goal = C.h('div', { style: { position: 'absolute', left: X1 - 20 + 'px', top: RY - 110 + 'px', zIndex: 4, opacity: 0, textAlign: 'center' } }, stage);
    C.h('div', { style: { fontSize: '64px' } }, goal, '🏁');
    const gv = C.h('div', { style: { position: 'absolute', right: '120px', top: RY - 118 + 'px', padding: '8px 18px', borderRadius: '16px', background: '#ffd34d', color: '#2b2100', fontSize: '36px', fontWeight: 900, zIndex: 4, opacity: 0, whiteSpace: 'nowrap', textAlign: 'center', lineHeight: 1.05 } }, stage);
    gv.innerHTML = `${p.goal || '500 Mrd. $'}<div style="font-size:22px">${p.goalSub || 'Ziel ' + (p.to || '2030')}</div>`;
    C.h('div', { style: { position: 'absolute', left: X1 - 40 + 'px', top: RY + 26 + 'px', width: '100px', textAlign: 'center', fontSize: '30px', fontWeight: 900, color: '#ffd34d' } }, stage, p.to || '2030');
    const ship = C.h('div', { style: { position: 'absolute', left: 0, top: 0, fontSize: '64px', zIndex: 5, opacity: 0 } }, stage, p.vehicle || '🚢');
    const pg = p.is ? pillEl(stage, p.is, '#2fd17f', '#06331d', 32, { left: '30px', bottom: '26px', boxShadow: '0 0 26px rgba(47,209,127,.5)' }) : null;
    const pr = p.catch ? pillEl(stage, p.catch, RD, '#fff', 28, { right: '30px', bottom: '26px', boxShadow: '0 0 26px rgba(229,57,47,.5)' }) : null;
    const sAt = 0.3, kAt = 1.1, gAt = 1.6, shAt = 1.9, iAt = p.isAt ?? 3.4, cAt = iAt + 0.7;
    ctx.cue('whoosh', sAt, 0.4); ctx.cue('crack', kAt, 0.5); ctx.cue('pop', gAt, 0.5); ctx.cue('whoosh', shAt, 0.35);
    if (pg) ctx.cue('success', iAt, 0.45); if (pr) ctx.cue('alert', cAt, 0.4);
    F.cues(cAt + 0.7, 99);
    const PL = path.getTotalLength ? null : null;
    return (t) => {
      T.enter(F.card, t);
      sounds.style.opacity = C.k(t, sAt, 0.12); sounds.style.transform = `translateY(${(1 - C.k(t, sAt, 0.35, 'back')) * -30}px)`;
      strike.style.width = C.k(t, kAt, 0.3, 'out') * 106 + '%'; sw.style.color = t > kAt + 0.2 ? '#9aa0a8' : INK;
      popIn(goal, t, gAt, 0); popIn(gv, t, gAt + 0.15, -2);
      const k = C.k(t, shAt, 2.6, 'inOut') * (p.progress ?? 0.5);
      let x = X0, y = 60;
      try { const L = path.getTotalLength(); const pt = path.getPointAtLength(L * k); x = pt.x; y = pt.y; } catch (e) { x = X0 + (X1 - X0) * k; }
      ship.style.opacity = C.k(t, shAt, 0.15); ship.style.transform = `translate(${x - 32}px, ${RY - 60 + y - 70 + Math.sin(t * 5) * 3}px) rotate(${Math.sin(t * 4) * 4}deg)`;
      if (pg) popIn(pg, t, iAt, -2); if (pr) popIn(pr, t, cAt, 2);
      F.fin(t);
    };
  };

  // ---------------------------------------------------------------- trWill ---
  // Inheritance hook: a parchment will unrolls with a wax seal, the estate
  // value counts up in gold, then a donut fills almost completely with the
  // charity colour while a tiny gold sliver ("Familie") is zoomed out with a
  // callout; a red stamp closes.
  S.trWill = (st, p, ctx) => {
    const F = hookFrame(st, p, ctx, { tag: p.tag || 'TESTAMENT', SH: 600, tagBg: '#6b4f1d', dot: '#ffe27a', pulse: '255,226,122', bg: 'radial-gradient(circle at 30% 40%, #2e2615, #15151a 62%, #0e0e12)' });
    const { stage, W } = F;
    // avatar + will
    const av = C.h('div', { class: 'ctr', style: { position: 'absolute', left: '40px', top: '30px', width: '120px', height: '120px', borderRadius: '50%', background: 'radial-gradient(circle at 35% 30%, #ffe8a3, #b8860b)', color: '#2b2100', fontSize: '46px', fontWeight: 900, justifyContent: 'center', boxShadow: '0 0 0 6px rgba(255,255,255,.15), 0 10px 30px rgba(0,0,0,.5)', zIndex: 3, opacity: 0 } }, stage, p.initials || 'WB');
    const avn = C.h('div', { style: { position: 'absolute', left: '20px', top: '160px', width: '160px', textAlign: 'center', fontSize: '24px', fontWeight: 900, color: '#fff', lineHeight: 1.15, opacity: 0, zIndex: 3 } }, stage, p.person || 'Warren Buffett');
    const avs = C.h('div', { style: { position: 'absolute', left: '20px', top: '218px', width: '160px', textAlign: 'center', fontSize: '22px', fontWeight: 700, color: 'rgba(255,255,255,.55)', opacity: 0, zIndex: 3 } }, stage, p.personSub || '1930 – 2026');
    const PX = 210, PW = W - PX - 36, PH = 250;
    const paper = C.h('div', { style: { position: 'absolute', left: PX + 'px', top: '30px', width: PW + 'px', height: PH + 'px', borderRadius: '10px', background: 'linear-gradient(180deg,#fbf3dc,#efe1b8)', boxShadow: '0 16px 40px rgba(0,0,0,.5)', overflow: 'hidden', zIndex: 2, padding: '18px 26px', boxSizing: 'border-box', transformOrigin: '50% 0' } }, stage);
    C.h('div', { style: { fontSize: '30px', fontWeight: 900, color: '#5a4310', letterSpacing: '4px', fontFamily: 'Georgia, serif', textAlign: 'center' } }, paper, p.doc || 'LAST WILL & TESTAMENT');
    const lines = [0, 1, 2, 3, 4].map((i) => C.h('div', { style: { height: '7px', borderRadius: '4px', background: '#d8c690', marginTop: '14px', width: '0%' } }, paper));
    const val = C.h('div', { style: { position: 'absolute', left: 0, right: 0, bottom: '14px', textAlign: 'center', fontSize: '64px', fontWeight: 900, color: '#8a6410', letterSpacing: '-2px', fontVariantNumeric: 'tabular-nums' } }, paper, '');
    const seal = C.h('div', { class: 'ctr', style: { position: 'absolute', right: '14px', top: '70px', width: '84px', height: '84px', borderRadius: '50%', background: 'radial-gradient(circle at 35% 35%, #e04a3a, #8e1a12)', color: '#ffd9cf', fontSize: '30px', fontWeight: 900, justifyContent: 'center', boxShadow: '0 6px 14px rgba(0,0,0,.4)', opacity: 0 } }, paper, '✦');
    // donut
    const DX = 60, DY = 310, DR = 120, DS = 34;
    const dsvg = C.s('svg', { width: 2 * DR + DS, height: 2 * DR + DS, viewBox: `0 0 ${2 * DR + DS} ${2 * DR + DS}`, style: `position:absolute;left:${DX}px;top:${DY - 30}px;z-index:2;opacity:0;transform:rotate(-90deg)` }, stage);
    const cx = DR + DS / 2, CIRC = 2 * Math.PI * DR;
    C.s('circle', { cx, cy: cx, r: DR, fill: 'none', stroke: 'rgba(255,255,255,.08)', 'stroke-width': DS }, dsvg);
    const big = C.s('circle', { cx, cy: cx, r: DR, fill: 'none', stroke: p.bigColor || '#2f6bff', 'stroke-width': DS, 'stroke-dasharray': `0 ${CIRC}` }, dsvg);
    const small = C.s('circle', { cx, cy: cx, r: DR, fill: 'none', stroke: '#ffd34d', 'stroke-width': DS + 10, 'stroke-dasharray': `0 ${CIRC}` }, dsvg);
    const dl = C.h('div', { style: { position: 'absolute', left: DX + DS / 2 + 'px', top: DY - 30 + DS / 2 + DR - 34 + 'px', width: 2 * DR + 'px', textAlign: 'center', fontSize: '44px', fontWeight: 900, color: '#fff', zIndex: 3, opacity: 0, lineHeight: 1 } }, stage);
    dl.innerHTML = `${p.bigPct || '99,9 %'}<div style="font-size:22px;color:rgba(255,255,255,.6);margin-top:6px">${p.bigLabel || 'Stiftung'}</div>`;
    const L1 = pillEl(stage, p.big || '≈ 160 Mrd. $ → Stiftung', '#2f6bff', '#fff', 30, { left: DX + 2 * DR + DS + 40 + 'px', top: DY + 20 + 'px', boxShadow: '0 0 24px rgba(47,107,255,.5)' });
    const L2 = pillEl(stage, p.small || 'Familie: ≈ 0,1 %', '#ffd34d', '#2b2100', 30, { left: DX + 2 * DR + DS + 40 + 'px', top: DY + 100 + 'px', boxShadow: '0 0 24px rgba(255,211,77,.5)' });
    const L3 = p.extra ? pillEl(stage, p.extra, RD, '#fff', 28, { left: DX + 2 * DR + DS + 40 + 'px', top: DY + 180 + 'px', boxShadow: '0 0 24px rgba(229,57,47,.5)' }) : null;
    const aAt = 0.2, pAt = 0.45, vAt = 1.1, sAt = 1.9, dAt = p.donutAt ?? 2.4, l1At = dAt + 0.5, l2At = dAt + 1.2, l3At = dAt + 1.9;
    ctx.cue('whoosh', aAt, 0.4); ctx.cue('whoosh', pAt, 0.4); for (let s = 0; s < 0.5; s += 0.1) ctx.cue('tick', pAt + 0.2 + s, 0.2);
    T.countSfx(ctx, p.value || '160 Mrd. $', vAt, 0.8); ctx.cue('stamp', sAt, 0.5);
    ctx.cue('riser', dAt, 0.3); ctx.cue('pop', l1At, 0.45); ctx.cue('alert', l2At, 0.5); if (L3) ctx.cue('downer', l3At, 0.45);
    F.cues((L3 ? l3At : l2At) + 0.8, (L3 ? l3At : l2At) + 1.35);
    return (t) => {
      T.enter(F.card, t);
      popIn(av, t, aAt, 0); avn.style.opacity = C.k(t, aAt + 0.2, 0.2); avs.style.opacity = C.k(t, aAt + 0.3, 0.2);
      paper.style.transform = `scaleY(${Math.max(0.02, C.k(t, pAt, 0.5, 'out'))})`;
      lines.forEach((l, i) => { l.style.width = C.k(t, pAt + 0.3 + i * 0.08, 0.3, 'out') * [100, 94, 88, 96, 70][i] + '%'; });
      val.textContent = t < vAt ? '' : C.count(p.value || '160 Mrd. $', C.k(t, vAt, 0.8, 'out'));
      popIn(seal, t, sAt, -12);
      dsvg.style.opacity = C.k(t, dAt, 0.15);
      const kb = C.k(t, dAt, 1.0, 'out'), share = p.share ?? 0.985;
      big.setAttribute('stroke-dasharray', `${CIRC * share * kb} ${CIRC}`);
      const ks = C.k(t, l2At - 0.2, 0.4, 'out');
      small.setAttribute('stroke-dasharray', `${CIRC * (1 - share) * ks} ${CIRC}`);
      small.setAttribute('stroke-dashoffset', -CIRC * share);
      dl.style.opacity = C.k(t, dAt + 0.6, 0.2);
      popIn(L1, t, l1At, -2); popIn(L2, t, l2At, 2); if (L3) popIn(L3, t, l3At, -2);
      if (t > l2At) small.setAttribute('stroke-width', DS + 10 + 4 * Math.sin(t * 8));
      F.fin(t);
    };
  };

  // --------------------------------------------------------------- trIndex ---
  // "Index fund" card: a money bag with the amount drops into a glowing
  // fund box; from it an index line draws upward with a ticker label;
  // a struck "single stocks" chip contrasts; a quote note pops in.
  S.trIndex = (st, p, ctx) => {
    const F = hookFrame(st, p, ctx, { tag: p.tag || 'ERBE', SH: 560, tagBg: '#1fae5b', dot: '#c8ffe0', pulse: '200,255,224', bg: 'radial-gradient(circle at 70% 30%, #133022, #121619 65%)' });
    const { stage, W, SH } = F;
    const bag = C.h('div', { style: { position: 'absolute', left: '50px', top: '30px', textAlign: 'center', zIndex: 4, opacity: 0 } }, stage);
    C.h('div', { style: { fontSize: '120px', lineHeight: 1 } }, bag, '💰');
    const bv = C.h('div', { style: { fontSize: '40px', fontWeight: 900, color: '#ffd34d', textShadow: '0 0 18px rgba(255,211,77,.6)', whiteSpace: 'nowrap', fontVariantNumeric: 'tabular-nums' } }, bag, '');
    const who = p.who ? C.h('div', { style: { fontSize: '24px', fontWeight: 800, color: 'rgba(255,255,255,.7)', whiteSpace: 'nowrap' } }, bag, p.who) : null;
    const box = C.h('div', { class: 'ctr', style: { position: 'absolute', left: '40px', top: '300px', width: '260px', height: '120px', borderRadius: '22px', background: 'linear-gradient(135deg,#1fae5b,#0d6b38)', color: '#fff', fontSize: '30px', fontWeight: 900, justifyContent: 'center', textAlign: 'center', lineHeight: 1.1, boxShadow: '0 0 40px rgba(31,174,91,.45)', zIndex: 3, opacity: 0, padding: '0 10px', boxSizing: 'border-box' } }, stage, p.fund || 'Indexfonds');
    const not = p.not ? pillEl(stage, p.not, 'rgba(255,255,255,.12)', 'rgba(255,255,255,.7)', 26, { left: '50px', top: '450px', zIndex: 3 }) : null;
    const nStrike = not ? C.h('div', { style: { position: 'absolute', left: '-4px', right: '-4px', top: '50%', height: '5px', background: RD, transform: 'scaleX(0) rotate(-4deg)', transformOrigin: '0 50%' } }, not) : null;
    // index chart
    const CX = 340, CW = W - CX - 30, CY = 50, CH = SH - 210;
    const svg = C.s('svg', { width: CW, height: CH, viewBox: `0 0 ${CW} ${CH}`, style: `position:absolute;left:${CX}px;top:${CY}px;z-index:2;overflow:visible` }, stage);
    for (let g = 1; g < 4; g++) C.s('line', { x1: 0, x2: CW, y1: CH * g / 4, y2: CH * g / 4, stroke: 'rgba(255,255,255,.07)', 'stroke-width': 2 }, svg);
    const data = p.data || [10, 12, 11, 15, 14, 18, 17, 22, 20, 26, 25, 31, 29, 36, 40];
    const mn = Math.min(...data), mx = Math.max(...data);
    const pts = data.map((v, i) => [i / (data.length - 1) * CW, CH - 10 - (v - mn) / (mx - mn) * (CH - 30)]);
    const d = 'M' + pts.map((q) => q.map((z) => z.toFixed(1)).join(' ')).join(' L');
    const area = C.s('path', { d: d + ` L${CW} ${CH} L0 ${CH} Z`, fill: '#2fd17f', opacity: 0 }, svg);
    const line = C.s('path', { d, fill: 'none', stroke: '#2fd17f', 'stroke-width': 7, 'stroke-linejoin': 'round', 'stroke-linecap': 'round', style: 'filter:drop-shadow(0 0 8px #2fd17f)' }, svg);
    const LL = pts.reduce((a, q, i) => i ? a + Math.hypot(q[0] - pts[i - 1][0], q[1] - pts[i - 1][1]) : 0, 0);
    line.setAttribute('stroke-dasharray', LL); line.setAttribute('stroke-dashoffset', LL);
    const tk = pillEl(stage, p.ticker || 'S&P 500', '#2fd17f', '#06331d', 30, { left: CX + CW - 170 + 'px', top: CY - 6 + 'px', zIndex: 4 });
    const q = p.quote ? C.h('div', { style: { position: 'absolute', left: CX + 'px', right: '30px', bottom: '24px', borderRadius: '18px', background: '#fff', padding: '12px 18px', boxSizing: 'border-box', fontSize: '26px', fontWeight: 800, color: INK, lineHeight: 1.2, zIndex: 4, opacity: 0, borderLeft: '8px solid #1fae5b' } }, stage) : null;
    if (q) q.innerHTML = T.rich(p.quote, '#1fae5b') + (p.quoteBy ? `<div style="font-size:20px;color:${GR};margin-top:4px">— ${p.quoteBy}</div>` : '');
    const bAt = 0.3, dropAt = p.dropAt ?? 1.4, cAt = dropAt + 0.5, nAt = p.notAt ?? 3.0, qAt = p.quoteAt ?? 4.2;
    ctx.cue('whoosh', bAt, 0.4); T.countSfx(ctx, p.value || '100 Mio. $', bAt + 0.2, 0.7); ctx.cue('cash', bAt + 0.9, 0.45);
    ctx.cue('whoosh', dropAt, 0.4); ctx.cue('impact', dropAt + 0.4, 0.45); ctx.cue('riser', cAt, 0.3); ctx.cue('success', cAt + 1.1, 0.4);
    if (not) { ctx.cue('pop', nAt, 0.4); ctx.cue('crack', nAt + 0.35, 0.4); } if (q) ctx.cue('pop', qAt, 0.45);
    F.cues(99, 99);
    return (t) => {
      T.enter(F.card, t);
      bag.style.opacity = C.k(t, bAt, 0.12);
      const kd = C.k(t, dropAt, 0.45, 'in');
      bag.style.transform = `translateY(${kd * 150}px) scale(${1 - kd * 0.45})`;
      if (t > dropAt + 0.45) bag.style.opacity = Math.max(0, 1 - (t - dropAt - 0.45) * 5);
      bv.textContent = C.count(p.value || '100 Mio. $', C.k(t, bAt + 0.2, 0.7, 'out'));
      box.style.opacity = C.k(t, bAt + 0.3, 0.2);
      box.style.transform = `scale(${1 + 0.12 * Math.sin(Math.PI * C.k(t, dropAt + 0.4, 0.3))})`;
      line.setAttribute('stroke-dashoffset', LL * (1 - C.k(t, cAt, 1.3, 'inOut'))); area.setAttribute('opacity', 0.14 * C.k(t, cAt + 0.6, 0.6));
      popIn(tk, t, cAt + 1.1, -2);
      if (not) { not.style.opacity = C.k(t, nAt, 0.1); nStrike.style.transform = `scaleX(${C.k(t, nAt + 0.35, 0.25, 'out')}) rotate(-4deg)`; }
      if (q) { q.style.opacity = C.k(t, qAt, 0.12); q.style.transform = `translateY(${(1 - C.k(t, qAt, 0.35, 'back')) * 30}px)`; }
      F.fin(t);
    };
  };

  // --------------------------------------------------------------- trHeirs ---
  // Family tree: avatar on top, animated connector lines grow to heir tiles
  // (portrait circle with emoji, label, count, amount counting up); each tile
  // pops in at its own time.
  S.trHeirs = (st, p, ctx) => {
    const F = hookFrame(st, p, ctx, { tag: p.tag || 'ERBEN', SH: p.stageH || 580, tagBg: '#6b4f1d', dot: '#ffe27a', pulse: '255,226,122', bg: 'radial-gradient(circle at 50% 10%, #2e2615, #15151a 62%)' });
    const { stage, W, SH } = F;
    const av = C.h('div', { class: 'ctr', style: { position: 'absolute', left: W / 2 - 55 + 'px', top: '22px', width: '110px', height: '110px', borderRadius: '50%', background: 'radial-gradient(circle at 35% 30%, #ffe8a3, #b8860b)', color: '#2b2100', fontSize: '42px', fontWeight: 900, justifyContent: 'center', zIndex: 3, boxShadow: '0 0 0 6px rgba(255,255,255,.15)', opacity: 0 } }, stage, p.initials || 'WB');
    const hs = p.heirs || [], n = hs.length, TW = (W - 40 - (n - 1) * 14) / n, TY = 230;
    const svg = C.s('svg', { width: W, height: SH, viewBox: `0 0 ${W} ${SH}`, style: 'position:absolute;left:0;top:0;z-index:1' }, stage);
    const H = hs.map((h, i) => {
      const x = 20 + i * (TW + 14), cxm = x + TW / 2;
      const ln = C.s('path', { d: `M${W / 2} 132 C ${W / 2} 180, ${cxm} 170, ${cxm} ${TY}`, fill: 'none', stroke: '#ffd34d', 'stroke-width': 5, opacity: 0.85 }, svg);
      const L = 400; ln.setAttribute('stroke-dasharray', L); ln.setAttribute('stroke-dashoffset', L);
      const el = C.h('div', { style: { position: 'absolute', left: x + 'px', top: TY + 'px', width: TW + 'px', height: SH - TY - 20 + 'px', borderRadius: '22px', background: h.hi ? 'rgba(255,211,77,.14)' : 'rgba(255,255,255,.07)', border: `3px solid ${h.hi ? '#ffd34d' : 'rgba(255,255,255,.15)'}`, boxSizing: 'border-box', textAlign: 'center', padding: '16px 6px', opacity: 0, zIndex: 2 } }, stage);
      C.h('div', { class: 'ctr', style: { width: '84px', height: '84px', margin: '0 auto', borderRadius: '50%', background: 'rgba(255,255,255,.12)', fontSize: '48px', justifyContent: 'center' } }, el, h.icon || '👤');
      C.h('div', { style: { fontSize: (h.nameSize || 26) + 'px', fontWeight: 900, color: '#fff', marginTop: '10px', lineHeight: 1.1 } }, el, h.name);
      if (h.count) C.h('div', { style: { fontSize: '22px', fontWeight: 800, color: 'rgba(255,255,255,.55)', marginTop: '4px' } }, el, h.count);
      const v = C.h('div', { style: { fontSize: (h.size || 40) + 'px', fontWeight: 900, color: '#ffd34d', marginTop: '10px', letterSpacing: '-1px', lineHeight: 1.05, textShadow: '0 0 16px rgba(255,211,77,.45)', fontVariantNumeric: 'tabular-nums' } }, el, '');
      if (h.each) C.h('div', { style: { fontSize: '22px', fontWeight: 800, color: '#ffd34d', opacity: 0.8 } }, el, h.each);
      const at = h.at ?? 0.7 + i * 0.9;
      ctx.cue('whoosh', at - 0.2, 0.3); ctx.cue('pop', at, 0.45); T.countSfx(ctx, h.value, at + 0.15, 0.6); ctx.cue('coins', at + 0.75, 0.35);
      return { ln, L, el, v, h, at };
    });
    ctx.cue('whoosh', 0.2, 0.4);
    F.cues(99, 99);
    return (t) => {
      T.enter(F.card, t);
      popIn(av, t, 0.2, 0); if (t > 0.5) av.style.transform += ` scale(${1 + 0.04 * Math.sin(t * 4)})`;
      H.forEach((z) => {
        z.ln.setAttribute('stroke-dashoffset', z.L * (1 - C.k(t, z.at - 0.35, 0.35, 'out')));
        z.el.style.opacity = C.k(t, z.at, 0.1); z.el.style.transform = `translateY(${(1 - Math.min(1, Math.max(0, C.k(t, z.at, 0.35, 'back')))) * 40}px)`;
        z.v.textContent = C.count(z.h.value, C.k(t, z.at + 0.15, 0.6, 'out'));
        if (z.h.hi && t > z.at + 0.8) z.el.style.boxShadow = `0 0 ${16 + 10 * Math.sin(t * 5)}px rgba(255,211,77,.4)`;
      });
      F.fin(t);
    };
  };

  // --------------------------------------------------------------- trCrowd ---
  // Staff payout: a grid of little people (CSS head + body) light up gold
  // one after another, each with a "+100k" pop; a big counter shows the
  // per-person amount and a condition pill appears.
  S.trCrowd = (st, p, ctx) => {
    const F = hookFrame(st, p, ctx, { tag: p.tag || 'MITARBEITER', SH: 560, tagBg: '#1fae5b', dot: '#c8ffe0', pulse: '200,255,224', bg: 'radial-gradient(circle at 50% 30%, #17301f, #121619 65%)' });
    const { stage, W } = F;
    const N = p.count || 24, COLS = 8, CW = (W - 60) / COLS, RH = 108;
    const ppl = [...Array(N)].map((_, i) => {
      const x = 30 + (i % COLS) * CW, y = 24 + Math.floor(i / COLS) * RH;
      const g = C.h('div', { style: { position: 'absolute', left: x + CW / 2 - 28 + 'px', top: y + 'px', width: '56px', height: '92px', zIndex: 2, opacity: 0 } }, stage);
      const head = C.h('div', { style: { position: 'absolute', left: '14px', top: 0, width: '28px', height: '28px', borderRadius: '50%', background: '#5b636e' } }, g);
      const body = C.h('div', { style: { position: 'absolute', left: '4px', top: '32px', width: '48px', height: '52px', borderRadius: '24px 24px 10px 10px', background: '#5b636e' } }, g);
      const tag = C.h('div', { style: { position: 'absolute', left: '-14px', top: '-28px', width: '84px', textAlign: 'center', fontSize: '20px', fontWeight: 900, color: '#2fd17f', opacity: 0, whiteSpace: 'nowrap' } }, g, p.tagText || '+100k $');
      return { g, head, body, tag, at: (p.startAt ?? 0.6) + (i * (p.step ?? 0.09)) };
    });
    const big = C.h('div', { style: { position: 'absolute', left: 0, right: 0, top: 24 + Math.ceil(N / COLS) * RH + 6 + 'px', textAlign: 'center', fontSize: '84px', fontWeight: 900, color: '#ffd34d', letterSpacing: '-2px', textShadow: '0 0 24px rgba(255,211,77,.5)', opacity: 0, zIndex: 3, fontVariantNumeric: 'tabular-nums' } }, stage, '');
    const bl = C.h('div', { style: { position: 'absolute', left: 0, right: 0, top: 24 + Math.ceil(N / COLS) * RH + 104 + 'px', textAlign: 'center', fontSize: '28px', fontWeight: 800, color: 'rgba(255,255,255,.75)', opacity: 0, zIndex: 3 } }, stage, p.bigLabel || 'pro Mitarbeiter');
    const cond = p.cond ? pillEl(stage, p.cond, '#2fd17f', '#06331d', 28, { left: W / 2 - 160 + 'px', bottom: '22px', boxShadow: '0 0 24px rgba(47,209,127,.5)' }) : null;
    const last = ppl.length ? ppl[ppl.length - 1].at : 1, bAt = p.bigAt ?? last + 0.3, cAt = bAt + 1.1;
    ppl.forEach((q, i) => { if (i % 3 === 0) ctx.cue('coins', q.at, 0.25); else ctx.cue('tick', q.at, 0.2); });
    T.countSfx(ctx, p.value || '100.000 $', bAt, 0.7); ctx.cue('cash', bAt + 0.75, 0.5); if (cond) ctx.cue('success', cAt, 0.4);
    F.cues(99, 99);
    return (t) => {
      T.enter(F.card, t);
      ppl.forEach((q) => {
        q.g.style.opacity = C.k(t, 0.2, 0.3);
        const on = t > q.at, col = on ? '#ffd34d' : '#5b636e';
        q.head.style.background = col; q.body.style.background = col;
        q.g.style.transform = `translateY(${on ? -8 * Math.sin(Math.PI * C.k(t, q.at, 0.3)) : 0}px)`;
        q.g.style.filter = on ? 'drop-shadow(0 0 8px rgba(255,211,77,.6))' : 'none';
        const tt = t - q.at; q.tag.style.opacity = tt < 0 ? 0 : Math.max(0, 1 - tt / 1.2); q.tag.style.transform = `translateY(${tt < 0 ? 0 : -tt * 20}px)`;
      });
      big.style.opacity = C.k(t, bAt, 0.12); big.textContent = C.count(p.value || '100.000 $', C.k(t, bAt, 0.7, 'out'));
      big.style.transform = `scale(${0.8 + 0.2 * C.k(t, bAt, 0.4, 'back')})`;
      bl.style.opacity = C.k(t, bAt + 0.3, 0.2);
      if (cond) popIn(cond, t, cAt, -2);
      F.fin(t);
    };
  };

  // -------------------------------------------------------------- trSliver ---
  // Proportion re-hook: a huge bar (whole fortune) fills; a tiny gold sliver
  // at its start is then magnified by a lens that zooms in and reveals the
  // small amount; percent badge slams in.
  S.trSliver = (st, p, ctx) => {
    const F = hookFrame(st, p, ctx, { tag: p.tag || 'GRÖSSENVERHÄLTNIS', SH: 520, tagBg: RD, dot: '#ffd0cc', pulse: '255,208,204', bg: 'radial-gradient(circle at 30% 70%, #301818, #15151a 62%)' });
    const { stage, W } = F;
    const BX = 36, BW = W - 72, BY = 70, BH = 110;
    const bl = C.h('div', { style: { position: 'absolute', left: BX + 'px', top: BY - 50 + 'px', fontSize: '28px', fontWeight: 900, color: 'rgba(255,255,255,.8)', opacity: 0 } }, stage, p.totalLabel || 'Gesamtvermögen');
    const track = C.h('div', { style: { position: 'absolute', left: BX + 'px', top: BY + 'px', width: BW + 'px', height: BH + 'px', borderRadius: '18px', background: 'rgba(255,255,255,.07)', overflow: 'hidden', zIndex: 2 } }, stage);
    const fill = C.h('div', { style: { position: 'absolute', left: 0, top: 0, bottom: 0, width: '0%', background: `linear-gradient(90deg, ${p.bigColor || '#2f6bff'}, #6f9bff)` } }, track);
    const tv = C.h('div', { style: { position: 'absolute', right: '22px', top: '22px', fontSize: '60px', fontWeight: 900, color: '#fff', letterSpacing: '-2px', fontVariantNumeric: 'tabular-nums', zIndex: 3 } }, track, '');
    const sl = C.h('div', { style: { position: 'absolute', left: BX + 'px', top: BY + 'px', width: '3px', height: BH + 'px', background: '#ffd34d', zIndex: 3, opacity: 0, boxShadow: '0 0 10px #ffd34d' } }, stage);
    // lens
    const LR = 118, LX = 130, LY = 212;
    const lens = C.h('div', { style: { position: 'absolute', left: LX + 'px', top: LY + 'px', width: 2 * LR + 'px', height: 2 * LR + 'px', borderRadius: '50%', border: '10px solid #e7e9ee', boxSizing: 'border-box', background: 'radial-gradient(circle, #2a2410, #15130b)', overflow: 'hidden', zIndex: 4, opacity: 0, boxShadow: '0 16px 40px rgba(0,0,0,.6), inset 0 0 30px rgba(255,255,255,.08)' } }, stage);
    const lgold = C.h('div', { style: { position: 'absolute', left: 0, top: '40px', bottom: '40px', width: '0px', background: 'linear-gradient(90deg,#ffd34d,#f0b400)', boxShadow: '0 0 20px #ffd34d' } }, lens);
    C.h('div', { style: { position: 'absolute', left: '150px', top: '40px', bottom: '40px', right: 0, background: 'linear-gradient(90deg,#2f6bff,#3d76ff)' } }, lens);
    const lv = C.h('div', { class: 'ctr', style: { position: 'absolute', left: 0, right: 0, top: 0, bottom: 0, justifyContent: 'center', flexDirection: 'column', fontSize: '38px', fontWeight: 900, color: '#fff', textShadow: '0 2px 10px rgba(0,0,0,.8)', textAlign: 'center', lineHeight: 1.05, opacity: 0 } }, lens);
    lv.style.background = 'rgba(10,10,14,.55)';
    lv.innerHTML = `<div style="color:#ffd34d">${p.small || '≈ 190 Mio. $'}</div><div style="font-size:22px;color:#fff;margin-top:6px">${p.smallLabel || 'Familie + Mitarbeiter'}</div>`;
    const handle = C.h('div', { style: { position: 'absolute', left: LX + 2 * LR - 30 + 'px', top: LY + 2 * LR - 30 + 'px', width: '30px', height: '70px', borderRadius: '17px', background: 'linear-gradient(90deg,#8a8f99,#c9ccd3)', transform: 'rotate(-45deg)', transformOrigin: '50% 0', zIndex: 3, opacity: 0 } }, stage);
    const link = C.s('svg', { width: W, height: 520, style: 'position:absolute;left:0;top:0;z-index:3;pointer-events:none' }, stage);
    const ln = C.s('path', { d: `M${BX + 2} ${BY + BH} L${LX + LR - 60} ${LY + 12}`, stroke: '#ffd34d', 'stroke-width': 3, 'stroke-dasharray': '8 8', fill: 'none', opacity: 0 }, link);
    const badge = pillEl(stage, p.badge || 'nur ≈ 0,1 %', RD, '#fff', 64, { left: LX + 2 * LR + 70 + 'px', top: LY + 50 + 'px', boxShadow: '0 12px 34px rgba(229,57,47,.55)', padding: '12px 26px' });
    const bsub = C.h('div', { style: { position: 'absolute', left: LX + 2 * LR + 74 + 'px', top: LY + 160 + 'px', fontSize: '28px', fontWeight: 800, color: 'rgba(255,255,255,.75)', lineHeight: 1.25, opacity: 0, width: W - (LX + 2 * LR + 74) - 30 + 'px' } }, stage);
    bsub.innerHTML = T.rich(p.badgeSub || 'des *Vermögens*', '#ffd34d');
    const fAt = 0.3, sAt = 1.6, lAt = p.lensAt ?? 2.0, bAt = p.badgeAt ?? 3.0;
    ctx.cue('riser', fAt, 0.3); T.countSfx(ctx, p.total || '160 Mrd. $', fAt, 1.0); ctx.cue('blip', sAt, 0.4);
    ctx.cue('whoosh', lAt, 0.45); ctx.cue('shine', lAt + 0.5, 0.4); ctx.cue('impact', bAt, 0.5); ctx.cue('downer', bAt + 0.3, 0.4);
    F.cues(bAt + 1.0, bAt + 1.6);
    return (t) => {
      T.enter(F.card, t);
      bl.style.opacity = C.k(t, fAt, 0.2);
      fill.style.width = C.k(t, fAt, 1.1, 'inOut') * 100 + '%';
      tv.textContent = C.count(p.total || '160 Mrd. $', C.k(t, fAt, 1.0, 'out'));
      sl.style.opacity = t > sAt ? 0.6 + 0.4 * Math.sin(t * 9) : 0;
      if (t > sAt) fill.style.left = '3px';
      const kl = C.k(t, lAt, 0.45, 'back');
      lens.style.opacity = C.k(t, lAt, 0.1); handle.style.opacity = C.k(t, lAt, 0.1);
      lens.style.transform = `scale(${Math.max(0, kl)})`; handle.style.transform = `rotate(-45deg) scale(${Math.max(0, kl)})`;
      ln.setAttribute('opacity', C.k(t, lAt + 0.2, 0.2) * 0.9);
      lgold.style.width = C.k(t, lAt + 0.4, 0.5, 'out') * 150 + 'px';
      lv.style.opacity = C.k(t, lAt + 0.7, 0.2);
      popIn(badge, t, bAt, -3); bsub.style.opacity = C.k(t, bAt + 0.35, 0.2);
      F.fin(t);
    };
  };

  // ---------------------------------------------------------------- trFlow ---
  // Money flow: source box (shares) counts its value, a stream of coins /
  // share icons travels along an arc into a glowing foundation building;
  // the foundation's counter fills; label pill.
  S.trFlow = (st, p, ctx) => {
    const F = hookFrame(st, p, ctx, { tag: p.tag || 'STIFTUNG', SH: 540, tagBg: '#2f6bff', dot: '#cfe0ff', pulse: '207,224,255', bg: 'radial-gradient(circle at 75% 40%, #16224a, #121521 65%)' });
    const { stage, W } = F;
    const box = (x, icon, name, sub, col) => {
      const el = C.h('div', { style: { position: 'absolute', left: x + 'px', top: '40px', width: '300px', height: '330px', borderRadius: '26px', background: 'rgba(255,255,255,.07)', border: `3px solid ${col}`, textAlign: 'center', boxSizing: 'border-box', padding: '22px 10px', zIndex: 2, opacity: 0 } }, stage);
      C.h('div', { style: { fontSize: '100px', lineHeight: 1.05 } }, el, icon);
      C.h('div', { style: { fontSize: '30px', fontWeight: 900, color: '#fff', marginTop: '10px', lineHeight: 1.1 } }, el, name);
      C.h('div', { style: { fontSize: '22px', fontWeight: 800, color: 'rgba(255,255,255,.55)', marginTop: '4px' } }, el, sub);
      const v = C.h('div', { style: { fontSize: '44px', fontWeight: 900, color: col, marginTop: '12px', letterSpacing: '-1px', fontVariantNumeric: 'tabular-nums', whiteSpace: 'nowrap' } }, el, '');
      return { el, v };
    };
    const A = box(30, p.fromIcon || '📜', p.from || 'Berkshire-Aktien', p.fromSub || 'Klasse A & B', '#ffd34d');
    const Bx = box(W - 330, p.toIcon || '🏛️', p.to || 'Buffett Family Foundation', p.toSub || 'neue Stiftung', '#6f9bff');
    const x0 = 330, x1 = W - 330, yA = 190;
    const svg = C.s('svg', { width: W, height: 540, style: 'position:absolute;left:0;top:0;z-index:1' }, stage);
    const path = C.s('path', { d: `M${x0} ${yA} Q ${W / 2} ${yA - 160} ${x1} ${yA}`, fill: 'none', stroke: 'rgba(111,155,255,.35)', 'stroke-width': 6, 'stroke-dasharray': '10 12' }, svg);
    const NC = 9;
    const coins = [...Array(NC)].map(() => C.h('div', { style: { position: 'absolute', left: 0, top: 0, fontSize: '40px', zIndex: 3, opacity: 0 } }, stage, p.coin || '💵'));
    const lab = pillEl(stage, p.label || '≈ 99,9 % des Vermögens', '#2f6bff', '#fff', 36, { left: W / 2 - 220 + 'px', top: '400px', boxShadow: '0 0 30px rgba(47,107,255,.6)', padding: '10px 24px' });
    const lab2 = p.label2 ? pillEl(stage, p.label2, 'rgba(255,255,255,.12)', '#fff', 26, { left: W / 2 - 200 + 'px', top: '475px' }) : null;
    const aAt = 0.3, flowAt = 1.4, flowDur = p.flowDur ?? 2.2, lAt = flowAt + flowDur + 0.2;
    ctx.cue('whoosh', aAt, 0.4); T.countSfx(ctx, p.value || '160 Mrd. $', aAt + 0.2, 0.8); ctx.cue('whoosh', aAt + 0.4, 0.4);
    for (let i = 0; i < NC; i++) ctx.cue(i % 2 ? 'coins' : 'tick', flowAt + i * flowDur / NC + 0.6, 0.25);
    ctx.cue('success', lAt - 0.1, 0.45); ctx.cue('pop', lAt, 0.45); if (lab2) ctx.cue('pop', lAt + 0.7, 0.4);
    F.cues(99, 99);
    const q = (u) => { const a = 1 - u; return [a * a * x0 + 2 * a * u * W / 2 + u * u * x1, a * a * yA + 2 * a * u * (yA - 160) + u * u * yA]; };
    return (t) => {
      T.enter(F.card, t);
      A.el.style.opacity = C.k(t, aAt, 0.15); Bx.el.style.opacity = C.k(t, aAt + 0.4, 0.15);
      const drain = C.k(t, flowAt, flowDur + 0.6, 'linear');
      A.v.textContent = drain >= 1 ? (p.fromEnd || '→ Stiftung') : C.count(p.value || '160 Mrd. $', C.k(t, aAt + 0.2, 0.8, 'out') * (1 - drain));
      Bx.v.textContent = C.count(p.value || '160 Mrd. $', drain);
      path.setAttribute('stroke-dashoffset', -t * 40);
      coins.forEach((c, i) => {
        const u = (t - flowAt - i * flowDur / NC) / 0.8;
        if (u < 0 || u > 1 || t > flowAt + flowDur + 0.8) { c.style.opacity = 0; return; }
        const [x, y] = q(u); c.style.opacity = 1; c.style.transform = `translate(${x - 20}px, ${y - 24}px) rotate(${u * 360}deg)`;
      });
      const glow = C.k(t, flowAt + 0.6, flowDur);
      Bx.el.style.boxShadow = `0 0 ${glow * (30 + 8 * Math.sin(t * 6))}px rgba(111,155,255,.7)`;
      popIn(lab, t, lAt, -2); if (lab2) popIn(lab2, t, lAt + 0.7, 1);
      F.fin(t);
    };
  };

  // -------------------------------------------------------------- trDiverge ---
  // Divergence hook: two dark panels side by side. Left stock rockets (green
  // line draws up, value counts), right stock slides down and pierces a
  // dashed support level that flashes; a lightning "VS" sits between them.
  S.trDiverge = (st, p, ctx) => {
    const F = hookFrame(st, p, ctx, { tag: p.tag || 'DIVERGENZ', SH: p.stageH || 560, tagBg: RD, dot: '#ffd0cc', pulse: '255,208,204', bg: 'linear-gradient(90deg,#10261a 0%,#16181d 50%,#2a1214 100%)' });
    const { stage, W, SH } = F;
    const PW = (W - 90) / 2;
    const side = (sd, x, at, up) => {
      const col = up ? '#2fd17f' : '#ff5b4f';
      const g = C.h('div', { style: { position: 'absolute', left: x + 'px', top: '24px', width: PW + 'px', height: SH - 48 + 'px', opacity: 0, zIndex: 2 } }, g0);
      const hd = C.h('div', { class: 'ctr', style: { gap: '14px', justifyContent: 'flex-start' } }, g);
      C.chip(sd.brand, 64, hd);
      const tt = C.h('div', {}, hd);
      C.h('div', { style: { fontSize: '32px', fontWeight: 900, color: '#fff', lineHeight: 1 } }, tt, sd.name);
      C.h('div', { style: { fontSize: '21px', fontWeight: 700, color: 'rgba(255,255,255,.55)', marginTop: '4px', whiteSpace: 'nowrap' } }, tt, sd.sub || '');
      const CH = SH - 250, CY = 100;
      const svg = C.s('svg', { width: PW, height: CH, viewBox: `0 0 ${PW} ${CH}`, style: `position:absolute;left:0;top:${CY}px;overflow:visible` }, g);
      const data = sd.data || (up ? [5, 6, 5, 7, 6, 7, 6, 8, 12, 15, 17] : [15, 14, 15, 13, 12, 13, 11, 10, 9, 7, 5]);
      const mn = Math.min(...data), mx = Math.max(...data);
      const pts = data.map((v, i) => [i / (data.length - 1) * (PW - 10), CH - 8 - (v - mn) / (mx - mn) * (CH - 16)]);
      const d = 'M' + pts.map((q) => q.map((z) => z.toFixed(1)).join(' ')).join(' L');
      C.s('path', { d: d + ` L${PW - 10} ${CH} L0 ${CH} Z`, fill: col, opacity: 0.12 }, svg);
      const line = C.s('path', { d, fill: 'none', stroke: col, 'stroke-width': 7, 'stroke-linejoin': 'round', 'stroke-linecap': 'round', style: `filter:drop-shadow(0 0 8px ${col})` }, svg);
      const L = pts.reduce((a, q, i) => i ? a + Math.hypot(q[0] - pts[i - 1][0], q[1] - pts[i - 1][1]) : 0, 0);
      line.setAttribute('stroke-dasharray', L); line.setAttribute('stroke-dashoffset', L);
      const last = pts[pts.length - 1];
      const dot = C.s('circle', { cx: last[0], cy: last[1], r: 11, fill: col, opacity: 0 }, svg);
      let lvl = null, lvlLab = null;
      if (sd.level) {
        const ly = CY + CH * (sd.levelY ?? 0.62);
        lvl = C.h('div', { style: { position: 'absolute', left: 0, right: '6px', top: ly + 'px', borderTop: '4px dashed #ffd34d', opacity: 0 } }, g);
        lvlLab = pillEl(g, sd.level, '#ffd34d', '#2b2100', 24, { right: '6px', top: ly - 46 + 'px' });
      }
      const v = C.h('div', { style: { position: 'absolute', left: 0, bottom: '6px', fontSize: (sd.size || 64) + 'px', fontWeight: 900, color: col, letterSpacing: '-2px', textShadow: `0 0 24px ${col}99`, whiteSpace: 'nowrap', fontVariantNumeric: 'tabular-nums' } }, g, '');
      ctx.cue('whoosh', at, 0.4); ctx.cue(up ? 'riser' : 'downer', at + 0.3, 0.4); T.countSfx(ctx, sd.value, at + 0.5, 0.8); ctx.cue(up ? 'success' : 'alert', at + 1.4, 0.45);
      if (lvl) { ctx.cue('crack', at + 1.25, 0.5); ctx.cue('impact', at + 1.3, 0.5); }
      return { g, line, L, dot, v, sd, at, lvl, lvlLab, up };
    };
    const g0 = stage;
    const A = side(p.sideL, 30, p.leftAt ?? 0.4, true), Bs = side(p.sideR, W - 30 - PW, p.rightAt ?? 2.2, false);
    const vs = C.h('div', { class: 'ctr', style: { position: 'absolute', left: W / 2 - 40 + 'px', top: SH / 2 - 60 + 'px', width: '80px', height: '120px', justifyContent: 'center', fontSize: '84px', zIndex: 3, opacity: 0, filter: 'drop-shadow(0 0 18px #ffd34d)' } }, stage, '⚡');
    const vsAt = (p.rightAt ?? 2.2) - 0.3; ctx.cue('shine', vsAt, 0.4);
    const q = p.question ? pillEl(stage, p.question, '#ffd34d', '#2b2100', 36, { left: W / 2 - (p.qW ?? 220) + 'px', top: SH / 2 - 30 + 'px', zIndex: 5, boxShadow: '0 0 40px rgba(255,211,77,.7)', padding: '10px 24px' }) : null;
    const qAt = p.questionAt ?? Bs.at + 2.2; if (q) { ctx.cue('impact', qAt, 0.5); }
    F.cues(qAt + 0.7, qAt + 1.3);
    return (t) => {
      T.enter(F.card, t);
      [A, Bs].forEach((z) => {
        z.g.style.opacity = C.k(t, z.at, 0.15);
        z.line.setAttribute('stroke-dashoffset', z.L * (1 - C.k(t, z.at + 0.2, 1.2, 'inOut')));
        z.dot.setAttribute('opacity', t > z.at + 1.4 ? 0.6 + 0.4 * Math.sin(t * 8) : 0);
        z.v.textContent = C.count(z.sd.value, C.k(t, z.at + 0.5, 0.8, 'out'));
        z.v.style.opacity = C.k(t, z.at + 0.5, 0.1);
        if (z.lvl) {
          z.lvl.style.opacity = C.k(t, z.at, 0.2);
          popIn(z.lvlLab, t, z.at + 0.1, 0);
          if (t > z.at + 1.25) { const fl = Math.sin(t * 14) > 0; z.lvl.style.borderTopColor = fl ? '#ff5b4f' : '#ffd34d'; }
        }
      });
      vs.style.opacity = C.k(t, vsAt, 0.12); vs.style.transform = `scale(${0.8 + 0.25 * Math.abs(Math.sin(t * 5))})`;
      if (q) { popIn(q, t, qAt, -3); if (t > qAt) q.style.transform += ` scale(${1 + 0.03 * Math.sin(t * 7)})`; }
      F.extraShake = t > Bs.at + 1.25 && t < Bs.at + 1.6 ? Math.sin(t * 90) * 7 : 0;
      F.fin(t);
    };
  };

  // --------------------------------------------------------------- trLevel ---
  // Support level drama: a price line draws down onto a glowing horizontal
  // level; the price dot sits on it pulsing; then the path forks: a green
  // arrow up to the resistance, a red arrow down to the next target.
  S.trLevel = (st, p, ctx) => {
    const F = hookFrame(st, p, ctx, { tag: p.tag || 'CHART', SH: p.stageH || 560, tagBg: '#ffb000', dot: '#fff3c4', pulse: '255,243,196', bg: 'radial-gradient(circle at 50% 50%, #2a2410, #15151a 65%)' });
    const { stage, W, SH } = F;
    const lo = p.lo ?? 160, hi = p.hi ?? 200, X0 = 100, X1 = p.forkX ?? 520;
    const Y = (v) => 30 + (hi - v) / (hi - lo) * (SH - 60);
    (p.grid || []).forEach((g) => {
      C.h('div', { style: { position: 'absolute', left: '90px', right: '20px', top: Y(g) + 'px', height: '2px', background: 'rgba(255,255,255,.06)' } }, stage);
      C.h('div', { style: { position: 'absolute', left: '16px', top: Y(g) - 15 + 'px', fontSize: '24px', fontWeight: 800, color: '#6a7079' } }, stage, g + ' €');
    });
    const ly = Y(p.level);
    const band = C.h('div', { style: { position: 'absolute', left: '90px', right: '20px', top: ly - 14 + 'px', height: '28px', background: 'linear-gradient(180deg,transparent,rgba(255,211,77,.25),transparent)', opacity: 0 } }, stage);
    const lvl = C.h('div', { style: { position: 'absolute', left: '90px', right: '20px', top: ly + 'px', borderTop: '5px solid #ffd34d', boxShadow: '0 0 18px #ffd34d', opacity: 0, transformOrigin: '0 0', zIndex: 2 } }, stage);
    const lvlLab = pillEl(stage, p.levelLabel || p.level + ' €', '#ffd34d', '#2b2100', 34, { left: '100px', top: ly + 14 + 'px', boxShadow: '0 0 24px rgba(255,211,77,.5)' });
    const data = p.data || [196, 192, 194, 189, 190, 186, 188, 184, 185, 181, p.level];
    const pts = data.map((v, i) => [X0 + i / (data.length - 1) * (X1 - X0), Y(v)]);
    const svg = C.s('svg', { width: W, height: SH, viewBox: `0 0 ${W} ${SH}`, style: 'position:absolute;left:0;top:0;z-index:3;overflow:visible' }, stage);
    const d = 'M' + pts.map((q) => q.map((z) => z.toFixed(1)).join(' ')).join(' L');
    const line = C.s('path', { d, fill: 'none', stroke: '#e7e9ee', 'stroke-width': 6, 'stroke-linejoin': 'round', 'stroke-linecap': 'round' }, svg);
    const L = pts.reduce((a, q, i) => i ? a + Math.hypot(q[0] - pts[i - 1][0], q[1] - pts[i - 1][1]) : 0, 0);
    line.setAttribute('stroke-dasharray', L); line.setAttribute('stroke-dashoffset', L);
    const [ex, ey] = pts[pts.length - 1];
    const dot = C.s('circle', { cx: ex, cy: ey, r: 14, fill: '#fff', opacity: 0 }, svg);
    const ring = C.s('circle', { cx: ex, cy: ey, r: 14, fill: 'none', stroke: '#ffd34d', 'stroke-width': 4, opacity: 0 }, svg);
    const now = p.now ? pillEl(stage, p.now, '#fff', INK, 30, { left: ex - 90 + 'px', top: ey - 80 + 'px' }) : null;
    const arrow = (to, col) => {
      const tx = W - 150, ty = Y(to);
      const path = C.s('path', { d: `M${ex + 16} ${ey} C ${ex + 120} ${ey}, ${tx - 120} ${ty}, ${tx} ${ty}`, fill: 'none', stroke: col, 'stroke-width': 9, 'stroke-linecap': 'round', style: `filter:drop-shadow(0 0 10px ${col})` }, svg);
      const PL = 500; path.setAttribute('stroke-dasharray', PL); path.setAttribute('stroke-dashoffset', PL);
      const hd = C.s('circle', { cx: tx, cy: ty, r: 12, fill: col, opacity: 0 }, svg);
      return { path, PL, hd, tx, ty };
    };
    const U = arrow(p.up.value, '#2fd17f'), Dn = arrow(p.down.value, '#ff5b4f');
    const lab = (o, A, col, fg) => {
      const el = C.h('div', { style: { position: 'absolute', right: '20px', top: (A.ty < ly ? A.ty - 96 : A.ty + 18) + 'px', textAlign: 'right', zIndex: 4, opacity: 0 } }, stage);
      C.h('div', { style: { display: 'inline-block', padding: '6px 16px', borderRadius: '12px', background: col, color: fg, fontSize: '34px', fontWeight: 900, whiteSpace: 'nowrap' } }, el, o.label);
      if (o.sub) C.h('div', { style: { fontSize: '22px', fontWeight: 800, color: 'rgba(255,255,255,.75)', marginTop: '4px', whiteSpace: 'nowrap' } }, el, o.sub);
      return el;
    };
    const UL = lab(p.up, U, '#2fd17f', '#06331d'), DL = lab(p.down, Dn, '#ff5b4f', '#fff');
    const lAt = 0.3, dAt = 0.6, hitAt = dAt + 1.4, uAt = p.upAt ?? 3.0, dnAt = p.downAt ?? 4.4;
    ctx.cue('whoosh', lAt, 0.4); ctx.cue('downer', dAt, 0.4); for (let s = 0; s < 1.3; s += 0.15) ctx.cue('tick', dAt + s, 0.2); ctx.cue('impact', hitAt, 0.55); ctx.cue('alert', hitAt + 0.3, 0.4);
    if (now) ctx.cue('pop', hitAt + 0.5, 0.4);
    ctx.cue('riser', uAt, 0.35); ctx.cue('success', uAt + 0.6, 0.45); ctx.cue('downer', dnAt, 0.45); ctx.cue('crack', dnAt + 0.6, 0.45);
    F.cues(dnAt + 1.2, dnAt + 1.8);
    return (t) => {
      T.enter(F.card, t);
      lvl.style.opacity = C.k(t, lAt, 0.1); lvl.style.transform = `scaleX(${C.k(t, lAt, 0.5, 'out')})`; band.style.opacity = C.k(t, lAt + 0.3, 0.3) * (0.7 + 0.3 * Math.sin(t * 6));
      popIn(lvlLab, t, lAt + 0.3, -2);
      line.setAttribute('stroke-dashoffset', L * (1 - C.k(t, dAt, 1.4, 'inOut')));
      dot.setAttribute('opacity', C.k(t, hitAt, 0.1));
      const ph = ((t - hitAt) * 1.5) % 1; ring.setAttribute('opacity', t > hitAt ? 1 - ph : 0); ring.setAttribute('r', 14 + ph * 34);
      if (now) popIn(now, t, hitAt + 0.5, 0);
      U.path.setAttribute('stroke-dashoffset', U.PL * (1 - C.k(t, uAt, 0.6, 'out'))); U.hd.setAttribute('opacity', C.k(t, uAt + 0.5, 0.1)); UL.style.opacity = C.k(t, uAt + 0.55, 0.15);
      Dn.path.setAttribute('stroke-dashoffset', Dn.PL * (1 - C.k(t, dnAt, 0.6, 'out'))); Dn.hd.setAttribute('opacity', C.k(t, dnAt + 0.5, 0.1)); DL.style.opacity = C.k(t, dnAt + 0.55, 0.15);
      F.extraShake = t > hitAt && t < hitAt + 0.25 ? Math.sin(t * 90) * 6 : 0;
      F.fin(t);
    };
  };

  // ---------------------------------------------------------------- trSpot ---
  // Flexible spotlight card: big animated icon (emoji or brand chip) with
  // rings, a label, a big counting value and pills that pop in. Modes:
  // pulse, shake, bounce, siren (red flashing stage), clock (ticking).
  S.trSpot = (st, p, ctx) => {
    const tone = p.tone || 'red', TC = { red: ['#ff5b4f', '#2a1214', RD], green: ['#2fd17f', '#10261a', '#1fae5b'], gold: ['#ffd34d', '#2a2410', '#b8860b'], blue: ['#6f9bff', '#16224a', '#2f6bff'] }[tone];
    const F = hookFrame(st, p, ctx, { tag: p.tag || 'ACHTUNG', SH: p.stageH || 520, tagBg: TC[2], dot: '#fff', pulse: '255,255,255', bg: `radial-gradient(circle at 50% 35%, ${TC[1]}, #121418 70%)` });
    const { stage, W, SH } = F;
    const flash = C.h('div', { style: { position: 'absolute', inset: 0, background: `radial-gradient(circle at 50% 35%, ${TC[0]}55, transparent 60%)`, opacity: 0 } }, stage);
    const IY = p.iconY ?? 40, IS = p.iconSize ?? 170;
    const rings = [0, 1, 2].map(() => C.h('div', { style: { position: 'absolute', left: W / 2 - IS / 2 + 'px', top: IY + 'px', width: IS + 'px', height: IS + 'px', borderRadius: '50%', border: `4px solid ${TC[0]}`, opacity: 0 } }, stage));
    const ic = C.h('div', { class: 'ctr', style: { position: 'absolute', left: W / 2 - IS / 2 + 'px', top: IY + 'px', width: IS + 'px', height: IS + 'px', justifyContent: 'center', fontSize: IS * 0.78 + 'px', lineHeight: 1, zIndex: 2, opacity: 0 } }, stage);
    if (p.brand) { const c = C.chip(p.brand, IS * 0.9, ic); } else ic.textContent = p.icon || '⚠️';
    const lb = p.label ? C.h('div', { style: { position: 'absolute', left: '20px', right: '20px', top: IY + IS + 16 + 'px', textAlign: 'center', fontSize: (p.labelSize || 32) + 'px', fontWeight: 800, color: 'rgba(255,255,255,.8)', opacity: 0, zIndex: 2 } }, stage) : null;
    if (lb) lb.innerHTML = T.rich(p.label, TC[0]);
    const vv = p.value ? C.h('div', { style: { position: 'absolute', left: 0, right: 0, top: IY + IS + (p.label ? 62 : 16) + 'px', textAlign: 'center', fontSize: (p.valueSize || 104) + 'px', fontWeight: 900, color: TC[0], letterSpacing: '-3px', lineHeight: 1, textShadow: `0 0 30px ${TC[0]}88`, whiteSpace: 'nowrap', fontVariantNumeric: 'tabular-nums', zIndex: 2, opacity: 0 } }, stage, '') : null;
    const pills = (p.pills || []).map((q, i) => {
      const o = typeof q === 'string' ? { text: q } : q;
      const pc = { red: [RD, '#fff'], green: ['#2fd17f', '#06331d'], gold: ['#ffd34d', '#2b2100'], blue: ['#2f6bff', '#fff'], dark: ['rgba(255,255,255,.14)', '#fff'] }[o.tone || 'dark'];
      return { el: pillEl(stage, o.text, pc[0], pc[1], o.size || 30, { position: 'relative', display: 'inline-block', margin: '6px 8px' }), at: o.at };
    });
    const row = C.h('div', { style: { position: 'absolute', left: '16px', right: '16px', bottom: (p.pillsBottom ?? 22) + 'px', textAlign: 'center', zIndex: 3 } }, stage);
    pills.forEach((q) => row.appendChild(q.el));
    const iAt = 0.2, lAt = p.labelAt ?? 0.7, vAt = p.valueAt ?? 1.0;
    const mode = p.mode || 'pulse';
    ctx.cue(mode === 'siren' ? 'alert' : 'whoosh', iAt, 0.45); ctx.cue('impact', iAt + 0.2, 0.4);
    if (mode === 'siren') for (let s = 0.8; s < 3; s += 0.8) ctx.cue('alert', iAt + s, 0.25);
    if (mode === 'clock') for (let s = 0.6; s < 4; s += 0.5) ctx.cue('tick', iAt + s, 0.35);
    if (lb) ctx.cue('pop', lAt, 0.35);
    if (vv) { if (p.countUp !== false) T.countSfx(ctx, p.value, vAt, 0.7); else ctx.cue('impact', vAt, 0.45); ctx.cue(tone === 'green' ? 'success' : tone === 'red' ? 'downer' : 'shine', vAt + 0.75, 0.45); }
    pills.forEach((q, i) => { q.at = q.at ?? (p.pillsAt ?? vAt + 1.0) + i * 0.6; ctx.cue('pop', q.at, 0.4); });
    F.cues(99, 99);
    return (t) => {
      T.enter(F.card, t);
      const k = C.k(t, iAt, 0.4, 'back'); ic.style.opacity = C.k(t, iAt, 0.1);
      let tr = `scale(${Math.max(0, k)})`;
      if (t > iAt + 0.4) {
        if (mode === 'shake' || mode === 'siren') tr += ` rotate(${Math.sin(t * 30) * 6}deg)`;
        else if (mode === 'bounce') tr += ` translateY(${-Math.abs(Math.sin(t * 5)) * 18}px)`;
        else if (mode === 'clock') tr += ` rotate(${Math.sin(t * 12) * 4}deg) scale(${1 + 0.04 * Math.sin(t * 12)})`;
        else tr += ` scale(${1 + 0.05 * Math.sin(t * 5)})`;
      }
      ic.style.transform = tr;
      rings.forEach((r, i) => { const ph = ((t - iAt) * 0.9 + i / 3) % 1; r.style.opacity = t > iAt + 0.3 ? 0.6 * (1 - ph) : 0; r.style.transform = `scale(${1 + ph * 1.1})`; });
      flash.style.opacity = mode === 'siren' ? (Math.sin(t * 8) > 0 ? 0.9 : 0.2) * C.k(t, iAt, 0.2) : 0.5 * C.k(t, iAt, 0.4);
      if (lb) { lb.style.opacity = C.k(t, lAt, 0.15); lb.style.transform = `translateY(${(1 - C.k(t, lAt, 0.3, 'out')) * 16}px)`; }
      if (vv) { vv.style.opacity = C.k(t, vAt, 0.1); vv.textContent = p.countUp === false ? p.value : C.count(p.value, C.k(t, vAt, 0.7, 'out')); vv.style.transform = `scale(${0.85 + 0.15 * C.k(t, vAt, 0.4, 'back')})`; }
      pills.forEach((q) => popIn(q.el, t, q.at, 0));
      F.fin(t);
    };
  };

  // --------------------------------------------------------------- trCrash ---
  // Market crash hook: index board 1 counts down with a red delta, a
  // year-to-date bar shrinks through zero into red; index board 2 breaks a
  // round-number line that cracks; red vignette + shake.
  S.trCrash = (st, p, ctx) => {
    const F = hookFrame(st, p, ctx, { tag: p.tag || 'CRASH', SH: p.stageH || 700, tagBg: RD, dot: '#ffd0cc', pulse: '255,208,204', bg: 'radial-gradient(circle at 50% 40%, #2a1214, #121418 70%)' });
    const { stage, W, SH } = F;
    const vign = C.h('div', { style: { position: 'absolute', inset: 0, boxShadow: 'inset 0 0 140px rgba(255,40,40,.65)', opacity: 0, zIndex: 1 } }, stage);
    const board = (o, y) => {
      const el = C.h('div', { style: { position: 'absolute', left: '26px', right: '26px', top: y + 'px', height: '172px', borderRadius: '24px', background: 'rgba(255,255,255,.06)', border: '3px solid rgba(255,91,79,.4)', opacity: 0, zIndex: 2 } }, stage);
      const c = C.chip(o.brand, 84, el); Object.assign(c.style, { position: 'absolute', left: '22px', top: '44px' });
      C.h('div', { style: { position: 'absolute', left: '124px', top: '24px', fontSize: '30px', fontWeight: 900, color: '#fff', whiteSpace: 'nowrap' } }, el, o.name);
      if (o.sub) C.h('div', { style: { position: 'absolute', left: '124px', top: '64px', fontSize: '22px', fontWeight: 700, color: 'rgba(255,255,255,.55)', whiteSpace: 'nowrap' } }, el, o.sub);
      const v = C.h('div', { style: { position: 'absolute', left: '124px', bottom: '12px', fontSize: '48px', fontWeight: 900, color: '#fff', fontVariantNumeric: 'tabular-nums', whiteSpace: 'nowrap' } }, el, '');
      const dl = pillEl(el, o.delta, RD, '#fff', 48, { right: '22px', top: '52px', boxShadow: '0 0 30px rgba(229,57,47,.6)' });
      return { el, v, dl, o };
    };
    const A = board(p.a, 22), Bd = board(p.b, SH - 194);
    // YTD bar between
    const YY = 226, BX = 60, BW = W - 120, ZX = BX + BW * (p.zeroAt ?? 0.55);
    const yl = C.h('div', { style: { position: 'absolute', left: BX + 'px', top: YY + 'px', fontSize: '26px', fontWeight: 800, color: 'rgba(255,255,255,.8)', opacity: 0, zIndex: 2 } }, stage, p.ytdLabel || 'Gewinn seit Jahresbeginn');
    const track = C.h('div', { style: { position: 'absolute', left: BX + 'px', top: YY + 44 + 'px', width: BW + 'px', height: '60px', borderRadius: '14px', background: 'rgba(255,255,255,.07)', opacity: 0, zIndex: 2 } }, stage);
    const zero = C.h('div', { style: { position: 'absolute', left: ZX - 2 + 'px', top: YY + 34 + 'px', width: '4px', height: '80px', background: '#fff', opacity: 0, zIndex: 3 } }, stage);
    C.h('div', { style: { position: 'absolute', left: '-14px', top: '84px', fontSize: '20px', fontWeight: 800, color: '#fff' } }, zero, '0 %');
    const bar = C.h('div', { style: { position: 'absolute', top: YY + 50 + 'px', height: '48px', borderRadius: '10px', zIndex: 2 } }, stage);
    const ytdV = C.h('div', { style: { position: 'absolute', top: YY + 54 + 'px', fontSize: '36px', fontWeight: 900, color: '#fff', zIndex: 4, whiteSpace: 'nowrap', fontVariantNumeric: 'tabular-nums' } }, stage, '');
    const gone = pillEl(stage, p.gone || 'ALLE JAHRESGEWINNE WEG', RD, '#fff', 34, { left: W / 2 - 230 + 'px', top: YY + 128 + 'px', boxShadow: '0 0 34px rgba(229,57,47,.7)', zIndex: 5 });
    // threshold line inside board B
    const thr = C.h('div', { style: { position: 'absolute', left: '26px', right: '26px', top: SH - 214 + 'px', borderTop: '4px dashed #ffd34d', opacity: 0, zIndex: 3 } }, stage);
    const thrL = pillEl(stage, p.threshold || '25.000', '#ffd34d', '#2b2100', 24, { right: '40px', top: SH - 254 + 'px' });
    const aAt = 0.3, cdAt = 0.7, cdDur = 1.4, yAt = cdAt + 0.2, gAt = cdAt + cdDur + 0.2, bAt = p.bAt ?? gAt + 0.9, brk = bAt + 1.1;
    const y0 = p.ytdFrom ?? 0.9, y1 = p.ytdTo ?? -0.7, sc = BW * (1 - (p.zeroAt ?? 0.55)) / Math.max(Math.abs(y0), Math.abs(y1), 0.01) * 0.85;
    ctx.cue('alert', aAt, 0.45); ctx.cue('downer', cdAt, 0.5); for (let s = 0; s < cdDur; s += 0.12) ctx.cue('tick', cdAt + s, 0.25);
    ctx.cue('impact', gAt, 0.6); ctx.cue('crack', gAt + 0.05, 0.5); ctx.cue('whoosh', bAt, 0.4); ctx.cue('downer', bAt + 0.3, 0.4); ctx.cue('crack', brk, 0.55); ctx.cue('impact', brk, 0.55);
    F.cues(brk + 0.6, brk + 1.2);
    const fmtN = (v) => Math.round(v).toLocaleString('de-DE');
    return (t) => {
      T.enter(F.card, t);
      A.el.style.opacity = C.k(t, aAt, 0.15);
      const kc = C.k(t, cdAt, cdDur, 'inOut');
      A.v.textContent = fmtN(p.a.from + (p.a.to - p.a.from) * kc) + (p.a.unit || ' Pkt.'); A.v.style.color = kc > 0.05 ? '#ff5b4f' : '#fff';
      popIn(A.dl, t, cdAt + cdDur - 0.2, -3);
      [yl, track, zero].forEach((e) => e.style.opacity = C.k(t, yAt - 0.4, 0.2));
      const yv = y0 + (y1 - y0) * C.k(t, yAt, cdDur, 'inOut');
      const w = Math.abs(yv) * sc;
      bar.style.left = (yv >= 0 ? ZX : ZX - w) + 'px'; bar.style.width = w + 'px';
      bar.style.background = yv >= 0 ? 'linear-gradient(90deg,#1fae5b,#2fd17f)' : 'linear-gradient(90deg,#ff5b4f,#e5392f)';
      bar.style.opacity = C.k(t, yAt - 0.3, 0.2);
      ytdV.textContent = (yv >= 0 ? '+' : '−') + Math.abs(yv).toFixed(1).replace('.', ',') + ' %';
      ytdV.style.left = (yv >= 0 ? ZX + w + 14 : ZX - w - 150) + 'px'; ytdV.style.opacity = C.k(t, yAt - 0.3, 0.2); ytdV.style.color = yv >= 0 ? '#2fd17f' : '#ff5b4f';
      popIn(gone, t, gAt, -3);
      Bd.el.style.opacity = C.k(t, bAt, 0.15);
      const kb = C.k(t, bAt + 0.2, 1.0, 'inOut');
      Bd.v.textContent = fmtN(p.b.from + (p.b.to - p.b.from) * kb) + (p.b.unit || ' Pkt.'); Bd.v.style.color = t > brk ? '#ff5b4f' : '#fff';
      thr.style.opacity = C.k(t, bAt, 0.2); popIn(thrL, t, bAt + 0.1, 0);
      if (t > brk) thr.style.borderTopColor = Math.sin(t * 14) > 0 ? '#ff5b4f' : '#ffd34d';
      popIn(Bd.dl, t, brk, 3);
      vign.style.opacity = (t > gAt ? 0.6 + 0.4 * Math.sin(t * 6) : C.k(t, aAt, 0.5) * 0.4);
      F.extraShake = (t > gAt && t < gAt + 0.35) || (t > brk && t < brk + 0.35) ? Math.sin(t * 90) * 9 : 0;
      F.fin(t);
    };
  };

  // -------------------------------------------------------------- trTeaser ---
  // "N catches" hook: a big golden rate counts up and sparkles, then a row
  // of locked "HAKEN #i" tiles drops in one by one; the last one glows red
  // ("der größte").
  S.trTeaser = (st, p, ctx) => {
    const F = hookFrame(st, p, ctx, { tag: p.tag || 'AKTION', SH: p.stageH || 520, tagBg: '#b8860b', dot: '#ffe27a', pulse: '255,226,122', bg: 'radial-gradient(circle at 50% 30%, #3a2f10, #15151a 65%)' });
    const { stage, W, SH } = F;
    const v = C.h('div', { style: { position: 'absolute', left: 0, right: 0, top: '30px', textAlign: 'center', fontSize: '170px', fontWeight: 900, color: '#ffd34d', letterSpacing: '-6px', lineHeight: 1, textShadow: '0 0 40px rgba(255,211,77,.7)', fontVariantNumeric: 'tabular-nums', zIndex: 2 } }, stage, '');
    const vl = pillEl(stage, p.valueLabel || 'p. a.', 'rgba(255,255,255,.14)', '#fff', 30, { left: W / 2 - 150 + 'px', top: '214px' });
    const sp = [...Array(14)].map((_, i) => C.h('div', { style: { position: 'absolute', left: W / 2 + (C.rand(i * 7 + 1) - 0.5) * 640 + 'px', top: 30 + C.rand(i * 3 + 2) * 190 + 'px', fontSize: 18 + C.rand(i + 9) * 22 + 'px', opacity: 0, zIndex: 3 } }, stage, '✨'));
    const N = p.hooks || 5, TW = (W - 60 - (N - 1) * 14) / N;
    const tiles = [...Array(N)].map((_, i) => {
      const last = i === N - 1;
      const el = C.h('div', { style: { position: 'absolute', left: 30 + i * (TW + 14) + 'px', top: SH - 220 + 'px', width: TW + 'px', height: '190px', borderRadius: '22px', background: last ? 'rgba(229,57,47,.2)' : 'rgba(255,255,255,.07)', border: `3px solid ${last ? '#ff5b4f' : 'rgba(255,255,255,.18)'}`, textAlign: 'center', boxSizing: 'border-box', paddingTop: '18px', opacity: 0, zIndex: 2 } }, stage);
      C.h('div', { style: { fontSize: '62px', lineHeight: 1 } }, el, last ? '🪝' : '🔒');
      C.h('div', { style: { fontSize: '24px', fontWeight: 900, color: '#fff', marginTop: '10px' } }, el, 'HAKEN #' + (i + 1));
      C.h('div', { style: { fontSize: last ? '20px' : '34px', fontWeight: 900, color: last ? '#ff5b4f' : 'rgba(255,255,255,.45)', marginTop: '6px', whiteSpace: 'nowrap' } }, el, last ? (p.lastLabel || 'der größte') : '?');
      return { el, last, at: (p.tilesAt ?? 2.6) + i * 0.45 };
    });
    const vAt = 0.3;
    ctx.cue('riser', vAt, 0.35); T.countSfx(ctx, p.value || '5,00 %', vAt + 0.1, 1.0); ctx.cue('shine', vAt + 1.2, 0.5); ctx.cue('cash', vAt + 1.25, 0.4);
    tiles.forEach((q) => { ctx.cue(q.last ? 'alert' : 'lock', q.at, q.last ? 0.5 : 0.4); });
    const lastAt = tiles[N - 1].at;
    F.cues(lastAt + 0.8, lastAt + 1.4);
    return (t) => {
      T.enter(F.card, t);
      v.textContent = C.count(p.value || '5,00 %', C.k(t, vAt + 0.1, 1.0, 'out'));
      v.style.transform = `scale(${0.7 + 0.3 * C.k(t, vAt, 0.5, 'back') + (t > vAt + 1.2 ? 0.03 * Math.sin(t * 4) : 0)})`;
      popIn(vl, t, vAt + 1.2, 0);
      sp.forEach((s, i) => { const ph = ((t - vAt - 1.1) * 0.8 + i / 14) % 1; s.style.opacity = t > vAt + 1.1 ? Math.sin(ph * Math.PI) : 0; s.style.transform = `scale(${0.5 + ph})`; });
      tiles.forEach((q) => {
        q.el.style.opacity = C.k(t, q.at, 0.1);
        q.el.style.transform = `translateY(${(1 - Math.min(1, C.k(t, q.at, 0.35, 'back'))) * -60}px)` + (q.last && t > q.at + 0.4 ? ` scale(${1 + 0.05 * Math.sin(t * 8)}) rotate(${Math.sin(t * 20) * 2}deg)` : '');
        if (q.last && t > q.at + 0.4) q.el.style.boxShadow = `0 0 ${20 + 12 * Math.sin(t * 8)}px rgba(255,91,79,.7)`;
      });
      F.fin(t);
    };
  };

  // ---------------------------------------------------------------- trFear ---
  // Fear & greed gauge: a semicircle from red (panic) to green (greed); the
  // needle starts near greed and swings hard into panic; red headline pills
  // fall in like a news ticker; the stage pulses red.
  S.trFear = (st, p, ctx) => {
    const F = hookFrame(st, p, ctx, { tag: p.tag || 'STIMMUNG', SH: p.stageH || 560, tagBg: RD, dot: '#ffd0cc', pulse: '255,208,204', bg: 'radial-gradient(circle at 50% 60%, #2a1214, #121418 70%)' });
    const { stage, W, SH } = F;
    const cx = W / 2, cy = 300, R0 = 230;
    const svg = C.s('svg', { width: W, height: SH, viewBox: `0 0 ${W} ${SH}`, style: 'position:absolute;left:0;top:0;z-index:2' }, stage);
    const cols = ['#e5392f', '#f06a2b', '#f2b134', '#9acd4a', '#2fd17f'];
    cols.forEach((c, i) => {
      const a0 = Math.PI + i / 5 * Math.PI + 0.02, a1 = Math.PI + (i + 1) / 5 * Math.PI - 0.02;
      C.s('path', { d: `M${cx + R0 * Math.cos(a0)} ${cy + R0 * Math.sin(a0)} A ${R0} ${R0} 0 0 1 ${cx + R0 * Math.cos(a1)} ${cy + R0 * Math.sin(a1)}`, fill: 'none', stroke: c, 'stroke-width': 46 }, svg);
    });
    C.s('text', { x: cx - R0 - 10, y: cy + 50, fill: '#ff5b4f', 'font-size': 28, 'font-weight': 900, 'text-anchor': 'start' }, svg).textContent = 'ANGST';
    C.s('text', { x: cx + R0 + 10, y: cy + 50, fill: '#2fd17f', 'font-size': 28, 'font-weight': 900, 'text-anchor': 'end' }, svg).textContent = 'GIER';
    const needle = C.s('line', { x1: cx, y1: cy, x2: cx, y2: cy - R0 + 30, stroke: '#fff', 'stroke-width': 10, 'stroke-linecap': 'round', style: 'filter:drop-shadow(0 0 8px rgba(255,255,255,.7))' }, svg);
    C.s('circle', { cx, cy, r: 22, fill: '#fff' }, svg);
    const zone = C.h('div', { style: { position: 'absolute', left: 0, right: 0, top: cy + 40 + 'px', textAlign: 'center', fontSize: '84px', fontWeight: 900, color: '#ff5b4f', letterSpacing: '4px', textShadow: '0 0 30px rgba(255,91,79,.7)', opacity: 0, zIndex: 3 } }, stage, p.zone || 'PANIK');
    const news = (p.news || []).map((n, i) => pillEl(stage, '⚠ ' + n, RD, '#fff', 26, { left: [30, W - 400, W / 2 - 200][i % 3] + 'px', top: [20, 70, 120][i % 3] + 'px', boxShadow: '0 8px 20px rgba(0,0,0,.4)', zIndex: 4 }));
    const sAt = 0.3, swAt = p.swingAt ?? 1.0, swDur = 1.3, zAt = swAt + swDur, nAt = zAt + 0.4;
    ctx.cue('whoosh', sAt, 0.4); ctx.cue('downer', swAt, 0.5); for (let s = 0; s < swDur; s += 0.13) ctx.cue('tick', swAt + s, 0.25); ctx.cue('impact', zAt, 0.6); ctx.cue('alert', zAt + 0.1, 0.5);
    news.forEach((n, i) => ctx.cue('pop', nAt + i * 0.45, 0.4));
    const lastN = nAt + news.length * 0.45;
    F.cues(lastN + 0.5, lastN + 1.1);
    return (t) => {
      T.enter(F.card, t);
      const from = 0.85, to = p.needle ?? 0.1, k = C.k(t, swAt, swDur, 'inOut');
      let v = from + (to - from) * k; if (t > zAt) v += Math.sin((t - zAt) * 25) * 0.02 * Math.max(0, 1 - (t - zAt) * 2) + 0.008 * Math.sin(t * 9);
      const a = Math.PI + v * Math.PI;
      needle.setAttribute('x2', cx + (R0 - 30) * Math.cos(a)); needle.setAttribute('y2', cy + (R0 - 30) * Math.sin(a));
      svg.style.opacity = C.k(t, sAt, 0.2);
      zone.style.opacity = C.k(t, zAt, 0.1); zone.style.transform = `scale(${0.7 + 0.3 * C.k(t, zAt, 0.35, 'back') + (t > zAt + 0.4 ? 0.03 * Math.sin(t * 8) : 0)})`;
      news.forEach((n, i) => { const at = nAt + i * 0.45; n.style.opacity = C.k(t, at, 0.1); n.style.transform = `translateY(${(1 - Math.min(1, C.k(t, at, 0.35, 'back'))) * -50}px) rotate(${[-3, 2, -1][i % 3]}deg)`; });
      stage.style.boxShadow = t > zAt ? `inset 0 0 ${80 + 40 * Math.sin(t * 6)}px rgba(255,40,40,.5)` : 'none';
      F.extraShake = t > zAt && t < zAt + 0.3 ? Math.sin(t * 90) * 8 : 0;
      F.fin(t);
    };
  };

  // ---------------------------------------------------------------- trDuel ---
  // Head-to-head race: two lanes (emoji avatar, name), bars race out, the
  // winner pulls ahead in green, the other stalls in red; values count; a
  // crown drops onto the winner; a source badge pops.
  S.trDuel = (st, p, ctx) => {
    const F = hookFrame(st, p, ctx, { tag: p.tag || 'DUELL', SH: p.stageH || 540, tagBg: '#1fae5b', dot: '#c8ffe0', pulse: '200,255,224', bg: 'radial-gradient(circle at 30% 30%, #10261a, #16181d 60%, #2a1214)' });
    const { stage, W } = F;
    const lane = (o, y, win) => {
      const col = win ? '#2fd17f' : '#ff5b4f';
      const av = C.h('div', { class: 'ctr', style: { position: 'absolute', left: '30px', top: y + 'px', width: '130px', height: '130px', borderRadius: '50%', background: win ? 'radial-gradient(circle,#1f5a3a,#123222)' : 'radial-gradient(circle,#5a1f1f,#321212)', border: `4px solid ${col}`, justifyContent: 'center', fontSize: '84px', zIndex: 3, opacity: 0 } }, stage, o.icon);
      const nm = C.h('div', { style: { position: 'absolute', left: '180px', top: y + 4 + 'px', fontSize: '36px', fontWeight: 900, color: '#fff', opacity: 0 } }, stage, o.name);
      const trk = C.h('div', { style: { position: 'absolute', left: '180px', right: '30px', top: y + 56 + 'px', height: '56px', borderRadius: '14px', background: 'rgba(255,255,255,.07)', overflow: 'hidden', opacity: 0 } }, stage);
      const bar = C.h('div', { style: { position: 'absolute', left: 0, top: 0, bottom: 0, width: '0%', background: `linear-gradient(90deg, ${col}88, ${col})`, boxShadow: `0 0 20px ${col}` } }, trk);
      const v = C.h('div', { style: { position: 'absolute', right: '44px', top: y - 2 + 'px', fontSize: '50px', fontWeight: 900, color: col, textShadow: `0 0 20px ${col}88`, fontVariantNumeric: 'tabular-nums', whiteSpace: 'nowrap', opacity: 0 } }, stage, '');
      const sb = o.sub ? C.h('div', { style: { position: 'absolute', left: '180px', top: y + 118 + 'px', fontSize: '22px', fontWeight: 800, color: 'rgba(255,255,255,.55)', opacity: 0 } }, stage, o.sub) : null;
      return { av, nm, trk, bar, v, sb, o, win };
    };
    const A = lane(p.left, 84, true), Bl = lane(p.right2, 274, false);
    const crown = C.h('div', { style: { position: 'absolute', left: '55px', top: '-104px', fontSize: '76px', zIndex: 5, opacity: 0 } }, stage, '👑');
    const badge = p.badge ? pillEl(stage, p.badge, 'rgba(255,255,255,.14)', '#fff', 26, { left: W / 2 - 160 + 'px', bottom: '24px' }) : null;
    const aAt = 0.3, rAt = 0.9, rDur = 2.0, cAt = rAt + rDur + 0.2, bAt = cAt + 0.7;
    ctx.cue('whoosh', aAt, 0.4); ctx.cue('whoosh', aAt + 0.2, 0.4); ctx.cue('riser', rAt, 0.4); for (let s = 0; s < rDur; s += 0.15) ctx.cue('tick', rAt + s, 0.2);
    T.countSfx(ctx, p.left.value, rAt, rDur); ctx.cue('downer', rAt + 1.2, 0.35); ctx.cue('impact', cAt, 0.55); ctx.cue('success', cAt + 0.1, 0.5); if (badge) ctx.cue('pop', bAt, 0.4);
    F.cues(bAt + 0.5, bAt + 1.1);
    return (t) => {
      T.enter(F.card, t);
      [A, Bl].forEach((z, i) => {
        const at = aAt + i * 0.2;
        popIn(z.av, t, at, 0); z.nm.style.opacity = C.k(t, at + 0.1, 0.2); z.trk.style.opacity = C.k(t, at + 0.1, 0.2); z.v.style.opacity = C.k(t, rAt, 0.2); if (z.sb) z.sb.style.opacity = C.k(t, rAt + 0.4, 0.3);
        const kk = z.win ? C.k(t, rAt, rDur, 'out') : Math.min(C.k(t, rAt, rDur * 0.5, 'out'), 1) * 0.42;
        z.bar.style.width = (z.win ? 88 : 100) * kk + '%';
        z.v.textContent = C.count(z.o.value, z.win ? C.k(t, rAt, rDur, 'out') : C.k(t, rAt, rDur * 0.5, 'out'));
      });
      const kc = C.k(t, cAt, 0.4, 'in'); crown.style.opacity = C.k(t, cAt, 0.1);
      crown.style.transform = `translateY(${kc * 110 + (t > cAt + 0.4 ? Math.sin((t - cAt) * 20) * 6 * Math.max(0, 1 - (t - cAt - 0.4) * 3) : 0)}px) rotate(${-12 + kc * 12}deg)`;
      if (t > cAt + 0.4) A.av.style.boxShadow = `0 0 ${24 + 14 * Math.sin(t * 6)}px rgba(255,211,77,.7)`;
      if (badge) popIn(badge, t, bAt, 0);
      F.extraShake = t > cAt + 0.4 && t < cAt + 0.65 ? Math.sin(t * 90) * 6 : 0;
      F.fin(t);
    };
  };

  // ---------------------------------------------------------------- trRank ---
  // Countdown ranking board: rows #1 (top) .. #N (bottom) on a dark stage.
  // Locked rows show a padlock and "???" with a shimmer; `shown` rows are
  // already revealed; the `land` row slams in from the right with a flash,
  // a verdict pill pops; `build` stacks all slots one by one (teaser); the
  // `tease` row (usually #1) pulses gold; `final` crowns #1 with sparkles.
  S.trRank = (st, p, ctx) => {
    const rows = p.rows || [];
    const N = rows.length, RH = p.rowH || 92, GAP = 12, TOP = p.final ? 64 : 22;
    const F = hookFrame(st, p, ctx, { tag: p.tag || 'RANKING', SH: p.stageH || TOP * 2 + N * RH + (N - 1) * GAP, tagBg: '#b8860b', dot: '#ffe9a8', pulse: '255,233,168', bg: 'radial-gradient(circle at 50% 0%, #2a2410, #16181d 70%)' });
    const { stage, W } = F;
    const TONE = { red: ['#ff5b4f', '#fff'], orange: ['#ff9f2e', '#2b1500'], gold: ['#ffd34d', '#2b2100'], blue: ['#5b9dff', '#fff'], green: ['#2fd17f', '#06331d'], top: ['#ffd34d', '#2b2100'] };
    const shown = new Set(p.shown || []), landAt = p.landAt ?? 0.5, buildAt = p.buildAt ?? 0.3;
    const sp = C.h('div', { style: { position: 'absolute', inset: 0, overflow: 'hidden', zIndex: 6, pointerEvents: 'none' } }, stage);
    const R = rows.map((r, i) => {
      const y = TOP + i * (RH + GAP), [col, fg] = TONE[r.tone || 'blue'];
      const isLand = p.land === r.rank, open = shown.has(r.rank) || isLand, tease = p.tease === r.rank;
      const box = C.h('div', { style: { position: 'absolute', left: '22px', right: '22px', top: y + 'px', height: RH + 'px', borderRadius: '20px', overflow: 'hidden', zIndex: 2,
        background: open ? `linear-gradient(90deg, ${col}33, rgba(255,255,255,.05) 60%)` : 'rgba(255,255,255,.05)', border: open ? `3px solid ${col}` : (tease ? '3px dashed #ffd34d' : '3px dashed rgba(255,255,255,.18)') } }, stage);
      const rk = C.h('div', { class: 'ctr', style: { position: 'absolute', left: '14px', top: (RH - 66) / 2 - 3 + 'px', width: '66px', height: '66px', borderRadius: '50%', justifyContent: 'center', fontSize: '34px', fontWeight: 900,
        background: open ? col : (tease ? '#ffd34d' : 'rgba(255,255,255,.12)'), color: open || tease ? fg : '#aeb3ba' } }, box, '' + r.rank);
      let nm, sb, verdict = null, lockEl = null, shim = null;
      if (open) {
        const ic = C.h('div', { class: 'ctr', style: { position: 'absolute', left: '98px', top: (RH - 60) / 2 - 3 + 'px', width: '60px', height: '60px', justifyContent: 'center', fontSize: '44px' } }, box);
        if (r.brand) C.chip(r.brand, 56, ic); else if (r.flag) ic.innerHTML = flagIcon(r.flag, 56, 38); else ic.textContent = r.icon || '📈';
        nm = C.h('div', { style: { position: 'absolute', left: '176px', top: (r.sub ? 10 : 22) + 'px', fontSize: (r.nameSize || 34) + 'px', fontWeight: 900, color: '#fff', whiteSpace: 'nowrap' } }, box, r.name);
        if (r.sub) sb = C.h('div', { style: { position: 'absolute', left: '176px', top: '52px', fontSize: '22px', fontWeight: 800, color: 'rgba(255,255,255,.6)', whiteSpace: 'nowrap' } }, box, r.sub);
        if (r.verdict) verdict = pillEl(box, r.verdict, col, fg, r.vSize || 28, { right: '16px', top: (RH - 50) / 2 - 3 + 'px' });
      } else {
        lockEl = C.h('div', { style: { position: 'absolute', left: '100px', top: (RH - 48) / 2 - 3 + 'px', fontSize: '38px', fontWeight: 900, color: tease ? '#ffd34d' : 'rgba(255,255,255,.35)', whiteSpace: 'nowrap', letterSpacing: '2px' } }, box, '🔒 ' + (tease && p.teaseText ? p.teaseText : '? ? ?'));
        shim = C.h('div', { style: { position: 'absolute', top: 0, bottom: 0, width: '160px', background: 'linear-gradient(90deg,transparent,rgba(255,255,255,.10),transparent)', left: '-200px' } }, box);
      }
      const flash = C.h('div', { style: { position: 'absolute', inset: 0, background: '#fff', opacity: 0 } }, box);
      const bAt = p.build ? buildAt + (N - 1 - i) * (p.buildStep ?? 0.28) : -1;
      if (p.build) ctx.cue('tick', bAt, 0.35);
      return { box, rk, verdict, lockEl, shim, flash, isLand, tease, open, col, y, bAt, i };
    });
    const L = R.find((z) => z.isLand);
    const vAt = landAt + (p.verdictDelay ?? 0.7);
    if (L) { ctx.cue('whoosh', landAt - 0.1, 0.5); ctx.cue('impact', landAt + 0.25, 0.55); if (L.verdict) ctx.cue(p.final ? 'success' : (p.bad ? 'downer' : 'pop'), vAt, 0.5); }
    const T1 = R.find((z) => z.tease), teaseAt = p.teaseAt ?? (p.build ? buildAt + N * (p.buildStep ?? 0.28) + 0.2 : 0.8);
    if (T1) { ctx.cue('lock', teaseAt, 0.5); ctx.cue('riser', teaseAt + 0.2, 0.35); }
    let crown = null, sparks = [];
    if (p.final && L) {
      crown = C.h('div', { style: { position: 'absolute', left: '34px', top: L.y - 34 + 'px', fontSize: '50px', zIndex: 7, opacity: 0 } }, stage, '👑');
      sparks = [...Array(16)].map((_, k) => ({ el: C.h('div', { style: { position: 'absolute', left: 60 + C.rand(k + 3) * (W - 140) + 'px', top: (k % 2 ? L.y - 26 : L.y + RH - 6) + C.rand(k * 5 + 1) * 14 + 'px', fontSize: 18 + C.rand(k * 7) * 22 + 'px', color: '#ffd84d', textShadow: '0 0 14px rgba(255,216,77,.9)', opacity: 0 } }, sp, k % 2 ? '✦' : '✧'), ph: C.rand(k * 11) }));
      ctx.cue('shine', vAt + 0.3, 0.5);
    }
    if (p.note) { const nt = C.h('div', { style: { fontSize: '22px', fontWeight: 800, color: GR, textAlign: 'center', marginTop: '10px' } }, F.card, p.note); (F.sub || F.stage).after(nt); }
    F.cues(vAt + 0.8, vAt + 1.4);
    return (t) => {
      T.enter(F.card, t);
      R.forEach((z) => {
        let o = 1, tx = 0, sc = 1;
        if (p.build) { o = C.k(t, z.bAt, 0.12); tx = (1 - C.k(t, z.bAt, 0.3, 'out')) * 60; }
        if (z.isLand) { const k = C.k(t, landAt, 0.35, 'back'); o = C.k(t, landAt, 0.1); tx = (1 - Math.min(1, C.k(t, landAt, 0.3, 'out'))) * (W * 0.9); sc = 1 + 0.06 * Math.sin(Math.PI * C.k(t, landAt + 0.25, 0.3)); z.flash.style.opacity = 0.7 * (1 - C.k(t, landAt + 0.25, 0.35)) * (t > landAt + 0.25 ? 1 : 0); }
        z.box.style.opacity = o; z.box.style.transform = `translateX(${tx}px) scale(${sc})`;
        if (z.verdict) { if (z.isLand) popIn(z.verdict, t, vAt, -3); else { z.verdict.style.opacity = 1; z.verdict.style.transform = 'rotate(-3deg)'; } }
        if (z.shim) z.shim.style.left = (-200 + ((t * 0.6 + z.i * 0.13) % 1) * (W + 300)) + 'px';
        if (z.tease && t > teaseAt) { const pu = 0.5 + 0.5 * Math.sin(t * 7); z.box.style.boxShadow = `0 0 ${18 + 22 * pu}px rgba(255,211,77,${0.35 + 0.4 * pu})`; if (z.lockEl) z.lockEl.style.transform = `rotate(${Math.sin(t * 22) * 3 * (t < teaseAt + 0.6 ? 1 : 0.2)}deg)`; }
        if (z.isLand && p.final && t > vAt) { const pu = 0.5 + 0.5 * Math.sin(t * 6); z.box.style.boxShadow = `0 0 ${20 + 24 * pu}px rgba(255,211,77,${0.45 + 0.4 * pu})`; }
        if (z.isLand && p.bad && t > landAt + 0.25 && t < landAt + 0.6) z.box.style.transform += ` translateX(${Math.sin(t * 90) * 6}px)`;
      });
      if (crown) { const kc = C.k(t, vAt + 0.2, 0.4, 'in'); crown.style.opacity = C.k(t, vAt + 0.2, 0.1); crown.style.transform = `translateY(${(kc - 1) * 60}px) rotate(${-14 + 14 * kc}deg)`; }
      sparks.forEach((s) => { const tw = 0.5 + 0.5 * Math.sin(t * 6 + s.ph * 10); s.el.style.opacity = t > vAt + 0.3 ? 0.3 + 0.7 * tw : 0; s.el.style.transform = `scale(${0.6 + 0.6 * tw}) rotate(${t * 90 + s.ph * 360}deg)`; });
      F.extraShake = L && t > landAt + 0.25 && t < landAt + 0.5 ? Math.sin(t * 90) * 5 : 0;
      F.fin(t);
    };
  };

  // -------------------------------------------------------------- trReveal ---
  // "Der Grund ist …" hook: a green index line rockets across the stage, a
  // spinning "?" tile in the middle flips to reveal the brand, light rays
  // rotate behind it, sparks burst, the move counts up and a "60 SEK" timer
  // pill ticks down in the corner. Everything stays inside the stage.
  S.trReveal = (st, p, ctx) => {
    const F = hookFrame(st, p, ctx, { tag: p.tag || 'LIVE', SH: p.stageH || 600, tagBg: '#1fae5b', dot: '#c8ffe0', pulse: '200,255,224', bg: 'radial-gradient(circle at 50% 45%, #123a24, #101215 70%)' });
    const { stage, W, SH } = F;
    const G = '#2fd17f';
    const data = p.data || [40, 38, 35, 33, 30, 32, 29, 34, 41, 47, 55, 62, 70, 80];
    const mn = Math.min(...data), mx = Math.max(...data);
    const pts = data.map((v, i) => [20 + i / (data.length - 1) * (W - 40), SH - 40 - (v - mn) / (mx - mn) * (SH - 140)]);
    const svg = C.s('svg', { width: W, height: SH, viewBox: `0 0 ${W} ${SH}`, style: 'position:absolute;left:0;top:0;z-index:1' }, stage);
    const d = 'M' + pts.map((q) => q.map((z) => z.toFixed(1)).join(' ')).join(' L');
    const area = C.s('path', { d: d + ` L${W - 20} ${SH} L20 ${SH} Z`, fill: G, opacity: 0 }, svg);
    const line = C.s('path', { d, fill: 'none', stroke: G, 'stroke-width': 8, 'stroke-linejoin': 'round', 'stroke-linecap': 'round', opacity: 0.55, style: `filter:drop-shadow(0 0 10px ${G})` }, svg);
    const L = pts.reduce((a, q, i) => i ? a + Math.hypot(q[0] - pts[i - 1][0], q[1] - pts[i - 1][1]) : 0, 0);
    line.setAttribute('stroke-dasharray', L); line.setAttribute('stroke-dashoffset', L);
    const idx = p.index ? pillEl(stage, p.index, 'rgba(47,209,127,.18)', '#bff5d8', 28, { left: '24px', top: '22px', border: '2px solid rgba(47,209,127,.6)' }) : null;
    const timer = C.h('div', { class: 'ctr', style: { position: 'absolute', right: '22px', top: '22px', gap: '10px', padding: '8px 18px', borderRadius: '14px', background: '#fff', color: INK, fontSize: '30px', fontWeight: 900, zIndex: 6, opacity: 0, display: p.timer === false ? 'none' : 'flex', fontVariantNumeric: 'tabular-nums' } }, stage);
    const tNum = C.h('span', {}, timer, '');
    const CX = W / 2, CY = SH / 2 - 20, TS = p.tileSize || 250;
    const rays = C.h('div', { style: { position: 'absolute', left: CX - 330 + 'px', top: CY - 330 + 'px', width: '660px', height: '660px', borderRadius: '50%', background: 'repeating-conic-gradient(rgba(255,230,140,.22) 0deg 9deg, transparent 9deg 24deg)', WebkitMaskImage: 'radial-gradient(circle, #000 20%, transparent 68%)', maskImage: 'radial-gradient(circle, #000 20%, transparent 68%)', opacity: 0, zIndex: 2 } }, stage);
    const lab = pillEl(stage, p.label || 'DER GRUND:', '#ffd34d', '#2b2100', 32, { left: CX + 'px', top: CY - TS / 2 - 62 + 'px', zIndex: 6 });
    const wrap = C.h('div', { style: { position: 'absolute', left: CX - TS / 2 + 'px', top: CY - TS / 2 + 'px', width: TS + 'px', height: TS + 'px', perspective: '900px', zIndex: 4, opacity: 0 } }, stage);
    const inner = C.h('div', { style: { position: 'absolute', inset: 0, transformStyle: 'preserve-3d' } }, wrap);
    const face = (back) => C.h('div', { class: 'ctr', style: { position: 'absolute', inset: 0, flexDirection: 'column', justifyContent: 'center', gap: '10px', borderRadius: '36px', backfaceVisibility: 'hidden', WebkitBackfaceVisibility: 'hidden', transform: back ? 'rotateY(180deg)' : 'none',
      background: back ? '#fff' : 'linear-gradient(160deg,#2a2e36,#0c0d10)', border: back ? `6px solid ${G}` : '4px solid rgba(255,255,255,.2)', boxShadow: '0 20px 50px rgba(0,0,0,.5)' } }, inner);
    const fr = face(false), bk = face(true);
    C.h('div', { style: { fontSize: '170px', fontWeight: 900, color: '#fff', lineHeight: 1 } }, fr, '?');
    C.chip(p.brand, p.chipSize || 130, bk);
    C.h('div', { style: { fontSize: '34px', fontWeight: 900, color: INK, whiteSpace: 'nowrap' } }, bk, p.name || '');
    const val = C.h('div', { style: { position: 'absolute', left: 0, right: 0, top: CY + TS / 2 + 18 + 'px', textAlign: 'center', fontSize: (p.valueSize || 104) + 'px', fontWeight: 900, color: G, letterSpacing: '-3px', lineHeight: 1, textShadow: `0 0 30px ${G}aa`, zIndex: 5, opacity: 0, fontVariantNumeric: 'tabular-nums', whiteSpace: 'nowrap' } }, stage, '');
    const sp = C.h('div', { style: { position: 'absolute', inset: 0, overflow: 'hidden', zIndex: 3, pointerEvents: 'none' } }, stage);
    const sparks = [...Array(20)].map((_, i) => ({ el: C.h('div', { style: { position: 'absolute', left: CX + 'px', top: CY + 'px', fontSize: 22 + C.rand(i + 9) * 30 + 'px', color: i % 3 ? '#ffd84d' : '#fff', textShadow: '0 0 14px rgba(255,216,77,.9)', opacity: 0 } }, sp, i % 2 ? '✦' : '✧'), a: i / 20 * Math.PI * 2 + C.rand(i) * 0.3, d: 190 + C.rand(i * 3) * 170, ph: C.rand(i * 7) }));
    const lAt = 0.15, wAt = 0.6, rAt = p.revealAt ?? 2.0, vAt = rAt + 0.35, TT = p.timer ?? 60;
    ctx.cue('riser', lAt, 0.4); ctx.cue('whoosh', wAt, 0.5); ctx.cue('tick', 1.0, 0.3); ctx.cue('tick', 1.4, 0.3); ctx.cue('tick', 1.8, 0.3);
    ctx.cue('whoosh', rAt - 0.15, 0.5); ctx.cue('impact', rAt + 0.2, 0.6); ctx.cue('shine', rAt + 0.25, 0.5); T.countSfx(ctx, p.value, vAt, 0.9); ctx.cue('success', vAt + 1.0, 0.5);
    F.cues(vAt + 1.3, vAt + 1.9);
    return (t) => {
      T.enter(F.card, t);
      line.setAttribute('stroke-dashoffset', L * (1 - C.k(t, lAt, 1.6, 'inOut'))); area.setAttribute('opacity', 0.12 * C.k(t, lAt + 0.8, 0.8));
      if (idx) popIn(idx, t, lAt + 0.5, 0);
      timer.style.opacity = C.k(t, 0.4, 0.2); tNum.textContent = p.timerText || ('⏱ ' + Math.max(0, Math.ceil(TT - t)) + ' SEK');
      timer.style.transform = `scale(${1 + 0.06 * Math.max(0, Math.sin(t * Math.PI * 2))})`;
      popIn(lab, t, wAt + 0.2, -3, 'translateX(-50%)');
      wrap.style.opacity = C.k(t, wAt, 0.15);
      const kIn = C.k(t, wAt, 0.45, 'back'), kF = C.k(t, rAt, 0.55, 'inOut');
      const spin = t < rAt ? Math.sin((t - wAt) * 5) * 14 : 0;
      inner.style.transform = `scale(${Math.max(0, kIn) * (1 + 0.1 * Math.sin(Math.PI * C.k(t, rAt + 0.3, 0.4)))}) rotateY(${spin + kF * 180}deg)`;
      rays.style.opacity = 0.9 * C.k(t, rAt + 0.2, 0.4); rays.style.transform = `rotate(${t * 22}deg)`;
      val.style.opacity = C.k(t, vAt, 0.1); val.textContent = C.count(p.value, C.k(t, vAt, 0.9, 'out'));
      val.style.transform = `scale(${1 + 0.08 * Math.sin(Math.PI * C.k(t, vAt + 0.85, 0.35))})`;
      sparks.forEach((o) => {
        const kb = C.k(t, rAt + 0.2, 0.9, 'out'), tw = 0.5 + 0.5 * Math.sin(t * 6 + o.ph * 10);
        o.el.style.opacity = t < rAt + 0.2 ? 0 : (1 - C.k(t, rAt + 0.8, 0.6)) * 0.95 + 0.35 * tw * C.k(t, rAt + 1.1, 0.3);
        o.el.style.transform = `translate(-50%,-50%) translate(${Math.cos(o.a) * o.d * kb}px, ${Math.sin(o.a) * o.d * 0.6 * kb}px) scale(${(0.4 + kb * 0.7) * (0.7 + 0.5 * tw)}) rotate(${t * 90 + o.ph * 360}deg)`;
      });
      F.extraShake = t > rAt + 0.2 && t < rAt + 0.45 ? Math.sin(t * 90) * 6 : 0;
      F.fin(t);
    };
  };

  // ------------------------------------------------------------- trNetwork ---
  // Info network: a pulsing centre node (flags / icon / brand + label) with up
  // to 4 satellite cards in the corners (logo, name, fact pill). Lines draw
  // from the centre to each card, then glowing dots keep flowing along them.
  S.trNetwork = (st, p, ctx) => {
    const F = hookFrame(st, p, ctx, { tag: p.tag || 'NETZWERK', SH: p.stageH || 620, tagBg: p.tagBg || '#2f6bff', dot: '#cfe0ff', pulse: '207,224,255', bg: p.bg || 'radial-gradient(circle at 50% 50%, #17223a, #111318 70%)' });
    const { stage, W, SH } = F;
    const TONE = { red: '#ff5b4f', green: '#2fd17f', gold: '#ffd34d', blue: '#5b9dff' };
    const flow = TONE[p.flow || 'gold'];
    const BW = p.boxW || 340, BH = p.boxH || 168, CX = W / 2, CY = SH / 2, CR = p.centerR || 104;
    const svg = C.s('svg', { width: W, height: SH, viewBox: `0 0 ${W} ${SH}`, style: 'position:absolute;left:0;top:0;z-index:1' }, stage);
    const slots = [[18, 18], [W - BW - 18, 18], [18, SH - BH - 18], [W - BW - 18, SH - BH - 18]];
    const nodes = (p.nodes || []).slice(0, 4).map((n, i) => {
      const [x, y] = slots[i], col = TONE[n.tone || 'blue'];
      const bx = x + BW / 2, by = y + BH / 2;
      const line = C.s('line', { x1: CX, y1: CY, x2: bx, y2: by, stroke: col, 'stroke-width': 5, 'stroke-dasharray': '10 10', opacity: 0 }, svg);
      const dots = [0, 1, 2].map(() => C.s('circle', { r: 8, fill: col, opacity: 0, style: `filter:drop-shadow(0 0 8px ${col})` }, svg));
      const box = C.h('div', { style: { position: 'absolute', left: x + 'px', top: y + 'px', width: BW + 'px', height: BH + 'px', borderRadius: '24px', background: 'linear-gradient(160deg,rgba(255,255,255,.10),rgba(255,255,255,.03)), #171a24', border: `3px solid ${col}`, boxShadow: `0 0 24px ${col}44`, zIndex: 3, opacity: 0, overflow: 'hidden' } }, stage);
      const hd = C.h('div', { class: 'ctr', style: { position: 'absolute', left: '16px', top: '14px', right: '12px', gap: '12px', justifyContent: 'flex-start' } }, box);
      const ic = C.h('div', { class: 'ctr', style: { width: '62px', height: '62px', justifyContent: 'center', fontSize: '46px', flex: '0 0 auto' } }, hd);
      if (n.brand) C.chip(n.brand, 60, ic); else if (n.flag) ic.innerHTML = flagIcon(n.flag, 62, 42); else ic.textContent = n.icon || '•';
      const tt = C.h('div', { style: { minWidth: 0 } }, hd);
      C.h('div', { style: { fontSize: (n.nameSize || 30) + 'px', fontWeight: 900, color: '#fff', lineHeight: 1.05, whiteSpace: 'nowrap' } }, tt, n.name);
      if (n.sub) C.h('div', { style: { fontSize: '20px', fontWeight: 800, color: 'rgba(255,255,255,.6)', marginTop: '4px', whiteSpace: 'nowrap' } }, tt, n.sub);
      const fact = C.h('div', { style: { position: 'absolute', left: '16px', right: '16px', bottom: '14px', padding: '8px 12px', borderRadius: '12px', background: col, color: n.tone === 'gold' || n.tone === 'green' ? '#1a1a1a' : '#fff', fontSize: (n.factSize || 23) + 'px', fontWeight: 900, textAlign: 'center', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis', opacity: 0 } }, box, n.fact || '');
      const at = n.at ?? (p.nodesAt ?? 1.0) + i * (p.nodeStep ?? 0.9);
      ctx.cue('whoosh', at, 0.4); ctx.cue('pop', at + 0.3, 0.45); ctx.cue(n.tone === 'red' ? 'alert' : 'blip', at + 0.6, 0.35);
      return { line, dots, box, fact, at, bx, by };
    });
    const ring = C.h('div', { style: { position: 'absolute', left: CX - CR + 'px', top: CY - CR + 'px', width: CR * 2 + 'px', height: CR * 2 + 'px', borderRadius: '50%', border: `4px solid ${flow}`, opacity: 0, zIndex: 4 } }, stage);
    const ctr = C.h('div', { class: 'ctr', style: { position: 'absolute', left: CX - CR + 'px', top: CY - CR + 'px', width: CR * 2 + 'px', height: CR * 2 + 'px', borderRadius: '50%', flexDirection: 'column', justifyContent: 'center', gap: '6px', background: 'radial-gradient(circle at 40% 35%, #2c3450, #0f1220)', border: `5px solid ${flow}`, boxShadow: `0 0 40px ${flow}88`, zIndex: 5, opacity: 0 } }, stage);
    const c = p.center || {};
    const cIc = C.h('div', { class: 'ctr', style: { gap: '6px', justifyContent: 'center', fontSize: '64px' } }, ctr);
    if (c.flags) c.flags.forEach((f) => { const d = C.h('div', {}, cIc); d.innerHTML = flagIcon(f, 64, 43); });
    else if (c.brand) C.chip(c.brand, 86, cIc); else cIc.textContent = c.icon || '⚡';
    if (c.label) C.h('div', { style: { fontSize: (c.labelSize || 24) + 'px', fontWeight: 900, color: '#fff', textAlign: 'center', lineHeight: 1.05, padding: '0 10px' } }, ctr, c.label);
    const cAt = p.centerAt ?? 0.3;
    ctx.cue('impact', cAt + 0.1, 0.5); ctx.cue('shine', cAt + 0.3, 0.35);
    const last = nodes.length ? nodes[nodes.length - 1].at : cAt;
    F.cues(last + 1.0, last + 1.6);
    return (t) => {
      T.enter(F.card, t);
      popIn(ctr, t, cAt, 0);
      const ph = ((t - cAt) * 0.9) % 1; ring.style.opacity = t > cAt + 0.3 ? 0.8 * (1 - ph) : 0; ring.style.transform = `scale(${1 + ph * 0.5})`;
      nodes.forEach((n) => {
        const kl = C.k(t, n.at, 0.4, 'out');
        n.line.setAttribute('opacity', kl > 0 ? 0.85 : 0);
        n.line.setAttribute('x2', CX + (n.bx - CX) * kl); n.line.setAttribute('y2', CY + (n.by - CY) * kl);
        n.line.setAttribute('stroke-dashoffset', -t * 40);
        n.dots.forEach((d, j) => {
          const u = ((t - n.at - 0.4) * 0.7 + j / 3) % 1;
          d.setAttribute('opacity', t > n.at + 0.5 ? Math.sin(Math.PI * u) : 0);
          d.setAttribute('cx', CX + (n.bx - CX) * u); d.setAttribute('cy', CY + (n.by - CY) * u);
        });
        popIn(n.box, t, n.at + 0.3, 0);
        n.fact.style.opacity = C.k(t, n.at + 0.6, 0.2); n.fact.style.transform = `translateY(${(1 - C.k(t, n.at + 0.6, 0.3, 'out')) * 16}px)`;
      });
      F.fin(t);
    };
  };

  // -------------------------------------------------------------- trUpside ---
  // Price ladder: a vertical price axis with labelled levels (e.g. 52-week
  // high, analyst target, today). Lines sweep in, values count; arrows grow
  // between levels with a % pill (red down from the high, green up to the
  // target); the "today" level pulses.
  S.trUpside = (st, p, ctx) => {
    const F = hookFrame(st, p, ctx, { tag: p.tag || 'KURS-CHECK', SH: p.stageH || 600, tagBg: '#b8860b', dot: '#ffe9a8', pulse: '255,233,168', bg: 'radial-gradient(circle at 30% 50%, #22201a, #121317 70%)' });
    const { stage, W, SH } = F;
    const TONE = { red: '#ff5b4f', green: '#2fd17f', gold: '#ffd34d', blue: '#5b9dff', white: '#e7e9ee' };
    const lo = p.lo, hi = p.hi, Y = (v) => 40 + (hi - v) / (hi - lo) * (SH - 80);
    const LX = 40, RX = W - 40;
    const marks = (p.marks || []).map((m, i) => {
      const col = TONE[m.tone || 'white'], y = Y(m.value);
      const ln = C.h('div', { style: { position: 'absolute', left: LX + 'px', width: (RX - LX) + 'px', top: y + 'px', borderTop: `${m.now ? 6 : 4}px ${m.dashed ? 'dashed' : 'solid'} ${col}`, boxShadow: m.now ? `0 0 18px ${col}` : 'none', transformOrigin: '0 0', opacity: 0, zIndex: 2 } }, stage);
      const lab = C.h('div', { style: { position: 'absolute', left: (m.labelX ?? LX) + 'px', top: (m.below ? y + 12 : y - 62) + 'px', display: 'flex', alignItems: 'baseline', gap: '12px', opacity: 0, zIndex: 3, whiteSpace: 'nowrap' } }, stage);
      C.h('span', { style: { fontSize: '26px', fontWeight: 900, color: 'rgba(255,255,255,.75)' } }, lab, m.label);
      const v = C.h('span', { style: { fontSize: (m.size || 42) + 'px', fontWeight: 900, color: col, fontVariantNumeric: 'tabular-nums', textShadow: `0 0 16px ${col}66` } }, lab, '');
      const at = m.at ?? 0.4 + i * 0.6;
      ctx.cue('whoosh', at, 0.35); T.countSfx(ctx, m.text, at + 0.15, 0.6);
      return { ln, lab, v, m, at, y, col };
    });
    const arrows = (p.arrows || []).map((a) => {
      const col = TONE[a.tone || 'green'], y1 = Y(a.from), y2 = Y(a.to), x = a.x ?? W * 0.72;
      const up = y2 < y1;
      const shaft = C.h('div', { style: { position: 'absolute', left: x - 6 + 'px', width: '12px', top: Math.min(y1, y2) + 'px', height: Math.abs(y2 - y1) + 'px', background: col, borderRadius: '6px', boxShadow: `0 0 16px ${col}`, transformOrigin: up ? '50% 100%' : '50% 0', opacity: 0, zIndex: 4 } }, stage);
      const head = C.h('div', { style: { position: 'absolute', left: x - 22 + 'px', top: (up ? y2 - 10 : y2 - 26) + 'px', width: 0, height: 0, borderLeft: '22px solid transparent', borderRight: '22px solid transparent', [up ? 'borderBottom' : 'borderTop']: `34px solid ${col}`, opacity: 0, zIndex: 4 } }, stage);
      const pill = pillEl(stage, a.text, col, a.tone === 'red' ? '#fff' : '#06331d', a.size || 40, { left: x + 26 + 'px', top: (y1 + y2) / 2 - 30 + 'px', zIndex: 5, boxShadow: `0 0 26px ${col}99` });
      const at = a.at ?? 3;
      ctx.cue(up ? 'riser' : 'downer', at, 0.4); ctx.cue(up ? 'success' : 'impact', at + 0.6, 0.5);
      return { shaft, head, pill, at };
    });
    const nowM = marks.find((m) => m.m.now);
    const last = Math.max(0, ...arrows.map((a) => a.at), ...marks.map((m) => m.at));
    F.cues(last + 1.0, last + 1.6);
    return (t) => {
      T.enter(F.card, t);
      marks.forEach((o) => {
        o.ln.style.opacity = C.k(t, o.at, 0.1); o.ln.style.transform = `scaleX(${C.k(t, o.at, 0.5, 'out')})`;
        o.lab.style.opacity = C.k(t, o.at + 0.1, 0.2);
        o.v.textContent = C.count(o.m.text, C.k(t, o.at + 0.15, 0.6, 'out'));
        if (o === nowM && t > o.at + 0.6) o.ln.style.boxShadow = `0 0 ${12 + 14 * Math.abs(Math.sin(t * 4))}px ${o.col}`;
      });
      arrows.forEach((a) => {
        const k = C.k(t, a.at, 0.6, 'out'); a.shaft.style.opacity = k > 0 ? 1 : 0; a.shaft.style.transform = `scaleY(${k})`;
        a.head.style.opacity = C.k(t, a.at + 0.5, 0.1); popIn(a.pill, t, a.at + 0.6, -3);
      });
      F.fin(t);
    };
  };

  // ------------------------------------------------------- premium helpers ---
  // Spring easing (damped oscillation) for a more physical, "Remotion-like" feel.
  const spring = (t, at, dur = 0.7, damp = 7, freq = 13) => { const x = (t - at) / dur; if (x <= 0) return 0; if (x >= 1.6) return 1; return 1 - Math.exp(-damp * x) * Math.cos(freq * x); };
  const CLAUDE_OR = '#d97757';
  const claudeMark = (parent, size) => { const d = C.h('div', { class: 'ctr', style: { width: size + 'px', height: size + 'px', borderRadius: size * 0.28 + 'px', background: CLAUDE_OR, color: '#fff', fontSize: size * 0.62 + 'px', fontWeight: 900, flex: 'none', boxShadow: `0 0 ${size * 0.4}px ${CLAUDE_OR}88` } }, parent, '✳'); return d; };
  const gridBg = (stage, W, SH, col = 'rgba(255,255,255,.045)') => C.h('div', { style: { position: 'absolute', inset: 0, backgroundImage: `linear-gradient(${col} 2px, transparent 2px), linear-gradient(90deg, ${col} 2px, transparent 2px)`, backgroundSize: '64px 64px', WebkitMaskImage: 'radial-gradient(ellipse at 50% 50%, #000 30%, transparent 80%)', maskImage: 'radial-gradient(ellipse at 50% 50%, #000 30%, transparent 80%)', zIndex: 0 } }, stage);

  // ------------------------------------------------------- trClaudeVault ---
  // Premium hook / reveal: Claude chat line on top, a stake counter flies
  // bills into a steel vault door; the vault window shows the picked stock
  // blurred behind a padlock. mode 'lock' keeps it hidden, mode 'reveal'
  // pops the padlock, clears the blur and shows the brand with rays.
  S.trClaudeVault = (st, p, ctx) => {
    const F = hookFrame(st, p, ctx, { tag: p.tag || 'EXPERIMENT', SH: p.stageH || 640, tagBg: CLAUDE_OR, dot: '#ffe2d6', pulse: '255,226,214', bg: 'radial-gradient(circle at 62% 58%, #2a2118, #111318 68%)' });
    const { stage, W, SH } = F;
    gridBg(stage, W, SH);
    const reveal = p.mode === 'reveal', G = '#2fd17f', GOLD = '#ffd34d';
    // chat row
    const row = C.h('div', { class: 'ctr', style: { position: 'absolute', left: '24px', right: '24px', top: '22px', gap: '16px', justifyContent: 'flex-start', zIndex: 5, opacity: 0 } }, stage);
    claudeMark(row, 66);
    const bub = C.h('div', { style: { flex: 1, padding: '16px 22px', borderRadius: '22px 22px 22px 6px', background: 'rgba(255,255,255,.08)', border: '2px solid rgba(255,255,255,.14)', color: '#fff', fontSize: (p.promptSize || 29) + 'px', fontWeight: 800, lineHeight: 1.2, minHeight: '72px', backdropFilter: 'blur(6px)' } }, row);
    const btx = C.h('span', {}, bub), cur = C.h('span', { style: { color: CLAUDE_OR } }, bub, '▌');
    const full = p.prompt || '';
    // vault
    const VX = W * 0.64, VY = 372, VR = 178;
    const halo = C.h('div', { style: { position: 'absolute', left: VX - 260 + 'px', top: VY - 260 + 'px', width: '520px', height: '520px', borderRadius: '50%', background: `radial-gradient(circle, ${reveal ? 'rgba(47,209,127,.35)' : 'rgba(255,211,77,.22)'}, transparent 65%)`, zIndex: 1, opacity: 0 } }, stage);
    const rays = C.h('div', { style: { position: 'absolute', left: VX - 330 + 'px', top: VY - 330 + 'px', width: '660px', height: '660px', borderRadius: '50%', background: 'repeating-conic-gradient(rgba(255,230,140,.20) 0deg 8deg, transparent 8deg 22deg)', WebkitMaskImage: 'radial-gradient(circle, #000 25%, transparent 68%)', maskImage: 'radial-gradient(circle, #000 25%, transparent 68%)', opacity: 0, zIndex: 1 } }, stage);
    const door = C.h('div', { style: { position: 'absolute', left: VX - VR + 'px', top: VY - VR + 'px', width: VR * 2 + 'px', height: VR * 2 + 'px', borderRadius: '50%', background: 'radial-gradient(circle at 35% 30%, #5b616b, #2b2f36 55%, #17191d)', border: '10px solid #3a3f47', boxShadow: 'inset 0 0 0 6px rgba(255,255,255,.06), 0 30px 60px rgba(0,0,0,.6)', zIndex: 2, opacity: 0 } }, stage);
    const bolts = [...Array(10)].map((_, i) => { const a = i / 10 * Math.PI * 2; return C.h('div', { style: { position: 'absolute', left: VR - 9 + Math.cos(a) * (VR - 26) + 'px', top: VR - 9 + Math.sin(a) * (VR - 26) + 'px', width: '18px', height: '18px', borderRadius: '50%', background: 'radial-gradient(circle at 35% 35%, #c9ced6, #6d737c)' } }, door); });
    const wheel = C.h('div', { style: { position: 'absolute', left: VR - 130 + 'px', top: VR - 130 + 'px', width: '260px', height: '260px', borderRadius: '50%', border: '4px dashed rgba(255,255,255,.12)' } }, door);
    // window with blurred ticker
    const WW = 270, WH = 150;
    const win = C.h('div', { class: 'ctr', style: { position: 'absolute', left: VX - WW / 2 + 'px', top: VY - WH / 2 - 10 + 'px', width: WW + 'px', height: WH + 'px', borderRadius: '24px', background: reveal ? '#fff' : 'linear-gradient(160deg,#f4f5f7,#dfe2e6)', boxShadow: '0 0 0 6px rgba(0,0,0,.35), 0 16px 40px rgba(0,0,0,.5)', zIndex: 3, gap: '14px', opacity: 0, overflow: 'hidden' } }, stage);
    const inside = C.h('div', { class: 'ctr', style: { gap: '14px' } }, win);
    if (p.brand) C.chip(p.brand, 78, inside); else C.h('div', { class: 'ctr', style: { width: '78px', height: '78px', borderRadius: '20px', background: '#c9a227', color: '#fff', fontSize: '46px', fontWeight: 900 } }, inside, '?');
    const nmCol = C.h('div', {}, inside);
    C.h('div', { style: { fontSize: '34px', fontWeight: 900, color: INK, whiteSpace: 'nowrap', lineHeight: 1.05 } }, nmCol, p.name || 'Aktie');
    C.h('div', { style: { fontSize: '22px', fontWeight: 800, color: GR, whiteSpace: 'nowrap' } }, nmCol, p.ticker || '');
    // padlock
    const lock = C.h('div', { style: { position: 'absolute', left: VX - 56 + 'px', top: VY + WH / 2 - 54 + 'px', width: '112px', height: '130px', zIndex: 6, opacity: 0 } }, stage);
    const shackle = C.h('div', { style: { position: 'absolute', left: '20px', top: '0px', width: '72px', height: '78px', borderRadius: '36px 36px 0 0', border: '14px solid #c7ccd3', borderBottom: 'none', boxSizing: 'border-box', transformOrigin: '86% 100%' } }, lock);
    const lb = C.h('div', { class: 'ctr', style: { position: 'absolute', left: 0, top: '52px', width: '112px', height: '78px', borderRadius: '18px', background: `linear-gradient(160deg, #ffe08a, ${GOLD} 45%, #b8860b)`, boxShadow: '0 10px 26px rgba(0,0,0,.5), 0 0 30px rgba(255,211,77,.45)' } }, lock);
    C.h('div', { style: { width: '16px', height: '30px', borderRadius: '8px', background: '#5a4300' } }, lb);
    // stake counter + flying bills (left)
    const stake = C.h('div', { style: { position: 'absolute', left: '34px', top: '150px', zIndex: 5, opacity: 0 } }, stage);
    C.h('div', { style: { fontSize: '26px', fontWeight: 900, color: 'rgba(255,255,255,.55)', letterSpacing: '2px' } }, stake, p.stakeLabel || 'EINSATZ');
    const sv = C.h('div', { style: { fontSize: '84px', fontWeight: 900, color: GOLD, letterSpacing: '-3px', lineHeight: 1, textShadow: '0 0 26px rgba(255,211,77,.55)', fontVariantNumeric: 'tabular-nums', whiteSpace: 'nowrap' } }, stake, '');
    const bills = [...Array(7)].map((_, i) => C.h('div', { style: { position: 'absolute', left: '80px', top: '280px', width: '120px', height: '62px', borderRadius: '10px', background: 'linear-gradient(135deg,#8fd19e,#3c9a5f)', border: '3px solid rgba(255,255,255,.55)', boxShadow: '0 8px 18px rgba(0,0,0,.4)', zIndex: 4, opacity: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '30px', fontWeight: 900, color: '#fff' } }, stage, '€'));
    // bottom chips
    const chips = (p.chips || []).map((c, i) => pillEl(stage, c.text, c.bg || 'rgba(255,255,255,.1)', c.color || '#fff', c.size || 28, { left: (c.x ?? (34 + i * 0)) + 'px', top: (c.y ?? (SH - 76 - i * 0)) + 'px', border: `2px solid ${c.bd || 'rgba(255,255,255,.18)'}`, zIndex: 6 }));
    const res = p.result ? pillEl(stage, p.result, reveal ? G : 'rgba(255,211,77,.16)', reveal ? '#05331b' : GOLD, 34, { left: (p.resultX ?? VX) + 'px', top: (p.resultY ?? (VY + VR - 30)) + 'px', zIndex: 7, border: reveal ? 'none' : '2px solid rgba(255,211,77,.5)' }) : null;
    const sp = C.h('div', { style: { position: 'absolute', inset: 0, overflow: 'hidden', zIndex: 5, pointerEvents: 'none' } }, stage);
    const sparks = [...Array(18)].map((_, i) => ({ el: C.h('div', { style: { position: 'absolute', left: VX + 'px', top: VY + 'px', fontSize: 20 + C.rand(i + 5) * 26 + 'px', color: i % 3 ? GOLD : '#fff', textShadow: '0 0 14px rgba(255,216,77,.9)', opacity: 0 } }, sp, i % 2 ? '✦' : '✧'), a: i / 18 * Math.PI * 2 + C.rand(i) * 0.3, d: 150 + C.rand(i * 3) * 150, ph: C.rand(i * 7) }));
    // timing
    const typeAt = p.typeAt ?? 0.3, typeDur = p.typeDur ?? 1.6, doorAt = p.doorAt ?? 0.5, stakeAt = p.stakeAt ?? 1.2, flyAt = p.flyAt ?? 1.7, lockAt = p.lockAt ?? 3.0, rAt = p.revealAt ?? 1.4;
    ctx.cue('whoosh', doorAt, 0.5);
    for (let i = 0; i < 6; i++) ctx.cue('tick', typeAt + typeDur * i / 6, 0.28);
    if (!reveal) { ctx.cue('cash', stakeAt + 0.4, 0.6); ctx.cue('whoosh', flyAt, 0.4); ctx.cue('coins', flyAt + 0.5, 0.5); ctx.cue('lock', lockAt, 0.8); ctx.cue('impact', lockAt + 0.05, 0.4); }
    else { ctx.cue('riser', rAt - 0.9, 0.4); ctx.cue('lock', rAt, 0.7); ctx.cue('impact', rAt + 0.25, 0.6); ctx.cue('shine', rAt + 0.3, 0.6); ctx.cue('success', rAt + 0.9, 0.5); }
    chips.forEach((c, i) => ctx.cue('pop', (p.chips[i].at ?? lockAt + 0.6 + i * 0.4), 0.4));
    if (res) ctx.cue('pop', p.resultAt ?? (reveal ? rAt + 1.0 : lockAt + 1.4), 0.5);
    F.cues((reveal ? rAt : lockAt) + 1.4, (reveal ? rAt : lockAt) + 1.9);
    return (t) => {
      T.enter(F.card, t);
      row.style.opacity = C.k(t, 0.1, 0.2); row.style.transform = `translateY(${(1 - C.k(t, 0.1, 0.4, 'out')) * -20}px)`;
      const n = Math.round(full.length * C.k(t, typeAt, typeDur, 'linear')); btx.textContent = full.slice(0, n); cur.style.opacity = (t * 2.4) % 1 < 0.55 ? 1 : 0;
      const kd = spring(t, doorAt, 0.8);
      door.style.opacity = C.k(t, doorAt, 0.15); door.style.transform = `scale(${0.6 + 0.4 * kd}) rotate(${(1 - kd) * -40 + (reveal ? 0 : 0)}deg)`;
      wheel.style.transform = `rotate(${t * (reveal && t > rAt ? 160 : 30)}deg)`;
      halo.style.opacity = 0.9 * C.k(t, doorAt + 0.3, 0.6) * (0.85 + 0.15 * Math.sin(t * 3));
      win.style.opacity = C.k(t, doorAt + 0.3, 0.2); win.style.transform = `scale(${0.7 + 0.3 * spring(t, doorAt + 0.3, 0.7)})`;
      const blur = reveal ? 12 * (1 - C.k(t, rAt + 0.15, 0.45, 'out')) : 12;
      inside.style.filter = `blur(${blur}px)`; inside.style.opacity = reveal ? 0.35 + 0.65 * C.k(t, rAt + 0.15, 0.4) : 0.55;
      if (!reveal) {
        stake.style.opacity = C.k(t, stakeAt, 0.15); sv.textContent = C.count(p.stake || '5.000 €', C.k(t, stakeAt, 0.8, 'out'));
        bills.forEach((b, i) => { const at = flyAt + i * 0.12, k = C.k(t, at, 0.6, 'inOut'); b.style.opacity = t < at ? 0 : 1 - C.k(t, at + 0.5, 0.12); const x = 80 + (VX - 60 - 80) * k, y = 280 - Math.sin(Math.PI * k) * 120 + (VY - 30 - 280) * k; b.style.left = x + 'px'; b.style.top = y + 'px'; b.style.transform = `rotate(${-15 + 40 * k + i * 4}deg) scale(${1 - 0.5 * k})`; });
        const kl = spring(t, lockAt, 0.6); lock.style.opacity = C.k(t, lockAt, 0.08); lock.style.transform = `translateY(${(1 - kl) * -90}px) scale(${0.6 + 0.4 * kl})`;
        shackle.style.transform = `translateY(${(1 - C.k(t, lockAt + 0.15, 0.2, 'back')) * -18}px)`;
        F.extraShake = t > lockAt && t < lockAt + 0.25 ? Math.sin(t * 90) * 5 : 0;
      } else {
        stake.style.opacity = 0;
        lock.style.opacity = t < rAt + 0.35 ? 1 : 1 - C.k(t, rAt + 0.35, 0.3);
        const ko = C.k(t, rAt, 0.25, 'back'); shackle.style.transform = `translateY(${-26 * ko}px) rotate(${-30 * ko}deg)`;
        const kf = C.k(t, rAt + 0.3, 0.6, 'in'); lock.style.transform = `translateY(${kf * 260}px) rotate(${kf * 40}deg)` + (t < rAt ? ` translateX(${Math.sin(t * 40) * 3 * C.k(t, rAt - 0.6, 0.3)}px)` : '');
        rays.style.opacity = 0.9 * C.k(t, rAt + 0.25, 0.4); rays.style.transform = `rotate(${t * 20}deg)`;
        sparks.forEach((o) => { const kb = C.k(t, rAt + 0.25, 0.9, 'out'), tw = 0.5 + 0.5 * Math.sin(t * 6 + o.ph * 10); o.el.style.opacity = t < rAt + 0.25 ? 0 : (1 - C.k(t, rAt + 0.9, 0.6)) * 0.95 + 0.3 * tw * C.k(t, rAt + 1.2, 0.3); o.el.style.transform = `translate(-50%,-50%) translate(${Math.cos(o.a) * o.d * kb}px, ${Math.sin(o.a) * o.d * 0.7 * kb}px) scale(${(0.4 + kb * 0.7) * (0.7 + 0.5 * tw)})`; });
        win.style.boxShadow = t > rAt + 0.2 ? `0 0 0 6px ${G}, 0 0 ${40 + 10 * Math.sin(t * 5)}px ${G}aa` : win.style.boxShadow;
        F.extraShake = t > rAt + 0.25 && t < rAt + 0.5 ? Math.sin(t * 90) * 6 : 0;
      }
      chips.forEach((c, i) => popIn(c, t, p.chips[i].at ?? lockAt + 0.6 + i * 0.4));
      if (res) popIn(res, t, p.resultAt ?? (reveal ? rAt + 1.0 : lockAt + 1.4), 0, 'translateX(-50%)');
      F.fin(t);
    };
  };

  // -------------------------------------------------------- trClaudeChat ---
  // Dark chat app: user prompt types into a right bubble, then Claude answers
  // with a "thinking" shimmer and a checklist that ticks off one by one.
  S.trClaudeChat = (st, p, ctx) => {
    const F = hookFrame(st, p, ctx, { tag: p.tag || 'DER PROMPT', SH: p.stageH || 640, tagBg: CLAUDE_OR, dot: '#ffe2d6', pulse: '255,226,214', bg: 'linear-gradient(180deg,#1b1d22,#121317)' });
    const { stage, W, SH } = F;
    const bar = C.h('div', { class: 'ctr', style: { position: 'absolute', left: 0, right: 0, top: 0, height: '86px', padding: '0 26px', justifyContent: 'flex-start', gap: '14px', borderBottom: '2px solid rgba(255,255,255,.08)', background: 'rgba(255,255,255,.03)', zIndex: 3 } }, stage);
    claudeMark(bar, 50);
    const bt = C.h('div', {}, bar);
    C.h('div', { style: { fontSize: '30px', fontWeight: 900, color: '#fff', lineHeight: 1 } }, bt, 'Claude');
    C.h('div', { style: { fontSize: '20px', fontWeight: 700, color: 'rgba(255,255,255,.5)' } }, bt, p.barSub || 'Aktienanalyse · Experiment');
    const u = C.h('div', { style: { position: 'absolute', right: '26px', top: '110px', maxWidth: '640px', padding: '18px 24px', borderRadius: '24px 24px 6px 24px', background: '#2f6bff', color: '#fff', fontSize: (p.promptSize || 30) + 'px', fontWeight: 800, lineHeight: 1.22, zIndex: 3, opacity: 0 } }, stage);
    const ut = C.h('span', {}, u), uc = C.h('span', { style: { opacity: 0.8 } }, u, '▌');
    const full = p.prompt || '';
    const ans = C.h('div', { style: { position: 'absolute', left: '26px', right: '120px', top: (p.ansTop || 300) + 'px', zIndex: 3 } }, stage);
    const ah = C.h('div', { class: 'ctr', style: { justifyContent: 'flex-start', gap: '12px', opacity: 0 } }, ans);
    claudeMark(ah, 40);
    const think = C.h('div', { style: { fontSize: '26px', fontWeight: 800, color: 'rgba(255,255,255,.75)', backgroundImage: 'linear-gradient(90deg, rgba(255,255,255,.45) 0%, #fff 50%, rgba(255,255,255,.45) 100%)', backgroundSize: '200% 100%', WebkitBackgroundClip: 'text', backgroundClip: 'text', WebkitTextFillColor: 'transparent' } }, ah, p.thinking || 'Claude analysiert …');
    const items = (p.checks || []).map((c, i) => {
      const r = C.h('div', { class: 'ctr', style: { justifyContent: 'flex-start', gap: '16px', marginTop: '16px', padding: '14px 18px', borderRadius: '18px', background: 'rgba(255,255,255,.05)', border: '2px solid rgba(255,255,255,.08)', opacity: 0 } }, ans);
      const ck = C.h('div', { class: 'ctr', style: { width: '42px', height: '42px', borderRadius: '50%', background: 'rgba(255,255,255,.1)', color: '#fff', fontSize: '26px', fontWeight: 900, flex: 'none' } }, r, '');
      const tx = C.h('div', { style: { fontSize: (c.size || 28) + 'px', fontWeight: 800, color: '#fff', whiteSpace: 'nowrap' } }, r); tx.innerHTML = T.rich(c.text, c.accent || '#2fd17f');
      return { r, ck, c };
    });
    const typeAt = p.typeAt ?? 0.4, typeDur = p.typeDur ?? 2.0, ansAt = p.ansAt ?? typeAt + typeDur + 0.3, chkAt = p.checksAt ?? ansAt + 0.6, step = p.checkStep ?? 0.7;
    ctx.cue('pop', typeAt - 0.1, 0.4); for (let i = 0; i < 8; i++) ctx.cue('tick', typeAt + typeDur * i / 8, 0.26);
    ctx.cue('blip', ansAt, 0.4);
    items.forEach((o, i) => { ctx.cue('whoosh', chkAt + i * step, 0.25); ctx.cue('ding', chkAt + i * step + 0.3, 0.45); });
    F.cues(chkAt + items.length * step + 0.3, chkAt + items.length * step + 0.8);
    return (t) => {
      T.enter(F.card, t);
      u.style.opacity = C.k(t, typeAt - 0.1, 0.15); u.style.transform = `translateY(${(1 - spring(t, typeAt - 0.1, 0.6)) * 30}px)`;
      ut.textContent = full.slice(0, Math.round(full.length * C.k(t, typeAt, typeDur, 'linear'))); uc.style.display = t > typeAt + typeDur + 0.2 ? 'none' : 'inline'; uc.style.opacity = (t * 2.4) % 1 < 0.55 ? 1 : 0;
      ah.style.opacity = C.k(t, ansAt, 0.2); think.style.backgroundPosition = `${-(t * 120) % 200}% 0`;
      items.forEach((o, i) => {
        const at = chkAt + i * step; o.r.style.opacity = C.k(t, at, 0.15); o.r.style.transform = `translateX(${(1 - spring(t, at, 0.6)) * -40}px)`;
        const done = t > at + 0.3; o.ck.textContent = done ? '✓' : '';
        o.ck.style.background = done ? '#1fae5b' : 'rgba(255,255,255,.1)'; o.ck.style.transform = `scale(${done ? 0.7 + 0.3 * spring(t, at + 0.3, 0.5) : 1})`;
        o.r.style.borderColor = done ? 'rgba(47,209,127,.45)' : 'rgba(255,255,255,.08)';
      });
      F.fin(t);
    };
  };

  // ------------------------------------------------------------ trSeason ---
  // Seasonality: a December calendar strip (21–31) with the year-end window
  // glowing, then a 20-tile waffle that fills "wins" one by one, plus two
  // stat tiles (hit rate, average move). `locked` hides the stock's name.
  S.trSeason = (st, p, ctx) => {
    const F = hookFrame(st, p, ctx, { tag: p.tag || 'SAISON-CHECK', SH: p.stageH || 600, tagBg: '#1fae5b', dot: '#c8ffe0', pulse: '200,255,224', bg: 'radial-gradient(circle at 50% 30%, #13281c, #111318 70%)' });
    const { stage, W, SH } = F;
    gridBg(stage, W, SH);
    const G = '#2fd17f', RDL = '#ff5b4f';
    // header line: stock (or lock) + window
    const hd = C.h('div', { class: 'ctr', style: { position: 'absolute', left: '26px', right: '26px', top: '20px', justifyContent: 'space-between', zIndex: 3, opacity: 0 } }, stage);
    const hl = C.h('div', { class: 'ctr', style: { gap: '12px' } }, hd);
    if (p.locked) C.h('div', { class: 'ctr', style: { width: '52px', height: '52px', borderRadius: '14px', background: 'linear-gradient(160deg,#ffe08a,#b8860b)', fontSize: '28px' } }, hl, '🔒');
    else if (p.brand) C.chip(p.brand, 52, hl);
    C.h('div', { style: { fontSize: '30px', fontWeight: 900, color: '#fff', filter: p.locked ? 'blur(0px)' : 'none' } }, hl, p.locked ? '??? (gesperrt)' : (p.name || ''));
    C.h('div', { style: { fontSize: '24px', fontWeight: 800, color: 'rgba(255,255,255,.55)' } }, hd, p.span || 'letzte 20 Jahre');
    // calendar strip
    const days = p.days || [21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31], win = p.window || [24, 31];
    const CW = (W - 52 - (days.length - 1) * 8) / days.length, CY = 92;
    const cells = days.map((d, i) => {
      const x = 26 + i * (CW + 8), inW = d >= win[0] && d <= win[1];
      const c = C.h('div', { class: 'ctr', style: { position: 'absolute', left: x + 'px', top: CY + 'px', width: CW + 'px', height: '76px', borderRadius: '14px', flexDirection: 'column', background: 'rgba(255,255,255,.06)', border: '2px solid rgba(255,255,255,.08)', color: '#fff', zIndex: 2, opacity: 0 } }, stage);
      C.h('div', { style: { fontSize: '30px', fontWeight: 900, lineHeight: 1 } }, c, String(d));
      C.h('div', { style: { fontSize: '15px', fontWeight: 800, color: 'rgba(255,255,255,.45)', marginTop: '4px' } }, c, (p.marks || {})[d] || 'DEZ');
      return { c, inW, i };
    });
    const wi = days.indexOf(win[0]), wj = days.indexOf(win[1]);
    const bracket = C.h('div', { style: { position: 'absolute', left: 26 + wi * (CW + 8) - 6 + 'px', top: CY - 6 + 'px', width: (wj - wi + 1) * (CW + 8) - 8 + 12 + 'px', height: '88px', borderRadius: '18px', border: `4px solid ${G}`, boxShadow: `0 0 24px ${G}88, inset 0 0 24px ${G}33`, zIndex: 3, opacity: 0, transformOrigin: 'left center' } }, stage);
    const bl = pillEl(stage, p.windowLabel || '🎄 Jahresend-Fenster', G, '#05331b', 22, { left: 26 + wi * (CW + 8) + 'px', top: CY + 90 + 'px', zIndex: 4 });
    // waffle
    const N = p.total || 20, WINS = p.wins ?? 13, cols = 10, TW = (W - 52 - (cols - 1) * 10) / cols, TY = 232, TH = 62;
    const tiles = [...Array(N)].map((_, i) => C.h('div', { class: 'ctr', style: { position: 'absolute', left: 26 + (i % cols) * (TW + 10) + 'px', top: TY + Math.floor(i / cols) * (TH + 10) + 'px', width: TW + 'px', height: TH + 'px', borderRadius: '14px', background: 'rgba(255,255,255,.07)', border: '2px solid rgba(255,255,255,.08)', color: '#fff', fontSize: '28px', fontWeight: 900, zIndex: 2, opacity: 0 } }, stage, ''));
    // stats
    const SY = TY + 2 * (TH + 10) + 26, SW2 = (W - 52 - 20) / 2;
    const mkStat = (x, label, col) => { const b = C.h('div', { style: { position: 'absolute', left: x + 'px', top: SY + 'px', width: SW2 + 'px', height: SH - SY - 24 + 'px', borderRadius: '24px', background: 'rgba(255,255,255,.06)', border: `3px solid ${col}66`, padding: '16px 22px', boxSizing: 'border-box', zIndex: 2, opacity: 0 } }, stage); C.h('div', { style: { fontSize: '24px', fontWeight: 800, color: 'rgba(255,255,255,.6)' } }, b, label); const v = C.h('div', { style: { fontSize: '78px', fontWeight: 900, color: col, letterSpacing: '-2px', lineHeight: 1.05, textShadow: `0 0 22px ${col}77`, fontVariantNumeric: 'tabular-nums', whiteSpace: 'nowrap' } }, b, ''); return { b, v }; };
    const s1 = mkStat(26, p.stat1Label || 'Jahre im Plus', G), s2 = mkStat(26 + SW2 + 20, p.stat2Label || 'Ø Rendite im Fenster', '#ffd34d');
    const calAt = p.calAt ?? 0.3, brAt = p.bracketAt ?? 1.0, tilesAt = p.tilesAt ?? 1.6, tStep = p.tileStep ?? 0.09, statAt = tilesAt + N * tStep + 0.2;
    ctx.cue('whoosh', calAt, 0.4); ctx.cue('marker', brAt, 0.5);
    for (let i = 0; i < N; i += 2) ctx.cue(i < WINS ? 'tick' : 'blip', tilesAt + i * tStep, 0.25);
    T.countSfx(ctx, p.stat1 || '13/20', statAt, 0.6); ctx.cue('pop', statAt + 0.5, 0.45); ctx.cue('success', statAt + 1.1, 0.4);
    F.cues(statAt + 1.3, statAt + 1.8);
    return (t) => {
      T.enter(F.card, t);
      hd.style.opacity = C.k(t, 0.15, 0.2);
      cells.forEach((o) => { const at = calAt + o.i * 0.04; o.c.style.opacity = C.k(t, at, 0.15) * (o.inW || t < brAt ? 1 : 0.45); o.c.style.transform = `translateY(${(1 - spring(t, at, 0.6)) * 24}px)`; if (o.inW && t > brAt) { o.c.style.background = 'rgba(47,209,127,.14)'; } });
      bracket.style.opacity = C.k(t, brAt, 0.1); bracket.style.transform = `scaleX(${C.k(t, brAt, 0.45, 'inOut')})`; if (t > brAt + 0.5) bracket.style.boxShadow = `0 0 ${20 + 10 * Math.sin(t * 4)}px ${G}99, inset 0 0 24px ${G}33`;
      popIn(bl, t, brAt + 0.4);
      tiles.forEach((el, i) => { const at = tilesAt + i * tStep, win2 = i < WINS; el.style.opacity = C.k(t, at, 0.1); el.style.transform = `scale(${0.4 + 0.6 * spring(t, at, 0.5)})`; if (t > at + 0.1) { el.style.background = win2 ? 'rgba(47,209,127,.85)' : 'rgba(255,91,79,.25)'; el.style.borderColor = win2 ? G : 'rgba(255,91,79,.5)'; el.textContent = win2 ? '▲' : '▼'; el.style.color = win2 ? '#05331b' : RDL; } });
      [s1, s2].forEach((s, j) => { const at = statAt + j * 0.5; s.b.style.opacity = C.k(t, at, 0.15); s.b.style.transform = `translateY(${(1 - spring(t, at, 0.6)) * 30}px)`; s.v.textContent = C.count(j ? (p.stat2 || '+1,7 %') : (p.stat1 || '13 / 20'), C.k(t, at, 0.7, 'out')); });
      F.fin(t);
    };
  };

  // ---------------------------------------------------------- trPushWarn ---
  // Broker-app warning hook: a phone shows the offer with green ticks, then
  // a push notification drops in ("Verbraucherzentrale: Warnung …"), ticks
  // flip to red warnings, a siren triangle pulses on the right.
  S.trPushWarn = (st, p, ctx) => {
    const F = hookFrame(st, p, ctx, { tag: p.tag || 'WARNUNG', SH: p.stageH || 620, tagBg: RD, dot: '#ffd0cc', pulse: '255,208,204', bg: 'radial-gradient(circle at 70% 45%, #2a1416, #121318 70%)' });
    const { stage, W, SH } = F;
    gridBg(stage, W, SH);
    const glow = C.h('div', { style: { position: 'absolute', inset: 0, background: 'radial-gradient(circle at 50% 50%, rgba(229,57,47,.35), transparent 65%)', opacity: 0, zIndex: 1 } }, stage);
    // phone
    const PW = 380, PY = 150, PH = SH - PY - 20, PX = 40;
    const ph = C.h('div', { style: { position: 'absolute', left: PX + 'px', top: PY + 'px', width: PW + 'px', height: PH + 'px', borderRadius: '44px', background: '#0b0c0f', border: '6px solid #2b2e36', boxShadow: '0 20px 50px rgba(0,0,0,.6)', overflow: 'hidden', zIndex: 2, opacity: 0, boxSizing: 'border-box' } }, stage);
    C.h('div', { style: { position: 'absolute', left: '50%', top: '10px', width: '110px', height: '26px', marginLeft: '-55px', borderRadius: '14px', background: '#000' } }, ph);
    const hdr = C.h('div', { class: 'ctr', style: { position: 'absolute', left: '22px', right: '22px', top: '46px', justifyContent: 'flex-start', gap: '12px' } }, ph);
    C.chip('TR', 54, hdr);
    const ht = C.h('div', {}, hdr);
    C.h('div', { style: { fontSize: '25px', fontWeight: 900, color: '#fff', lineHeight: 1 } }, ht, 'Trade Republic');
    C.h('div', { style: { fontSize: '17px', fontWeight: 700, color: 'rgba(255,255,255,.5)', marginTop: '4px' } }, ht, p.appSub || 'Altersvorsorgedepot');
    const rows = (p.rows || []).map((r, i) => {
      const el = C.h('div', { class: 'ctr', style: { position: 'absolute', left: '18px', right: '18px', top: 120 + i * 96 + 'px', height: '80px', justifyContent: 'flex-start', gap: '12px', padding: '0 14px', borderRadius: '20px', background: 'rgba(255,255,255,.06)', border: '2px solid rgba(255,255,255,.08)', opacity: 0, boxSizing: 'border-box' } }, ph);
      C.h('div', { style: { fontSize: '34px' } }, el, r.icon || '•');
      C.h('div', { style: { fontSize: '22px', fontWeight: 900, color: '#fff', flex: 1, minWidth: 0, whiteSpace: 'nowrap' } }, el, r.text);
      const ck = C.h('div', { class: 'ctr', style: { width: '40px', height: '40px', borderRadius: '50%', background: '#1fae5b', color: '#fff', fontSize: '24px', fontWeight: 900, justifyContent: 'center', flex: 'none' } }, el, '✓');
      return { el, ck };
    });
    // push notification
    const push = C.h('div', { class: 'ctr', style: { position: 'absolute', left: '24px', right: '24px', top: '22px', height: '112px', justifyContent: 'flex-start', gap: '18px', padding: '0 22px', borderRadius: '26px', background: 'rgba(32,34,40,.96)', border: '2px solid rgba(255,91,79,.6)', boxShadow: '0 16px 40px rgba(0,0,0,.55), 0 0 30px rgba(229,57,47,.35)', zIndex: 6, opacity: 0, boxSizing: 'border-box' } }, stage);
    C.h('div', { class: 'ctr', style: { width: '68px', height: '68px', borderRadius: '18px', background: RD, fontSize: '38px', justifyContent: 'center', flex: 'none' } }, push, '⚠️');
    const pt = C.h('div', { style: { flex: 1, minWidth: 0 } }, push);
    const pr = C.h('div', { class: 'ctr', style: { justifyContent: 'space-between' } }, pt);
    C.h('div', { style: { fontSize: '24px', fontWeight: 800, color: 'rgba(255,255,255,.6)' } }, pr, (p.pushFrom || 'Verbraucherzentrale').toUpperCase());
    C.h('div', { style: { fontSize: '22px', fontWeight: 700, color: 'rgba(255,255,255,.45)' } }, pr, 'jetzt');
    C.h('div', { style: { fontSize: '36px', fontWeight: 900, color: '#fff', whiteSpace: 'nowrap', marginTop: '2px' } }, pt, p.push || 'Warnung');
    // siren triangle (right)
    const TX = PX + PW + (W - PX - PW) / 2, TY = SH / 2 + 60;
    const rings = [0, 1, 2].map(() => C.h('div', { style: { position: 'absolute', left: TX - 120 + 'px', top: TY - 120 + 'px', width: '240px', height: '240px', borderRadius: '50%', border: '5px solid #ff5b4f', opacity: 0, zIndex: 2 } }, stage));
    const tri = C.h('div', { style: { position: 'absolute', left: TX - 130 + 'px', top: TY - 130 + 'px', width: '260px', height: '260px', zIndex: 3, opacity: 0 } }, stage);
    tri.innerHTML = '<svg viewBox="0 0 100 100" width="260" height="260" style="filter:drop-shadow(0 0 22px rgba(255,91,79,.8))"><path d="M50 8 L94 88 L6 88 Z" fill="#e5392f" stroke="#fff" stroke-width="5" stroke-linejoin="round"/><rect x="45" y="34" width="10" height="30" rx="5" fill="#fff"/><circle cx="50" cy="75" r="6" fill="#fff"/></svg>';
    const lab = pillEl(stage, p.triLabel || 'Verbraucherschützer', '#fff', '#b3211a', 26, { left: TX + 'px', top: TY + 136 + 'px' });
    const appAt = p.appAt ?? 0.2, rowAt = p.rowAt ?? 0.5, pushAt = p.pushAt ?? 1.7, flipAt = pushAt + 0.6, triAt = pushAt + 0.4;
    ctx.cue('whoosh', appAt, 0.35); rows.forEach((_, i) => ctx.cue('ding', rowAt + i * 0.25, 0.3));
    ctx.cue('ping', pushAt, 0.6); ctx.cue('alert', triAt, 0.55); ctx.cue('impact', triAt + 0.05, 0.5);
    rows.forEach((_, i) => ctx.cue('error', flipAt + i * 0.2, 0.35));
    ctx.cue('pop', triAt + 0.6, 0.4);
    F.cues(99, flipAt + 1.2);
    return (t) => {
      T.enter(F.card, t);
      ph.style.opacity = C.k(t, appAt, 0.15); ph.style.transform = `translateY(${(1 - spring(t, appAt, 0.7)) * 60}px)`;
      rows.forEach((r, i) => {
        const at = rowAt + i * 0.25; r.el.style.opacity = C.k(t, at, 0.15); r.el.style.transform = `translateX(${(1 - spring(t, at, 0.6)) * -40}px)`;
        const bad = t > flipAt + i * 0.2; r.ck.textContent = bad ? '!' : '✓'; r.ck.style.background = bad ? RD : '#1fae5b';
        r.ck.style.transform = `scale(${bad ? 0.6 + 0.4 * spring(t, flipAt + i * 0.2, 0.5) : 1})`;
        r.el.style.borderColor = bad ? 'rgba(255,91,79,.6)' : 'rgba(255,255,255,.08)'; r.el.style.background = bad ? 'rgba(229,57,47,.14)' : 'rgba(255,255,255,.06)';
      });
      push.style.opacity = C.k(t, pushAt, 0.1); push.style.transform = `translateY(${(1 - spring(t, pushAt, 0.7, 12, 2.2)) * -150}px)`;
      const kt = spring(t, triAt, 0.6); tri.style.opacity = C.k(t, triAt, 0.1); tri.style.transform = `scale(${kt * (1 + 0.04 * Math.sin(t * 10) * (t > triAt + 0.5 ? 1 : 0))})`;
      rings.forEach((r, i) => { if (t < triAt) { r.style.opacity = 0; return; } const q = ((t - triAt) * 0.8 + i / 3) % 1; r.style.opacity = 0.7 * (1 - q); r.style.transform = `scale(${0.8 + q * 0.6})`; });
      popIn(lab, t, triAt + 0.6, 0, 'translateX(-50%)');
      glow.style.opacity = t > pushAt ? 0.55 + 0.45 * Math.sin(t * 7) : 0;
      F.extraShake = t > pushAt && t < pushAt + 0.35 ? Math.sin(t * 90) * 10 * (pushAt + 0.35 - t) / 0.35 : 0;
      F.fin(t);
    };
  };

  // --------------------------------------------------------- trFinePrint ---
  // Contract page full of tiny print; a magnifier glides over it (live
  // zoom via a scaled clone), stops on a clause that a red marker
  // highlights, then a pill pops: "Hier steckt der Haken".
  S.trFinePrint = (st, p, ctx) => {
    const F = hookFrame(st, p, ctx, { tag: p.tag || 'WICHTIG', SH: p.stageH || 620, tagBg: RD, dot: '#ffd0cc', pulse: '255,208,204', bg: p.bg || 'radial-gradient(circle at 50% 40%, #23262e, #111318 75%)' });
    const { stage, W, SH } = F;
    const DX = 80, DY = 30, DW = W - 160, DH = SH - 60;
    const mkDoc = () => {
      const d = C.h('div', { style: { position: 'absolute', left: 0, top: 0, width: DW + 'px', height: DH + 'px', borderRadius: '18px', background: '#f6f4ee', padding: '26px 34px', boxSizing: 'border-box', overflow: 'hidden' } });
      C.h('div', { style: { fontSize: '26px', fontWeight: 900, color: '#1a1c20' } }, d, p.docTitle || 'Vertragsbedingungen · Altersvorsorge');
      C.h('div', { style: { height: '3px', background: '#1a1c20', margin: '10px 0 12px', opacity: 0.8 } }, d);
      const words = (p.words || 'Der Versicherungsnehmer erkennt an dass die Beitragsgarantie sich ausschließlich auf die eingezahlten Beiträge abzüglich Kosten bezieht und erst zum vereinbarten Rentenbeginn gilt sofern keine abweichende Regelung getroffen wurde').split(' ');
      let k = 0; const clauseAt = p.clauseLine ?? 9;
      for (let i = 0; i < 17; i++) {
        if (i === clauseAt) { const c = C.h('div', { class: 'fp-clause', style: { position: 'relative', fontSize: '16px', fontWeight: 900, color: '#1a1c20', lineHeight: '26px', whiteSpace: 'nowrap' } }, d); C.h('div', { class: 'fp-mark', style: { position: 'absolute', left: '-6px', top: '2px', height: '22px', width: '0%', background: 'rgba(229,57,47,.45)', borderRadius: '4px' } }, c); C.h('span', { style: { position: 'relative' } }, c, p.clause || '§ 9 Versicherer: ████ AG, Sitz: ████'); continue; }
        const line = []; for (let j = 0; j < 12; j++) line.push(words[(k++) % words.length]);
        C.h('div', { style: { fontSize: '11px', fontWeight: 600, color: '#6b6e75', lineHeight: '26px', whiteSpace: 'nowrap', overflow: 'hidden' } }, d, (i % 5 === 0 ? `§ ${Math.floor(i / 5) + 3} ` : '') + line.join(' ') + ' …');
      }
      return d;
    };
    const doc = mkDoc(); stage.appendChild(doc); Object.assign(doc.style, { left: DX + 'px', top: DY + 'px', zIndex: 2, opacity: 0, boxShadow: '0 20px 50px rgba(0,0,0,.5)' });
    const R = 150, Z = p.zoom ?? 1.6;
    const lens = C.h('div', { style: { position: 'absolute', width: R * 2 + 'px', height: R * 2 + 'px', borderRadius: '50%', overflow: 'hidden', border: '10px solid #2b2e36', boxShadow: '0 16px 40px rgba(0,0,0,.6), inset 0 0 0 3px rgba(255,255,255,.4)', zIndex: 5, opacity: 0, boxSizing: 'content-box', background: '#f6f4ee' } }, stage);
    const zd = mkDoc(); lens.appendChild(zd); zd.style.transformOrigin = '0 0'; zd.style.transform = `scale(${Z})`;
    C.h('div', { style: { position: 'absolute', inset: 0, borderRadius: '50%', background: 'radial-gradient(circle at 30% 25%, rgba(255,255,255,.35), transparent 45%)' } }, lens);
    const handle = C.h('div', { style: { position: 'absolute', width: '34px', height: '130px', borderRadius: '17px', background: 'linear-gradient(90deg,#3a3d46,#1c1e24)', zIndex: 4, opacity: 0, transformOrigin: '50% 0' } }, stage);
    const marks = [...doc.querySelectorAll('.fp-mark'), ...zd.querySelectorAll('.fp-mark')];
    const clauseEl = doc.querySelector('.fp-clause');
    const cy = () => clauseEl.offsetTop + 13, cx = p.lensX ?? 125;
    const pill = pillEl(stage, p.flag || '⚠ Hier steckt der Haken', RD, '#fff', 36, { left: W / 2 + 'px', bottom: '30px', boxShadow: '0 10px 30px rgba(229,57,47,.55)', zIndex: 7 });
    const docAt = 0.15, lensAt = 0.5, stopAt = p.stopAt ?? 2.1, markAt = stopAt + 0.2, pillAt = markAt + 0.8;
    ctx.cue('whoosh', docAt, 0.35); ctx.cue('whoosh', lensAt, 0.3); ctx.cue('tick', 1.0, 0.2); ctx.cue('tick', 1.5, 0.2);
    ctx.cue('marker', markAt, 0.6); ctx.cue('alert', pillAt, 0.5); ctx.cue('pop', pillAt, 0.4);
    F.cues(99, 99);
    return (t) => {
      T.enter(F.card, t);
      doc.style.opacity = C.k(t, docAt, 0.15); doc.style.transform = `translateY(${(1 - spring(t, docAt, 0.7)) * 40}px)`;
      // lens path: zig-zag over lines, then settle on clause
      const ty = cy();
      const path = [[DW * 0.75, 90], [DW * 0.25, 170], [DW * 0.7, 250], [cx, ty]];
      const u = C.k(t, lensAt, stopAt - lensAt, 'inOut') * (path.length - 1), i0 = Math.min(path.length - 2, Math.floor(u)), f = u - i0;
      const e = f * f * (3 - 2 * f);
      let lx = path[i0][0] + (path[i0 + 1][0] - path[i0][0]) * e, ly = path[i0][1] + (path[i0 + 1][1] - path[i0][1]) * e;
      if (t > stopAt) { const w = Math.sin((t - stopAt) * 2) * 4; lx += w; }
      const sx = DX + lx, sy = DY + ly;
      lens.style.left = sx - R - 10 + 'px'; lens.style.top = sy - R - 10 + 'px';
      zd.style.left = R - Z * lx + 'px'; zd.style.top = R - Z * ly + 'px';
      const lo = C.k(t, lensAt, 0.15); lens.style.opacity = lo; handle.style.opacity = lo;
      const ls = 0.6 + 0.4 * spring(t, lensAt, 0.6); lens.style.transform = `scale(${ls})`;
      handle.style.left = sx + R * 0.62 * ls - 17 + 'px'; handle.style.top = sy + R * 0.62 * ls + 'px'; handle.style.transform = 'rotate(-45deg)';
      const km = C.k(t, markAt, 0.6, 'out'); marks.forEach((m) => { m.style.width = 102 * km + '%'; });
      popIn(pill, t, pillAt, -2, 'translateX(-50%)');
      F.extraShake = t > pillAt && t < pillAt + 0.3 ? Math.sin(t * 80) * 7 * (pillAt + 0.3 - t) / 0.3 : 0;
      F.fin(t);
    };
  };

  // ------------------------------------------------------------ trVersus ---
  // Two insurers side by side: left shield glows green "Protektor ✓",
  // right shield cracks, turns red "✗ kein Protektor".
  S.trVersus = (st, p, ctx) => {
    const F = hookFrame(st, p, ctx, { tag: p.tag || 'VERGLEICH', SH: p.stageH || 600, tagBg: RD, dot: '#ffd0cc', pulse: '255,208,204', bg: 'linear-gradient(90deg, #12251a 0%, #15171c 50%, #2a1416 100%)' });
    const { stage, W, SH } = F;
    const G = '#2fd17f', RR = '#ff5b4f';
    const col = (x, d, good) => {
      const box = C.h('div', { style: { position: 'absolute', left: x + 'px', top: '24px', width: '400px', height: SH - 48 + 'px', zIndex: 2, opacity: 0 } }, stage);
      const hd = C.h('div', { class: 'ctr', style: { justifyContent: 'center', gap: '14px', flexDirection: 'column' } }, box);
      const fl = C.h('div', {}, hd); fl.innerHTML = flagIcon(d.flag, 96, 64);
      C.h('div', { style: { fontSize: '30px', fontWeight: 900, color: '#fff', whiteSpace: 'nowrap' } }, hd, d.name);
      const sh = C.h('div', { style: { position: 'absolute', left: '90px', top: '150px', width: '220px', height: '250px' } }, box);
      const c = good ? G : RR;
      sh.innerHTML = `<svg viewBox="0 0 100 114" width="220" height="250"><path class="sb" d="M50 4 L92 18 V54 C92 82 72 100 50 110 C28 100 8 82 8 54 V18 Z" fill="${good ? 'rgba(47,209,127,.18)' : 'rgba(255,255,255,.08)'}" stroke="${good ? G : '#9aa0aa'}" stroke-width="6" stroke-linejoin="round"/>` +
        (good ? `<path class="ck" d="M30 58 L45 73 L72 42" fill="none" stroke="${G}" stroke-width="10" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="70" stroke-dashoffset="70"/>`
          : `<path class="cr" d="M50 6 L42 34 L58 50 L40 70 L54 86 L48 108" fill="none" stroke="#fff" stroke-width="4" stroke-linejoin="round" stroke-dasharray="120" stroke-dashoffset="120"/><path class="x" d="M34 44 L66 76 M66 44 L34 76" fill="none" stroke="${RR}" stroke-width="10" stroke-linecap="round" opacity="0"/>`) + '</svg>';
      const lab = C.h('div', { style: { position: 'absolute', left: '50%', bottom: '10px', padding: '10px 22px', borderRadius: '16px', background: c, color: good ? '#05331b' : '#fff', fontSize: '32px', fontWeight: 900, whiteSpace: 'nowrap', opacity: 0 } }, box, d.label);
      return { box, sh, lab, svg: sh.querySelector('svg') };
    };
    const L = col(30, p.left || {}, true), Rt = col(W - 430, p.right2 || {}, false);
    const vs = C.h('div', { class: 'ctr', style: { position: 'absolute', left: W / 2 - 40 + 'px', top: SH / 2 - 40 + 'px', width: '80px', height: '80px', borderRadius: '50%', background: '#fff', color: '#16181d', fontSize: '32px', fontWeight: 900, justifyContent: 'center', zIndex: 3, opacity: 0 } }, stage, 'VS');
    const lAt = 0.3, ckAt = 1.0, rAt = 1.6, crAt = 2.4, xAt = 2.9;
    ctx.cue('whoosh', lAt, 0.35); ctx.cue('success', ckAt, 0.45); ctx.cue('whoosh', rAt, 0.35); ctx.cue('crack', crAt, 0.7); ctx.cue('error', xAt, 0.5); ctx.cue('impact', xAt, 0.45);
    F.cues(99, 99);
    return (t) => {
      T.enter(F.card, t);
      [[L, lAt], [Rt, rAt]].forEach(([o, at]) => { o.box.style.opacity = C.k(t, at, 0.15); o.box.style.transform = `translateY(${(1 - spring(t, at, 0.7)) * 50}px)`; });
      popIn(vs, t, rAt - 0.2);
      const ck = L.svg.querySelector('.ck'); ck.setAttribute('stroke-dashoffset', 70 * (1 - C.k(t, ckAt, 0.4, 'out')));
      L.sh.style.filter = t > ckAt ? `drop-shadow(0 0 ${18 + 8 * Math.sin(t * 5)}px rgba(47,209,127,.8))` : 'none';
      popIn(L.lab, t, ckAt + 0.3, 0, 'translateX(-50%)');
      Rt.svg.querySelector('.cr').setAttribute('stroke-dashoffset', 120 * (1 - C.k(t, crAt, 0.3, 'out')));
      const bad = t > xAt; Rt.svg.querySelector('.x').setAttribute('opacity', C.k(t, xAt, 0.1));
      const sb = Rt.svg.querySelector('.sb'); sb.setAttribute('stroke', bad ? RR : '#9aa0aa'); sb.setAttribute('fill', bad ? 'rgba(255,91,79,.18)' : 'rgba(255,255,255,.08)');
      Rt.sh.style.filter = bad ? `drop-shadow(0 0 ${18 + 8 * Math.sin(t * 7)}px rgba(255,91,79,.8))` : 'none';
      Rt.sh.style.transform = t > crAt && t < crAt + 0.4 ? `translateX(${Math.sin(t * 90) * 6}px)` : 'none';
      popIn(Rt.lab, t, xAt + 0.2, 0, 'translateX(-50%)');
      F.extraShake = t > xAt && t < xAt + 0.3 ? Math.sin(t * 80) * 8 * (xAt + 0.3 - t) / 0.3 : 0;
      F.fin(t);
    };
  };

  // ---------------------------------------------------------- trLifeline ---
  // Age timeline: pay-in phase (blue) then pension phase (gold); a marker
  // walks along with an age counter; bracket "≈ N Jahre" spans everything.
  S.trLifeline = (st, p, ctx) => {
    const F = hookFrame(st, p, ctx, { tag: p.tag || 'ZEITSTRAHL', SH: p.stageH || 560, tagBg: '#b8860b', dot: '#fff1c4', pulse: '255,241,196', bg: 'radial-gradient(circle at 50% 30%, #2a2414, #111318 72%)' });
    const { stage, W, SH } = F;
    gridBg(stage, W, SH);
    const A = p.from ?? 27, M = p.mid ?? 67, E = p.to ?? 97, X0 = 70, X1 = W - 70, BY = 300;
    const X = (a) => X0 + (a - A) / (E - A) * (X1 - X0);
    C.h('div', { style: { position: 'absolute', left: X0 + 'px', width: X1 - X0 + 'px', top: BY + 'px', height: '30px', borderRadius: '15px', background: 'rgba(255,255,255,.08)', zIndex: 1 } }, stage);
    const b1 = C.h('div', { style: { position: 'absolute', left: X0 + 'px', width: '0px', top: BY + 'px', height: '30px', borderRadius: '15px 0 0 15px', background: 'linear-gradient(90deg,#2f6bff,#5b9dff)', boxShadow: '0 0 20px rgba(91,157,255,.6)', zIndex: 2 } }, stage);
    const b2 = C.h('div', { style: { position: 'absolute', left: X(M) + 'px', width: '0px', top: BY + 'px', height: '30px', borderRadius: '0 15px 15px 0', background: 'linear-gradient(90deg,#b8860b,#ffd34d)', boxShadow: '0 0 20px rgba(255,211,77,.6)', zIndex: 2 } }, stage);
    const tickL = (a, txt, col) => { const d = C.h('div', { style: { position: 'absolute', left: X(a) + 'px', top: BY + 46 + 'px', transform: 'translateX(-50%)', textAlign: 'center', opacity: 0, zIndex: 3 } }, stage); C.h('div', { style: { fontSize: '40px', fontWeight: 900, color: col } }, d, String(a)); C.h('div', { style: { fontSize: '20px', fontWeight: 800, color: 'rgba(255,255,255,.55)', whiteSpace: 'nowrap' } }, d, txt); return d; };
    const t1 = tickL(A, 'Start', '#fff'), t2 = tickL(M, 'Rentenbeginn', '#5b9dff'), t3 = tickL(E, 'Rente bis …?', '#ffd34d');
    const lab1 = pillEl(stage, p.lab1 || '💶 Einzahlen · 40 Jahre', 'rgba(47,107,255,.2)', '#cfe0ff', 26, { left: (X0 + X(M)) / 2 + 'px', top: BY - 62 + 'px', border: '2px solid rgba(91,157,255,.6)' });
    const lab2 = pillEl(stage, p.lab2 || '🏖️ Rente', 'rgba(255,211,77,.18)', '#ffe9a6', 26, { left: (X(M) + X1) / 2 + 'px', top: BY - 62 + 'px', border: '2px solid rgba(255,211,77,.6)' });
    const mk = C.h('div', { class: 'ctr', style: { position: 'absolute', top: BY - 150 + 'px', width: '120px', flexDirection: 'column', zIndex: 4, opacity: 0 } }, stage);
    const age = C.h('div', { style: { padding: '6px 14px', borderRadius: '12px', background: '#fff', color: '#16181d', fontSize: '28px', fontWeight: 900, whiteSpace: 'nowrap', fontVariantNumeric: 'tabular-nums' } }, mk, '27');
    C.h('div', { style: { fontSize: '40px', marginTop: '2px' } }, mk, '🧑');
    // bracket
    const br = C.h('div', { style: { position: 'absolute', left: X0 + 'px', width: X1 - X0 + 'px', top: '40px', height: '40px', borderTop: '5px solid #ffd34d', borderLeft: '5px solid #ffd34d', borderRight: '5px solid #ffd34d', borderRadius: '16px 16px 0 0', opacity: 0, zIndex: 2, boxSizing: 'border-box', transformOrigin: '50% 0' } }, stage);
    const brl = pillEl(stage, p.bracket || `≈ ${E - A} Jahre muss der Versicherer durchhalten`, '#ffd34d', '#2b1d00', 28, { left: W / 2 + 'px', top: '16px', zIndex: 5 });
    const ins = pillEl(stage, p.q || '🏛️ Gibt es ihn dann noch?', RD, '#fff', 32, { left: W / 2 + 'px', bottom: '26px', boxShadow: '0 10px 30px rgba(229,57,47,.5)' });
    const s1 = 0.4, d1 = 1.8, s2 = s1 + d1, d2 = 1.4, brAt = s2 + d2 + 0.2, qAt = brAt + 0.8;
    ctx.cue('whoosh', s1, 0.35); for (let i = 0; i < 8; i++) ctx.cue('tick', s1 + i * (d1 + d2) / 8, 0.22);
    ctx.cue('ding', s2, 0.4); ctx.cue('shine', s2 + d2, 0.4); ctx.cue('riser', brAt - 0.4, 0.35); ctx.cue('marker', brAt, 0.5); ctx.cue('alert', qAt, 0.45);
    F.cues(99, 99);
    return (t) => {
      T.enter(F.card, t);
      const k1 = C.k(t, s1, d1, 'inOut'), k2 = C.k(t, s2, d2, 'inOut');
      b1.style.width = (X(M) - X0) * k1 + 'px'; b2.style.width = (X1 - X(M)) * k2 + 'px';
      const a = t < s2 ? A + (M - A) * k1 : M + (E - M) * k2;
      mk.style.opacity = C.k(t, s1, 0.15); mk.style.left = X(a) - 60 + 'px'; age.textContent = Math.round(a) + ' J.';
      popIn(t1, t, s1, 0, 'translateX(-50%)'); popIn(t2, t, s2, 0, 'translateX(-50%)'); popIn(t3, t, s2 + d2, 0, 'translateX(-50%)');
      popIn(lab1, t, s1 + 0.6, 0, 'translateX(-50%)'); popIn(lab2, t, s2 + 0.5, 0, 'translateX(-50%)');
      br.style.opacity = C.k(t, brAt, 0.1); br.style.transform = `scaleX(${C.k(t, brAt, 0.45, 'inOut')})`;
      popIn(brl, t, brAt + 0.35, 0, 'translateX(-50%)'); popIn(ins, t, qAt, -2, 'translateX(-50%)');
      F.fin(t);
    };
  };

  // ---------------------------------------------------------- trDataDrop ---
  // Data-release moment: a digital clock ticks 14:29:57 → 14:30:00, flash +
  // shake, then four data tiles drop in at once; the "hot" one glows red.
  S.trDataDrop = (st, p, ctx) => {
    const F = hookFrame(st, p, ctx, { tag: p.tag || 'DATEN', SH: p.stageH || 600, tagBg: RD, dot: '#ffd0cc', pulse: '255,208,204', bg: 'radial-gradient(circle at 50% 20%, #1d2433, #111318 70%)' });
    const { stage, W, SH } = F;
    gridBg(stage, W, SH);
    const TONE = { red: '#ff5b4f', green: '#2fd17f', gold: '#ffd34d', blue: '#5b9dff' };
    const clk = C.h('div', { class: 'ctr', style: { position: 'absolute', left: '50%', top: '22px', transform: 'translateX(-50%)', gap: '14px', padding: '10px 26px', borderRadius: '22px', background: '#0b0d12', border: '3px solid rgba(255,255,255,.12)', zIndex: 3, opacity: 0 } }, stage);
    C.h('div', { style: { fontSize: '40px' } }, clk, '⏰');
    const ct = C.h('div', { style: { fontSize: '76px', fontWeight: 900, color: '#fff', fontVariantNumeric: 'tabular-nums', letterSpacing: '1px', fontFamily: 'ui-monospace, Menlo, monospace' } }, clk, '14:29:57');
    const flash = C.h('div', { style: { position: 'absolute', inset: 0, background: '#fff', opacity: 0, zIndex: 8, pointerEvents: 'none' } }, stage);
    const gap = 18, TY = 160, TW = (W - 40 - gap) / 2, TH = (SH - TY - 20 - gap) / 2;
    const tiles = (p.tiles || []).slice(0, 4).map((q, i) => {
      const col = TONE[q.tone || 'blue'];
      const el = C.h('div', { style: { position: 'absolute', left: 20 + (i % 2) * (TW + gap) + 'px', top: TY + Math.floor(i / 2) * (TH + gap) + 'px', width: TW + 'px', height: TH + 'px', borderRadius: '24px', background: 'linear-gradient(160deg,rgba(255,255,255,.10),rgba(255,255,255,.03)), #171a24', border: `3px solid ${col}`, boxSizing: 'border-box', padding: '18px 22px', zIndex: 4, opacity: 0, overflow: 'hidden' } }, stage);
      const hd = C.h('div', { class: 'ctr', style: { justifyContent: 'flex-start', gap: '14px' } }, el);
      C.h('div', { style: { fontSize: '50px' } }, hd, q.icon || '📊');
      C.h('div', { style: { fontSize: '38px', fontWeight: 900, color: '#fff', whiteSpace: 'nowrap' } }, hd, q.name);
      C.h('div', { style: { fontSize: '29px', fontWeight: 900, color: col, marginTop: '22px', whiteSpace: 'nowrap' } }, el, q.sub || '');
      return { el, q, col };
    });
    const t0 = p.clockAt ?? 0.3, hit = p.hitAt ?? 1.6, step = 0.07;
    ctx.cue('whoosh', t0, 0.3); ctx.cue('tick', t0 + 0.4, 0.3); ctx.cue('tick', t0 + 0.8, 0.3); ctx.cue('tick', t0 + 1.2, 0.3);
    ctx.cue('impact', hit, 0.6); ctx.cue('alert', hit + 0.05, 0.45); tiles.forEach((_, i) => ctx.cue('pop', hit + 0.1 + i * step, 0.3));
    ctx.cue('crack', hit + 0.9, 0.35);
    F.cues(99, 99);
    return (t) => {
      T.enter(F.card, t);
      clk.style.opacity = C.k(t, t0, 0.15);
      const sec = Math.min(60, 57 + Math.floor(Math.max(0, t - t0) / ((hit - t0) / 3)));
      ct.textContent = t >= hit ? (p.time || '14:30') + ':00' : `14:29:${String(sec).padStart(2, '0')}`;
      ct.style.color = t >= hit ? '#ff5b4f' : '#fff';
      clk.style.transform = `translateX(-50%) scale(${t >= hit ? 1 + 0.12 * (1 - spring(t, hit, 0.5)) : 1})`;
      clk.style.boxShadow = t >= hit ? `0 0 ${24 + 10 * Math.sin(t * 6)}px rgba(255,91,79,.6)` : 'none';
      flash.style.opacity = t > hit && t < hit + 0.25 ? 0.5 * (1 - (t - hit) / 0.25) : 0;
      tiles.forEach((o, i) => {
        const at = hit + 0.08 + i * step;
        o.el.style.opacity = C.k(t, at, 0.1); o.el.style.transform = `translateY(${(1 - spring(t, at, 0.7)) * -260}px)`;
        if (o.q.hot && t > at + 0.5) { o.el.style.boxShadow = `0 0 ${18 + 14 * Math.sin(t * 6)}px rgba(255,91,79,.7)`; o.el.style.background = `linear-gradient(160deg,rgba(255,91,79,${0.22 + 0.08 * Math.sin(t * 6)}),rgba(255,91,79,.05)), #171a24`; }
      });
      F.extraShake = t > hit && t < hit + 0.35 ? Math.sin(t * 90) * 10 * (hit + 0.35 - t) / 0.35 : 0;
      F.fin(t);
    };
  };

  // ================================================================ LIGHT ===
  // Clean white family ("lx"): light stage, strong accent colours, spring
  // physics, count-ups with a landing punch + spark burst, drawn charts.
  const LX = { red: '#ff3b30', green: '#00b35f', blue: '#2563ff', gold: '#ff9500', purple: '#7c4dff', dark: '#111317' };
  const lxTint = (c, a = 0.1) => { const n = parseInt(c.slice(1), 16); return `rgba(${n >> 16},${(n >> 8) & 255},${n & 255},${a})`; };
  const lxFrame = (st, p, ctx, tone, SH) => {
    const col = LX[tone] || LX.red;
    const F = hookFrame(st, p, ctx, { tag: p.tag || 'NEWS', SH: p.stageH || SH, tagBg: col, dot: '#fff', pulse: '255,255,255', bg: '#f5f6f8' });
    const { stage, W } = F;
    stage.style.border = '2px solid #eceef2';
    gridBg(stage, W, F.SH, 'rgba(17,19,23,.045)');
    const blob = C.h('div', { style: { position: 'absolute', width: '620px', height: '620px', borderRadius: '50%', background: `radial-gradient(circle, ${lxTint(col, 0.16)}, transparent 65%)`, zIndex: 0 } }, stage);
    F.col = col; F.blob = (t) => { blob.style.left = W / 2 - 310 + Math.sin(t * 0.7) * 120 + 'px'; blob.style.top = F.SH / 2 - 330 + Math.cos(t * 0.5) * 60 + 'px'; };
    return F;
  };
  // spark burst: short strokes flying out from a point
  const lxBurst = (stage, x, y, col, n = 12) => {
    const els = [...Array(n)].map((_, i) => C.h('div', { style: { position: 'absolute', left: x + 'px', top: y + 'px', width: '26px', height: '6px', marginTop: '-3px', borderRadius: '3px', background: i % 3 ? col : '#111317', transformOrigin: '0 50%', opacity: 0, zIndex: 6 } }, stage));
    return (t, at) => els.forEach((e, i) => { const k = C.k(t, at, 0.5, 'out'); const a = (i / n) * 360 + 8; e.style.opacity = t > at && t < at + 0.5 ? 1 - k : 0; e.style.transform = `rotate(${a}deg) translateX(${40 + k * 110}px) scaleX(${1 - 0.6 * k})`; });
  };
  const lxPill = (stage, o) => { const c = LX[o.tone || 'dark'] || LX.dark; return pillEl(stage, o.text, c, '#fff', o.size || 30, { position: 'relative', display: 'inline-block', margin: '6px 8px', boxShadow: `0 8px 20px ${lxTint(c, 0.28)}` }); };

  // ------------------------------------------------------------- lxSpot ---
  S.lxSpot = (st, p, ctx) => {
    const tone = p.tone || 'red', F = lxFrame(st, p, ctx, tone, 520), { stage, W, SH, col } = F;
    const IS = p.iconSize ?? 150, IY = p.iconY ?? 34;
    const rings = [0, 1].map(() => C.h('div', { style: { position: 'absolute', left: W / 2 - IS / 2 + 'px', top: IY + 'px', width: IS + 'px', height: IS + 'px', borderRadius: '44px', border: `4px solid ${col}`, opacity: 0, zIndex: 1 } }, stage));
    const ic = C.h('div', { class: 'ctr', style: { position: 'absolute', left: W / 2 - IS / 2 + 'px', top: IY + 'px', width: IS + 'px', height: IS + 'px', borderRadius: '44px', justifyContent: 'center', background: '#fff', boxShadow: `0 18px 40px ${lxTint(col, 0.3)}, 0 0 0 4px ${col}`, fontSize: IS * 0.58 + 'px', zIndex: 2, opacity: 0 } }, stage);
    if (p.brand) C.chip(p.brand, IS * 0.7, ic); else ic.textContent = p.icon || '⚠️';
    const lb = p.label ? C.h('div', { style: { position: 'absolute', left: '20px', right: '20px', top: IY + IS + 26 + 'px', textAlign: 'center', fontSize: (p.labelSize || 30) + 'px', fontWeight: 800, color: '#6b7079', opacity: 0, zIndex: 2 } }, stage) : null;
    if (lb) lb.innerHTML = T.rich(p.label, col);
    const VS = p.valueSize || 104, VY = IY + IS + (p.label ? 72 : 24);
    const vv = p.value ? C.h('div', { style: { position: 'absolute', left: 0, right: 0, top: VY + 'px', textAlign: 'center', fontSize: VS + 'px', fontWeight: 900, color: col, letterSpacing: '-3px', lineHeight: 1, whiteSpace: 'nowrap', fontVariantNumeric: 'tabular-nums', opacity: 0, zIndex: 3 } }, stage) : null;
    const ul = vv ? C.h('div', { style: { position: 'absolute', left: W / 2 + 'px', top: VY + VS * 1.02 + 'px', height: '10px', width: '0px', borderRadius: '5px', background: col, zIndex: 2 } }, stage) : null;
    const burst = lxBurst(stage, W / 2, VY + VS / 2, col);
    const row = C.h('div', { style: { position: 'absolute', left: '16px', right: '16px', bottom: (p.pillsBottom ?? 20) + 'px', textAlign: 'center', zIndex: 4 } }, stage);
    const iAt = 0.2, lAt = p.labelAt ?? 0.6, vAt = p.valueAt ?? 0.9, cnt = p.countUp !== false && /\d/.test(p.value || ''), vEnd = vAt + (cnt ? 0.75 : 0.05);
    const pills = (p.pills || []).map((q, i) => { const o = typeof q === 'string' ? { text: q } : q; const el = lxPill(row, o); return { el, at: o.at ?? vEnd + 0.6 + i * 0.5 }; });
    const mode = p.mode || 'pulse';
    ctx.cue(mode === 'siren' ? 'alert' : 'whoosh', iAt, 0.45); ctx.cue('pop', iAt + 0.25, 0.4);
    if (mode === 'siren') for (let s = 0.8; s < 3; s += 0.8) ctx.cue('alert', iAt + s, 0.22);
    if (lb) ctx.cue('blip', lAt, 0.3);
    if (vv) { if (cnt) T.countSfx(ctx, p.value, vAt, 0.75); ctx.cue('impact', vEnd, 0.5); ctx.cue(tone === 'green' ? 'success' : tone === 'red' ? 'downer' : 'shine', vEnd + 0.1, 0.4); }
    pills.forEach((q) => ctx.cue('pop', q.at, 0.38));
    F.cues(99, 99);
    return (t) => {
      T.enter(F.card, t); F.blob(t);
      const k = spring(t, iAt, 0.7); ic.style.opacity = C.k(t, iAt, 0.1);
      let tr = `scale(${k}) rotate(${(1 - Math.min(1, k)) * -14}deg)`;
      if (t > iAt + 0.8) { if (mode === 'shake' || mode === 'siren') tr += ` rotate(${Math.sin(t * 26) * 5}deg)`; else if (mode === 'bounce') tr += ` translateY(${-Math.abs(Math.sin(t * 4.5)) * 14}px)`; else tr += ` scale(${1 + 0.04 * Math.sin(t * 4)})`; }
      ic.style.transform = tr;
      if (mode === 'siren' && t > iAt) ic.style.boxShadow = `0 18px 40px ${lxTint(col, 0.3)}, 0 0 0 ${Math.sin(t * 10) > 0 ? 10 : 4}px ${col}`;
      rings.forEach((r, i) => { const ph = ((t - iAt) * 0.8 + i / 2) % 1; r.style.opacity = t > iAt + 0.4 ? 0.5 * (1 - ph) : 0; r.style.transform = `scale(${1 + ph * 0.7})`; });
      if (lb) { lb.style.opacity = C.k(t, lAt, 0.15); lb.style.transform = `translateY(${(1 - spring(t, lAt, 0.6)) * 20}px)`; }
      if (vv) {
        vv.style.opacity = C.k(t, vAt, 0.1);
        vv.textContent = cnt ? C.count(p.value, C.k(t, vAt, 0.75, 'out')) : p.value;
        const punch = t > vEnd ? 1 + 0.14 * Math.exp(-(t - vEnd) * 7) * Math.cos((t - vEnd) * 22) : 0.7 + 0.3 * spring(t, vAt, 0.6);
        vv.style.transform = `scale(${punch})`;
        const uw = Math.min(W - 120, VS * String(p.value).length * 0.5) * C.k(t, vEnd, 0.45, 'inOut'); ul.style.width = uw + 'px'; ul.style.marginLeft = -uw / 2 + 'px';
      }
      burst(t, vEnd);
      pills.forEach((q) => { q.el.style.opacity = C.k(t, q.at, 0.1); q.el.style.transform = `translateY(${(1 - spring(t, q.at, 0.6)) * 40}px) scale(${0.6 + 0.4 * spring(t, q.at, 0.5)})`; });
      F.fin(t);
    };
  };

  // ------------------------------------------------------------ lxJenga ---
  // Jenga tower = economy. Rows stack in, labelled blocks get pulled out,
  // heavy blocks drop on top, tower wobbles more with every pull, optional
  // stability meter and full collapse. Everything stays inside the stage.
  S.lxJenga = (st, p, ctx) => {
    const F = lxFrame(st, p, ctx, p.tone || 'red', p.stageH || 660), { stage, W, SH } = F;
    stage.style.overflow = 'hidden';
    const NR = p.rows || 9, BW = p.bw || 158, BH = p.bh || 46, G = 5, TW = 3 * BW + 2 * G;
    const hasM = !!p.meter, CX = hasM ? W * 0.42 : W / 2, FLOOR = SH - 34;
    C.h('div', { style: { position: 'absolute', left: CX - TW / 2 - 60 + 'px', width: TW + 120 + 'px', top: FLOOR + 'px', height: '6px', borderRadius: '3px', background: '#d9dce2', zIndex: 1 } }, stage);
    const tw = C.h('div', { style: { position: 'absolute', left: CX - TW / 2 + 'px', top: FLOOR - NR * (BH + G) + 'px', width: TW + 'px', height: NR * (BH + G) + 'px', transformOrigin: '50% 100%', zIndex: 2 } }, stage);
    const lab = {}; (p.labels || []).forEach((l) => { lab[l.row + ':' + l.col] = l; });
    const B = [];
    for (let r = 0; r < NR; r++) for (let c = 0; c < 3; c++) {
      const l = lab[r + ':' + c], col = l ? (LX[l.tone || 'red'] || LX.red) : null;
      const x = c * (BW + G), y = (NR - 1 - r) * (BH + G);
      const el = C.h('div', { class: 'ctr', style: { position: 'absolute', left: x + 'px', top: y + 'px', width: BW + 'px', height: BH + 'px', borderRadius: '9px', justifyContent: 'center', boxSizing: 'border-box',
        background: l ? col : (r % 2 ? '#ffffff' : '#f0f2f5'), border: l ? 'none' : '2px solid #dfe2e8', boxShadow: l ? `0 6px 16px ${lxTint(col, 0.35)}` : '0 3px 8px rgba(17,19,23,.06)',
        color: '#fff', fontSize: (l?.size || 22) + 'px', fontWeight: 900, letterSpacing: '-0.3px', whiteSpace: 'nowrap', overflow: 'hidden', opacity: 0 } }, tw, l ? l.text : '');
      B.push({ el, r, c, x, y, at: 0.15 + r * 0.07 + c * 0.015 });
    }
    const getB = (r, c) => B.find((b) => b.r === r && b.c === c);
    (p.gone || []).forEach((g) => { const b = getB(g.row, g.col); if (b) b.gone = true; });
    const pulls = (p.pulls || []).map((q) => {
      const b = getB(q.row, q.col); const dir = q.dir ?? (q.col === 0 ? -1 : 1);
      const say = q.say ? lxPill(stage, { text: q.say, tone: q.tone || 'red', size: 34 }) : null;
      if (say) { say.style.position = 'absolute'; say.style.margin = 0; say.style.opacity = 0; say.style.zIndex = 6; }
      ctx.cue('whoosh', q.at, 0.4); ctx.cue('blip', q.at + 0.35, 0.3);
      return { ...q, b, dir, say };
    });
    pulls.forEach((q) => { if (q.b) q.b.pulled = q; });
    const drops = (p.drops || []).map((q, i) => {
      const col = LX[q.tone || 'red'] || LX.red;
      const el = C.h('div', { class: 'ctr', style: { position: 'absolute', left: 0, width: TW + 'px', top: -(i + 1) * (BH + G) + 'px', height: BH + 4 + 'px', borderRadius: '9px', justifyContent: 'center', background: col, color: '#fff', fontSize: '22px', fontWeight: 900, boxShadow: `0 8px 20px ${lxTint(col, 0.4)}`, opacity: 0, zIndex: 3 } }, tw, q.text);
      ctx.cue('whoosh', q.at - 0.15, 0.3); ctx.cue('impact', q.at + 0.35, 0.5);
      return { el, at: q.at, i };
    });
    const MH = 380, MT = FLOOR - MH;
    let meter = null;
    if (hasM) {
      const mx = W * 0.8;
      const wrap = C.h('div', { style: { position: 'absolute', left: mx - 34 + 'px', top: MT + 'px', width: '68px', height: MH + 'px', borderRadius: '34px', background: '#e9ebef', overflow: 'hidden', zIndex: 2 } }, stage);
      const fill = C.h('div', { style: { position: 'absolute', left: 0, right: 0, bottom: 0, height: '100%', borderRadius: '34px', background: LX.green } }, wrap);
      const val = C.h('div', { style: { position: 'absolute', left: mx - 110 + 'px', width: '220px', textAlign: 'center', top: MT - 108 + 'px', fontSize: '50px', fontWeight: 900, letterSpacing: '-2px', color: LX.green, zIndex: 3 } }, stage, '100 %');
      C.h('div', { style: { position: 'absolute', left: mx - 110 + 'px', width: '220px', textAlign: 'center', top: MT - 46 + 'px', fontSize: '22px', fontWeight: 800, color: '#8b9099', zIndex: 3 } }, stage, p.meter.label || 'Stabilität');
      meter = { fill, val };
    }
    const col0 = p.collapse;
    if (col0 != null) { ctx.cue('alert', col0 - 0.4, 0.3); ctx.cue('impact', col0 + 0.45, 0.6); ctx.cue('downer', col0 + 0.3, 0.5); }
    const row = C.h('div', { style: { position: 'absolute', left: '16px', right: '16px', top: '18px', textAlign: 'center', zIndex: 5 } }, stage);
    const pills = (p.pills || []).map((q) => { const el = lxPill(row, q); ctx.cue('pop', q.at, 0.35); return { el, at: q.at }; });
    ctx.cue('tick', 0.2, 0.25); ctx.cue('tick', 0.5, 0.25); ctx.cue('pop', 0.15 + NR * 0.07, 0.35);
    F.cues(99, 99);
    const rnd = (i, s) => Math.sin(i * 12.9898 + s * 78.233) * 0.5 + 0.5;
    return (t) => {
      T.enter(F.card, t); F.blob(t);
      // wobble grows with each pull and each drop
      let amp = 0.55 * B.filter((b) => b.gone).length, kick = 0;
      pulls.forEach((q) => { if (t > q.at + 0.3) { amp += 0.55; kick += 2.2 * Math.exp(-(t - q.at - 0.3) * 2.2); } });
      drops.forEach((d) => { if (t > d.at + 0.35) { amp += 0.7; kick += 3 * Math.exp(-(t - d.at - 0.35) * 2.5); } });
      let ang = (amp + kick) * Math.sin(t * 5.2);
      const coll = col0 != null && t > col0;
      if (col0 != null && t > col0 - 0.6 && !coll) ang += Math.sin(t * 30) * 2.5 * C.k(t, col0 - 0.6, 0.6);
      tw.style.transform = `rotate(${coll ? 0 : ang}deg)`;
      B.forEach((b, i) => {
        const k = spring(t, b.at, 0.55); b.el.style.opacity = C.k(t, b.at, 0.08);
        let tx = 0, ty = (1 - k) * -120, rot = 0, op = C.k(t, b.at, 0.08);
        const q = b.pulled;
        if (q && t > q.at) { const u = C.k(t, q.at, 0.7, 'inOut'); tx = q.dir * u * (BW + 120); rot = q.dir * u * 8; ty += u * 14; op *= 1 - C.k(t, q.at + 0.75, 0.35); }
        if (coll && !(q && t > q.at + 1.1)) {
          const dt = t - col0, s = rnd(i, 1) - 0.5, vx = s * 520 + (b.c - 1) * 160, vr = (rnd(i, 2) - 0.5) * 420, g = 2600 * (0.6 + 0.4 * rnd(i, 3));
          const target = (NR - 1) * (BH + G) - b.y - Math.floor(rnd(i, 4) * 3) * BH * 0.7, fy = Math.min(0.5 * g * dt * dt, Math.max(0, target));
          const tFall = Math.sqrt(2 * Math.max(target, 1) / g), dtx = Math.min(dt, tFall + 0.12);
          tx = Math.max(-(CX - TW / 2) + 12 - b.x, Math.min(W - (CX - TW / 2) - BW - 12 - b.x, vx * dtx));
          ty = fy; rot = vr * dtx;
        }
        if (b.gone) op = 0;
        b.el.style.opacity = op; b.el.style.transform = `translate(${tx}px,${ty}px) rotate(${rot}deg)`;
        if (q?.say) { const nx = pulls.find((z) => z.at > q.at && z.say), end = nx ? nx.at + 0.3 : 99; const u = C.k(t, q.at + 0.35, 0.15) * (1 - C.k(t, end, 0.12)); q.say.style.opacity = u; q.say.style.left = CX - q.say.offsetWidth / 2 + 'px'; q.say.style.top = 26 + 'px'; q.say.style.transform = `scale(${0.5 + 0.5 * spring(t, q.at + 0.35, 0.5)})`; }
      });
      drops.forEach((d, i) => {
        const k = spring(t, d.at, 0.6); d.el.style.opacity = C.k(t, d.at, 0.08);
        let ty = (1 - k) * -260, rot = 0;
        if (coll) { const dt = t - col0; ty = Math.min(0.5 * 2600 * dt * dt, NR * (BH + G) + (i + 1) * (BH + G) - BH - 4); rot = (i % 2 ? 1 : -1) * Math.min(dt, 0.6) * 30; }
        d.el.style.transform = `translateY(${ty}px) rotate(${rot}deg)`;
      });
      if (meter) {
        let v = 100 - 14 * B.filter((b) => b.gone).length; pulls.forEach((q) => { v -= 14 * C.k(t, q.at + 0.3, 0.5, 'out'); }); drops.forEach((d) => { v -= 10 * C.k(t, d.at + 0.35, 0.5, 'out'); });
        if (col0 != null) v = v * (1 - C.k(t, col0, 0.5, 'out'));
        v = Math.max(0, v); const c = v > 60 ? LX.green : v > 30 ? LX.gold : LX.red;
        meter.fill.style.height = v + '%'; meter.fill.style.background = c; meter.val.style.color = c; meter.val.textContent = Math.round(v) + ' %';
      }
      F.extraShake = coll && t < col0 + 0.9 ? Math.sin(t * 80) * 12 * (col0 + 0.9 - t) : 0;
      pills.forEach((q) => { q.el.style.opacity = C.k(t, q.at, 0.1); q.el.style.transform = `translateY(${(1 - spring(t, q.at, 0.6)) * -30}px) scale(${0.6 + 0.4 * spring(t, q.at, 0.5)})`; });
      F.fin(t);
    };
  };

  // ---------------------------------------------------------- lxInsider ---
  // CEO buys his own stock in N tranches (receipts stack in green), the price
  // line crashes, every receipt flips red with a shake, and the loss counter
  // either scrambles ("−?.???.??? €", hidden) or resolves (reveal: true).
  S.lxInsider = (st, p, ctx) => {
    const F = lxFrame(st, p, ctx, 'red', p.stageH || 700), { stage, W, SH } = F;
    stage.style.overflow = 'hidden';
    // background crash line
    const svg = C.s('svg', { width: W, height: SH, viewBox: `0 0 ${W} ${SH}`, style: 'position:absolute;left:0;top:0;z-index:1' }, stage);
    const N = 30, pts = [...Array(N)].map((_, i) => { const u = i / (N - 1); const up = u < 0.45 ? u / 0.45 : 1 - (u - 0.45) / 0.55; return [20 + u * (W - 40), SH * 0.62 - up * SH * 0.38 + Math.sin(i * 1.9) * 14 + (u > 0.45 ? (u - 0.45) * SH * 0.5 : 0)]; });
    const d = pts.map((q, i) => (i ? 'L' : 'M') + q[0].toFixed(1) + ' ' + q[1].toFixed(1)).join(' ');
    const ln = C.s('path', { d, fill: 'none', stroke: LX.red, 'stroke-width': 7, 'stroke-linecap': 'round', 'stroke-linejoin': 'round', opacity: 0.22 }, svg);
    const len = ln.getTotalLength(); ln.setAttribute('stroke-dasharray', len); ln.setAttribute('stroke-dashoffset', len);
    // CEO chip
    const ceo = C.h('div', { class: 'ctr', style: { position: 'absolute', left: '28px', top: '22px', gap: '16px', padding: '10px 24px 10px 10px', borderRadius: '44px', background: '#fff', border: '2px solid #e8eaee', boxShadow: '0 10px 26px rgba(17,19,23,.10)', zIndex: 4, opacity: 0 } }, stage);
    const av = C.h('div', { class: 'ctr', style: { width: '64px', height: '64px', borderRadius: '50%', background: LX.dark, justifyContent: 'center', fontSize: '36px', flex: 'none' } }, ceo, p.avatar || '👔');
    const ct = C.h('div', {}, ceo);
    C.h('div', { style: { fontSize: '28px', fontWeight: 900, color: LX.dark, lineHeight: 1.1, whiteSpace: 'nowrap' } }, ct, p.who || 'Der Chef');
    C.h('div', { style: { fontSize: '20px', fontWeight: 700, color: '#8b9099', whiteSpace: 'nowrap' } }, ct, p.role || 'CEO');
    if (p.brand) { const bx = C.h('div', { class: 'ctr', style: { position: 'absolute', right: '28px', top: '22px', width: '84px', height: '84px', borderRadius: '24px', background: '#fff', border: '2px solid #e8eaee', justifyContent: 'center', boxShadow: '0 10px 26px rgba(17,19,23,.10)', zIndex: 4 } }, stage); C.chip(p.brand, 60, bx); }
    // receipts grid
    const NB = p.buys || 9, CW = 196, CH = 84, GP = 16, GW = 3 * CW + 2 * GP, GX = (W - GW) / 2, GY = 124;
    const bAt = p.buyAt ?? 0.5, bStep = p.buyStep ?? 0.28, flipAt = p.flipAt ?? bAt + NB * bStep + 0.5;
    const R = [...Array(NB)].map((_, i) => {
      const x = GX + (i % 3) * (CW + GP), y = GY + Math.floor(i / 3) * (CH + GP);
      const el = C.h('div', { style: { position: 'absolute', left: x + 'px', top: y + 'px', width: CW + 'px', height: CH + 'px', zIndex: 3, perspective: '600px', opacity: 0 } }, stage);
      const inner = C.h('div', { style: { position: 'absolute', inset: 0, transformStyle: 'preserve-3d' } }, el);
      const face = (bg, col, txt, sub, back) => { const f = C.h('div', { class: 'ctr', style: { position: 'absolute', inset: 0, borderRadius: '18px', background: bg, border: `3px solid ${col}`, boxShadow: `0 8px 20px ${lxTint(col, 0.22)}`, gap: '12px', padding: '0 14px', boxSizing: 'border-box', backfaceVisibility: 'hidden', transform: back ? 'rotateX(180deg)' : 'none' } }, inner);
        C.h('div', { class: 'ctr', style: { width: '44px', height: '44px', borderRadius: '50%', background: col, color: '#fff', justifyContent: 'center', fontSize: '24px', fontWeight: 900, flex: 'none' } }, f, back ? '▼' : '▲');
        const tt = C.h('div', {}, f); C.h('div', { style: { fontSize: '25px', fontWeight: 900, color: col, whiteSpace: 'nowrap', lineHeight: 1.1 } }, tt, txt); C.h('div', { style: { fontSize: '18px', fontWeight: 700, color: '#8b9099', whiteSpace: 'nowrap' } }, tt, sub); };
      face('#fff', LX.green, (p.buyWord || 'KAUF') + ' #' + (i + 1), p.buySub || 'eigene Aktie', false);
      face('#fff5f4', LX.red, 'MINUS', p.lossSub || 'im Minus', true);
      const at = bAt + i * bStep; ctx.cue('pop', at, 0.32); ctx.cue('ding', at + 0.05, 0.16);
      return { el, inner, at, i };
    });
    ctx.cue('whoosh', flipAt - 0.1, 0.45); ctx.cue('downer', flipAt + 0.2, 0.55); ctx.cue('impact', flipAt + 0.35, 0.6);
    // counter
    const CY = GY + 3 * (CH + GP) + 14;
    const lab = C.h('div', { style: { position: 'absolute', left: 0, right: 0, top: CY + 'px', textAlign: 'center', fontSize: '28px', fontWeight: 800, color: '#6b7079', zIndex: 4, opacity: 0 } }, stage, p.label || 'Buchverlust des Chefs:');
    const VS = p.valueSize || 100;
    const val = C.h('div', { style: { position: 'absolute', left: 0, right: 0, top: CY + 40 + 'px', textAlign: 'center', fontSize: VS + 'px', fontWeight: 900, color: LX.red, letterSpacing: '-3px', lineHeight: 1, whiteSpace: 'nowrap', fontVariantNumeric: 'tabular-nums', zIndex: 4, opacity: 0 } }, stage, '');
    const cAt = p.counterAt ?? flipAt + 0.5, reveal = !!p.reveal, vEnd = cAt + (reveal ? 0.9 : 0.1);
    const burst = lxBurst(stage, W / 2, CY + 40 + VS / 2, LX.red, 14);
    if (reveal) { T.countSfx(ctx, p.value, cAt, 0.9); ctx.cue('impact', vEnd, 0.6); ctx.cue('alert', vEnd + 0.1, 0.35); }
    else { for (let s = 0; s < 1.6; s += 0.2) ctx.cue('tick', cAt + s, 0.22); ctx.cue('blip', cAt + 1.7, 0.35); }
    const row = C.h('div', { style: { position: 'absolute', left: '16px', right: '16px', bottom: '18px', textAlign: 'center', zIndex: 5 } }, stage);
    const pills = (p.pills || []).map((q) => { const el = lxPill(row, q); ctx.cue('pop', q.at, 0.35); return { el, at: q.at }; });
    F.cues(99, 99);
    const hidden = p.hidden || '−?.???.??? €';
    return (t) => {
      T.enter(F.card, t); F.blob(t);
      ln.setAttribute('stroke-dashoffset', len * (1 - C.k(t, 0.2, flipAt + 0.4, 'inOut')));
      ceo.style.opacity = C.k(t, 0.15, 0.15); ceo.style.transform = `translateX(${(1 - spring(t, 0.15, 0.6)) * -80}px)`;
      av.style.transform = t > flipAt + 0.2 ? `rotate(${Math.sin(t * 24) * 6 * Math.exp(-(t - flipAt - 0.2) * 1.5)}deg)` : 'none';
      R.forEach((r) => {
        const k = spring(t, r.at, 0.55); r.el.style.opacity = C.k(t, r.at, 0.08);
        const fl = C.k(t, flipAt + r.i * 0.04, 0.45, 'inOut');
        const sh = t > flipAt + 0.4 ? Math.sin(t * 40 + r.i) * 4 * Math.exp(-(t - flipAt - 0.4) * 3) : 0;
        r.el.style.transform = `translateY(${(1 - k) * -70 + sh}px) scale(${0.7 + 0.3 * k})`;
        r.inner.style.transform = `rotateX(${fl * 180}deg)`;
      });
      lab.style.opacity = C.k(t, cAt - 0.2, 0.15);
      val.style.opacity = C.k(t, cAt, 0.1);
      if (reveal) {
        val.textContent = C.count(p.value, C.k(t, cAt, 0.9, 'out'));
        val.style.filter = 'none';
        val.style.transform = `scale(${t > vEnd ? 1 + 0.14 * Math.exp(-(t - vEnd) * 7) * Math.cos((t - vEnd) * 22) : 0.8 + 0.2 * spring(t, cAt, 0.6)})`;
        burst(t, vEnd);
      } else {
        const fr = Math.floor(t * 18);
        val.textContent = hidden.replace(/\?/g, (_, o) => (t < cAt + 1.7) ? String((fr * 7 + o * 3) % 10) : '?');
        val.style.filter = t < cAt + 1.7 ? 'blur(3px)' : 'none';
        val.style.transform = `scale(${t > cAt + 1.7 ? 1 + 0.1 * Math.exp(-(t - cAt - 1.7) * 7) * Math.cos((t - cAt - 1.7) * 22) : 1}) rotate(${t > cAt + 1.7 ? Math.sin(t * 20) * 1.5 : 0}deg)`;
      }
      F.extraShake = t > flipAt + 0.3 && t < flipAt + 0.8 ? Math.sin(t * 85) * 10 * (flipAt + 0.8 - t) / 0.5 : 0;
      pills.forEach((q) => { q.el.style.opacity = C.k(t, q.at, 0.1); q.el.style.transform = `translateY(${(1 - spring(t, q.at, 0.6)) * 40}px) scale(${0.6 + 0.4 * spring(t, q.at, 0.5)})`; });
      F.fin(t);
    };
  };

  // --------------------------------------------------------- lxBreaking ---
  // Cinematic duel: red BREAKING ticker, "Mensch" vs "KI" bars; the KI bar
  // overtakes the human level (flash + shake + stamp). Optional cap: a heavy
  // "Obergrenze" bar slams down and presses the KI bar under a limit.
  S.lxBreaking = (st, p, ctx) => {
    const F = lxFrame(st, p, ctx, 'red', p.stageH || 680), { stage, W, SH } = F;
    stage.style.overflow = 'hidden';
    const world = C.h('div', { style: { position: 'absolute', inset: 0, zIndex: 2, transformOrigin: '50% 60%' } }, stage);
    // ticker
    const TK = 58, tk = C.h('div', { style: { position: 'absolute', left: 0, right: 0, top: 0, height: TK + 'px', background: LX.red, overflow: 'hidden', zIndex: 5, opacity: 0 } }, stage);
    const run = C.h('div', { style: { position: 'absolute', left: '200px', top: 0, height: TK + 'px', lineHeight: TK + 'px', whiteSpace: 'nowrap', fontSize: '28px', fontWeight: 900, color: '#fff', letterSpacing: '1px' } }, tk, (' +++ ' + (p.ticker || 'KI SCHLAUER ALS MENSCHEN')).repeat(6));
    C.h('div', { class: 'ctr', style: { position: 'absolute', left: 0, top: 0, height: TK + 'px', padding: '0 22px', background: LX.dark, color: '#fff', fontSize: '28px', fontWeight: 900, letterSpacing: '2px', gap: '10px', zIndex: 2 } }, tk, '<span style="width:14px;height:14px;border-radius:50%;background:#ff3b30;display:inline-block"></span>' + (p.badge || 'BREAKING'));
    // bars
    const BT = TK + 70, BB = SH - 96, BH = BB - BT, BW = p.barW || 190;
    const mk = (cx, col, icon, name) => {
      const tr = C.h('div', { style: { position: 'absolute', left: cx - BW / 2 + 'px', top: BT + 'px', width: BW + 'px', height: BH + 'px', borderRadius: '26px', background: '#e9ebef', overflow: 'hidden' } }, world);
      const fill = C.h('div', { style: { position: 'absolute', left: 0, right: 0, bottom: 0, height: '0px', borderRadius: '26px', background: `linear-gradient(180deg, ${col}, ${lxTint(col, 0.75)})`, boxShadow: `0 0 30px ${lxTint(col, 0.5)}` } }, tr);
      const lab = C.h('div', { class: 'ctr', style: { position: 'absolute', left: cx - 160 + 'px', width: '320px', top: BB + 16 + 'px', justifyContent: 'center', gap: '12px', fontSize: '34px', fontWeight: 900, color: col } }, world);
      C.h('span', { style: { fontSize: '40px' } }, lab, icon); C.h('span', {}, lab, name);
      return { tr, fill, lab };
    };
    const hx = W * 0.3, ax = W * 0.7;
    const Hm = mk(hx, LX.blue, '🧠', p.human || 'Mensch'), Ai = mk(ax, LX.red, '🤖', p.ai || 'KI');
    const hv = p.humanLevel ?? 0.62, aEnd = p.aiLevel ?? 0.9, aAt = p.aiAt ?? 0.8, cross = p.crossAt ?? 2.6, grow = p.growDur ?? 3.0;
    // human level line
    const hy = BB - BH * hv;
    const line = C.h('div', { style: { position: 'absolute', left: '40px', right: '40px', top: hy + 'px', height: '0', borderTop: `4px dashed ${LX.blue}`, opacity: 0, zIndex: 3 } }, world);
    const lt = C.h('div', { style: { position: 'absolute', left: '40px', top: hy - 40 + 'px', fontSize: '22px', fontWeight: 900, color: LX.blue, background: '#fff', padding: '2px 10px', borderRadius: '10px', opacity: 0, zIndex: 3 } }, world, p.lineText || 'Mensch-Niveau');
    // cap
    const cap = p.cap, cy = cap ? BB - BH * (cap.level ?? 0.7) : 0;
    const capEl = cap ? C.h('div', { class: 'ctr', style: { position: 'absolute', left: ax - BW / 2 - 50 + 'px', width: BW + 100 + 'px', top: '0px', height: '54px', justifyContent: 'center', gap: '10px', borderRadius: '14px', background: LX.dark, color: '#fff', fontSize: '24px', fontWeight: 900, boxShadow: '0 14px 30px rgba(17,19,23,.35)', zIndex: 4, opacity: 0 } }, world, '🔒 ' + (cap.text || 'OBERGRENZE')) : null;
    // stamp + flash
    const stamp = C.h('div', { style: { position: 'absolute', left: '50%', top: BT + BH * 0.3 + 'px', transform: 'translate(-50%,-50%)', padding: '10px 28px', border: `7px solid ${LX.red}`, borderRadius: '18px', color: LX.red, background: 'rgba(255,255,255,.92)', fontSize: (p.stampSize || 64) + 'px', fontWeight: 900, whiteSpace: 'nowrap', letterSpacing: '-1px', zIndex: 6, opacity: 0 } }, stage, p.seal || 'KI > MENSCH');
    const flash = C.h('div', { style: { position: 'absolute', inset: 0, background: '#fff', zIndex: 7, opacity: 0, pointerEvents: 'none' } }, stage);
    const burst = lxBurst(stage, ax, hy, LX.red, 14);
    const sAt = p.stampAt ?? cross + 0.25, cAt = cap ? cap.at : 99;
    ctx.cue('alert', 0.15, 0.4); ctx.cue('whoosh', aAt, 0.35); ctx.cue('riser', aAt + 0.2, 0.3);
    ctx.cue('impact', cross, 0.7); ctx.cue('alert', cross + 0.05, 0.4); ctx.cue('stamp', sAt, 0.5);
    if (cap) { ctx.cue('whoosh', cAt - 0.25, 0.4); ctx.cue('impact', cAt + 0.25, 0.7); ctx.cue('downer', cAt + 0.35, 0.45); }
    const row = C.h('div', { style: { position: 'absolute', left: '16px', right: '16px', bottom: '14px', textAlign: 'center', zIndex: 6 } }, stage);
    const pills = (p.pills || []).map((q) => { const el = lxPill(row, q); ctx.cue('pop', q.at, 0.35); return { el, at: q.at }; });
    F.cues(99, 99);
    // ai level over time: ease up, crossing human level exactly at `cross`
    const aiLv = (t) => {
      const u = C.k(t, aAt, grow, 'out'); let v = aEnd * u;
      if (cap && t > cAt + 0.2) { const k = spring(t, cAt + 0.2, 0.7); const lim = cap.level - 0.03; v = v + (Math.min(v, lim) - v) * k; }
      return v;
    };
    return (t) => {
      T.enter(F.card, t); F.blob(t);
      world.style.transform = `scale(${1 + 0.035 * C.k(t, 0, 7, 'inOut')})`;
      tk.style.opacity = C.k(t, 0.1, 0.15); run.style.transform = `translateX(${-t * 150}px)`;
      Hm.fill.style.height = BH * hv * C.k(t, 0.3, 0.9, 'out') + 'px';
      const av = aiLv(t); Ai.fill.style.height = BH * av + 'px';
      Ai.fill.style.background = av > hv ? `linear-gradient(180deg, ${LX.red}, ${lxTint(LX.red, 0.75)})` : `linear-gradient(180deg, ${LX.gold}, ${lxTint(LX.gold, 0.7)})`;
      line.style.opacity = lt.style.opacity = C.k(t, 1.0, 0.2);
      [Hm, Ai].forEach((b, i) => { b.lab.style.opacity = C.k(t, 0.3 + i * 0.2, 0.15); });
      const fl = t > cross ? Math.exp(-(t - cross) * 7) : 0; flash.style.opacity = 0.75 * fl;
      burst(t, cross);
      F.extraShake = (t > cross && t < cross + 0.6 ? Math.sin(t * 80) * 12 * (cross + 0.6 - t) / 0.6 : 0) + (cap && t > cAt + 0.2 && t < cAt + 0.7 ? Math.sin(t * 90) * 10 * (cAt + 0.7 - t) / 0.5 : 0);
      const sk = spring(t, sAt, 0.55); stamp.style.opacity = C.k(t, sAt, 0.06) * (cap && t > cAt - 0.3 ? 1 - C.k(t, cAt - 0.3, 0.2) : 1);
      stamp.style.transform = `translate(-50%,-50%) rotate(-8deg) scale(${2.2 - 1.2 * sk})`;
      if (capEl) { const k = C.k(t, cAt - 0.2, 0.4, 'in'); capEl.style.opacity = C.k(t, cAt - 0.25, 0.08); const yy = -60 + (cy - 54 - -60) * k; const b = t > cAt + 0.2 ? Math.exp(-(t - cAt - 0.2) * 6) * Math.sin((t - cAt - 0.2) * 30) * 8 : 0; capEl.style.top = yy + b + 'px'; }
      Ai.tr.style.transform = cap && t > cAt + 0.2 ? `scaleX(${1 + 0.08 * Math.exp(-(t - cAt - 0.2) * 5)})` : 'none';
      pills.forEach((q) => { q.el.style.opacity = C.k(t, q.at, 0.1); q.el.style.transform = `translateY(${(1 - spring(t, q.at, 0.6)) * 40}px)`; });
      F.fin(t);
    };
  };

  // ------------------------------------------------------------ lxTiles ---
  S.lxTiles = (st, p, ctx) => {
    const tone0 = (p.tiles || [])[0]?.tone || 'green';
    const F = lxFrame(st, p, ctx, p.tagTone || (tone0 === 'red' ? 'red' : tone0), p.stageH || 420), { stage, W, SH } = F;
    const tiles = (p.tiles || []).slice(0, 4), NR = Math.ceil(tiles.length / 2), GP = 22, GW = (W - 56 - GP) / 2, GH = (SH - 56 - GP * (NR - 1)) / NR;
    const BADGE = { green: '▲', red: '▼', gold: '!', blue: '●', purple: '●' };
    const T4 = tiles.map((q, i) => {
      const col = LX[q.tone || 'green'], single = tiles.length % 2 === 1 && i === tiles.length - 1;
      const x = single ? (W - GW) / 2 : 28 + (i % 2) * (GW + GP), y = 28 + Math.floor(i / 2) * (GH + GP);
      const el = C.h('div', { style: { position: 'absolute', left: x + 'px', top: y + 'px', width: GW + 'px', height: GH + 'px', borderRadius: '26px', background: '#fff', border: '2px solid #e8eaee', boxShadow: '0 12px 30px rgba(17,19,23,.08)', boxSizing: 'border-box', padding: '20px 22px 18px 30px', overflow: 'hidden', zIndex: 2, opacity: 0 } }, stage);
      const bar = C.h('div', { style: { position: 'absolute', left: 0, top: 0, bottom: 0, width: '10px', background: col, transformOrigin: '50% 100%' } }, el);
      const hd = C.h('div', { class: 'ctr', style: { justifyContent: 'flex-start', gap: '14px' } }, el);
      const ic = C.h('div', { class: 'ctr', style: { width: '62px', height: '62px', borderRadius: '18px', background: lxTint(col, 0.12), justifyContent: 'center', fontSize: '36px', flex: 'none' } }, hd);
      if (q.flag) ic.innerHTML = flagIcon(q.flag, 46, 31); else if (q.brand) C.chip(q.brand, 50, ic); else ic.textContent = q.icon || '📈';
      const tt = C.h('div', { style: { minWidth: 0, flex: 1 } }, hd);
      C.h('div', { style: { fontSize: (q.nameSize || 28) + 'px', fontWeight: 900, color: LX.dark, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis', lineHeight: 1.1 } }, tt, q.name);
      if (q.sub) C.h('div', { style: { fontSize: '20px', fontWeight: 700, color: '#8b9099', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis', marginTop: '3px' } }, tt, q.sub);
      const bd = C.h('div', { class: 'ctr', style: { position: 'absolute', right: '16px', top: '16px', width: '40px', height: '40px', borderRadius: '50%', background: col, color: '#fff', fontSize: '20px', fontWeight: 900, justifyContent: 'center', opacity: 0 } }, el, BADGE[q.tone || 'green']);
      const v = C.h('div', { style: { position: 'absolute', left: '30px', bottom: '14px', fontSize: (q.size || 60) + 'px', fontWeight: 900, color: col, letterSpacing: '-2px', whiteSpace: 'nowrap', lineHeight: 1, fontVariantNumeric: 'tabular-nums', transformOrigin: '0 100%' } }, el, '');
      const big = (q.big && p.showBig) ? C.h('div', { style: { position: 'absolute', right: '18px', bottom: '10px', fontSize: '64px', opacity: 0 } }, el, q.big) : null;
      const at = q.at ?? 0.5 + i * 0.8, cnt = q.countUp !== false && /\d/.test(q.value || '');
      ctx.cue('whoosh', at - 0.05, 0.3); ctx.cue('pop', at + 0.15, 0.4); if (cnt) T.countSfx(ctx, q.value, at + 0.3, 0.6); else ctx.cue('blip', at + 0.35, 0.35);
      ctx.cue(q.tone === 'red' ? 'downer' : q.tone === 'green' ? 'ding' : 'tick', at + 0.95, 0.3);
      return { el, bar, bd, v, big, q, at, cnt };
    });
    const last = T4.length ? T4[T4.length - 1].at : 0;
    F.cues(last + 1.2, last + 1.7);
    return (t) => {
      T.enter(F.card, t); F.blob(t);
      T4.forEach((o) => {
        const k = spring(t, o.at, 0.7); o.el.style.opacity = C.k(t, o.at, 0.1); o.el.style.transform = `translateY(${(1 - k) * 60}px) scale(${0.9 + 0.1 * k})`;
        o.bar.style.transform = `scaleY(${C.k(t, o.at + 0.1, 0.5, 'out')})`;
        o.v.textContent = o.cnt ? C.count(o.q.value, C.k(t, o.at + 0.3, 0.6, 'out')) : (t > o.at + 0.3 ? o.q.value : '');
        const land = o.at + (o.cnt ? 0.9 : 0.35); o.v.style.transform = `scale(${t > land ? 1 + 0.12 * Math.exp(-(t - land) * 7) * Math.cos((t - land) * 22) : 1})`;
        o.bd.style.opacity = C.k(t, o.at + 0.9, 0.1); o.bd.style.transform = `scale(${spring(t, o.at + 0.9, 0.5)})`;
        if (o.big) { o.big.style.opacity = C.k(t, o.at + 0.5, 0.2) * 0.95; o.big.style.transform = `translateY(${Math.sin(t * 3 + o.at) * 6}px) rotate(${Math.sin(t * 2) * 6}deg)`; }
      });
      F.fin(t);
    };
  };

  // ------------------------------------------------------------ lxChart ---
  // Drawn line chart: path from `from` to `to` (first arrow) with natural
  // wiggle, area fill, glowing head dot, dashed level marks, delta badge.
  S.lxChart = (st, p, ctx) => {
    const ar = (p.arrows || [])[0] || {}, tone = ar.tone || 'red';
    const F = lxFrame(st, p, ctx, tone, p.stageH || 560), { stage, W, SH, col } = F;
    const lo = p.lo, hi = p.hi, L = 40, R = W - 190, TOP = 60, BOT = SH - 50, Y = (v) => TOP + (hi - v) / (hi - lo) * (BOT - TOP);
    const svg = C.s('svg', { width: W, height: SH, viewBox: `0 0 ${W} ${SH}`, style: 'position:absolute;left:0;top:0;z-index:2;overflow:visible' }, stage);
    const defs = C.s('defs', {}, svg); const gr = C.s('linearGradient', { id: 'lxg' + p.tag?.length, x1: 0, y1: 0, x2: 0, y2: 1 }, defs);
    C.s('stop', { offset: '0%', 'stop-color': col, 'stop-opacity': 0.28 }, gr); C.s('stop', { offset: '100%', 'stop-color': col, 'stop-opacity': 0 }, gr);
    const from = ar.from ?? (p.marks || [])[0]?.value, to = ar.to ?? (p.marks || [])[1]?.value, N = 36, amp = Math.abs(to - from) * 0.09;
    const pts = [...Array(N)].map((_, i) => { const u = i / (N - 1), e = u * u * (3 - 2 * u); const w = (Math.sin(i * 1.7) + Math.sin(i * 0.63 + 1) * 0.8) * amp * Math.sin(u * Math.PI); return [L + u * (R - L), Y(from + (to - from) * e + w)]; });
    const d = pts.map((q, i) => (i ? 'L' : 'M') + q[0].toFixed(1) + ' ' + q[1].toFixed(1)).join(' ');
    const area = C.s('path', { d: d + ` L ${R} ${BOT} L ${L} ${BOT} Z`, fill: `url(#lxg${p.tag?.length})`, opacity: 0 }, svg);
    const line = C.s('path', { d, fill: 'none', stroke: col, 'stroke-width': 8, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }, svg);
    const len = line.getTotalLength(); line.setAttribute('stroke-dasharray', len); line.setAttribute('stroke-dashoffset', len);
    const dot = C.s('circle', { r: 13, fill: col, stroke: '#fff', 'stroke-width': 5, opacity: 0 }, svg);
    const halo = C.s('circle', { r: 13, fill: 'none', stroke: col, 'stroke-width': 4, opacity: 0 }, svg);
    // marks
    const MK = (p.marks || []).map((m, i) => {
      const y = Y(m.value), c = LX[m.tone || 'dark'] || LX.dark;
      const ln = C.h('div', { style: { position: 'absolute', left: L + 'px', width: W - L - 30 + 'px', top: y + 'px', height: 0, borderTop: `3px dashed ${lxTint(c, 0.55)}`, opacity: 0, zIndex: 1, transformOrigin: '0 0' } }, stage);
      const lab = C.h('div', { class: 'ctr', style: { position: 'absolute', left: (m.labelX ?? L) + 'px', top: (m.below ? y + 10 : y - 52) + 'px', gap: '10px', opacity: 0, zIndex: 4 } }, stage);
      C.h('div', { style: { fontSize: '22px', fontWeight: 800, color: '#6b7079', whiteSpace: 'nowrap' } }, lab, m.label || '');
      C.h('div', { style: { padding: '4px 14px', borderRadius: '12px', background: c, color: '#fff', fontSize: '30px', fontWeight: 900, whiteSpace: 'nowrap', boxShadow: `0 6px 16px ${lxTint(c, 0.3)}` } }, lab, m.text);
      return { ln, lab, at: m.at ?? 0.4 + i * 0.5 };
    });
    // delta badge with bracket
    const BX = W - 120, y1 = Y(from), y2 = Y(to);
    const brk = C.h('div', { style: { position: 'absolute', left: BX + 'px', top: Math.min(y1, y2) + 'px', width: '22px', height: Math.abs(y2 - y1) + 'px', borderRight: `6px solid ${col}`, borderTop: `6px solid ${col}`, borderBottom: `6px solid ${col}`, borderRadius: '0 14px 14px 0', boxSizing: 'border-box', transformOrigin: `50% ${y2 > y1 ? '0' : '100%'}`, opacity: 0, zIndex: 3 } }, stage);
    const badge = pillEl(stage, ar.text || '', col, '#fff', ar.size || 46, { left: BX - 70 + 'px', top: (y1 + y2) / 2 - 34 + 'px', boxShadow: `0 12px 28px ${lxTint(col, 0.4)}`, zIndex: 5 });
    const burst = lxBurst(stage, BX - 10, (y1 + y2) / 2, col);
    const dAt = p.drawAt ?? 0.5, dDur = p.drawDur ?? 1.6, bAt = ar.at ?? dAt + dDur + 0.1;
    MK.forEach((m) => ctx.cue('blip', m.at, 0.3)); ctx.cue('whoosh', dAt, 0.4); for (let i = 0; i < 5; i++) ctx.cue('tick', dAt + i * dDur / 5, 0.22);
    ctx.cue(tone === 'red' ? 'whoosh-down' : 'riser', dAt + 0.2, 0.35); ctx.cue('impact', bAt, 0.5); ctx.cue(tone === 'red' ? 'downer' : 'success', bAt + 0.1, 0.4);
    F.cues(bAt + 0.8, bAt + 1.3);
    return (t) => {
      T.enter(F.card, t); F.blob(t);
      MK.forEach((m) => { m.ln.style.opacity = C.k(t, m.at, 0.1); m.ln.style.transform = `scaleX(${C.k(t, m.at, 0.5, 'inOut')})`; m.lab.style.opacity = C.k(t, m.at + 0.2, 0.15); m.lab.style.transform = `translateY(${(1 - spring(t, m.at + 0.2, 0.6)) * 20}px)`; });
      const k = C.k(t, dAt, dDur, 'inOut'); line.setAttribute('stroke-dashoffset', len * (1 - k));
      const pt = line.getPointAtLength(len * k); dot.setAttribute('cx', pt.x); dot.setAttribute('cy', pt.y); dot.setAttribute('opacity', t > dAt ? 1 : 0);
      halo.setAttribute('cx', pt.x); halo.setAttribute('cy', pt.y); const ph = (t * 1.4) % 1; halo.setAttribute('r', 13 + ph * 26); halo.setAttribute('opacity', t > dAt ? 0.6 * (1 - ph) : 0);
      area.setAttribute('opacity', C.k(t, dAt + dDur * 0.6, 0.6));
      brk.style.opacity = C.k(t, bAt - 0.3, 0.1); brk.style.transform = `scaleY(${C.k(t, bAt - 0.3, 0.4, 'out')})`;
      badge.style.opacity = C.k(t, bAt, 0.08); badge.style.transform = `scale(${spring(t, bAt, 0.6)}) rotate(-3deg)`;
      burst(t, bAt);
      F.fin(t);
    };
  };

  // ---------------------------------------------------------- lxNetwork ---
  S.lxNetwork = (st, p, ctx) => {
    const F = lxFrame(st, p, ctx, p.flow || 'red', p.stageH || 620), { stage, W, SH, col } = F;
    const BW = 336, BH = 160, CX = W / 2, CY = SH / 2, CR = 108;
    const svg = C.s('svg', { width: W, height: SH, viewBox: `0 0 ${W} ${SH}`, style: 'position:absolute;left:0;top:0;z-index:1' }, stage);
    const slots = [[22, 22], [W - BW - 22, 22], [22, SH - BH - 22], [W - BW - 22, SH - BH - 22]];
    const NS = (p.nodes || []).slice(0, 4).map((n, i) => {
      const [x, y] = slots[i], c = LX[n.tone || 'blue'], bx = x + BW / 2, by = y + BH / 2;
      const line = C.s('line', { x1: CX, y1: CY, x2: CX, y2: CY, stroke: c, 'stroke-width': 5, 'stroke-dasharray': '2 14', 'stroke-linecap': 'round', opacity: 0 }, svg);
      const box = C.h('div', { style: { position: 'absolute', left: x + 'px', top: y + 'px', width: BW + 'px', height: BH + 'px', borderRadius: '24px', background: '#fff', border: '2px solid #e8eaee', borderTop: `8px solid ${c}`, boxShadow: '0 14px 30px rgba(17,19,23,.1)', boxSizing: 'border-box', padding: '14px 18px', zIndex: 3, opacity: 0 } }, stage);
      const hd = C.h('div', { class: 'ctr', style: { justifyContent: 'flex-start', gap: '12px' } }, box);
      const ic = C.h('div', { class: 'ctr', style: { width: '54px', height: '54px', borderRadius: '16px', background: lxTint(c, 0.12), justifyContent: 'center', fontSize: '32px', flex: 'none' } }, hd);
      if (n.brand) C.chip(n.brand, 44, ic); else if (n.flag) ic.innerHTML = flagIcon(n.flag, 42, 28); else ic.textContent = n.icon || '•';
      const tt = C.h('div', { style: { minWidth: 0 } }, hd);
      C.h('div', { style: { fontSize: '27px', fontWeight: 900, color: LX.dark, whiteSpace: 'nowrap' } }, tt, n.name);
      if (n.sub) C.h('div', { style: { fontSize: '19px', fontWeight: 700, color: '#8b9099', whiteSpace: 'nowrap' } }, tt, n.sub);
      const fact = C.h('div', { style: { position: 'absolute', left: '16px', right: '16px', bottom: '14px', padding: '7px 10px', borderRadius: '12px', background: lxTint(c, 0.12), color: c, fontSize: '22px', fontWeight: 900, textAlign: 'center', whiteSpace: 'nowrap', overflow: 'hidden', opacity: 0 } }, box, n.fact || '');
      const at = n.at ?? (p.nodesAt ?? 0.9) + i * (p.nodeStep ?? 0.8);
      ctx.cue('whoosh', at, 0.35); ctx.cue('pop', at + 0.3, 0.4); ctx.cue(n.tone === 'red' ? 'alert' : 'blip', at + 0.6, 0.3);
      return { line, box, fact, at, bx, by };
    });
    const ring = C.h('div', { style: { position: 'absolute', left: CX - CR + 'px', top: CY - CR + 'px', width: CR * 2 + 'px', height: CR * 2 + 'px', borderRadius: '50%', border: `4px solid ${col}`, opacity: 0, zIndex: 4 } }, stage);
    const ctr = C.h('div', { class: 'ctr', style: { position: 'absolute', left: CX - CR + 'px', top: CY - CR + 'px', width: CR * 2 + 'px', height: CR * 2 + 'px', borderRadius: '50%', flexDirection: 'column', justifyContent: 'center', gap: '6px', background: '#fff', border: `6px solid ${col}`, boxShadow: `0 18px 40px ${lxTint(col, 0.35)}`, boxSizing: 'border-box', zIndex: 5, opacity: 0 } }, stage);
    const c0 = p.center || {}; const ci = C.h('div', { class: 'ctr', style: { justifyContent: 'center', fontSize: '62px' } }, ctr);
    if (c0.brand) C.chip(c0.brand, 80, ci); else ci.textContent = c0.icon || '⚡';
    if (c0.label) C.h('div', { style: { fontSize: (c0.labelSize || 24) + 'px', fontWeight: 900, color: LX.dark, textAlign: 'center', lineHeight: 1.05, padding: '0 12px' } }, ctr, c0.label);
    const cAt = 0.3; ctx.cue('impact', cAt + 0.1, 0.45); ctx.cue('shine', cAt + 0.3, 0.3);
    const last = NS.length ? NS[NS.length - 1].at : cAt; F.cues(last + 1.0, last + 1.5);
    return (t) => {
      T.enter(F.card, t); F.blob(t);
      ctr.style.opacity = C.k(t, cAt, 0.1); ctr.style.transform = `scale(${spring(t, cAt, 0.7)})`;
      const ph = ((t - cAt) * 0.8) % 1; ring.style.opacity = t > cAt + 0.4 ? 0.7 * (1 - ph) : 0; ring.style.transform = `scale(${1 + ph * 0.45})`;
      NS.forEach((n) => {
        const kl = C.k(t, n.at, 0.45, 'out'); n.line.setAttribute('opacity', kl > 0 ? 1 : 0);
        n.line.setAttribute('x2', CX + (n.bx - CX) * kl); n.line.setAttribute('y2', CY + (n.by - CY) * kl); n.line.setAttribute('stroke-dashoffset', -t * 50);
        const kb = spring(t, n.at + 0.25, 0.7); n.box.style.opacity = C.k(t, n.at + 0.25, 0.1); n.box.style.transform = `scale(${0.7 + 0.3 * kb})`;
        n.fact.style.opacity = C.k(t, n.at + 0.6, 0.15); n.fact.style.transform = `translateY(${(1 - spring(t, n.at + 0.6, 0.5)) * 14}px)`;
      });
      F.fin(t);
    };
  };

  // -------------------------------------------------------------- trFlag ---
  // Country-crisis hook: a big waving flag with a moving light sheen, a
  // burst of sparkles, BREAKING tag, title, red count-up and a stamp.
  S.trFlag = (st, p, ctx) => {
    const card = T.card(st, { pad: 40, ...p.card });
    const FH = p.flagH || 500, N = p.strips || 36;
    // Stage with a flag pole; the cloth is cut into vertical strips that ride
    // a travelling sine wave (amplitude grows away from the pole) with light
    // and shadow bands. Everything stays inside the stage (overflow hidden,
    // cloth inset by more than the wave amplitude), so nothing is clipped.
    const stage = C.h('div', { style: { position: 'relative', height: FH + 'px', borderRadius: '30px', overflow: 'hidden', background: 'linear-gradient(180deg,#eaf2fb,#f7f9fc)' } }, card);
    const pole = C.h('div', { style: { position: 'absolute', left: '34px', top: '18px', bottom: '18px', width: '16px', borderRadius: '8px', background: 'linear-gradient(90deg,#9aa0a8,#e6e8eb,#7d838b)' } }, stage);
    C.h('div', { style: { position: 'absolute', left: '28px', top: '8px', width: '28px', height: '28px', borderRadius: '50%', background: 'radial-gradient(circle at 35% 35%,#fff3b0,#d4a017)' } }, stage);
    const AMP = p.amp ?? 16, X0 = 50, padT = p.padTop ?? 30, H = FH - padT - AMP * 2 - 30, W = Math.round(H * (p.ratio || 1.5)), Y0 = AMP + padT;
    const cloth = C.h('div', { style: { position: 'absolute', left: X0 + 'px', top: Y0 + 'px', width: W + 'px', height: H + 'px' } }, stage);
    const sw = W / N;
    const strips = [...Array(N)].map((_, i) => {
      const d = C.h('div', { style: { position: 'absolute', left: i * sw + 'px', top: 0, width: sw + 1 + 'px', height: H + 'px', backgroundImage: `url("${p.flag}")`, backgroundSize: `${W}px ${H}px`, backgroundPosition: `${-i * sw}px 0` } }, cloth);
      const sh = C.h('div', { style: { position: 'absolute', inset: 0 } }, d);
      return { d, sh, i };
    });
    const tag = C.h('div', { style: { position: 'absolute', right: '22px', top: '22px', display: 'inline-flex', alignItems: 'center', gap: '10px', padding: '10px 20px', borderRadius: '14px', background: '#fff', color: p.accent || RD, fontSize: '30px', fontWeight: 900, letterSpacing: '1px', boxShadow: '0 6px 16px rgba(0,0,0,.2)', zIndex: 3 } }, stage);
    const dot = C.h('span', { style: { width: '14px', height: '14px', borderRadius: '50%', background: p.accent || RD } }, tag);
    tag.insertAdjacentHTML('beforeend', `<span>${p.tag || 'BREAKING'}</span>`);
    const sp = C.h('div', { style: { position: 'absolute', inset: 0, overflow: 'hidden', zIndex: 2, pointerEvents: 'none' } }, stage);
    const sparks = [...Array(p.sparks ?? 18)].map((_, i) => ({ el: C.h('div', { style: { position: 'absolute', left: '55%', top: '50%', fontSize: 26 + C.rand(i + 5) * 34 + 'px', color: i % 3 ? '#ffd84d' : '#fff', textShadow: '0 0 16px rgba(255,216,77,.95)', opacity: 0 } }, sp, i % 2 ? '✦' : '✧'), a: (i / (p.sparks ?? 18)) * Math.PI * 2 + C.rand(i) * 0.4, d: 160 + C.rand(i * 3) * 230, ph: C.rand(i * 7) }));
    const ttl = C.h('div', { style: { fontSize: (p.titleSize || 66) + 'px', fontWeight: 900, color: INK, letterSpacing: '-2px', lineHeight: 1.05, marginTop: '26px', textAlign: p.center ? 'center' : 'left' } }, card, T.rich(p.title || '', p.accent || RD));
    const num = C.h('div', { style: { fontSize: (p.size || 150) + 'px', fontWeight: 900, color: p.accent || RD, lineHeight: 1.05, letterSpacing: '-4px', whiteSpace: 'nowrap', transformOrigin: p.center ? '50% 50%' : '0 50%', textAlign: p.center ? 'center' : 'left' } }, card, '');
    const sub = C.h('div', { style: { fontSize: '34px', fontWeight: 800, color: '#4b5058', marginTop: '6px', marginBottom: '130px', textAlign: p.center ? 'center' : 'left' } }, card, T.rich(p.sub || '', p.accent || RD));
    sub.dataset.own = 1;
    const stamp = stampEl(card, p.stamp || 'SKANDAL', p.accent || RD, 0, 0, p.stampSize || 84);
    stamp.style.left = '50%'; stamp.style.top = '91%'; stamp.style.borderWidth = '7px';
    const burstAt = p.burstAt ?? 0.45, at = p.at ?? 1.3, dur = p.countDur ?? 1.2, stampAt = p.stampAt ?? at + dur + 0.25;
    ctx.cue('whoosh', 0, 0.85); ctx.cue('shine', burstAt, 0.6); ctx.cue('impact', burstAt + 0.05, 0.35); ctx.cue('alert', burstAt + 0.4, 0.35);
    ctx.cue('whoosh', at - 0.15, 0.4);
    for (let i = 0; i < 6; i++) ctx.cue('tick', at + dur * Math.pow(i / 6, 1.5), 0.42);
    ctx.cue('pop', at + dur, 0.6); ctx.cue('stamp', stampAt, 0.95); if (!p.good) ctx.cue('downer', stampAt + 0.1, 0.35); else ctx.cue('success', stampAt + 0.1, 0.45);
    return (t) => {
      T.enter(card, t);
      const raise = C.k(t, 0.05, 0.7, 'expo');
      cloth.style.transform = `translateY(${(1 - raise) * FH}px)`;
      strips.forEach((o) => {
        const u = o.i / (N - 1), amp = AMP * (0.15 + 0.85 * u);
        const ph = u * 6.2 - t * 5.2;
        const y = Math.sin(ph) * amp, slope = Math.cos(ph);
        o.d.style.transform = `translateY(${y}px)`;
        o.sh.style.background = slope > 0 ? `rgba(255,255,255,${0.16 * slope * (0.3 + 0.7 * u)})` : `rgba(0,0,0,${0.2 * -slope * (0.3 + 0.7 * u)})`;
      });
      const ph = (t * 1.6) % 1; dot.style.boxShadow = `0 0 0 ${ph * 12}px rgba(229,57,47,${0.5 * (1 - ph)})`;
      tag.style.transform = `scale(${Math.max(0, C.k(t, 0.4, 0.35, 'back'))})`;
      sparks.forEach((o) => {
        const kb = C.k(t, burstAt, 0.9, 'out'), tw = 0.5 + 0.5 * Math.sin(t * 6 + o.ph * 10);
        o.el.style.opacity = t < burstAt ? 0 : (1 - C.k(t, burstAt + 0.6, 0.6)) * 0.95 + 0.4 * tw * C.k(t, burstAt + 0.9, 0.3);
        const dx = Math.cos(o.a) * o.d * kb, dy = Math.sin(o.a) * o.d * 0.45 * kb + Math.sin(t * 1.5 + o.ph * 6) * 8;
        o.el.style.transform = `translate(-50%, -50%) translate(${dx}px, ${dy}px) scale(${(0.4 + kb * 0.8) * (0.7 + 0.5 * tw)}) rotate(${t * 90 + o.ph * 360}deg)`;
      });
      const kT = C.k(t, 0.8, 0.45, 'expo'); ttl.style.opacity = C.k(t, 0.8, 0.15); ttl.style.transform = `translateY(${(1 - kT) * 24}px)`;
      const k = C.k(t, at, dur, 'out');
      num.style.opacity = C.k(t, at - 0.05, 0.1);
      num.textContent = countable(p.value) ? C.count(p.value, k) : p.value;
      num.style.transform = `scale(${1 + 0.07 * Math.sin(Math.PI * C.k(t, at + dur - 0.05, 0.35))})`;
      sub.style.opacity = C.k(t, at + dur, 0.3);
      const kS = C.k(t, stampAt, 0.35, 'back');
      stamp.style.opacity = C.k(t, stampAt, 0.1);
      stamp.style.transform = `translate(-50%, -50%) scale(${Math.max(0, kS) * (1 + 0.8 * (1 - Math.min(1, kS))) * (1 + Math.sin(t * 3) * 0.012)}) rotate(-7deg)`;
      const shake = t > stampAt && t < stampAt + 0.3 ? Math.sin(t * 80) * 9 * (stampAt + 0.3 - t) / 0.3 : 0;
      card.style.translate = `${shake}px 0`;
    };
  };
})();
