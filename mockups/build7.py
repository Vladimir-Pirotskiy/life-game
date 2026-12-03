import os, json
here = os.path.dirname(os.path.abspath(__file__))
out = os.path.join(here, 'canvas', 'project')
html = r"""<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<title>Игра в терминале — пончик</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;700&amp;display=swap">
<style>
body{margin:0}
button:focus-visible{outline:2px solid #E8E2D2;outline-offset:2px}
.k:hover{border-color:#A39C8A !important}
@keyframes roll{from{transform:translateY(0)}to{transform:translateY(-17820px)}}
.roll{animation:roll 3.6s steps(36) infinite}
@media (prefers-reduced-motion: reduce){.roll{animation:none}}
</style>
</helmet>
<div style="width: 900px; height: 844px; box-sizing: border-box; display: flex; flex-direction: column; background: #0E0E10; color: #E8E2D2; font-family: 'JetBrains Mono', ui-monospace, monospace; font-size: 15px; line-height: 1.5">
<div style="flex: none; padding: 10px 20px; border-bottom: 1px solid #2A2A2E; color: #9C9A94; font-size: 13px; text-align: center">{{t.win}}</div>
<div style="flex: 1; min-height: 0; padding: 16px 24px; display: flex; flex-direction: column">
<div style="white-space: pre"><span style="color: #9C9A94">~ $</span> life donut</div>
<div aria-hidden="true" style="position: relative; width: 486px; height: 495px; align-self: center; margin: 12px 0; overflow: hidden">
<div class="roll" style="position: absolute; left: 0; top: 0; width: 486px; height: 17820px">
<sc-for list="{{ frames }}" as="f" hint-placeholder-count="36"><div style="position: absolute; left: 0; top: {{f.top}}; width: 486px; height: 495px">
<sc-for list="{{ f.layers }}" as="l" hint-placeholder-count="4"><pre style="position: absolute; left: 0; top: 0; margin: 0; font-family: inherit; font-size: 15px; font-weight: 700; line-height: 22.5px; color: {{l.color}}">{{l.text}}</pre></sc-for>
</div></sc-for>
</div>
</div>
<div style="margin-top: auto; display: flex; flex-direction: column; gap: 10px; padding-top: 12px; border-top: 1px solid #2A2A2E">
<div style="display: flex; flex-wrap: wrap; align-items: center; gap: 8px"><span style="color: #9C9A94">{{t.pal}}</span>
<sc-for list="{{ pals }}" as="p" hint-placeholder-count="4"><button type="button" class="k" onClick="{{ p.pick }}" aria-pressed="{{ p.on }}" style="min-height: 44px; padding: 0 12px; border: 1px solid {{p.border}}; background: transparent; color: #E8E2D2; font-family: inherit; font-size: 14px; font-weight: {{p.weight}}; display: flex; align-items: center; gap: 8px; cursor: pointer"><span aria-hidden="true" style="display: flex"><span style="width: 8px; height: 14px; background: {{p.c0}}"></span><span style="width: 8px; height: 14px; background: {{p.c1}}"></span><span style="width: 8px; height: 14px; background: {{p.c2}}"></span><span style="width: 8px; height: 14px; background: {{p.c3}}"></span></span>{{p.label}}</button></sc-for>
</div>
<div style="color: #9C9A94">{{t.credit}}</div>
</div>
</div>
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{"lang":{"editor":"enum","options":["Русский","English"],"default":"Русский"},"$preview":{"width":900,"height":844}}'>
class Component extends DCLogic {
build() {
if (this._fr) return this._fr;
var W = 54, H = 22, N = 36, TAU = Math.PI * 2, ramp = '.,-~:;=!*#$@';
var R1 = 1, R2 = 2, K2 = 5, K1 = 37;
var out = [];
for (var f = 0; f < N; f++) {
var A = TAU * f / N, B = TAU * f / N;
var cA = Math.cos(A), sA = Math.sin(A), cB = Math.cos(B), sB = Math.sin(B);
var zb = [], ch = [];
for (var i = 0; i < W * H; i++) { zb.push(0); ch.push(-1); }
for (var th = 0; th < TAU; th += 0.07) {
var ct = Math.cos(th), st = Math.sin(th);
for (var ph = 0; ph < TAU; ph += 0.03) {
var cp = Math.cos(ph), sp = Math.sin(ph);
var cx = R2 + R1 * ct, cy = R1 * st;
var x = cx * (cB * cp + sA * sB * sp) - cy * cA * sB;
var y = cx * (sB * cp - sA * cB * sp) + cy * cA * cB;
var ooz = 1 / (K2 + cA * cx * sp + cy * sA);
var xp = Math.floor(W / 2 + K1 * ooz * x), yp = Math.floor(H / 2 - K1 * 0.4 * ooz * y);
if (xp < 0 || xp >= W || yp < 0 || yp >= H) continue;
var L = cp * ct * sB - cA * ct * sp - sA * st + cB * (cA * st - ct * sA * sp);
var k = yp * W + xp;
if (ooz > zb[k]) { zb[k] = ooz; ch[k] = L > 0 ? Math.min(11, Math.floor(L * 8)) : 0; }
}
}
var layers = [];
for (var lv = 0; lv < 4; lv++) {
var lines = [];
for (var r = 0; r < H; r++) {
var line = '';
for (var c = 0; c < W; c++) { var v = ch[r * W + c]; line += (v >= 0 && Math.floor(v / 3) === lv) ? ramp[v] : ' '; }
lines.push(line);
}
layers.push(lines.join('\n'));
}
out.push({ top: (f * 495) + 'px', layers: layers });
}
this._fr = out;
return out;
}
renderVals() {
var self = this;
var en = (this.props.lang ?? 'Русский') === 'English';
var pick = (this.state || {}).pal || 0;
var P = [
{ ru: 'лёд', en: 'ice', c: ['#24507E', '#2F8FD0', '#7AD7FF', '#F4FCFF'] },
{ ru: 'неон', en: 'neon', c: ['#5B2A86', '#C2359F', '#FF6AA8', '#FFE6C7'] },
{ ru: 'фосфор', en: 'phosphor', c: ['#17603C', '#22A358', '#5BEA86', '#E0FFD8'] },
{ ru: 'янтарь', en: 'amber', c: ['#6B4A14', '#B87400', '#FFB000', '#FFF3CC'] }
];
var cols = P[pick].c;
return {
t: en ? { win: 'life — terminal — 96×32', pal: 'palette:', credit: 'after donut.c by Andy Sloane (a1k0n), 2006 — twelve characters, shaded by light' }
: { win: 'life — терминал — 96×32', pal: 'палитра:', credit: 'по мотивам donut.c Энди Слоуна (a1k0n), 2006 — двенадцать символов, оттенок по свету' },
frames: this.build().map(function (f) { return { top: f.top, layers: f.layers.map(function (tx, i) { return { text: tx, color: cols[i] }; }) }; }),
pals: P.map(function (p, i) {
var on = pick === i;
return { label: en ? p.en : p.ru, on: on, border: on ? '#E8E2D2' : '#2A2A2E', weight: on ? 700 : 400, c0: p.c[0], c1: p.c[1], c2: p.c[2], c3: p.c[3], pick: function () { self.setState({ pal: i }); } };
})
};
}
}
</script>
</body>
</html>
"""
open(os.path.join(out, 'Donut.dc.html'), 'w', encoding='utf-8').write(html)
p = os.path.join(out, 'canvas.json')
j = json.load(open(p, encoding='utf-8'))
j['boards']['Donut.dc.html'] = {"x": 1960, "y": 2892, "w": 900, "h": 844, "title": "13 · Терминал: пончик", "is_interactive": True}
if 'Donut.dc.html' not in j['order']: j['order'].append('Donut.dc.html')
json.dump(j, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
