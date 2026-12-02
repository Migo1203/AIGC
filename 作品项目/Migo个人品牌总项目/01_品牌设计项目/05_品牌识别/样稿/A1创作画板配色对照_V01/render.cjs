const assert = require('node:assert/strict');
const { pathToFileURL } = require('node:url');
const path = require('node:path');
const fs = require('node:fs/promises');
const { chromium } = require(process.env.PLAYWRIGHT_CORE);

const options = [
  ['A', '炭黑＋银灰', '#B6B9C0', '#B6B9C0'],
  ['B', '单蓝点缀', '#639FFF', '#639FFF'],
  ['C', '蓝与玫红相撞', '#639FFF', '#F76EA9'],
];

async function main() {
  const browser = await chromium.launch({ executablePath: process.env.BROWSER_EXE });
  try {
    const source = await browser.newPage({ viewport: { width: 1440, height: 900 } });
    await source.goto(pathToFileURL(path.resolve(__dirname, '../A0画布主线_V02/index.html')).href);
    const original = await source.evaluate(() => ({
      board: document.querySelector('.board').outerHTML,
      css: [...document.querySelectorAll('style')].map(s => s.textContent).join('\n'),
    }));
    original.css += '\n' + await fs.readFile(path.resolve(__dirname, '../A0画布主线_V02/画板.css'), 'utf8');
    assert.match(original.css, /\.field svg/);
    const sheet = await browser.newPage({ viewport: { width: 3032, height: 816 }, reducedMotion: 'reduce' });
    await sheet.setContent(`<!doctype html><html lang="zh-CN"><meta charset="utf-8"><style>
      *{box-sizing:border-box}body{margin:0;padding:26px 40px;background:#222328;color:#f2f2f0;font:22px Arial,'Microsoft YaHei',sans-serif}
      h1{font-size:32px;margin:0}header{display:flex;justify-content:space-between;align-items:baseline;padding-bottom:16px;border-bottom:1px solid #4c4d52}
      main{display:grid;grid-template-columns:repeat(3,960px);gap:36px;margin-top:22px}figure{margin:0}figcaption{display:flex;align-items:center;gap:16px;height:38px;margin-bottom:10px;font-weight:bold}
      .swatches{margin-left:auto;display:flex;align-items:center;gap:10px}.swatches i{width:16px;height:16px;display:inline-block}
      header span,.swatches,footer{color:#c0c1c8;font:20px Consolas,'Microsoft YaHei',monospace}.shot{width:960px;height:600px;overflow:hidden;outline:1px solid #4c4d52}
      iframe{width:1440px;height:900px;display:block;transform:scale(.6666666667);transform-origin:0 0;border:0}footer{margin-top:22px;padding-top:14px;border-top:1px solid #4c4d52}
      </style><header><h1>A1 / 创作画板配色对照</h1><span>MIGO / HERO STUDY 01 · 1440 × 900</span></header><main></main><footer>同一首屏，同一段像素路径。先看 Migo 字样与精选作品入口，再比较哪一处细节更容易记住。</footer>`);
    await sheet.evaluate(({ original, options }) => {
      for (const [code, label, left, right] of options) {
        const figure = document.createElement('figure');
        const swatches = [...new Set([left, right])].map(c => `<i style="background:${c}"></i>${c}`).join(' ');
        figure.innerHTML = `<figcaption><b>${code}</b>${label}<span class="swatches">${swatches}</span></figcaption><div class="shot"><iframe title="${label}"></iframe></div>`;
        const board = new DOMParser().parseFromString(original.board, 'text/html').querySelector('.board');
        const svg = board.querySelector('svg');
        const defs = svg.querySelector('defs');
        const grain = defs.querySelector('pattern');
        const curve = svg.querySelector(':scope > path');
        const handles = svg.querySelector('.handles');
        grain.querySelector('rect').setAttribute('fill', '#777A83');
        handles.setAttribute('stroke', '#8B8D95');
        handles.setAttribute('fill', '#17181B');
        handles.querySelector('path:last-child').setAttribute('fill', '#B6B9C0');
        board.querySelector('button').hidden = false;
        for (const [id, x, color] of [['left', 731, left], ['right', 816, right]]) {
          const pattern = grain.cloneNode(true);
          pattern.id = 'grain-' + id;
          pattern.querySelector('rect').setAttribute('fill', color);
          defs.append(pattern);
          defs.insertAdjacentHTML('beforeend', `<clipPath id="clip-${id}"><rect x="${x}" width="85" height="150"/></clipPath>`);
          const segment = curve.cloneNode();
          segment.setAttribute('stroke', `url(#grain-${id})`);
          segment.setAttribute('clip-path', `url(#clip-${id})`);
          svg.insertBefore(segment, handles);
        }
        handles.insertAdjacentHTML('beforeend', `<rect x="812" y="43" width="8" height="8" fill="${right}" stroke="#17181B"/>`);
        figure.querySelector('iframe').srcdoc = `<!doctype html><html lang="zh-CN"><meta charset="utf-8"><style>${original.css}
          .board{--fg:#F1F1F0;--soft:#C2C3C6;--guide:#FFFFFF24;--mark:#B6B9C0;background:#17181B}.rail button[aria-pressed=true] .check{box-shadow:inset 0 0 0 2px #17181B}</style>${board.outerHTML}`;
        document.querySelector('main').append(figure);
      }
    }, { original, options });

    const frames = sheet.locator('iframe');
    assert.equal(await frames.count(), 3);
    let geometry;
    for (let i = 0; i < options.length; i++) {
      const frame = await (await frames.nth(i).elementHandle()).contentFrame();
      await frame.locator('.board').waitFor();
      const result = await frame.evaluate(async () => {
        await document.fonts.ready;
        return {
          sizes: ['.board', '.signature', '.bar nav', '.field', 'h1', '.statement p', '.rail'].map(s => document.querySelector(s).getBoundingClientRect().toJSON()),
          colors: ['left', 'right'].map(id => document.querySelector('#grain-' + id + ' rect').getAttribute('fill')),
          scroll: [document.documentElement.scrollWidth, document.documentElement.scrollHeight],
        };
      });
      assert.deepEqual(result.scroll, [1440, 900]);
      assert.deepEqual(result.colors, options[i].slice(2));
      geometry ??= result.sizes;
      assert.deepEqual(result.sizes, geometry);
    }
    await sheet.screenshot({ path: path.join(__dirname, '三版配色对照.png') });
    console.log('Verified equal geometry and candidate colors, 1440 × 900 each.');
  } finally {
    await browser.close();
  }
}

main().catch(error => { console.error(error); process.exitCode = 1; });
