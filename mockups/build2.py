import os
here = os.path.dirname(os.path.abspath(__file__))
out = os.path.join(here, 'canvas', 'project')
SERIF = "'Literata', Georgia, serif"

COMMON = r"""
lang() {
var s = this.state || {};
return s.lang || ((this.props.lang ?? 'Русский') === 'English' ? 'en' : 'ru');
}
colors() {
var light = ((this.state || {}).theme || (this.props.theme ?? 'светлая')) !== 'тёмная';
return light
? { bg: '#FAF8F3', card: '#FFFFFF', fg: '#171614', dim: '#615D54', line: '#E6E1D6', acc: '#C2481F', accFg: '#FFFFFF', track: '#EEEAE0',
h: '#008A6E', m: '#6A4CE2', g: '#C98500', e: '#257DE0', d: '#E24D8B', shadow: '0 1px 2px rgba(23,22,20,0.05), 0 12px 28px -16px rgba(23,22,20,0.18)' }
: { bg: '#171614', card: '#211F1C', fg: '#F3F0E8', dim: '#A9A498', line: '#36332E', acc: '#FF8A5C', accFg: '#171614', track: '#2C2A26',
h: '#00A888', m: '#9887EF', g: '#D28E05', e: '#338CED', d: '#E24D8B', shadow: '0 1px 2px rgba(0,0,0,0.3), 0 12px 28px -16px rgba(0,0,0,0.6)' };
}
dict(L) {
return L === 'en' ? {
today: 'Today', progress: 'Progress', quests: 'Quests', hero: 'Hero', people: 'People', sections: 'Sections',
hello: 'Good afternoon, Vova', date: 'Thursday, December 3 · day 1',
name: 'Vova', role: 'Normie wanderer', level: 'Level', toNext: 'XP to the next level',
quest: 'Quest of the day', q1: 'Jump rope', q2: 'Meditate for 5–10 minutes', qDone: 'Done · +50 XP added', qLeft: 'Both steps close the quest',
woke: 'Woke up', ate: 'Had breakfast', min: 'min', undo: 'Undo', ask: 'Logged. Which sphere is it?',
act: { wake: 'Wake-up', meal: 'Breakfast', rope: 'Jump rope', med: 'Meditation', mood: 'Mood check', save: 'Saved money', spend: 'Expenses logged', learn: 'Learning', work: 'Focused work', other: 'Logged', cv: 'Résumé', apply: 'Job application', prep: 'Interview prep', net: 'Networking' },
sph: { h: 'Health', m: 'Mindfulness', g: 'Money', e: 'Efficiency', d: 'Growth' },
chips: ['jumped rope 10 min', 'meditated 10 min', 'logged expenses', 'applied to a job'],
voiceSample: 'jumped rope 12 min and meditated 10 min',
ph: 'What did you do?', phLong: 'What did you do? For example: jumped rope 12 min',
say: 'Speak', send: 'Log it', listening: 'Listening… say what you did', cancel: 'Cancel', done: 'Done',
balance: 'Balance today', of5: ' of 5 spheres', emptyNow: 'Empty so far: ', allFive: 'All five spheres — a balanced day',
active: function (n) { return 'Active ' + n + ' of the last 14 days'; },
langLabel: 'Language', settings: 'Settings', visFor: 'The squad sees: ', visOpts: ['name and progress', 'progress only', 'nothing'], visHint: 'Change what the squad sees', job: 'Job search', jobNote: 'Quest of the week · +200 XP', jobOf: ' of 4 steps', jobSteps: ['Update the résumé', 'Five applications', 'An hour of interview prep', 'Message one contact'],
pTitle: 'Progress', demo: 'Sample data: this is how the screen looks after five weeks',
cal: 'Calendar', calNote: 'Each day is a ring of five spheres. A closed ring is a balanced day',
bars: 'XP per day', barsNote: 'The last 14 days, by sphere',
weeks: 'Shape of the weeks', weeksNote: 'The more even the pentagon, the more balanced the week',
wd: ['Mo', 'Tu', 'We', 'Th', 'Fr', 'Sa', 'Su'], mon: ['Nov', 'Dec'],
dayLabel: function (d, m) { return m + ' ' + d; },
facts: function (lv, total, act, best) { return 'Level ' + lv + ' · ' + total + ' XP in total · active ' + act + ' of the last 14 days · most balanced day: ' + best; },
thisWeek: 'this week', rest: 'rest day',
stLevel: 'level', stTotal: 'XP in total', stActive: 'active days of 14', stFull: 'days with all five spheres', toNext2: 'to level', best: 'best: ', perWeek: 'this week',
sphW: 'Spheres, last 7 days', sphWNote: 'Compared with the 7 days before', same: 'same',
lag: function (n, d) { return n + ' is lagging: ' + d + ' days of the last 7. One small step a day evens out the shape.'; },
barsAll: 'XP per day', barsAllNote: 'Since November 2, by sphere',
jobH: 'Job search', jobHNote: 'How the long quest is going',
jobRows: [['Résumé updated', 'Nov 24', true], ['Applications sent', '7', true], ['Interview prep', '2 h', true], ['Interview', 'Dec 5', false]]
} : {
today: 'Сегодня', progress: 'Прогресс', quests: 'Квесты', hero: 'Герой', people: 'Люди', sections: 'Разделы',
hello: 'Добрый день, Вова', date: 'Четверг, 3 декабря · день 1',
name: 'Вова', role: 'Нормис-странник', level: 'Уровень', toNext: 'XP до следующего уровня',
quest: 'Квест дня', q1: 'Скакалка', q2: 'Медитация 5–10 минут', qDone: 'Пройден · +50 XP начислено', qLeft: 'Оба шага закрывают квест',
woke: 'Проснулся', ate: 'Позавтракал', min: 'мин', undo: 'Отменить', ask: 'Записал. К какой сфере это отнести?',
act: { wake: 'Подъём', meal: 'Завтрак', rope: 'Скакалка', med: 'Медитация', mood: 'Настроение', save: 'Отложил деньги', spend: 'Учёт расходов', learn: 'Учёба', work: 'Работа в фокусе', other: 'Записано', cv: 'Резюме', apply: 'Отклик на вакансию', prep: 'Подготовка к интервью', net: 'Нетворкинг' },
sph: { h: 'Здоровье', m: 'Осознанность', g: 'Деньги', e: 'Эффективность', d: 'Развитие' },
chips: ['скакалка 10 мин', 'медитация 10 мин', 'записал расходы', 'откликнулся на вакансию'],
voiceSample: 'попрыгал 12 минут и помедитировал 10 минут',
ph: 'Что ты сделал?', phLong: 'Что ты сделал? Например: попрыгал 12 минут',
say: 'Сказать голосом', send: 'Записать', listening: 'Слушаю… скажи, что сделал', cancel: 'Отмена', done: 'Готово',
balance: 'Баланс сегодня', of5: ' из 5 сфер', emptyNow: 'Пока пусто: ', allFive: 'Все пять сфер — ровный день',
active: function (n) { return 'Активных дней: ' + n + ' из последних 14'; },
langLabel: 'Язык', settings: 'Настройки', visFor: 'Отряд видит: ', visOpts: ['название и прогресс', 'только прогресс', 'ничего'], visHint: 'Изменить, что видит отряд', job: 'Поиск работы', jobNote: 'Квест недели · +200 XP', jobOf: ' из 4 шагов', jobSteps: ['Обновить резюме', 'Пять откликов', 'Час подготовки к интервью', 'Написать одному знакомому'],
pTitle: 'Прогресс', demo: 'Пример данных: так экран выглядит через пять недель',
cal: 'Календарь', calNote: 'Каждый день — кольцо из пяти сфер. Замкнутое кольцо — ровный день',
bars: 'XP по дням', barsNote: 'Последние 14 дней, по сферам',
weeks: 'Форма недель', weeksNote: 'Чем ровнее пятиугольник, тем сбалансированнее неделя',
wd: ['Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб', 'Вс'], mon: ['ноября', 'декабря'],
dayLabel: function (d, m) { return d + ' ' + m; },
facts: function (lv, total, act, best) { return 'Уровень ' + lv + ' · всего ' + total + ' XP · активных дней ' + act + ' из последних 14 · самый ровный день — ' + best; },
thisWeek: 'эта неделя', rest: 'день отдыха',
stLevel: 'уровень', stTotal: 'XP всего', stActive: 'активных дней из 14', stFull: 'дней со всеми пятью сферами', toNext2: 'до уровня', best: 'лучший: ', perWeek: 'за эту неделю',
sphW: 'Сферы за 7 дней', sphWNote: 'По сравнению с прошлыми 7 днями', same: 'так же',
lag: function (n, d) { return n + ' отстаёт: ' + d + ' дн. из последних 7. Один маленький шаг в день выровняет форму.'; },
barsAll: 'XP по дням', barsAllNote: 'С 2 ноября, по сферам',
jobH: 'Поиск работы', jobHNote: 'Как идёт длинный квест',
jobRows: [['Резюме обновлено', '24 ноя', true], ['Откликов отправлено', '7', true], ['Подготовка к интервью', '2 ч', true], ['Интервью', '5 дек', false]]
};
}
pent(cx, cy, R, vals) {
return vals.map(function (v, i) {
var ang = (-90 + 72 * i) * Math.PI / 180;
return { x: cx + R * v * Math.cos(ang), y: cy + R * v * Math.sin(ang) };
});
}
pstr(pts) {
return pts.map(function (p) { return p.x.toFixed(1) + ',' + p.y.toFixed(1); }).join(' ');
}
shell(L) {
var self = this;
var on = function (code) {
var a = L === code;
var c = self.colors();
return { on: a, bg: a ? c.fg : 'transparent', fg: a ? c.bg : c.fg, pick: function () { self.setState({ lang: code }); } };
};
var o = L === 'ru' ? 'en' : 'ru';
return { ru: on('ru'), en: on('en'), other: { label: o.toUpperCase(), pick: function () { self.setState({ lang: o }); } } };
}
"""

