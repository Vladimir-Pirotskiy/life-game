import os, json
import build2 as b
out = b.out
EYE = '<svg width="16" height="16" viewBox="0 0 18 18" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="flex: none"><path d="M1.5 9s2.8-5 7.5-5 7.5 5 7.5 5-2.8 5-7.5 5-7.5-5-7.5-5z"></path><circle cx="9" cy="9" r="2.2"></circle><path d="M3 15.5L15 2.5" stroke="{{q.slash}}"></path></svg>'

PEOPLE = r"""class Component extends DCLogic {
""" + b.COMMON + r"""
renderVals() {
var self = this;
var L = this.lang();
var t = this.dict(L);
var c = this.colors();
var en = L === 'en';
var s = Object.assign({ mode: 'friends', sent: {}, qv: [1, 0, 2] }, this.state || {});
var v = en ? {
title: 'People', demo: 'Sample data: the middle of a week', back: 'Your squad: quest 7 of 12 · duel with Anya 14 : 17', open: 'Open the squad',
modes: ['Solo', 'With friends', 'With everyone'], modeLabel: 'Game mode',
squad: 'Squad "Early birds"', squadNote: '4 of 6 places · invite code', invite: 'Copy the invite', copied: 'Copied',
sq: 'Squad quest: 12 even days this week', sqNote: 'An even day is 4 spheres out of 5. Reward for everyone: +150 XP', sqLine: '7 of 12 · 3 days left',
rhythm: 'rhythm', lvl: 'level', you: 'you', five: 'High five', nudge: 'Cheer up', sent: 'Sent', quiet: 'quiet for 2 days',
duel: 'Duel of the week', duelNote: 'You against Anya, by rhythm. The loser loses nothing', duelLine: 'Anya is 3 ahead · 3 days left',
feed: 'Squad feed', feedNote: 'Events only. Nobody sees the text of your entries',
feedRows: [['Anya', 'closed an even day: 5 of 5', '2 h'], ['Max', 'hidden quest: 3 of 5 steps', '3 h'], ['Lena', 'hidden sphere · +10 XP', 'yesterday'], ['Squad', '7 even days of 12', 'yesterday']],
names: ['Vova', 'Anya', 'Max', 'Lena'], races: ['normie', 'hipster', 'vibe coder', 'padel player'], letters: ['V', 'A', 'M', 'L'],
league: 'League III', leagueNote: '20 players of your pace · the week ends on Sunday', up: 'The first five move up a league. Nobody moves down', place: 'You are 8th: 3 rhythm to the top five',
teams: 'Race teams', teamsNote: 'Average rhythm per day this week',
teamRows: [['Vibe coders', 3.9], ['Hipsters', 3.6], ['Normies', 3.4], ['Crypto folks', 3.1], ['Padel players', 2.8]],
ghost: 'You against your last week', ghostNote: 'In solo mode your rival is your own ghost', now: 'This week', was: 'Last week', ghostLine: '14 against 13 by Thursday: one ahead of the ghost', goal: 'Goal of the week: beat 22',
soloNote: 'You play alone: no account, the data stays on this device. Nobody sees anything.',
add: 'What playing with people adds', addRows: ['A squad of up to 6 friends with a shared quest', 'A weekly duel and high fives', 'A league of 20 players of your pace'], call: 'Play with friends',
see: 'What others see', seeNote: 'Change it in Settings',
seeRows: [['Level, race, rhythm', 'visible'], ['Shape of the week', 'visible'], ['Quests and tasks', 'per quest'], ['Text of entries', 'never']],
my: 'My quests and tasks', myNote: 'For each one you decide what the squad sees. You always see everything', visLabel: 'What the squad sees', vo: ['Everything', 'Progress', 'Nothing'],
mq: [['Job search', 2, 4, 'quest'], ['Jump rope every day', 4, 7, 'quest'], ['Log expenses', 3, 7, 'task']], of: ' of ', sees: 'The squad sees: ', hq: { quest: 'Hidden quest', task: 'Hidden task' }, none: 'The squad does not see it',
vis: ['squad', 'hidden', 'hidden', 'squad', 'everyone'],
rules: 'Rhythm', rulesText: 'One point for each sphere you closed in a day. At most 5 a day and 35 a week, so extra entries do not raise it.',
soloSee: 'Nobody sees anything'
} : {
title: 'Люди', demo: 'Пример данных: середина недели', back: 'Твой отряд: квест 7 из 12 · дуэль с Аней 14 : 17', open: 'Открыть отряд',
modes: ['Один', 'С друзьями', 'Со всеми'], modeLabel: 'Режим игры',
squad: 'Отряд «Ранние»', squadNote: '4 из 6 мест · код приглашения', invite: 'Скопировать приглашение', copied: 'Скопировано',
sq: 'Квест отряда: 12 ровных дней за неделю', sqNote: 'Ровный день — 4 сферы из 5. Награда каждому: +150 XP', sqLine: '7 из 12 · осталось 3 дня',
rhythm: 'ритм', lvl: 'уровень', you: 'ты', five: 'Дать пять', nudge: 'Подбодрить', sent: 'Отправлено', quiet: 'молчит 2 дня',
duel: 'Дуэль недели', duelNote: 'Ты против Ани, по ритму. Проигравший ничего не теряет', duelLine: 'Аня впереди на 3 · осталось 3 дня',
feed: 'Лента отряда', feedNote: 'Только события. Текст твоих записей не видит никто',
feedRows: [['Аня', 'закрыла ровный день: 5 из 5', '2 ч'], ['Макс', 'скрытый квест: 3 из 5 шагов', '3 ч'], ['Лена', 'скрытая сфера · +10 XP', 'вчера'], ['Отряд', '7 ровных дней из 12', 'вчера']],
names: ['Вова', 'Аня', 'Макс', 'Лена'], races: ['нормис', 'хипстер', 'вайбкодер', 'падельщик'], letters: ['В', 'А', 'М', 'Л'],
league: 'Лига III', leagueNote: '20 игроков твоего темпа · неделя до воскресенья', up: 'Первые пять переходят в лигу выше. Вниз не опускается никто', place: 'Ты восьмой: до пятёрки 3 ритма',
teams: 'Команды рас', teamsNote: 'Средний ритм в день за эту неделю',
teamRows: [['Вайбкодеры', 3.9], ['Хипстеры', 3.6], ['Нормисы', 3.4], ['Криптаны', 3.1], ['Падельщики', 2.8]],
ghost: 'Ты против своей прошлой недели', ghostNote: 'В одиночном режиме соперник — твой собственный призрак', now: 'Эта неделя', was: 'Прошлая неделя', ghostLine: '14 против 13 к четвергу: на один впереди призрака', goal: 'Цель недели: побить 22',
soloNote: 'Ты играешь один: без аккаунта, данные остаются на этом устройстве. Никто ничего не видит.',
add: 'Что добавляет игра с людьми', addRows: ['Отряд до 6 друзей с общим квестом', 'Дуэль недели и «дать пять»', 'Лига из 20 игроков твоего темпа'], call: 'Играть с друзьями',
see: 'Что видят другие', seeNote: 'Меняется в настройках',
seeRows: [['Уровень, раса, ритм', 'видно'], ['Форма недели', 'видно'], ['Квесты и задачи', 'по каждому'], ['Текст записей', 'никогда']],
my: 'Мои квесты и задачи', myNote: 'По каждому ты решаешь, что видит отряд. Сам ты всегда видишь всё', visLabel: 'Что видит отряд', vo: ['Всё', 'Прогресс', 'Ничего'],
mq: [['Поиск работы', 2, 4, 'quest'], ['Скакалка каждый день', 4, 7, 'quest'], ['Записывать расходы', 3, 7, 'task']], of: ' из ', sees: 'Отряд видит: ', hq: { quest: 'Скрытый квест', task: 'Скрытая задача' }, none: 'Отряд этого не видит',
vis: ['отряду', 'скрыта', 'скрыта', 'отряду', 'всем'],
rules: 'Ритм', rulesText: 'Одно очко за каждую сферу, которую ты закрыл за день. Не больше 5 в день и 35 в неделю, поэтому лишние записи его не поднимают.',
soloSee: 'Никто ничего не видит'
};
v.me = v.names[0]; v.op = v.names[1];
var grid = function (days, col) {
var cols = [];
for (var d = 0; d < 7; d++) {
var n = days[d], cells = [];
for (var k = 4; k >= 0; k--) cells.push(n === undefined ? { bg: 'transparent', border: c.line } : { bg: k < n ? col : c.track, border: 'transparent' });
cols.push({ cells: cells });
}
return cols;
};
var sum = function (a) { return a.reduce(function (x, y) { return x + y; }, 0); };
var send = function (id) { return function () { var m = Object.assign({}, s.sent); m[id] = true; self.setState({ sent: m }); }; };
var data = [[4, 5, 3, 2], [5, 4, 5, 3], [3, 0, 4, 4], [2, 3, 0, 0]];
var shapes = [[0.8, 0.6, 0.3, 0.7, 0.5], [0.9, 0.8, 0.5, 0.7, 0.9], [0.4, 0.2, 0.7, 0.95, 0.8], [0.9, 0.3, 0.2, 0.3, 0.2]];
var lv = [4, 6, 5, 3];
var outline = this.pstr(this.pent(22, 23, 20, [1, 1, 1, 1, 1]));
var members = data.map(function (days, i) {
var me = i === 0, quiet = i === 3, done = !!s.sent['m' + i];
return {
name: v.names[i], letter: v.letters[i], sub: v.races[i] + ' · ' + v.lvl + ' ' + lv[i], pts: sum(days), grid: grid(days, me ? c.acc : c.fg),
avBg: me ? c.acc : 'transparent', avFg: me ? c.accFg : c.fg, avBorder: me ? c.acc : c.line,
shape: self.pstr(self.pent(22, 23, 20, shapes[i])), outline: outline, stroke: me ? c.acc : c.fg,
me: me, other: !me, tag: me ? v.you : (quiet ? v.quiet : ''),
act: done ? v.sent : (quiet ? v.nudge : v.five), actBorder: done ? 'transparent' : c.line, actFg: done ? c.dim : c.fg, pick: send('m' + i)
};
});
var who = [0, 0, 1, 1, 1, 2, 2];
var slots = [];
for (var i = 0; i < 12; i++) slots.push(i < who.length ? { letter: v.letters[who[i]], bg: who[i] === 0 ? c.acc : c.fg, fg: who[i] === 0 ? c.accFg : c.bg, border: 'transparent' } : { letter: '', bg: 'transparent', fg: c.dim, border: c.line });
var feed = v.feedRows.map(function (r, i) {
var done = !!s.sent['f' + i];
return { who: r[0], text: r[1], when: r[2], can: i === 0, act: done ? v.sent : v.five, actFg: done ? c.dim : c.fg, actBorder: done ? 'transparent' : c.line, pick: send('f' + i) };
});
var lg = [[1, 'Кира', 20], [2, 'Толя', 19], [3, 'Рин', 19], [4, 'Дана', 18], [5, 'Веня', 17], [7, 'Ося', 15], [8, v.names[0], 14], [9, 'Мила', 14]];
var lgEn = ['Kira', 'Tolya', 'Rin', 'Dana', 'Venya', 'Osya', v.names[0], 'Mila'];
var lgRace = [2, 1, 2, 0, 3, 1, 0, 3];
var league = lg.map(function (r, i) {
var me = r[0] === 8;
return { place: r[0], name: en ? lgEn[i] : r[1], race: v.races[lgRace[i]], pts: r[2], w: Math.round(100 * r[2] / 20) + '%', bar: me ? c.acc : c.fg, weight: me ? 700 : 400, bg: me ? c.track : 'transparent', gap: r[0] === 7 };
});
var teams = v.teamRows.map(function (r, i) { return { name: r[0], val: r[1].toFixed(1), w: Math.round(100 * r[1] / 5) + '%', bar: i === 2 ? c.acc : c.fg, weight: i === 2 ? 700 : 400 }; });
var keys = ['h', 'm', 'g', 'e', 'd'];
var solo = s.mode === 'solo';
var mk = function (code, i) {
var on = s.mode === code;
return { label: v.modes[i], on: on, bg: on ? c.fg : 'transparent', fg: on ? c.bg : c.fg, pick: function () { self.setState({ mode: code }); } };
};
return {
t: t, c: c, v: v, level: 4, xpText: '60 / 250', xpW: '24%',
modes: [mk('solo', 0), mk('friends', 1), mk('all', 2)],
isSolo: solo, isFriends: s.mode === 'friends', isAll: s.mode === 'all', notSolo: !solo,
members: members, slots: slots, feed: feed, league: league, teams: teams,
duelMe: { w: '40%', pts: 14 }, duelOp: { w: '49%', pts: 17 },
gNow: grid([4, 5, 3, 2], c.acc), gWas: grid([3, 4, 2, 4, 3, 1, 5], c.dim),
addRows: v.addRows.map(function (x) { return { text: x }; }),
seeRows: v.seeRows.map(function (r) { return { label: r[0], val: r[1] }; }),
visRows: keys.map(function (k, i) { return { label: t.sph[k], color: c[k], val: v.vis[i] }; }),
myq: v.mq.map(function (q, i) {
var cur = s.qv[i], cnt = q[1] + v.of + q[2];
return { name: q[0], count: cnt, w: Math.round(100 * q[1] / q[2]) + '%', slash: cur === 0 ? 'transparent' : 'currentColor',
seen: cur === 2 ? v.none : v.sees + '«' + (cur === 0 ? q[0] : v.hq[q[3]]) + ' · ' + cnt + '»',
opts: v.vo.map(function (lab, k) { var on = cur === k; return { label: lab, on: on, bg: on ? c.fg : 'transparent', fg: on ? c.bg : c.fg, pick: function () { var a = s.qv.slice(); a[i] = k; self.setState({ qv: a }); } }; }) };
}),
toFriends: function () { self.setState({ mode: 'friends' }); },
inviteLabel: s.sent.inv ? v.copied : v.invite, invite: send('inv')
};
}
}
"""

