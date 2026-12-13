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
  function clickTarget(el) {
    const target = el.closest("button,[role=button],a,[tabindex]") || el;
    target.scrollIntoView?.({block:"center",inline:"center"});
    // A single DOM click avoids duplicate pointer-up/click activation in React controls.
    target.click();
    return target;
  }
  function clickableNodes() {
    return [...document.querySelectorAll("button,[role=button],a,[tabindex],[onclick]")].filter(visible);
  }
  function findAction(patterns) {
    return clickableNodes().find(el => {
      const label = buttonText(el).replace(/\s+/g," ").trim();
      return patterns.some(p => p.test(label));
    });
  }
  function playMediaIfPaused() {
    const media = [...document.querySelectorAll("audio,video")].filter(el => el.src || el.currentSrc);
    if (media.some(el => !el.paused)) return true;
    const active = media.find(el => el.paused);
    if (!active) return false;
    try {
      const result = active.play();
      if (result && typeof result.catch === "function") result.catch(() => say("A Bopster lejátszását a saját felületén kell elindítani."));
      return true;
    } catch (_) { return false; }
  }
  window.__hbPlayCurrentSong = () => {
    const media = [...document.querySelectorAll("audio,video")].filter(el => el.src || el.currentSrc);
    if (media.some(el => !el.paused)) {
      say("A dal már lejátszás alatt van.");
      return true;
    }
    const el = findAction([/\bplay song\b/i,/^play$/i,/start playback/i,/start playing/i]);
    if (el) {
      clickTarget(el);
      say("Lejátszás indítása…");
      // Some Bopster cards attach the audio source after the button action.
      setTimeout(() => {
        if (playMediaIfPaused()) say("Lejátszási kérés elküldve.");
      }, 450);
      return true;
    }
    if (playMediaIfPaused()) {
      say("Lejátszási kérés elküldve.");
      return true;
    }
    say("Nem találom a Bopster Play Song gombját. Ellenőrizd, hogy már betöltöttél-e egy dalt.");
    return false;
  };
  window.__hbNextSong = () => {
    const el = findAction([/\bnext song\b/i,/\bnext track\b/i,/^next$/i,/^next card$/i,/^következő(?: dal)?$/i]);
    if (el) {
      clickTarget(el);
      say("Bopster: következő dal vezérlő aktiválva.");
      return true;
    }
    say("Nem találom a Bopster valódi Következő dal gombját. Nem indítok helyette 15 másodperces előretekerést.");
    return false;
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
    const el = findAction([/reveal card/i,/reveal song/i,/^reveal$/i,/show answer/i,/show song/i,/show card/i,/felfed/i]);
    if (!el) { say("Nem találom a Bopster felfedés gombját. Nyisd meg a kiválasztott playlistet, és próbáld újra."); return false; }
    clickTarget(el);
    say("Bopster: dal felfedve, adatok keresése…");
    captureReveal();
    return true;
  };
  // Only the host's explicit in-app action may reveal and transfer a card.
  // Bopster's own automatic reveal/clicks must never submit the answer key early.
  say("Bopster-integráció aktív · kártyaadat átvétele csak host jóváhagyásra.");
})();