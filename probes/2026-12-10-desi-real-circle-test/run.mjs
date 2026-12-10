// The real-circle test: run Kythe's own page, in a headless DOM, against a real GitHub repository
// and a real Gemini key — the path a person's own circle takes, not the demo's proxy.
//
// Why not the Demo Circle: the founder asked that I not exercise it (its per-IP limit lives in
// Netlify, so a test from his laptop spends the demo's allowance and looks like a visitor). A real
// circle is the same page with State.isGuestDemo false: geminiFetch goes straight to Google with
// the key I supply, and saveCircleState writes to a repository I own and can delete.
//
// Cap, stated before the first call: at most SIX text calls and ONE image call in this run.
//
// Copy this file into the kythe checkout (it needs that tree's node_modules/jsdom), then:
//   GEMINI_KEY=... GH_TOKEN=... REPO=owner/name node run.mjs [kythe.html]
import fs from 'fs';
import path from 'path';
import { JSDOM, VirtualConsole } from 'jsdom';

const FILE = process.argv[2] || path.join(process.env.HOME, 'kythe-repo', 'kythe.html');
const KEY = process.env.GEMINI_KEY;
const TOKEN = process.env.GH_TOKEN;
const REPO = process.env.REPO;
if (!KEY || !TOKEN || !REPO) { console.error('GEMINI_KEY, GH_TOKEN and REPO are required'); process.exit(2); }

const T0 = Date.now();
const stamp = () => ((Date.now() - T0) / 1000).toFixed(1).padStart(6) + 's';
const calls = [];
const log = (...a) => console.log(stamp(), ...a);

const vc = new VirtualConsole();
vc.on('jsdomError', (e) => log('jsdomError:', String(e && e.message).slice(0, 200)));
vc.on('warn', (...a) => log('page warn:', String(a.join(' ')).slice(0, 200)));
vc.on('error', (...a) => log('page error:', String(a.join(' ')).slice(0, 300)));

const html = fs.readFileSync(FILE, 'utf8');
const dom = new JSDOM(html, { runScripts: 'dangerously', pretendToBeVisual: true, url: 'https://kythe.app/', virtualConsole: vc });
const w = dom.window;

// The page expects a browser's fetch, TextDecoder and AbortController; node has all three.
w.fetch = (url, opts) => {
  const u = String(url);
  const label = u.includes('generativelanguage')
    ? 'gemini ' + (u.match(/models\/([^:?]+):(\w+)/) || [, '?', '?'])[1] + ' ' + (u.match(/models\/[^:?]+:(\w+)/) || [, '?'])[1]
    : u.includes('api.github.com') ? 'github ' + u.replace('https://api.github.com', '') : u;
  calls.push({ label, at: Date.now() });
  return fetch(u, opts);
};
w.TextDecoder = TextDecoder;
w.TextEncoder = TextEncoder;
w.AbortController = AbortController;

const sleep = (ms) => new Promise(r => setTimeout(r, ms));
const g = (expr) => w.eval(expr);

async function main() {
  await sleep(600);   // boot: seeds the demo, renders the welcome page
  log('booted; member keys =', g('Object.keys(State.members).join(",")'));

  // --- a real circle, with my own key, in a repository I own -------------------------------
  g(`localStorage.setItem('kythe', JSON.stringify(${JSON.stringify({ repo: REPO, owner: REPO.split('/')[0], token: TOKEN, keys: { google: { key: KEY } } })}))`);
  g(`setConnected(${JSON.stringify(REPO)})`);
  log('stored circle =', JSON.stringify(g('ghStored()').repo), ' isGuestDemo =', g('State.isGuestDemo'));

  // The repository the app will write to is mine and exists (checked outside this script).
  const state = await g('ghRepoState(' + JSON.stringify(REPO) + ', localStorage.getItem("kythe") ? JSON.parse(localStorage.getItem("kythe")).token : "")');
  log('ghRepoState =', state);

  // --- one salon turn: two members, the app's own prompt and its own SSE reader ------------
  const names = g('Object.keys(State.members)');
  const two = names.slice(0, 1);
  // Shrink the room the app's own way: hearing off is "you stopped her hearing", which takes her
  // out of the turn. No function is replaced, so the turn that runs is the turn a person runs.
  g(`(${JSON.stringify(names.slice(1))}).forEach(n => { getMemberPresence(n).hearUser = false; })`);
  log('turn 1 members =', g('getActiveSalonMembers().join(",")'));
  g(`State.chatTarget = 'all'`);
  const before = g('(State.threads.all||[]).length');
  g(`switchView('home')`);
  await sleep(300);
  const input = w.document.getElementById('user-chat-input');
  if (!input) { log('FATAL: no #user-chat-input in the page'); process.exit(1); }
  input.value = 'Say one true sentence each about what you would want a room like this to be good for.';

  const t1 = Date.now();
  try {
    await g('sendUserMessage()');
  } catch (e) {
    log('sendUserMessage threw:', String(e && e.message).slice(0, 300));
  }
  const after = g('(State.threads.all||[]).length');
  log(`turn 1 took ${((Date.now() - t1) / 1000).toFixed(1)}s; transcript ${before} -> ${after} entries`);
  const tail = g(`JSON.stringify((State.threads.all||[]).slice(-4).map(m => ({ who: m.who, text: String(m.text).slice(0, 220) })))`);
  log('last entries:', tail);

  // --- did the circle reach the repository? ------------------------------------------------
  let pushed = false;
  try { pushed = await g('ghPushCircle()'); } catch (e) { log('ghPushCircle threw:', String(e && e.message)); }
  log('ghPushCircle landed =', pushed, ' ghLast =', JSON.stringify(g('_ghLast')));

  log('calls made:', calls.length);
  for (const c of calls) log('  call:', c.label);
  const textCalls = calls.filter(c => c.label.startsWith('gemini')).length;
  log(`TOTAL gemini calls: ${textCalls} (cap 6 text + 1 image)`);
}

main().then(() => { log('done'); process.exit(0); }).catch(e => { log('FATAL', e && e.stack || e); process.exit(1); });
