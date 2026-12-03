// Builds the static project site into site/public:
// every mockup board is rendered to plain HTML (no canvas runtime needed), plus a landing page in Russian and English.
// Usage: node site/build.js
const fs = require('fs');
const path = require('path');

const root = path.join(__dirname, '..');
const src = path.join(root, 'mockups', 'canvas', 'project');
const out = path.join(__dirname, 'public');
const canvas = JSON.parse(fs.readFileSync(path.join(src, 'canvas.json'), 'utf8'));

// ---------- board renderer ----------
class DCLogic { constructor() { this.props = {}; this.state = null; } setState() {} }
const look = (scope, p) => p.trim().split('.').reduce((o, k) => (o == null ? undefined : o[k]), scope);
function findBlock(s, tag) {
  const open = '<' + tag, close = '</' + tag + '>';
  const start = s.indexOf(open);
  if (start < 0) return null;
  const headEnd = s.indexOf('>', start);
  let depth = 1, i = headEnd + 1;
  while (depth > 0) {
    const no = s.indexOf(open, i), nc = s.indexOf(close, i);
    if (nc < 0) throw new Error('unclosed ' + tag);
    if (no >= 0 && no < nc) { depth++; i = no + open.length; } else { depth--; i = nc + close.length; }
  }
  return { start, end: i, head: s.slice(start, headEnd + 1), inner: s.slice(headEnd + 1, i - close.length) };
}
function fill(s, scope) {
  for (;;) {
    const f = findBlock(s, 'sc-for'), c = findBlock(s, 'sc-if');
    let b = null, isFor = false;
    if (f && (!c || f.start < c.start)) { b = f; isFor = true; } else if (c) b = c;
    if (!b) break;
    let rep = '';
    if (isFor) {
      const list = look(scope, b.head.match(/list="\{\{([^}]+)\}\}"/)[1]) || [];
      const as = b.head.match(/as="([^"]+)"/)[1];
      rep = list.map(item => fill(b.inner, Object.assign({}, scope, { [as]: item }))).join('');
    } else {
      rep = look(scope, b.head.match(/value="\{\{([^}]+)\}\}"/)[1]) ? fill(b.inner, scope) : '';
    }
    s = s.slice(0, b.start) + rep + s.slice(b.end);
  }
  return s.replace(/\son[A-Z][a-zA-Z]*="\{\{[^}]+\}\}"/g, '').replace(/\{\{([^}]+)\}\}/g, (_, p) => {
    const v = look(scope, p);
    return v == null || typeof v === 'function' ? '' : String(v);
  });
}
function renderBoard(file, lang) {
  const text = fs.readFileSync(path.join(src, file), 'utf8');
  const tpl = text.split('<x-dc>')[1].split('</x-dc>')[0];
  const hm = tpl.match(/<helmet>([\s\S]*?)<\/helmet>/);
  const helmet = hm ? hm[1] : '';
  const body = tpl.replace(/<helmet>[\s\S]*?<\/helmet>/, '');
  const m = text.match(/<script[^>]*data-dc-script[^>]*>([\s\S]*?)<\/script>/);
  let vals = {};
  if (m) {
    const Component = new Function('DCLogic', m[1] + '\nreturn Component;')(DCLogic);
    const comp = new Component();
    comp.props = { lang: lang === 'en' ? 'English' : 'Русский' };
    vals = comp.renderVals();
  }
  return '<!doctype html><html lang="' + lang + '"><head><meta charset="utf-8"><meta name="robots" content="noindex">' + helmet + '</head><body>' + fill(body, vals) + '</body></html>';
}

fs.rmSync(out, { recursive: true, force: true });
for (const lang of ['ru', 'en']) {
  fs.mkdirSync(path.join(out, 'boards', lang), { recursive: true });
  for (const file of canvas.order) {
    fs.writeFileSync(path.join(out, 'boards', lang, file.replace('.dc.html', '.html')), renderBoard(file, lang));
  }
}

