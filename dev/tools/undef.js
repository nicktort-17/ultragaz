// Статическая проверка без запуска игры: имена, которые используются, но нигде не объявлены.
//   node --expose-internals dev/tools/undef.js   (разбирает скрипт из index.html встроенным в Node acorn, ~1 с)
const fs = require('fs'), path = require('path');
const acorn = require('internal/deps/acorn/acorn/dist/acorn');
const html = fs.readFileSync(path.join(__dirname, '../../index.html'), 'utf8');
const m = [...html.matchAll(/<script(?![^>]*src)[^>]*>([\s\S]*?)<\/script>/g)].map(x => [x[1], html.slice(0, x.index).split('\n').length]);
const KNOWN = new Set(('window document location localStorage navigator console Math JSON Date Array Object String Number Boolean Map Set WeakMap Promise Float32Array Uint8Array Uint16Array Uint32Array Int32Array Uint8ClampedArray setTimeout clearTimeout setInterval clearInterval requestAnimationFrame cancelAnimationFrame performance THREE Error RegExp isNaN isFinite parseInt parseFloat Infinity NaN undefined arguments innerWidth innerHeight devicePixelRatio Image Audio AudioContext fetch URL URLSearchParams confirm alert Symbol crypto TextEncoder TextDecoder WebSocket Blob FileReader atob btoa encodeURIComponent decodeURIComponent addEventListener matchMedia getComputedStyle history screen globalThis queueMicrotask CustomEvent Event KeyboardEvent HTMLElement mqtt Int16Array Float64Array DataView ArrayBuffer Intl structuredClone ResizeObserver self top').split(' '));
for (const [src, line0] of m) {
  const ast = acorn.parse(src, { ecmaVersion: 'latest', locations: true, sourceType: 'script' });
  const pat = (n, f) => { if (!n) return; if (n.type === 'Identifier') f(n.name); else if (n.type === 'ObjectPattern') n.properties.forEach(p => pat(p.value || p.argument, f)); else if (n.type === 'ArrayPattern') n.elements.forEach(e => pat(e, f)); else if (n.type === 'AssignmentPattern') pat(n.left, f); else if (n.type === 'RestElement') pat(n.argument, f) };
  const bad = new Map();
  const kids = n => { const r = []; for (const k in n) { if (k === 'type' || k === 'loc' || k === 'start' || k === 'end') continue; const v = n[k]; if (Array.isArray(v)) r.push(...v.filter(x => x && x.type)); else if (v && v.type) r.push(v) } return r };
  const isFn = n => /Function/.test(n.type);
  const declare = (n, S) => { // объявления внутри функции (включая блоки — с запасом)
    for (const c of kids(n)) { if (c.type === 'FunctionDeclaration' || c.type === 'ClassDeclaration') S.add(c.id.name); if (c.type === 'VariableDeclarator') pat(c.id, x => S.add(x)); if (c.type === 'CatchClause' && c.param) pat(c.param, x => S.add(x)); if (!isFn(c)) declare(c, S) } };
  const walk = (n, sc) => {
    if (isFn(n)) { const S = new Set(['arguments']); n.params.forEach(p => pat(p, x => S.add(x))); if (n.id) S.add(n.id.name); declare(n, S); sc = [...sc, S] }
    if (n.type === 'Identifier') { if (!KNOWN.has(n.name) && !sc.some(s => s.has(n.name))) { const k = n.name; if (!bad.has(k)) bad.set(k, n.loc.start.line + line0 - 1) } return }
    if (n.type === 'MemberExpression') { walk(n.object, sc); if (n.computed) walk(n.property, sc); return }
    if (n.type === 'Property') { if (n.computed) walk(n.key, sc); walk(n.value, sc); return }
    if (/MethodDefinition|PropertyDefinition/.test(n.type)) { if (n.value) walk(n.value, sc); return }
    if (/LabeledStatement/.test(n.type)) { walk(n.body, sc); return } if (/BreakStatement|ContinueStatement/.test(n.type)) return;
    for (const c of kids(n)) walk(c, sc) };
  const G = new Set(); declare(ast, G); walk(ast, [G]);
  console.log(bad.size ? 'НЕ ОБЪЯВЛЕНО:' : 'все имена объявлены'); for (const [k, l] of bad) console.log('  ' + k + '  index.html:' + l);
}
