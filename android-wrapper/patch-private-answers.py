from pathlib import Path
import sys

app_path = Path(sys.argv[1]) / "app.js"
app = app_path.read_text(encoding="utf-8")

old_snapshot = 'function roomSnapshot(){return {app:"hitster-bingo",hostUid:mpUid,players,answers,boards,mode,round,currentCatId:currentCat&&currentCat.id,duration,timeLeft,phase,started,pendingResults,preRoundBoards,roundCard,roundBonus,resultFinalized,timerEndAt:mpTimerEndAt,updatedAt:Date.now()}}'
new_snapshot = 'function roomSnapshot(){return {app:"hitster-bingo",hostUid:mpUid,players,boards,mode,round,currentCatId:currentCat&&currentCat.id,duration,timeLeft,phase,started,pendingResults,preRoundBoards,roundCard,roundBonus,resultFinalized,timerEndAt:mpTimerEndAt,updatedAt:Date.now()}}'
if new_snapshot not in app:
    if old_snapshot not in app:
        raise SystemExit("Cannot safely locate multiplayer room snapshot")
    app = app.replace(old_snapshot, new_snapshot, 1)

new_subscribe = 'mpApplying=true;const previousPlayers=players,previousAnswers=answers,previousAnswerById=new Map(previousPlayers.map((p,i)=>[p.id,previousAnswers[i]||""]));players=d.players||[];answers=players.map(p=>(mpRole==="host"||p.id===mpPlayerId)?(previousAnswerById.get(p.id)||""):"");boards=d.boards||[];'
if new_subscribe not in app:
    compact = 'mpApplying=true;players=d.players||[];answers=Array.isArray(d.answers)?d.answers:players.map(()=> "");boards=d.boards||[];'
    compact2 = 'mpApplying=true;players=d.players||[];answers=Array.isArray(d.answers)?d.answers:players.map(()=>"");boards=d.boards||[];'
    if compact in app:
        app = app.replace(compact, new_subscribe, 1)
    elif compact2 in app:
        app = app.replace(compact2, new_subscribe, 1)
    else:
        raise SystemExit("Cannot safely locate multiplayer room subscription")

old_restore = 'const localSave=readSave();if(localSave&&localSave.mpCode===saved.code&&Array.isArray(localSave.answers))answers=localSave.answers;mpRole=saved.role;'
new_restore = 'const localSave=readSave();if(localSave&&localSave.mpCode===saved.code){if(Array.isArray(localSave.players))players=localSave.players;if(Array.isArray(localSave.answers))answers=localSave.answers}mpRole=saved.role;'
if new_restore not in app:
    if old_restore not in app:
        raise SystemExit("Cannot safely locate multiplayer session restore")
    app = app.replace(old_restore, new_restore, 1)

if 'players=data.players||[];answers=players.map' not in app:
    old_join = 'mpRole="client";mpCode=code;mpRoomRef=ref;mpPlayerId="p_"+Math.random().toString(36).slice(2,10);'
    new_join = 'mpRole="client";mpCode=code;mpRoomRef=ref;players=data.players||[];answers=players.map(() => "");mpPlayerId="p_"+Math.random().toString(36).slice(2,10);'
    if old_join not in app:
        raise SystemExit("Cannot safely locate multiplayer join initialization")
    app = app.replace(old_join, new_join, 1)

if 'function roomSnapshot(){return {app:"hitster-bingo",hostUid:mpUid,players,answers,' in app:
    raise SystemExit("Security regression: answers remain in the public room snapshot")
if 'previousAnswerById=new Map' not in app or 'if(Array.isArray(localSave.players))players=localSave.players' not in app:
    raise SystemExit("Private answer restoration validation failed")

app_path.write_text(app, encoding="utf-8")
print("Private multiplayer answers are kept out of the shared room document.")
