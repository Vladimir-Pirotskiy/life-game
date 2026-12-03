import os
here = os.path.dirname(os.path.abspath(__file__))
A = '<span style="color: #FFB000; font-weight: 700">%s</span>'
D = '<span style="color: #A39C8A">%s</span>'
def ln(s='', style=''):
    return '<div style="white-space: pre-wrap; min-height: 22.5px; %s">%s</div>\n' % (style, s)
def key(i):
    return '<button type="button" class="k" onClick="{{ k%d.pick }}" aria-pressed="{{ k%d.on }}" style="min-height: 44px; padding: 0 12px; border: 1px solid {{k%d.border}}; background: {{k%d.bg}}; color: {{k%d.fg}}; font-family: inherit; font-size: 14px; font-weight: {{k%d.weight}}; cursor: pointer">{{k%d.label}}</button>\n' % ((i,) * 7)
html = """<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<title>Игра в терминале — голос</title>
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
.k:hover{border-color:#FFB000 !important}
@keyframes hd{0%,100%{transform:scale(.18)}50%{transform:scale(var(--a))}}
@keyframes lvl{0%,100%{transform:scaleY(.15)}50%{transform:scaleY(1)}}
@keyframes type{0%{width:0}55%,100%{width:var(--w)}}
@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}
@keyframes hop{0%,100%{opacity:.35}50%{opacity:1}}
.hd{transform:scale(var(--a));animation:hd 1s steps(4) infinite}
.lvl{animation:lvl .8s steps(8) infinite;transform-origin:bottom}
.type{display:inline-block;overflow:hidden;white-space:nowrap;vertical-align:bottom;animation:type 5s infinite}
.caret{animation:blink 1s steps(1) infinite}
.hop{animation:hop 1.2s steps(4) infinite}
@media (prefers-reduced-motion: reduce){.hd{animation:none}.lvl,.caret,.hop{animation:none}.type{animation:none;width:var(--w)}}
</style>
</helmet>
<div style="width: 900px; height: 844px; box-sizing: border-box; display: flex; flex-direction: column; background: #121110; color: #E8E2D2; font-family: 'JetBrains Mono', ui-monospace, monospace; font-size: 15px; line-height: 1.5">
<div style="flex: none; padding: 10px 20px; border-bottom: 1px solid #34312B; color: #A39C8A; font-size: 13px; text-align: center">{{t.win}}</div>
<div style="flex: 1; min-height: 0; padding: 16px 24px; display: flex; flex-direction: column">
""" + ln(A % 'life' + ' · {{t.head}}') + ln(A % '›' + ' /voice') + """
<div style="display: flex; flex-direction: column; gap: 22.5px; padding: 12px 0 22px">
<div aria-hidden="true" style="display: grid; grid-template-columns: repeat(46, 18px); grid-auto-rows: 22.5px">
<sc-for list="{{ dots }}" as="p" hint-placeholder-count="322"><span class="hd" style="display: flex; align-items: center; justify-content: center; color: {{p.color}}; --a: {{p.a}}; animation-duration: {{p.dur}}; animation-delay: {{p.delay}}">●</span></sc-for>
</div>
<div style="flex: 1; min-width: 0; display: flex; flex-direction: column">
<div style="display: flex; align-items: flex-end; gap: 2ch">
<div aria-live="polite" style="color: {{stateColor}}; font-weight: 700; line-height: 22.5px">{{stateLabel}}</div>
</div>
""" + ln() + """<sc-if value="{{ s0 }}" hint-placeholder-val="{{ true }}">
""" + ln(D % '{{t.you}}') + ln('<span class="type" style="--w: {{t.w0}}; animation-timing-function: steps({{t.n0}})">{{t.interim}}</span><span class="caret" style="color: #FFB000">▌</span>') + ln() + ln(D % '{{t.hint0}}') + """</sc-if>
<sc-if value="{{ s1 }}" hint-placeholder-val="{{ false }}">
""" + ln(D % '{{t.you}}') + ln('{{t.heard}}') + ln() + '<div style="display: flex; min-height: 22.5px; color: #A39C8A"><sc-for list="{{ think }}" as="ch" hint-placeholder-count="12"><span class="hop" style="white-space: pre; animation-delay: {{ch.delay}}">{{ch.c}}</span></sc-for></div>\n' + """</sc-if>
<sc-if value="{{ s2 }}" hint-placeholder-val="{{ false }}">
""" + ln('  ' + A % '{{t.r1}}') + ln('  ' + A % '{{t.r2}}') + ln('  {{t.quest}}') + ln() + ln(D % 'claude') + ln('<span class="type" style="--w: {{t.w2}}; animation-timing-function: steps({{t.n2}})">{{t.a1}}</span><span class="caret" style="color: #FFB000">▌</span>') + """</sc-if>
</div>
</div>
""" + ln(D % '# {{t.note}}') + ln() + ln(D % '# {{t.jq}}') + ln('  [ ] {{t.j1}}') + ln('  [ ] {{t.j2}}') + ln('  [ ] {{t.j3}}') + ln('  [ ] {{t.j4}}') + ln('  ' + D % '{{t.jhint}}') + """
<div style="margin-top: auto; display: flex; flex-direction: column; gap: 10px; padding-top: 12px; border-top: 1px solid #34312B">
<div style="display: flex; flex-wrap: wrap; align-items: center; gap: 8px"><span style="color: #A39C8A">{{t.show}}</span>
""" + key(0) + key(1) + key(2) + """</div>
<div style="color: #A39C8A; white-space: pre-wrap">{{t.foot}}</div>
</div>
</div>
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{"lang":{"editor":"enum","options":["Русский","English"],"default":"Русский"},"$preview":{"width":900,"height":844}}'>
class Component extends DCLogic {
frames(mode) {
this._f = this._f || {};
if (this._f[mode]) return this._f[mode];
var W = 30, H = 20, PW = 9, PH = 11.25, N = 24, TAU = Math.PI * 2;
var grid = function () { var g = []; for (var i = 0; i < W * H; i++) g.push(null); return g; };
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
var dur = [2.4, 6, 3.6][mode];
var out = [];
for (var i = 0; i < N; i++) {
var g = donut(i / N, mode), sh = [];
for (var k = 0; k < g.length; k++) if (g[k]) sh.push(((k % W) * PW) + 'px ' + (Math.floor(k / W) * PH) + 'px 0 0 rgb(' + g[k].join(',') + ')');
out.push({ cls: 'fr fr' + i, sh: sh.join(','), dur: dur + 's', delay: ((i / N - 1) * dur).toFixed(3) + 's' });
}
this._f[mode] = out;
return out;
}
renderVals() {
var self = this;
var en = (this.props.lang ?? 'Русский') === 'English';
var ph = (this.state || {}).phase || 0;
var t = en ? {
win: 'life — terminal — 96×32', head: 'day 1 · level 1 (haiku) · 20/100 xp',
states: ['● listening 00:04', '◌ thinking', '◆ claude is speaking'],
you: 'you', interim: 'jumped rope for twelve minutes and meditated for ten', hint0: 'pause — i reply · esc — stop',
heard: 'jumped rope 12 min and meditated 10 min', thinking: 'parsing: 2 actions…',
r1: 'jump rope 12 min · health · +30 xp', r2: 'meditation 10 min · mindfulness · +20 xp', quest: 'quest of the day done · +50 xp',
a1: 'logged both. money is still empty today?',
note: 'the field is set in · • ● characters and three colours — works in any terminal',
jq: 'quest of the week · job search · 0 of 4 · +200 xp', j1: 'update the résumé', j2: 'five applications           0/5', j3: 'an hour of interview prep', j4: 'message one contact', jhint: 'say "applied to a job" and i will count it',
show: 'state:', keys: ['listening', 'thinking', 'speaking'],
foot: 'space (hold) say one entry · /voice conversation · esc stop · /mic choose a microphone'
} : {
win: 'life — терминал — 96×32', head: 'день 1 · уровень 1 (haiku) · 20/100 xp',
states: ['● слушаю 00:04', '◌ думаю', '◆ claude отвечает'],
you: 'ты', interim: 'попрыгал двенадцать минут и помедитировал десять', hint0: 'пауза — отвечу · esc — стоп',
heard: 'попрыгал 12 минут и помедитировал 10 минут', thinking: 'разбираю: 2 действия…',
r1: 'скакалка 12 мин · здоровье · +30 xp', r2: 'медитация 10 мин · осознанность · +20 xp', quest: 'квест дня пройден · +50 xp',
a1: 'записал обе. по деньгам сегодня пока пусто?',
note: 'поле набрано символами · • ● в три цвета — работает в любом терминале',
jq: 'квест недели · поиск работы · 0 из 4 · +200 xp', j1: 'обновить резюме', j2: 'пять откликов              0/5', j3: 'час подготовки к интервью', j4: 'написать одному знакомому', jhint: 'скажи «откликнулся на вакансию» — засчитаю',
show: 'состояние:', keys: ['слушаю', 'думаю', 'отвечает'],
foot: 'пробел (удерживать) — одна запись · /voice — разговор · esc — стоп · /mic — микрофон'
};
t.n0 = t.interim.length; t.w0 = t.n0 + 'ch';
t.n2 = t.a1.length; t.w2 = t.n2 + 'ch';
var dots = [];
var ddur = [1.1, 2.8, 1.6][ph];
for (var y = 0; y < 7; y++) for (var x = 0; x < 46; x++) {
var z = Math.sin(x * 12.9898) * 43758.5453; z = z - Math.floor(z);
var dy = Math.abs(y - 3);
var a = Math.max(0.16, Math.min(1.5, (0.35 + 0.65 * z * Math.sin(Math.PI * (x + 0.5) / 46)) * (ph === 2 ? 2.1 : 1.8) - dy * 0.36));
var rr = Math.sqrt((x - 22.5) * (x - 22.5) * 0.64 + dy * dy * 4);
if (ph === 1) a = Math.max(0.16, 1.4 - Math.abs(rr - 5.2) * 0.42);
var delay = ph === 1 ? -(Math.atan2(y - 3, x - 22.5) / (Math.PI * 2) + 1) * ddur : -((x * 0.05 + dy * 0.1 + z * 0.3) % ddur);
dots.push({ a: a.toFixed(2), color: a > 1.1 ? '#FFB000' : (a > 0.3 ? '#E8E2D2' : '#7A7365'), dur: ddur + 's', delay: delay.toFixed(2) + 's' });
}
var meter = [];
for (var i = 0; i < 20; i++) {
var z = Math.sin(i * 12.9898) * 43758.5453; z = z - Math.floor(z);
meter.push({ cls: ph === 1 ? '' : 'lvl', rest: ph === 1 ? '0.06' : '1', delay: (-z * 0.8).toFixed(2) + 's', dur: ph === 0 ? (0.5 + z * 0.5).toFixed(2) + 's' : (0.9 + z * 0.6).toFixed(2) + 's' });
}
var mk = function (i) {
var on = ph === i;
return { on: on, label: (i + 1) + ' ' + t.keys[i], bg: on ? '#FFB000' : 'transparent', fg: on ? '#121110' : '#E8E2D2', border: on ? '#FFB000' : '#34312B', weight: on ? 700 : 400, pick: function () { self.setState({ phase: i }); } };
};
return {
t: t, dots: dots, meter: meter,
stateLabel: t.states[ph], stateColor: ph === 1 ? '#A39C8A' : '#FFB000',
s0: ph === 0, s1: ph === 1, s2: ph === 2,
think: t.thinking.split('').map(function (c, i) { return { c: c, delay: (-1.2 + i * 0.06).toFixed(2) + 's' }; }),
k0: mk(0), k1: mk(1), k2: mk(2)
};
}
}
</script>
</body>
</html>
"""
open(os.path.join(here, 'canvas', 'project', 'CLI-Voice.dc.html'), 'w', encoding='utf-8').write(html)
