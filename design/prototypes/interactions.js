/* Design-review prototypes only. No network calls, storage, model calls, or real approvals. */
document.documentElement.classList.add('js');

const toggle = document.querySelector('.menu-toggle');
const navigation = document.querySelector('.site-nav');
function closeMenu(restoreFocus = false) {
  if (!toggle || !navigation) return;
  navigation.classList.remove('is-open');
  toggle.setAttribute('aria-expanded', 'false');
  toggle.setAttribute('aria-label', 'Open navigation');
  toggle.textContent = '☰';
  if (restoreFocus) toggle.focus();
}
toggle?.addEventListener('click', () => {
  const opening = toggle.getAttribute('aria-expanded') !== 'true';
  navigation.classList.toggle('is-open', opening);
  toggle.setAttribute('aria-expanded', String(opening));
  toggle.setAttribute('aria-label', opening ? 'Close navigation' : 'Open navigation');
  toggle.textContent = opening ? '×' : '☰';
});
navigation?.querySelectorAll('a').forEach(link => link.addEventListener('click', () => {
  closeMenu();
  // Preserve a useful keyboard focus target when the mobile disclosure closes.
  const target = document.querySelector(link.getAttribute('href'));
  if (target) {
    target.setAttribute('tabindex', '-1');
    target.focus({ preventScroll: true });
  }
}));
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && toggle?.getAttribute('aria-expanded') === 'true') closeMenu(true);
});
document.addEventListener('click', event => {
  if (toggle?.getAttribute('aria-expanded') === 'true' && !event.target.closest('.header-inner')) closeMenu();
});
matchMedia('(min-width: 801px)').addEventListener('change', () => closeMenu());

const families = [
  {name:'Language & Reasoning', description:'Task-specific instruction, reasoning, extraction, and preference records. Inputs contain the context a learner can actually use.', unit:'Instruction + authorized context → target response', checks:'Schema, supplied-fact consistency, coverage, duplication, and calibrated task review.', limit:'Data qualification alone does not establish downstream model gains.'},
  {name:'Agents & Computer Use', description:'Coding, tool-use, and computer-interaction datasets with explicit task state, actions, observations, and outcomes.', unit:'Task state → action → observed tool result', checks:'Tool contracts, environment references, task outcomes, trace redaction, and grouped splits.', limit:'Proposed actions and executed observations stay distinct. Customer applications remain customer-owned.'},
  {name:'Images', description:'Image and image–text datasets with task-specific annotations, authorized sources, and clearly declared evidence.', unit:'Asset + caption, region, or annotation reference', checks:'Asset integrity, visible-content alignment, source grouping, and annotation scope.', limit:'An intended caption is not proof that the image contains its claim.'},
  {name:'Video', description:'Video records with event intervals, temporal relationships, and declared conditioning or linked media.', unit:'Clip + time intervals + linked task labels', checks:'Decodability, event order, temporal continuity, identity, and cross-modal alignment.', limit:'One good frame cannot establish a claim about the whole clip. Compositions qualify separately.'},
  {name:'Audio & Speech', description:'Speech, acoustic-event, and transcript datasets with authorized voice sources and explicit timing metadata.', unit:'Audio asset + transcript or acoustic-event intervals', checks:'Audio integrity, clipping, alignment, language scope, source permissions, and session splits.', limit:'Voice permissions and task-specific alignment must be established before release.'},
  {name:'Tables & Time Series', description:'Structured, relational, and temporal datasets built around explicit schemas, dependencies, and intended use.', unit:'Schema + related rows or time-indexed observations', checks:'Types, keys, units, temporal order, dependencies, leakage, and distribution checks.', limit:'Synthetic data is not automatically private. Forecasting or causal gains require separate evidence.'},
  {name:'Robotics & 3D', description:'Static spatial data and authorized recorded observations, with coordinate systems, units, and evidence classes.', unit:'Spatial asset or recorded observation + geometry metadata', checks:'Reference integrity, calibration, coordinate conventions, source groups, and known geometry.', limit:'Initial scope excludes simulation runtimes and claims of physically verified imagined trajectories.'}
];
document.querySelectorAll('.family-browser').forEach(widget => {
  const buttons = [...widget.querySelectorAll('[data-family]')];
  const panel = widget.querySelector('.family-detail');
  buttons.forEach(button => button.addEventListener('click', () => {
    const family = families[Number(button.dataset.family)];
    buttons.forEach(item => item.setAttribute('aria-pressed', String(item === button)));
    panel.querySelector('[data-family-name]').textContent = family.name;
    panel.querySelector('[data-family-description]').textContent = family.description;
    panel.querySelector('[data-family-unit]').textContent = family.unit;
    panel.querySelector('[data-family-checks]').textContent = family.checks;
    panel.querySelector('[data-family-limit]').textContent = family.limit;
  }));
});

