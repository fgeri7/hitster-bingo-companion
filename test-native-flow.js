const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const source = fs.readFileSync(path.join(__dirname, 'android-wrapper/app/src/main/java/com/hitsterbingo/companion/MainActivity.kt'), 'utf8');
assert.match(source, /bingo\.evaluateJavascript\("document\.getElementById\('revealBtn'\)\?\.click\(\)", null\)/);
assert.doesNotMatch(source, /actionButton\("Kör lezárása \+ felfedés"\) \{ bopster\.evaluateJavascript/);
console.log('PASS: Android reveal toolbar uses the Bingo end-of-round action');
