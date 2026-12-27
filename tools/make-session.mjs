// Student session poster (regular format, 1080x1350) + WhatsApp message.
// Usage: node tools/make-session.mjs <session.json> [outDir]
// The photo path in the JSON should point OUTSIDE this repo (real people's photos stay private).
import { launchBrowser } from './browser.mjs';
import fs from 'fs'; import path from 'path'; import { fileURLToPath, pathToFileURL } from 'url';
const root = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const S = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const out = process.argv[3] || path.join(root, 'out');
fs.mkdirSync(out, { recursive: true });
S.photo = pathToFileURL(path.resolve(S.photo)).href;
const slug = (S.name + '-' + (S.day || 'session')).toLowerCase().replace(/[^a-z0-9]+/g, '-');
const b = await launchBrowser();
const p = await b.newPage({ viewport: { width: 1080, height: 1350 } });
await p.goto(pathToFileURL(path.join(root, 'templates/session-post/session.html')).href);
await p.evaluate(s => window.fill(s), S);
await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(400);
await p.screenshot({ path: path.join(out, `session-${slug}.png`) });
await b.close();
const pts = (S.points_long || S.points).map((x, i) => `${i + 1}\u20E3 ${x}`).join('\n');
const msg = `📢 *Live Session Tonight: ${S.title_plain}*

Hi everyone 👋

Tonight we have *${S.name} from ${S.college}* joining us for a special session${S.about ? ' on ' + S.about : ''}.

🗓 *${S.date_long}*
⏰ *${S.time}*

What we'll cover:
${pts}

Come with your questions. ${S.name} has been exactly where you are right now, so ask anything.

🔗 The joining link will be shared here before ${S.time.replace(':00', '')}.

See you tonight! 💪
`;
fs.writeFileSync(path.join(out, `session-${slug}-whatsapp.txt`), msg);
if (/\u2014/.test(msg + JSON.stringify(S))) console.warn('WARNING: em dash found, remove it');
console.log('wrote', out, slug);
