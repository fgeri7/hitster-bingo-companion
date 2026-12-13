from pathlib import Path
import sys
root=Path(sys.argv[1]); ap=root/"app.js"; hp=root/"index.html"
a=ap.read_text(encoding="utf-8"); h=hp.read_text(encoding="utf-8")
old='function loadBopsterPlaylist(){try{const d=JSON.parse(localStorage.getItem(BOPSTER_PLAYLIST_KEY)||"[]");bopsterPlaylist=Array.isArray(d)?d:[]}catch(e){bopsterPlaylist=[]}updateBopsterStatus()}'
if "function postBopsterPlaylist" not in a:
    if old not in a: raise SystemExit("PWA playlist hook changed")
    a=a.replace(old,'function postBopsterPlaylist(){if(window.parent!==window)window.parent.postMessage({type:"HB_PLAYLIST_UPDATE",songs:bopsterPlaylist},"https://appassets.androidplatform.net")}\n'+old.replace("updateBopsterStatus()}","updateBopsterStatus();postBopsterPlaylist()}"))
if "HB_BOPSTER_TRACK" not in a:
    anchor='function applyBopsterSong(song,source="QR"){'
    if anchor not in a: raise SystemExit("PWA song hook changed")
    handler='window.addEventListener("message",event=>{if(event.source!==window.parent||event.origin!=="https://bopster.app")return;const msg=event.data;if(!msg||msg.type!=="HB_BOPSTER_TRACK")return;const song=msg.song||{};if(!song.artist||!song.title||!Number.isInteger(Number(song.year)))return;applyBopsterSong({...song,year:Number(song.year)},"Bopster Live · beépített kapcsolat")});\n'
    a=a.replace(anchor,handler+anchor)
a=a.replace('bopsterPlaylist=songs;localStorage.setItem(BOPSTER_PLAYLIST_KEY,JSON.stringify(songs));renderBopsterOptions();updateBopsterStatus();alert','bopsterPlaylist=songs;localStorage.setItem(BOPSTER_PLAYLIST_KEY,JSON.stringify(songs));renderBopsterOptions();updateBopsterStatus();postBopsterPlaylist();alert')
css='\nhtml.hb-embedded,html.hb-embedded body{height:100%;min-height:100%;overflow:auto}html.hb-embedded body{padding-bottom:0;background:#101018}html.hb-embedded header,html.hb-embedded footer{display:none!important}html.hb-embedded main{padding:8px;margin:0;max-width:none}html.hb-embedded .screen{gap:8px}html.hb-embedded .panel{padding:12px;border-radius:14px}html.hb-embedded .hero{display:none}html.hb-embedded .panel h1{font-size:20px}html.hb-embedded .panel h2{font-size:17px}html.hb-embedded .panel h3{font-size:14px}html.hb-embedded .category-title{font-size:20px}html.hb-embedded .boards{gap:5px}html.hb-embedded .tile{font-size:18px}html.hb-embedded button{padding:9px 11px}html.hb-embedded .muted.small{font-size:11px}\n'
if "html.hb-embedded" not in h: h=h.replace("</style>",css+"</style>")
if 'new URLSearchParams(location.search).has("embed")' not in h: h=h.replace("<body>",'<body><script>if(new URLSearchParams(location.search).has("embed"))document.documentElement.classList.add("hb-embedded");</script>')
ap.write_text(a,encoding="utf-8");hp.write_text(h,encoding="utf-8")