H2 = '<h2 style="margin: 0; font-family: SERIF; font-size: 20px; font-weight: 600; line-height: 1.2">'
def h2(k, n):
    return '<div style="display: flex; flex-direction: column; gap: 2px">' + H2 + '{{v.' + k + '}}</h2><div style="font-size: 14px; color: {{c.dim}}; text-wrap: pretty">{{v.' + n + '}}</div></div>\n'

def dots(lst, size=8):
    return '<div aria-hidden="true" style="flex: none; display: flex; gap: 3px"><sc-for list="{{ ' + lst + ' }}" as="col" hint-placeholder-count="7"><div style="display: flex; flex-direction: column; gap: 3px"><sc-for list="{{ col.cells }}" as="q" hint-placeholder-count="5"><span style="width: %dpx; height: %dpx; box-sizing: border-box; border-radius: 50%%; background: {{q.bg}}; border: 1px solid {{q.border}}"></span></sc-for></div></sc-for></div>' % (size, size)

SEG = '<div role="group" aria-label="{{v.modeLabel}}" style="display: flex; gap: 2px; padding: 2px; border-radius: 24px; border: 1px solid {{c.line}}; background: {{c.card}}; SEGX"><sc-for list="{{ modes }}" as="o" hint-placeholder-count="3"><button type="button" class="tap" onClick="{{ o.pick }}" aria-pressed="{{ o.on }}" style="flex: 1; min-height: 44px; padding: 0 SEGPpx; border: 0; border-radius: 22px; background: {{o.bg}}; color: {{o.fg}}; font-family: inherit; font-size: SEGFpx; font-weight: 500; white-space: nowrap; cursor: pointer">{{o.label}}</button></sc-for></div>\n'
def seg(x, p, f):
    return SEG.replace('SEGX', x).replace('SEGP', str(p)).replace('SEGF', str(f))

