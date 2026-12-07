/* Small SVG chart kit for the Wildland Almanac pages. No libraries. Colors come from CSS custom properties
   (style="stroke:var(--s1)"), so a theme switch needs no re-render. Every chart gets a hover tooltip and a
   "Show the numbers" table. Charts re-render on resize to keep text at its real size. */
(function () {
  const NS = 'http://www.w3.org/2000/svg';
  const charts = [];
  let tt;
  function tip() {
    if (!tt) { tt = document.createElement('div'); tt.className = 'tt'; tt.hidden = true; document.body.appendChild(tt); }
    return tt;
  }
  function showTip(html, ev) {
    const t = tip(); t.innerHTML = html; t.hidden = false;
    const pad = 14, w = t.offsetWidth, h = t.offsetHeight;
    let x = ev.clientX + pad, y = ev.clientY + pad;
    if (x + w > window.innerWidth - 8) x = ev.clientX - w - pad;
    if (y + h > window.innerHeight - 8) y = ev.clientY - h - pad;
    t.style.left = Math.max(8, x) + 'px'; t.style.top = Math.max(8, y) + 'px';
  }
  function hideTip() { if (tt) tt.hidden = true; }
  function el(name, attrs, parent) {
    const e = document.createElementNS(NS, name);
    for (const k in attrs) e.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(e);
    return e;
  }
  function txt(parent, x, y, s, cls, anchor) {
    const t = el('text', { x, y, class: cls || 'ax', 'text-anchor': anchor || 'start' }, parent);
    t.textContent = s; return t;
  }
  function esc(s) { return String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c])); }
  function nice(lo, hi, n) {
    const span = hi - lo || Math.abs(hi) || 1, step0 = span / (n || 5), mag = Math.pow(10, Math.floor(Math.log10(step0)));
    const step = [1, 2, 2.5, 5, 10].map(m => m * mag).find(s => s >= step0) || 10 * mag;
    const a = Math.floor(lo / step) * step, b = Math.ceil(hi / step) * step, ticks = [];
    for (let v = a; v <= b + step / 1e6; v += step) ticks.push(+v.toFixed(10));
    return { lo: a, hi: b, ticks };
  }
  function table(host, head, rows) {
    const d = document.createElement('details'); d.className = 'datatable';
    const s = document.createElement('summary'); s.textContent = 'Show the numbers'; d.appendChild(s);
    const wrap = document.createElement('div'); wrap.className = 'tablewrap';
    let h = '<table><thead><tr>' + head.map(x => '<th>' + esc(x) + '</th>').join('') + '</tr></thead><tbody>';
    rows.forEach(r => { h += '<tr>' + r.map((x, i) => (i ? '<td class="n">' : '<td>') + esc(x) + '</td>').join('') + '</tr>'; });
    wrap.innerHTML = h + '</tbody></table>'; d.appendChild(wrap); host.appendChild(d);
  }
  function legend(host, series) {
    if (series.length < 2) return;
    const l = document.createElement('div'); l.className = 'legend';
    l.innerHTML = series.map(s => '<span><i style="background:' + s.color + '"></i>' + esc(s.name) + '</span>').join('');
    host.appendChild(l);
  }
  function mount(host, spec, draw) {
    host.classList.add('chart');
    const holder = document.createElement('div'); holder.className = 'svgholder';
    host.appendChild(holder);
    const render = () => { holder.innerHTML = ''; draw(holder, Math.max(160, holder.clientWidth || host.clientWidth || 600)); };
    // draw now, and again once the page has laid out: a chart added to an auto-fit grid before its siblings first measures
    // the whole row, and small multiples need the narrower width
    charts.push(render); render();
    let lastW = holder.clientWidth;
    requestAnimationFrame(() => { if (holder.clientWidth !== lastW) { lastW = holder.clientWidth; render(); } });
  }
  let rt; const redraw = () => { clearTimeout(rt); rt = setTimeout(() => charts.forEach(f => f()), 120); };
  window.addEventListener('resize', redraw);
  // charts that interpolate colors (tiles) read CSS variables at draw time, so redraw on a theme change
  try { window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', redraw); } catch (e) { }
  try { new MutationObserver(redraw).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme', 'class'] }); } catch (e) { }
  function cssv(name) { return getComputedStyle(document.documentElement).getPropertyValue(name).trim() || '#888888'; }
  function hex2rgb(h) { h = h.replace('#', ''); if (h.length === 3) h = h.split('').map(c => c + c).join(''); return [0, 2, 4].map(i => parseInt(h.substr(i, 2), 16)); }
  function mix(a, b, t) { const A = hex2rgb(a), B = hex2rgb(b); return 'rgb(' + A.map((v, i) => Math.round(v + (B[i] - v) * t)).join(',') + ')'; }

  /* line chart: {x:[years], series:[{name, values, color}], fmt, yLabel, prov:[y0,y1], zero:bool, yDomain:[lo,hi], h, labels:bool,
     dots:bool (mark every point: snapshot years), xticks:[years to label], xticksNarrow:[fewer, under 300 px],
     xName (the x axis in the tooltip and the data table, when x is not years),
     shade:{spans:[[y0,y1], ...], label} (shaded year spans, e.g. droughts; the label tags those years in the tooltip)}; x may be uneven */
  function line(host, sp) {
    legend(host, sp.series);
    mount(host, sp, (holder, W) => {
      const H = sp.h || 240, direct = sp.labels !== false && sp.series.length > 1 && sp.series.length <= 4;
      const m = { l: 52, r: direct ? 92 : 16, t: sp.prov ? 22 : 12, b: 28 };
      const svg = el('svg', { viewBox: `0 0 ${W} ${H}`, width: W, height: H, role: 'img', 'aria-label': sp.title || 'chart' }, holder);
      const xs = sp.x, all = sp.series.flatMap(s => s.values.filter(v => v != null)).concat((sp.refs || []).map(r => r.value));
      let lo = Math.min(...all), hi = Math.max(...all);
      if (sp.zero) { lo = Math.min(lo, 0); hi = Math.max(hi, 0); }
      if (sp.yDomain) { lo = sp.yDomain[0]; hi = sp.yDomain[1]; }
      const ny = nice(lo, hi, 4), x0 = xs[0], x1 = xs[xs.length - 1];
      const X = v => m.l + (v - x0) / (x1 - x0) * (W - m.l - m.r), Y = v => m.t + (ny.hi - v) / (ny.hi - ny.lo) * (H - m.t - m.b);
      if (sp.prov) {
        const a = X(sp.prov[0] - 0.5), b = X(Math.min(sp.prov[1] + 0.5, x1 + 0.5));
        el('rect', { x: a, y: m.t, width: Math.min(b, W - m.r + 6) - a, height: H - m.t - m.b, class: 'prov' }, svg);
        txt(svg, Math.min(b, W - m.r + 6), m.t - 7, 'provisional', 'provlab', 'end');
      }
      if (sp.shade) sp.shade.spans.forEach(s => {
        const a = X(Math.max(s[0] - 0.5, x0)), b = X(Math.min(s[1] + 0.5, x1));
        el('rect', { x: a, y: m.t, width: Math.max(1, b - a), height: H - m.t - m.b, class: 'shade' }, svg);
      });
      ny.ticks.forEach(t => { el('line', { x1: m.l, x2: W - m.r, y1: Y(t), y2: Y(t), class: t === 0 ? 'base' : 'grid' }, svg); txt(svg, m.l - 6, Y(t) + 4, sp.fmt(t, true), 'ax', 'end'); });
      const step = W < 460 ? 5 : (W < 700 ? 4 : 2);
      if (sp.xticks) (W < 300 && sp.xticksNarrow ? sp.xticksNarrow : sp.xticks).forEach(v => txt(svg, X(v), H - 8, String(v), 'ax', 'middle'));
      else xs.forEach((v, i) => { if ((v - x0) % step === 0 || i === xs.length - 1 && (v - x0) % step > step / 2) txt(svg, X(v), H - 8, String(v), 'ax', 'middle'); });
      (sp.refs || []).forEach(rf => {
        el('line', { x1: m.l, x2: W - m.r, y1: Y(rf.value), y2: Y(rf.value), class: 'refl' }, svg);
        txt(svg, m.l + 6, Y(rf.value) - 5, rf.label, 'reflab');
      });
      sp.series.forEach(s => {
        let d = '', pen = false;   // a missing year breaks the line
        s.values.forEach((v, i) => { if (v == null) { pen = false; return; } d += (pen ? 'L' : 'M') + X(xs[i]).toFixed(1) + ',' + Y(v).toFixed(1); pen = true; });
        el('path', { d, class: 'ln', style: 'stroke:' + s.color + (s.dash ? ';stroke-dasharray:5 4;stroke-width:2.5' : '') }, svg);
        if (sp.dots) s.values.forEach((v, i) => { if (v != null) el('circle', { cx: X(xs[i]), cy: Y(v), r: 3, class: 'end', style: 'fill:' + s.color }, svg); });
        let li = s.values.length - 1; while (li > 0 && s.values[li] == null) li--;
        el('circle', { cx: X(xs[li]), cy: Y(s.values[li]), r: 3.5, class: 'end', style: 'fill:' + s.color }, svg);
      });
      if (direct) {   // end labels, nudged apart
        const lastv = s => { for (let i = s.values.length - 1; i >= 0; i--) if (s.values[i] != null) return s.values[i]; return 0; };
        const ends = sp.series.map(s => ({ s, y: Y(lastv(s)) })).sort((a, b) => a.y - b.y);
        for (let i = 1; i < ends.length; i++) if (ends[i].y - ends[i - 1].y < 14) ends[i].y = ends[i - 1].y + 14;
        ends.forEach(e => txt(svg, W - m.r + 8, e.y + 4, e.s.name, 'dl'));
      }
      const cross = el('line', { y1: m.t, y2: H - m.b, class: 'cross', visibility: 'hidden' }, svg);
      const dots = sp.series.map(s => el('circle', { r: 4.5, class: 'hov', style: 'fill:' + s.color, visibility: 'hidden' }, svg));
      const hit = el('rect', { x: m.l, y: m.t, width: W - m.l - m.r, height: H - m.t - m.b, class: 'hit' }, svg);
      const move = ev => {
        const r = svg.getBoundingClientRect(), px = (ev.clientX - r.left) * W / r.width;
        let i = 0;   // the nearest point, so uneven x (snapshot years) works too
        xs.forEach((v, k) => { if (Math.abs(X(v) - px) < Math.abs(X(xs[i]) - px)) i = k; });
        cross.setAttribute('x1', X(xs[i])); cross.setAttribute('x2', X(xs[i])); cross.setAttribute('visibility', 'visible');
        sp.series.forEach((s, k) => { const v = s.values[i]; if (v == null) return; dots[k].setAttribute('cx', X(xs[i])); dots[k].setAttribute('cy', Y(v)); dots[k].setAttribute('visibility', 'visible'); });
        const pv = (sp.prov && xs[i] >= sp.prov[0] ? ' <em>provisional</em>' : '')
          + (sp.shade && sp.shade.label && sp.shade.spans.some(s => xs[i] >= s[0] && xs[i] <= s[1]) ? ' <em>' + esc(sp.shade.label) + '</em>' : '');
        showTip('<b>' + (sp.xName ? esc(sp.xName) + ' ' : '') + xs[i] + '</b>' + pv + sp.series.map(s => '<div><i style="background:' + s.color + '"></i>' + esc(s.name) + ' <span>' + sp.fmt(s.values[i]) + '</span></div>').join(''), ev);
      };
      hit.addEventListener('pointermove', move); hit.addEventListener('pointerdown', move);
      hit.addEventListener('pointerleave', () => { hideTip(); cross.setAttribute('visibility', 'hidden'); dots.forEach(d => d.setAttribute('visibility', 'hidden')); });
    });
    table(host, [sp.xName || 'Year', ...sp.series.map(s => s.name)], sp.x.map((y, i) => [y, ...sp.series.map(s => sp.fmt(s.values[i]))]));
  }

  /* horizontal bars: {items:[{label, value, note}], fmt, color, zero:bool} sorted by caller */
  function hbar(host, sp) {
    mount(host, sp, (holder, W) => {
      const rowH = 26, m = { l: Math.min(150, W * 0.34), r: 64, t: 6, b: 22 }, H = m.t + m.b + rowH * sp.items.length;
      const svg = el('svg', { viewBox: `0 0 ${W} ${H}`, width: W, height: H, role: 'img', 'aria-label': sp.title || 'bar chart' }, holder);
      // sp.min (optional): extend the axis below the data, so a long negative bar's value label clears the category labels
      const vals = sp.items.map(d => d.value), lo = Math.min(sp.min != null ? sp.min : 0, ...vals), hi = Math.max(0, ...vals), ny = nice(lo, hi, 4);
      const X = v => m.l + (v - ny.lo) / (ny.hi - ny.lo) * (W - m.l - m.r);
      ny.ticks.forEach(t => { el('line', { x1: X(t), x2: X(t), y1: m.t, y2: H - m.b, class: t === 0 ? 'base' : 'grid' }, svg); txt(svg, X(t), H - 6, sp.fmt(t, true), 'ax', 'middle'); });
      sp.items.forEach((d, i) => {
        const y = m.t + i * rowH + 4, h = rowH - 8, a = X(Math.min(0, d.value)), b = X(Math.max(0, d.value));
        txt(svg, m.l - 8, y + h / 2 + 4, d.label, 'cat', 'end');
        const r = el('rect', { x: a, y, width: Math.max(1, b - a), height: h, rx: 3, class: 'bar', style: 'fill:' + (d.color || sp.color) }, svg);
        txt(svg, d.value >= 0 ? b + 6 : a - 6, y + h / 2 + 4, sp.fmt(d.value), 'val', d.value >= 0 ? 'start' : 'end');
        const hit = el('rect', { x: m.l, y: y - 4, width: W - m.l - m.r, height: rowH, class: 'hit' }, svg);
        const mv = ev => { r.classList.add('on'); showTip('<b>' + esc(d.label) + '</b><div>' + sp.fmt(d.value) + (d.note ? ' · ' + esc(d.note) : '') + '</div>', ev); };
        hit.addEventListener('pointermove', mv); hit.addEventListener('pointerdown', mv);
        hit.addEventListener('pointerleave', () => { r.classList.remove('on'); hideTip(); });
      });
    });
    table(host, ['', sp.unit || 'value'], sp.items.map(d => [d.label, sp.fmt(d.value)]));
  }

  /* vertical stacked bars by year: {x:[years], stacks:[{name, values, color}], fmt, prov} */
  function stack(host, sp) {
    legend(host, sp.stacks);
    mount(host, sp, (holder, W) => {
      const H = sp.h || 240, m = { l: 52, r: 12, t: sp.prov ? 22 : 12, b: 28 };
      const svg = el('svg', { viewBox: `0 0 ${W} ${H}`, width: W, height: H, role: 'img', 'aria-label': sp.title || 'stacked bars' }, holder);
      const tot = sp.x.map((_, i) => sp.stacks.reduce((a, s) => a + Math.max(0, s.values[i]), 0)), ny = nice(0, Math.max(...tot), 4);
      const bw = (W - m.l - m.r) / sp.x.length, Y = v => m.t + (ny.hi - v) / (ny.hi - ny.lo) * (H - m.t - m.b);
      if (sp.prov) {
        const i0 = sp.x.indexOf(sp.prov[0]);
        if (i0 >= 0) { el('rect', { x: m.l + i0 * bw, y: m.t, width: (sp.x.length - i0) * bw, height: H - m.t - m.b, class: 'prov' }, svg); txt(svg, W - m.r, m.t - 7, 'provisional', 'provlab', 'end'); }
      }
      ny.ticks.forEach(t => { el('line', { x1: m.l, x2: W - m.r, y1: Y(t), y2: Y(t), class: t === 0 ? 'base' : 'grid' }, svg); txt(svg, m.l - 6, Y(t) + 4, sp.fmt(t, true), 'ax', 'end'); });
      const step = W < 460 ? 5 : (W < 700 ? 3 : 2);
      sp.x.forEach((v, i) => {
        if ((v - sp.x[0]) % step === 0) txt(svg, m.l + (i + 0.5) * bw, H - 8, String(v), 'ax', 'middle');
        let acc = 0; const segs = [];
        sp.stacks.forEach(s => {
          const v0 = Math.max(0, s.values[i]); const y1 = Y(acc + v0), y0 = Y(acc);
          segs.push(el('rect', { x: m.l + i * bw + bw * 0.14, y: y1, width: bw * 0.72, height: Math.max(0, y0 - y1 - (acc + v0 > 0 ? 1 : 0)), class: 'seg', style: 'fill:' + s.color }, svg));
          acc += v0;
        });
        const hit = el('rect', { x: m.l + i * bw, y: m.t, width: bw, height: H - m.t - m.b, class: 'hit' }, svg);
        const mv = ev => {
          segs.forEach(r => r.classList.add('on'));
          const pv = sp.prov && v >= sp.prov[0] ? ' <em>provisional</em>' : '';
          showTip('<b>' + v + '</b>' + pv + sp.stacks.map(s => '<div><i style="background:' + s.color + '"></i>' + esc(s.name) + ' <span>' + sp.fmt(s.values[i]) + '</span></div>').join('') + '<div class="tot">Total <span>' + sp.fmt(tot[i]) + '</span></div>', ev);
        };
        hit.addEventListener('pointermove', mv); hit.addEventListener('pointerdown', mv);
        hit.addEventListener('pointerleave', () => { segs.forEach(r => r.classList.remove('on')); hideTip(); });
      });
    });
    table(host, ['Year', ...sp.stacks.map(s => s.name), 'Total'], sp.x.map((y, i) => [y, ...sp.stacks.map(s => sp.fmt(s.values[i])), sp.fmt(sp.stacks.reduce((a, s) => a + s.values[i], 0))]));
  }

  /* grouped vertical bars: {groups:[label], series:[{name, values, color}], fmt, yMax, h,
     ref:[{group, value}] (a short line inside one group), refs:[{value, label}] (a full-width labelled line, as on line charts),
     ticks:[group labels to show] (e.g. round years when the groups are years; default: thin by width),
     compact:bool (a group packs only the series it has, centred: for a series that covers some groups only)} */
  function group(host, sp) {
    legend(host, sp.series);
    mount(host, sp, (holder, W) => {
      const H = sp.h || 220, m = { l: 44, r: 10, t: 14, b: 34 };
      const svg = el('svg', { viewBox: `0 0 ${W} ${H}`, width: W, height: H, role: 'img', 'aria-label': sp.title || 'grouped bars' }, holder);
      // negative values (e.g. a net loss) draw below the zero line
      const vv = sp.series.flatMap(s => s.values).filter(v => v != null).concat((sp.refs || []).map(r => r.value));
      const hi = sp.yMax || Math.max(0, ...vv), ny = nice(Math.min(0, ...vv), hi, 4);
      const gw = (W - m.l - m.r) / sp.groups.length, n = sp.series.length, bw = Math.min(28, gw * 0.78 / n);
      const Y = v => m.t + (ny.hi - v) / (ny.hi - ny.lo) * (H - m.t - m.b);
      ny.ticks.forEach(t => { el('line', { x1: m.l, x2: W - m.r, y1: Y(t), y2: Y(t), class: t === 0 ? 'base' : 'grid' }, svg); txt(svg, m.l - 6, Y(t) + 4, sp.fmt(t, true), 'ax', 'end'); });
      const every = gw < 46 ? Math.ceil(46 / gw) : 1;   // thin the labels when groups are narrow
      const shown = sp.ticks ? new Set(sp.ticks.map(String)) : null;
      sp.groups.forEach((g, gi) => {
        const cx = m.l + (gi + 0.5) * gw, lab = txt(svg, cx, H - 16, (shown ? shown.has(String(g)) : gi % every === 0) ? g : '', 'cat', 'middle');
        if (!shown && every === 1 && gw < 70 && g.length > 9 && g.includes(' ')) { lab.textContent = g.split(' ')[0]; txt(svg, cx, H - 4, g.split(' ').slice(1).join(' '), 'cat', 'middle'); }
        const has = sp.series.map((s, k) => k).filter(k => sp.series[k].values[gi] != null), ng = sp.compact ? has.length : n;
        sp.series.forEach((s, k) => {
          const v = s.values[gi]; if (v == null) return;
          const slot = sp.compact ? has.indexOf(k) : k;
          const x = cx - ng * bw / 2 + slot * bw + 1, r = el('rect', { x, y: Y(Math.max(0, v)), width: bw - 2, height: Math.abs(Y(0) - Y(v)), rx: 2, class: 'bar', style: 'fill:' + s.color }, svg);
          const hit = el('rect', { x: x - 1, y: m.t, width: bw, height: H - m.t - m.b, class: 'hit' }, svg);
          const mv = ev => { r.classList.add('on'); showTip('<b>' + esc(g) + '</b><div><i style="background:' + s.color + '"></i>' + esc(s.name) + ' <span>' + sp.fmt(v) + '</span></div>' + (s.notes && s.notes[gi] ? '<div class="note">' + esc(s.notes[gi]) + '</div>' : ''), ev); };
          hit.addEventListener('pointermove', mv); hit.addEventListener('pointerdown', mv);
          hit.addEventListener('pointerleave', () => { r.classList.remove('on'); hideTip(); });
        });
      });
      if (sp.ref) {
        sp.ref.forEach(rf => {
          const gi = rf.group, cx = m.l + (gi + 0.5) * gw;
          el('line', { x1: cx - gw * 0.42, x2: cx + gw * 0.42, y1: Y(rf.value), y2: Y(rf.value), class: 'refl' }, svg);
        });
      }
      // full-width reference lines, drawn over the bars, labelled at the left
      (sp.refs || []).forEach(rf => {
        el('line', { x1: m.l, x2: W - m.r, y1: Y(rf.value), y2: Y(rf.value), class: 'refl' }, svg);
        // the label sits at the left, just under the line (not beside the last dataset on the right), with a halo
        if (rf.label) txt(svg, m.l + 4, Y(rf.value) + 13, rf.label, 'reflab', 'start')
          .setAttribute('style', 'paint-order:stroke;stroke:var(--paper);stroke-width:3px;stroke-linejoin:round');
      });
    });
    table(host, ['', ...sp.series.map(s => s.name)], sp.groups.map((g, i) => [g, ...sp.series.map(s => s.values[i] == null ? '' : sp.fmt(s.values[i]))]));
  }

  /* blocks of bars on one axis, one block per dataset, each block its own run of years (so each dataset's level reads at a glance
     instead of two series interleaved year by year): {blocks:[{name, color, x:[labels], values, level:{value, label}}], fmt, yMax, h,
     gap (empty slots between blocks, default 2), refs:[{value, label}] (full-width dashed line, labelled at the left under the line),
     ticks:[x labels to show in long blocks]}. A block of 4 or fewer bars is labelled with its range. level = a solid line across
     its block (e.g. the pooled score over the block's years), labelled above its left end. */
  function blocks(host, sp) {
    legend(host, sp.blocks);
    mount(host, sp, (holder, W) => {
      const H = sp.h || 240, m = { l: 44, r: 10, t: 16, b: 28 };
      const svg = el('svg', { viewBox: `0 0 ${W} ${H}`, width: W, height: H, role: 'img', 'aria-label': sp.title || 'bars by block' }, holder);
      const vv = sp.blocks.flatMap(b => b.values).filter(v => v != null)
        .concat((sp.refs || []).map(r => r.value), sp.blocks.filter(b => b.level).map(b => b.level.value));
      const hi = sp.yMax || Math.max(0, ...vv), ny = nice(Math.min(0, ...vv), hi, 4);
      const gap = sp.gap == null ? 2 : sp.gap, nslot = sp.blocks.reduce((a, b) => a + b.x.length, 0) + gap * (sp.blocks.length - 1);
      const sw = (W - m.l - m.r) / nslot, bw = Math.max(1, Math.min(28, sw * 0.74));
      const Y = v => m.t + (ny.hi - v) / (ny.hi - ny.lo) * (H - m.t - m.b);
      ny.ticks.forEach(t => { el('line', { x1: m.l, x2: W - m.r, y1: Y(t), y2: Y(t), class: t === 0 ? 'base' : 'grid' }, svg); txt(svg, m.l - 6, Y(t) + 4, sp.fmt(t, true), 'ax', 'end'); });
      const shown = sp.ticks ? new Set(sp.ticks.map(String)) : null, every = Math.max(1, Math.ceil(40 / sw));
      const lvl = [];
      let s0 = 0;
      sp.blocks.forEach(b => {
        const X = i => m.l + (s0 + i + 0.5) * sw, n = b.x.length;
        if (n <= 4) txt(svg, (X(0) + X(n - 1)) / 2, H - 8, n > 1 ? b.x[0] + '–' + String(b.x[n - 1]).slice(-2) : String(b.x[0]), 'ax', 'middle');
        else b.x.forEach((x, i) => { if (shown ? shown.has(String(x)) : i % every === 0) txt(svg, X(i), H - 8, String(x), 'ax', 'middle'); });
        b.values.forEach((v, i) => {
          if (v == null) return;
          const x = X(i) - bw / 2, r = el('rect', { x, y: Y(Math.max(0, v)), width: bw, height: Math.abs(Y(0) - Y(v)), rx: Math.min(2, bw / 3), class: 'bar', style: 'fill:' + b.color }, svg);
          const hit = el('rect', { x: m.l + (s0 + i) * sw, y: m.t, width: sw, height: H - m.t - m.b, class: 'hit' }, svg);
          const mv = ev => { r.classList.add('on'); showTip('<b>' + esc(b.name) + '</b><div><i style="background:' + b.color + '"></i>' + esc(b.x[i]) + ' <span>' + sp.fmt(v) + '</span></div>', ev); };
          hit.addEventListener('pointermove', mv); hit.addEventListener('pointerdown', mv);
          hit.addEventListener('pointerleave', () => { r.classList.remove('on'); hideTip(); });
        });
        if (b.level) lvl.push({ x1: m.l + s0 * sw, x2: m.l + (s0 + n) * sw, lv: b.level });
        s0 += n + gap;
      });
      (sp.refs || []).forEach(rf => {
        el('line', { x1: m.l, x2: W - m.r, y1: Y(rf.value), y2: Y(rf.value), class: 'refl' }, svg);
        // the label sits at the left, just under the line (not beside the last dataset on the right), with a halo
        if (rf.label) txt(svg, m.l + 4, Y(rf.value) + 13, rf.label, 'reflab', 'start')
          .setAttribute('style', 'paint-order:stroke;stroke:var(--paper);stroke-width:3px;stroke-linejoin:round');
      });
      // the block levels last, over the bars; the label carries a halo in the page colour so it reads across bars
      lvl.forEach(({ x1, x2, lv }) => {
        el('line', { x1, x2, y1: Y(lv.value), y2: Y(lv.value), style: 'stroke:var(--ink);stroke-width:2' }, svg);
        if (lv.label) txt(svg, x1 + 2, Y(lv.value) - 6, lv.label, 'reflab', 'start')
          .setAttribute('style', 'paint-order:stroke;stroke:var(--paper);stroke-width:3px;stroke-linejoin:round;font-weight:600');
      });
    });
    const xs = []; sp.blocks.forEach(b => b.x.forEach(x => { if (!xs.includes(x)) xs.push(x); }));
    if (xs.every(x => !isNaN(+x))) xs.sort((a, b) => a - b);
    table(host, ['', ...sp.blocks.map(b => b.name)], xs.map(x => [x, ...sp.blocks.map(b => { const i = b.x.indexOf(x); return i < 0 || b.values[i] == null ? '' : sp.fmt(b.values[i]); })]));
  }

  /* ranges against a shared axis: {rows:[{label, lo, hi, note, hl}], fmt, unit} — a bar where lo < hi, a dot where lo == hi;
     hl marks this dataset's row */
  function range(host, sp) {
    mount(host, sp, (holder, W) => {
      const rowH = 28, m = { l: Math.min(190, W * 0.4), r: 18, t: 6, b: 24 }, H = m.t + m.b + rowH * sp.rows.length;
      const svg = el('svg', { viewBox: `0 0 ${W} ${H}`, width: W, height: H, role: 'img', 'aria-label': sp.title || 'ranges' }, holder);
      // sp.ref (optional): a reference value drawn as a vertical line (e.g. 1 for a ratio, 0.5 for an AUC)
      const vals = sp.rows.flatMap(r => [r.lo, r.hi]).concat(sp.ref != null ? [sp.ref] : []);
      const ny = nice(sp.min != null ? sp.min : Math.min(...vals), sp.max != null ? sp.max : Math.max(...vals), 4);
      const X = v => m.l + (v - ny.lo) / (ny.hi - ny.lo) * (W - m.l - m.r);
      ny.ticks.forEach(t => { el('line', { x1: X(t), x2: X(t), y1: m.t, y2: H - m.b, class: 'grid' }, svg); txt(svg, X(t), H - 7, sp.fmt(t, true), 'ax', 'middle'); });
      if (sp.ref != null) el('line', { x1: X(sp.ref), x2: X(sp.ref), y1: m.t, y2: H - m.b, class: 'refl' }, svg);
      const ours = sp.rows.find(r => r.hl);
      if (ours) el('rect', { x: X(ours.lo), y: m.t, width: Math.max(2, X(ours.hi) - X(ours.lo)), height: H - m.t - m.b, class: 'band' }, svg);
      sp.rows.forEach((r, i) => {
        const y = m.t + i * rowH + rowH / 2, c = r.hl ? 'var(--accent)' : 'var(--s1)';
        txt(svg, m.l - 10, y + 4, r.label, r.hl ? 'cat hl' : 'cat', 'end');
        const shapes = [];
        if (r.hi > r.lo) shapes.push(el('rect', { x: X(r.lo), y: y - 5, width: X(r.hi) - X(r.lo), height: 10, rx: 5, class: 'bar', style: 'fill:' + c }, svg));
        else shapes.push(el('circle', { cx: X(r.lo), cy: y, r: 6, class: 'bar', style: 'fill:' + c }, svg));
        const hit = el('rect', { x: 0, y: y - rowH / 2, width: W, height: rowH, class: 'hit' }, svg);
        const mv = ev => { shapes.forEach(s => s.classList.add('on')); showTip('<b>' + esc(r.label) + '</b><div>' + (r.hi > r.lo ? sp.fmt(r.lo) + ' – ' + sp.fmt(r.hi) : sp.fmt(r.lo)) + ' ' + esc(sp.unit || '') + '</div>' + (r.note ? '<div class="note">' + esc(r.note) + '</div>' : ''), ev); };
        hit.addEventListener('pointermove', mv); hit.addEventListener('pointerdown', mv);
        hit.addEventListener('pointerleave', () => { shapes.forEach(s => s.classList.remove('on')); hideTip(); });
      });
    });
    table(host, ['', 'low', 'high', 'note'], sp.rows.map(r => [r.label, sp.fmt(r.lo), sp.fmt(r.hi), r.note || '']));
  }

  /* MODIS tile heatmap: {cells:[[h, v, ratio, weight]], lo:0.5, hi:2} — ratio on a log scale, diverging around 1 */
  function tiles(host, sp) {
    mount(host, sp, (holder, W) => {
      const nx = 36, ny = 18, cw = W / nx, H = Math.round(cw * ny) + 34;
      const svg = el('svg', { viewBox: `0 0 ${W} ${H}`, width: W, height: H, role: 'img', 'aria-label': sp.title || 'tile map' }, holder);
      el('rect', { x: 0, y: 0, width: W, height: cw * ny, rx: 4, class: 'tileframe' }, svg);
      const neg = cssv('--dneg'), mid = cssv('--dmid'), pos = cssv('--dpos'), L = Math.log2(sp.hi || 2);
      const col = r => { const t = Math.max(-1, Math.min(1, Math.log2(r) / L)); return t < 0 ? mix(mid, neg, -t) : mix(mid, pos, t); };
      sp.cells.forEach(c => {
        const [h, v, r, w] = c, x = h * cw, y = v * cw;
        const rc = el('rect', { x: x + 0.5, y: y + 0.5, width: cw - 1, height: cw - 1, rx: 1.5, class: 'tile', style: 'fill:' + col(r) }, svg);
        const mv = ev => { rc.classList.add('on'); showTip('<b>Tile h' + String(h).padStart(2, '0') + 'v' + String(v).padStart(2, '0') + '</b><div>ratio <span>' + r.toFixed(2) + '</span></div>' + (sp.wfmt ? '<div class="note">' + sp.wfmt(w) + '</div>' : ''), ev); };
        rc.addEventListener('pointermove', mv); rc.addEventListener('pointerdown', mv);
        rc.addEventListener('pointerleave', () => { rc.classList.remove('on'); hideTip(); });
      });
      const gy = cw * ny + 12, gw = Math.min(240, W * 0.5), gx = (W - gw) / 2, n = 24;
      for (let i = 0; i < n; i++) { const t = -1 + 2 * (i + 0.5) / n; el('rect', { x: gx + i * gw / n, y: gy, width: gw / n + 0.5, height: 8, style: 'fill:' + (t < 0 ? mix(mid, neg, -t) : mix(mid, pos, t)) }, svg); }
      const lo = sp.lo || 0.5, hi = sp.hi || 2;
      txt(svg, gx - 6, gy + 8, lo + '×', 'ax', 'end'); txt(svg, gx + gw / 2, gy + 21, '1×', 'ax', 'middle'); txt(svg, gx + gw + 6, gy + 8, hi + '×', 'ax');
      if (sp.legend) txt(svg, W, gy + 21, sp.legend, 'ax', 'end');
    });
    table(host, ['Tile', 'Ratio'], sp.cells.slice().sort((a, b) => b[2] - a[2]).map(c => ['h' + String(c[0]).padStart(2, '0') + 'v' + String(c[1]).padStart(2, '0'), c[2].toFixed(2)]));
  }

  /* signed stacked bars with a net line (12-02, the 30 m findings): {x:[years], pos:[{name, values, color}], neg:[{name, values,
     color}] (magnitudes, drawn below zero), net:{name, values, color}, fmt, h, prov:[y0], xticks:[years]} */
  function diverge(host, sp) {
    legend(host, [...sp.pos, ...sp.neg, ...(sp.net ? [sp.net] : [])]);
    mount(host, sp, (holder, W) => {
      const H = sp.h || 260, m = { l: 52, r: 14, t: sp.prov ? 22 : 12, b: 28 };
      const svg = el('svg', { viewBox: `0 0 ${W} ${H}`, width: W, height: H, role: 'img', 'aria-label': sp.title || 'gains and losses' }, holder);
      const up = sp.x.map((_, i) => sp.pos.reduce((a, s) => a + Math.max(0, s.values[i] || 0), 0));
      const dn = sp.x.map((_, i) => sp.neg.reduce((a, s) => a + Math.max(0, s.values[i] || 0), 0));
      const nv = sp.net ? sp.net.values.filter(v => v != null) : [];
      const ny = nice(Math.min(-Math.max(...dn), ...nv, 0), Math.max(...up, ...nv, 0), 5);
      const bw = (W - m.l - m.r) / sp.x.length, Y = v => m.t + (ny.hi - v) / (ny.hi - ny.lo) * (H - m.t - m.b);
      if (sp.prov) {
        const i0 = sp.x.indexOf(sp.prov[0]);
        if (i0 >= 0) { el('rect', { x: m.l + i0 * bw, y: m.t, width: (sp.x.length - i0) * bw, height: H - m.t - m.b, class: 'prov' }, svg); txt(svg, W - m.r, m.t - 7, 'provisional', 'provlab', 'end'); }
      }
      ny.ticks.forEach(t => { el('line', { x1: m.l, x2: W - m.r, y1: Y(t), y2: Y(t), class: t === 0 ? 'base' : 'grid' }, svg); txt(svg, m.l - 6, Y(t) + 4, sp.fmt(t, true), 'ax', 'end'); });
      const step = W < 460 ? 10 : (W < 700 ? 5 : 5);
      sp.x.forEach((v, i) => {
        if (sp.xticks ? sp.xticks.includes(v) : (v % step === 0)) txt(svg, m.l + (i + 0.5) * bw, H - 8, String(v), 'ax', 'middle');
        const segs = []; let a = 0;
        sp.pos.forEach(s => { const v0 = Math.max(0, s.values[i] || 0); segs.push(el('rect', { x: m.l + i * bw + bw * 0.12, y: Y(a + v0), width: bw * 0.76, height: Math.max(0, Y(a) - Y(a + v0)), class: 'seg', style: 'fill:' + s.color }, svg)); a += v0; });
        a = 0;
        sp.neg.forEach(s => { const v0 = Math.max(0, s.values[i] || 0); segs.push(el('rect', { x: m.l + i * bw + bw * 0.12, y: Y(-a), width: bw * 0.76, height: Math.max(0, Y(-a - v0) - Y(-a)), class: 'seg', style: 'fill:' + s.color }, svg)); a += v0; });
        const hit = el('rect', { x: m.l + i * bw, y: m.t, width: bw, height: H - m.t - m.b, class: 'hit' }, svg);
        const mv = ev => {
          segs.forEach(r => r.classList.add('on'));
          const pv = sp.prov && v >= sp.prov[0] ? ' <em>provisional</em>' : '';
          showTip('<b>' + v + '</b>' + pv + sp.pos.map(s => '<div><i style="background:' + s.color + '"></i>' + esc(s.name) + ' <span>+' + sp.fmt(s.values[i]) + '</span></div>').join('')
            + sp.neg.map(s => '<div><i style="background:' + s.color + '"></i>' + esc(s.name) + ' <span>−' + sp.fmt(s.values[i]) + '</span></div>').join('')
            + (sp.net ? '<div class="tot">' + esc(sp.net.name) + ' <span>' + (sp.net.values[i] > 0 ? '+' : '') + sp.fmt(sp.net.values[i]) + '</span></div>' : ''), ev);
        };
        hit.addEventListener('pointermove', mv); hit.addEventListener('pointerdown', mv);
        hit.addEventListener('pointerleave', () => { segs.forEach(r => r.classList.remove('on')); hideTip(); });
      });
      if (sp.net) {
        let d = '', pen = false;
        sp.net.values.forEach((v, i) => { if (v == null) { pen = false; return; } d += (pen ? 'L' : 'M') + (m.l + (i + 0.5) * bw).toFixed(1) + ',' + Y(v).toFixed(1); pen = true; });
        const p = el('path', { d, class: 'ln', style: 'stroke:' + sp.net.color + ';pointer-events:none' }, svg);
        svg.appendChild(p);
      }
    });
    table(host, ['Year', ...sp.pos.map(s => s.name), ...sp.neg.map(s => s.name), ...(sp.net ? [sp.net.name] : [])],
      sp.x.map((y, i) => [y, ...sp.pos.map(s => '+' + sp.fmt(s.values[i])), ...sp.neg.map(s => '−' + sp.fmt(s.values[i])), ...(sp.net ? [sp.fmt(sp.net.values[i])] : [])]));
  }

  /* scatter with a 1:1 line: {points:[[x, y, label, group]], xLabel, yLabel, fmt, color, h, oneToOne:bool, max,
     groups:[{name, color}] (optional: p[3] indexes it; a legend is drawn), fit:{slope, icpt, label} (optional: the fitted line,
     solid, over the data's x range, labelled at its right end), square:bool (a square plot area, for scatters set side by side)} */
  function scatter(host, sp) {
    if (sp.groups) legend(host, sp.groups);
    mount(host, sp, (holder, W) => {
      const H = sp.h || (sp.square ? Math.min(520, Math.max(220, W - 14)) : Math.min(340, Math.max(220, W * 0.75))), m = { l: 52, r: 14, t: 12, b: 40 };
      const svg = el('svg', { viewBox: `0 0 ${W} ${H}`, width: W, height: H, role: 'img', 'aria-label': sp.title || 'scatter' }, holder);
      // one scale for both axes (a 1:1 comparison) unless xMax / yMax give each axis its own (two different quantities)
      const mx = sp.max || Math.max(...sp.points.flatMap(p => [p[0], p[1]]));
      // xMin (optional) extends the x axis below 0, for a reference that can go negative (e.g. precipitation minus streamflow)
      const ny = nice(0, sp.yMax || mx, 4), fx = sp.fmtX || sp.fmt;
      const nx = (sp.xMax || sp.xMin != null) ? nice(sp.xMin != null ? sp.xMin : 0, sp.xMax || mx, 4) : ny;
      const X = v => m.l + (v - nx.lo) / (nx.hi - nx.lo) * (W - m.l - m.r), Y = v => m.t + (ny.hi - v) / (ny.hi - ny.lo) * (H - m.t - m.b);
      ny.ticks.forEach(t => { el('line', { x1: m.l, x2: W - m.r, y1: Y(t), y2: Y(t), class: t === 0 ? 'base' : 'grid' }, svg); txt(svg, m.l - 6, Y(t) + 4, sp.fmt(t, true), 'ax', 'end'); });
      nx.ticks.forEach(t => txt(svg, X(t), H - 22, fx(t, true), 'ax', 'middle'));
      txt(svg, (m.l + W - m.r) / 2, H - 6, sp.xLabel || '', 'ax', 'middle');
      const yl = txt(svg, 12, (m.t + H - m.b) / 2, sp.yLabel || '', 'ax', 'middle'); yl.setAttribute('transform', `rotate(-90 12 ${(m.t + H - m.b) / 2})`);
      if (sp.oneToOne !== false) { el('line', { x1: X(ny.lo), y1: Y(ny.lo), x2: X(ny.hi), y2: Y(ny.hi), class: 'refl' }, svg); txt(svg, X(ny.hi) - 4, Y(ny.hi) + 14, '1:1', 'reflab', 'end'); }
      const gs = (sp.groups || [{ color: sp.color || 'var(--s1)' }]).map(gr => el('g', { style: 'fill:' + gr.color + ';fill-opacity:.45' }, svg));
      sp.points.forEach(p => el('circle', { cx: X(p[0]).toFixed(1), cy: Y(p[1]).toFixed(1), r: W < 400 ? 1.8 : 2.4 }, gs[sp.groups && p[3] != null ? p[3] : 0]));
      if (sp.fit) {
        const xs = sp.points.map(p => p[0]), x0 = Math.max(nx.lo, Math.min(...xs)), x1 = Math.min(nx.hi, Math.max(...xs));
        const fy = x => sp.fit.icpt + sp.fit.slope * x;
        el('line', { x1: X(x0), y1: Y(fy(x0)), x2: X(x1), y2: Y(fy(x1)), style: 'stroke:var(--ink);stroke-width:2' }, svg);
        if (sp.fit.label) txt(svg, X(x1) - 2, Y(fy(x1)) + 16, sp.fit.label, 'reflab', 'end')
          .setAttribute('style', 'paint-order:stroke;stroke:var(--paper);stroke-width:3px;stroke-linejoin:round;font-weight:600');
      }
      const hot = el('circle', { r: 5, class: 'hov', style: 'fill:' + (sp.color || 'var(--s1)'), visibility: 'hidden' }, svg);
      const hit = el('rect', { x: m.l, y: m.t, width: W - m.l - m.r, height: H - m.t - m.b, class: 'hit' }, svg);
      const mv = ev => {
        const r = svg.getBoundingClientRect(), px = (ev.clientX - r.left) * W / r.width, py = (ev.clientY - r.top) * H / r.height;
        let best = null, bd = 1e9;
        sp.points.forEach(p => { const d = (X(p[0]) - px) ** 2 + (Y(p[1]) - py) ** 2; if (d < bd) { bd = d; best = p; } });
        if (!best || bd > 400) { hot.setAttribute('visibility', 'hidden'); hideTip(); return; }
        hot.setAttribute('cx', X(best[0])); hot.setAttribute('cy', Y(best[1])); hot.setAttribute('visibility', 'visible');
        showTip((best[2] ? '<b>' + esc(best[2]) + '</b>' : '') + '<div>' + esc(sp.xLabel) + ' <span>' + fx(best[0]) + '</span></div><div>' + esc(sp.yLabel) + ' <span>' + sp.fmt(best[1]) + '</span></div>', ev);
      };
      hit.addEventListener('pointermove', mv); hit.addEventListener('pointerleave', () => { hot.setAttribute('visibility', 'hidden'); hideTip(); });
    });
    if (sp.summary) table(host, ['Statistic', 'Value'], sp.summary);
  }

  /* two-column flow diagram, losing class -> gaining class: {nodes:[name], colors:[css], links:[{from, to, value}], fmt, h} */
  function flows(host, sp) {
    mount(host, sp, (holder, W) => {
      const H = sp.h || 300, m = { l: 92, r: 92, t: 10, b: 10 }, gap = 10, nw = 12;
      const svg = el('svg', { viewBox: `0 0 ${W} ${H}`, width: W, height: H, role: 'img', 'aria-label': sp.title || 'flows' }, holder);
      const n = sp.nodes.length, out = Array(n).fill(0), inn = Array(n).fill(0);
      sp.links.forEach(l => { out[l.from] += l.value; inn[l.to] += l.value; });
      const tot = out.reduce((a, b) => a + b, 0), k = (H - m.t - m.b - gap * (n - 1)) / Math.max(tot, 1e-9);
      const lay = arr => { let y = m.t; return arr.map(v => { const a = y; y += v * k + gap; return a; }); };
      const ly = lay(out), ry = lay(inn), lo = ly.slice(), ro = ry.slice(), xl = m.l, xr = W - m.r;
      sp.links.slice().sort((a, b) => a.from - b.from || a.to - b.to).forEach(l => {
        const h = l.value * k, y0 = lo[l.from], y1 = ro[l.to]; lo[l.from] += h; ro[l.to] += h;
        const cx = (xl + nw + xr) / 2;
        const d = `M${xl + nw},${y0} C${cx},${y0} ${cx},${y1} ${xr},${y1} L${xr},${y1 + h} C${cx},${y1 + h} ${cx},${y0 + h} ${xl + nw},${y0 + h} Z`;
        const op = l.from === l.to ? '.13' : '.5';   // the cover that stayed: faint, so the changes read
        const p = el('path', { d, style: 'fill:' + sp.colors[l.from] + ';fill-opacity:' + op }, svg);
        const what = l.from === l.to ? ' (stayed)' : '';
        p.addEventListener('pointermove', ev => { p.style.fillOpacity = '.75'; showTip('<b>' + esc(sp.nodes[l.from]) + ' → ' + esc(sp.nodes[l.to]) + what + '</b><div>' + sp.fmt(l.value) + '</div>', ev); });
        p.addEventListener('pointerleave', () => { p.style.fillOpacity = op; hideTip(); });
      });
      sp.nodes.forEach((nm, i) => {
        if (out[i] > 0) { el('rect', { x: xl, y: ly[i], width: nw, height: out[i] * k, style: 'fill:' + sp.colors[i] }, svg); txt(svg, xl - 8, ly[i] + out[i] * k / 2 + 4, nm + ' ' + sp.fmt(out[i], true), 'dl', 'end'); }
        if (inn[i] > 0) { el('rect', { x: xr, y: ry[i], width: nw, height: inn[i] * k, style: 'fill:' + sp.colors[i] }, svg); txt(svg, xr + nw + 8, ry[i] + inn[i] * k / 2 + 4, nm + ' ' + sp.fmt(inn[i], true), 'dl'); }
      });
      txt(svg, xl, H - 1, sp.leftLabel || 'lost', 'ax', 'start'); txt(svg, xr + nw, H - 1, sp.rightLabel || 'gained', 'ax', 'end');
    });
    table(host, ['From', 'To', 'Amount'], sp.links.map(l => [sp.nodes[l.from], sp.nodes[l.to], sp.fmt(l.value)]));
  }

  window.WAC = { line, hbar, stack, group, blocks, range, tiles, diverge, scatter, flows };
})();
