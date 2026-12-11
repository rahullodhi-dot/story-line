// node render_plate.js <config.json> <outdir>   -> outdir/f00000.jpg ... + labels.json
const http = require('http'), fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const ROOT = __dirname;
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.jpg': 'image/jpeg', '.png': 'image/png', '.json': 'application/json' };

(async () => {
  const [cfgPath, outDir] = process.argv.slice(2);
  const cfg = JSON.parse(fs.readFileSync(cfgPath, 'utf8'));
  fs.mkdirSync(outDir, { recursive: true });
  const srv = http.createServer((req, res) => {
    const f = path.join(ROOT, decodeURIComponent(req.url.split('?')[0]));
    if (!f.startsWith(ROOT) || !fs.existsSync(f)) { res.writeHead(404); return res.end(); }
    res.writeHead(200, { 'Content-Type': MIME[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(res);
  }).listen(0);
  const port = srv.address().port;
  const browser = await chromium.launch({ args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--enable-unsafe-swiftshader'] });
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
  page.on('console', m => console.log('[page]', m.text()));
  page.on('pageerror', e => console.log('[pageerror]', e.message));
  await page.goto(`http://127.0.0.1:${port}/${cfg.page || 'globe.html'}`);
  await page.waitForFunction(() => window.ready === true && typeof window.setup === 'function');
  const info = await page.evaluate(c => window.setup(c), cfg);
  console.log('GL:', info);
  const fps = cfg.fps || 24, n = Math.round(cfg.duration * fps), labels = [];
  const canvas = await page.$('canvas'); const t0 = Date.now();
  const only = process.env.FRAMES ? process.env.FRAMES.split(',').map(Number) : null;
  for (let i = 0; i < n; i++) {
    if (only && !only.includes(i)) continue;
    const L = await page.evaluate(t => window.renderAt(t), i / fps);
    labels.push(L);
    fs.writeFileSync(path.join(outDir, `f${String(i).padStart(5, '0')}.jpg`), await canvas.screenshot({ type: 'jpeg', quality: 92 }));
    if (i % 48 === 0) console.log(`frame ${i}/${n}  ${((Date.now() - t0) / (i + 1)).toFixed(0)} ms/frame`);
  }
  fs.writeFileSync(path.join(outDir, 'labels.json'), JSON.stringify(labels));
  await browser.close(); srv.close();
  console.log('done', n, 'frames in', ((Date.now() - t0) / 1000).toFixed(0), 's');
})();
