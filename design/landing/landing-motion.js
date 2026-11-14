import Lenis from "../prototypes/assets/lenis-1.3.27.mjs";

const root = document.documentElement;
const fineWheel = matchMedia("(hover: hover) and (pointer: fine)");
const reduceMotion = matchMedia("(prefers-reduced-motion: reduce)");
const cursorPreference = matchMedia(
  "(any-hover: hover) and (any-pointer: fine) and (forced-colors: none)",
);
const cursor = document.createElement("span");
cursor.className = "landing-cursor";
cursor.setAttribute("aria-hidden", "true");
document.body.append(cursor);

const nativeCursor = "pre, input, textarea, select, [contenteditable]";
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
  delete root.dataset.dotCursor;
}

document.addEventListener("pointermove", (event) => {
  if (
    event.pointerType !== "mouse" ||
    !cursorPreference.matches ||
    event.target.closest(nativeCursor)
  ) {
    hideCursor();
    return;
  }
  cursor.style.translate = `${event.clientX}px ${event.clientY}px`;
  cursor.toggleAttribute(
    "data-action",
    Boolean(event.target.closest("a, button, summary")),
  );
  root.dataset.dotCursor = "";
});
document.addEventListener("pointerdown", (event) => {
  if (event.pointerType !== "mouse" || event.button === 1) hideCursor();
});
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
cursorPreference.addEventListener("change", hideCursor);
fineWheel.addEventListener("change", configureScroll);
reduceMotion.addEventListener("change", configureScroll);
configureScroll();
