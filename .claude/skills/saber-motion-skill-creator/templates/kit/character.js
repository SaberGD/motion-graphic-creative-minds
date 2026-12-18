// Parametric code-drawn cartoon character (SVG). STARTER KIT: rewrite the shapes to match each
// project's style bible, but keep the same API so sheets and scenes keep working.
//
//   drawCharacter(spec, state) -> SVG <g> string, origin at the feet, height = spec.height px
//   spec  = { name, height, colors:{skin,hair,top,bottom,shoes,accent}, hair:'short'|'long'|'cap'|'scarf'|'none', build:'slim'|'round' }
//   state = { expression:'neutral'|'happy'|'sad'|'surprised'|'angry'|'thinking', pose:'stand'|'walk'|'point'|'wave'|'jump',
//             phase:0..1 (walk/wave cycle), facing:1|-1, blink:0|1, talk:0..1 }
(function (g) {
  const STYLE = {
    outline: '#2B1B3D',   // one ink colour for every line
    stroke: 6,            // line weight in px at height 600 (scaled)
    headRatio: 0.40,      // head diameter / total height
    shade: 0.18,          // flat shadow: darken this much, on the side away from light
    lightFrom: -1,        // -1 = light from the left, shadow on the right
  };
  g.CHAR_STYLE = STYLE;

  function darken(hex, k) {
    const n = parseInt(hex.slice(1), 16);
    const f = (c) => Math.max(0, Math.round(c * (1 - k)));
    return '#' + [(n >> 16) & 255, (n >> 8) & 255, n & 255].map(f).map((c) => c.toString(16).padStart(2, '0')).join('');
  }

  function face(exp, r, blink, talk, ink, sw) {
    const ex = r * 0.36, ey = -r * 0.05, er = r * 0.09;
    let eyes;
    if (blink) eyes = `<path d="M${-ex - er},${ey} h${er * 2} M${ex - er},${ey} h${er * 2}" stroke="${ink}" stroke-width="${sw}" stroke-linecap="round"/>`;
    else if (exp === 'happy') eyes = `<path d="M${-ex - er},${ey + er * 0.4} q${er},${-er * 1.6} ${er * 2},0 M${ex - er},${ey + er * 0.4} q${er},${-er * 1.6} ${er * 2},0" fill="none" stroke="${ink}" stroke-width="${sw}" stroke-linecap="round"/>`;
    else { const s = exp === 'surprised' ? 1.45 : 1; eyes = `<circle cx="${-ex}" cy="${ey}" r="${er * s}" fill="${ink}"/><circle cx="${ex}" cy="${ey}" r="${er * s}" fill="${ink}"/>`; }
    const by = ey - r * 0.27, bw = r * 0.2;
    const brow = {
      angry: `M${-ex - bw},${by - 6} L${-ex + bw},${by + 6} M${ex + bw},${by - 6} L${ex - bw},${by + 6}`,
      sad: `M${-ex - bw},${by + 6} L${-ex + bw},${by - 4} M${ex + bw},${by + 6} L${ex - bw},${by - 4}`,
      surprised: `M${-ex - bw},${by - 8} q${bw},-10 ${bw * 2},0 M${ex - bw},${by - 8} q${bw},-10 ${bw * 2},0`,
      thinking: `M${-ex - bw},${by} L${-ex + bw},${by} M${ex - bw},${by - 8} q${bw},-8 ${bw * 2},2`,
    }[exp];
    const my = r * 0.38, mw = r * 0.26;
    let mouth;
    if (talk > 0.05) mouth = `<ellipse cx="0" cy="${my}" rx="${mw * 0.6}" ry="${r * 0.04 + talk * r * 0.13}" fill="${ink}"/>`;
    else mouth = `<path d="${{
      happy: `M${-mw},${my - 4} q${mw},${r * 0.28} ${mw * 2},0`,
      sad: `M${-mw * 0.8},${my + 8} q${mw * 0.8},${-r * 0.2} ${mw * 1.6},0`,
      surprised: `M${-mw * 0.3},${my} a${mw * 0.3},${mw * 0.38} 0 1 0 ${mw * 0.6},0 a${mw * 0.3},${mw * 0.38} 0 1 0 ${-mw * 0.6},0`,
      angry: `M${-mw * 0.8},${my + 4} L${mw * 0.8},${my + 4}`,
      thinking: `M${-mw * 0.6},${my + 2} q${mw * 0.6},-6 ${mw * 1.2},4`,
    }[exp] || `M${-mw * 0.7},${my} q${mw * 0.7},${r * 0.1} ${mw * 1.4},0`}" fill="none" stroke="${ink}" stroke-width="${sw}" stroke-linecap="round"/>`;
    return eyes + (brow ? `<path d="${brow}" fill="none" stroke="${ink}" stroke-width="${sw * 0.8}" stroke-linecap="round"/>` : '') + mouth;
  }

  function limb(x1, y1, x2, y2, bend, color, w, ink, sw) {
    const mx = (x1 + x2) / 2 + bend, my = (y1 + y2) / 2;
    const d = `M${x1},${y1} Q${mx},${my} ${x2},${y2}`;
    return `<path d="${d}" fill="none" stroke="${ink}" stroke-width="${w + sw * 2}" stroke-linecap="round"/>` +
           `<path d="${d}" fill="none" stroke="${color}" stroke-width="${w}" stroke-linecap="round"/>`;
  }

  g.drawCharacter = function (spec, st = {}) {
    const H = spec.height || 600, k = H / 600, ink = STYLE.outline, sw = STYLE.stroke * k;
    const c = Object.assign({ skin: '#F2C9A0', hair: '#3B2A20', top: '#5B8E7D', bottom: '#2F4858', shoes: '#2B1B3D', accent: '#F4A259' }, spec.colors);
    const exp = st.expression || 'neutral', pose = st.pose || 'stand', ph = st.phase || 0, face1 = st.facing || 1;
    const r = (H * STYLE.headRatio) / 2, round = spec.build === 'round';
    const legH = H * 0.24, bodyH = H * 0.36, bw = (round ? 0.5 : 0.38) * H * 0.5;
    const hipY = -legH, neckY = hipY - bodyH, headY = neckY - r * 0.85;
    const bob = pose === 'walk' ? Math.abs(Math.sin(ph * Math.PI * 2)) * -8 * k : pose === 'jump' ? -40 * k : 0;
    const swing = pose === 'walk' ? Math.sin(ph * Math.PI * 2) : 0;
    const lw = 26 * k, aw = 20 * k, sh = STYLE.lightFrom > 0 ? -1 : 1;
    let s = `<g transform="translate(0,${bob}) scale(${face1},1)">`;
    // legs
    const lx = bw * 0.38;
    s += limb(-lx, hipY, -lx + swing * 40 * k, (pose === 'jump' ? -20 * k : 0), 0, c.bottom, lw, ink, sw);
    s += limb(lx, hipY, lx - swing * 40 * k, (pose === 'jump' ? -20 * k : 0), 0, c.bottom, lw, ink, sw);
    for (const fx of [-lx + swing * 40 * k, lx - swing * 40 * k])
      s += `<ellipse cx="${fx + 10 * k}" cy="${(pose === 'jump' ? -20 * k : 0)}" rx="${22 * k}" ry="${11 * k}" fill="${c.shoes}" stroke="${ink}" stroke-width="${sw}"/>`;
    // body (bean) + flat shadow side
    const body = `M${-bw},${hipY} C${-bw * 1.08},${neckY + bodyH * 0.25} ${-bw * 0.7},${neckY} 0,${neckY} C${bw * 0.7},${neckY} ${bw * 1.08},${neckY + bodyH * 0.25} ${bw},${hipY} Z`;
    s += `<defs><clipPath id="b${spec.name}"><path d="${body}"/></clipPath></defs>`;
    s += `<path d="${body}" fill="${c.top}"/>`;
    s += `<rect x="${sh > 0 ? bw * 0.25 : -bw * 1.2}" y="${neckY}" width="${bw}" height="${bodyH}" fill="${darken(c.top, STYLE.shade)}" clip-path="url(#b${spec.name})"/>`;
    s += `<path d="${body}" fill="none" stroke="${ink}" stroke-width="${sw}" stroke-linejoin="round"/>`;
    // arms
    const sy = neckY + bodyH * 0.18, ax = bw * 0.92;
    let L = [-ax - 30 * k - swing * 30 * k, hipY + 10 * k], R = [ax + 30 * k + swing * 30 * k, hipY + 10 * k];
    if (pose === 'point') R = [ax + 150 * k, sy - 20 * k];
    if (pose === 'wave') R = [ax + 60 * k + Math.sin(ph * Math.PI * 4) * 30 * k, sy - 150 * k];
    if (pose === 'jump') { L = [-ax - 70 * k, sy - 110 * k]; R = [ax + 70 * k, sy - 110 * k]; }
    if (exp === 'thinking' && pose === 'stand') R = [r * 0.2, headY + r * 0.75];
    s += limb(-ax, sy, L[0], L[1], -20 * k, c.top, aw, ink, sw) + limb(ax, sy, R[0], R[1], 20 * k, c.top, aw, ink, sw);
    for (const [hx, hy] of [L, R]) s += `<circle cx="${hx}" cy="${hy}" r="${15 * k}" fill="${c.skin}" stroke="${ink}" stroke-width="${sw}"/>`;
    // head
    s += `<g transform="translate(0,${headY})">`;
    if (spec.hair === 'long' || spec.hair === 'scarf') s += `<path d="M${-r * 1.05},${-r * 0.1} Q${-r * 1.2},${r * 1.4} ${-r * 0.5},${r * 1.3} L${r * 0.5},${r * 1.3} Q${r * 1.2},${r * 1.4} ${r * 1.05},${-r * 0.1} Z" fill="${spec.hair === 'scarf' ? c.accent : c.hair}" stroke="${ink}" stroke-width="${sw}"/>`;
    // flat shadow crescent: dark head, then the skin circle shifted toward the light, clipped to the head
    s += `<defs><clipPath id="h${spec.name}"><circle r="${r}"/></clipPath></defs>`;
    s += `<circle r="${r}" fill="${darken(c.skin, STYLE.shade * 0.7)}"/>`;
    s += `<circle cx="${-r * 0.18 * sh}" r="${r}" fill="${c.skin}" clip-path="url(#h${spec.name})"/>`;
    s += `<circle r="${r}" fill="none" stroke="${ink}" stroke-width="${sw}"/>`;
    if (spec.hair === 'short') s += `<path d="M${-r * 0.98},${-r * 0.15} Q${-r * 0.9},${-r * 1.15} 0,${-r * 1.02} Q${r * 0.9},${-r * 1.15} ${r * 0.98},${-r * 0.15} Q${r * 0.5},${-r * 0.55} 0,${-r * 0.5} Q${-r * 0.5},${-r * 0.55} ${-r * 0.98},${-r * 0.15} Z" fill="${c.hair}" stroke="${ink}" stroke-width="${sw}" stroke-linejoin="round"/>`;
    if (spec.hair === 'cap') { const cy = -r * 0.42, hw = Math.sqrt(r * r - cy * cy);   // brim sits above the brows
      s += `<path d="M${-hw},${cy} A${r},${r} 0 0 1 ${hw},${cy} L${r * 1.45},${cy} L${r * 1.4},${cy + r * 0.13} L${-hw},${cy + r * 0.13} Z" fill="${c.accent}" stroke="${ink}" stroke-width="${sw}" stroke-linejoin="round"/>`; }
    if (spec.hair === 'scarf') s += `<path d="M${-r * 1.02},${-r * 0.05} A${r * 1.02},${r * 1.05} 0 0 1 ${r * 1.02},${-r * 0.05} Q0,${-r * 0.45} ${-r * 1.02},${-r * 0.05} Z" fill="${c.accent}" stroke="${ink}" stroke-width="${sw}"/>`;
    s += face(exp, r, st.blink, st.talk || 0, ink, sw * 0.9);
    s += `</g></g>`;
    return s;
  };
})(window);
