/* Explicit choice only; alternative tracks are not fetched until selected. */
const player = document.getElementById("comparison-video");
if (player) {
  const buttons = [...document.querySelectorAll("[data-watch-lang]")];
  for (const button of buttons) button.addEventListener("click", () => {
    const lang = button.dataset.watchLang;
    if (player.dataset.lang === lang) return;
    player.pause();
    player.dataset.lang = lang;
    player.poster = "media/watch/poster-" + lang + ".jpg";
    player.src = "media/watch/comparison-" + lang + ".mp4";
    player.load();
    for (const other of buttons) other.setAttribute("aria-pressed", String(other === button));
    const fallback = document.querySelector(".video-error");
    if (fallback) fallback.hidden = true;
  });
}