TODAY = r"""class Component extends DCLogic {
cur() {
return Object.assign({ draft: '', added: [], listening: false }, this.state || {});
}
""" + COMMON + r"""
parse(text) {
var x = text.toLowerCase();
var mm = x.match(/\d+/);
var r = function (k, cat, xp, withMin) { return { k: k, cat: cat, xp: xp, mins: withMin && mm ? mm[0] : '' }; };
if (/скакал|прыг|jump|rope/.test(x)) return r('rope', 'h', 30, true);
if (/медит|meditat/.test(x)) return r('med', 'm', 20, true);
if (/настроени|mood/.test(x)) return r('mood', 'm', 5, false);
if (/отлож|накоп|saved|put aside/.test(x)) return r('save', 'g', 20, false);
if (/расход|потрат|expens|spent/.test(x)) return r('spend', 'g', 10, false);
if (/резюме|resume|\bcv\b/.test(x)) return r('cv', 'e', 20, false);
if (/отклик|applied|application/.test(x)) return r('apply', 'e', 10, false);
if (/собес|интервью|interview/.test(x)) return r('prep', 'd', 20, true);
if (/знаком|нетворк|network|referral/.test(x)) return r('net', 'e', 10, false);
if (/учил|читал|курс|read|learn|stud|course/.test(x)) return r('learn', 'd', 20, true);
if (/работал|задач|worked|task|focus/.test(x)) return r('work', 'e', 20, true);
return { k: 'other', cat: null, xp: 0, mins: '' };
}
add(text) {
var t = (text || '').trim();
if (!t) return;
var self = this;
var now = new Date();
var hh = now.getHours(), mi = now.getMinutes();
var stamp = (hh < 10 ? '0' : '') + hh + ':' + (mi < 10 ? '0' : '') + mi;
var parts = t.split(/\s+и\s+|\s+and\s+|,\s*|\s+потом\s+|\s+then\s+/i).filter(function (p) { return p.trim(); });
var made = parts.map(function (part) {
var p = self.parse(part);
p.time = stamp;
p.text = part.trim();
return p;
});
this.setState({ draft: '', listening: false, added: this.cur().added.concat(made) });
}
assign(cat) {
var list = this.cur().added.slice();
var last = Object.assign({}, list[list.length - 1], { cat: cat, xp: 10 });
list[list.length - 1] = last;
this.setState({ added: list });
}
undo() {
this.setState({ added: this.cur().added.slice(0, -1) });
}
renderVals() {
var self = this;
var s = this.cur();
var jv = s.jobVis === undefined ? 1 : s.jobVis;
var L = this.lang();
var t = this.dict(L);
var c = this.colors();
var keys = ['h', 'm', 'g', 'e', 'd'];
var base = [
{ time: '08:00', textKey: 'woke', k: 'wake', cat: 'h', xp: 10, mins: '' },
{ time: '12:30', textKey: 'ate', k: 'meal', cat: 'h', xp: 10, mins: '' }
];
var all = base.concat(s.added);
var sum = { h: 0, m: 0, g: 0, e: 0, d: 0 };
var xp = 0, rope = false, med = false;
all.forEach(function (e) {
if (e.cat) { sum[e.cat] += e.xp; xp += e.xp; }
if (e.k === 'rope') rope = true;
if (e.k === 'med') med = true;
});
var questDone = rope && med;
if (questDone) xp += 50;
var level = 1 + Math.floor(xp / 100);
var lastIdx = all.length - 1;
var step = function (done, label) {
return { label: label, bg: done ? c.fg : 'transparent', border: done ? c.fg : c.dim, mark: done ? c.bg : 'transparent', color: done ? c.dim : c.fg, deco: done ? 'line-through' : 'none' };
};
var empty = keys.filter(function (k) { return sum[k] === 0; });
var vals = keys.map(function (k) { return 0.16 + 0.84 * Math.min(1, sum[k] / 40); });
var pts = this.pent(160, 136, 74, vals);
var ring = this.pent(160, 136, 74, [1, 1, 1, 1, 1]);
var cnt = { cv: 0, apply: 0, prep: 0, net: 0 };
all.forEach(function (e) { if (cnt[e.k] !== undefined) cnt[e.k]++; });
var jd = [cnt.cv > 0, cnt.apply >= 5, cnt.prep > 0, cnt.net > 0];
var jn = jd.filter(function (x) { return x; }).length;
var strip = [];
for (var i = 0; i < 14; i++) strip.push({ bg: i === 13 ? c.fg : c.track });
return {
t: t, c: c, sh: this.shell(L),
level: level, xpText: (xp % 100) + ' / 100', xpW: (xp % 100) + '%',
q1: step(rope, t.q1), q2: step(med, t.q2), questState: questDone ? t.qDone : t.qLeft,
entries: all.map(function (e, i) {
var has = !!e.cat;
return {
text: e.textKey ? t[e.textKey] : e.text, time: e.time,
has: has, ask: !has,
dot: has ? c[e.cat] : c.track,
label: t.act[e.k] + (e.mins ? ' · ' + e.mins + ' ' + t.min : ''),
sphere: has ? t.sph[e.cat] : '',
xpText: '+' + e.xp + ' XP',
canUndo: i === lastIdx && i >= base.length,
undo: function () { self.undo(); },
opts: keys.map(function (k) { return { label: t.sph[k], dot: c[k], run: function () { self.assign(k); } }; })
};
}),
chips: t.chips.filter(function (x, i) { return !(i === 0 && rope) && !(i === 1 && med); }).map(function (x) {
return { label: x, run: function () { self.add(x); } };
}),
job: { steps: t.jobSteps.map(function (l, i) { return step(jd[i], i === 1 ? l + ' · ' + Math.min(5, cnt.apply) + '/5' : l); }), line: jn + t.jobOf, w: (jn * 25) + '%', vis: t.visFor + t.visOpts[jv], slash: jv === 0 ? 'transparent' : 'currentColor', hidden: jv !== 0, cycle: function () { self.setState({ jobVis: (jv + 1) % 3 }); } },
radar: this.pstr(pts),
vdots: ring.map(function (p, i) { return { left: (p.x - 4.5).toFixed(1) + 'px', top: (p.y - 4.5).toFixed(1) + 'px', color: sum[keys[i]] > 0 ? c[keys[i]] : c.line }; }),
today: this.pent(14, 14, 9, [1, 1, 1, 1, 1]).map(function (p, i) { var on = sum[keys[i]] > 0; var r = on ? 4 : 2; return { left: (p.x - r).toFixed(1) + 'px', top: (p.y - r).toFixed(1) + 'px', size: (2 * r) + 'px', color: on ? c[keys[i]] : c.dim }; }),
sum: sum,
dots: keys.map(function (k) { return { color: sum[k] > 0 ? c[k] : c.track }; }),
balanceLine: empty.length ? (5 - empty.length) + t.of5 + ' · ' + t.emptyNow.toLowerCase() + empty.map(function (k) { return t.sph[k].toLowerCase(); }).join(', ') : t.allFive,
strip: strip, activeLine: t.active(1),
draft: s.draft, hasDraft: !!s.draft.trim(), noDraft: !s.draft.trim(),
listening: s.listening, typing: !s.listening,
onDraft: function (ev) { self.setState({ draft: ev.target.value }); },
onKey: function (ev) { if (ev.key === 'Enter') self.add(self.cur().draft); },
submit: function () { self.add(self.cur().draft); },
micStart: function () { self.setState({ listening: true }); },
micCancel: function () { self.setState({ listening: false }); },
micDone: function () { self.setState({ listening: false, draft: t.voiceSample }); }
};
}
}
"""

