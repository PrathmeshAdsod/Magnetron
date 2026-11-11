/* Progressive, Studio-only motion. All assets are local; all business actions remain mocks. */
import Lenis from './assets/lenis-1.3.27.mjs';

const root = document.documentElement;
const reducedPreference = matchMedia('(prefers-reduced-motion: reduce)');
const desktopPointer = matchMedia('(min-width: 801px) and (hover: hover) and (pointer: fine)');
const motionToggle = document.querySelector('[data-motion-toggle]');
const header = document.querySelector('.site-header');
const dialog = document.getElementById('request-dialog');
const sectionLinks = [...document.querySelectorAll('.site-nav a')].map(link => ({
  link,
  section: document.getElementById(link.hash.slice(1))
})).filter(item => item.section);
let manuallyReduced = false;
let lenis;
let revealObserver;
let activeFrame = 0;
let framePending = false;
let revealTargets = [];

const progress = document.createElement('div');
progress.className = 'reading-progress';
progress.setAttribute('aria-hidden', 'true');
document.body.prepend(progress);

function renderScrollPosition() {
  framePending = false;
  const y = window.scrollY;
  const range = document.documentElement.scrollHeight - window.innerHeight;
  const active = sectionLinks.filter(item => item.section.offsetTop <= y + window.innerHeight * .35).at(-1)?.link;
  progress.style.transform = `scaleX(${range > 0 ? Math.min(1, Math.max(0, y / range)) : 0})`;
  header?.classList.toggle('is-scrolled', y > 12);
  sectionLinks.forEach(({ link }) => {
    if (link === active) link.setAttribute('aria-current', 'location');
    else link.removeAttribute('aria-current');
  });
}
function onScroll() {
  if (framePending) return;
  framePending = true;
  requestAnimationFrame(renderScrollPosition);
}
addEventListener('scroll', onScroll, { passive: true });
addEventListener('resize', onScroll, { passive: true });
renderScrollPosition();

function stopScrollEngine() {
  if (activeFrame) cancelAnimationFrame(activeFrame);
  activeFrame = 0;
  lenis?.destroy();
  lenis = undefined;
  root.dataset.scrollEngine = 'native';
}
function configureScrollEngine() {
  stopScrollEngine();
  if (root.dataset.motion !== 'full' || !desktopPointer.matches || document.hidden) return;
  lenis = new Lenis({
    lerp: .13,
    smoothWheel: true,
    syncTouch: false,
    respectReducedMotion: true,
    anchors: false, // Our anchor handler below preserves hashes, focus, and the sticky-header offset.
    prevent: node => !!node.closest('dialog, textarea, select, [data-native-scroll]')
  });
  root.dataset.scrollEngine = 'eased';
  if (dialog?.open) lenis.stop();
  function tick(time) {
    lenis?.raf(time);
    activeFrame = requestAnimationFrame(tick);
  }
  activeFrame = requestAnimationFrame(tick);
}

function revealAll() {
  revealObserver?.disconnect();
  revealTargets.forEach(element => element.classList.remove('is-pending'));
}
function prepareReveals() {
  if (root.dataset.motion !== 'full' || !('IntersectionObserver' in window)) return;
  revealTargets = [...document.querySelectorAll('.section-head, .steps-grid>li, .promise-row>div, .family-browser, .delivery-grid>div, .faq>div, .closing')];
  revealObserver = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      if (!entry.isIntersecting) return;
      entry.target.classList.remove('is-pending');
      revealObserver.unobserve(entry.target);
    });
  }, { threshold: .07, rootMargin: '0px 0px -20px 0px' });
  revealTargets.forEach((element, index) => {
    element.dataset.reveal = '';
    element.style.setProperty('--reveal-delay', `${(index % 3) * 55}ms`);
    // Only hide content not yet in the viewport. Initial content stays readable without waiting.
    if (element.getBoundingClientRect().top > window.innerHeight + 30) element.classList.add('is-pending');
    revealObserver.observe(element);
  });
}
function setMotion() {
  const reduced = reducedPreference.matches || manuallyReduced;
  root.dataset.motion = reduced ? 'reduced' : 'full';
  motionToggle?.setAttribute('aria-pressed', String(reduced));
  if (motionToggle) {
    motionToggle.disabled = reducedPreference.matches;
    motionToggle.title = reducedPreference.matches ? 'Reduced motion follows your device preference.' : 'Turn off easing and animated effects for this page session.';
  }
  if (reduced) {
    revealAll();
    document.querySelectorAll('.studio *').forEach(element => {
      element.getAnimations().forEach(animation => animation.cancel());
    });
  }
  configureScrollEngine();
}
motionToggle?.addEventListener('click', () => {
  manuallyReduced = !manuallyReduced;
  setMotion();
});
reducedPreference.addEventListener('change', setMotion);
desktopPointer.addEventListener('change', configureScrollEngine);
document.addEventListener('visibilitychange', configureScrollEngine);
addEventListener('pagehide', stopScrollEngine);
addEventListener('pageshow', configureScrollEngine);
setMotion();

document.querySelectorAll('.hero > *').forEach((element, index) => {
  element.dataset.enter = '';
  element.style.setProperty('--enter-delay', `${70 + index * 65}ms`);
  element.addEventListener('animationend', () => element.removeAttribute('data-enter'), { once: true });
});
prepareReveals();

// A click on a control takes priority over any remaining wheel inertia.
document.addEventListener('pointerdown', event => {
  if (event.target.closest('button, input, textarea, select, summary')) {
    lenis?.scrollTo(window.scrollY, { immediate: true });
  }
}, { capture: true });
document.addEventListener('keydown', event => {
  if (['Tab', 'PageDown', 'PageUp', 'Home', 'End', 'ArrowDown', 'ArrowUp', ' '].includes(event.key)
      && !event.target.closest('input, textarea, select')) {
    lenis?.scrollTo(window.scrollY, { immediate: true });
  }
}, { capture: true });

document.querySelectorAll('a[href^="#"]').forEach(link => {
  link.addEventListener('click', event => {
    if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    const hash = link.getAttribute('href');
    const target = document.getElementById(hash.slice(1));
    if (!target) return;
    event.preventDefault();
    if (location.hash !== hash) history.pushState(null, '', hash);
    if (!target.hasAttribute('tabindex')) target.setAttribute('tabindex', '-1');
    target.focus({ preventScroll: true });
    if (lenis) {
      lenis.scrollTo(target);
    } else {
      target.scrollIntoView({ behavior: root.dataset.motion === 'full' ? 'smooth' : 'instant', block: 'start' });
    }
  });
});

// Stop page inertia while a modal is open, without interfering with its own native scrollbar.
if (dialog) {
  dialog.setAttribute('data-lenis-prevent', '');
  const modalObserver = new MutationObserver(() => {
    if (dialog.open) lenis?.stop();
    else lenis?.start();
  });
  modalObserver.observe(dialog, { attributes: true, attributeFilter: ['open'] });
}

document.querySelectorAll('[data-family]').forEach(button => {
  button.addEventListener('click', () => {
    if (root.dataset.motion !== 'full') return;
    const panel = document.getElementById('family-detail');
    panel?.animate([{ opacity: .5, transform: 'translateY(5px)' }, { opacity: 1, transform: 'translateY(0)' }], {
      duration: 260,
      easing: 'ease-out'
    });
  });
});