document.querySelectorAll('[data-review]').forEach(widget => {
  let choice = '';
  const buttons = [...widget.querySelectorAll('[data-decision]')];
  const status = widget.querySelector('.feedback-status');
  const notes = widget.querySelector('textarea');
  const save = widget.querySelector('[data-save]');
  buttons.forEach(button => button.addEventListener('click', () => {
    choice = button.dataset.decision;
    buttons.forEach(item => item.setAttribute('aria-pressed', String(item === button)));
    status.textContent = save ? 'Choice selected. Save to update this local example.' : `${choice === 'keep' ? 'Direction looks right' : 'Changes requested'} — local demo only. No production authorized.`;
  }));
  notes?.addEventListener('input', () => { status.textContent = 'Unsaved local changes. Nothing is transmitted.'; });
  save?.addEventListener('click', () => {
    if (!choice) { status.textContent = 'Choose a review direction first.'; buttons[0].focus(); return; }
    status.textContent = `${choice === 'keep' ? 'Direction looks right' : 'Changes requested'}${notes?.value.trim() ? '; comment included' : ''}. Saved in this page session only. No production authorized.`;
  });
});

document.querySelectorAll('[data-tabs]').forEach(widget => {
  const tabs = [...widget.querySelectorAll('[role=tab]')];
  function select(tab, focus = false) {
    tabs.forEach(item => {
      const active = item === tab;
      item.setAttribute('aria-selected', String(active));
      item.tabIndex = active ? 0 : -1;
      document.getElementById(item.getAttribute('aria-controls')).hidden = !active;
    });
    if (focus) tab.focus();
  }
  tabs.forEach((tab, index) => {
    tab.addEventListener('click', () => select(tab));
    tab.addEventListener('keydown', event => {
      let next;
      if (event.key === 'ArrowRight') next = (index + 1) % tabs.length;
      if (event.key === 'ArrowLeft') next = (index + tabs.length - 1) % tabs.length;
      if (event.key === 'Home') next = 0;
      if (event.key === 'End') next = tabs.length - 1;
      if (next !== undefined) { event.preventDefault(); select(tabs[next], true); }
    });
  });
});

const dialog = document.getElementById('request-dialog');
const form = dialog?.querySelector('form');
const result = dialog?.querySelector('.request-result');
let opener;
document.querySelectorAll('[data-open-request]').forEach(button => button.addEventListener('click', () => {
  opener = button;
  dialog.showModal();
}));
dialog?.querySelector('[data-close-dialog]').addEventListener('click', () => dialog.close());
dialog?.addEventListener('close', () => opener?.focus());
dialog?.addEventListener('keydown', event => {
  if (event.key !== 'Tab') return;
  const focusable = [...dialog.querySelectorAll('button:not([disabled]), input:not([disabled]), select:not([disabled]), textarea:not([disabled]), a[href], [tabindex="0"]')]
    .filter(element => element.getClientRects().length > 0);
  const first = focusable[0];
  const last = focusable[focusable.length - 1];
  if (event.shiftKey && document.activeElement === first) {
    event.preventDefault();
    last.focus();
  } else if (!event.shiftKey && document.activeElement === last) {
    event.preventDefault();
    first.focus();
  }
});
form?.addEventListener('submit', event => {
  event.preventDefault();
  // This draft never leaves memory. Do not connect a backend before scoped approval.
  result.querySelector('[data-request-summary]').textContent = `Dataset family: ${form.elements.family.value}. Goal: ${form.elements.goal.value.trim()}`;
  form.hidden = true;
  result.hidden = false;
  result.focus();
});
dialog?.querySelector('[data-edit-request]').addEventListener('click', () => {
  form.hidden = false;
  result.hidden = true;
  form.elements.email.focus();
});