PROGRESS = r"""class Component extends DCLogic {
""" + COMMON + r"""
renderVals() {
var self = this;
var L = this.lang();
var t = this.dict(L);
var c = this.colors();
var keys = ['h', 'm', 'g', 'e', 'd'];
var bias = [1.2, 0.9, 0.6, 1.1, 0.8];
var rnd = function (i, j) { var x = Math.sin(i * 12.9898 + j * 78.233) * 43758.5453; return x - Math.floor(x); };
var days = [];
for (var i = 0; i < 35; i++) {
var nov = i < 29;
var num = nov ? i + 2 : i - 28;
var future = i > 31;
var p = 0.34 + 0.12 * Math.floor(i / 7);
var rest = rnd(i, 9) < 0.12;
var v = keys.map(function (k, j) { return (!future && !rest && rnd(i, j) < p * bias[j]) ? 10 * (1 + Math.floor(rnd(i, j + 5) * 4)) : 0; });
if (i === 31) v = [40, 20, 0, 10, 0];
days.push({ i: i, num: num, mon: nov ? 0 : 1, future: future, v: v, total: v.reduce(function (a, b) { return a + b; }, 0), n: v.filter(function (x) { return x > 0; }).length });
}
var ring = this.pent(20, 20, 12, [1, 1, 1, 1, 1]);
var dayName = function (d) { return t.dayLabel(d.num, t.mon[d.mon]); };
var tip = function (d) {
if (d.future) return dayName(d);
if (!d.total) return dayName(d) + ': ' + t.rest;
return dayName(d) + ': ' + keys.filter(function (k, j) { return d.v[j] > 0; }).map(function (k) { return t.sph[k] + ' ' + d.v[keys.indexOf(k)]; }).join(', ');
};
var total = 0, lv = 1, need = 100;
days.forEach(function (d) { total += d.total; });
var left = total;
while (left >= need) { left -= need; lv++; need = 100 * lv; }
var last14 = days.slice(18, 32);
var act = last14.filter(function (d) { return d.total > 0; }).length;
var best = days.slice().sort(function (a, b) { return (b.n - a.n) || (b.total - a.total); })[0];
var scale = 168 / 200;
var sumRange = function (a, b) { var r = [0, 0, 0, 0, 0], n = [0, 0, 0, 0, 0]; days.slice(a, b).forEach(function (d) { d.v.forEach(function (x, j) { r[j] += x; if (x > 0) n[j]++; }); }); return { xp: r, n: n }; };
var cur7 = sumRange(25, 32), prev7 = sumRange(18, 25);
var mx7 = Math.max.apply(null, cur7.xp);
var lagJ = 0;
cur7.n.forEach(function (x, j) { if (x < cur7.n[lagJ]) lagJ = j; });
var fullDays = days.filter(function (d) { return d.n === 5; }).length;
var weekNames = L === 'en' ? ['Nov 2–8', 'Nov 9–15', 'Nov 16–22', 'Nov 23–29', t.thisWeek] : ['2–8 ноя', '9–15 ноя', '16–22 ноя', '23–29 ноя', t.thisWeek];
var outer = this.pent(60, 60, 44, [1, 1, 1, 1, 1]);
return {
t: t, c: c, sh: this.shell(L),
level: lv, xpText: left + ' / ' + need, xpW: Math.round(100 * left / need) + '%',
facts: t.facts(lv, total, act, dayName(best)),
wd: t.wd.map(function (x) { return { label: x }; }),
days: days.map(function (d) {
var today = d.i === 31;
return {
num: String(d.num),
tip: tip(d),
border: today ? c.fg : 'transparent',
numColor: c.dim,
numWeight: today ? 700 : 400,
core: d.n === 5 ? c.fg : 'transparent',
ring: !d.future,
fill: d.n === 5 ? c.fg : 'transparent',
numColor2: d.n === 5 ? c.bg : (d.future ? c.dim : c.fg),
segs: keys.map(function (k, j) { return { color: d.v[j] > 0 ? c[k] : c.track, off: (-(j * 25.133) - 1.9).toFixed(2) }; })
};
}),
bento: {
lv: String(lv), next: t.toNext2 + ' ' + (lv + 1) + ' · ' + (need - left) + ' XP', dash: (213.6 * left / need).toFixed(1) + ' 213.6',
total: String(total), week: '+' + days.slice(28, 32).reduce(function (a, d) { return a + d.total; }, 0) + ' XP ' + t.perWeek,
act: String(act), tiles: last14.map(function (d) { return { bg: d.total > 0 ? c.acc : c.track }; }),
full: String(fullDays), best: t.best + dayName(best),
fullDots: keys.map(function (k) { return { color: c[k] }; })
},
stats: [
{ n: String(lv), l: t.stLevel, s: left + ' / ' + need + ' XP' },
{ n: String(total), l: t.stTotal, s: '' },
{ n: act + ' / 14', l: t.stActive, s: '' },
{ n: String(fullDays), l: t.stFull, s: '' }
],
sph7: keys.map(function (k, j) {
var a = cur7.xp[j], b = prev7.xp[j];
var dl = b ? Math.round((a - b) / b * 100) : 0;
return { label: t.sph[k], color: c[k], xp: a + ' XP', w: Math.round(100 * a / mx7) + '%', delta: dl === 0 ? t.same : (dl > 0 ? '+' : '−') + Math.abs(dl) + '%', dcol: dl < 0 ? c.dim : c.fg };
}),
lagLine: t.lag(t.sph[keys[lagJ]], cur7.n[lagJ]),
jobRows: t.jobRows.map(function (r) { return { label: r[0], val: r[1], bg: r[2] ? c.fg : 'transparent', border: r[2] ? c.fg : c.dim, mark: r[2] ? c.bg : 'transparent' }; }),
barsAll: days.slice(0, 32).map(function (d) {
var show = d.i % 7 === 0 || d.i === 31 || d.i === 29;
return {
num: show ? (d.num === 1 ? (L === 'en' ? 'Dec 1' : '1 дек') : String(d.num)) : '', tip: tip(d), gap: (d.i % 7 === 0 && d.i > 0) ? '8px' : '0px',
weight: d.i === 31 ? 700 : 400, color: d.i === 31 ? c.fg : c.dim,
segs: keys.map(function (k, j) { return { h: (d.v[j] * scale).toFixed(1) + 'px', color: c[k], show: d.v[j] > 0 }; }).filter(function (x) { return x.show; })
};
}),
bars: last14.map(function (d) {
return {
num: String(d.num), tip: tip(d), weight: d.i === 31 ? 700 : 400, color: d.i === 31 ? c.fg : c.dim,
segs: keys.map(function (k, j) { return { h: (d.v[j] * scale).toFixed(1) + 'px', color: c[k], show: d.v[j] > 0 }; }).filter(function (x) { return x.show; })
};
}),
legend: keys.map(function (k) { return { label: t.sph[k], color: c[k] }; }),
weeks: weekNames.map(function (name, w) {
var ds = days.slice(w * 7, w * 7 + 7).filter(function (d) { return !d.future; });
var avg = keys.map(function (k, j) { return ds.reduce(function (a, d) { return a + d.v[j]; }, 0) / (ds.length * 40); });
var mx = 0.75;
var wt = ds.reduce(function (a, d) { return a + d.total; }, 0);
return {
name: name, xp: wt + ' XP',
pts: self.pstr(self.pent(60, 60, 44, avg.map(function (a) { return 0.1 + 0.9 * Math.min(1, a / mx); }))),
grid: self.pstr(outer),
vd: outer.map(function (p, j) { return { left: (p.x - 3.5).toFixed(1) + 'px', top: (p.y - 3.5).toFixed(1) + 'px', color: c[keys[j]] }; })
};
})
};
}
}
"""

