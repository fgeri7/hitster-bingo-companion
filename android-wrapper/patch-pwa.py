from pathlib import Path
import sys
root=Path(sys.argv[1]); h=root/"index.html"
s=h.read_text(encoding="utf-8")
if "bopster-integration.css" not in s:
    s=s.replace("</head>",'<link rel="stylesheet" href="./bopster-integration.css">\n</head>')
if "bopster-integration.js" not in s:
    s=s.replace("</body>",'<script src="./bopster-integration.js"></script>\n</body>')
if 'new URLSearchParams(location.search).has("embed")' not in s:
    s=s.replace("<body>",'<body><script>if(new URLSearchParams(location.search).has("embed"))document.documentElement.classList.add("hb-embedded");</script>')
s=s.replace("</style>",'html.hb-embedded,html.hb-embedded body{height:100%;min-height:100%;overflow:auto}html.hb-embedded header,html.hb-embedded footer{display:none!important}html.hb-embedded main{padding:8px;margin:0;max-width:none}html.hb-embedded .hero{display:none}html.hb-embedded .panel{padding:12px;border-radius:14px}</style>')
h.write_text(s,encoding="utf-8")

# Use a shuffled five-category deck so every category appears once per cycle.
app = root / "app.js"
if app.exists():
    a = app.read_text(encoding="utf-8")
    replacements = [
        ('let mode="A",players=[],boards=[],round=0,currentCat=null,timerId=null,timeLeft=25,duration=25,answers=[],phase="idle",lastResults=[],started=false;',
         'let mode="A",players=[],boards=[],round=0,currentCat=null,timerId=null,timeLeft=25,duration=25,answers=[],phase="idle",lastResults=[],started=false,categoryDeck=[],categoryDeckMode="";'),
        ('function roomSnapshot(){return {app:"hitster-bingo",hostUid:mpUid,players,boards,mode,round,currentCatId:currentCat&&currentCat.id,',
         'function roomSnapshot(){return {app:"hitster-bingo",hostUid:mpUid,players,boards,mode,categoryDeck,categoryDeckMode,round,currentCatId:currentCat&&currentCat.id,'),
        ('mode=d.mode==="B"?"B":"A";round=Number(d.round)||0;currentCat=',
         'mode=d.mode==="B"?"B":"A";categoryDeck=Array.isArray(d.categoryDeck)?d.categoryDeck:[];categoryDeckMode=d.categoryDeckMode||mode;round=Number(d.round)||0;currentCat='),
        ('const data={version:2,mpCode,mpRole,answers,mode,players,boards,round,currentCat:',
         'const data={version:2,mpCode,mpRole,answers,mode,players,boards,categoryDeck,categoryDeckMode,round,currentCat:'),
        ('function applySave(d){mode=d.mode==="B"?"B":"A";players=d.players;',
         'function applySave(d){mode=d.mode==="B"?"B":"A";categoryDeck=Array.isArray(d.categoryDeck)?d.categoryDeck:[];categoryDeckMode=d.categoryDeckMode||mode;players=d.players;'),
        ('currentCat=CAT[mode][Math.floor(Math.random()*5)];phase="ready";',
         'if(categoryDeckMode!==mode||!Array.isArray(categoryDeck)||categoryDeck.length===0){categoryDeck=shuffle(CAT[mode].map(c=>c.id));categoryDeckMode=mode;if(categoryDeck.length>1&&currentCat&&categoryDeck[categoryDeck.length-1]===currentCat.id){const j=Math.floor(Math.random()*(categoryDeck.length-1));[categoryDeck[j],categoryDeck[categoryDeck.length-1]]=[categoryDeck[categoryDeck.length-1],categoryDeck[j]];}}currentCat=CAT[mode].find(c=>c.id===categoryDeck.pop())||CAT[mode][0];phase="ready";'),
        ('mode=mode;duration=+$("duration").value;round=0;newBoards();',
         'mode=mode;categoryDeck=[];categoryDeckMode=mode;duration=+$("duration").value;round=0;newBoards();'),
        ('mode=$("modeB").classList.contains("selected")?"B":"A";duration=+$("duration").value;round=0;',
         'mode=$("modeB").classList.contains("selected")?"B":"A";categoryDeck=[];categoryDeckMode=mode;duration=+$("duration").value;round=0;'),
        ('started=false;boards=[];answers=players.map(()=>"");round=0;phase="idle";currentCat=null;',
         'started=false;boards=[];answers=players.map(()=>"");categoryDeck=[];categoryDeckMode=mode;round=0;phase="idle";currentCat=null;')
    ]
    for old, new in replacements:
        if new not in a:
            if old not in a:
                raise SystemExit("Cannot apply category deck patch; missing: " + old[:100])
            a = a.replace(old, new, 1)
    if 'categoryDeck.pop()' not in a or 'categoryDeck,categoryDeckMode' not in a:
        raise SystemExit("Category deck patch validation failed.")
    app.write_text(a, encoding="utf-8")

