"""Build exactly three dependency-free landing concepts from shared semantic fragments.

Run: python design/build_prototypes.py
No remote services, packages, paid calls, or production UI are involved.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / 'prototypes'
OUTPUT.mkdir(exist_ok=True)

FAMILY_NAMES = ['Language & Reasoning', 'Agents & Computer Use', 'Images', 'Video',
                'Audio & Speech', 'Tables & Time Series', 'Robotics & 3D']

def cta(label='Discuss a dataset', extra=''):
    return f'<button class="btn primary request-trigger {extra}" type="button" data-open-request>{label} <span class="arrow" aria-hidden="true">↗</span></button>'

def header():
    return f'''<a class="skip" href="#main">Skip to content</a>
<header class="site-header"><div class="shell header-inner">
  <a class="wordmark" href="#top" aria-label="Magnetron home">magnetron</a>
  <nav class="site-nav" id="site-nav" aria-label="Main navigation">
    <a href="#process">How it works</a><a href="#coverage">Data families</a><a href="#delivery">What you receive</a><a href="#questions">FAQ</a>
  </nav>
  <div class="nav-cta">{cta('Discuss a dataset','small')}</div>
  <button class="menu-toggle" type="button" aria-label="Open navigation" aria-expanded="false" aria-controls="site-nav">☰</button>
</div></header>'''

def dialog():
    options = ''.join(f'<option>{name}</option>' for name in FAMILY_NAMES)
    return f'''<dialog id="request-dialog" aria-labelledby="request-title" aria-describedby="request-description">
<div class="dialog-inner">
  <div class="dialog-top"><span class="eyebrow">Local interaction preview</span><button type="button" data-close-dialog aria-label="Close request preview" autofocus>×</button></div>
  <h2 id="request-title">Let’s define the dataset.</h2>
  <p id="request-description">Try the request flow. This prototype does not submit or store your information. Use example details; nothing will be sent.</p>
  <form class="request-form">
    <label for="request-email">Work email</label><input id="request-email" name="email" type="email" placeholder="you@example.com" autocomplete="off" required maxlength="254">
    <label for="request-family">Dataset family</label><select id="request-family" name="family">{options}</select>
    <label for="request-goal">What does your model need to learn?</label><textarea id="request-goal" name="goal" placeholder="Describe the task, input, and target output…" required minlength="12" maxlength="1500"></textarea>
    <button class="btn primary" type="submit">Preview request <span aria-hidden="true">→</span></button>
    <p class="note">Local demo only. No account is created and no production is authorized.</p>
  </form>
  <div class="request-result" hidden tabindex="-1" role="status"><h3>Draft preview only.</h3><p>Nothing was sent. Your example request is visible only in this page session.</p><p data-request-summary></p><button type="button" class="btn" data-edit-request>Edit draft</button></div>
</div></dialog>'''

def footer(number, name):
    motion_control = '<button class="motion-control" type="button" aria-pressed="false" data-motion-toggle>Reduce motion<span class="motion-state" aria-hidden="true"> · On</span></button>' if number == 1 else ''
    return f'''<footer class="site-footer"><div class="shell">
  <div class="footer-top"><a class="wordmark" href="#top">magnetron</a><p>Custom synthetic data.<br>Research before scale.</p><a class="text-link" href="../index.html">Compare all three concepts <span aria-hidden="true">↗</span></a></div>
  <div class="footer-bottom"><span>Design concept {number} · {name} · Prelaunch product in development{motion_control}</span><span>Illustrative examples. No live generation or measured quality results.<br>Training, compression, and simulation runtimes are future products.</span></div>
</div></footer>
<aside class="preview-label" aria-label="Design review"><span>CONCEPT {number} / {name.upper()}</span><a href="../index.html">Compare options ↗</a></aside>'''

def family_section(heading='Seven data families.<br>One considered process.'):
    buttons=''.join(f'<button type="button" data-family="{i}" aria-pressed="{str(i==0).lower()}" aria-controls="family-detail"><span class="serial">0{i+1}</span><span class="family-name">{name}</span><span aria-hidden="true">↗</span></button>' for i,name in enumerate(FAMILY_NAMES))
    return f'''<section class="family-section section" id="coverage" aria-labelledby="coverage-title"><div class="shell">
  <div class="section-head"><div><p class="eyebrow">The qualification plan</p><h2 id="coverage-title">{heading}</h2></div><p>Different data needs different methods. Explore the scope being designed across all seven harness families.</p></div>
  <div class="family-browser"><div class="family-list" role="group" aria-label="Explore dataset families">{buttons}</div>
  <div class="family-detail" id="family-detail" aria-live="polite" aria-atomic="true">
    <p class="eyebrow">Planned scope · not a live capability</p><h3 data-family-name>Language & Reasoning</h3>
    <p data-family-description>Task-specific instruction, reasoning, extraction, and preference records. Inputs contain the context a learner can actually use.</p>
    <dl><div><dt>Example record</dt><dd data-family-unit>Instruction + authorized context → target response</dd></div><div><dt>Task-specific checks</dt><dd data-family-checks>Schema, supplied-fact consistency, coverage, duplication, and calibrated task review.</dd></div><div><dt>Evidence boundary</dt><dd data-family-limit>Data qualification alone does not establish downstream model gains.</dd></div></dl>
  </div></div>
  <p class="family-scope">All seven families are in scope for qualification. Availability and supported formats require a qualified implementation for the specific task. Cross-modal combinations are qualified separately.</p>
</div></section>'''

def delivery_items():
    return '''<div class="delivery-items">
  <div class="delivery-item"><span class="file-type" aria-hidden="true">DATA</span><div><h3>A versioned dataset</h3><p>Records, linked assets, schema, and split manifest.</p></div></div>
  <div class="delivery-item"><span class="file-type" aria-hidden="true">EVAL</span><div><h3>Inspectable evidence</h3><p>Coverage, checks, audits, and known limitations.</p></div></div>
  <div class="delivery-item"><span class="file-type" aria-hidden="true">USE</span><div><h3>Provenance and usage constraints</h3><p>Source lineage, permitted purposes, and exclusions.</p></div></div>
  <div class="delivery-item"><span class="file-type" aria-hidden="true">OUT</span><div><h3>An agreed export profile</h3><p>Task-specific formats and versioned export instructions.</p></div></div>
</div>'''

def faq():
    return '''<section class="shell section faq" id="questions" aria-labelledby="questions-title">
<div><p class="eyebrow" style="margin-bottom:20px">A few useful details</p><h2 id="questions-title">Clarity before commitment.</h2></div>
<div class="faq-list">
  <details><summary>Can I review samples before production?</summary><p>Yes. The planned process includes representative samples, feedback scoped to a record, category, or project, and a separate production authorization. Accepting a sample direction does not authorize spending.</p></details>
  <details><summary>How is dataset quality evaluated?</summary><p>Checks are agreed for the task: hard constraints, coverage, duplication, alignment, and calibrated review where needed. Qualification uses fresh cases. Evaluator uncertainty stays visible, and release requires its own evidence review.</p></details>
  <details><summary>Which formats can I receive?</summary><p>The export profile is agreed with the dataset contract. JSONL, CSV, Parquet, and linked media are candidate profiles, not a claim of implemented exporters. A format is offered only after its task-specific path is qualified.</p></details>
  <details><summary>Do I configure agents or model swarms?</summary><p>No. You describe outcomes and constraints, review the interpretation and samples, and approve the production scope. Research and generation coordination are internal to Magnetron. Your application and its workflows remain yours.</p></details>
  <details><summary>Does the initial product include model training?</summary><p>The initial product is datasets and evaluation evidence. Training, capability compression, and simulation interfaces are being designed for later releases; their runtimes are deferred. Dataset qualification does not demonstrate downstream learning gains.</p></details>
</div></section>'''

def closing(editorial=False):
    return f'''<section class="shell closing" aria-labelledby="closing-title"><div><p class="eyebrow">Start with the outcome</p><h2 id="closing-title">What should your model<br>learn next?</h2><p>Bring the task, the constraints, and the gaps in your data. We’ll start with the right questions.</p></div>{cta()}</section>'''

def page(number, name, css_class, body):
    polish = '''<link rel="preload" href="assets/Geist-Variable.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/lenis-1.3.27.css"><link rel="stylesheet" href="studio.css"><script type="module" src="studio.js"></script>''' if number == 1 else ''
    text=f'''<!doctype html>
<html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="color-scheme" content="light"><meta name="robots" content="noindex,nofollow"><meta name="description" content="Magnetron landing concept {number}: custom synthetic datasets and evaluation evidence. Local design prototype."><meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'none'; form-action 'none'; object-src 'none'; base-uri 'none'"><title>Magnetron — {name} / Concept {number}</title><link rel="icon" href="data:,"><link rel="stylesheet" href="styles.css"><script src="interactions.js" defer></script>{polish}</head>
<body class="{css_class}" id="top"><noscript><div class="no-js-note">Static design preview. Enable JavaScript for family exploration, sample feedback, and request previews.</div></noscript>
{header()}<main id="main" tabindex="-1">{body}</main>{footer(number,name)}{dialog()}</body></html>'''
    filename={1:'01-studio.html',2:'02-editorial.html',3:'03-evidence.html'}[number]
    (OUTPUT/filename).write_text(text,encoding='utf-8')

studio = f'''
<section class="shell hero" aria-labelledby="hero-title">
  <span class="badge"><span class="dot" aria-hidden="true"></span>Synthetic data & evaluation · In development</span>
  <h1 id="hero-title">Custom synthetic data.<br><span>Research before scale.</span></h1>
  <p class="lead">Define what your model needs to learn. Magnetron researches the approach, brings samples to review, and builds toward the dataset you approve.</p>
  <div class="actions">{cta()}<a class="btn" href="#example">Explore an example <span aria-hidden="true">→</span></a></div>
  <p class="note">Your requirements. Your approval. Evidence with the data.</p>
</section>
<section class="shell product-stage" id="example" aria-label="Illustrative sample review">
  <div class="demo-caption"><span>From a clear brief to a considered dataset.</span><span>Interactive example · no live project</span></div>
  <div class="demo-window"><div class="demo-top"><span>Projects <span aria-hidden="true"> / </span> <strong>Support policy edge cases</strong></span><span>Illustrative workspace</span></div>
  <div class="demo-main"><aside class="demo-sidebar" aria-label="Illustrative project stages"><p class="eyebrow">Dataset project</p><ol><li><span>01</span> Requirement</li><li><span>02</span> Research</li><li class="current"><span>03</span> Sample review</li><li><span>04</span> Production</li><li><span>05</span> Delivery</li></ol></aside>
  <div class="demo-body"><div class="demo-heading"><div><p class="eyebrow">Language & reasoning / example</p><h3>A direction worth reviewing.</h3></div><span class="badge">Sample review</span></div>
  <div class="review-layout"><article class="record"><div class="record-head"><span>ILLUSTRATIVE RECORD</span><span>policy-edge-case</span></div><div class="record-body"><span class="field-caption">Model input</span><p>Policy: unopened items may be returned within 30 days.<br>Customer: “I bought this 45 days ago. Can I return it?”</p><p><span class="field-caption">Target response</span>“This falls outside the 30-day return window. I can help you contact support to check whether any other options apply.”</p></div></article>
  <div class="review-feedback" data-review><h4>Your feedback, in context.</h4><p>Review this example’s direction before a production decision.</p><div class="decision-row" role="group" aria-label="Sample review direction"><button type="button" data-decision="keep" aria-pressed="false">Looks right</button><button type="button" data-decision="revise" aria-pressed="false">Needs changes</button></div><label for="sample-notes">Comment on this record <span class="dim">(optional)</span></label><textarea id="sample-notes" maxlength="1000" placeholder="What should be different?" rows="2"></textarea><button type="button" class="btn primary" data-save>Save local feedback <span aria-hidden="true">↗</span></button><output class="feedback-status" aria-live="polite">Nothing saved. Local demo only.</output></div>
  </div></div></div><div class="demo-foot">Illustrative content. Feedback stays in this page session. No generation, evaluation, or production is running.</div></div>
</section>
<div class="shell promise-row"><div><span class="serial">01</span><div><h3>Requirements before recipes.</h3><p>Start with the task and the intended learner input.</p></div></div><div><span class="serial">02</span><div><h3>Review before production.</h3><p>Shape the direction with representative samples.</p></div></div><div><span class="serial">03</span><div><h3>Evidence with delivery.</h3><p>Know what was checked and what remains uncertain.</p></div></div></div>
<section class="shell section" id="process" aria-labelledby="process-title"><div class="section-head"><div><p class="eyebrow">How it is designed to work</p><h2 id="process-title">A clear path.<br>Careful research behind it.</h2></div><p>You define the outcome. Our internal research investigates the method, with an approval gate before scale.</p></div>
<ol class="steps-grid"><li><span class="step-num">01 / DEFINE</span><h3>Make the task precise.</h3><p>Agree the inputs, targets, coverage, source permissions, and acceptance criteria.</p></li><li><span class="step-num">02 / RESEARCH</span><h3>Test the approach.</h3><p>Compare bounded strategies and calibrate evaluation against the requirement.</p></li><li><span class="step-num">03 / REVIEW</span><h3>Refine the direction.</h3><p>Inspect samples, scope feedback, and review changes before authorizing production.</p></li><li><span class="step-num">04 / DELIVER</span><h3>Produce with control.</h3><p>Audit bounded batches and release versioned data with evidence and limitations.</p></li></ol></section>
{family_section()}
<section class="shell section delivery-grid" id="delivery" aria-labelledby="delivery-title"><div><p class="eyebrow">The delivery contract</p><h2 id="delivery-title">The data.<br>And the context<br>to use it.</h2><p>A release is designed to include more than a file of outputs. Its manifest connects the dataset to its specification, evidence, and permitted use.</p><p class="note" style="margin-top:20px">Illustrative delivery structure. Exporters and qualification paths are not implemented in this prototype.</p></div>{delivery_items()}</section>
{faq()}{closing()}
'''

editorial=f'''
<section class="shell hero" aria-labelledby="hero-title"><div><p class="eyebrow">Magnetron / Synthetic data & evaluation</p><h1 id="hero-title">Better data<br>begins with<br><span>better questions.</span></h1><div class="actions">{cta()}<a class="text-link" href="#process">Read the approach <span aria-hidden="true">↓</span></a></div></div>
<div class="hero-side"><p class="lead">Custom datasets start with understanding the task. We research how to build them, evaluate the evidence, and bring the direction back to you.</p><article class="brief-sheet" aria-label="Illustrative dataset brief"><div class="brief-top"><span>RESEARCH STARTS HERE</span><span>Example brief</span></div><h3>Relational invoice records</h3><div class="brief-field"><span class="field-caption">The learning task</span><p>Extract invoice fields while preserving line-item totals and linked account references.</p></div><div class="brief-field"><span class="field-caption">What must hold</span><p>Consistent currencies. Valid references. Realistic learner inputs. No hidden answer clues.</p></div><div class="brief-field"><span class="field-caption">What needs review</span><p>Rare formats, missing values, and the boundary between ambiguity and error.</p></div><div class="stamp">A question to investigate, not a measured result.</div></article></div></section>
<div class="shell intro-line"><p><strong>Research before scale.</strong><br>Requirements → experiments → review → approved production.</p><p>Prelaunch product in development.<br>All seven data families belong in the qualification plan.</p></div>
<section class="shell section" id="process" aria-labelledby="process-title"><div class="section-head"><div><p class="eyebrow">The approach</p><h2 id="process-title">Good data is a process.<br>Not a single prompt.</h2></div><p>Our planned workflow puts the difficult decisions before volume, with clear customer review along the way.</p></div>
<ol class="process-rows"><li class="process-row"><span class="step-num">01</span><h3>Understand the requirement.<span class="sub">CUSTOMER + MAGNETRON</span></h3><p>Define the learning task, realistic inputs, target output, coverage, permissions, and what acceptance should mean.</p></li><li class="process-row"><span class="step-num">02</span><h3>Research the method.<span class="sub">INTERNAL, BOUNDED EXPERIMENTS</span></h3><p>Compare generation and input-construction strategies. Calibrate evaluators, identify failures, and qualify on fresh cases.</p></li><li class="process-row"><span class="step-num">03</span><h3>Review the direction.<span class="sub">REPRESENTATIVE SAMPLES + SCOPED FEEDBACK</span></h3><p>See the proposed data in context. Request changes to a record, category, or project. Recheck revisions before approving the production scope.</p></li><li class="process-row"><span class="step-num">04</span><h3>Scale with a boundary.<span class="sub">APPROVED POLICY + INDEPENDENT RELEASE</span></h3><p>Produce in controlled batches, audit coverage and quality, quarantine failures, and deliver only with the required release evidence.</p></li></ol></section>
{family_section('Different disciplines.<br>The same care.')}
<section class="shell research-principle" aria-labelledby="principle-title"><div><p class="eyebrow" style="margin-bottom:20px">What guides the work</p><h2 id="principle-title">More experiments<br>aren’t the outcome.<br>Better decisions are.</h2></div><div class="principle-list"><div><span>01</span><div><h3>Test an idea that matters.</h3><p>Compare meaningful changes to input construction, context, and generation. Keep strong controls and explicit stopping rules.</p></div></div><div><span>02</span><div><h3>Keep uncertainty visible.</h3><p>Missing checks and judge disagreement need review. A provider’s successful response does not establish dataset quality.</p></div></div><div><span>03</span><div><h3>Preserve the approved standard.</h3><p>Do not quietly change the method or lower requirements to finish an order. Material revisions return to qualification and approval.</p></div></div></div></section>
<section class="shell delivery-grid" id="delivery" aria-labelledby="delivery-title"><div><p class="eyebrow">Designed for delivery</p><h2 id="delivery-title">A dataset.<br>With the evidence<br>made inspectable.</h2><p>The deliverable connects data, checks, provenance, and limits. Enough context to understand the release, without making you manage the research machinery.</p><p class="note" style="margin-top:20px">Proposed delivery contract. No downstream learning gains have been measured.</p></div>{delivery_items()}</section>
{faq()}{closing(True)}
'''

artifact='''<div class="artifact-window" id="package" data-tabs aria-label="Illustrative delivery package">
<div class="artifact-header"><span class="mono">support-policy / release-example</span><span class="tag">ILLUSTRATIVE</span></div>
<div class="artifact-tabs" role="tablist" aria-label="Inspect example package files">
  <button type="button" role="tab" id="manifest-tab" aria-controls="manifest-panel" aria-selected="true" tabindex="0">manifest.json</button>
  <button type="button" role="tab" id="records-tab" aria-controls="records-panel" aria-selected="false" tabindex="-1">records.jsonl</button>
  <button type="button" role="tab" id="evidence-tab" aria-controls="evidence-panel" aria-selected="false" tabindex="-1">evidence.md</button>
  <button type="button" role="tab" id="usage-tab" aria-controls="usage-panel" aria-selected="false" tabindex="-1">usage.md</button>
</div>
<section class="artifact-panel" id="manifest-panel" role="tabpanel" aria-labelledby="manifest-tab" tabindex="0"><div class="artifact-path mono">release-example / manifest.json</div><h3>A release you can trace.</h3><dl><div><dt>Task</dt><dd>Policy-grounded response</dd></div><div><dt>Input / target</dt><dd>Context + query / response</dd></div><div><dt>Data profile</dt><dd>JSONL + schema + split map</dd></div><div><dt>Evidence</dt><dd>Coverage, checks, limitations</dd></div><div><dt>Qualification</dt><dd>Not run — example only</dd></div></dl></section>
<section class="artifact-panel" id="records-panel" role="tabpanel" aria-labelledby="records-tab" tabindex="0" hidden><div class="artifact-path mono">release-example / records.jsonl</div><h3>The record, with its context.</h3><pre>{
  "record_id": "illustrative-example",
  "input": {
    "policy": "Returns within 30 days",
    "query": "Can I return after 45 days?"
  },
  "target": "Outside the stated window.",
  "evidence_status": "not_evaluated"
}</pre></section>
<section class="artifact-panel" id="evidence-panel" role="tabpanel" aria-labelledby="evidence-tab" tabindex="0" hidden><div class="artifact-path mono">release-example / evidence.md</div><h3>Checks. Scope. Limitations.</h3><div class="evidence-check">Schema and required fields <span>Not run</span></div><div class="evidence-check">Policy consistency <span>Not run</span></div><div class="evidence-check">Coverage and duplication <span>Not run</span></div><div class="evidence-check">Calibrated sample review <span>Not run</span></div><div class="evidence-check">Downstream learning utility <span>Not measured</span></div></section>
<section class="artifact-panel" id="usage-panel" role="tabpanel" aria-labelledby="usage-tab" tabindex="0" hidden><div class="artifact-path mono">release-example / usage.md</div><h3>Permission is part of the data.</h3><p>A release is designed to declare source lineage, permitted purposes, retention constraints, and known exclusions.</p><p>This example contains authored fixture text. It carries no customer data, provider receipt, qualification, or production authorization.</p><p>Real use depends on the approved dataset contract and current eligibility.</p></section>
<div class="artifact-footer">Example package structure · no files generated by a live service</div></div>'''

evidence=f'''
<section class="shell hero" aria-labelledby="hero-title"><div class="hero-copy"><p class="eyebrow">Synthetic data & evaluation / In development</p><h1 id="hero-title">More than data.<br><span>A delivery you<br>can inspect.</span></h1><p class="lead">Custom synthetic datasets, researched for your task. Review the samples before production. Receive the version, the evidence, and the limits together.</p><div class="actions">{cta()}<a class="text-link" href="#package">Inspect the example <span aria-hidden="true">↗</span></a></div><p class="note">A considered path from requirements to qualified data. No downstream learning gains implied.</p></div>{artifact}</section>
<section class="shell" id="process" aria-label="Planned project lifecycle"><ol class="lifecycle-strip"><li><span>01</span><h3>Define</h3><p>Task, sources, and acceptance.</p></li><li><span>02</span><h3>Research</h3><p>Bounded experiments and checks.</p></li><li><span>03</span><h3>Review</h3><p>Samples, feedback, and approval.</p></li><li><span>04</span><h3>Produce</h3><p>Authorized batches and audits.</p></li><li><span>05</span><h3>Deliver</h3><p>Versioned data and evidence.</p></li></ol></section>
{family_section('Built around the task.<br>Across seven data families.')}
<section class="shell review-feature" aria-labelledby="review-title"><div><p class="eyebrow">A sample is a conversation</p><h2 id="review-title">Shape the direction.<br>Before it scales.</h2><p>Feedback belongs to a record, category, or project. A small correction should not silently rewrite the whole brief.</p><p>Production follows fresh qualification and an explicit authorization bound to the agreed scope and budget.</p><a class="text-link" href="#package">See the delivery structure <span aria-hidden="true">↗</span></a></div>
<article class="review-card" data-review><p class="eyebrow">Illustrative review / tool-use data</p><h3>Handle an unavailable file.</h3><div class="record"><div class="record-body"><span class="field-caption">Input state</span><p>The requested repository file is missing. No file contents have been observed.</p><p><span class="field-caption">Proposed target action · not executed</span>Report the missing path and ask for an available source. Do not invent file contents.</p></div></div><div class="decision-row" role="group" aria-label="Example direction"><button type="button" data-decision="keep" aria-pressed="false">Looks right</button><button type="button" data-decision="revise" aria-pressed="false">Needs changes</button></div><output class="feedback-status" aria-live="polite">Choose a direction to try the local review state.</output><p class="note">Local-only interaction. No task is executed and no production is authorized.</p></article></section>
<section class="shell section section-rule" id="delivery" aria-labelledby="delivery-title"><div class="section-head"><div><p class="eyebrow">The release contract</p><h2 id="delivery-title">Every delivery needs<br>an inspectable foundation.</h2></div><p>The planned package binds data to the version, checks, and permissions that give it meaning.</p></div>
<div class="evidence-table" role="table" aria-label="Proposed delivery contents"><div class="evidence-row table-head" role="row"><span role="columnheader">DELIVERABLE</span><span role="columnheader">PURPOSE</span><span role="columnheader">EXAMPLE PROFILE</span></div><div class="evidence-row" role="row"><h3 role="cell">Versioned records & assets</h3><p role="cell">Stable schemas, group-aware splits, and linked assets.</p><span class="mono" role="cell">JSONL / CSV / Parquet / media*</span></div><div class="evidence-row" role="row"><h3 role="cell">Evaluation & coverage evidence</h3><p role="cell">What was checked, on which cases, with what limits.</p><span class="mono" role="cell">Reports + evidence references</span></div><div class="evidence-row" role="row"><h3 role="cell">Provenance & use constraints</h3><p role="cell">Source lineage, permitted purposes, and exclusions.</p><span class="mono" role="cell">Manifest + usage profile</span></div><div class="evidence-row" role="row"><h3 role="cell">Release & export manifest</h3><p role="cell">Integrity references and versioned consumption guidance.</p><span class="mono" role="cell">Schema + file & asset map</span></div></div><p class="note">*Candidate export profiles, agreed per task and offered only after qualification. This is an illustrative contract; no exporter or runtime is implemented here.</p></section>
{faq()}{closing()}
'''

page(1,'Studio','studio',studio)
page(2,'Editorial','editorial',editorial)
page(3,'Evidence','evidence',evidence)
print('Built 3 local HTML/CSS/JS landing concepts.')