BTN = '<button type="button" class="tap" onClick="{{ X.pick }}" style="flex: none; min-height: 44px; padding: 0 14px; border-radius: 22px; border: 1px solid {{X.actBorder}}; background: transparent; color: {{X.actFg}}; font-family: inherit; font-size: 14px; font-weight: 500; white-space: nowrap; cursor: pointer">{{X.act}}</button>'

def quest(slot, cols=0):
    wrap = 'display: grid; grid-template-columns: repeat(%d, minmax(0, 1fr)); gap: 6px' % cols if cols else 'display: flex; flex-wrap: wrap; gap: 6px'
    w = 'height: %dpx' % slot if cols else 'width: %dpx; height: %dpx' % (slot, slot)
    return QUEST.replace('WRAP', wrap).replace('SLOT', w)
def quest_old(slot):
    return """<section style="display: flex; flex-direction: column; gap: 14px; padding: 20px; border-radius: 20px; background: {{c.card}}; box-shadow: {{c.shadow}}">
""" + h2('sq', 'sqNote') + """<div style="WRAP">
<sc-for list="{{ slots }}" as="q" hint-placeholder-count="12"><span style="SLOT; box-sizing: border-box; border-radius: 10px; border: 1.5px dashed {{q.border}}; background: {{q.bg}}; color: {{q.fg}}; display: flex; align-items: center; justify-content: center; font-size: 14px; font-weight: 700">{{q.letter}}</span></sc-for>
</div>
<div class="num" style="font-size: 14px; font-weight: 600">{{v.sqLine}}</div>
</section>
"""
QUEST = quest_old(0)

def members(wide):
    pent = '<svg width="44" height="46" viewBox="0 0 44 46" aria-hidden="true" style="flex: none"><polygon points="{{m.outline}}" fill="none" stroke="{{c.line}}" stroke-width="1"></polygon><polygon points="{{m.shape}}" fill="{{m.stroke}}" fill-opacity="0.16" stroke="{{m.stroke}}" stroke-width="1.5" stroke-linejoin="round"></polygon></svg>' if wide else ''
    act = '<sc-if value="{{ m.other }}" hint-placeholder-val="{{ true }}">' + BTN.replace('X.', 'm.') + '</sc-if>' if wide else ''
    actw = '<div style="flex: 0 0 132px; display: flex; justify-content: flex-end">' + act + '</div>' if wide else ''
    return """<section style="display: flex; flex-direction: column">
<sc-for list="{{ members }}" as="m" hint-placeholder-count="4">
<div style="min-height: 72px; display: flex; align-items: center; gap: %dpx; border-top: 1px solid {{c.line}}">
<span aria-hidden="true" style="flex: none; width: 40px; height: 40px; box-sizing: border-box; border-radius: 50%%; border: 1px solid {{m.avBorder}}; background: {{m.avBg}}; color: {{m.avFg}}; display: flex; align-items: center; justify-content: center; font-family: SERIF; font-size: 17px; font-weight: 600">{{m.letter}}</span>
<div style="flex: 1; min-width: 0; display: flex; flex-direction: column">
<div style="display: flex; align-items: baseline; gap: 8px; min-width: 0"><span style="font-weight: 600">{{m.name}}</span><span style="font-size: 13px; color: {{c.dim}}; white-space: nowrap">{{m.tag}}</span></div>
<div style="font-size: 13px; color: {{c.dim}}; white-space: nowrap; overflow: hidden; text-overflow: ellipsis">{{m.sub}}</div>
</div>
%s
%s
<div class="num" style="flex: 0 0 %dpx; display: flex; flex-direction: column; align-items: flex-end; line-height: 1.15"><span style="font-family: SERIF; font-size: 24px; font-weight: 600">{{m.pts}}</span><span style="font-size: 12px; color: {{c.dim}}">{{v.rhythm}}</span></div>
%s
</div>
</sc-for>
</section>
""" % (16 if wide else 12, pent, dots('m.grid'), 44, actw)

