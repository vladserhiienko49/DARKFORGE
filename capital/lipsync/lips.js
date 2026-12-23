// Нові губи поверх наявних рігів: кольори, контур і золотий зуб ті самі, інше в сценах не міняється.
// visAt — нова доріжка (track.js); старий visAt лишається в window.OLDVIS для рухів голови.
(() => {
  window.OLDVIS = visAt;
  visAt = function (t) {
    const x = (t + .016) * 100, i = Math.floor(x), a = LIPTRACK[i], b = LIPTRACK[i + 1];   // середина кадру + ледь помітне випередження
    const p = a || b; if (!p) return null;
    const q = b || a, k = x - i, n = k < .5 ? p : q;
    return { o: lerp(p[0], q[0], k), w: lerp(p[1], q[1], k), r: lerp(p[2], q[2], k), m: n[3], f: n[4], l: n[5], teeth: n[6] };
  };
  // кольори літералами: part03/rig3.js перебудовує lips з її тексту (помада Мадонни)
  lips = function (cx, cy, vis, sc = 1) {
    const o = clamp(vis.o), r = clamp(vis.r || 0), W = 72 * (vis.w || 1) * (1 - r * .42) * sc;
    if (vis.f && !vis.m) {   // Ф, В: верхні зуби торкаються нижньої губи
      const tw = W * .66, y = cy - 4 * sc;
      path(`M${cx - W},${y} Q${cx},${y - 14 * sc} ${cx + W},${y} Q${cx},${cy + 34 * sc} ${cx - W},${y}Z`, '#4a1014', 0);
      rect(cx - tw, y - 8 * sc, tw * 2, 20 * sc, '#fff6e0', 4, 6);
      for (const k of [-.45, -.1, .25, .6]) line(`M${cx + k * tw},${y - 7 * sc} v${17 * sc}`, 2.5, '#b9a588');
      path(`M${cx - W},${y} Q${cx - W * .5},${y - 17 * sc} ${cx},${y - 9 * sc} Q${cx + W * .5},${y - 17 * sc} ${cx + W},${y} Q${cx},${y - 7 * sc} ${cx - W},${y}Z`, '#b55a52', 5);
      path(`M${cx - W},${y} Q${cx},${cy + 15 * sc} ${cx + W},${y} Q${cx},${cy + 36 * sc} ${cx - W},${y}Z`, '#b55a52', 5);
      return;
    }
    if (vis.m || o < .05) {   // зімкнені губи; на М, Б, П — щільно стиснені
      const w = W * (vis.m ? .9 : 1), up = vis.m ? 19 : 15, down = vis.m ? 26 : 22;
      path(`M${cx - w},${cy} Q${cx - w * .45},${cy - up * sc} ${cx},${cy - 6 * sc} Q${cx + w * .45},${cy - up * sc} ${cx + w},${cy} Q${cx},${cy + down * sc} ${cx - w},${cy}Z`, '#b55a52', 6);
      line(`M${cx - w},${cy} Q${cx},${cy + (vis.m ? 3 : 7)} ${cx + w},${cy}`, vis.m ? 7 : 6);
      if (vis.m) line(`M${cx - w - 9 * sc},${cy - 7 * sc} q${6 * sc},${8 * sc} 0,${15 * sc} M${cx + w + 9 * sc},${cy - 7 * sc} q${-6 * sc},${8 * sc} 0,${15 * sc}`, 3.5);
      return;
    }
    const H = o * 82 * sc, ht = lerp(8 + H * .2, 14 + H * .5, r), hb = lerp(11 + H * .9, 14 + H * .66, r), kk = lerp(.16, .62, r), yc = cy + r * 4;
    const d = `M${cx - W},${yc} C${cx - W},${yc - ht * kk} ${cx - W * .55},${yc - ht} ${cx},${yc - ht * lerp(.72, 1, r)} C${cx + W * .55},${yc - ht} ${cx + W},${yc - ht * kk} ${cx + W},${yc} C${cx + W},${yc + hb * kk} ${cx + W * .55},${yc + hb} ${cx},${yc + hb} C${cx - W * .55},${yc + hb} ${cx - W},${yc + hb * kk} ${cx - W},${yc}Z`;
    path(d, '#4a1014', 0);
    ctx.save(); ctx.clip(new Path2D(d));
    if (hb > 24) { ell(cx, yc + hb, W * .72, hb * .42, '#c4474a', 0); line(`M${cx},${yc + hb * .72} v${hb * .3}`, 4, '#8e2a30'); }
    const teeth = r > .55 && vis.teeth !== 2 ? 0 : (vis.teeth ?? 1);
    if (teeth) {
      const th = teeth > 1 ? Math.min(24 * sc, ht + hb * .2) : Math.min(24 * sc, ht + 9);
      rect(cx - W, yc - ht - 6, W * 2, 6 + th, '#fff6e0', 4); for (const x of [-.45, -.15, .17, .5]) line(`M${cx + x * W},${yc - ht - 6} v${Math.min(30, th + 6)}`, 2.5, '#b9a588');
      if (sc > .7) rect(cx + W * .2, yc - ht * .7 - 4, W * .27, Math.min(22, ht + 6), GOLD, 3);
    }
    if (teeth > 1) { const bh = Math.min(17 * sc, hb * .46); rect(cx - W, yc + hb - bh, W * 2, bh + 8, '#fff6e0', 4); for (const x of [-.3, 0, .32]) line(`M${cx + x * W},${yc + hb - bh} v${bh}`, 2.5, '#b9a588'); }
    if (vis.l) {   // Л — язик піднятий до зубів; Т, Д, Н — лише краєчок кінчика
      const big = vis.l >= 1, ty = yc - ht + Math.min(24 * sc, ht + 9) - 3;
      if (big) { path(`M${cx - W * .4},${yc + hb} C${cx - W * .32},${ty + 14} ${cx - W * .18},${ty} ${cx},${ty} C${cx + W * .18},${ty} ${cx + W * .32},${ty + 14} ${cx + W * .4},${yc + hb}Z`, '#c4474a', 4); line(`M${cx},${ty + 10 * sc} v${12 * sc}`, 3, '#8e2a30'); }
      else path(`M${cx - W * .24},${ty + 7 * sc} Q${cx},${ty - 4 * sc} ${cx + W * .24},${ty + 7 * sc} Q${cx},${ty + 14 * sc} ${cx - W * .24},${ty + 7 * sc}Z`, '#c4474a', 3);
    }
    ctx.restore();
    ctx.lineJoin = 'round'; const p = new Path2D(d); ctx.strokeStyle = INK; ctx.lineWidth = (20 + 7 * r) * sc; ctx.stroke(p); ctx.strokeStyle = '#b55a52'; ctx.lineWidth = (11 + 7 * r) * sc; ctx.stroke(p);
  };
})();
