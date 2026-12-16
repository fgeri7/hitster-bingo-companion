from pathlib import Path
import sys
p=Path(sys.argv[1])/"app.js"
app=p.read_text(encoding="utf-8")
needle='''  if(mpRole==="client"){report("A zene elindult, de a host vezérli a kört.");return false;}
  if(boards.some(b=>b.winner)&&phase==="result")'''
replacement='''  if(mpRole==="client"){report("A zene elindult, de a host vezérli a kört.");return false;}
  if(phase==="ready"&&round>0){
   if(!window.__hbNextTrackAuthorized){show("game");report("A korábbi szám nem indítható újra. A Bopster Következő gombjával válasszatok új számot.");return false;}
   window.__hbNextTrackAuthorized=false;
  }
  if(boards.some(b=>b.winner)&&phase==="result")'''
if replacement not in app:
    if needle not in app: raise SystemExit("Cannot locate native playback callback")
    app=app.replace(needle,replacement,1)
if 'if(phase==="ready"&&round>0){' not in app or '!window.__hbNextTrackAuthorized' not in app:
    raise SystemExit("Native playback callback authorization validation failed")
p.write_text(app,encoding="utf-8")
print("Native playback callback now requires one-shot next-track authorization after round one.")
