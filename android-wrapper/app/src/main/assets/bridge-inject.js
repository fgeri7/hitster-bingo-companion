(() => {
  "use strict";
  if (window.__hbBopsterBridge) return;
  window.__hbBopsterBridge = true;
  const say = message => window.AndroidBingoBridge?.onBridgeStatus?.(String(message));
  const visible = el => {
    const r = el.getBoundingClientRect(), st = getComputedStyle(el);
    return r.width > 0 && r.height > 0 && st.display !== "none" && st.visibility !== "hidden";
  };
  const buttonText = el => [
    el.innerText, el.getAttribute("aria-label"), el.getAttribute("title"),
    el.getAttribute("data-testid")
  ].filter(Boolean).join(" ").trim().toLowerCase();
  function findButton(patterns) {
    return [...document.querySelectorAll("button,[role=button],a")]
      .filter(visible)
      .find(el => patterns.some(p => buttonText(el).includes(p)));
  }
  window.__hbPlayCurrentSong = () => {
    // Prefer the actual media element. Never click generic "play" labels:
    // Bopster also has stream/cast controls whose labels can contain that word.
    const media = [...document.querySelectorAll("audio,video")].filter(el => el.src || el.currentSrc);
    if (media.length) {
      const active = media.find(el => el.paused) || media[0];
      try {
        const result = active.play();
        if (result && typeof result.catch === "function") result.catch(() => say("A Bopster lejátszását a saját lejátszófelületén indítsd el."));
        say("Lejátszás indítási kérés elküldve a Bopster médialejátszójának.");
        return true;
      } catch (_) {}
    }
    const el = [...document.querySelectorAll("button,[role=button]")].filter(visible).find(node => {
      const label = buttonText(node).replace(/\\s+/g, " ").trim();
      return /^(play|play song|start playback|start playing)(\\s|$)/i.test(label);
    });
    if (!el) { say("A Bopster saját lejátszás gombja nem érhető el innen. Nyisd meg a Zenét, és indítsd el ott."); return false; }
    el.click(); say("Bopster: lejátszás indítva."); return true;
  };
  window.__hbNextSong = () => {
    const el = [...document.querySelectorAll("button,[role=button]")].filter(visible).find(node => {
      const label = buttonText(node).replace(/\\s+/g, " ").trim();
      return /^(next song|next track|skip forward|következő)(\\s|$)/i.test(label);
    });
    if (!el) { say("A Bopster következő dal vezérlője nem érhető el."); return false; }
    el.click(); say("Bopster: következő dal betöltése."); return true;
  };

  function readMetadata() {
    const all = [...document.querySelectorAll("body *")].filter(visible);
    const candidates = all.map(el => ({el, text:(el.innerText || el.textContent || "").trim()}))
      .filter(x => x.text.length >= 5 && x.text.length <= 260 && /(?:19|20)\d{2}/.test(x.text))
      .sort((a,b) => a.text.length - b.text.length);
    let text = candidates.find(x => x.text.split(/\n+/).filter(Boolean).length >= 2)?.text || "";
    const attrs = {};
    for (const el of all) {
      for (const key of ["data-title","data-artist","data-year","aria-label","title"]) {
        const value = el.getAttribute(key);
        if (value) attrs[key] = value;
      }
    }
    const pick = (...keys) => {
      for (const key of keys) {
        const value = attrs[key];
        if (value && value.length < 140) return value.trim();
      }
      return "";
    };
    let title = pick("data-title"), artist = pick("data-artist");
    let year = Number(pick("data-year").match(/(?:19|20)\d{2}/)?.[0] || 0);
    if (!text) {
      const body = (document.body?.innerText || "").trim();
      const lines = body.split(/\n+/).map(x=>x.trim()).filter(Boolean);
      const idx = lines.findIndex(x => /(?:19|20)\d{2}/.test(x));
      if (idx >= 0) text = lines.slice(Math.max(0,idx-3),idx+2).join("\n");
    }
    if (text) {
      const lines = text.split(/\n+/).map(x=>x.trim()).filter(x =>
        x && !/^(play|reveal|next|previous|pause|scan|history|scoreboard|settings|song|artist|year)$/i.test(x)
      );
      const yearLine = lines.find(x => /(?:19|20)\d{2}/.test(x)) || "";
      if (!year) year = Number(yearLine.match(/(?:19|20)\d{2}/)?.[0] || 0);
      const clean = lines.filter(x => !/(?:19|20)\d{2}/.test(x) && x.length < 100);
      if (!title && clean.length >= 2) { title = clean[0]; artist = artist || clean[1]; }
      else if (!title && clean.length === 1) title = clean[0];
    }
    if (!title || !artist || !Number.isInteger(year) || year < 1900 || year > 2099) return null;
    return {title, artist, year, source:"bopster-live"};
  }

  let revealSnapshot = "";
  function captureReveal() {
    revealSnapshot = document.body?.innerText || "";
    [450, 900, 1600, 2400].forEach(delay => setTimeout(() => {
      const song = readMetadata();
      if (song) {
        const key = song.artist + "|" + song.title + "|" + song.year;
        if (key !== window.__hbLastSongKey) {
          window.__hbLastSongKey = key;
          window.AndroidBingoBridge?.onTrackFound?.(JSON.stringify(song));
          say("Daladat átvéve: " + song.artist + " – " + song.title + " (" + song.year + ")");
        }
      } else if (delay === 2400) {
        say("A Bopster felfedte a dalt, de a cím/előadó/év kiolvasása még nem sikerült.");
      }
    }, delay));
  }
  window.__hbRevealCurrentSong = () => {
    const el = findButton(["reveal song", "reveal"]);
    if (!el) { say("Előbb tölts be egy dalt a Bopsterben."); return false; }
    captureReveal();
    el.click();
    say("Bopster: dal felfedése és adatátvétel…");
    return true;
  };
  document.addEventListener("click", event => {
    const el = event.target?.closest?.("button,[role=button]");
    if (el && /reveal\s*song|reveal/i.test(buttonText(el))) captureReveal();
  }, true);
  say("Bopster-integráció aktív · válassz playlistet, QR-kód nem szükséges.");
})();