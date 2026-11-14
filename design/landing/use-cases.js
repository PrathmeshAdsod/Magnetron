const track = document.getElementById("use-case-track");
const cards = Array.from(track.children);
const controls = document.querySelector(".use-case-controls");
const [previous, next] = controls.querySelectorAll("button");
const reduceMotion = matchMedia("(prefers-reduced-motion: reduce)");

function syncControls() {
  const end = track.scrollWidth - track.clientWidth;
  controls.hidden = end <= 1;
  previous.setAttribute("aria-disabled", String(track.scrollLeft <= 1));
  next.setAttribute("aria-disabled", String(track.scrollLeft >= end - 1));
}

function moveByCard(direction) {
  const edge = cards[0].getBoundingClientRect().left;
  const positions = cards.map(
    (card) => card.getBoundingClientRect().left - edge,
  );
  const position = track.scrollLeft;
  const target =
    direction > 0
      ? positions.find((left) => left > position + 1)
      : positions.findLast((left) => left < position - 1);

  if (target !== undefined) {
    track.scrollTo({
      left: target,
      behavior: reduceMotion.matches ? "instant" : "smooth",
    });
  }
}

previous.addEventListener("click", () => {
  if (previous.getAttribute("aria-disabled") !== "true") moveByCard(-1);
});
next.addEventListener("click", () => {
  if (next.getAttribute("aria-disabled") !== "true") moveByCard(1);
});
track.addEventListener("keydown", (event) => {
  if (
    event.target !== track ||
    (event.key !== "ArrowLeft" && event.key !== "ArrowRight")
  )
    return;
  event.preventDefault();
  moveByCard(event.key === "ArrowRight" ? 1 : -1);
});
track.addEventListener("scroll", syncControls, { passive: true });
new ResizeObserver(syncControls).observe(track);
syncControls();