def bar(name, obj, color):
    return '<div style="display: flex; align-items: center; gap: 12px"><span style="flex: 0 0 48px; font-size: 14px; font-weight: 600">' + name + '</span><div aria-hidden="true" style="flex: 1; height: 10px; border-radius: 5px; background: {{c.track}}"><div style="width: {{' + obj + '.w}}; height: 10px; border-radius: 5px; background: ' + color + '"></div></div><span class="num" style="flex: 0 0 24px; text-align: right; font-weight: 700">{{' + obj + '.pts}}</span></div>\n'

DUEL = '<section style="flex: 1 1 280px; min-width: 0; display: flex; flex-direction: column; gap: 14px">\n' + h2('duel', 'duelNote') + '<div style="display: flex; flex-direction: column; gap: 10px">\n' + bar('{{v.me}}', 'duelMe', '{{c.acc}}') + bar('{{v.op}}', 'duelOp', '{{c.fg}}') + '</div>\n<div class="num" style="font-size: 14px; font-weight: 600">{{v.duelLine}}</div>\n</section>\n'

FEED = '<section style="flex: 1 1 320px; min-width: 0; display: flex; flex-direction: column; gap: 10px">\n' + h2('feed', 'feedNote') + """<div style="display: flex; flex-direction: column">
<sc-for list="{{ feed }}" as="f" hint-placeholder-count="4">
<div style="min-height: 48px; display: flex; align-items: center; gap: 10px; border-top: 1px solid {{c.line}}; font-size: 14px">
<div style="flex: 1; min-width: 0; text-wrap: pretty"><span style="font-weight: 600">{{f.who}}</span> {{f.text}} <span style="color: {{c.dim}}; white-space: nowrap">· {{f.when}}</span></div>
<sc-if value="{{ f.can }}" hint-placeholder-val="{{ false }}">""" + BTN.replace('X.', 'f.') + """</sc-if>
</div>
</sc-for>
</div>
</section>
"""

SQUADHEAD = """<div style="display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px 16px">
<div style="display: flex; flex-direction: column; gap: 2px; min-width: 0">
<h2 style="margin: 0; font-family: SERIF; font-size: 24px; font-weight: 600; line-height: 1.2">{{v.squad}}</h2>
<div style="font-size: 14px; color: {{c.dim}}">{{v.squadNote}} <span class="num" style="color: {{c.fg}}; font-weight: 600; letter-spacing: 0.04em">LIFE-7Q4K</span></div>
</div>
<button type="button" class="tap" onClick="{{ invite }}" style="flex: none; min-height: 44px; padding: 0 18px; border-radius: 22px; border: 0; background: {{c.fg}}; color: {{c.bg}}; font-family: inherit; font-size: 14px; font-weight: 600; cursor: pointer">{{inviteLabel}}</button>
</div>
"""

def league(wide):
    race = '<span style="flex: 0 0 110px; font-size: 13px; color: {{c.dim}}; white-space: nowrap">{{r.race}}</span>' if wide else ''
    return '<section style="display: flex; flex-direction: column; gap: 12px">\n' + '<div style="display: flex; flex-direction: column; gap: 2px"><h2 style="margin: 0; font-family: SERIF; font-size: 24px; font-weight: 600; line-height: 1.2">{{v.league}}</h2><div style="font-size: 14px; color: {{c.dim}}; text-wrap: pretty">{{v.leagueNote}}</div></div>\n' + """<div style="display: flex; flex-direction: column">
<sc-for list="{{ league }}" as="r" hint-placeholder-count="8">
<sc-if value="{{ r.gap }}" hint-placeholder-val="{{ false }}"><div style="padding: 10px 12px; border-top: 1px dashed {{c.line}}; font-size: 13px; color: {{c.dim}}; text-wrap: pretty">{{v.up}}</div></sc-if>
<div class="num" style="min-height: 44px; padding: 0 12px; border-radius: 10px; background: {{r.bg}}; display: flex; align-items: center; gap: 12px; font-weight: {{r.weight}}">
<span style="flex: 0 0 22px; color: {{c.dim}}">{{r.place}}</span>
<span style="flex: 0 0 %dpx; white-space: nowrap">{{r.name}}</span>
%s
<div aria-hidden="true" style="flex: 1; height: 8px; border-radius: 4px; background: {{c.track}}"><div style="width: {{r.w}}; height: 8px; border-radius: 4px; background: {{r.bar}}"></div></div>
<span style="flex: 0 0 24px; text-align: right">{{r.pts}}</span>
</div>
</sc-for>
</div>
<div class="num" style="font-size: 14px; font-weight: 600">{{v.place}}</div>
</section>
""" % (72 if wide else 64, race)

TEAMS = '<section style="display: flex; flex-direction: column; gap: 12px">\n' + h2('teams', 'teamsNote') + """<div style="display: flex; flex-direction: column; gap: 8px">
<sc-for list="{{ teams }}" as="r" hint-placeholder-count="5">
<div class="num" style="display: flex; align-items: center; gap: 12px; font-size: 14px; font-weight: {{r.weight}}"><span style="flex: 0 0 110px">{{r.name}}</span><div aria-hidden="true" style="flex: 1; height: 8px; border-radius: 4px; background: {{c.track}}"><div style="width: {{r.w}}; height: 8px; border-radius: 4px; background: {{r.bar}}"></div></div><span style="flex: 0 0 28px; text-align: right">{{r.val}}</span></div>
</sc-for>
</div>
</section>
"""