def head(title):
    return """<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<title>""" + title + """</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Literata:wght@500;600&amp;family=Golos+Text:wght@400;500;600;700&amp;display=swap">
<style>
body{margin:0}
a{color:inherit;text-decoration:none}a:hover{color:inherit}
::selection{background:#F3D2C4;color:#171614}
input{caret-color:#C2481F;outline:none}
input::placeholder,textarea::placeholder{color:inherit;opacity:.6}
textarea{caret-color:#C2481F}
button:focus-visible,a:focus-visible{outline:2px solid #C2481F;outline-offset:2px}
.field:focus-within{border-color:#C2481F !important}
.tap{transition:transform .25s cubic-bezier(.16,1,.3,1),opacity .2s}
.tap:hover{opacity:.82}
.tap:active{transform:scale(.97)}
.nav:hover{background:rgba(127,118,100,.14)}
.num{font-variant-numeric:tabular-nums}
.scroll{scrollbar-width:thin;scrollbar-color:rgba(127,118,100,.4) transparent}
@media (prefers-reduced-motion: reduce){.tap{transition:none}}
</style>
</helmet>
"""

def tail(w, logic):
    return """</x-dc>
<script type="text/x-dc" data-dc-script data-props='{"lang":{"editor":"enum","options":["Русский","English"],"default":"Русский"},"theme":{"editor":"enum","options":["светлая","тёмная"],"default":"светлая"},"$preview":{"width":""" + str(w) + ""","height":844}}'>
""" + logic + """</script>
</body>
</html>
"""

LANGM = '<a href="#" class="tap" aria-label="{{t.settings}}" style="flex: none; width: 44px; height: 44px; box-sizing: border-box; border-radius: 50%; border: 1px solid {{c.line}}; color: {{c.fg}}; display: flex; align-items: center; justify-content: center"><svg width="18" height="18" viewBox="0 0 18 18" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M2 5.5h7M13 5.5h3M2 12.5h3M9 12.5h7"></path><circle cx="11" cy="5.5" r="2"></circle><circle cx="7" cy="12.5" r="2"></circle></svg></a>'

LANG = """<div role="group" aria-label="{{t.langLabel}}" style="display: flex; gap: 2px; padding: 2px; border-radius: 24px; border: 1px solid {{c.line}}; align-self: flex-start">
<button type="button" class="tap" onClick="{{ sh.ru.pick }}" aria-pressed="{{ sh.ru.on }}" style="min-width: 48px; min-height: 44px; border: 0; border-radius: 22px; background: {{sh.ru.bg}}; color: {{sh.ru.fg}}; font-family: inherit; font-size: 13px; font-weight: 600; cursor: pointer">RU</button>
<button type="button" class="tap" onClick="{{ sh.en.pick }}" aria-pressed="{{ sh.en.on }}" style="min-width: 48px; min-height: 44px; border: 0; border-radius: 22px; background: {{sh.en.bg}}; color: {{sh.en.fg}}; font-family: inherit; font-size: 13px; font-weight: 600; cursor: pointer">EN</button>
</div>"""

def navlink(key, active):
    if active:
        return '<a href="#" aria-current="page" style="min-height: 44px; padding: 0 12px; border-radius: 10px; display: flex; align-items: center; background: {{c.track}}; font-weight: 600">{{t.' + key + '}}</a>\n'
    return '<a href="#" class="nav" style="min-height: 44px; padding: 0 12px; border-radius: 10px; display: flex; align-items: center; color: {{c.dim}}">{{t.' + key + '}}</a>\n'

def sidebar(active):
    return SIDE.replace('NAVLINKS', ''.join(navlink(k, k == active) for k in ['today', 'progress', 'quests', 'people', 'hero'])).replace('SETLINK', navlink('settings', active == 'settings'))

SIDE = """<aside style="flex: 0 0 220px; box-sizing: border-box; padding: 28px 20px 24px; border-right: 1px solid {{c.line}}; display: flex; flex-direction: column; gap: 28px">
<div style="padding: 0 12px; font-family: SERIF; font-size: 26px; font-weight: 600; line-height: 1.1; letter-spacing: -0.01em">Life</div>
<nav aria-label="{{t.sections}}" style="display: flex; flex-direction: column; gap: 2px">
NAVLINKS</nav>
<div style="margin-top: auto; display: flex; flex-direction: column; gap: 20px; padding: 0 12px">
<div style="display: flex; flex-direction: column; gap: 8px">
<div style="display: flex; flex-direction: column">
<div style="font-family: SERIF; font-size: 19px; font-weight: 600; line-height: 1.2">{{t.name}}</div>
<div style="font-size: 13px; color: {{c.dim}}">{{t.role}}</div>
</div>
<div aria-hidden="true" style="height: 4px; border-radius: 2px; background: {{c.track}}"><div style="width: {{xpW}}; height: 4px; border-radius: 2px; background: {{c.acc}}; transition: width .6s cubic-bezier(.16,1,.3,1)"></div></div>
<div class="num" style="display: flex; justify-content: space-between; gap: 8px; font-size: 13px"><span style="font-weight: 600">{{t.level}} {{level}}</span><span style="color: {{c.dim}}">{{xpText}} XP</span></div>
</div>
</div>
SETLINK</aside>
"""

CHECK = '<span aria-hidden="true" style="flex: none; width: 22px; height: 22px; box-sizing: border-box; border-radius: 50%; border: 1.5px solid {{Q.border}}; background: {{Q.bg}}; display: flex; align-items: center; justify-content: center"><svg width="12" height="12" viewBox="0 0 12 12" fill="none" stroke="{{Q.mark}}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M2.5 6.2l2.4 2.4 4.6-5"></path></svg></span>'

def quest(fs):
    row = '<div style="display: flex; align-items: center; gap: 10px; min-height: 30px">' + CHECK + '<span style="color: {{Q.color}}; text-decoration: {{Q.deco}}">{{Q.label}}</span></div>\n'
    return ("""<section style="box-sizing: border-box; padding: 18px 20px; border-radius: 18px; background: {{c.card}}; border: 1px solid {{c.line}}; box-shadow: {{c.shadow}}; display: flex; flex-direction: column; gap: 10px">
<div style="display: flex; align-items: baseline; justify-content: space-between; gap: 12px">
<h2 style="margin: 0; font-family: SERIF; font-size: FSpx; font-weight: 600; line-height: 1.2">{{t.quest}}</h2>
<div class="num" style="font-size: 14px; font-weight: 600; color: {{c.acc}}">+50 XP</div>
</div>
<div style="display: flex; flex-direction: column; gap: 2px">
""" + row.replace('Q.', 'q1.') + row.replace('Q.', 'q2.') + """</div>
<div style="font-size: 13px; color: {{c.dim}}">{{questState}}</div>
</section>""").replace('FS', str(fs))

