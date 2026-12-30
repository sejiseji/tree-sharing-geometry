/* Muted lead preview, no analytics or service worker, one active playback. */
const growth = document.getElementById("growth-video");
if (growth && window.matchMedia("(prefers-reduced-motion: reduce)").matches) { growth.autoplay = false; growth.pause(); }
for (const v of document.querySelectorAll("video")) {
  v.addEventListener("play", () => { for (const other of document.querySelectorAll("video")) if (other !== v) other.pause(); });
  v.addEventListener("error", () => {
    const note = v.parentElement.querySelector(".video-error");
    if (note) note.hidden = false;
  });
}