def solo(size):
    return """<section style="display: flex; flex-direction: column; gap: 16px; padding: 20px; border-radius: 20px; background: {{c.card}}; box-shadow: {{c.shadow}}">
""" + h2('ghost', 'ghostNote') + """<div style="display: flex; flex-wrap: wrap; gap: 16px 40px">
<div style="display: flex; flex-direction: column; gap: 8px"><div style="font-size: 13px; font-weight: 600">{{v.now}}</div>""" + dots('gNow', size) + """</div>
<div style="display: flex; flex-direction: column; gap: 8px"><div style="font-size: 13px; color: {{c.dim}}">{{v.was}}</div>""" + dots('gWas', size) + """</div>
</div>
<div class="num" style="display: flex; flex-wrap: wrap; gap: 4px 20px; font-size: 14px"><span style="font-weight: 600">{{v.ghostLine}}</span><span style="color: {{c.dim}}">{{v.goal}}</span></div>
</section>
<div style="font-size: 14px; color: {{c.dim}}; text-wrap: pretty; max-width: 60ch">{{v.soloNote}}</div>
<section style="display: flex; flex-direction: column; gap: 12px; padding-top: 20px; border-top: 1px solid {{c.line}}">
""" + H2 + """{{v.add}}</h2>
<ul style="margin: 0; padding: 0 0 0 20px; display: flex; flex-direction: column; gap: 6px"><sc-for list="{{ addRows }}" as="r" hint-placeholder-count="3"><li>{{r.text}}</li></sc-for></ul>
<button type="button" class="tap" onClick="{{ toFriends }}" style="align-self: flex-start; min-height: 48px; padding: 0 22px; border-radius: 24px; border: 0; background: {{c.acc}}; color: {{c.accFg}}; font-family: inherit; font-size: 15px; font-weight: 600; cursor: pointer">{{v.call}}</button>
</section>
"""

SEE = """<section style="display: flex; flex-direction: column; gap: 12px">
""" + h2('see', 'seeNote') + """<sc-if value="{{ isSolo }}" hint-placeholder-val="{{ false }}"><div style="font-size: 14px; font-weight: 600">{{v.soloSee}}</div></sc-if>
<sc-if value="{{ notSolo }}" hint-placeholder-val="{{ true }}">
<div style="display: flex; flex-direction: column; font-size: 14px">
<sc-for list="{{ seeRows }}" as="r" hint-placeholder-count="3"><div style="min-height: 36px; display: flex; align-items: center; justify-content: space-between; gap: 12px; border-top: 1px solid {{c.line}}"><span>{{r.label}}</span><span style="color: {{c.dim}}">{{r.val}}</span></div></sc-for>
<sc-for list="{{ visRows }}" as="r" hint-placeholder-count="5"><div style="min-height: 36px; display: flex; align-items: center; gap: 8px; border-top: 1px solid {{c.line}}"><span aria-hidden="true" style="flex: none; width: 8px; height: 8px; border-radius: 50%; background: {{r.color}}"></span><span style="flex: 1">{{r.label}}</span><span style="color: {{c.dim}}">{{r.val}}</span></div></sc-for>
</div>
</sc-if>
</section>
"""
RULES = '<section style="display: flex; flex-direction: column; gap: 6px; padding-top: 20px; border-top: 1px solid {{c.line}}">' + H2 + '{{v.rules}}</h2><div style="font-size: 14px; color: {{c.dim}}; text-wrap: pretty">{{v.rulesText}}</div></section>\n'

BACK = '<div style="display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px 16px; padding-top: 16px; border-top: 1px solid {{c.line}}"><div class="num" style="font-size: 14px; text-wrap: pretty">{{v.back}}</div><button type="button" class="tap" onClick="{{ toFriends }}" style="flex: none; min-height: 44px; padding: 0 16px; border-radius: 22px; border: 1px solid {{c.line}}; background: transparent; color: {{c.fg}}; font-family: inherit; font-size: 14px; font-weight: 500; cursor: pointer">{{v.open}}</button></div>\n'
MYQ = '<section style="display: flex; flex-direction: column; gap: 10px">\n' + h2('my', 'myNote') + """<div style="display: flex; flex-direction: column">
<sc-for list="{{ myq }}" as="q" hint-placeholder-count="3">
<div style="display: flex; flex-wrap: wrap; align-items: center; gap: 8px 16px; padding: 12px 0; border-top: 1px solid {{c.line}}">
<div style="flex: 1 1 240px; min-width: 0; display: flex; flex-direction: column; gap: 6px">
<div style="display: flex; justify-content: space-between; align-items: baseline; gap: 12px"><span style="font-weight: 600">{{q.name}}</span><span class="num" style="flex: none; font-size: 14px; color: {{c.dim}}">{{q.count}}</span></div>
<div aria-hidden="true" style="height: 6px; border-radius: 3px; background: {{c.track}}"><div style="width: {{q.w}}; height: 6px; border-radius: 3px; background: {{c.acc}}"></div></div>
<div style="display: flex; align-items: center; gap: 6px; font-size: 13px; color: {{c.dim}}">EYE<span style="text-wrap: pretty">{{q.seen}}</span></div>
</div>
<div role="group" aria-label="{{v.visLabel}}" style="flex: none; display: flex; gap: 2px; padding: 2px; border-radius: 24px; border: 1px solid {{c.line}}; background: {{c.card}}"><sc-for list="{{ q.opts }}" as="o" hint-placeholder-count="3"><button type="button" class="tap" onClick="{{ o.pick }}" aria-pressed="{{ o.on }}" style="min-height: 44px; padding: 0 12px; border: 0; border-radius: 22px; background: {{o.bg}}; color: {{o.fg}}; font-family: inherit; font-size: 14px; font-weight: 500; white-space: nowrap; cursor: pointer">{{o.label}}</button></sc-for></div>
</div>
</sc-for>
</div>
</section>
""".replace('EYE', EYE)
def iff(k, body):
    return '<sc-if value="{{ ' + k + ' }}" hint-placeholder-val="{{ ' + ('true' if k == 'isFriends' else 'false') + ' }}">\n' + body + '</sc-if>\n'

