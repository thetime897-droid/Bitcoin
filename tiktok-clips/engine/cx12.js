// "cx" scenes, part 12: teaser for the most important tip (clean standard).
(function () {
  const C = window.Clip, S = C.scenes, k = C.k, R = C.rand;
  const { X, spr, hit, g, rect, circ, path, line, text, at, op, grad, frame, coin } = window.CX, { SH_ } = window.CX3, { tag, grid, col3 } = window.CXC;
  const RJ = { 'stroke-linejoin': 'round', 'stroke-linecap': 'round' };

  // ------------------------------------------------------------ cxPlug ---
  // Four tips are ticked off, the camera moves to a glass tank full of money.
  // Tip number 1 is its plug: without it the money pours out.
  S.cxPlug = (st, p, ctx) => {
    const F = frame(st, p, ctx, { SH: 880, tone: p.tone || 'gold' }), { w, W } = F, B = 790, a = p.at ?? 2.4, z0 = 0.95, TW = 360, TH = 520, r = 33, s0 = 0.5;
    grid(w, 24, W - 24, [230, 370, 510, 650, B]);
    const CL = ['#2f6fd0', '#7c5cff', '#00a3a3', '#00a85a'], K = CL.map((c, i) => { const e = g(w), o = col3(e, 36 + i * 146, B, 104, c, 18), h = 110 + i * 62, n = text(e, 88 + i * 146, B - h + 84, String(5 - i), 76, '#fff'), d = g(e), q = 0.12 + i * 0.16; circ(d, 0, 0, 38, X.green, { ...SH_, stroke: '#fff', 'stroke-width': 7 }); path(d, 'M-16 1L-4 14L18 -12', 'none', { stroke: '#fff', 'stroke-width': 9, ...RJ }); ctx.cue('pop', q, 0.7); return { e, o, h, n, d, q, x: 95 + i * 146 }; });
    // tank, origin = centre of its base
    const T = g(w), sh = path(T, 'M-230 6Q0 -18 230 6Q200 40 0 40Q-200 40 -230 6Z', '#1d2430', { opacity: 0.13 });
    rect(T, -TW / 2, -TH, TW, TH, 34, '#eaf3fb'); rect(T, -TW / 2, -TH, 70, TH, 34, '#d3e4f3', { opacity: 0.8 });
    const lost = rect(T, -TW / 2 + 8, -TH + 50, TW - 16, 10, 0, X.red, { opacity: 0.13 }), COLS = 6, N = 66, cg = g(T), list = [];
    for (let i = 0; i < N; i++) { const row = Math.floor(i / COLS), c = i % COLS; list.push({ e: coin(F, cg, r, '€'), x: -TW / 2 + 38 + c * 56 + (row % 2 ? 6 : -4) + (R(i) - 0.5) * 6, row, col: c, j: (R(i + 9) - 0.5) * 9, rot: R(i + 3) * 50 - 25 }); }
    // the nearest coins to the outlet leave first
    const OUT = 36, RH = 41, ord = [...list].sort((m, n) => (m.row * 40 + (m.x + 180) * 0.16) - (n.row * 40 + (n.x + 180) * 0.16)); ord.forEach((c, i) => { c.i = i; c.go = i < OUT ? a + 0.08 + i * (p.flow ?? 1.55) / OUT : 99; const b = [7, 6, 6, 5, 4, 3, 2, 2, 1]; let q = i, l = 0; while (l < b.length - 1 && q >= b[l]) { q -= b[l]; l++; } c.px = -352 + (q - (b[l] - 1) / 2) * 44 + (R(i + 20) - 0.5) * 8; c.py = -30 - l * 31; });
    // glass in front, lid and outlet pipe
    rect(T, -TW / 2, -TH, TW, TH, 34, 'none', { stroke: '#9fb6cb', 'stroke-width': 9 }); rect(T, -TW / 2 + 26, -TH + 46, 22, TH - 110, 11, '#fff', { opacity: 0.6 }); rect(T, TW / 2 - 40, -TH + 70, 11, TH - 190, 6, '#fff', { opacity: 0.45 }); rect(T, -TW / 2 - 16, -TH - 30, TW + 32, 54, 20, '#2a3342', SH_); rect(T, -TW / 2 - 16, -TH - 30, TW + 32, 17, 9, '#4b586b');
    const py = -128; rect(T, -TW / 2 - 52, py - 58, 62, 116, 12, '#5b6472', SH_); rect(T, -TW / 2 - 52, py - 58, 62, 30, 12, '#8b95a5'); const hole = rect(T, -TW / 2 - 60, py - 46, 18, 92, 8, '#1d2430');
    const lb = g(T); rect(lb, -112, -38, 224, 76, 20, '#fff', { ...SH_, stroke: '#dfe6ee', 'stroke-width': 3 }); text(lb, 0, 15, 'DEIN GELD', 40, X.dark); const fl = g(T); list.slice().sort((m, n) => m.i - n.i).forEach((c) => { if (c.i < OUT) c.f = coin(F, fl, r, '€'); });
    // the plug: a big golden number one
    const P = g(F.top), glow = circ(P, 0, 0, 96, X.gold, { opacity: 0.22 }); circ(P, 0, 0, 76, '#d97f00', SH_); circ(P, 0, 0, 76, X.gold, { stroke: '#fff', 'stroke-width': 9 }); circ(P, 0, 0, 57, 'none', { stroke: '#fff', 'stroke-width': 3, opacity: 0.7 }); text(P, 0, 33, '1', 94, '#fff');
    const done = tag(F.top, '4 TIPPS ERLEDIGT', 'green', 50), key = tag(F.top, 'TIPP NR. 1', 'gold', 62), miss = tag(F.top, 'FEHLT ER: GELD WEG!', 'red', 48);
    ctx.cue('whoosh', z0 - 0.05, 0.9); ctx.cue('impact', z0 + 0.5, 0.8); ctx.cue('riser', a - 0.9, 0.7); ctx.cue('pop', a, 1); ctx.cue('crack', a, 0.8); ctx.cue('coins', a + 0.25, 1); ctx.cue('coins', a + 0.9, 0.9); ctx.cue('error', a + 0.55, 0.7); ctx.cue('impact', a + 0.55, 0.8);
    return (t) => {
      const u = k(t, z0, 0.6, 'inOut'), s = s0 + (1 - s0) * u, tx = 792 + (640 - 792) * u, br = t > a ? 4 * Math.exp(-(t - a) * 2) * Math.sin((t - a) * 45) : 2.5 * k(t, a - 0.7, 0.6) * Math.sin(t * 55);
      K.forEach((q, i) => { const v = Math.max(0, k(t, 0.02 + i * 0.05, 0.35, 'out')); q.o.set(q.h * v); op(q.n, k(v, 0.9, 0.1)); at(q.d, q.x, B - q.h - 62, Math.min(1.08, spr(t, q.q))); op(q.d, t > q.q ? 1 : 0); at(q.e, -60 * u, 0); op(q.e, 1 - k(t, z0, 0.3)); });
      at(T, tx + br, B, s); let low = 0;
      const gone = ord.slice(0, OUT).map((c) => { const v = Math.max(0, Math.min(1, (t - c.go + 0.2) / 0.26)); return { c, v: v * v * (3 - 2 * v) }; });
      ord.forEach((c) => { const q = t - c.go; if (q < 0) { const near = Math.max(0, 1 - (c.go - t) / 0.28), sink = gone.reduce((m, n) => m + (n.c.col === c.col && n.c.row < c.row ? n.v : 0), 0), y0 = -35 - (c.row - sink) * RH + c.j, y = y0 + (py - y0) * near * near, x = c.x + (-TW / 2 - 10 - c.x) * near * near; at(c.e, x, y, 1, c.rot + sink * 16 * (c.i % 2 ? 1 : -1)); op(c.e, 1); if (c.f) op(c.f, 0); if (-y > low) low = -y; return; } op(c.e, 0); const d = 0.42, v = Math.min(1, q / d), x0 = -TW / 2 - 46, bo = q > d ? 9 * Math.exp(-(q - d) * 9) * Math.abs(Math.sin((q - d) * 22)) : 0; at(c.f, x0 + (c.px - x0) * v, py + (c.py - py) * v * v - bo, 1, 480 * v * (c.i % 2 ? 1 : -1)); op(c.f, 1); });
      lost.setAttribute('height', Math.max(0, TH - 58 - low - r)); op(lost, t > a ? 0.16 : 0); op(hole, t > a ? 1 : 0);
      at(lb, 0, -300, 1, 0);
      const pl = k(t, a, 0.5, 'out'), x1 = tx + br + (-TW / 2 - 64) * s, y1 = B + py * s, pu = 1 + 0.045 * Math.sin(t * 9) * u; at(P, x1 + (150 - x1) * pl, y1 + (165 - y1) * pl - 130 * Math.sin(Math.PI * pl), (0.62 + 0.38 * u) * pu * (1 + 0.12 * hit(t, z0 + 0.5, 0.35, 1)), -360 * pl); glow.setAttribute('r', 92 + 12 * Math.sin(t * 7)); op(glow, 0.22 * u);
      at(done, 330, 130, Math.min(1.03, spr(t, 0.15))); op(done, t > 0.15 ? 1 - k(t, z0, 0.25) : 0);
      at(key, 540, 112, Math.min(1.04, spr(t, z0 + 0.45)) * (1 + 0.015 * Math.sin(t * 6))); op(key, t > z0 + 0.45 ? 1 - k(t, a + 0.35, 0.15) : 0);
      at(miss, 580, 112, Math.min(1.05, spr(t, a + 0.5)) * (1 + 0.02 * Math.sin(t * 8)), -2); op(miss, t > a + 0.5 ? 1 : 0);
      F.extra = hit(t, z0 + 0.5, 0.3, 6) + hit(t, a, 0.4, 9); F.fin(t);
    };
  };
})();
