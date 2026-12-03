import os
import build2 as b
LOGIC = r"""class Component extends DCLogic {
""" + b.COMMON + r"""
renderVals() {
var self = this;
var L = this.lang();
var t = this.dict(L);
var c = this.colors();
var s = Object.assign({ theme: (this.props.theme ?? 'светлая'), p: 'claude', m: 'key', speak: false, hands: false, game: 'friends', vis: { h: 1, m: 0, g: 0, e: 1, d: 2 } }, this.state || {});
var en = L === 'en';
var clis = { claude: 'Claude Code', gpt: 'Codex', gemini: 'Gemini CLI' };
var names = { claude: 'Claude', gpt: 'GPT', gemini: 'Gemini' };
var seg = function (key, val, label, cur) {
var on = (cur !== undefined ? cur : s[key]) === val;
var patch = {}; patch[key] = val;
return { label: label, on: on, bg: on ? c.fg : 'transparent', fg: on ? c.bg : c.fg, pick: function () { self.setState(patch); } };
};
var tog = function (key) {
var on = !!s[key];
var patch = {}; patch[key] = !on;
return { on: on, track: on ? c.acc : c.track, knob: on ? '22px' : '2px', pick: function () { self.setState(patch); } };
};
var v = en ? {
title: 'Settings', lang: 'Language', langNote: 'Entries are understood in both languages, whichever you choose.',
look: 'Appearance', light: 'Light', dark: 'Dark',
agent: 'Agent', agentNote: 'Who parses your entries and talks to you.', how: 'Connection', key: 'API key', sub: 'Subscription',
keyLabel: 'Key for ' + names[s.p], keyPh: 'paste the key', keyNote: 'Stored on this device only. Never written into the game log.',
subNote: 'You sign in to ' + clis[s.p] + ' on your computer and the game talks to the agent through it. Whether each subscription allows this is still to be checked.',
voice: 'Voice', speak: 'Reply out loud', hands: 'Hands-free: the conversation goes on until you say "stop"', voiceNote: 'Audio is not stored. Only the text is saved.',
none: 'The game also works without an agent: entries are parsed by simple rules, without the voice conversation.',
game: 'Game mode', gm: ['Solo', 'With friends', 'With everyone'], gNote: { solo: 'Only you. No account, the data stays on this device.', friends: 'A squad of up to 6 friends by invite code: a shared quest, a duel, a feed. Needs an account, one for the terminal, the web and the phone.', all: 'The squad plus a weekly league of 20 players of your pace. Needs an account.' }[s.game],
sup: 'Support', supNote: 'The game is free and open, online included. Donations are not connected yet. For now you can write to us or follow the project.', supBtn: 'Support the project', supHide: 'Close', fMail: 'Your email, if you want a reply', fMailPh: 'name@example.com', fMsg: 'Message', fMsgPh: 'How you would like to help, or anything you want to say', fSend: 'Send', fDone: 'Thank you. The message is sent.', soc: 'The project on social media', src: 'Source code, AGPL-3.0 licence',
see: 'What others see', seeNote: 'Nobody sees the text of your entries. A hidden sphere still counts toward your rhythm. A single quest or task is hidden on its own card: the squad sees the progress without the name.', vo: ['Hidden', 'Squad', 'Everyone'], always: 'Level, race, rhythm and the shape of the week are visible to the squad.'
} : {
title: 'Настройки', lang: 'Язык', langNote: 'Записи понимаются на обоих языках, какой бы ты ни выбрал.',
look: 'Оформление', light: 'Светлое', dark: 'Тёмное',
agent: 'Агент', agentNote: 'Кто разбирает записи и разговаривает с тобой.', how: 'Подключение', key: 'API-ключ', sub: 'Подписка',
keyLabel: 'Ключ ' + names[s.p], keyPh: 'вставь ключ', keyNote: 'Хранится только на этом устройстве. В записи игры не попадает.',
subNote: 'Ты входишь в ' + clis[s.p] + ' на своём компьютере, игра обращается к агенту через него. Разрешает ли это каждая подписка — ещё нужно проверить.',
voice: 'Голос', speak: 'Отвечать голосом', hands: 'Без рук: разговор идёт, пока не скажешь «стоп»', voiceNote: 'Звук не хранится. Сохраняется только текст.',
none: 'Без агента игра тоже работает: записи разбираются простыми правилами, без голосового разговора.',
game: 'Режим игры', gm: ['Один', 'С друзьями', 'Со всеми'], gNote: { solo: 'Только ты. Без аккаунта, данные остаются на этом устройстве.', friends: 'Отряд до 6 друзей по коду приглашения: общий квест, дуэль, лента. Нужен аккаунт, один на терминал, веб и телефон.', all: 'Отряд и недельная лига из 20 игроков твоего темпа. Нужен аккаунт.' }[s.game],
sup: 'Поддержать', supNote: 'Игра бесплатная и открытая, включая онлайн. Приём донатов ещё не подключён. Пока можно написать нам или подписаться на проект.', supBtn: 'Поддержать проект', supHide: 'Свернуть', fMail: 'Твоя почта, если нужен ответ', fMailPh: 'name@example.com', fMsg: 'Сообщение', fMsgPh: 'Чем хочешь помочь или что хочешь сказать', fSend: 'Отправить', fDone: 'Спасибо. Сообщение отправлено.', soc: 'Проект в соцсетях', src: 'Исходный код, лицензия AGPL-3.0',
see: 'Что видят другие', seeNote: 'Текст твоих записей не видит никто. Скрытая сфера всё равно идёт в ритм. Отдельный квест или задача скрывается на своей карточке: отряд увидит прогресс без названия.', vo: ['Скрыта', 'Отряду', 'Всем'], always: 'Уровень, раса, ритм и форма недели видны отряду.'
};
return {
t: t, c: c, v: v, level: 1, xpText: '20 / 100', xpW: '20%',
langs: [seg('lang', 'ru', 'Русский', L), seg('lang', 'en', 'English', L)],
themes: [seg('theme', 'светлая', v.light), seg('theme', 'тёмная', v.dark)],
provs: [seg('p', 'claude', 'Claude'), seg('p', 'gpt', 'GPT'), seg('p', 'gemini', 'Gemini')],
modes: [seg('m', 'key', v.key), seg('m', 'sub', v.sub)],
isKey: s.m === 'key', isSub: s.m === 'sub',
speak: tog('speak'), hands: tog('hands'),
supOpen: !!s.sup, supLabel: s.sup ? v.supHide : v.supBtn, supToggle: function () { self.setState({ sup: !s.sup }); }, supForm: !s.supSent, supSent: !!s.supSent, supSend: function () { self.setState({ supSent: true }); },
games: [seg('game', 'solo', v.gm[0]), seg('game', 'friends', v.gm[1]), seg('game', 'all', v.gm[2])], online: s.game !== 'solo',
visRows: ['h', 'm', 'g', 'e', 'd'].map(function (k) { return { label: t.sph[k], color: c[k], opts: v.vo.map(function (lab, i) { var on = s.vis[k] === i; return { label: lab, on: on, bg: on ? c.fg : 'transparent', fg: on ? c.bg : c.fg, pick: function () { var m = Object.assign({}, s.vis); m[k] = i; self.setState({ vis: m }); } }; }) }; })
};
}
}
"""
def seg(lst, label):
    return '<div role="group" aria-label="' + label + '" style="display: flex; flex-wrap: wrap; gap: 2px; padding: 2px; border-radius: 24px; border: 1px solid {{c.line}}; background: {{c.card}}; align-self: flex-start"><sc-for list="{{ ' + lst + ' }}" as="o" hint-placeholder-count="2"><button type="button" class="tap" onClick="{{ o.pick }}" aria-pressed="{{ o.on }}" style="min-height: 44px; padding: 0 18px; border: 0; border-radius: 22px; background: {{o.bg}}; color: {{o.fg}}; font-family: inherit; font-size: 15px; font-weight: 500; cursor: pointer">{{o.label}}</button></sc-for></div>\n'
