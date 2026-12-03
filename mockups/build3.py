import os, json
import build2 as b
out = b.out

VOICE = r"""class Component extends DCLogic {
""" + b.COMMON + r"""
renderVals() {
var self = this;
var L = this.lang();
var c = this.colors();
var t = this.dict(L);
var light = (this.props.theme ?? 'светлая') !== 'тёмная';
var ph = (this.state || {}).phase || 0;
var v = L === 'en' ? {
title: 'Conversation', sub: 'Claude · 02:14', text: 'Type instead',
states: ['Listening', 'Thinking', 'Speaking'], tap: 'Tap the flower to see the next state',
q: 'How was the day? What did you manage after breakfast?',
heard: 'Jumped rope for twelve minutes and meditated', interim: ' for ten',
r1: 'Jump rope · 12 min', r2: 'Meditation · 10 min', s1: 'Health', s2: 'Mindfulness',
a: 'Logged both, the quest of the day is closed. Money and growth are still empty — want a short quest for the evening?',
undo: 'Undo entry', end: 'End', mute: 'Mute the microphone'
} : {
title: 'Разговор', sub: 'Claude · 02:14', text: 'Текстом',
states: ['Слушаю', 'Думаю', 'Отвечаю'], tap: 'Нажми на цветок, чтобы увидеть следующее состояние',
q: 'Как прошёл день? Что успел после завтрака?',
heard: 'Попрыгал двенадцать минут и помедитировал', interim: ' десять',
r1: 'Скакалка · 12 мин', r2: 'Медитация · 10 мин', s1: 'Здоровье', s2: 'Осознанность',
a: 'Записал обе, квест дня закрыт. Деньги и развитие пока пустые — придумать короткий квест на вечер?',
undo: 'Отменить запись', end: 'Завершить', mute: 'Выключить микрофон'
};
var keys = ['h', 'm', 'g', 'e', 'd'];
var speed = [1, 2.2, 0.6][ph];
var bars = [];
for (var i = 0; i < 28; i++) {
var x = Math.sin(i * 12.9898) * 43758.5453; x = x - Math.floor(x);
bars.push({ h: Math.round(6 + 26 * x * Math.sin(Math.PI * (i + 0.5) / 28)) + 'px', delay: (-(i % 7) * 0.13).toFixed(2) + 's' });
}
return {
t: t, c: c, v: v, sh: this.shell(L),
state: v.states[ph], listening: ph === 0, notListening: ph !== 0,
next: function () { self.setState({ phase: (ph + 1) % 3 }); },
petals: (function () {
var out = [];
var dur = [1.1, 2.6, 1.5][ph];
for (var y = 0; y < 11; y++) for (var x = 0; x < 26; x++) {
var z = Math.sin(x * 12.9898) * 43758.5453; z = z - Math.floor(z);
var col = 0.35 + 0.65 * z * Math.sin(Math.PI * (x + 0.5) / 26);
var dy = Math.abs(y - 5);
var a = Math.max(0.12, Math.min(1, col * 1.25 - dy * 0.17));
if (ph === 1) a = Math.max(0.12, 0.95 - Math.abs(Math.sqrt((x - 12.5) * (x - 12.5) + dy * dy * 4) - 6) * 0.2);
var delay = ph === 1 ? -(Math.atan2(y - 5, x - 12.5) / (Math.PI * 2) + 1) * dur : -(x * 0.06 + dy * 0.09 + z * 0.3) % dur;
out.push({ a: a.toFixed(2), color: a > 0.8 ? c.acc : c.fg, dur: dur + 's', delay: delay.toFixed(2) + 's' });
}
return out;
})(),
bars: bars
};
}
}
"""

