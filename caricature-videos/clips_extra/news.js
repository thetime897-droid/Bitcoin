// News-Animationen für die Panda-Desk-Shorts (Nutzer: Clips auffälliger, Zeitungsartikel, trotzdem professionell).
// Eigene Typen im TR-Look: trNewspaper (Zeitung dreht sich rein, Schlagzeile wird markiert, EILT-Stempel) und
// trHouses (Reihe kleiner Häuser, Lichter gehen nacheinander aus, ✕-Plaketten, Stempel).
// Keine echten Zeitungsmarken: Kopf ist frei wählbar (Standard „PANDA NEWS“).
(function () {
  const C = window.Clip, S = C.scenes, T = C.tr;
  const RD = '#e5392f', INK = '#111317', GL = '#18a565';

  const stamp = (parent, text, col, size) => {
    const el = C.h('div', { style: { position: 'absolute', padding: '8px 24px', border: `7px solid ${col}`, borderRadius: '14px', color: col,
      fontSize: size + 'px', fontWeight: 900, letterSpacing: '4px', background: 'rgba(255,255,255,.88)', opacity: 0, whiteSpace: 'nowrap',
      boxShadow: '0 6px 18px rgba(0,0,0,.12)' } }, parent, text);
    el.dataset.own = 1;
    return el;
  };
  const slam = (el, t, at, rot = -8) => {
    const k = C.k(t, at, 0.35, 'back');
    el.style.opacity = C.k(t, at, 0.08);
    el.style.transform = `scale(${t < at ? 0 : Math.max(0, k) * (1 + 0.9 * (1 - Math.min(1, k)))}) rotate(${rot}deg)`;
  };

  // ------------------------------------------------------------ trNewspaper ---
  // Klassischer Zeitungs-Wirbel: die Seite dreht sich aus der Tiefe ins Bild, bremst mit Überschwingen,
  // dann wird das Schlüsselwort der Schlagzeile gelb markiert, Unterzeile + Foto + Spalten bauen sich auf,
  // zum Schluss knallt der Stempel drauf (kurzes Wackeln).
  S.trNewspaper = (st, p, ctx) => {
    const W = p.w || 940, H = p.h || 860;
    const wrap = C.h('div', { style: { position: 'absolute', left: (1080 - W) / 2 + 'px', top: (p.y ?? 120) + 'px', width: W + 'px', height: H + 'px', perspective: '1600px' } }, st);
    const paper = C.h('div', { style: { position: 'absolute', inset: 0, borderRadius: '10px', background: 'linear-gradient(160deg,#fbf8f1,#f1ebdd)',
      boxShadow: '0 30px 60px rgba(0,0,0,.28), 0 4px 10px rgba(0,0,0,.12)', padding: '34px 40px', boxSizing: 'border-box', overflow: 'hidden',
      fontFamily: 'Georgia, "DejaVu Serif", "Times New Roman", serif', color: INK } }, wrap);
    // leichte Papierfaser
    C.h('div', { style: { position: 'absolute', inset: 0, opacity: 0.35, pointerEvents: 'none',
      backgroundImage: 'repeating-linear-gradient(0deg, rgba(120,100,60,.05) 0 1px, transparent 1px 4px)' } }, paper);
    const top = C.h('div', { style: { display: 'flex', justifyContent: 'space-between', fontSize: '22px', fontWeight: 700, letterSpacing: '2px', color: '#5a5f66',
      fontFamily: 'Inter, Arial, sans-serif' } }, paper);
    C.h('span', {}, top, p.edition || 'AUSGABE DEUTSCHLAND'); C.h('span', {}, top, p.date || '');
    C.h('div', { style: { textAlign: 'center', fontSize: (p.mastSize || 92) + 'px', fontWeight: 900, letterSpacing: '1px', lineHeight: 1.05, margin: '6px 0 4px',
      fontFamily: '"Old English Text MT", "UnifrakturMaguntia", Georgia, "DejaVu Serif", serif' } }, paper, p.masthead || 'Panda News');
    C.h('div', { style: { height: '0', borderTop: `4px solid ${INK}`, borderBottom: `1.5px solid ${INK}`, paddingTop: '4px', margin: '4px 0 18px' } }, paper);
    const tag = C.h('div', { style: { display: 'inline-block', padding: '6px 16px', background: RD, color: '#fff', fontSize: '24px', fontWeight: 900,
      letterSpacing: '3px', fontFamily: 'Inter, Arial, sans-serif', borderRadius: '6px', marginBottom: '12px' } }, paper, p.tag || 'EILMELDUNG');
    const hl = C.h('div', { style: { fontSize: (p.size || 76) + 'px', fontWeight: 900, lineHeight: 1.04, letterSpacing: '-1px' } }, paper);
    // Schlüsselwort (*…*) bekommt einen Marker, der sich darunter aufzieht
    hl.innerHTML = String(p.headline || '').replace(/\*([^*]+)\*/g,
      `<span style="position:relative;white-space:nowrap"><span class="mk" style="position:absolute;left:-6px;right:-6px;bottom:6px;height:42%;background:#ffd84d;border-radius:4px;transform-origin:0 50%;transform:scaleX(0)"></span><span style="position:relative;color:${RD}">$1</span></span>`);
    const marks = [...hl.querySelectorAll('.mk')];
    const sub = C.h('div', { style: { fontSize: '30px', fontStyle: 'italic', color: '#3d4148', margin: '14px 0 18px', lineHeight: 1.25 } }, paper, p.sub || '');
    const body = C.h('div', { style: { display: 'flex', gap: '26px', alignItems: 'flex-start' } }, paper);
    const photo = C.h('div', { style: { flex: '0 0 46%', height: (p.photoH || 270) + 'px', borderRadius: '6px', overflow: 'hidden', position: 'relative',
      background: 'linear-gradient(180deg,#dfe8f1,#c9d6e3)', border: '2px solid #2b2f36' } }, body);
    photo.innerHTML = p.photoSvg || HOUSE_PHOTO;
    if (p.caption) C.h('div', { style: { position: 'absolute', left: 0, right: 0, bottom: 0, padding: '6px 10px', background: 'rgba(17,19,23,.78)', color: '#fff',
      fontSize: '18px', fontFamily: 'Inter, Arial, sans-serif', fontWeight: 700 } }, photo, p.caption);
    const cols = C.h('div', { style: { flex: 1 } }, body);
    const lines = [];
    for (let i = 0; i < (p.lines || 9); i++) {
      const w = i % 4 === 3 ? 62 : 92 + C.rand(i * 7) * 8;
      lines.push(C.h('div', { style: { height: '13px', width: w + '%', background: '#9aa0a8', opacity: 0.55, borderRadius: '3px', margin: '0 0 15px', transformOrigin: '0 50%' } }, cols));
    }
    const stp = stamp(paper, p.stamp || 'EILT', RD, p.stampSize || 64);
    stp.style.right = '46px'; stp.style.top = (p.stampTop ?? 150) + 'px';

    const spin = p.spinDur ?? 0.95, hlAt = p.hlAt ?? 1.1, stampAt = p.stampAt ?? 2.0;
    ctx.cue('whoosh', 0, 0.9); ctx.cue('whoosh', 0.35, 0.5); ctx.cue('pop', spin - 0.05, 0.7);
    ctx.cue('marker', hlAt, 0.6); ctx.cue('stamp', stampAt, 0.95);
    return (t) => {
      const k = C.k(t, 0, spin, 'out');
      const kb = C.k(t, spin * 0.7, 0.45, 'back');
      const rot = (1 - k) * 540 + (t > spin * 0.7 ? (1 - Math.min(1, kb)) * -6 : 0);
      const sc = 0.08 + 0.92 * Math.min(1, k) + (t > spin * 0.7 ? 0.04 * Math.sin(Math.PI * Math.min(1, C.k(t, spin * 0.7, 0.45))) : 0);
      wrap.style.opacity = C.k(t, 0, 0.12);
      paper.style.transform = `rotateZ(${rot}deg) rotateX(${(1 - k) * 25}deg) scale(${sc})`;
      paper.style.filter = `blur(${(1 - Math.min(1, k)) * 6}px)`;
      marks.forEach((m) => (m.style.transform = `scaleX(${C.k(t, hlAt, 0.45, 'out')})`));
      tag.style.transform = `scale(${t < spin * 0.6 ? 0.8 : 1 + 0.06 * Math.sin(Math.max(0, t - spin) * 6) * Math.exp(-Math.max(0, t - spin) * 2)})`;
      sub.style.opacity = C.k(t, hlAt + 0.15, 0.35);
      photo.style.opacity = C.k(t, hlAt + 0.25, 0.35);
      photo.style.transform = `scale(${0.94 + 0.06 * C.k(t, hlAt + 0.25, 0.5, 'back')})`;
      lines.forEach((l, i) => (l.style.transform = `scaleX(${C.k(t, hlAt + 0.3 + i * 0.05, 0.3, 'out')})`));
      slam(stp, t, stampAt, -9);
      const sh = t > stampAt && t < stampAt + 0.28 ? Math.sin(t * 85) * 7 : 0;
      wrap.style.translate = `${sh}px 0`;
    };
  };

  // Foto-Platzhalter als Illustration: Haus mit Herz, warmes Fensterlicht, Bäume, Abendhimmel
  const HOUSE_PHOTO = `<svg viewBox="0 0 400 270" width="100%" height="100%" preserveAspectRatio="xMidYMid slice">
    <defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2d3a5c"/><stop offset="1" stop-color="#e9a27a"/></linearGradient></defs>
    <rect width="400" height="270" fill="url(#sky)"/><rect y="210" width="400" height="60" fill="#3d4a3a"/>
    <circle cx="60" cy="190" r="34" fill="#25331f"/><circle cx="345" cy="185" r="40" fill="#25331f"/>
    <polygon points="120,120 200,60 280,120" fill="#2b2f36"/><rect x="132" y="118" width="136" height="100" fill="#f4efe6" stroke="#2b2f36" stroke-width="5"/>
    <rect x="150" y="138" width="34" height="30" fill="#ffcf3a" stroke="#2b2f36" stroke-width="4"/><rect x="216" y="138" width="34" height="30" fill="#ffcf3a" stroke="#2b2f36" stroke-width="4"/>
    <rect x="186" y="172" width="28" height="46" fill="#8a5a3c" stroke="#2b2f36" stroke-width="4"/>
    <path d="M200 96 c-6-10-22-6-18 6 c3 8 18 16 18 16 s15-8 18-16 c4-12-12-16-18-6z" fill="#e5392f"/></svg>`;

  // -------------------------------------------------------------- trHouses ---
  // n Häuser (Fenster leuchten) ploppen in einer Welle auf; ab outAt gehen bei `out` Häusern nacheinander die Lichter
  // aus, ein rotes ✕ ploppt, das Haus wird grau. Pillen + Stempel wie in den TR-Karten.
  S.trHouses = (st, p, ctx) => {
    const card = T.card(st, { pad: 42, ...p.card });
    if (p.brand) T.header(card, p.brand, p.context);
    C.h('div', { style: { fontSize: (p.size || 58) + 'px', fontWeight: 900, color: INK, letterSpacing: '-1px', lineHeight: 1.08, marginBottom: '22px' } },
      card, T.rich(p.title || '', RD));
    const n = p.count || 19, cols = p.cols || 7, D = p.house || 104;
    const grid = C.h('div', { style: { display: 'grid', gridTemplateColumns: `repeat(${cols}, ${D}px)`, gap: '14px 18px', justifyContent: 'center' } }, card);
    grid.dataset.own = 1;
    const houses = [];
    for (let i = 0; i < n; i++) {
      const box = C.h('div', { style: { position: 'relative', width: D + 'px', height: D + 'px' } }, grid);
      box.innerHTML = `<svg viewBox="0 0 100 100" width="${D}" height="${D}">
        <polygon points="8,48 50,12 92,48" fill="#2b2f36"/><rect x="18" y="46" width="64" height="46" rx="3" fill="#fff" stroke="#2b2f36" stroke-width="5"/>
        <rect class="w1" x="27" y="55" width="16" height="15" fill="#ffcf3a" stroke="#2b2f36" stroke-width="3"/>
        <rect class="w2" x="57" y="55" width="16" height="15" fill="#ffcf3a" stroke="#2b2f36" stroke-width="3"/>
        <path d="M50 79 c-3-5-11-3-9 3 c1.5 4 9 8 9 8 s7.5-4 9-8 c2-6-6-8-9-3z" fill="#e5392f"/></svg>`;
      const x = C.h('div', { class: 'ctr', style: { position: 'absolute', right: '-6px', top: '-4px', width: '40px', height: '40px', borderRadius: '50%',
        background: RD, color: '#fff', fontSize: '26px', fontWeight: 900, transform: 'scale(0)', boxShadow: '0 3px 8px rgba(0,0,0,.25)' } }, box, '✕');
      houses.push({ box, x, w: [...box.querySelectorAll('.w1,.w2')], at: (p.inAt ?? 0.35) + (i % cols) * 0.05 + Math.floor(i / cols) * 0.09 });
    }
    // Reihenfolge, in der Lichter ausgehen: gestreut, nicht von links nach rechts
    const order = houses.map((_, i) => i).sort((a, b) => C.rand(a * 13 + 5) - C.rand(b * 13 + 5)).slice(0, p.out ?? 6);
    const outAt = p.outAt ?? 3.0, outStep = p.outStep ?? 0.22;
    order.forEach((i, j) => (houses[i].off = outAt + j * outStep));
    const pills = p.pills ? T.pills(card, p.pills) : [];
    let subEl;
    if (p.sub) { subEl = C.h('div', { style: { fontSize: '32px', fontWeight: 800, color: '#4b5058', marginTop: '20px' } }, card); subEl.innerHTML = T.rich(p.sub, RD); subEl.dataset.own = 1; }
    const stp = stamp(card, p.stamp || 'GESCHLOSSEN?', RD, p.stampSize || 54);
    stp.style.right = '40px'; stp.style.bottom = (p.stampBottom ?? 40) + 'px';
    const pillsAt = p.pillsAt ?? 1.5, subAt = p.subAt ?? outAt, stampAt = p.stampAt ?? outAt + order.length * outStep + 0.2;
    ctx.cue('whoosh', 0, 0.8);
    for (let i = 0; i < 4; i++) ctx.cue('tick', (p.inAt ?? 0.35) + i * 0.12, 0.4);
    T.pillSfx(ctx, pills.length, pillsAt, 0.18);
    order.forEach((_, j) => ctx.cue('error', outAt + j * outStep, 0.18));
    ctx.cue('stamp', stampAt, 0.9);
    return (t) => {
      T.enter(card, t);
      houses.forEach((h, i) => {
        const k = C.k(t, h.at, 0.35, 'back');
        const dark = h.off != null && t >= h.off;
        const kx = h.off != null ? C.k(t, h.off, 0.3, 'back') : 0;
        h.box.style.transform = `scale(${Math.max(0, k) * (dark ? 0.94 : 1 + 0.03 * Math.sin(t * 3 + i))})`;
        h.box.style.opacity = C.k(t, h.at, 0.1) * (dark ? 0.55 : 1);
        h.box.style.filter = dark ? 'grayscale(1)' : 'none';
        h.w.forEach((w) => w.setAttribute('fill', dark ? '#3a3f47' : '#ffcf3a'));
        h.x.style.transform = `scale(${Math.max(0, kx)})`;
      });
      pills.forEach((el, i) => (el.style.transform = `scale(${Math.max(0, C.k(t, pillsAt + i * 0.18, 0.32, 'back'))})`));
      if (subEl) subEl.style.opacity = C.k(t, subAt, 0.3);
      slam(stp, t, stampAt, -7);
      const sh = t > stampAt && t < stampAt + 0.28 ? Math.sin(t * 85) * 7 : 0;
      card.style.translate = `${sh}px 0`;
    };
  };
})();
