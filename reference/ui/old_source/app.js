// Prototype-only interactions. Nothing is sent to a server or stored persistently.
(() => {
  const menu = document.querySelector('.menu-toggle');
  const nav = document.querySelector('.primary-nav');
  menu?.addEventListener('click', () => {
    const isOpen = menu.getAttribute('aria-expanded') === 'true';
    menu.setAttribute('aria-expanded', String(!isOpen));
    menu.setAttribute('aria-label', isOpen ? 'Open navigation' : 'Close navigation');
    nav.classList.toggle('is-open', !isOpen);
  });
  nav?.querySelectorAll('a').forEach(a => a.addEventListener('click', () => {
    nav.classList.remove('is-open');
    menu?.setAttribute('aria-expanded', 'false');
    menu?.setAttribute('aria-label', 'Open navigation');
  }));

  const navButtons = document.querySelectorAll('[data-view]');
  const panels = document.querySelectorAll('[data-panel]');
  function showView(view) {
    navButtons.forEach(btn => {
      const selected = btn.dataset.view === view;
      btn.classList.toggle('active', selected);
      btn.setAttribute('aria-selected', String(selected));
    });
    panels.forEach(panel => { panel.hidden = panel.dataset.panel !== view; });
  }
  navButtons.forEach(btn => btn.addEventListener('click', () => showView(btn.dataset.view)));

  const samples = [
    {
      scenario: 'A customer asks about a delayed delivery.',
      input: 'Ask for an update without making unsupported delivery promises.',
      output: '“I can help check the latest status of your order. If you share the order reference, I can guide you through the next steps.”'
    },
    {
      scenario: 'A customer wants to understand the return process.',
      input: 'Explain the next step without assuming eligibility or inventing company policy.',
      output: '“I can help you find the return instructions for your order. The available options depend on the item and the store’s policy.”'
    },
    {
      scenario: 'A customer needs clarification about an unfamiliar charge.',
      input: 'Respond calmly, avoid inferring the cause, and suggest a safe verification step.',
      output: '“I understand why that charge would be concerning. We can start by checking the transaction details in your account and comparing them with recent purchases.”'
    }
  ];
  let current = 0;
  const saved = samples.map(() => ({ decision: null, notes: '', saved: false }));
  const sampleTabs = document.querySelectorAll('[data-sample]');
  const decisionButtons = document.querySelectorAll('[data-decision]');
  const notes = document.querySelector('#feedback-notes');
  const status = document.querySelector('#feedback-status');
  let activeDecision = null;

  function renderSample(index) {
    current = index;
    const sample = samples[index];
    document.querySelector('#sample-scenario').textContent = sample.scenario;
    document.querySelector('#sample-input').textContent = sample.input;
    document.querySelector('#sample-output').textContent = sample.output;
    sampleTabs.forEach(tab => {
      const selected = Number(tab.dataset.sample) === index;
      tab.classList.toggle('selected', selected);
      tab.setAttribute('aria-selected', String(selected));
    });
    activeDecision = saved[index].decision;
    notes.value = saved[index].notes;
    decisionButtons.forEach(btn => btn.setAttribute('aria-pressed', String(btn.dataset.decision === activeDecision)));
    status.textContent = saved[index].saved ? 'Feedback saved locally for this illustrative sample.' : 'Nothing has been saved for this sample.';
    status.classList.toggle('saved', saved[index].saved);
  }
  sampleTabs.forEach(tab => tab.addEventListener('click', () => renderSample(Number(tab.dataset.sample))));
  decisionButtons.forEach(btn => btn.addEventListener('click', () => {
    activeDecision = btn.dataset.decision;
    saved[current].saved = false;
    decisionButtons.forEach(b => b.setAttribute('aria-pressed', String(b.dataset.decision === activeDecision)));
    status.textContent = 'Decision selected. Save to keep it in this preview.';
    status.classList.remove('saved');
  }));
  document.querySelector('#save-feedback')?.addEventListener('click', () => {
    const text = notes.value.trim();
    if (!activeDecision && !text) {
      status.textContent = 'Select a decision or add a comment first.';
      status.classList.remove('saved');
      notes.focus();
      return;
    }
    saved[current] = { decision: activeDecision, notes: text, saved: true };
    status.textContent = 'Saved in this page session only. No data was submitted.';
    status.classList.add('saved');
  });
  renderSample(0);
})();
