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

let scrollEngine;

function configureScroll() {
  scrollEngine?.destroy();
  scrollEngine = undefined;
  if (!fineWheel.matches || reduceMotion.matches) return;

  scrollEngine = new Lenis({
    autoRaf: true,
    lerp: 0.12,
    wheelMultiplier: 0.9,
    syncTouch: false,
    virtualScroll: ({ deltaX, deltaY, event }) =>
      !event.shiftKey && Math.abs(deltaY) > Math.abs(deltaX),
  });
}

function hideCursor() {
  delete root.dataset.dotCursor;
}

document.addEventListener("pointermove", (event) => {
  if (event.pointerType !== "mouse" || !cursorPreference.matches) return;
  cursor.style.transform = `translate3d(${event.clientX}px, ${event.clientY}px, 0)`;
  cursor.toggleAttribute(
    "data-action",
    Boolean(event.target.closest("a, button, summary")),
  );
  root.dataset.dotCursor = "";
});
document.addEventListener("pointerdown", (event) => {
  if (event.pointerType !== "mouse" || event.button === 1) hideCursor();
});
root.addEventListener("pointerleave", hideCursor);
window.addEventListener("blur", hideCursor);
cursorPreference.addEventListener("change", hideCursor);
fineWheel.addEventListener("change", configureScroll);
reduceMotion.addEventListener("change", configureScroll);
configureScroll();
