const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const root = process.argv[2] || process.cwd();
const app = fs.readFileSync(path.join(root, 'app.js'), 'utf8');
const html = fs.readFileSync(path.join(root, 'index.html'), 'utf8');

assert.match(app, /function finalizeResult\(\)\{[^}]*resultFinalized=true/s);
assert.match(app, /function reopenResult\(\)\{[^}]*resultFinalized=false/s);
assert.match(app, /\$\("reopenBtn"\)\.onclick=reopenResult/);
assert.match(html, /id="reopenBtn"[^>]*hidden/);
assert.match(app, /function reopenResult\(\)\{if\(mpRole==="client"/);
assert.match(app, /\$\("reopenBtn"\)\.hidden=mpRole==="client"\|\|!resultFinalized/);
assert.match(app, /resultFinalized=!!d\.resultFinalized/);
assert.match(app, /\$\("finalizeBtn"\)\.disabled=resultFinalized/);
assert.match(app, /resultFinalized,timerEndAt/);
assert.match(app, /function next\(\)\{if\(mpRole==="client"\)return;if\(phase==="result"&&!resultFinalized\)/);
assert.match(app, /if\(phase==="result"\)\{/);
assert.match(app, /const missing=pendingResults\.some/);
assert.match(app, /if\(!resultFinalized\)finalizeResult\(\);\s*next\(\);/);
assert.match(app, /if\(phase==="idle"&&!currentCat\)spin\(\)/);
assert.match(app, /if\(!currentCat\|\|phase!=="ready"\)/);
assert.match(app, /const active=phase==="answer"/);
assert.match(app, /round\+\+;answers=players\.map\(\(\)=>""\);resultFinalized=false/);
assert.match(app, /roundCard=card;resultFinalized=false/);

// Firestore room documents are readable by all participants: never expose answers.
assert.doesNotMatch(app, /function roomSnapshot\(\)\{[^}]*answers[,}]/);
assert.match(app, /previousAnswerById=new Map/);
assert.match(app, /if\(Array\.isArray\(localSave\.players\)\)players=localSave\.players/);
assert.match(app, /allow read: if request\.auth != null/);

console.log('PASS: round recovery, native next-round flow, and private multiplayer answers');