ENTRIES = """<sc-for list="{{ entries }}" as="e" hint-placeholder-count="2">
<div style="display: flex; flex-direction: column; gap: 4px">
<div style="align-self: flex-end; max-width: 82%; box-sizing: border-box; padding: 9px 14px; border-radius: 18px 18px 4px 18px; background: {{c.track}}">{{e.text}} <span class="num" style="font-size: 13px; color: {{c.dim}}">{{e.time}}</span></div>
<sc-if value="{{ e.has }}" hint-placeholder-val="{{ true }}">
<div style="display: flex; flex-wrap: wrap; align-items: center; gap: 0 8px; min-height: 32px">
<span aria-hidden="true" style="flex: none; width: 9px; height: 9px; border-radius: 50%; background: {{e.dot}}"></span>
<span style="font-weight: 500">{{e.label}}</span>
<span style="color: {{c.dim}}">{{e.sphere}}</span>
<span class="num" style="font-weight: 700">{{e.xpText}}</span>
<sc-if value="{{ e.canUndo }}" hint-placeholder-val="{{ false }}">
<button type="button" class="tap" onClick="{{ e.undo }}" style="min-height: 44px; padding: 0 6px; background: transparent; border: 0; color: {{c.dim}}; font-family: inherit; font-size: 14px; text-decoration: underline; text-underline-offset: 3px; cursor: pointer">{{t.undo}}</button>
</sc-if>
</div>
</sc-if>
<sc-if value="{{ e.ask }}" hint-placeholder-val="{{ false }}">
<div style="display: flex; flex-direction: column; gap: 8px">
<div>{{t.ask}}</div>
<div style="display: flex; flex-wrap: wrap; gap: 6px">
<sc-for list="{{ e.opts }}" as="o" hint-placeholder-count="5">
<button type="button" class="tap" onClick="{{ o.run }}" style="min-height: 44px; padding: 0 14px; border-radius: 22px; background: {{c.card}}; border: 1px solid {{c.line}}; color: {{c.fg}}; font-family: inherit; font-size: 14px; font-weight: 500; display: flex; align-items: center; gap: 8px; cursor: pointer"><span aria-hidden="true" style="width: 9px; height: 9px; border-radius: 50%; background: {{o.dot}}"></span>{{o.label}}</button>
</sc-for>
</div>
</div>
</sc-if>
</div>
</sc-for>"""

CHIPS = """<sc-for list="{{ chips }}" as="chip" hint-placeholder-count="3">
<button type="button" class="tap" onClick="{{ chip.run }}" style="flex: none; min-height: 44px; padding: 0 14px; border-radius: 22px; background: transparent; border: 1px solid {{c.line}}; color: {{c.fg}}; font-family: inherit; font-size: 14px; white-space: nowrap; cursor: pointer">{{chip.label}}</button>
</sc-for>"""

MIC = '<svg width="18" height="18" viewBox="0 0 18 18" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="6.5" y="2" width="5" height="9" rx="2.5"></rect><path d="M3.5 9a5.5 5.5 0 0 0 11 0M9 14.5V16.5"></path></svg>'
UP = '<svg width="18" height="18" viewBox="0 0 18 18" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 15V3M4 8l5-5 5 5"></path></svg>'

def composer(ph):
    return ("""<sc-if value="{{ typing }}" hint-placeholder-val="{{ true }}">
<div class="field" style="display: flex; align-items: center; gap: 8px; padding: 6px 6px 6px 20px; border-radius: 28px; background: {{c.card}}; border: 1px solid {{c.line}}; box-shadow: {{c.shadow}}">
<input type="text" aria-label="{{t.ph}}" placeholder="{{t.PH}}" value="{{ draft }}" onChange="{{ onDraft }}" onKeyDown="{{ onKey }}" style="flex: 1; min-width: 0; min-height: 48px; background: transparent; border: 0; color: {{c.fg}}; font-family: inherit; font-size: 16px">
<sc-if value="{{ noDraft }}" hint-placeholder-val="{{ true }}">
<button type="button" class="tap" onClick="{{ micStart }}" aria-label="{{t.say}}" style="flex: none; width: 48px; height: 48px; border: 0; border-radius: 50%; background: {{c.fg}}; color: {{c.bg}}; display: flex; align-items: center; justify-content: center; cursor: pointer">""" + MIC + """</button>
</sc-if>
<sc-if value="{{ hasDraft }}" hint-placeholder-val="{{ false }}">
<button type="button" class="tap" onClick="{{ submit }}" aria-label="{{t.send}}" style="flex: none; width: 48px; height: 48px; border: 0; border-radius: 50%; background: {{c.acc}}; color: {{c.accFg}}; display: flex; align-items: center; justify-content: center; cursor: pointer">""" + UP + """</button>
</sc-if>
</div>
</sc-if>
<sc-if value="{{ listening }}" hint-placeholder-val="{{ false }}">
<div style="display: flex; flex-wrap: wrap; align-items: center; gap: 8px 12px; padding: 6px 6px 6px 20px; border-radius: 28px; background: {{c.card}}; border: 1.5px solid {{c.acc}}; box-shadow: {{c.shadow}}">
<span aria-hidden="true" style="flex: none; width: 10px; height: 10px; border-radius: 50%; background: {{c.acc}}"></span>
<div aria-live="polite" style="flex: 1; min-width: 120px; min-height: 48px; display: flex; align-items: center">{{t.listening}}</div>
<button type="button" class="tap" onClick="{{ micCancel }}" style="flex: none; min-height: 44px; padding: 0 14px; border: 1px solid {{c.line}}; border-radius: 22px; background: transparent; color: {{c.fg}}; font-family: inherit; font-size: 14px; cursor: pointer">{{t.cancel}}</button>
<button type="button" class="tap" onClick="{{ micDone }}" style="flex: none; min-height: 44px; padding: 0 16px; border: 0; border-radius: 22px; background: {{c.acc}}; color: {{c.accFg}}; font-family: inherit; font-size: 14px; font-weight: 600; cursor: pointer">{{t.done}}</button>
</div>
</sc-if>""").replace('PH', ph)

def vlabel(pos, align, key):
    return '<div style="position: absolute; ' + pos + '; text-align: ' + align + '; line-height: 1.25"><div style="font-size: 12px; color: {{c.dim}}">{{t.sph.' + key + '}}</div><div class="num" style="font-size: 15px; font-weight: 600">{{sum.' + key + '}}</div></div>\n'

RAIL = """<aside style="flex: 0 0 368px; box-sizing: border-box; padding: 40px 24px 28px; border-left: 1px solid {{c.line}}; display: flex; flex-direction: column; gap: 12px">
<h2 style="margin: 0; font-family: SERIF; font-size: 20px; font-weight: 600; line-height: 1.2">{{t.balance}}</h2>
<div style="position: relative; width: 320px; height: 250px">
<svg width="320" height="250" viewBox="0 0 320 250" aria-hidden="true" style="position: absolute; left: 0; top: 0">
<polygon points="160,62 230.4,113.1 203.5,195.9 116.5,195.9 89.6,113.1" fill="none" stroke="{{c.line}}" stroke-width="1.5"></polygon>
<polygon points="160,99 195.2,124.6 181.7,165.9 138.3,165.9 124.8,124.6" fill="none" stroke="{{c.line}}" stroke-width="1"></polygon>
<polygon points="{{ radar }}" fill="{{c.acc}}" fill-opacity="0.16" stroke="{{c.acc}}" stroke-width="2" stroke-linejoin="round"></polygon>
</svg>
<sc-for list="{{ vdots }}" as="v" hint-placeholder-count="5">
<span aria-hidden="true" style="position: absolute; left: {{v.left}}; top: {{v.top}}; width: 9px; height: 9px; border-radius: 50%; background: {{v.color}}; box-shadow: 0 0 0 3px {{c.bg}}"></span>
</sc-for>
""" + vlabel('left: 0; right: 0; top: 12px', 'center', 'h') + vlabel('left: 242px; top: 94px', 'left', 'm') + vlabel('left: 204px; top: 208px', 'left', 'g') + vlabel('right: 204px; top: 208px', 'right', 'e') + vlabel('right: 242px; top: 94px', 'right', 'd') + """</div>
<div style="font-size: 14px; color: {{c.dim}}; text-wrap: pretty">{{balanceLine}}</div>
<div style="margin-top: 12px; padding-top: 20px; border-top: 1px solid {{c.line}}; display: flex; flex-direction: column; gap: 10px">
<div aria-hidden="true" style="display: flex; gap: 4px">
<sc-for list="{{ strip }}" as="d" hint-placeholder-count="14"><span style="flex: 1; height: 18px; border-radius: 5px; background: {{d.bg}}"></span></sc-for>
</div>
<div style="font-size: 14px; color: {{c.dim}}">{{activeLine}}</div>
</div>
<section style="margin-top: 12px; padding-top: 20px; border-top: 1px solid {{c.line}}; display: flex; flex-direction: column; gap: 8px">
<div style="display: flex; flex-direction: column; gap: 2px">
<h2 style="margin: 0; font-family: SERIF; font-size: 20px; font-weight: 600; line-height: 1.2">{{t.job}}</h2>
<div class="num" style="font-size: 13px; color: {{c.dim}}">{{t.jobNote}}</div>
</div>
<button type="button" class="tap" onClick="{{ job.cycle }}" title="{{t.visHint}}" style="align-self: flex-start; min-height: 44px; padding: 0 14px 0 12px; border-radius: 22px; border: 1px solid {{c.line}}; background: transparent; color: {{c.fg}}; font-family: inherit; font-size: 14px; display: flex; align-items: center; gap: 8px; cursor: pointer"><svg width="18" height="18" viewBox="0 0 18 18" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="flex: none"><path d="M1.5 9s2.8-5 7.5-5 7.5 5 7.5 5-2.8 5-7.5 5-7.5-5-7.5-5z"></path><circle cx="9" cy="9" r="2.2"></circle><path d="M3 15.5L15 2.5" stroke="{{job.slash}}"></path></svg><span>{{job.vis}}</span></button>
<div style="display: flex; flex-direction: column; gap: 2px">
<sc-for list="{{ job.steps }}" as="j" hint-placeholder-count="4">
<div style="display: flex; align-items: center; gap: 10px; min-height: 30px">""" + CHECK.replace('Q.', 'j.') + """<span style="color: {{j.color}}; text-decoration: {{j.deco}}">{{j.label}}</span></div>
</sc-for>
</div>
</section>
</aside>
"""