voice = b.head("Life — голосовой разговор, телефон").replace('</style>', """@keyframes breathe{0%,100%{transform:scale(.96)}50%{transform:scale(1.04)}}
@keyframes orbit{from{transform:rotate(0deg) translateX(var(--r))}to{transform:rotate(360deg) translateX(var(--r))}}
@keyframes wave{0%,100%{transform:scaleY(.35)}50%{transform:scaleY(1)}}
@keyframes dot{0%,100%{transform:scale(.14)}50%{transform:scale(var(--a))}}
.dot{transform:scale(var(--a));animation:dot 1s ease-in-out infinite}
.wv{animation:wave .9s ease-in-out infinite;transform-origin:center}
@media (prefers-reduced-motion: reduce){.dot{animation:none}}
</style>""") + b.MROOT + """<header style="flex: none; display: flex; align-items: flex-start; justify-content: space-between; gap: 12px">
<div style="display: flex; flex-direction: column; gap: 2px">
<h1 style="margin: 0; font-family: SERIF; font-size: 26px; font-weight: 500; line-height: 1.15; letter-spacing: -0.01em">{{v.title}}</h1>
<div class="num" style="font-size: 13px; color: {{c.dim}}">{{v.sub}}</div>
</div>
<div style="display: flex; gap: 8px">
<button type="button" class="tap" style="min-height: 44px; padding: 0 14px; border-radius: 22px; border: 1px solid {{c.line}}; background: transparent; color: {{c.fg}}; font-family: inherit; font-size: 14px; cursor: pointer">{{v.text}}</button>
""" + b.LANGM + """
</div>
</header>

<div style="flex: none; display: flex; flex-direction: column; align-items: center; gap: 10px; padding-top: 8px">
<button type="button" class="tap" onClick="{{ next }}" aria-label="{{v.tap}}" style="width: 338px; height: 156px; padding: 0; border: 0; background: transparent; display: grid; grid-template-columns: repeat(26, 13px); grid-auto-rows: 13px; align-content: center; justify-content: center; cursor: pointer">
<sc-for list="{{ petals }}" as="p" hint-placeholder-count="286"><span class="dot" style="width: 11px; height: 11px; margin: 1px; border-radius: 50%; background: {{p.color}}; --a: {{p.a}}; animation-duration: {{p.dur}}; animation-delay: {{p.delay}}"></span></sc-for>
</button>
<div aria-live="polite" style="font-weight: 600">{{state}}</div>
</div>

<section style="flex: 1; min-height: 0; overflow: hidden; display: flex; flex-direction: column; justify-content: flex-end; gap: 12px">
<div style="color: {{c.dim}}; text-wrap: pretty">{{v.q}}</div>
<div style="font-family: SERIF; font-size: 21px; font-weight: 500; line-height: 1.3; text-wrap: pretty">{{v.heard}}<span style="color: {{c.dim}}">{{v.interim}}</span></div>
<div style="display: flex; flex-direction: column; border-top: 1px solid {{c.line}}">
<div style="min-height: 40px; display: flex; align-items: center; gap: 8px; border-bottom: 1px solid {{c.line}}"><span aria-hidden="true" style="width: 9px; height: 9px; border-radius: 50%; background: {{c.h}}"></span><span style="font-weight: 500">{{v.r1}}</span><span style="color: {{c.dim}}">{{v.s1}}</span><span class="num" style="margin-left: auto; font-weight: 700">+30 XP</span></div>
<div style="min-height: 40px; display: flex; align-items: center; gap: 8px; border-bottom: 1px solid {{c.line}}"><span aria-hidden="true" style="width: 9px; height: 9px; border-radius: 50%; background: {{c.m}}"></span><span style="font-weight: 500">{{v.r2}}</span><span style="color: {{c.dim}}">{{v.s2}}</span><span class="num" style="margin-left: auto; font-weight: 700">+20 XP</span></div>
</div>
<div style="text-wrap: pretty">{{v.a}}</div>
</section>

<div style="flex: none; display: flex; align-items: center; gap: 10px; padding-bottom: 8px">
<button type="button" class="tap" style="flex: 1; min-height: 52px; border-radius: 26px; border: 1px solid {{c.line}}; background: transparent; color: {{c.fg}}; font-family: inherit; font-size: 15px; cursor: pointer">{{v.undo}}</button>
<button type="button" class="tap" aria-label="{{v.mute}}" style="flex: none; width: 60px; height: 60px; border: 0; border-radius: 50%; background: {{c.fg}}; color: {{c.bg}}; display: flex; align-items: center; justify-content: center; cursor: pointer">""" + b.MIC.replace('width="18" height="18"', 'width="24" height="24"') + """</button>
<button type="button" class="tap" style="flex: 1; min-height: 52px; border-radius: 26px; border: 0; background: {{c.acc}}; color: {{c.accFg}}; font-family: inherit; font-size: 15px; font-weight: 600; cursor: pointer">{{v.end}}</button>
</div>
</div>
""" + b.tail(390, VOICE)
open(os.path.join(out, 'Voice-mobile.dc.html'), 'w', encoding='utf-8').write(voice.replace('SERIF', b.SERIF))

p = os.path.join(out, 'canvas.json')
j = json.load(open(p, encoding='utf-8'))
j['boards']['Agent-settings.dc.html']['title'] = '8 · Веб: настройки'
j['boards']['CLI-Voice.dc.html'] = {"x": 0, "y": 2892, "w": 900, "h": 844, "title": "11 · Терминал: голос"}
j['boards']['Voice-mobile.dc.html']['is_interactive'] = True
if 'CLI-Voice.dc.html' not in j['order']: j['order'].append('CLI-Voice.dc.html')
json.dump(j, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