// ---------- landing ----------
const REPO = 'https://github.com/Vladimir-Pirotskiy/life-game';
const T = {
  ru: {
    title: 'Life — игра, в которой прокачиваешь собственную жизнь',
    desc: 'Открытая игра: пишешь или говоришь, что сделал, получаешь опыт по пяти сферам жизни. Терминал, веб и телефон.',
    h1: 'Игра, в которой прокачиваешь собственную жизнь',
    lead: 'Пишешь или говоришь, что сделал. Игра разбирает запись, начисляет опыт и показывает, какие стороны жизни ты забросил.',
    status: 'Сейчас это макеты: кода игры ещё нет. Ниже экраны, какими они задуманы.',
    code: 'Исходники на GitHub', other: 'English', otherHref: '/en/',
    rules: 'Как это устроено',
    r: [
      ['Пять сфер', 'Здоровье, осознанность, деньги, эффективность, развитие. Цель — ровная форма, а не рекорд в одной сфере.'],
      ['Без штрафов', 'Пропущенный день ничего не обнуляет. Вместо серии игра считает активные дни из последних четырнадцати.'],
      ['Свой агент', 'Записи разбирает Claude, GPT или Gemini по твоему ключу или подписке. Можно говорить голосом. Без агента игра работает на простых правилах.'],
      ['Один, с друзьями, со всеми', 'Одна игра и три режима: в одиночку против своей прошлой недели, отрядом до шести человек или в недельной лиге.'],
      ['Твоё остаётся твоим', 'Текст записей не видит никто. Любую сферу, квест или задачу можно скрыть: отряд увидит прогресс без названия.'],
      ['Бесплатно и открыто', 'Вся игра бесплатная, включая онлайн. Лицензия AGPL-3.0. Проект живёт на донаты; их приём ещё не подключён.']
    ],
    groups: [
      ['Терминал', 'Основная версия: игра живёт там же, где ты работаешь.', [['CLI', 'Сессия'], ['CLI-Voice', 'Голос'], ['CLI-Party', 'Отряд'], ['Donut', 'Пончик']]],
      ['Веб', 'Тот же герой и журнал в браузере.', [['B-Terminal', 'Сегодня'], ['Progress', 'Прогресс'], ['People', 'Люди'], ['Agent-settings', 'Настройки']]],
      ['Телефон', 'Записать сделанное на ходу, голосом или текстом.', [['B-Terminal-mobile', 'Сегодня'], ['Voice-mobile', 'Разговор'], ['Progress-mobile', 'Прогресс'], ['People-mobile', 'Люди']]]
    ],
    sample: 'Имена и числа на экранах — данные для примера. Это снимки макетов: кнопки на них не нажимаются.',
    foot: 'Life · открытый проект под лицензией AGPL-3.0', open: 'Открыть экран'
  },
  en: {
    title: 'Life — a game where you level up your own life',
    desc: 'An open game: type or say what you did and earn XP across five spheres of life. Terminal, web and phone.',
    h1: 'A game where you level up your own life',
    lead: 'Type or say what you did. The game parses the entry, awards XP and shows which sides of your life you have neglected.',
    status: 'These are mockups for now: there is no game code yet. Below are the screens as designed.',
    code: 'Source on GitHub', other: 'Русский', otherHref: '/',
    rules: 'How it works',
    r: [
      ['Five spheres', 'Health, mindfulness, money, efficiency, growth. The goal is an even shape, not a record in one sphere.'],
      ['No penalties', 'A skipped day resets nothing. Instead of a streak the game counts active days out of the last fourteen.'],
      ['Your own agent', 'Entries are parsed by Claude, GPT or Gemini with your key or subscription. You can speak. Without an agent the game runs on simple rules.'],
      ['Solo, with friends, with everyone', 'One game, three modes: alone against your own last week, in a squad of up to six, or in a weekly league.'],
      ['Yours stays yours', 'Nobody sees the text of your entries. Any sphere, quest or task can be hidden: the squad sees progress without the name.'],
      ['Free and open', 'The whole game is free, online included. AGPL-3.0 licence. The project runs on donations; they are not connected yet.']
    ],
    groups: [
      ['Terminal', 'The main version: the game lives where you already work.', [['CLI', 'Session'], ['CLI-Voice', 'Voice'], ['CLI-Party', 'Squad'], ['Donut', 'Donut']]],
      ['Web', 'The same hero and log in the browser.', [['B-Terminal', 'Today'], ['Progress', 'Progress'], ['People', 'People'], ['Agent-settings', 'Settings']]],
      ['Phone', 'Log what you did on the go, by voice or text.', [['B-Terminal-mobile', 'Today'], ['Voice-mobile', 'Conversation'], ['Progress-mobile', 'Progress'], ['People-mobile', 'People']]]
    ],
    sample: 'Names and numbers on the screens are sample data. These are snapshots of mockups: the buttons do not respond.',
    foot: 'Life · an open project under the AGPL-3.0 licence', open: 'Open the screen'
  }
};

