// Minimal local renderer for .dc.html artboards: evaluates the component logic and fills the template.
// Usage: node preview.js <in.dc.html> <out.html> [propsJson] [stateJson]
const fs = require('fs');
const [, , inp, outp, propsJson, stateJson] = process.argv;
const src = fs.readFileSync(inp, 'utf8');
const tpl = src.split('<x-dc>')[1].split('</x-dc>')[0];
const helmet = (tpl.match(/<helmet>([\s\S]*?)<\/helmet>/) || [, ''])[1];
let body = tpl.replace(/<helmet>[\s\S]*?<\/helmet>/, '');
const code = src.split('data-dc-script')[1].split('>').slice(1).join('>').split('</script>')[0];
class DCLogic { constructor() { this.props = {}; this.state = null; } setState() {} }
const Component = new Function('DCLogic', code + '\nreturn Component;')(DCLogic);
const comp = new Component();
comp.props = propsJson ? JSON.parse(propsJson) : {};
comp.state = stateJson ? JSON.parse(stateJson) : null;
const vals = comp.renderVals();
const look = (scope, path) => path.trim().split('.').reduce((o, k) => (o == null ? undefined : o[k]), scope);
function findBlock(s, tag, from) {
  const open = '<' + tag, close = '</' + tag + '>';
  const start = s.indexOf(open, from);
  if (start < 0) return null;
  const headEnd = s.indexOf('>', start);
  let depth = 1, i = headEnd + 1;
  while (depth > 0) {
    const no = s.indexOf(open, i), nc = s.indexOf(close, i);
    if (nc < 0) throw new Error('unclosed ' + tag);
    if (no >= 0 && no < nc) { depth++; i = no + open.length; } else { depth--; i = nc + close.length; }
  }
  return { start, headEnd, end: i, head: s.slice(start, headEnd + 1), inner: s.slice(headEnd + 1, i - close.length) };
}
function render(s, scope) {
  for (;;) {
    const f = findBlock(s, 'sc-for', 0), c = findBlock(s, 'sc-if', 0);
    let b = null, kind = '';
    if (f && (!c || f.start < c.start)) { b = f; kind = 'for'; } else if (c) { b = c; kind = 'if'; }
    if (!b) break;
    let rep = '';
    if (kind === 'for') {
      const list = look(scope, b.head.match(/list="\{\{([^}]+)\}\}"/)[1]) || [];
      const as = b.head.match(/as="([^"]+)"/)[1];
      rep = list.map(item => render(b.inner, Object.assign({}, scope, { [as]: item }))).join('');
    } else {
      rep = look(scope, b.head.match(/value="\{\{([^}]+)\}\}"/)[1]) ? render(b.inner, scope) : '';
    }
    s = s.slice(0, b.start) + rep + s.slice(b.end);
  }
  return s.replace(/\{\{([^}]+)\}\}/g, (m, p) => {
    const v = look(scope, p);
    return v == null || typeof v === 'function' ? '' : String(v);
  });
}
fs.writeFileSync(outp, '<!doctype html><html><head><meta charset="utf-8">' + helmet + '</head><body>' + render(body, vals) + '</body></html>');
