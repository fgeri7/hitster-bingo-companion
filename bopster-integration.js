(() => {
  "use strict";
  if (window.__hbBopsterGameBridge) return;
  window.__hbBopsterGameBridge = true;
  const normalize = value => String(value || "").trim();
  window.__hbApplyNativeSong = song => {
    if (!song) return false;
    const artist = normalize(song.artist);
    const title = normalize(song.title);
    const year = Number(song.year);
    if (!artist || !title || !Number.isInteger(year) || year < 1900 || year > 2099) return false;
    const artistInput = document.getElementById("cardArtist");
    const titleInput = document.getElementById("cardTitle");
    const yearInput = document.getElementById("cardYear");
    if (!artistInput || !titleInput || !yearInput) return false;
    artistInput.value = artist;
    titleInput.value = title;
    yearInput.value = String(year);
    [artistInput, titleInput, yearInput].forEach(input => {
      input.dispatchEvent(new Event("input", {bubbles:true}));
      input.dispatchEvent(new Event("change", {bubbles:true}));
    });
    const status = document.getElementById("hb-bopster-status");
    if (status) status.textContent = "A host felfedte a kártyát: " + artist + " – " + title + " (" + year + "). Most ellenőrizzétek a válaszokat.";
    return true;
  };
})();