function frame(lang, name, label, t) {
  const src = canvas.boards[name + '.dc.html'];
  const phone = src.w < 500;
  // web boards share one frame size so the tiles line up
  const b = phone ? src : { w: src.w < 1000 ? 900 : 1280, h: 844 };
  if (name === 'Agent-settings') b.w = 1280;
  const href = '/boards/' + lang + '/' + name + '.html';
  return '<figure class="shot' + (phone ? ' phone' : '') + '"><div class="view" data-w="' + b.w + '" data-h="' + b.h + '" style="aspect-ratio:' + b.w + '/' + b.h + '">' +
    '<iframe src="' + href + '" title="' + label + '" loading="lazy" tabindex="-1" width="' + b.w + '" height="' + b.h + '"></iframe></div>' +
    '<figcaption><span>' + label + '</span><a href="' + href + '" aria-label="' + t.open + ': ' + label + '">' + t.open + '</a></figcaption></figure>';
}

function page(lang) {
  const t = T[lang];
  return `<!doctype html>
<html lang="${lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${t.title}</title>
<meta name="description" content="${t.desc}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Literata:wght@500;600&family=Golos+Text:wght@400;500;600&display=swap">
<style>
:root{--bg:#FAF8F3;--card:#FFFFFF;--fg:#171614;--dim:#615D54;--line:#E6E1D6;--acc:#C2481F;--serif:'Literata',Georgia,serif}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--fg);font-family:'Golos Text',system-ui,sans-serif;font-size:17px;line-height:1.5;-webkit-font-smoothing:antialiased}
::selection{background:#F3D2C4;color:#171614}
a{color:inherit;text-underline-offset:3px}
a:focus-visible{outline:2px solid var(--acc);outline-offset:3px;border-radius:4px}
.wrap{max-width:1180px;margin:0 auto;padding:0 24px}
.top{display:flex;align-items:center;justify-content:space-between;gap:16px;padding:20px 0}
.logo{font-family:var(--serif);font-size:26px;font-weight:600;letter-spacing:-.01em;text-decoration:none}
.top nav{display:flex;gap:20px;font-size:15px}
.top nav a{min-height:44px;display:flex;align-items:center}
.hero{padding:56px 0 64px;display:grid;grid-template-columns:minmax(0,1fr);gap:40px}
h1{margin:0;font-family:var(--serif);font-weight:500;font-size:clamp(2.4rem,6vw,4.4rem);line-height:1.04;letter-spacing:-.025em;text-wrap:balance;max-width:16ch}
.lead{margin:20px 0 0;font-size:clamp(1.1rem,2vw,1.3rem);max-width:52ch;text-wrap:pretty}
.status{margin:16px 0 0;color:var(--dim);max-width:60ch;text-wrap:pretty}
.btn{margin-top:28px;display:inline-flex;align-items:center;min-height:52px;padding:0 26px;border-radius:26px;background:var(--fg);color:var(--bg);font-weight:600;text-decoration:none;transition:transform .25s cubic-bezier(.16,1,.3,1),background .2s}
.btn:hover{background:var(--acc)}
.btn:active{transform:scale(.97)}
h2{margin:0;font-family:var(--serif);font-weight:500;font-size:clamp(1.8rem,3.4vw,2.6rem);line-height:1.1;letter-spacing:-.02em}
section{padding:56px 0;border-top:1px solid var(--line)}
.ghead{display:flex;flex-wrap:wrap;align-items:baseline;gap:6px 20px;margin-bottom:28px}
.ghead p{margin:0;color:var(--dim)}
.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:32px 28px}
.grid.phones{grid-template-columns:repeat(4,minmax(0,1fr))}
.shot{margin:0;display:flex;flex-direction:column;gap:10px}
.view{position:relative;width:100%;overflow:hidden;border-radius:14px;background:var(--card);box-shadow:0 1px 2px rgba(23,22,20,.06),0 24px 48px -28px rgba(23,22,20,.35)}
.phone .view{border-radius:26px}
.view iframe{position:absolute;left:0;top:0;border:0;transform-origin:0 0;pointer-events:none}
figcaption{display:flex;justify-content:space-between;gap:12px;font-size:15px}
figcaption span{font-weight:600}
figcaption a{color:var(--dim)}
.first{grid-column:1/-1}
.rules{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:0 48px;margin-top:20px}
.rules div{padding:20px 0;border-top:1px solid var(--line)}
.rules h3{margin:0 0 6px;font-family:var(--serif);font-size:1.25rem;font-weight:600;line-height:1.25}
.rules p{margin:0;color:var(--dim);text-wrap:pretty}
.note{margin:28px 0 0;color:var(--dim);font-size:15px;max-width:70ch}
footer{padding:32px 0 56px;border-top:1px solid var(--line);display:flex;flex-wrap:wrap;justify-content:space-between;gap:12px 24px;font-size:15px;color:var(--dim)}
@media (max-width:820px){.grid{grid-template-columns:minmax(0,1fr)}.grid.phones{grid-template-columns:repeat(2,minmax(0,1fr))}.hero{padding:32px 0 48px}section{padding:44px 0}}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}.btn{transition:none}}
</style>
</head>
<body>
<div class="wrap">
<header class="top">
<a class="logo" href="${lang === 'en' ? '/en/' : '/'}">Life</a>
<nav><a href="${REPO}">GitHub</a><a href="${t.otherHref}" lang="${lang === 'en' ? 'ru' : 'en'}">${t.other}</a></nav>
</header>
<main>
<div class="hero">
<div>
<h1>${t.h1}</h1>
<p class="lead">${t.lead}</p>
<p class="status">${t.status}</p>
<a class="btn" href="${REPO}">${t.code}</a>
</div>
</div>
${t.groups.map((g, gi) => `<section>
<div class="ghead"><h2>${g[0]}</h2><p>${g[1]}</p></div>
<div class="grid${gi === 2 ? ' phones' : ''}">
${g[2].map(b => frame(lang, b[0], b[1], t)).join('\n')}
</div>
</section>`).join('\n')}
<section>
<h2>${t.rules}</h2>
<div class="rules">
${t.r.map(r => `<div><h3>${r[0]}</h3><p>${r[1]}</p></div>`).join('\n')}
</div>
<p class="note">${t.sample}</p>
</section>
</main>
<footer><span>${t.foot}</span><a href="${REPO}">${REPO.replace('https://', '')}</a></footer>
</div>
<script>
(function () {
  var views = document.querySelectorAll('.view');
  function fit() {
    views.forEach(function (v) {
      v.firstElementChild.style.transform = 'scale(' + (v.clientWidth / Number(v.dataset.w)) + ')';
    });
  }
  fit();
  window.addEventListener('resize', fit);
})();
</script>
</body>
</html>
`;
}

fs.writeFileSync(path.join(out, 'index.html'), page('ru'));
fs.mkdirSync(path.join(out, 'en'), { recursive: true });
fs.writeFileSync(path.join(out, 'en', 'index.html'), page('en'));
console.log('built', canvas.order.length * 2, 'boards and 2 pages into', path.relative(root, out));