def row(title, body):
    return '<section style="display: flex; flex-wrap: wrap; gap: 12px 32px; padding: 28px 0; border-top: 1px solid {{c.line}}">\n<h2 style="flex: 0 0 160px; margin: 0; padding-top: 10px; font-family: SERIF; font-size: 20px; font-weight: 600; line-height: 1.2">' + title + '</h2>\n<div style="flex: 1 1 320px; min-width: 0; display: flex; flex-direction: column; gap: 12px">\n' + body + '</div>\n</section>\n'
def note(k):
    return '<div style="font-size: 14px; color: {{c.dim}}; text-wrap: pretty; max-width: 60ch">{{v.' + k + '}}</div>\n'
def toggle(k):
    return '<div style="min-height: 48px; display: flex; align-items: center; justify-content: space-between; gap: 16px"><div style="text-wrap: pretty">{{v.' + k + '}}</div><button type="button" class="tap" role="switch" aria-checked="{{ ' + k + '.on }}" aria-label="{{v.' + k + '}}" onClick="{{ ' + k + '.pick }}" style="flex: none; position: relative; width: 52px; height: 44px; padding: 0; border: 0; background: transparent; cursor: pointer"><span style="position: absolute; left: 0; top: 7px; width: 52px; height: 30px; border-radius: 15px; background: {{' + k + '.track}}; transition: background .2s"></span><span style="position: absolute; left: {{' + k + '.knob}}; top: 9px; width: 26px; height: 26px; border-radius: 50%; background: #FFFFFF; box-shadow: 0 1px 3px rgba(0,0,0,0.3); transition: left .25s cubic-bezier(.16,1,.3,1)"></span></button></div>\n'
