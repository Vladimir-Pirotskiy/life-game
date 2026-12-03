import os, json
here = os.path.dirname(os.path.abspath(__file__))
out = os.path.join(here, 'canvas', 'project')
html = r"""<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<title>Игра в терминале — шесть образов агента</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;700&amp;display=swap">
<style>
body{margin:0}
::selection{background:#FFB000;color:#121110}
button:focus-visible{outline:2px solid #FFB000;outline-offset:2px}
.tile:hover{border-color:#A39C8A !important}
@keyframes roll{from{transform:translateY(0)}to{transform:translateY(-5400px)}}
.roll{animation:roll 3s steps(24) infinite}
@media (prefers-reduced-motion: reduce){.roll{animation:none}}
</style>
</helmet>
<div style="width: 900px; height: 844px; box-sizing: border-box; display: flex; flex-direction: column; background: #121110; color: #E8E2D2; font-family: 'JetBrains Mono', ui-monospace, monospace; font-size: 15px; line-height: 1.5">
<div style="flex: none; padding: 10px 20px; border-bottom: 1px solid #34312B; color: #A39C8A; font-size: 13px; text-align: center">{{t.win}}</div>
<div style="flex: 1; min-height: 0; padding: 14px 16px; display: flex; flex-direction: column; gap: 10px">
<div style="padding: 0 8px; color: #A39C8A"># {{t.intro}}</div>
<div style="display: grid; grid-template-columns: repeat(3, 286px); gap: 5px">
<sc-for list="{{ tiles }}" as="v" hint-placeholder-count="6">
<button type="button" class="tile" onClick="{{ v.pick }}" aria-pressed="{{ v.on }}" style="box-sizing: border-box; width: 286px; padding: 6px 7px 8px; border: 1px solid {{v.border}}; background: transparent; color: #E8E2D2; font-family: inherit; font-size: 15px; line-height: 1.5; text-align: left; display: flex; flex-direction: column; cursor: pointer">
<span style="white-space: pre"><span style="color: #FFB000; font-weight: 700">{{v.n}}</span> {{v.name}}<span style="color: #FFB000">{{v.mark}}</span></span>
<span aria-hidden="true" style="position: relative; display: block; width: 270px; height: 225px; overflow: hidden">
<span class="roll" style="position: absolute; left: 0; top: 0; width: 270px; height: 5400px; animation-duration: {{v.dur}}">
<sc-for list="{{ v.frames }}" as="f" hint-placeholder-count="24"><span style="position: absolute; left: 0; top: {{f.top}}; width: 9px; height: 11.25px; box-shadow: {{f.sh}}"></span></sc-for>
</span>
</span>
<span style="color: #A39C8A; font-size: 13px">{{v.note}}</span>
</button>
</sc-for>
</div>
<div style="margin-top: auto; padding: 10px 8px 0; border-top: 1px solid #34312B; color: #A39C8A">{{t.foot}} <span style="color: #FFB000; font-weight: 700">{{chosen}}</span></div>
</div>
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{"lang":{"editor":"enum","options":["Русский","English"],"default":"Русский"},"$preview":{"width":900,"height":844}}'>
class Component extends DCLogic {
build() {
if (this._frames) return this._frames;
var W = 30, H = 20, PW = 9, PH = 11.25, N = 24, TAU = Math.PI * 2;
var C = [[0, 168, 136], [152, 135, 239], [210, 142, 5], [51, 140, 237], [226, 77, 139]];
var CREAM = [232, 226, 210];
var mul = function (c, k) { return c.map(function (v) { return Math.max(0, Math.min(255, Math.round(v * k))); }); };
var grid = function () { var g = []; for (var i = 0; i < W * H; i++) g.push(null); return g; };
var put = function (g, x, y, c) { x = Math.round(x); y = Math.round(y); if (x >= 0 && x < W && y >= 0 && y < H) g[y * W + x] = c; };
var toSh = function (g) {
var out = [];
for (var i = 0; i < g.length; i++) if (g[i]) out.push(((i % W) * PW) + 'px ' + (Math.floor(i / W) * PH) + 'px 0 0 rgb(' + g[i].join(',') + ')');
return out.length ? out.join(',') : 'none';
};
var donut = function (t, mode) {
var g = grid(), zb = {};
var A = 0.95 + 0.28 * Math.sin(TAU * t), B = TAU * t, R1 = 26, R2 = 58;
var ca = Math.cos(A), sa = Math.sin(A), cb = Math.cos(B), sb = Math.sin(B);
var rot = function (p) {
var y = p[1] * ca - p[2] * sa, z = p[1] * sa + p[2] * ca;
return [p[0] * cb - y * sb, p[0] * sb + y * cb, z];
};
var AMBER = [255, 176, 0], ICE = [70, 190, 255], BASE = [58, 52, 46];
var KEY = mode === 1 ? [120, 150, 255] : AMBER;
var RIM = mode === 1 ? AMBER : ICE;
var pulses = mode === 2 ? 2 : 1, speed = mode === 0 ? 2 : 1;
for (var th = 0; th < TAU; th += 0.08) for (var ph = 0; ph < TAU; ph += 0.03) {
var cx = R2 + R1 * Math.cos(th);
var p = rot([cx * Math.cos(ph), R1 * Math.sin(th), -cx * Math.sin(ph)]);
var gx = Math.round(p[0] / PW + 14.5), gy = Math.round(p[1] / PH + 9.5);
if (gx < 0 || gx >= W || gy < 0 || gy >= H) continue;
var key = gy * W + gx;
if (zb[key] !== undefined && zb[key] >= p[2]) continue;
zb[key] = p[2];
var n = rot([Math.cos(th) * Math.cos(ph), Math.sin(th), -Math.cos(th) * Math.sin(ph)]);
var lum = Math.max(0, n[0] * -0.45 + n[1] * -0.6 + n[2] * 0.66);
var fres = Math.pow(1 - Math.max(0, n[2]), 2.6);
var d = ((ph * pulses - TAU * t * speed) % TAU + TAU) % TAU;
if (d > Math.PI) d = TAU - d;
var pulse = Math.exp(-(d * d) / 0.5);
var spec = Math.pow(lum, 9);
var col = [0, 1, 2].map(function (i) {
return Math.max(0, Math.min(255, Math.round(BASE[i] * 0.45 + KEY[i] * Math.pow(lum, 1.3) * 0.8 + RIM[i] * fres * 0.75 + 255 * (spec * 0.6 + pulse * 0.5 * (0.35 + lum)))));
});
g[key] = col;
}
return g;
};
var planet = function (t) {
var g = grid(), R = 68, tilt = 0.4, ct = Math.cos(tilt), st = Math.sin(tilt);
for (var y = 0; y < H; y++) for (var x = 0; x < W; x++) {
var X = (x - 14.5) * PW, Y = (y - 9.5) * PH;
var rx = X * ct + Y * st, ry = -X * st + Y * ct;
var d2 = X * X + Y * Y, inside = d2 <= R * R;
var e = (rx * rx) / (124 * 124) + (ry * ry) / (36 * 36);
var ring = e > 0.5 && e < 1;
if (ring && (ry > 0 || !inside)) { g[y * W + x] = mul(CREAM, e > 0.74 ? 0.8 : 0.5); continue; }
if (!inside) continue;
var nz = Math.sqrt(R * R - d2) / R;
var lon = Math.atan2(rx / R, nz) / TAU + t;
var seg = Math.floor((((lon * 2.5) % 1) + 1) % 1 * 5) % 5;
var lum = Math.max(0, (X / R) * -0.45 + (Y / R) * -0.5 + nz * 0.74);
g[y * W + x] = mul(C[seg], 0.25 + 0.95 * lum);
}
return g;
};
var fire = function (t) {
var g = grid();
var cols = [[255, 240, 190], [255, 196, 40], [245, 120, 30], [190, 55, 35], [110, 35, 40]];
for (var x = 5; x < 25; x++) {
var env = Math.pow(Math.cos((x - 14.5) / 10.5 * Math.PI / 2), 0.9);
var fl = (0.6 + 0.4 * Math.sin(TAU * (t * 2 + x * 0.37))) * (0.75 + 0.25 * Math.sin(TAU * (t * 3 - x * 0.91)));
var h = 17 * env * (0.45 + 0.55 * fl);
for (var k = 0; k < h; k++) {
var f = k / Math.max(1, h), side = Math.abs(x - 14.5) / 10.5;
var idx = Math.min(4, Math.floor((f * 0.75 + side * 0.55) * 5));
put(g, x, 18 - k, cols[idx]);
}
}
for (var lx = 7; lx < 23; lx++) put(g, lx, 19, [96, 62, 38]);
var sp = (t * 3) % 1;
put(g, 9 + Math.round(4 * Math.sin(TAU * t)), 6 - Math.round(sp * 5), [255, 196, 40]);
put(g, 19 - Math.round(3 * Math.sin(TAU * t * 2)), 8 - Math.round(((t * 2 + 0.5) % 1) * 6), [245, 120, 30]);
return g;
};
var spirit = function (t, i) {
var g = grid();
var rows = [
'.....######.....', '...##########...', '..############..', '.##############.', '.##############.',
'################', '####..####..####', '####..####..####', '################', '################',
'################', '################', '################', '###.####.####.##', '##...##...##...#'];
var blink = i === 10 || i === 11;
var open = (i % 6) < 3;
var oy = 3 + Math.round(Math.sin(TAU * t) * 1.2);
var shift = Math.floor(i / 6) % 2;
rows.forEach(function (row, ry) {
for (var rx = 0; rx < 16; rx++) {
var ch = row[(ry >= 13 ? (rx + shift * 2) % 16 : rx)];
if (ry === 6 && blink) ch = '#';
if (ry === 10 && open && rx >= 6 && rx <= 9) ch = '.';
if (ry === 11 && open && rx >= 7 && rx <= 8) ch = '.';
if (ch !== '#') continue;
var col = mul(CREAM, 1.05 - ry * 0.028 - Math.abs(rx - 6) * 0.012);
if (ry === 8 && (rx === 2 || rx === 13)) col = C[4];
put(g, 7 + rx, oy + ry, col);
}
});
for (var sx = 9; sx < 21; sx++) put(g, sx, 19, [44, 42, 38]);
return g;
};
var waves = function (t) {
var g = grid();
for (var k = 0; k < 5; k++) for (var x = 0; x < W; x++) {
var y = 3.5 + k * 3.2 + 1.9 * Math.sin(TAU * (x / 30 * 1.5 + t - k * 0.17));
put(g, x, y + 1, mul(C[k], 0.45));
put(g, x, y, C[k]);
}
return g;
};
var orbits = function (t) {
var g = grid(), tilt = 0, ct = Math.cos(tilt), st = Math.sin(tilt);
var speed = [3, 2, 2, 1, 1];
var at = function (k, a) {
var ax = 38 + k * 19, bx = ax * 0.66;
var X = ax * Math.cos(a), Y = bx * Math.sin(a);
return [(X * ct - Y * st) / PW + 14.5, (X * st + Y * ct) / PH + 9.5, Math.sin(a)];
};
var k, j, p;
for (k = 0; k < 5; k++) for (j = 0; j < 12 + k * 4; j++) { p = at(k, j / (12 + k * 4) * TAU); put(g, p[0], p[1], [58, 54, 47]); }
var front = [];
for (k = 0; k < 5; k++) {
var a = TAU * t * speed[k] + k * 1.3;
for (j = 5; j >= 1; j--) { p = at(k, a - j * 0.13); put(g, p[0], p[1], mul(C[k], 0.75 - j * 0.11)); }
p = at(k, a);
if (p[2] > 0) front.push([p, k]); else { put(g, p[0], p[1], C[k]); put(g, p[0] + 1, p[1], C[k]); }
}
for (var y = 0; y < H; y++) for (var x = 0; x < W; x++) {
var X = (x - 14.5) * PW, Y = (y - 9.5) * PH, d = Math.sqrt(X * X + Y * Y);
if (d <= 19) g[y * W + x] = mul([255, 196, 60], 1.05 - d / 40 + 0.08 * Math.sin(TAU * t));
}
front.forEach(function (q) { put(g, q[0][0], q[0][1], C[q[1]]); put(g, q[0][0] + 1, q[0][1], C[q[1]]); });
return g;
};
var makers = [function (t) { return donut(t, 0); }, planet, fire, spirit, waves, orbits];
var durs = [3.2, 4.8, 1.6, 2.4, 3.2, 6];
this._frames = makers.map(function (mk, vi) {
var fr = [];
for (var i = 0; i < N; i++) fr.push({ top: (i * 225) + 'px', sh: toSh(mk(i / N, i)) });
return { frames: fr, dur: durs[vi] + 's' };
});
return this._frames;
}
renderVals() {
var self = this;
var en = (this.props.lang ?? 'Русский') === 'English';
var pick = (this.state || {}).pick;
var t = en ? {
win: 'life — terminal — 96×32', intro: 'six looks for the agent in the terminal — click the one you like',
names: ['donut', 'planet', 'campfire', 'spirit', 'waves', 'orbits'],
notes: ['3d: graphite, amber, an ice rim', 'five bands, one per sphere', 'grows with your voice', 'blinks and talks to you', 'five ribbons, one per sphere', 'your spheres circle the core'],
foot: 'chosen:', none: 'nothing yet'
} : {
win: 'life — терминал — 96×32', intro: 'шесть образов агента в терминале — нажми на тот, что нравится',
names: ['пончик', 'планета', 'костёр', 'дух', 'волны', 'орбиты'],
notes: ['3d: графит, янтарь, ледяной контур', 'пять полос — пять сфер', 'растёт от твоего голоса', 'моргает и говорит с тобой', 'пять лент, по одной на сферу', 'сферы кружат вокруг ядра'],
foot: 'выбрано:', none: 'пока ничего'
};
var data = this.build();
return {
t: t,
chosen: pick === undefined ? t.none : (pick + 1) + ' ' + t.names[pick],
tiles: data.map(function (d, i) {
var on = pick === i;
return { n: String(i + 1), name: t.names[i], note: t.notes[i], frames: d.frames, dur: d.dur, on: on, mark: on ? '  ✓' : '', border: on ? '#FFB000' : '#34312B', pick: function () { self.setState({ pick: i }); } };
})
};
}
}
</script>
</body>
</html>
"""
open(os.path.join(out, 'Presence.dc.html'), 'w', encoding='utf-8').write(html)
p = os.path.join(out, 'canvas.json')
j = json.load(open(p, encoding='utf-8'))
j['boards']['Presence.dc.html'] = {"x": 980, "y": 2892, "w": 900, "h": 844, "title": "12 · Терминал: шесть образов агента", "is_interactive": True}
if 'Presence.dc.html' not in j['order']: j['order'].append('Presence.dc.html')
json.dump(j, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
