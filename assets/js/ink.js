// Procedural ink-wash mountains (shan shui) as an SVG string.
export function inkScene(seed = 7) {
  let s = seed >>> 0;
  const rnd = () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
  const W = 1600, H = 700;
  const layers = [
    { base: 470, n: 7, h: [150, 260], w: [70, 120], op: .07, blur: 4, cun: 0 },
    { base: 540, n: 6, h: [140, 250], w: [60, 110], op: .11, blur: 2.5, cun: 0 },
    { base: 610, n: 5, h: [160, 300], w: [70, 120], op: .18, blur: 1.2, cun: 3 },
    { base: 690, n: 4, h: [150, 280], w: [80, 140], op: .3, blur: 0, cun: 5 },
  ];
  let out = `<svg viewBox="0 0 ${W} ${H}" preserveAspectRatio="xMidYMax slice" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <filter id="wash" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency=".022" numOctaves="4" seed="${seed}"/><feDisplacementMap in="SourceGraphic" scale="16"/></filter>
    <filter id="wash-b" x="-5%" y="-10%" width="110%" height="120%"><feTurbulence type="fractalNoise" baseFrequency=".02" numOctaves="3" seed="${seed + 1}"/><feDisplacementMap in="SourceGraphic" scale="18"/><feGaussianBlur stdDeviation="3"/></filter>
    <filter id="mist"><feGaussianBlur stdDeviation="22"/></filter>
    <filter id="cun"><feTurbulence type="fractalNoise" baseFrequency=".06" numOctaves="2" seed="${seed + 2}"/><feDisplacementMap in="SourceGraphic" scale="6"/></filter>
  </defs>
  <circle cx="1270" cy="150" r="38" fill="#b3262d" opacity=".9" filter="url(#wash)"/>`;
  layers.forEach((L, li) => {
    const peaks = [];
    for (let i = 0; i < L.n; i++) {
      peaks.push({ x: (i + .2 + rnd() * .6) / L.n * W * 1.1 - W * .05, h: L.h[0] + rnd() * (L.h[1] - L.h[0]), w: L.w[0] + rnd() * (L.w[1] - L.w[0]) });
    }
    const ridge = (x) => {
      let y = 0;
      for (const p of peaks) { const d = (x - p.x) / p.w; const v = p.h / Math.pow(1 + d * d * .9, 1.35); if (v > y) y = v; }
      return L.base - y - 20 * Math.sin(x * .004 + li);
    };
    let d = `M0 ${H} `;
    for (let x = 0; x <= W; x += 6) d += `L${x} ${ridge(x).toFixed(1)} `;
    d += `L${W} ${H} Z`;
    out += `<path d="${d}" fill="#161412" opacity="${L.op}" filter="url(#${L.blur ? 'wash-b' : 'wash'})"/>`;
    // texture strokes (cun) following each peak
    for (const p of peaks) {
      for (let k = 1; k <= L.cun; k++) {
        const sc = 1 - k * .16; const top = L.base - p.h * sc; const wv = p.w * (.55 + k * .12);
        const x0 = p.x - wv * 1.3, x1 = p.x + wv * 1.3;
        const yb = L.base - p.h * .15;
        out += `<path d="M${x0.toFixed(1)} ${yb.toFixed(1)} Q${(p.x - wv * .4).toFixed(1)} ${(top - 10).toFixed(1)} ${p.x.toFixed(1)} ${(top + 8 * k).toFixed(1)} Q${(p.x + wv * .4).toFixed(1)} ${(top - 4).toFixed(1)} ${x1.toFixed(1)} ${yb.toFixed(1)}" fill="none" stroke="#161412" stroke-width="${(1.2 + rnd() * 1.8).toFixed(2)}" opacity="${(.12 + L.op * .5).toFixed(2)}" stroke-linecap="round" filter="url(#cun)"/>`;
      }
    }
    if (li < layers.length - 1) out += `<ellipse cx="${(W * (.25 + rnd() * .5)).toFixed(0)}" cy="${L.base + 10}" rx="${W * .45}" ry="38" fill="#f2ede3" opacity=".85" filter="url(#mist)"/>`;
  });
  return out + '</svg>';
}
