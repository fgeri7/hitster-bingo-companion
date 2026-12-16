from pathlib import Path
import sys

site = Path(sys.argv[1])
index = site / "index.html"
tracker = site / "tracker" / "index.html"
if not index.is_file() or not tracker.is_file():
    raise SystemExit("Unified mode pages are missing")

html = index.read_text(encoding="utf-8")
if "unified-hitster-mode-selector" not in html:
    injection = r"""
<style>
#unified-hitster-mode-selector{position:fixed;inset:0;z-index:100000;background:rgba(10,10,20,.96);display:flex;align-items:center;justify-content:center;padding:24px;box-sizing:border-box;font-family:system-ui,sans-serif;color:#fff}
#unified-hitster-mode-selector .panel{width:min(560px,100%);text-align:center}
#unified-hitster-mode-selector h1{font-size:clamp(25px,6vw,36px);margin:0 0 8px}
#unified-hitster-mode-selector p{color:#c6c6d4;margin:0 0 24px}
#unified-hitster-mode-selector .choices{display:grid;grid-template-columns:1fr 1fr;gap:14px}
#unified-hitster-mode-selector button{min-height:150px;border:1px solid #ffffff30;border-radius:20px;background:#24243a;color:white;padding:18px;font-size:20px;font-weight:800}
#unified-hitster-mode-selector button span{display:block;font-size:13px;font-weight:500;color:#c6c6d4;margin-top:9px}
#unified-hitster-mode-button{position:fixed;top:max(8px,env(safe-area-inset-top));right:8px;z-index:99998;border:1px solid #ffffff30;border-radius:12px;background:#202033;color:#fff;padding:9px 13px;font-weight:700}
@media(max-width:420px){#unified-hitster-mode-selector .choices{grid-template-columns:1fr}#unified-hitster-mode-selector button{min-height:112px}}
</style>
<button id="unified-hitster-mode-button" type="button">Játékmód</button>
<div id="unified-hitster-mode-selector" role="dialog" aria-modal="true" aria-label="Játékmód választása">
 <div class="panel">
  <h1>HITSTER</h1><p>Válassz játékmódot!</p>
  <div class="choices">
   <button type="button" id="unified-choose-bingo">BINGO<span>Kategóriák, saját bingótáblák és időmérő</span></button>
   <button type="button" id="unified-choose-timeline">IDŐVONAL<span>Dalok elhelyezése időrendben, lopás és győzelmi cél</span></button>
  </div>
 </div>
</div>
<script>
(function(){
 const selector=document.getElementById("unified-hitster-mode-selector");
 const open=()=>{selector.style.display="flex";};
 const close=()=>{selector.style.display="none";};
 document.getElementById("unified-hitster-mode-button").addEventListener("click",open);
 document.getElementById("unified-choose-bingo").addEventListener("click",close);
 document.getElementById("unified-choose-timeline").addEventListener("click",()=>{location.href="./tracker/";});
 if(new URLSearchParams(location.search).get("chooseMode")==="1") open(); else open();
})();
</script>
"""
    html = html.replace("</body>", injection + "\\n</body>")
    index.write_text(html, encoding="utf-8")

tracker_html = tracker.read_text(encoding="utf-8")
if "unified-mode-switch" not in tracker_html:
    raise SystemExit("Timeline navigation adapter is missing")
print("Unified mode selector and Timeline route validated")