agent = seg('provs', '{{v.agent}}') + note('agentNote') + seg('modes', '{{v.how}}') + """<sc-if value="{{ isKey }}" hint-placeholder-val="{{ true }}">
<div style="display: flex; flex-direction: column; gap: 6px">
<label for="apikey" style="font-size: 14px; font-weight: 600">{{v.keyLabel}}</label>
<div class="field" style="display: flex; border-radius: 12px; border: 1px solid {{c.line}}; background: {{c.card}}; max-width: 420px"><input id="apikey" type="password" autocomplete="off" placeholder="{{v.keyPh}}" style="flex: 1; min-width: 0; min-height: 48px; padding: 0 16px; border: 0; background: transparent; color: {{c.fg}}; font-family: inherit; font-size: 16px"></div>
""" + note('keyNote') + """</div>
</sc-if>
<sc-if value="{{ isSub }}" hint-placeholder-val="{{ false }}">
""" + note('subNote') + """</sc-if>
""" + note('none')
VIS = """<sc-if value="{{ online }}" hint-placeholder-val="{{ true }}">
""" + row('{{v.see}}', note('always') + """<div style="display: flex; flex-direction: column">
<sc-for list="{{ visRows }}" as="r" hint-placeholder-count="5">
<div style="min-height: 56px; display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 6px 16px; border-top: 1px solid {{c.line}}">
<div style="display: flex; align-items: center; gap: 10px"><span aria-hidden="true" style="flex: none; width: 10px; height: 10px; border-radius: 50%; background: {{r.color}}"></span><span>{{r.label}}</span></div>
<div role="group" aria-label="{{r.label}}" style="display: flex; gap: 2px; padding: 2px; border-radius: 24px; border: 1px solid {{c.line}}; background: {{c.card}}"><sc-for list="{{ r.opts }}" as="o" hint-placeholder-count="3"><button type="button" class="tap" onClick="{{ o.pick }}" aria-pressed="{{ o.on }}" style="min-height: 44px; padding: 0 14px; border: 0; border-radius: 22px; background: {{o.bg}}; color: {{o.fg}}; font-family: inherit; font-size: 14px; font-weight: 500; cursor: pointer">{{o.label}}</button></sc-for></div>
</div>
</sc-for>
</div>
""" + note('seeNote')) + """</sc-if>
"""
def link(label, primary=False):
    st = 'border: 0; background: {{c.acc}}; color: {{c.accFg}}; font-weight: 600' if primary else 'border: 1px solid {{c.line}}; background: {{c.card}}; color: {{c.fg}}; font-weight: 500'
    return '<a href="#" class="tap" style="min-height: 48px; padding: 0 20px; border-radius: 24px; ' + st + '; font-size: 15px; display: flex; align-items: center">' + label + '</a>'