desk = b.head("Life — люди, веб") + b.ROOT + b.sidebar('people') + """
<main style="flex: 1 1 560px; min-width: 0; min-height: 100vh; box-sizing: border-box; padding: 40px 32px 40px; display: flex; flex-direction: column; align-items: center">
<div style="width: 100%; max-width: 680px; display: flex; flex-direction: column; gap: 24px">
<header style="display: flex; flex-wrap: wrap; align-items: flex-end; justify-content: space-between; gap: 12px 24px">
<div style="display: flex; flex-direction: column; gap: 6px">
<h1 style="margin: 0; font-family: SERIF; font-size: 40px; font-weight: 500; line-height: 1.1; letter-spacing: -0.015em">{{v.title}}</h1>
<div style="font-size: 15px; color: {{c.dim}}">{{v.demo}}</div>
</div>
""" + seg('', 18, 15) + """</header>
""" + iff('isFriends', SQUADHEAD + quest(40) + members(True) + MYQ + '<div style="display: flex; flex-wrap: wrap; gap: 28px 40px">\n' + DUEL + FEED + '</div>\n') + iff('isAll', league(True) + TEAMS + BACK) + iff('isSolo', solo(12)) + """</div>
</main>
<aside style="flex: 0 0 300px; box-sizing: border-box; padding: 40px 24px 28px; border-left: 1px solid {{c.line}}; display: flex; flex-direction: column; gap: 20px">
""" + SEE + RULES + """</aside>
</div>
""" + b.tail(1280, PEOPLE)
open(os.path.join(out, 'People.dc.html'), 'w', encoding='utf-8').write(desk.replace('SERIF', b.SERIF))

mob = b.head("Life — люди, телефон") + b.MROOT + """<header style="flex: none; display: flex; align-items: flex-start; justify-content: space-between; gap: 12px">
<div style="display: flex; flex-direction: column; gap: 2px; min-width: 0">
<h1 style="margin: 0; font-family: SERIF; font-size: 26px; font-weight: 500; line-height: 1.15; letter-spacing: -0.01em">{{v.title}}</h1>
<div style="font-size: 13px; color: {{c.dim}}">{{v.demo}}</div>
</div>
""" + b.LANGM + """
</header>
""" + seg('flex: none', 6, 14) + """<section class="scroll" style="flex: 1; min-height: 0; overflow-y: auto; display: flex; flex-direction: column; gap: 20px; padding-bottom: 12px">
""" + iff('isFriends', SQUADHEAD + quest(32, 6) + members(False) + MYQ + DUEL.replace('flex: 1 1 280px; min-width: 0; ', '') + FEED.replace('flex: 1 1 320px; min-width: 0; ', '')) + iff('isAll', league(False) + TEAMS + BACK) + iff('isSolo', solo(10)) + SEE + RULES + """</section>
""" + b.mnav('people') + """</div>
""" + b.tail(390, PEOPLE)
open(os.path.join(out, 'People-mobile.dc.html'), 'w', encoding='utf-8').write(mob.replace('SERIF', b.SERIF))

