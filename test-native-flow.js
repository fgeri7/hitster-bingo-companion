const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const main = fs.readFileSync(path.join(__dirname, 'android-wrapper/app/src/main/java/com/hitsterbingo/companion/MainActivity.kt'), 'utf8');
const app = fs.readFileSync(path.join(__dirname, 'android-wrapper/app/src/main/assets/companion/app.js'), 'utf8');
const bridge = fs.readFileSync(path.join(__dirname, 'android-wrapper/app/src/main/assets/bridge-inject.js'), 'utf8');

assert.match(main, /bingo\.evaluateJavascript\("document\.getElementById\('revealBtn'\)\?\.click\(\)", null\)/);
assert.match(main, /window\.__hbCanStartPlayback \? window\.__hbCanStartPlayback\(\) : true/);
assert.match(main, /window\.__hbCanAdvanceNextTrack \? window\.__hbCanAdvanceNextTrack\(\) : true/);
assert.doesNotMatch(main, /actionButton\("Következő"\) \{ bopster\.evaluateJavascript/);
assert.match(app, /window\.__hbCanStartPlayback=\(\)=>/);
assert.match(app, /if\(phase==="result"\)\{reportNative\("Ez a kör már lezárult/);
assert.match(app, /window\.__hbCanAdvanceNextTrack=\(\)=>/);
assert.match(app, /if\(!resultFinalized\)\{reportNative\("Előbb véglegesítsétek a kör eredményét/);
assert.match(app, /if\(hasMissingBoardSelections\(\)\)\{reportNative\("Minden helyes választ adó játékosnak/);
assert.match(app, /function hasMissingBoardSelections\(\)/);
assert.match(app, /window\.alert=message=>window\.__hbShowNotice\(message\)/);
console.log('PASS: native Play cannot replay a revealed track; Next requires finalized results and all Bingo claims');