SUP = row('{{v.sup}}', note('supNote') + """<button type="button" class="tap" onClick="{{ supToggle }}" aria-expanded="{{ supOpen }}" style="align-self: flex-start; min-height: 48px; padding: 0 22px; border-radius: 24px; border: 0; background: {{c.acc}}; color: {{c.accFg}}; font-family: inherit; font-size: 15px; font-weight: 600; cursor: pointer">{{supLabel}}</button>
<sc-if value="{{ supOpen }}" hint-placeholder-val="{{ true }}">
<div style="display: flex; flex-direction: column; gap: 20px; padding-top: 8px">
<sc-if value="{{ supForm }}" hint-placeholder-val="{{ true }}">
<div style="display: flex; flex-direction: column; gap: 12px; max-width: 420px">
<div style="display: flex; flex-direction: column; gap: 6px"><label for="supmail" style="font-size: 14px; font-weight: 600">{{v.fMail}}</label><div class="field" style="FIELD"><input id="supmail" type="email" autocomplete="email" placeholder="{{v.fMailPh}}" style="flex: 1; min-width: 0; min-height: 48px; padding: 0 16px; border: 0; background: transparent; color: {{c.fg}}; font-family: inherit; font-size: 16px"></div></div>
<div style="display: flex; flex-direction: column; gap: 6px"><label for="supmsg" style="font-size: 14px; font-weight: 600">{{v.fMsg}}</label><div class="field" style="FIELD"><textarea id="supmsg" rows="3" placeholder="{{v.fMsgPh}}" style="flex: 1; min-width: 0; padding: 12px 16px; border: 0; outline: none; resize: vertical; background: transparent; color: {{c.fg}}; font-family: inherit; font-size: 16px; line-height: 1.45"></textarea></div></div>
<button type="button" class="tap" onClick="{{ supSend }}" style="align-self: flex-start; min-height: 48px; padding: 0 22px; border-radius: 24px; border: 0; background: {{c.fg}}; color: {{c.bg}}; font-family: inherit; font-size: 15px; font-weight: 600; cursor: pointer">{{v.fSend}}</button>
</div>
</sc-if>
<sc-if value="{{ supSent }}" hint-placeholder-val="{{ false }}"><div role="status" style="font-weight: 600">{{v.fDone}}</div></sc-if>
<div style="display: flex; flex-direction: column; gap: 8px">
<div style="font-size: 14px; font-weight: 600">{{v.soc}}</div>
<div style="display: flex; flex-wrap: wrap; gap: 8px">""" + link('GitHub') + link('Telegram') + link('X') + """</div>
</div>
</div>
</sc-if>
<a href="#" style="align-self: flex-start; min-height: 44px; display: flex; align-items: center; font-size: 14px; color: {{c.dim}}; text-decoration: underline; text-underline-offset: 3px">{{v.src}}</a>
""")
page = b.head("Life — настройки") + b.ROOT + b.sidebar('settings') + """
<main style="flex: 1 1 560px; min-width: 0; min-height: 100vh; box-sizing: border-box; padding: 40px 40px; display: flex; flex-direction: column; align-items: center">
<div style="width: 100%; max-width: 720px; display: flex; flex-direction: column">
<h1 style="margin: 0 0 28px; font-family: SERIF; font-size: 40px; font-weight: 500; line-height: 1.1; letter-spacing: -0.015em">{{v.title}}</h1>
""" + row('{{v.lang}}', seg('langs', '{{v.lang}}') + note('langNote')) + row('{{v.look}}', seg('themes', '{{v.look}}')) + row('{{v.game}}', seg('games', '{{v.game}}') + note('gNote')) + VIS + row('{{v.agent}}', agent) + row('{{v.voice}}', toggle('speak') + toggle('hands') + note('voiceNote')) + SUP + """</div>
</main>
</div>
""" + b.tail(1280, LOGIC)
open(os.path.join(b.out, 'Agent-settings.dc.html'), 'w', encoding='utf-8').write(page.replace('SERIF', b.SERIF).replace('style="FIELD"', 'style="display: flex; border-radius: 12px; border: 1px solid {{c.line}}; background: {{c.card}}"'))