# ---------- mechanics board ----------
MODES = r"""class Component extends DCLogic {
""" + b.COMMON + r"""
renderVals() {
var L = this.lang(), t = this.dict(L), c = this.colors(), en = L === 'en';
var v = en ? {
title: 'One game, three modes', sub: 'The hero, the log and the XP are the same. A mode only decides who you play with. Each next mode includes the previous one.',
cols: [
['Solo', 'Only you. No account, the data stays on the device.', ['Your rival is your own last week, the ghost', 'Quests of the day and of the week', 'The agent and voice work the same']],
['With friends', 'A squad of up to 6 people, by invite code.', ['A shared quest of the week: the reward goes to everyone', 'A weekly duel, one on one', 'A feed, high fives and a cheer for whoever went quiet']],
['With everyone', 'Plus a weekly league of 20 players of your pace.', ['The first five move up, nobody moves down', 'Race teams: average rhythm per day', 'Your squad stays with you']]
],
rules: [
['Rhythm', 'One point for each sphere you closed in a day: at most 5 a day and 35 a week. People are compared by rhythm, not XP, so extra entries give nothing.'],
['No penalties', 'Lose a duel or miss the squad quest and you lose nothing. A skipped day does not reset your progress.'],
['Privacy', 'Others see your level, race, rhythm and the shape of the week. Nobody sees the text of entries. Any sphere can be hidden: it counts toward rhythm but is not shown. A single quest or task can be hidden too: the squad sees its progress without the name, or nothing at all.'],
['Switching', 'The mode changes in Settings at any moment. Playing with people needs an account, one for the terminal, the web and the phone. Back in solo, the squad stops receiving your events.'],
['Trust', 'Nobody checks entries: the game runs on trust. So the league has no prizes, only the move up.']
],
needs: ['no account', 'account', 'account']
} : {
title: 'Одна игра, три режима', sub: 'Герой, журнал и XP одни и те же. Режим решает только, с кем ты играешь. Каждый следующий режим включает предыдущий.',
cols: [
['Один', 'Только ты. Без аккаунта, данные остаются на устройстве.', ['Соперник — твоя прошлая неделя, призрак', 'Квесты дня и недели', 'Агент и голос работают так же']],
['С друзьями', 'Отряд до 6 человек, по коду приглашения.', ['Общий квест недели: награда каждому', 'Дуэль недели, один на один', 'Лента, «дать пять» и «подбодрить» того, кто затих']],
['Со всеми', 'Плюс недельная лига из 20 игроков твоего темпа.', ['Первые пять переходят выше, вниз не опускается никто', 'Команды рас: средний ритм в день', 'Отряд остаётся с тобой']]
],
rules: [
['Ритм', 'Одно очко за каждую сферу, которую ты закрыл за день: не больше 5 в день и 35 в неделю. Людей сравниваем по ритму, а не по XP, поэтому лишние записи ничего не дают.'],
['Без штрафов', 'Проиграл дуэль или отряд не закрыл квест — ты ничего не теряешь. Пропущенный день не обнуляет прогресс.'],
['Приватность', 'Другие видят уровень, расу, ритм и форму недели. Текст записей не видит никто. Любую сферу можно скрыть: она идёт в ритм, но не показывается. Отдельный квест или задачу тоже можно скрыть: отряд увидит прогресс без названия или не увидит ничего.'],
['Переключение', 'Режим меняется в настройках в любой момент. Для игры с людьми нужен аккаунт, один на терминал, веб и телефон. Вернулся в одиночный — отряд перестаёт получать твои события.'],
['Доверие', 'Записи никто не проверяет: игра на доверии. Поэтому в лиге нет призов, только переход выше.']
],
needs: ['без аккаунта', 'аккаунт', 'аккаунт']
};
var marks = [[1, 0, 0], [1, 1, 0], [1, 1, 1]];
return {
t: t, c: c, v: v,
cols: v.cols.map(function (x, i) {
return { name: x[0], lead: x[1], need: v.needs[i], items: x[2].map(function (y) { return { text: y }; }),
rings: marks[i].map(function (m, k) { return { size: (14 + k * 12) + 'px', off: (17 - k * 6) + 'px', border: m ? '1.5px solid ' + c.fg : '1.5px dashed ' + c.line, bg: m && k === 0 ? c.acc : 'transparent' }; }) };
}),
rules: v.rules.map(function (x) { return { name: x[0], text: x[1] }; })
};
}
}
"""
modes = b.head("Life — режимы") + """<div style="min-height: 100vh; box-sizing: border-box; padding: 48px 56px; display: flex; flex-direction: column; gap: 36px; background: {{c.bg}}; color: {{c.fg}}; font-family: 'Golos Text', system-ui, sans-serif; font-size: 16px; line-height: 1.45">
<header style="display: flex; flex-direction: column; gap: 10px; max-width: 760px">
<h1 style="margin: 0; font-family: SERIF; font-size: 44px; font-weight: 500; line-height: 1.1; letter-spacing: -0.015em">{{v.title}}</h1>
<div style="font-size: 17px; color: {{c.dim}}; text-wrap: pretty">{{v.sub}}</div>
</header>
<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 0 40px; border-top: 1px solid {{c.fg}}">
<sc-for list="{{ cols }}" as="m" hint-placeholder-count="3">
<section style="display: flex; flex-direction: column; gap: 12px; padding: 24px 0">
<div style="display: flex; align-items: center; gap: 14px">
<div aria-hidden="true" style="flex: none; position: relative; width: 48px; height: 48px"><sc-for list="{{ m.rings }}" as="r" hint-placeholder-count="3"><span style="position: absolute; left: {{r.off}}; top: {{r.off}}; width: {{r.size}}; height: {{r.size}}; box-sizing: border-box; border-radius: 50%; border: {{r.border}}; background: {{r.bg}}"></span></sc-for></div>
<div style="display: flex; flex-direction: column"><h2 style="margin: 0; font-family: SERIF; font-size: 26px; font-weight: 600; line-height: 1.2">{{m.name}}</h2><div style="font-size: 13px; color: {{c.dim}}">{{m.need}}</div></div>
</div>
<div style="font-weight: 600; text-wrap: pretty">{{m.lead}}</div>
<ul style="margin: 0; padding: 0 0 0 20px; display: flex; flex-direction: column; gap: 6px; color: {{c.dim}}"><sc-for list="{{ m.items }}" as="i" hint-placeholder-count="3"><li style="text-wrap: pretty">{{i.text}}</li></sc-for></ul>
</section>
</sc-for>
</div>
<div style="display: flex; flex-direction: column">
<sc-for list="{{ rules }}" as="r" hint-placeholder-count="5">
<div style="display: flex; flex-wrap: wrap; gap: 4px 32px; padding: 14px 0; border-top: 1px solid {{c.line}}"><h3 style="flex: 0 0 180px; margin: 0; font-family: SERIF; font-size: 19px; font-weight: 600; line-height: 1.3">{{r.name}}</h3><div style="flex: 1 1 420px; min-width: 0; max-width: 72ch; text-wrap: pretty">{{r.text}}</div></div>
</sc-for>
</div>
</div>
""" + b.tail(1280, MODES)
open(os.path.join(out, 'Modes.dc.html'), 'w', encoding='utf-8').write(modes.replace('SERIF', b.SERIF))