ROOT = """<div style="min-height: 100vh; display: flex; flex-wrap: wrap; background: {{c.bg}}; color: {{c.fg}}; font-family: 'Golos Text', system-ui, sans-serif; font-size: 16px; line-height: 1.45">
"""

desk = head("Life — сегодня, веб") + ROOT + sidebar('today') + """
<main style="flex: 1 1 480px; min-width: 0; min-height: 100vh; box-sizing: border-box; padding: 40px 32px 28px; display: flex; flex-direction: column; align-items: center">
<div style="width: 100%; max-width: 640px; flex: 1; display: flex; flex-direction: column; gap: 24px">
<header style="display: flex; flex-direction: column; gap: 6px">
<h1 style="margin: 0; font-family: SERIF; font-size: 40px; font-weight: 500; line-height: 1.1; letter-spacing: -0.015em">{{t.hello}}</h1>
<div style="font-size: 15px; color: {{c.dim}}">{{t.date}}</div>
</header>
""" + quest(20) + """
<div style="display: flex; flex-direction: column; gap: 16px">
""" + ENTRIES + """
</div>
<div style="margin-top: auto; position: sticky; bottom: 0; display: flex; flex-direction: column; gap: 12px; padding: 12px 0 28px; margin-bottom: -28px; background: {{c.bg}}">
<div style="display: flex; flex-wrap: wrap; gap: 8px">
""" + CHIPS + """
</div>
""" + composer('phLong') + """
</div>
</div>
</main>
""" + RAIL + """</div>
""" + tail(1280, TODAY)

def mnav(active):
    s = '<nav aria-label="{{t.sections}}" style="flex: none; display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 2px">\n'
    for k in ['today', 'progress', 'quests', 'people', 'hero']:
        if k == active:
            s += '<a href="#" aria-current="page" style="height: 48px; border-radius: 12px; display: flex; align-items: center; justify-content: center; background: {{c.track}}; font-size: 13px; font-weight: 600">{{t.' + k + '}}</a>\n'
        else:
            s += '<a href="#" style="height: 48px; border-radius: 12px; display: flex; align-items: center; justify-content: center; font-size: 13px; color: {{c.dim}}">{{t.' + k + '}}</a>\n'
    return s + '</nav>\n'

DOTS = '<div aria-hidden="true" style="flex: none; position: relative; width: 28px; height: 28px"><sc-for list="{{ today }}" as="p" hint-placeholder-count="5"><span style="position: absolute; left: {{p.left}}; top: {{p.top}}; width: {{p.size}}; height: {{p.size}}; border-radius: 50%; background: {{p.color}}"></span></sc-for></div>'

MROOT = """<div style="width: 390px; height: 844px; box-sizing: border-box; padding: 20px 16px 10px; display: flex; flex-direction: column; gap: 14px; background: {{c.bg}}; color: {{c.fg}}; font-family: 'Golos Text', system-ui, sans-serif; font-size: 15px; line-height: 1.45">
"""

mob = head("Life — сегодня, телефон") + MROOT + """<header style="flex: none; display: flex; align-items: flex-start; justify-content: space-between; gap: 12px">
<div style="display: flex; flex-direction: column; gap: 2px; min-width: 0">
<h1 style="margin: 0; font-family: SERIF; font-size: 26px; font-weight: 500; line-height: 1.15; letter-spacing: -0.01em">{{t.hello}}</h1>
<div style="font-size: 13px; color: {{c.dim}}">{{t.date}}</div>
</div>
""" + LANGM + """
</header>
<section style="flex: none; display: flex; flex-direction: column; gap: 6px">
<div style="display: flex; align-items: center; justify-content: space-between; gap: 8px; font-size: 13px"><div class="num"><span style="font-weight: 600">{{t.level}} {{level}}</span> <span style="color: {{c.dim}}">· {{xpText}} XP</span></div>""" + DOTS + """</div>
<div aria-hidden="true" style="height: 4px; border-radius: 2px; background: {{c.track}}"><div style="width: {{xpW}}; height: 4px; border-radius: 2px; background: {{c.acc}}; transition: width .6s cubic-bezier(.16,1,.3,1)"></div></div>
</section>
""" + quest(18) + """
<section style="flex: none; display: flex; flex-direction: column; gap: 6px; padding: 0 4px">
<div style="display: flex; justify-content: space-between; gap: 8px; font-size: 14px"><span style="display: flex; align-items: center; gap: 6px; font-weight: 600">{{t.job}}<sc-if value="{{ job.hidden }}" hint-placeholder-val="{{ true }}"><span title="{{job.vis}}" style="display: flex; color: {{c.dim}}"><svg width="16" height="16" viewBox="0 0 18 18" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="flex: none"><path d="M1.5 9s2.8-5 7.5-5 7.5 5 7.5 5-2.8 5-7.5 5-7.5-5-7.5-5z"></path><circle cx="9" cy="9" r="2.2"></circle><path d="M3 15.5L15 2.5" stroke="currentColor"></path></svg></span></sc-if></span><span class="num" style="color: {{c.dim}}">{{job.line}}</span></div>
<div aria-hidden="true" style="height: 4px; border-radius: 2px; background: {{c.track}}"><div style="width: {{job.w}}; height: 4px; border-radius: 2px; background: {{c.fg}}"></div></div>
</section>
<section class="scroll" style="flex: 1; min-height: 0; overflow-y: auto; display: flex; flex-direction: column">
<div style="display: flex; flex-direction: column; gap: 12px">
""" + ENTRIES + """
</div>
</section>
<section style="flex: none; display: flex; flex-direction: column; gap: 8px">
<div class="scroll" style="display: flex; gap: 6px; overflow-x: auto">
""" + CHIPS + """
</div>
""" + composer('ph') + """
</section>
""" + mnav('today') + """</div>
""" + tail(390, TODAY)

def calendar(cell):
    return """<section style="display: flex; flex-direction: column; gap: 12px">
<div style="display: flex; flex-direction: column; gap: 2px">
<h2 style="margin: 0; font-family: SERIF; font-size: 20px; font-weight: 600; line-height: 1.2">{{t.cal}}</h2>
<div style="font-size: 14px; color: {{c.dim}}; text-wrap: pretty">{{t.calNote}}</div>
</div>
<div style="display: grid; grid-template-columns: repeat(7, minmax(0, 1fr)); gap: 4px">
<sc-for list="{{ wd }}" as="w" hint-placeholder-count="7"><div style="font-size: 12px; color: {{c.dim}}; text-align: center">{{w.label}}</div></sc-for>
<sc-for list="{{ days }}" as="d" hint-placeholder-count="35">
<div title="{{d.tip}}" style="height: CELLpx; box-sizing: border-box; border-radius: 14px; border: 1.5px solid {{d.border}}; background: {{c.card}}; display: flex; align-items: center; justify-content: center">
<div style="position: relative; width: 48px; height: 48px; display: flex; align-items: center; justify-content: center">
<sc-if value="{{ d.ring }}" hint-placeholder-val="{{ true }}">
<svg width="48" height="48" viewBox="0 0 48 48" aria-hidden="true" style="position: absolute; left: 0; top: 0; transform: rotate(-90deg)">
<circle cx="24" cy="24" r="15" fill="{{d.fill}}"></circle>
<sc-for list="{{ d.segs }}" as="g" hint-placeholder-count="5"><circle cx="24" cy="24" r="20" fill="none" stroke="{{g.color}}" stroke-width="5" stroke-linecap="round" stroke-dasharray="21.3 104.4" stroke-dashoffset="{{g.off}}"></circle></sc-for>
</svg>
</sc-if>
<span class="num" style="position: relative; font-size: 13px; line-height: 1; color: {{d.numColor2}}; font-weight: {{d.numWeight}}">{{d.num}}</span>
</div>
</div>
</sc-for>
</div>
""".replace('CELL', str(cell)) + """</section>
"""

