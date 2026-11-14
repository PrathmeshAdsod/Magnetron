const gallery = document.querySelector(".use-case-gallery");
const track = document.getElementById("use-case-track");
const cards = Array.from(track.children);
const controls = gallery.querySelector(".use-case-controls");
const [motion, previous, next] = controls.querySelectorAll("button");
const motionLabel = motion.querySelector("[data-use-case-motion-label]");
const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");

const pixelsPerSecond = 22;
const turnaroundDelay = 1800;
let playing = !reducedMotion.matches;
let hovering = false;
let inView = false;
let frame = 0;
let lastTime = 0;
let waitUntil = 0;
let position = 0;
let direction = 1;

function maxScroll() {
  return track.scrollWidth - track.clientWidth;
}

function syncControls() {
  const end = maxScroll();
  controls.hidden = end <= 1;
  setUnavailable(previous, track.scrollLeft <= 1);
  setUnavailable(next, track.scrollLeft >= end - 1);
}

function setUnavailable(button, unavailable) {
  const state = String(unavailable);
  if (button.getAttribute("aria-disabled") !== state) {
    button.setAttribute("aria-disabled", state);
  }
}

function animate(time) {
  const end = maxScroll();
  if (time >= waitUntil && lastTime) {
    const distance = (Math.min(time - lastTime, 50) / 1000) * pixelsPerSecond;
    position = Math.max(0, Math.min(end, position + direction * distance));
    track.scrollLeft = position;
    if (position === 0 || position === end) {
      direction *= -1;
      waitUntil = time + turnaroundDelay;
    }
  }
  lastTime = time;
  frame = requestAnimationFrame(animate);
}

function updateMotion() {
  const shouldMove =
    playing && !hovering && inView && !document.hidden && maxScroll() > 1;
  if (shouldMove && !frame) {
    // Read the last native position once, retaining subpixels while animating.
    position = track.scrollLeft;
    lastTime = 0;
    waitUntil = performance.now() + 900;
    frame = requestAnimationFrame(animate);
  }
  if (!shouldMove && frame) {
    cancelAnimationFrame(frame);
    frame = 0;
  }
}

function setPlaying(value) {
  playing = value;
  motionLabel.textContent = playing ? "Pause" : "Play";
  motion.setAttribute(
    "aria-label",
    playing ? "Pause use case motion" : "Play use case motion",
  );
  motion.dataset.playing = String(playing);
  updateMotion();
}

function moveByCard(step) {
  setPlaying(false);
  const start = cards[0].offsetLeft;
  const current = track.scrollLeft;
  const positions = cards.map((card) => card.offsetLeft - start);
  const target =
    step > 0
      ? positions.find((left) => left > current + 1)
      : positions.findLast((left) => left < current - 1);

  if (target !== undefined) {
    track.scrollTo({
      left: target,
      behavior: reducedMotion.matches ? "instant" : "smooth",
    });
  }
}

motion.addEventListener("click", () => setPlaying(!playing));
previous.addEventListener("click", () => {
  if (previous.getAttribute("aria-disabled") !== "true") moveByCard(-1);
});
next.addEventListener("click", () => {
  if (next.getAttribute("aria-disabled") !== "true") moveByCard(1);
});

gallery.addEventListener("pointerenter", (event) => {
  if (event.pointerType === "touch") return;
  hovering = true;
  updateMotion();
});
gallery.addEventListener("pointerleave", () => {
  hovering = false;
  updateMotion();
});
gallery.addEventListener("focusin", (event) => {
  if (event.target !== motion || motion.matches(":focus-visible"))
    setPlaying(false);
});
track.addEventListener("pointerdown", () => setPlaying(false));
track.addEventListener(
  "wheel",
  (event) => {
    if (event.shiftKey || Math.abs(event.deltaX) > Math.abs(event.deltaY))
      setPlaying(false);
  },
  { passive: true },
);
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
document.addEventListener("visibilitychange", updateMotion);
reducedMotion.addEventListener("change", (event) => {
  if (event.matches) setPlaying(false);
});
new ResizeObserver(() => {
  if (frame) position = track.scrollLeft;
  syncControls();
  updateMotion();
}).observe(track);
new IntersectionObserver(
  ([entry]) => {
    inView = entry.intersectionRatio >= 0.4;
    updateMotion();
  },
  { threshold: 0.4 },
).observe(track);

track.dataset.enhanced = "";
syncControls();
setPlaying(playing);
