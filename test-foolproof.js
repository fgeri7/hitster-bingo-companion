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
assert.match(app, /const missing=hasMissingBoardSelections\(\)/);
assert.match(app, /if\(!resultFinalized\)finalizeResult\(\);\s*next\(\);/);
assert.match(app, /if\(phase==="idle"&&!currentCat\)spin\(\)/);
assert.match(app, /if\(!currentCat\|\|phase!=="ready"\)/);
assert.match(app, /const active=phase==="answer"/);
assert.match(app, /round\+\+;answers=players\.map\(\(\)=>""\);resultFinalized=false/);
assert.match(app, /roundCard=card;resultFinalized=false/);
assert.match(app, /function endTimer\(\)\{if\(mpRole==="client"\|\|phase!=="answer"\)return;/);
assert.match(app, /window\.__hbCanStartPlayback=/);
assert.match(app, /window\.__hbCanAdvanceNextTrack=/);
assert.match(app, /const hasMissingBoardSelections=\(\)=>/);

// Shared Firestore room documents must never contain private answer text or auth UIDs.
assert.match(app, /players:players\.map\(\(\{authUid,\.\.\.p\}\)=>p\)/);
assert.match(app, /pendingResults:pendingResults\.map\(\(\{answer,\.\.\.r\}\)=>r\)/);
assert.doesNotMatch(app, /function roomSnapshot\(\)\{[^}]*players,answers[,}]/);
assert.match(app, /previousById=new Map/);
assert.match(app, /pendingResults=\(d\.pendingResults\|\|\[\]\)\.map\(r=>/);
assert.match(app, /if\(Array\.isArray\(localSave\.pendingResults\)\)pendingResults=localSave\.pendingResults/);
console.log('PASS: round recovery, native playback preflight, phase guards, and private multiplayer state');
