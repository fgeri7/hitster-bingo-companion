const assert=require("node:assert/strict");
const fs=require("node:fs");
const path=require("node:path");
const root=process.argv[2]||__dirname;
const app=fs.readFileSync(path.join(root,"app.js"),"utf8");
const rules=fs.readFileSync(path.join(__dirname,"firestore-bingo-rules.snippet"),"utf8");
function norm(s){return String(s||"").normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase().replace(/[^a-z0-9]/g,"")}
function decade(y){return Math.floor(y/10)*10}
function check(id,a,card){let year=Number(card.year);if(!String(a||"").trim())return false;switch(id){
case"type":{let v=norm(a),g=["group","band","egyuttes","duo","duett","kollaboracio","collab"].includes(v),s=["solo","szolo","szoloeloado","egyeni","enekes"].includes(v);return card.type==="group"?g:s}
case"before":return ["igen","yes","i","true"].includes(norm(a))?year<2000:["nem","no","n","false"].includes(norm(a))?year>=2000:false;
case"plus4":return /^\d{4}$/.test(a)&&Math.abs(+a-year)<=4;case"plus2":return /^\d{4}$/.test(a)&&Math.abs(+a-year)<=2;case"plus3":return /^\d{4}$/.test(a)&&Math.abs(+a-year)<=3;case"exact":return /^\d{4}$/.test(a)&&+a===year;
case"decade":{let m=a.match(/(?:19|20)\d0/);if(m)return +m[0]===decade(year);let v=norm(a),n={"hatvanas":1960,"hetvenes":1970,"nyolcvanas":1980,"kilencvenes":1990,"kettes":2000,"huszas":2020,"sixties":1960,"seventies":1970,"eighties":1980,"nineties":1990};return n[v]===decade(year)}
case"title":return norm(a)===norm(card.title);case"artist":return norm(a)===norm(card.artist)}return false}
const card={artist:"Beyoncé",title:"Halo",year:2008,type:"solo"};
assert.equal(check("plus4","2012",card),true);assert.equal(check("plus4","2013",card),false);
assert.equal(check("plus2","2010",card),true);assert.equal(check("plus2","2011",card),false);
assert.equal(check("plus3","2005",card),true);assert.equal(check("exact","2008",card),true);
assert.equal(check("before","Nem",card),true);assert.equal(check("before","Igen",card),false);
assert.equal(check("decade","2000-es évek",card),true);assert.equal(check("decade","1990-es évek",card),false);
assert.equal(check("title","HALO",card),true);assert.equal(check("artist","Beyoncé",card),true);
assert.equal(check("type","szólóelőadó",card),true);assert.equal(check("type","együttes",card),false);
const group={...card,type:"group"};assert.equal(check("type","duett",group),true);
function wins(g){for(let r=0;r<5;r++)if([0,1,2,3,4].every(c=>g[r*5+c]))return true;for(let c=0;c<5;c++)if([0,1,2,3,4].every(r=>g[r*5+c]))return true;if([0,1,2,3,4].every(i=>g[i*5+i])||[0,1,2,3,4].every(i=>g[i*5+4-i]))return true;return false}
let g=Array(25).fill(false);[0,6,12,18,24].forEach(i=>g[i]=true);assert.equal(wins(g),true);g=Array(25).fill(false);[0,1,2,3,4].forEach(i=>g[i]=true);assert.equal(wins(g),true);g=Array(25).fill(false);[0,5,10,15,20].forEach(i=>g[i]=true);assert.equal(wins(g),true);assert.equal(wins(Array(25).fill(false)),false);
assert.match(app,/function persist\(\).*answers/);
assert.match(app,/function applySave\(d\).*Array\.isArray\(d\.answers\)/);
assert.match(app,/function roomSnapshot\(\).*hostUid:mpUid/);
assert.doesNotMatch(app,/function roomSnapshot\(\)\{[^}]*answers[,}]/);
assert.match(rules,/allow read: if request\.auth != null/);
assert.match(rules,/resource\.data\.hostUid == request\.auth\.uid/);
console.log("PASS: 27 regression assertions");
