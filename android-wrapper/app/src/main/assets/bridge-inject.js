(() => {
  "use strict";
  if (window.__hbBopsterBridge) return;
  window.__hbBopsterBridge = true;

  // The actual music player is commonly a cross-origin YouTube iframe.
  // Android injects this script at document start into both Bopster and YouTube
  // frames, so the iframe can report its real HTMLMediaElement playback state
  // through the JavaScript interface (which Android exposes to every frame).
  if (window !== window.top) {
    // Track identity can change while YouTube keeps the same media element
    // continuously playing. A one-shot WeakSet misses that next-track transition.
    const lastMediaState = new WeakMap();
    const reportPlaying = event => {
      const media = event.target;
      if (!media || !["AUDIO", "VIDEO"].includes(media.tagName)) return;
      const src = media.currentSrc || media.src || "";
      const currentTime = Number(media.currentTime) || 0;
      const previous = lastMediaState.get(media);
      lastMediaState.set(media, {src, currentTime, playing:!media.paused});
      if (media.paused || media.readyState < 2) return;
      const firstPlayback = !previous;
      const resumed = !!previous && !previous.playing;
      const sourceChanged = !!previous && !!src && !!previous.src && src !== previous.src;
      const timeReset = !!previous && previous.currentTime - currentTime > 2;
      // Do not mistake the old track continuing to play for a new song.
      if (sourceChanged || timeReset) {
        window.AndroidBingoBridge?.onNextTrackConfirmed?.();
      } else if (firstPlayback || resumed) {
        window.AndroidBingoBridge?.onPlaybackStarted?.();
      }
    };
    const reportPaused = event => {
      const media = event.target;
      if (media && ["AUDIO", "VIDEO"].includes(media.tagName)) {
        const previous = lastMediaState.get(media);
        lastMediaState.set(media, {
          src: media.currentSrc || media.src || "",
          currentTime: Number(media.currentTime) || 0,
          playing: false
        });
      }
    };
    document.addEventListener("playing", reportPlaying, true);
    document.addEventListener("timeupdate", reportPlaying, true);
    document.addEventListener("pause", reportPaused, true);
    return;
  }

  // Keep the YouTube song identity current before a Next press.
  window.__hbLastYoutubeVideoId = window.__hbLastYoutubeVideoId || "";
  window.__hbLastYoutubePlayerState = Number.isInteger(window.__hbLastYoutubePlayerState)
    ? window.__hbLastYoutubePlayerState : null;
  const trackIdentityListener = event => {
    if (!/youtube(-nocookie)?\.com|youtu\.be/i.test(String(event.origin || ""))) return;
    let data = event.data;
    if (typeof data === "string") { try { data = JSON.parse(data); } catch (_) { return; } }
    if (!data || data.event !== "infoDelivery" || !data.info) return;
    const videoId = data.info.videoData?.video_id || data.info.videoData?.videoId || "";
    if (videoId) window.__hbLastYoutubeVideoId = videoId;
    const playerState = Number(data.info.playerState);
    if (Number.isInteger(playerState)) window.__hbLastYoutubePlayerState = playerState;
  };
  window.addEventListener("message", trackIdentityListener, false);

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
    const clickable = clickableNodes().find(el => {
      const label = buttonText(el).replace(/\s+/g," ").trim();
      return patterns.some(p => p.test(label));
    });
    if (clickable) return clickable;
    // Bopster sometimes renders its player controls as delegated-click divs/spans
    // rather than semantic buttons. Find the smallest visible exact-text node;
    // click bubbles to the framework's delegated handler.
    return [...document.querySelectorAll("body *")].filter(visible)
      .map(el => ({el, label:(el.innerText || el.textContent || "").replace(/\s+/g," ").trim()}))
      .filter(x => x.label && x.label.length <= 48 && patterns.some(p => p.test(x.label)))
      .sort((a,b) => a.label.length-b.label.length || a.el.querySelectorAll("*").length-b.el.querySelectorAll("*").length)[0]?.el || null;
  }
  function mediaElements() {
    return [...document.querySelectorAll("audio,video")].filter(el =>
      el.src || el.currentSrc || el.srcObject || el.querySelector("source")
    );
  }
  let playbackAttempt = 0;
  window.__hbPlayCurrentSong = () => {
    const attempt = ++playbackAttempt;
    let confirmed = false;
    let checks = 0;
    let poll = null;
    const requested = new WeakSet();
    const finish = () => {
      if (confirmed || attempt !== playbackAttempt) return;
      confirmed = true;
      clearInterval(poll);
      document.removeEventListener("playing", onPlaying, true);
      window.removeEventListener("message", onPlayerMessage, false);
      say("A zene elindult.");
      window.AndroidBingoBridge?.onPlaybackStarted?.();
    };
    const onPlaying = event => {
      const el = event.target;
      if (el && (el.tagName === "AUDIO" || el.tagName === "VIDEO") &&
          !el.paused && el.readyState >= 2) finish();
    };
    const onPlayerMessage = event => {
      if (!/youtube(-nocookie)?\.com|youtu\.be/i.test(String(event.origin||""))) return;
      let data=event.data;
      if(typeof data==="string"){try{data=JSON.parse(data)}catch(_){return}}
      if(!data||typeof data!=="object")return;
      if(data.event==="onStateChange"&&Number(data.info)===1)finish();
      else if(data.event==="infoDelivery"&&data.info&&Number(data.info.playerState)===1)finish();
    };
    document.addEventListener("playing", onPlaying, true);
    window.addEventListener("message", onPlayerMessage, false);
    // Register the explicit Play request before checking whether Bopster is
    // already playing. When switching from Timeline to Bingo, the same song
    // intentionally keeps playing; the native side still needs this request
    // token so onPlaybackStarted can start Bingo's 30-second round timer.
    window.AndroidBingoBridge?.onPlaybackRequested?.();
    const alreadyPlaying = mediaElements().find(el => !el.paused && el.readyState >= 2);
    if (alreadyPlaying) {
      finish();
      return true;
    }
    const playButton = findAction([/^play song$/i,/^play$/i,/start playback/i,/start playing/i,/^play now$/i]);
    if (playButton) {
      say("Bopster Play Song vezérlő aktiválása…");
      clickTarget(playButton);
    } else {
      window.AndroidBingoBridge?.onPlaybackFailed?.();
      say("Nem találom a Play Song feliratot a Bopster oldalon; ellenőrizd, hogy a kiválasztott lista lejátszóképernyője van-e megnyitva.");
    }
    poll = setInterval(() => {
      if (confirmed || attempt !== playbackAttempt) { clearInterval(poll); return; }
      checks++;
      const media = mediaElements();
      for (const el of media) {
        if (!el.paused && el.readyState >= 2 && (el.currentTime > 0 || el.readyState >= 3)) {
          finish();
          return;
        }
        if (el.paused && !requested.has(el)) {
          requested.add(el);
          try {
            const promise = el.play();
            if (promise && typeof promise.catch === "function") {
              promise.catch(() => say("A Bopster lejátszását a böngésző nem engedte elindítani; próbáld újra."));
            }
          } catch (_) {}
        }
      }
      if (checks >= 40) {
        clearInterval(poll);
        document.removeEventListener("playing", onPlaying, true);
        window.removeEventListener("message", onPlayerMessage, false);
        if (!confirmed) {
          window.AndroidBingoBridge?.onPlaybackFailed?.();
          say("A Bopster nem adott lejátszás-visszajelzést; ellenőrizd a kiválasztott playlistet és a lejátszó beállításait.");
        }
      }
    }, 250);
    return true;
  };
  let nextAttempt = 0;
  window.__hbNextSong = () => {
    const el = findAction([/\bnext song\b/i,/\bnext track\b/i,/^next$/i,/^next card$/i,/^következő(?: dal)?$/i]);
    if (!el) {
      say("Nem találom a Bopster valódi Következő dal gombját. Nem indítok helyette 15 másodperces előretekerést.");
      window.AndroidBingoBridge?.onPlaybackFailed?.();
      return false;
    }
    const attempt = ++nextAttempt;
    let finished = false;
    let timeout = null;
    const observedVideoId = window.__hbLastYoutubeVideoId || "";
    const observedPlayerState = window.__hbLastYoutubePlayerState;
    // Some Bopster playlists reuse a player/video identity. In that case the
    // YouTube player can signal a genuine track transition as playing ->
    // buffering/paused -> playing without changing video_id.
    let sawPlaybackInterruption = observedPlayerState !== 1;
    const onPlayerMessage = event => {
      if (!/youtube(-nocookie)?\.com|youtu\.be/i.test(String(event.origin || ""))) return;
      let data = event.data;
      if (typeof data === "string") { try { data = JSON.parse(data); } catch (_) { return; } }
      if (!data || data.event !== "infoDelivery" || !data.info) return;
      const videoId = data.info.videoData?.video_id || data.info.videoData?.videoId || "";
      if (videoId) {
        window.__hbLastYoutubeVideoId = videoId;
        if (observedVideoId && videoId !== observedVideoId) { finish(); return; }
      }
      const playerState = Number(data.info.playerState);
      if (Number.isInteger(playerState)) {
        window.__hbLastYoutubePlayerState = playerState;
        if (playerState !== 1) sawPlaybackInterruption = true;
        else if (sawPlaybackInterruption) finish();
      }
    };
    const finish = () => {
      if (finished || attempt !== nextAttempt) return;
      finished = true;
      if (timeout !== null) clearTimeout(timeout);
      window.removeEventListener("message", onPlayerMessage, false);
      say("Az új Bopster-szám lejátszása elindult · indul az új kör időmérője.");
      window.AndroidBingoBridge?.onNextTrackConfirmed?.();
    };
    const fail = () => {
      if (finished || attempt !== nextAttempt) return;
      finished = true;
      if (timeout !== null) clearTimeout(timeout);
      window.removeEventListener("message", onPlayerMessage, false);
      window.AndroidBingoBridge?.onPlaybackFailed?.();
      say("A Bopster következő száma nem adott új lejátszási visszajelzést. Ellenőrizd a lejátszót, majd próbáld újra a Következő gombbal.");
    };
    // Do not accept a generic YouTube "still playing" message here: the
    // previous track may already be in state=1. The iframe detector confirms
    // a real resume, source change, or currentTime reset on the media element.
    window.AndroidBingoBridge?.onNextTrackRequested?.();
    window.addEventListener("message", onPlayerMessage, false);
    say(observedVideoId
      ? "Bopster: következő szám indítása, új dalazonosítóra várakozás…"
      : "Bopster: következő szám indítása, lejátszásváltás ellenőrzése…");
    timeout = setTimeout(fail, 20000);
    clickTarget(el);
    return true;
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
        // An explicit reveal is a fresh transfer request even if the same song
        // was already recognized earlier (e.g. the starting-card workflow).
        window.__hbLastSongKey = key;
        window.AndroidBingoBridge?.onTrackFound?.(JSON.stringify(song));
        say("Daladat átadva: " + song.artist + " – " + song.title + " (" + song.year + ")");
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