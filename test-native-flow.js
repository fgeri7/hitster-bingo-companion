const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const main = fs.readFileSync(path.join(__dirname, 'android-wrapper/app/src/main/java/com/hitsterbingo/companion/MainActivity.kt'), 'utf8');
const app = fs.readFileSync(path.join(__dirname, 'android-wrapper/app/src/main/assets/companion/app.js'), 'utf8');

assert.match(main, /bingo\.evaluateJavascript\("document\.getElementById\('revealBtn'\)\?\.click\(\)", null\)/);
assert.match(main, /window\.__hbCanStartPlayback \? window\.__hbCanStartPlayback\(\) : true/);
assert.match(main, /window\.__hbCanAdvanceNextTrack \? window\.__hbCanAdvanceNextTrack\(\) : true/);
assert.doesNotMatch(main, /actionButton\("Következő"\) \{ bopster\.evaluateJavascript/);
assert.match(app, /window\.__hbCanStartPlayback=/);
assert.match(app, /window\.__hbCanAdvanceNextTrack=/);
console.log('PASS: Android play, reveal, and next-track controls are gated by Bingo state');
