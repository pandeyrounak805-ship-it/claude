// Transparent end card in the reference's manner: mark, name and one line, centred, over the darkened last shot.
// usage: node endcard.mjs out.png 1920 1080 '{"brand":"BOONDH","line":"One drop is enough.","cta":"","logo":"/abs/logo.png","accent":"#5fd8e0"}'
import {createRequire} from 'module'; import fs from 'fs'; import path from 'path'; import {fileURLToPath} from 'url'
const {chromium} = createRequire(import.meta.url)('playwright')
const [,, out, W, H, js] = process.argv, c = JSON.parse(js), here = path.dirname(fileURLToPath(import.meta.url))
const b64 = f => fs.readFileSync(f).toString('base64'), font = n => `url(data:font/woff2;base64,${b64(path.join(here, '../assets/fonts', n))})`
const u = Math.min(+W, +H*1.0) / 100, a = c.accent || '#5fd8e0'
const esc = s => String(s||'').replace(/[&<>]/g, m => ({'&':'&amp;','<':'&lt;','>':'&gt;'}[m]))
const mark = c.logo ? `<img src="data:image/png;base64,${b64(c.logo)}" style="height:${22*u}px">`
 : `<svg width="${15*u}" height="${19*u}" viewBox="0 0 100 126"><path d="M50 4C50 4 8 58 8 84a42 38 0 0 0 84 0C92 58 50 4 50 4Z" fill="none" stroke="#fff" stroke-width="8"/><path d="M22 86c10-9 18-9 28 0s18 9 28 0" fill="none" stroke="${a}" stroke-width="8" stroke-linecap="round"/></svg>`
const html = `<style>@font-face{font-family:B;src:${font('yatra-one-latin-400-normal.woff2')}}@font-face{font-family:L;src:${font('bebas-neue-latin-400-normal.woff2')}}
*{margin:0}body{width:${W}px;height:${H}px;display:flex;flex-direction:column;align-items:center;justify-content:center;color:#fff}
h1{font:400 ${15*u}px/1 B;letter-spacing:.06em;margin:${2.5*u}px 0 ${1.5*u}px .06em}p{font:400 ${5*u}px/1.1 L;letter-spacing:.09em;color:#f6e7da}
b{font:400 ${4.4*u}px/1 L;letter-spacing:.1em;color:#1d0f08;background:${a};padding:${1.8*u}px ${3.6*u}px ${1.5*u}px;border-radius:9in;margin-top:${4*u}px}</style>${mark}<h1>${esc(c.brand)}</h1><p>${esc(c.line)}</p>${c.cta ? `<b>${esc(c.cta)}</b>` : ''}`
const br = await chromium.launch(), p = await br.newPage({viewport: {width: +W, height: +H}}); await p.setContent(html); await p.evaluate(() => document.fonts.ready)
await p.screenshot({path: out, omitBackground: true}); await br.close(); console.log('wrote', out)
