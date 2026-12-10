#!/usr/bin/env bash
# The gain test — reproduce in one command. Reads the deployed Play module out of ~/kythe-repo,
# wraps it with a localStorage stub and a minimal State, and prints the gain with its 95% band.
set -euo pipefail
REF="${1:-dawn/deploy-from-commit}"
TMP="$(mktemp -d)"
git -C "$HOME/kythe-repo" show "$REF:src/17-play.js" > "$TMP/play.js"
cat > "$TMP/run.js" <<'JS'
const fs = require('fs');
const src = fs.readFileSync(process.env.PLAY_JS, 'utf8');
function fresh() {
  const store = {};
  const localStorage = {
    getItem: k => (k in store ? store[k] : null),
    setItem: (k, v) => { store[k] = String(v); },
    removeItem: k => { delete store[k]; },
  };
  const wrap = new Function('localStorage', 'document', 'window', `
    var State = { members: { a: {name:'a'}, b: {name:'b'} } };
    var window = {};
    ${src}
    return { golfPlaySeason };
  `);
  return wrap(localStorage, undefined, undefined);
}
const rounds = 6, bags = 6, SEEDS = 10;
const gains = { a: [], b: [] };
for (let seed = 1; seed <= SEEDS; seed++) {
  const s = fresh().golfPlaySeason({ members: ['a', 'b'], rounds, bags, seed });
  s.members.forEach(m => gains[m.name].push(m.gain.mean));
}
for (const k of Object.keys(gains)) {
  const v = gains[k], n = v.length;
  const mean = v.reduce((x, y) => x + y, 0) / n;
  const sd = Math.sqrt(v.reduce((x, y) => x + (y - mean) ** 2, 0) / (n - 1));
  const se = sd / Math.sqrt(n);
  console.log(`${k}  n=${n}  mean gain ${mean.toFixed(2)} strokes/playthrough  95% CI ${(mean - 1.96 * se).toFixed(2)} .. ${(mean + 1.96 * se).toFixed(2)}`);
  console.log(`   per-season means: ${v.map(x => x.toFixed(1)).join(', ')}`);
}
JS
PLAY_JS="$TMP/play.js" node "$TMP/run.js"
rm -rf "$TMP"