LEGEND = """<div style="display: flex; flex-wrap: wrap; gap: 4px 16px; font-size: 13px">
<sc-for list="{{ legend }}" as="l" hint-placeholder-count="5"><div style="display: flex; align-items: center; gap: 6px"><span aria-hidden="true" style="width: 9px; height: 9px; border-radius: 50%; background: {{l.color}}"></span>{{l.label}}</div></sc-for>
</div>
"""

BARS = """<section style="display: flex; flex-direction: column; gap: 12px">
<div style="display: flex; flex-direction: column; gap: 2px">
<h2 style="margin: 0; font-family: SERIF; font-size: 20px; font-weight: 600; line-height: 1.2">{{t.bars}}</h2>
<div style="font-size: 14px; color: {{c.dim}}">{{t.barsNote}}</div>
</div>
<div style="display: flex; gap: 8px">
<div class="num" aria-hidden="true" style="flex: none; width: 24px; height: 168px; display: flex; flex-direction: column; justify-content: space-between; font-size: 11px; line-height: 1; color: {{c.dim}}; text-align: right"><span style="transform: translateY(-5px)">200</span><span>100</span><span style="transform: translateY(5px)">0</span></div>
<div style="flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 6px">
<div style="position: relative; height: 168px; border-top: 1px solid {{c.line}}; border-bottom: 1px solid {{c.dim}}; box-sizing: border-box">
<div aria-hidden="true" style="position: absolute; left: 0; right: 0; top: 50%; border-top: 1px solid {{c.line}}"></div>
<div style="position: absolute; inset: 0; display: flex; align-items: flex-end; gap: 4px">
<sc-for list="{{ bars }}" as="b" hint-placeholder-count="14">
<div title="{{b.tip}}" style="flex: 1; min-width: 0; height: 100%; display: flex; flex-direction: column-reverse; gap: 2px">
<sc-for list="{{ b.segs }}" as="g" hint-placeholder-count="3"><span style="flex: none; height: {{g.h}}; border-radius: 3px; background: {{g.color}}"></span></sc-for>
</div>
</sc-for>
</div>
</div>
<div class="num" aria-hidden="true" style="display: flex; gap: 4px; font-size: 11px; line-height: 1">
<sc-for list="{{ bars }}" as="b" hint-placeholder-count="14"><span style="flex: 1; min-width: 0; text-align: center; color: {{b.color}}; font-weight: {{b.weight}}">{{b.num}}</span></sc-for>
</div>
</div>
</div>
</section>
"""

H2 = '<h2 style="margin: 0; font-family: SERIF; font-size: 22px; font-weight: 600; line-height: 1.2">'
def head2(t, n):
    return '<div style="display: flex; flex-direction: column; gap: 2px">' + H2 + '{{t.' + t + '}}</h2><div style="font-size: 14px; color: {{c.dim}}; text-wrap: pretty">{{t.' + n + '}}</div></div>\n'

STATS = """<div style="display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); border-top: 1px solid {{c.line}}; border-bottom: 1px solid {{c.line}}">
<sc-for list="{{ stats }}" as="s" hint-placeholder-count="4">
<div style="padding: 16px 16px 16px 0; display: flex; flex-direction: column; gap: 2px">
<div class="num" style="font-family: SERIF; font-size: 34px; font-weight: 500; line-height: 1.1; letter-spacing: -0.01em">{{s.n}}</div>
<div style="font-size: 14px; color: {{c.dim}}">{{s.l}}</div>
<div class="num" style="font-size: 13px; color: {{c.dim}}">{{s.s}}</div>
</div>
</sc-for>
</div>
"""

SPH = """<section style="display: flex; flex-direction: column; gap: 14px">
""" + head2('sphW', 'sphWNote') + """<div style="display: flex; flex-direction: column">
<sc-for list="{{ sph7 }}" as="r" hint-placeholder-count="5">
<div style="display: grid; grid-template-columns: 150px minmax(0, 1fr) 64px 52px; align-items: center; gap: 12px; min-height: 40px; border-bottom: 1px solid {{c.line}}">
<div style="display: flex; align-items: center; gap: 8px; font-size: 15px"><span aria-hidden="true" style="flex: none; width: 9px; height: 9px; border-radius: 50%; background: {{r.color}}"></span>{{r.label}}</div>
<div aria-hidden="true" style="height: 8px; border-radius: 4px; background: {{c.track}}"><div style="width: {{r.w}}; height: 8px; border-radius: 4px; background: {{r.color}}"></div></div>
<div class="num" style="font-size: 14px; font-weight: 600; text-align: right">{{r.xp}}</div>
<div class="num" style="font-size: 13px; color: {{r.dcol}}; text-align: right">{{r.delta}}</div>
</div>
</sc-for>
</div>
<div style="font-size: 14px; text-wrap: pretty">{{lagLine}}</div>
</section>
"""

JOBH = """<section style="display: flex; flex-direction: column; gap: 14px">
""" + head2('jobH', 'jobHNote') + """<div style="display: flex; flex-direction: column">
<sc-for list="{{ jobRows }}" as="r" hint-placeholder-count="4">
<div style="display: flex; align-items: center; gap: 10px; min-height: 40px; border-bottom: 1px solid {{c.line}}">""" + CHECK.replace('Q.', 'r.') + """<span style="flex: 1">{{r.label}}</span><span class="num" style="font-weight: 600">{{r.val}}</span></div>
</sc-for>
</div>
</section>
"""

BARSALL = """<section style="display: flex; flex-direction: column; gap: 14px">
""" + head2('barsAll', 'barsAllNote') + """<div style="display: flex; gap: 8px">
<div class="num" aria-hidden="true" style="flex: none; width: 24px; height: 168px; display: flex; flex-direction: column; justify-content: space-between; font-size: 11px; line-height: 1; color: {{c.dim}}; text-align: right"><span style="transform: translateY(-5px)">200</span><span>100</span><span style="transform: translateY(5px)">0</span></div>
<div style="flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 6px">
<div style="position: relative; height: 168px; border-top: 1px solid {{c.line}}; border-bottom: 1px solid {{c.dim}}; box-sizing: border-box">
<div aria-hidden="true" style="position: absolute; left: 0; right: 0; top: 50%; border-top: 1px solid {{c.line}}"></div>
<div style="position: absolute; inset: 0; display: flex; align-items: flex-end; gap: 3px">
<sc-for list="{{ barsAll }}" as="b" hint-placeholder-count="32">
<div title="{{b.tip}}" style="flex: 1; min-width: 0; height: 100%; margin-left: {{b.gap}}; display: flex; flex-direction: column-reverse; gap: 2px">
<sc-for list="{{ b.segs }}" as="g" hint-placeholder-count="3"><span style="flex: none; height: {{g.h}}; border-radius: 3px; background: {{g.color}}"></span></sc-for>
</div>
</sc-for>
</div>
</div>
<div class="num" aria-hidden="true" style="display: flex; gap: 3px; font-size: 11px; line-height: 1">
<sc-for list="{{ barsAll }}" as="b" hint-placeholder-count="32"><span style="flex: 1; min-width: 0; margin-left: {{b.gap}}; white-space: nowrap; color: {{b.color}}; font-weight: {{b.weight}}">{{b.num}}</span></sc-for>
</div>
</div>
</div>
</section>
"""