# ---------- terminal /party ----------
CLI = r"""class Component extends DCLogic {
renderVals() {
var en = (this.props.lang ?? 'Русский') === 'English';
var A = '#FFB000', F = '#E8E2D2', D = '#A39C8A';
var pad = function (s, n) { s = String(s); while (s.length < n) s += ' '; return s; };
var lpad = function (s, n) { s = String(s); while (s.length < n) s = ' ' + s; return s; };
var t = en ? {
win: 'life — terminal — 96×32', mode: 'mode: with friends', modes: '/mode solo · friends · all',
squad: 'SQUAD "EARLY BIRDS" · 4 of 6 · code LIFE-7Q4K', wd: 'mo tu we th fr sa su', rh: 'rhythm',
rows: [['you', 'normie', 4], ['anya', 'hipster', 6], ['max', 'vibe coder', 5], ['lena', 'padel player', 3]], quiet: 'quiet 2 days · /nudge lena',
q: 'squad quest · 12 even days this week · +150 xp each', qn: '7 of 12 · 3 days left', L: ['V', 'A', 'M'],
duel: 'duel of the week · you against anya', lose: 'the loser loses nothing',
feed: 'feed', f: [['2 h', 'anya closed an even day · 5 of 5', '/five anya'], ['3 h', 'max · hidden quest · 3 of 5', ''], ['yesterday', 'lena · hidden sphere · +10 xp', '']],
foot: '/five name · /nudge name · /duel name · /hide quest · /league · /mode', mq: 'my quests · what the squad sees', m: [['job search', '2/4', 'progress only', 'squad: “hidden quest · 2 of 4”'], ['jump rope every day', '4/7', 'everything', ''], ['log expenses', '3/7', 'nothing', '']], mh: '/hide job search · /show job search', lv: 'lv', gh: 'ghost · you against your last week', g1: 'this week', g2: 'last week', gn: 'it was 13 by thursday: you are 1 ahead'
} : {
win: 'life — терминал — 96×32', mode: 'режим: с друзьями', modes: '/mode solo · friends · all',
squad: 'ОТРЯД «РАННИЕ» · 4 из 6 · код LIFE-7Q4K', wd: 'пн вт ср чт пт сб вс', rh: 'ритм',
rows: [['ты', 'нормис', 4], ['аня', 'хипстер', 6], ['макс', 'вайбкодер', 5], ['лена', 'падельщик', 3]], quiet: 'молчит 2 дня · /nudge лена',
q: 'квест отряда · 12 ровных дней за неделю · +150 xp каждому', qn: '7 из 12 · осталось 3 дня', L: ['В', 'А', 'М'],
duel: 'дуэль недели · ты против ани', lose: 'проигравший ничего не теряет',
feed: 'лента', f: [['2 ч', 'аня закрыла ровный день · 5 из 5', '/five аня'], ['3 ч', 'макс · скрытый квест · 3 из 5', ''], ['вчера', 'лена · скрытая сфера · +10 xp', '']],
foot: '/five имя · /nudge имя · /duel имя · /hide квест · /league · /mode', mq: 'мои квесты · что видит отряд', m: [['поиск работы', '2/4', 'только прогресс', 'отряд: «скрытый квест · 2 из 4»'], ['скакалка каждый день', '4/7', 'всё', ''], ['записывать расходы', '3/7', 'ничего', '']], mh: '/hide поиск работы · /show поиск работы', lv: 'ур', gh: 'призрак · ты против своей прошлой недели', g1: 'эта', g2: 'прошлая', gn: 'к четвергу было 13: ты на 1 впереди'
};
var data = [[4, 5, 3, 2], [5, 4, 5, 3], [3, 0, 4, 4], [2, 3, 0, 0]];
var blocks = ['▁', '▂', '▃', '▅', '▆', '█'];
var lines = [];
var add = function () { lines.push({ segs: Array.prototype.slice.call(arguments).map(function (x) { return { text: x[0], color: x[1] || F, weight: x[2] || 400 }; }) }); };
add(['> ', D], ['/party', F, 700]);
add(['']);
add([pad(t.mode, 48), A, 700], [t.modes, D]);
add(['']);
add([t.squad, F, 700]);
add([pad('', 34) + t.wd + '   ' + t.rh, D]);
data.forEach(function (d, i) {
var r = t.rows[i], me = i === 0, sum = d.reduce(function (a, b) { return a + b; }, 0);
var bars = '';
for (var k = 0; k < 7; k++) bars += (d[k] === undefined ? '· ' : blocks[d[k]] + ' ') + ' ';
add([(me ? '▸ ' : '  ') + pad(r[0], 7) + pad(r[1], 14) + pad(t.lv + ' ' + r[2], 11), me ? A : F, me ? 700 : 400], [bars, me ? A : F], [lpad(sum, 5), F, 700], [i === 3 ? '   ' + t.quiet : '', D]);
});
add(['']);
add([t.q, F, 700]);
var who = [0, 0, 1, 1, 1, 2, 2], sl = [];
for (var i = 0; i < 12; i++) sl.push(i < 7 ? ['[' + t.L[who[i]] + ']', who[i] === 0 ? A : F, 700] : ['[ ]', D]);
sl.push(['   ' + t.qn, D]);
add.apply(null, sl);
add(['']);
add([t.duel, F, 700]);
var bar = function (n) { var s = ''; for (var i = 0; i < 35; i++) s += i < n ? '█' : '░'; return s; };
add([pad(t.rows[0][0], 6), A, 700], [bar(14), A], ['  14', F, 700]);
add([pad(t.rows[1][0], 6), F], [bar(17), F], ['  17', F, 700]);
add([t.lose, D]);
add(['']);
add([t.feed, F, 700]);
t.f.forEach(function (f) { add([pad(f[0], 11), D], [pad(f[1], 44), F], [f[2], A]); });
add(['']);
add([pad(t.mq, 48), F, 700], [t.mh, D]);
t.m.forEach(function (m) { add([pad(m[0], 24), F], [pad(m[1], 6), F, 700], [pad(m[2], 18), A], [m[3], D]); });
return { t: t, lines: lines };
}
}
"""
cli = """<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<title>Игра в терминале — отряд</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;700&amp;display=swap">
<style>
body{margin:0}
::selection{background:#FFB000;color:#121110}
@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}
.caret{animation:blink 1s steps(1) infinite}
@media (prefers-reduced-motion: reduce){.caret{animation:none}}
</style>
</helmet>
<div style="width: 900px; height: 844px; box-sizing: border-box; display: flex; flex-direction: column; background: #121110; color: #E8E2D2; font-family: 'JetBrains Mono', ui-monospace, monospace; font-size: 15px; line-height: 1.5">
<div style="flex: none; padding: 10px 20px; border-bottom: 1px solid #34312B; color: #A39C8A; font-size: 13px; text-align: center">{{t.win}}</div>
<div style="flex: 1; min-height: 0; padding: 16px 24px; display: flex; flex-direction: column">
<sc-for list="{{ lines }}" as="l" hint-placeholder-count="24"><div style="white-space: pre; min-height: 22.5px"><sc-for list="{{ l.segs }}" as="s" hint-placeholder-count="2"><span style="color: {{s.color}}; font-weight: {{s.weight}}">{{s.text}}</span></sc-for></div></sc-for>
<div style="margin-top: auto; display: flex; flex-direction: column; gap: 8px">
<div style="padding: 10px 14px; border: 1px solid #34312B"><span style="color: #FFB000; font-weight: 700">&gt; </span><span class="caret" style="display: inline-block; width: 9px; height: 18px; background: #FFB000; vertical-align: text-bottom"></span></div>
<div style="color: #A39C8A; font-size: 13px">{{t.foot}}</div>
</div>
</div>
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{"lang":{"editor":"enum","options":["Русский","English"],"default":"Русский"},"$preview":{"width":900,"height":844}}'>
""" + CLI + """</script>
</body>
</html>
"""
open(os.path.join(out, 'CLI-Party.dc.html'), 'w', encoding='utf-8').write(cli)

p = os.path.join(out, 'canvas.json')
j = json.load(open(p, encoding='utf-8'))
Y = 3856
j['boards']['Modes.dc.html'] = {"x": 0, "y": Y, "w": 1280, "h": 844, "title": "14 · Режимы: механика", "expand": "fill"}
j['boards']['People.dc.html'] = {"x": 1360, "y": Y, "w": 1280, "h": 900, "title": "15 · Веб: люди", "expand": "fill", "is_interactive": True}
j['boards']['People-mobile.dc.html'] = {"x": 2720, "y": Y, "w": 390, "h": 844, "title": "16 · Телефон: люди", "radius": 32, "is_interactive": True}
j['boards']['CLI-Party.dc.html'] = {"x": 3190, "y": Y, "w": 900, "h": 844, "title": "17 · Терминал: отряд"}
for f in ['Modes.dc.html', 'People.dc.html', 'People-mobile.dc.html', 'CLI-Party.dc.html']:
    if f not in j['order']: j['order'].append(f)
json.dump(j, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
