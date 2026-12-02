// The rendered tier of /idleflow:unslopify. One expression, evaluated inside a loaded page by a
// browser tool; it changes nothing on the page and returns the measures procedures/slop.md names,
// with `flags`: the catalogue patterns the measures show, each with its evidence.
(() => {
  const W = innerWidth, VH = innerHeight;
  const flags = [];
  const flag = (id, evidence) => flags.push({ id, evidence });
  const css = (el) => getComputedStyle(el);
  const visible = (el) => {
    const r = el.getBoundingClientRect(), s = css(el);
    return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none';
  };
  // any computed colour (rgb, oklch, oklab, lab, color()) as sRGB: painted on one canvas pixel and read
  // back; null when the browser cannot paint it
  const probe = document.createElement('canvas').getContext('2d', { willReadFrequently: true });
  const seen = new Map();
  const rgba = (c) => {
    if (!c) return null;
    if (seen.has(c)) return seen.get(c);
    let out = null;
    const m = c.match(/^rgba?\(([^)]+)\)$/);
    if (m) {
      const p = m[1].split(/[ ,/]+/).filter(Boolean).map(parseFloat);
      out = { r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1 };
    } else if (probe) {
      probe.clearRect(0, 0, 1, 1); probe.fillStyle = '#010203'; probe.fillStyle = c;
      if (probe.fillStyle !== '#010203') {
        probe.fillRect(0, 0, 1, 1);
        const d = probe.getImageData(0, 0, 1, 1).data;
        out = { r: d[0], g: d[1], b: d[2], a: d[3] / 255 };
      }
    }
    seen.set(c, out); return out;
  };
  const lum = ({ r, g, b }) => {
    const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b);
  };
  const ratio = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); };
  // paint order, as CSS stacks boxes: under the nearest common ancestor, the box that is or sits in the
  // higher layer (z-index, then positioned over in-flow) paints over the other, and between equals the
  // later one in the document does; an ancestor paints under what it holds, but for a negative z-index
  const memo = (f) => { const m = new Map(); return (e) => { if (!m.has(e)) m.set(e, f(e)); return m.get(e); }; };
  const set = (v) => !!v && v !== 'none';
  // z-index counts on a positioned box and on a flex or grid item, and on no other
  const zOf = memo((e) => {
    const s = css(e);
    if (s.zIndex === 'auto') return null;
    const item = e.parentElement && /flex|grid/.test(css(e.parentElement).display);
    if (s.position === 'static' && !item) return null;
    return parseInt(s.zIndex, 10) || 0;
  });
  // whether a box starts a stacking context of its own
  const stacks = memo((e) => {
    const s = css(e);
    if (s.position === 'fixed' || s.position === 'sticky') return true;
    if (zOf(e) !== null) return true;
    if (parseFloat(s.opacity) < 1) return true;
    if (set(s.transform) || set(s.filter) || set(s.perspective) || set(s.backdropFilter)) return true;
    if (set(s.clipPath) || set(s.maskImage)) return true;
    if (s.isolation === 'isolate' || s.mixBlendMode !== 'normal') return true;
    if (/paint|strict|content/.test(s.contain || '') || /size/.test(s.containerType || '')) return true;
    return /opacity|transform|filter|perspective|clip-path|mask|isolation|mix-blend|z-index|position/.test(s.willChange || '');
  });
  // the layer a branch below the common ancestor paints in: that of its first box that starts a stacking
  // context, as a z-index lower in a branch of positioned boxes without one still counts outside them
  const layer = (path) => {
    let positioned = false;
    for (const e of path) {
      if (stacks(e)) return { z: zOf(e) || 0, positioned: true };
      if (css(e).position !== 'static') positioned = true;
    }
    return { z: 0, positioned };
  };
  const chain = memo((e) => (e.parentElement ? [...chain(e.parentElement), e] : [e]));
  // a box under a negative z-index leaves an ancestor that is no stacking context and paints under it
  const sinksUnder = (ancestor, path) => !stacks(ancestor) && layer(path).z < 0;
  // whether box a paints before (under) box b
  const beneath = (a, b) => {
    const ca = chain(a), cb = chain(b);
    let i = 0;
    while (i < ca.length && i < cb.length && ca[i] === cb[i]) i++;
    if (i === ca.length) return !sinksUnder(a, cb.slice(i));
    if (i === cb.length) return sinksUnder(b, ca.slice(i));
    const la = layer(ca.slice(i)), lb = layer(cb.slice(i));
    if (la.z !== lb.z) return la.z < lb.z;
    if (la.positioned !== lb.positioned) return lb.positioned;
    return !!(ca[i].compareDocumentPosition(cb[i]) & Node.DOCUMENT_POSITION_FOLLOWING);
  };
  // a box nobody sees: it or a box holding it is at opacity 0 or skipped from rendering (its own
  // visibility is visible()'s, as a child can make itself visible again under a hidden box)
  const unseen = memo((e) => {
    const s = css(e);
    if (parseFloat(s.opacity) === 0 || s.contentVisibility === 'hidden') return true;
    return e.parentElement ? unseen(e.parentElement) : false;
  });
  // the part of the page a box can paint in: what every box holding it that hides its overflow leaves;
  // a box that scrolls holds all it scrolls through, as the screenshot of a scrolled page shows it
  const everywhere = { left: -Infinity, top: -Infinity, right: Infinity, bottom: Infinity };
  const clipOf = memo((e) => {
    // an absolutely or fixed placed box is clipped from its containing block up (none for a fixed box
    // that the viewport holds)
    const placed = /absolute|fixed/.test(css(e).position);
    const p = placed ? e.offsetParent : e.parentElement;
    if (!p || p === document.body || p === document.documentElement) return everywhere;
    const outer = clipOf(p), s = css(p), r = p.getBoundingClientRect();
    const hides = (o) => o === 'hidden' || o === 'clip';
    let { left, right, top, bottom } = outer;
    if (hides(s.overflowX)) {
      left = Math.max(left, r.left); right = Math.min(right, r.right);
    } else if (s.overflowX !== 'visible') {
      const start = r.left + p.clientLeft - p.scrollLeft;
      left = Math.max(left, start); right = Math.min(right, start + p.scrollWidth);
    }
    if (hides(s.overflowY)) {
      top = Math.max(top, r.top); bottom = Math.min(bottom, r.bottom);
    } else if (s.overflowY !== 'visible') {
      const start = r.top + p.clientTop - p.scrollTop;
      top = Math.max(top, start); bottom = Math.min(bottom, start + p.scrollHeight);
    }
    return { left, right, top, bottom };
  });
  const isMedia = (e) => /^(IMG|VIDEO|CANVAS)$/.test(e.tagName);
  // a painter's colour; null for a picture or gradient, or a colour this browser cannot resolve, both
  // judged on the screenshot
  const surface = (e) => {
    const s = css(e);
    if (isMedia(e) || s.backgroundImage !== 'none') return null;
    return rgba(s.backgroundColor);
  };
  // the canvas under everything: the root's background, or the body's when the root has none, as CSS
  // carries it to the whole page
  const html = document.documentElement;
  const rootPaints = css(html).backgroundImage !== 'none' || (rgba(css(html).backgroundColor) || { a: 1 }).a > 0;
  const canvasEl = rootPaints ? html : document.body;
  const canvas = (() => {
    if (css(canvasEl).backgroundImage !== 'none') return null;
    const c = rgba(css(canvasEl).backgroundColor);
    if (!c) return null;
    return c.a > 0.5 ? c : { r: 255, g: 255, b: 255, a: 1 };
  })();
  // every box that paints a surface text can sit on, with the part of the page it shows in: an opaque
  // colour, an image or gradient, or media
  const paints = (e) => {
    if (e === canvasEl || e === html || !visible(e) || unseen(e)) return false;
    if (isMedia(e) || css(e).backgroundImage !== 'none') return true;
    const c = rgba(css(e).backgroundColor);
    return !c || c.a > 0.5;
  };
  const painters = [];
  for (const e of document.querySelectorAll('*')) {
    if (!paints(e)) continue;
    const r = e.getBoundingClientRect(), c = clipOf(e);
    const shows = { left: Math.max(r.left, c.left), top: Math.max(r.top, c.top), right: Math.min(r.right, c.right), bottom: Math.min(r.bottom, c.bottom) };
    if (shows.right > shows.left && shows.bottom > shows.top) painters.push({ e, shows });
  }
  const covers = (b, x, y) => b.left <= x && x <= b.right && b.top <= y && y <= b.bottom;
  // a painter is under an element's text when it is the element, a box inside it at a negative z-index,
  // or any other box that paints before the element
  const underText = (e, el) => {
    if (e === el) return true;
    if (el.contains(e)) return layer(chain(e).slice(chain(el).length)).z < 0;
    return beneath(e, el);
  };
  // the surface painted under an element's own text: the topmost painter under it at the middle of its
  // first line of text, wherever that painter sits in the tree, else the canvas
  const bgOf = (el) => {
    const t = [...el.childNodes].find((n) => n.nodeType === 3 && n.textContent.trim());
    const range = document.createRange(); range.selectNodeContents(t);
    const r = range.getClientRects()[0] || el.getBoundingClientRect();
    const x = r.left + r.width / 2, y = r.top + r.height / 2;
    let top = null;
    for (const { e, shows } of painters) {
      if (!covers(shows, x, y) || !underText(e, el)) continue;
      if (!top || beneath(top, e)) top = e;
    }
    return top ? surface(top) : canvas;
  };
  const hue = ({ r, g, b }) => {
    r /= 255; g /= 255; b /= 255;
    const mx = Math.max(r, g, b), mn = Math.min(r, g, b), d = mx - mn, l = (mx + mn) / 2;
    if (d === 0) return { h: 0, s: 0, l };
    const s = l > 0.5 ? d / (2 - mx - mn) : d / (mx + mn);
    let h = mx === r ? (g - b) / d + (g < b ? 6 : 0) : mx === g ? (b - r) / d + 2 : (r - g) / d + 4;
    return { h: h * 60, s, l };
  };

  // the part of the page measured: the elements marked data-slop-scope (a preview's product screens,
  // say, without the documentation around them), or the whole page when none is marked
  const marked = [...document.querySelectorAll('[data-slop-scope]')], scopes = marked.filter(visible);
  const inScope = (el) => !marked.length || scopes.some((sc) => sc.contains(el));

  // text: every visible element that holds its own text, less text a closed or scrolled-away box clips out
  const shown = (el) => {
    const r = el.getBoundingClientRect(), c = clipOf(el);
    return Math.min(r.right, c.right) > Math.max(r.left, c.left) && Math.min(r.bottom, c.bottom) > Math.max(r.top, c.top);
  };
  const texts = [...document.body.querySelectorAll('*')].filter((el) =>
    [...el.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim()) && visible(el) && inScope(el) && shown(el));
  const bodySize = (() => {
    const sizes = texts.filter((el) => el.tagName === 'P').map((el) => parseFloat(css(el).fontSize));
    if (!sizes.length) return parseFloat(css(document.body).fontSize);
    sizes.sort((a, b) => a - b); return sizes[Math.floor(sizes.length / 2)];
  })();

  let lowContrast = 0, tiny = 0, hidden = 0; const lowSamples = [];
  const bands = {}; const hues = new Set();
  for (const el of texts) {
    const s = css(el), size = parseFloat(s.fontSize), bold = parseInt(s.fontWeight, 10) >= 700;
    const own = [...el.childNodes].filter((n) => n.nodeType === 3).map((n) => n.textContent).join(' ').trim();
    if (parseFloat(s.opacity) === 0) { hidden++; continue; }
    if (size < 12) tiny++;
    const fg = rgba(s.color), bg = bgOf(el);
    if (fg && bg) {
      const need = size >= 24 || (bold && size >= 18.66) ? 3 : 4.5, got = ratio(fg, bg);
      if (got < need) { lowContrast++; if (lowSamples.length < 5) lowSamples.push(`${own.slice(0, 40)} (${got.toFixed(2)}:1, needs ${need}:1)`); }
      const h = hue(fg); if (h.s > 0.4 && h.l > 0.2 && h.l < 0.85) hues.add(Math.floor(h.h / 30));
    }
    const top = el.getBoundingClientRect().top + scrollY, band = Math.floor(top / VH);
    // a screen height of words, counted in each marked part on its own
    const key = `${scopes.findIndex((sc) => sc.contains(el))}:${band}`;
    bands[key] = (bands[key] || 0) + own.split(/\s+/).filter(Boolean).length;
  }
  if (lowContrast) flag('low-contrast', `${lowContrast} text elements under their contrast threshold: ${lowSamples.join('; ')}`);
  if (tiny > 3) flag('tiny-text', `${tiny} text elements under 12px`);
  if (hidden) flag('broken-basics', `${hidden} text elements still at opacity 0 after load`);
  const maxWords = Math.max(0, ...Object.values(bands));
  if (maxWords > 120) flag('text-wall', `${maxWords} words in one screen height`);
  if (hues.size > 4) flag('hue-clash', `${hues.size} distinct saturated text hues`);

  // hierarchy: rendered heading sizes against the body size
  const hs = {};
  for (const t of ['H1', 'H2', 'H3']) {
    const el = [...document.querySelectorAll(t)].find((e) => visible(e) && inScope(e));
    if (el) hs[t] = parseFloat(css(el).fontSize);
  }
  const largest = Math.max(0, ...Object.values(hs));
  if (largest && largest < bodySize * 1.6) flag('flat-hierarchy', `largest heading ${largest}px against ${bodySize}px body text`);
  if (hs.H2 && hs.H3 && Math.abs(hs.H2 - hs.H3) / hs.H2 < 0.1) flag('flat-hierarchy', `h2 ${hs.H2}px and h3 ${hs.H3}px read as one level`);

  // images: share of the page area that is a picture, video or canvas
  const scopeRects = scopes.map((sc) => sc.getBoundingClientRect());
  const pageArea = Math.max(1, marked.length ? scopeRects.reduce((a, r) => a + r.width * r.height, 0) : document.documentElement.scrollWidth * document.documentElement.scrollHeight);
  // the height the marked parts cover together: screens side by side count once, and what lies
  // between parts stacked one under another not at all
  const heightCoveredBy = (rects) => {
    let end = -Infinity, sum = 0;
    for (const r of [...rects].sort((x, y) => x.top - y.top)) {
      const from = Math.max(end, r.top);
      if (r.bottom > from) sum += r.bottom - from;
      end = Math.max(end, r.bottom);
    }
    return sum;
  };
  const pageHeight = marked.length ? heightCoveredBy(scopeRects) : document.documentElement.scrollHeight;
  let imgArea = 0, broken = 0;
  for (const el of document.querySelectorAll('img, picture, video, canvas, svg')) {
    if (!visible(el) || !inScope(el)) continue;
    const r = el.getBoundingClientRect();
    if (el.tagName === 'IMG' && el.complete && el.naturalWidth === 0) broken++;
    if (r.width >= 64 && r.height >= 64) imgArea += r.width * r.height;
  }
  const imageShare = imgArea / pageArea;
  if (imageShare < 0.02 && pageHeight > VH * 2) flag('no-images', `pictures cover ${(imageShare * 100).toFixed(1)}% of ${marked.length ? 'the measured part' : 'a page'} ${Math.round(pageHeight / VH)} screens long`);
  if (broken) flag('broken-basics', `${broken} images failed to load`);

  // basics
  if (!marked.length && document.documentElement.scrollWidth > W + 1) flag('broken-basics', `the page scrolls sideways: ${document.documentElement.scrollWidth}px wide in a ${W}px window`);
  for (const sc of scopes) if (sc.scrollWidth > sc.clientWidth + 1) flag('broken-basics', `a measured part scrolls sideways: ${sc.scrollWidth}px of content in ${sc.clientWidth}px`);
  const small = [...document.querySelectorAll('a, button, input, select, textarea, [role=button]')]
    .filter((el) => visible(el) && inScope(el))
    // a link inside a sentence is exempt from the target size, as WCAG 2.5.8 says
    .filter((el) => !(el.tagName === 'A' && css(el).display === 'inline' && el.parentElement && el.parentElement.textContent.trim().length > el.textContent.trim().length))
    .filter((el) => { const r = el.getBoundingClientRect(); return r.width < 24 || r.height < 24; }).length;
  if (small > 2) flag('broken-basics', `${small} controls smaller than 24px`);

  // boxes inside boxes: a bordered or filled rounded box holding another
  const isBox = (el) => {
    const s = css(el); if (parseFloat(s.borderTopLeftRadius) <= 0) return false;
    const filled = (rgba(s.backgroundColor) || { a: 0 }).a > 0.05, bordered = parseFloat(s.borderTopWidth) > 0 || parseFloat(s.borderLeftWidth) > 0;
    return (filled || bordered) && visible(el) && inScope(el) && el.getBoundingClientRect().width > 120;
  };
  const boxes = [...document.body.querySelectorAll('div, section, article, li, aside')].filter(isBox);
  const nested = boxes.filter((b) => boxes.some((o) => o !== b && b.contains(o))).length;
  if (nested >= 3) flag('box-everything', `${nested} rounded boxes that hold another rounded box`);

  // sections: their sequence and their rhythm
  // in each marked part on its own, or in the page; a part's sections are those of its main when it has one
  const roots = marked.length ? scopes.map((sc) => sc.querySelector('main') || sc) : [document.querySelector('main') || document.body];
  const kind = (el, i) => {
    if (i === 0 && el.querySelector('h1')) return 'hero';
    if (el.tagName === 'FOOTER' || el.querySelector('footer')) return 'footer';
    const kids = [...el.querySelectorAll('*')].filter((k) => k.parentElement && k.parentElement.children.length >= 3 && isBox(k));
    const counts = new Map();
    for (const k of kids) counts.set(k.parentElement, (counts.get(k.parentElement) || 0) + 1);
    const best = counts.size ? Math.max(...counts.values()) : 0;
    const text = el.textContent;
    if (best >= 2 && /[$€£¥₹]\s?\d/.test(text)) return 'pricing';
    if (best >= 3) return `cards-${best}`;
    if (el.querySelectorAll('h1, h2, h3').length <= 2 && el.querySelector('a, button') && text.trim().split(/\s+/).length < 40) return 'cta';
    return 'section';
  };
  const sequences = [], gapsAll = [];
  for (const root of roots) {
    const sections = [...root.children].filter((el) => visible(el) && el.getBoundingClientRect().height > 80);
    const sequence = sections.map(kind);
    sequences.push(sequence);
    if (sequence[0] === 'hero' && sequence.some((k) => /^cards-3$/.test(k)) && /^(cta|footer)$/.test(sequence[sequence.length - 1] || ''))
      flag('template-sequence', sequence.join(' > '));
    const gaps = [];
    for (let i = 1; i < sections.length; i++) gaps.push(sections[i].getBoundingClientRect().top - sections[i - 1].getBoundingClientRect().bottom);
    gapsAll.push(gaps.map(Math.round));
    const heights = sections.map((el) => el.getBoundingClientRect().height);
    if (heights.length >= 4) {
      const mean = heights.reduce((x, y) => x + y, 0) / heights.length;
      const sd = Math.sqrt(heights.reduce((x, y) => x + (y - mean) ** 2, 0) / heights.length);
      if (mean > 0 && sd / mean < 0.15) flag('same-rhythm', `${heights.length} sections within 15% of one height (${Math.round(mean)}px)`);
    }
  }

  // one hard offset shadow (no blur, 2px or more of offset, mostly opaque) on boxes of three kinds or more
  const hardKey = (sh) => {
    if (!sh || sh === 'none') return null;
    for (const layer of sh.split(/,(?![^(]*\))/)) {
      if (/inset/.test(layer)) continue;
      const col = (layer.match(/(rgba?|oklch|oklab|lab|color)\([^)]*\)|#[0-9a-f]+/i) || [''])[0];
      const n = layer.replace(col, '').trim().split(/\s+/).map(parseFloat);
      if (n.length < 3 || n[2] !== 0 || (n[3] || 0) < 0 || Math.max(Math.abs(n[0]), Math.abs(n[1])) < 2) continue;
      const c = rgba(col); if (c && c.a <= 0.5) continue;
      return `${n[0]},${n[1]},${col}`;
    }
    return null;
  };
  const roleOf = (el, r) => {
    if (el.matches('button, a, input, select, [role=button]')) return 'control';
    if (r.width >= W * 0.9) return 'band';
    if (/inline/.test(css(el).display) && r.height < 40) return 'chip';
    if (r.width >= 200) return 'container';
    return 'other';
  };
  const kit = new Map(); let framed = 0, keylined = 0;
  for (const el of document.body.querySelectorAll('*')) {
    if (!visible(el) || !inScope(el)) continue;
    const s = css(el), key = hardKey(s.boxShadow);
    if (key || parseFloat(s.borderTopWidth) >= 1 || s.boxShadow !== 'none') framed++;
    // a thick dark keyline: 2px or more, near black or the text's own colour
    if (parseFloat(s.borderTopWidth) >= 2 && s.borderTopStyle !== 'none') {
      const bc = rgba(s.borderTopColor);
      if (bc && bc.a > 0.5 && (lum(bc) < 0.05 || s.borderTopColor === s.color)) keylined++;
    }
    if (!key) continue;
    const k = kit.get(key) || { n: 0, roles: new Set() };
    k.n++; k.roles.add(roleOf(el, el.getBoundingClientRect())); kit.set(key, k);
  }
  const [topKey, top] = [...kit.entries()].sort((a, b) => b[1].n - a[1].n)[0] || [];
  if (top && top.n >= 6 && [...top.roles].filter((r) => r !== 'other').length >= 3 && framed && (top.n / framed >= 0.5 || keylined / framed >= 0.5)) {
    flag('hard-shadow-kit', `one hard shadow (${topKey}) on ${top.n} of ${framed} framed elements, as ${[...top.roles].join(', ')}; ${keylined} with thick dark keylines`);
  }

  const fontOf = (sel) => { const el = [...document.querySelectorAll(sel)].find((e) => visible(e) && inScope(e)); return el ? css(el).fontFamily : null; };
  return {
    url: location.href, width: W, height: VH, scoped: scopes.length,
    fonts: { heading: fontOf('h1, h2'), body: fontOf('p') || css(document.body).fontFamily, families: [...new Set(texts.map((el) => css(el).fontFamily.split(',')[0].trim()))].length },
    body_px: bodySize, headings_px: hs, image_share: Number(imageShare.toFixed(3)), words_max_per_screen: maxWords,
    // one sequence for the page, or one per marked part when the page marks any
    sections: marked.length ? sequences : sequences[0], section_gaps_px: marked.length ? gapsAll : gapsAll[0],
    flags,
  };
})()