BENTO = """<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 12px">
<div style="box-sizing: border-box; min-height: 148px; padding: 18px 20px; border-radius: 20px; background: {{c.fg}}; color: {{c.bg}}; display: flex; align-items: center; justify-content: space-between; gap: 12px">
<div style="display: flex; flex-direction: column; gap: 4px">
<div style="font-size: 14px; opacity: 0.75">{{t.stLevel}}</div>
<div class="num" style="font-family: SERIF; font-size: 52px; font-weight: 500; line-height: 1">{{bento.lv}}</div>
<div class="num" style="font-size: 13px; opacity: 0.75">{{bento.next}}</div>
</div>
<svg width="84" height="84" viewBox="0 0 84 84" aria-hidden="true" style="flex: none; transform: rotate(-90deg)"><circle cx="42" cy="42" r="34" fill="none" stroke="{{c.bg}}" stroke-opacity="0.18" stroke-width="8"></circle><circle cx="42" cy="42" r="34" fill="none" stroke="{{c.acc}}" stroke-width="8" stroke-linecap="round" stroke-dasharray="{{bento.dash}}"></circle></svg>
</div>
<div style="box-sizing: border-box; min-height: 148px; padding: 18px 20px; border-radius: 20px; background: {{c.card}}; border: 1px solid {{c.line}}; display: flex; flex-direction: column; justify-content: space-between; gap: 8px">
<div style="font-size: 14px; color: {{c.dim}}">{{t.stTotal}}</div>
<div class="num" style="font-family: SERIF; font-size: 44px; font-weight: 500; line-height: 1">{{bento.total}}</div>
<div class="num" style="font-size: 13px; font-weight: 600; color: {{c.acc}}">{{bento.week}}</div>
</div>
<div style="box-sizing: border-box; min-height: 148px; padding: 18px 20px; border-radius: 20px; background: {{c.card}}; border: 1px solid {{c.line}}; display: flex; flex-direction: column; justify-content: space-between; gap: 8px">
<div style="font-size: 14px; color: {{c.dim}}">{{t.stActive}}</div>
<div class="num" style="font-family: SERIF; font-size: 44px; font-weight: 500; line-height: 1">{{bento.act}}</div>
<div aria-hidden="true" style="display: grid; grid-template-columns: repeat(14, minmax(0, 1fr)); gap: 3px"><sc-for list="{{ bento.tiles }}" as="d" hint-placeholder-count="14"><span style="height: 12px; border-radius: 3px; background: {{d.bg}}"></span></sc-for></div>
</div>
<div style="box-sizing: border-box; min-height: 148px; padding: 18px 20px; border-radius: 20px; background: {{c.card}}; border: 1px solid {{c.line}}; display: flex; flex-direction: column; justify-content: space-between; gap: 8px">
<div style="font-size: 14px; color: {{c.dim}}">{{t.stFull}}</div>
<div style="display: flex; align-items: center; gap: 12px"><div class="num" style="font-family: SERIF; font-size: 44px; font-weight: 500; line-height: 1">{{bento.full}}</div><div aria-hidden="true" style="display: flex; gap: 3px"><sc-for list="{{ bento.fullDots }}" as="f" hint-placeholder-count="5"><span style="width: 10px; height: 10px; border-radius: 50%; background: {{f.color}}"></span></sc-for></div></div>
<div style="font-size: 13px; color: {{c.dim}}">{{bento.best}}</div>
</div>
</div>
"""

def weeks(scroll):
    wrap = 'display: flex; gap: 12px; overflow-x: auto' if scroll else 'display: flex; flex-wrap: wrap; gap: 12px'
    return """<section style="display: flex; flex-direction: column; gap: 12px">
<div style="display: flex; flex-direction: column; gap: 2px">
<h2 style="margin: 0; font-family: SERIF; font-size: 20px; font-weight: 600; line-height: 1.2">{{t.weeks}}</h2>
<div style="font-size: 14px; color: {{c.dim}}; text-wrap: pretty">{{t.weeksNote}}</div>
</div>
<div class="scroll" style=\"""" + wrap + """\">
<sc-for list="{{ weeks }}" as="w" hint-placeholder-count="5">
<div style="flex: none; width: 120px; display: flex; flex-direction: column; align-items: center; gap: 2px">
<div aria-hidden="true" style="position: relative; width: 120px; height: 116px">
<svg width="120" height="116" viewBox="0 0 120 116" style="position: absolute; left: 0; top: 0"><polygon points="{{ w.grid }}" fill="none" stroke="{{c.line}}" stroke-width="1"></polygon><polygon points="{{ w.pts }}" fill="{{c.acc}}" fill-opacity="0.18" stroke="{{c.acc}}" stroke-width="1.5" stroke-linejoin="round"></polygon></svg>
<sc-for list="{{ w.vd }}" as="v" hint-placeholder-count="5"><span style="position: absolute; left: {{v.left}}; top: {{v.top}}; width: 7px; height: 7px; border-radius: 50%; background: {{v.color}}"></span></sc-for>
</div>
<div style="font-size: 13px; color: {{c.dim}}">{{w.name}}</div>
<div class="num" style="font-size: 14px; font-weight: 600">{{w.xp}}</div>
</div>
</sc-for>
</div>
</section>
"""

pdesk = head("Life — прогресс, веб") + ROOT + sidebar('progress') + """
<main style="flex: 1 1 560px; min-width: 0; min-height: 100vh; box-sizing: border-box; padding: 40px 40px 40px; display: flex; flex-direction: column; align-items: center">
<div style="width: 100%; max-width: 960px; display: flex; flex-direction: column; gap: 32px">
<header style="display: flex; flex-wrap: wrap; align-items: baseline; justify-content: space-between; gap: 8px 24px">
<h1 style="margin: 0; font-family: SERIF; font-size: 40px; font-weight: 500; line-height: 1.1; letter-spacing: -0.015em">{{t.pTitle}}</h1>
<div style="font-size: 13px; color: {{c.dim}}">{{t.demo}}</div>
</header>
""" + BENTO + """<div style="display: flex; flex-wrap: wrap; gap: 40px 48px">
<div style="flex: 1 1 380px; min-width: 0; max-width: 440px">""" + calendar(66) + """</div>
<div style="flex: 1 1 360px; min-width: 0; display: flex; flex-direction: column; gap: 40px">""" + SPH + JOBH + """</div>
</div>
""" + BARSALL + LEGEND + weeks(False) + """
</div>
</main>
</div>
""" + tail(1280, PROGRESS)

pmob = head("Life — прогресс, телефон") + MROOT + """<header style="flex: none; display: flex; align-items: flex-start; justify-content: space-between; gap: 12px">
<h1 style="margin: 0; font-family: SERIF; font-size: 26px; font-weight: 500; line-height: 1.15; letter-spacing: -0.01em">{{t.pTitle}}</h1>
""" + LANGM + """
</header>
<div class="scroll" style="flex: 1; min-height: 0; overflow-y: auto; display: flex; flex-direction: column; gap: 28px">
<div style="display: flex; flex-direction: column; gap: 6px">
<div style="font-size: 13px; color: {{c.dim}}">{{t.demo}}</div>
""" + BENTO.replace('minmax(200px, 1fr)', 'minmax(150px, 1fr)').replace('font-size: 44px', 'font-size: 34px').replace('font-size: 52px', 'font-size: 40px').replace('min-height: 148px; padding: 18px 20px', 'min-height: 128px; padding: 14px 16px').replace('<svg width="84" height="84"', '<svg width="52" height="52"') + """</div>
""" + calendar(64) + SPH.replace('grid-template-columns: 150px minmax(0, 1fr) 64px 52px', 'grid-template-columns: 132px minmax(0, 1fr) 56px 44px') + BARS + LEGEND + JOBH + weeks(True) + """</div>
""" + mnav('progress') + """</div>
""" + tail(390, PROGRESS)

files = {'B-Terminal.dc.html': desk, 'B-Terminal-mobile.dc.html': mob, 'Progress.dc.html': pdesk, 'Progress-mobile.dc.html': pmob}
for name, body in files.items():
    body = body.replace('SERIF', SERIF)
    assert 'Q.' not in body and 'CELL' not in body
    open(os.path.join(out, name), 'w', encoding='utf-8').write(body)
    print(name, len(body))
