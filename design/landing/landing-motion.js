import Lenis from "../prototypes/assets/lenis-1.3.27.mjs";

const root = document.documentElement;
const fineWheel = matchMedia("(hover: hover) and (pointer: fine)");
const reduceMotion = matchMedia("(prefers-reduced-motion: reduce)");
const cursorPreference = matchMedia(
  "(any-hover: hover) and (any-pointer: fine) and (forced-colors: none) and (prefers-reduced-motion: no-preference)",
);
const cursor = document.createElement("span");
cursor.className = "landing-cursor";
cursor.setAttribute("aria-hidden", "true");
const shadow = document.createElement("span");
shadow.className = "landing-cursor-shadow";
shadow.setAttribute("aria-hidden", "true");
document.body.append(shadow, cursor);

const nativeCursor = "pre, input, textarea, select, [contenteditable]";
const cursorAction = "a[href], button:not(:disabled), summary";
const pointer = { x: 0, y: 0 };
const position = { x: 0, y: 0 };
const trailing = { x: 0, y: 0 };
const target = { x: 0, y: 0 };
let cursorFrame = 0;
let lastFrame = 0;
let cursorVisible = false;
let scrollEngine;

function configureScroll() {
  scrollEngine?.destroy();
  scrollEngine = undefined;
  if (!fineWheel.matches || reduceMotion.matches) return;
  scrollEngine = new Lenis({
    autoRaf: true,
    lerp: 0.15,
    wheelMultiplier: 0.8,
    syncTouch: false,
    stopInertiaOnNavigate: true,
    virtualScroll: ({ deltaX, deltaY, event }) =>
      !event.shiftKey && Math.abs(deltaY) > Math.abs(deltaX),
  });
}

function hideCursor() {
  cancelAnimationFrame(cursorFrame);
  cursorFrame = 0;
  lastFrame = 0;
  cursorVisible = false;
  cursor.removeAttribute("data-pressed");
  delete root.dataset.dotCursor;
}

function paintCursor() {
  cursor.style.translate = `${position.x}px ${position.y}px`;
  shadow.style.translate = `${trailing.x}px ${trailing.y}px`;
  const dx = position.x - trailing.x;
  const dy = position.y - trailing.y;
  const stretch = Math.min(Math.hypot(dx, dy) / 70, 0.45);
  shadow.style.transform = `rotate(${Math.atan2(dy, dx)}rad) scale(${1 + stretch}, ${1 - stretch * 0.3})`;
}

function animateCursor(time) {
  cursorFrame = 0;
  const elapsed = lastFrame ? Math.min(time - lastFrame, 32) : 16;
  lastFrame = time;
  const follow = 1 - Math.exp(-elapsed / 45);
  const drift = 1 - Math.exp(-elapsed / 100);
  position.x += (target.x - position.x) * follow;
  position.y += (target.y - position.y) * follow;
  // Keep the hit point inside the disc, even during fast movements.
  const distance = Math.hypot(position.x - pointer.x, position.y - pointer.y);
  if (distance > 14) {
    position.x = pointer.x + ((position.x - pointer.x) / distance) * 14;
    position.y = pointer.y + ((position.y - pointer.y) / distance) * 14;
  }
  trailing.x += (position.x - trailing.x) * drift;
  trailing.y += (position.y - trailing.y) * drift;
  const trailDistance = Math.hypot(position.x - trailing.x, position.y - trailing.y);
  if (trailDistance > 34) {
    trailing.x = position.x + ((trailing.x - position.x) / trailDistance) * 34;
    trailing.y = position.y + ((trailing.y - position.y) / trailDistance) * 34;
  }
  paintCursor();
  if (
    Math.hypot(target.x - position.x, target.y - position.y) > 0.08 ||
    Math.hypot(position.x - trailing.x, position.y - trailing.y) > 0.08
  ) {
    cursorFrame = requestAnimationFrame(animateCursor);
  } else {
    lastFrame = 0;
  }
}

function updateTarget(element) {
  if (!element || element.closest(nativeCursor)) {
    hideCursor();
    return;
  }
  target.x = pointer.x;
  target.y = pointer.y;
  const action = element.closest(cursorAction);
  cursor.toggleAttribute("data-action", Boolean(action));
  if (action) {
    const box = action.getBoundingClientRect();
    const dx = box.left + box.width / 2 - pointer.x;
    const dy = box.top + box.height / 2 - pointer.y;
    const pull = Math.min(0.18, 8 / (Math.hypot(dx, dy) || 1));
    target.x += dx * pull;
    target.y += dy * pull;
  }
  if (!cursorVisible) {
    position.x = trailing.x = pointer.x;
    position.y = trailing.y = pointer.y;
    paintCursor();
    cursorVisible = true;
    root.dataset.dotCursor = "";
  }
  if (!cursorFrame) cursorFrame = requestAnimationFrame(animateCursor);
}

function moveCursor(event) {
  if (
    event.pointerType !== "mouse" ||
    !cursorPreference.matches ||
    event.clientX >= root.clientWidth ||
    event.clientY >= root.clientHeight
  ) {
    hideCursor();
    return;
  }
  pointer.x = event.clientX;
  pointer.y = event.clientY;
  updateTarget(event.target);
}

document.addEventListener("pointermove", moveCursor);
document.addEventListener("pointerdown", (event) => {
  if (event.pointerType !== "mouse" || event.button !== 0) {
    hideCursor();
    return;
  }
  moveCursor(event);
  if (cursorVisible) cursor.setAttribute("data-pressed", "");
});
document.addEventListener("pointerup", () => cursor.removeAttribute("data-pressed"));
document.addEventListener("pointercancel", hideCursor);
document.addEventListener("visibilitychange", hideCursor);
document.addEventListener("scroll", () => {
  if (cursorVisible) updateTarget(document.elementFromPoint(pointer.x, pointer.y));
}, { passive: true, capture: true });
document.addEventListener("keydown", (event) => {
  if (event.key === "Tab") hideCursor();
});
document.addEventListener("click", (event) => {
  // Let the browser own hash navigation and focus, even during wheel easing.
  if (event.target.closest('a[href^="#"]')) scrollEngine?.reset();
});
window.addEventListener("hashchange", () => scrollEngine?.reset());
root.addEventListener("pointerleave", hideCursor);
window.addEventListener("blur", hideCursor);
window.addEventListener("resize", hideCursor);
cursorPreference.addEventListener("change", hideCursor);
fineWheel.addEventListener("change", configureScroll);
reduceMotion.addEventListener("change", configureScroll);
configureScroll();
