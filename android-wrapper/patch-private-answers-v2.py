from pathlib import Path
import sys

app_path = Path(sys.argv[1]) / "app.js"
app = app_path.read_text(encoding="utf-8")

# Room documents are readable by every authenticated participant. Keep answer
# text and per-player Firebase auth UIDs out of that shared document.
new_snapshot = 'function roomSnapshot(){return {app:"hitster-bingo",hostUid:mpUid,players:players.map(({authUid,...p})=>p),boards,mode,round,currentCatId:currentCat&&currentCat.id,duration,timeLeft,phase,started,pendingResults:pendingResults.map(({answer,...r})=>r),preRoundBoards,roundCard,roundBonus,resultFinalized,timerEndAt:mpTimerEndAt,updatedAt:Date.now()}}'
if new_snapshot not in app:
    old_snapshots = [
        'function roomSnapshot(){return {app:"hitster-bingo",hostUid:mpUid,players,boards,mode,round,currentCatId:currentCat&&currentCat.id,duration,timeLeft,phase,started,pendingResults,preRoundBoards,roundCard,roundBonus,resultFinalized,timerEndAt:mpTimerEndAt,updatedAt:Date.now()}}',
        'function roomSnapshot(){return {app:"hitster-bingo",hostUid:mpUid,players,answers,boards,mode,round,currentCatId:currentCat&&currentCat.id,duration,timeLeft,phase,started,pendingResults,preRoundBoards,roundCard,roundBonus,resultFinalized,timerEndAt:mpTimerEndAt,updatedAt:Date.now()}}'
    ]
    found = False
    for old in old_snapshots:
        if old in app:
            app = app.replace(old, new_snapshot, 1)
            found = True
            break
    if not found:
        raise SystemExit("Cannot safely locate multiplayer room snapshot")

# Preserve private host answers and each client's own answer while applying a
# sanitized shared snapshot. Keep host-only auth UIDs in the host's local state.
new_subscribe = 'mpApplying=true;const previousPlayers=players,previousAnswers=answers,previousPendingResults=pendingResults,previousById=new Map(previousPlayers.map((p,i)=>[p.id,{authUid:p.authUid,answer:previousAnswers[i]||"",result:(previousPendingResults.find(r=>r.index===i)||{}).answer||""}]));players=(d.players||[]).map(p=>{const prev=previousById.get(p.id)||{};return mpRole==="host"?{...p,authUid:prev.authUid}:p});answers=players.map(p=>{const prev=previousById.get(p.id)||{};return (mpRole==="host"||p.id===mpPlayerId)?(prev.answer||""):""});boards=d.boards||[];'
if new_subscribe not in app:
    old_subscribes = [
        'mpApplying=true;const previousPlayers=players,previousAnswers=answers,previousAnswerById=new Map(previousPlayers.map((p,i)=>[p.id,previousAnswers[i]||""]));players=d.players||[];answers=players.map(p=>(mpRole==="host"||p.id===mpPlayerId)?(previousAnswerById.get(p.id)||""):"");boards=d.boards||[];',
        'mpApplying=true;players=d.players||[];answers=Array.isArray(d.answers)?d.answers:players.map(()=> "");boards=d.boards||[];',
        'mpApplying=true;players=d.players||[];answers=Array.isArray(d.answers)?d.answers:players.map(()=>"");boards=d.boards||[];'
    ]
    found = False
    for old in old_subscribes:
        if old in app:
            app = app.replace(old, new_subscribe, 1)
            found = True
            break
    if not found:
        raise SystemExit("Cannot safely locate multiplayer room subscription")

# Restore result metadata from Firestore but reattach answer text only from the
# private local state (all answers for host, own answer for each client).
old_pending = 'pendingResults=d.pendingResults||[];'
new_pending = 'pendingResults=(d.pendingResults||[]).map(r=>{const p=players[r.index],prev=previousById.get(p&&p.id)||{};return {...r,answer:mpRole==="host"?(prev.result||""):(p&&p.id===mpPlayerId?(answers[r.index]||""):"")}});'
if new_pending not in app:
    if old_pending not in app:
        raise SystemExit("Cannot safely locate pending result synchronization")
    app = app.replace(old_pending, new_pending, 1)

# The host needs its local full result list after reconnecting; clients only
# restore their own locally stored answer and rebuild their own result text.
new_restore = 'const localSave=readSave();if(localSave&&localSave.mpCode===saved.code){if(Array.isArray(localSave.players))players=localSave.players;if(Array.isArray(localSave.answers))answers=localSave.answers;if(Array.isArray(localSave.pendingResults))pendingResults=localSave.pendingResults}mpRole=saved.role;'
if new_restore not in app:
    old_restores = [
        'const localSave=readSave();if(localSave&&localSave.mpCode===saved.code){if(Array.isArray(localSave.players))players=localSave.players;if(Array.isArray(localSave.answers))answers=localSave.answers}mpRole=saved.role;',
        'const localSave=readSave();if(localSave&&localSave.mpCode===saved.code&&Array.isArray(localSave.answers))answers=localSave.answers;mpRole=saved.role;'
    ]
    found = False
    for old in old_restores:
        if old in app:
            app = app.replace(old, new_restore, 1)
            found = True
            break
    if not found:
        raise SystemExit("Cannot safely locate multiplayer session restore")

# New joiners begin with only the room's public player list and blank answers.
if 'players=data.players||[];answers=players.map' not in app:
    old_join = 'mpRole="client";mpCode=code;mpRoomRef=ref;mpPlayerId="p_"+Math.random().toString(36).slice(2,10);'
    new_join = 'mpRole="client";mpCode=code;mpRoomRef=ref;players=data.players||[];answers=players.map(()=> "");mpPlayerId="p_"+Math.random().toString(36).slice(2,10);'
    if old_join not in app:
        raise SystemExit("Cannot safely locate multiplayer join initialization")
    app = app.replace(old_join, new_join, 1)

if 'function roomSnapshot(){return {app:"hitster-bingo",hostUid:mpUid,players:players.map(({authUid,...p})=>p),' not in app:
    raise SystemExit("Sanitized player list validation failed")
if 'pendingResults:pendingResults.map(({answer,...r})=>r)' not in app:
    raise SystemExit("Private result answer validation failed")
if 'previousById=new Map' not in app or 'pendingResults=(d.pendingResults||[]).map(r=>' not in app or 'if(Array.isArray(localSave.pendingResults))pendingResults=localSave.pendingResults' not in app:
    raise SystemExit("Private multiplayer state restoration validation failed")
if 'function roomSnapshot(){return {app:"hitster-bingo",hostUid:mpUid,players,answers,' in app:
    raise SystemExit("Security regression: answers remain in the public room snapshot")

app_path.write_text(app, encoding="utf-8")
print("Multiplayer room snapshots now omit answer text and player auth UIDs.")
