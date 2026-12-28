# Magnetron

**Build better training data. Transfer more capability into smaller models.**

Magnetron is an open-source, evaluation-first platform for creating and improving high-quality synthetic datasets for AI systems. Its long-term mission is to make state-of-the-art AI capabilities practical and affordable: use capable teacher models, specialized generation harnesses, grounded evidence and independent evaluation to help smaller, task-specialized models approach the performance of top-tier models on the tasks that matter — while targeting lower hosting, inference and operational costs.

The project starts with the part that determines whether this ambition is achievable: **the data and the evidence behind it**.

[Why Magnetron](#why-magnetron) · [Who it is for](#who-it-is-for) · [How it works](#how-it-works) · [Harnesses](#seven-specialized-harness-families) · [Run locally](#run-locally) · [Roadmap](#roadmap) · [Contributing](#contributing)

> **Development status:** Working local application with bounded, authored workflows, reproducible verification records and an Apache 2.0 license. Real provider qualification, downstream model-training experiments and production deployment remain future work. Magnetron does not yet claim frontier-model parity or measured inference savings.

## Why Magnetron?

Imagine an AI team building a specialist assistant for a warehouse, a financial research team, a coding environment or an industrial workflow. A leading general-purpose model might handle the task well, but using it for every request can become expensive, slow or difficult to control at scale.

A smaller model is attractive. The hard question is not simply how to fine-tune it. It is **what should the model learn, from which examples, and how will we know whether it has actually learned the intended capability?**

Generating thousands of questions and answers from a powerful teacher is easy. Generating diverse, realistic, correct and instruction-aware training examples — with independent checks, difficult cases, meaningful coverage and reliable provenance — is a different engineering problem.

Magnetron was created to address that gap.

We want to make the process of building specialized AI systems more systematic:

- Use strong models and task-specific strategies to construct better training examples, rather than relying on a single prompt or generator.
- Design data around capabilities and realistic operating conditions, with coverage of difficult and failure-prone cases.
- Evaluate examples independently before scaling generation, and preserve the evidence needed to understand what passed, failed or remains unknown.
- Improve existing datasets through targeted interventions and controlled releases instead of repeatedly starting from scratch.
- Eventually, train and evaluate smaller models against stronger-model baselines on fresh tasks, measuring quality, cost, latency and deployment trade-offs.

The goal is not to replace every frontier model with a smaller model. It is to make **the right capability affordable for the right workload**. A small model that reliably handles a well-defined task can be more useful than a much larger model used indiscriminately. Whether that result is attainable must be measured, not assumed.

## Who it is for

Magnetron is being designed for teams that need task-specific AI capabilities but cannot rely on generic training datasets or indefinite frontier-model inference.

| Ideal customer / user | Problem | What Magnetron aims to enable |
| --- | --- | --- |
| **AI-native startups and product teams** | High model costs or inconsistent behavior on application-specific tasks | Custom datasets and evaluations for specialized, potentially lower-cost models |
| **ML engineers and applied AI teams** | Fine-tuning data is hard to create, validate and maintain | Versioned training/evaluation artifacts, quality gates and targeted dataset improvement |
| **Research labs and independent AI researchers** | Experiments need reproducible datasets, hard cases and defensible comparisons | Configurable evaluation contracts, provenance, controlled experiments and evidence |
| **Enterprise AI and domain teams** | Proprietary policies, complex documents and workflows are poorly covered by generic datasets | Permission-scoped source preparation, grounded examples, domain-specific criteria and review |
| **Agent and multimodal developers** | Static question-answer datasets cannot represent tool use, state transitions, visual or temporal behavior | Specialized task representations and modality-specific evaluation harnesses |

These are target users, not a claim of existing customers or commercial adoption.

## How it works

Magnetron is designed around a research-to-release lifecycle. Users define the outcomes and acceptance requirements; the internal harnesses orchestrate how to construct, evaluate and improve the data.

```mermaid
flowchart LR
    A["Capability brief and authorized sources"] --> B["Task distribution and evaluation design"]
    B --> C["Research and generation recipes"]
    C --> D["Representative samples"]
    D --> E["Independent checks and human review"]
    E --> F["Controlled dataset production"]
    F --> G["Release recheck and versioned dataset"]
    G --> H["Small-model training and downstream evaluation"]
    H -. "Future: measured feedback" .-> B
    E -. "Repair or revise" .-> C
```

Training and downstream evaluation in the final stage describe the intended research direction, not an integrated training runtime available today.

### 1. Describe the capability

Specify the intended task, input and output contracts, source scope, constraints, coverage requirements, hard failure conditions and export format. For training use cases, define what the eventual model will actually observe at inference time; avoid leaking target-only clues into examples.

### 2. Research before generating at scale

Explore candidate generation approaches, prompt programs, model combinations, task distributions and specialist skills. Establish evaluation obligations and calibrate checks against known positive, negative and missing-evidence cases before scaling.

The current implementation rehearses this workflow with local authored recipes and bounded fixture adapters. The planned live research layer will compare eligible provider routes under explicit budgets and measured qualification.

### 3. Generate and evaluate independently

The generation process does not control its own release criteria. Dedicated evaluation steps inspect structure, behavior, source support and applicable modality-specific evidence. Missing evidence remains unknown or held, not silently treated as a pass.

### 4. Review, produce and release

Inspect representative examples, accept or reject directions, approve bounded production separately, and independently recheck the exact candidate before delivery. Checkpoints preserve their history, provenance and visible evaluation evidence.

### 5. Improve data continuously

Import or reopen a dataset, diagnose coverage and quality gaps, propose targeted edits/additions/removals/quarantine, review the proposed interventions, and create another immutable checkpoint after audit. Protected evaluation sets are separated from diagnosis and generation.

## Seven specialized harness families

Building reliable reasoning data is not the same as building reliable video, agent or robotics data. Each family needs its own task representation, validators, evidence and qualification process.

| Harness family | Example target capabilities |
| --- | --- |
| **Language & Reasoning** | Domain question answering, structured extraction, calculations, constrained reasoning and multilingual instruction following |
| **Agents & Computer Use** | Tool selection, state transitions, coding tasks, bounded execution and workflow recovery |
| **Images** | Image understanding, editing, structured visual tasks and image–text alignment |
| **Video** | Temporal reasoning, event sequences, frame-level evidence and video–text alignment |
| **Audio & Speech** | Speech transcription, signal analysis, speaker/time annotations and audio-language tasks |
| **Tables & Time Series** | Relational constraints, point-in-time correctness, temporal dependencies and distribution-aware tasks |
| **Robotics & 3D** | Spatial relationships, transforms, action representations, fit and projection checks |

All seven families have local authored workflow contracts, including four bounded paths per family. This is an engineering foundation, not qualification of unrestricted real-world tasks. Audio's full local workflow remains held where acoustic correctness is unavailable; simulation, unrestricted judgments and scientific validation are not supplied by fixtures.

See the [local seven-family readiness record](docs/LOCAL_CLOSURE_READINESS.md), [semantic workflow matrix](docs/SEMANTIC_WORKFLOW_READINESS.md) and [qualification boundaries](docs/LIVE_INTEGRATION_APPROVALS.md) for actual scope.

## What is implemented today

| Component | Local implementation |
| --- | --- |
| **Dataset creation** | Versioned requirements, source/context preparation, bounded task graph, initial samples, separate approvals, review and portable exports |
| **Dataset improvement** | Row-level diagnosis, targeted interventions, protected controls, resumable audits and immutable child checkpoints |
| **Document ingestion and grounded context** | Isolated PDF, DOCX and supported structured-text ingestion; original-file integrity, page/section provenance, reviewed snapshots and bounded lexical retrieval |
| **Custom evaluation criteria** | Versioned declarative row and dataset checks with calibration controls, explicit activation, exact numeric handling and release rechecks |
| **Specialized evaluation** | Local media inspection, recorded-speech/reference metrics, constrained Python and JavaScript behavioral checks and typed reviewer observations |
| **Execution integrity** | Persisted tasks, finite attempts, scoped approvals, cancellation/recovery, version-bound artifacts and project isolation |
| **Evidence and tracking** | Review dashboards, JSON/JSONL/media bundles, checksum manifests and optional metadata-only local MLflow projection |

![Magnetron local review and delivery workspace](docs/evidence/local-closure/desktop-review-delivery.png)

*An actual local review-workflow capture using authored development fixtures, not a customer or production deployment.*

### Reproducible engineering evidence

The [offline hardening verification record](docs/OFFLINE_HARDENING_REVIEW.md) reports **466 local/container tests passed** with one Windows symlink-privilege skip, and **16 disposable PostgreSQL tests passed** at its recorded source cutoff. The frontend build, formatting checks, browser workflows and local snapshot/restore also passed in that recorded run.

These results establish scoped engineering behavior for the tested implementation. They do **not** establish model-learning gains, scientific generalization, production security or end-to-end operational performance. Live model calls and deployment remain disabled.

## Architecture

Magnetron separates scientific workflow decisions from the platform controls that enforce permissions, budgets and releases.

```text
React / TypeScript workspace
            |
     FastAPI control API
            |
   Typed workflow contracts
            |
   +--------+---------+----------+-----------+
   |        |         |          |           |
Context   Planner   Generator  Evaluator  Release checks
   |        |         |          |           |
   +--------+---------+----------+-----------+
            |
  Scoped state, artifacts, provenance and receipts
            |
  Immutable checkpoints + portable review exports
```

The local implementation uses Python, FastAPI, Pydantic, TypeScript, React, Vite, SQLite or disposable PostgreSQL, constrained OCI evaluation/document workers and an optional MLflow adapter. The planned hosted composition uses replaceable identity, storage, dispatch and external-model adapters. No cloud deployment, external inference or training service is activated by the local setup.

For the design decisions, see [current decisions](02_CURRENT_DECISIONS.md), [agent coordination](docs/AGENT_COORDINATION.md) and [live integration boundaries](docs/LIVE_INTEGRATION_APPROVALS.md).

## Run locally

The following PowerShell setup uses locked dependencies and the local fixture profile, without paid model or provider calls. It is intended for local development only.

Requirements: Python with `uv`, Node.js with npm, and PowerShell. Docker is optional for the isolated evaluation/document workers and disposable PostgreSQL checks.

From the repository root:

```powershell
uv venv .venv
uv pip sync apps/api/requirements.lock --python .venv\Scripts\python.exe --link-mode copy
Set-Location apps/web
npm.cmd ci --ignore-scripts
```

Start the API from a new terminal at the repository root:

```powershell
Set-Location apps/api
$env:MAGNETRON_LOCAL_DEMO='1'
..\..\.venv\Scripts\python.exe -m uvicorn magnetron.main:app --host 127.0.0.1 --port 8077
```

Start the frontend from another terminal at the repository root:

```powershell
Set-Location apps/web
npm.cmd run dev
```

Open [http://127.0.0.1:5187/](http://127.0.0.1:5187/). The web app proxies its API requests to the local service. Fixture identity is restricted to local development; do not publicly bind it or connect it to a remote business database.

### Explore the local workflow

1. Open or create a project and prepare its reviewed source/context snapshot.
2. Choose **Create dataset** and define a task family, requirements, sample quantity and criteria.
3. Authorize the fixture-only research workload and advance the bounded local tasks.
4. Review generated examples, evaluation evidence and any held or unknown obligations.
5. Separately approve fixture production and the exact release candidate.
6. Download a versioned review bundle, then open it in **Improvement** to diagnose and review a child checkpoint.

Fixture review bundles are not certified training-ready datasets, and fixture units are not actual prices. For the eight-row mechanical improvement example, use the **Support policy edge cases** project and load its authored fixture. See [the local operations guide](docs/LOCAL_OPERATIONS.md) for seven-family workflows, document parsing, custom verifiers, recovery and other operator commands.

### Configuration and local design preview

`config/development.json` defines the fictional development identity, fixture adapters and bounded execution policy. An optional absolute `MAGNETRON_PROFILE_FILE` selects a trusted profile. Project requirements cannot grant tool access, provider credentials or execution permissions. The production example intentionally fails its readiness preflight until genuine integrations and release evidence are available.

From `apps/api`:

```powershell
..\..\.venv\Scripts\python.exe -m magnetron.preflight ../../config/development.json
..\..\.venv\Scripts\python.exe -m magnetron.preflight ../../config/production.example.json
```

To inspect the design references from the repository root:

```powershell
python -m http.server 4173 --bind 127.0.0.1 --directory design
```

Open [http://127.0.0.1:4173/](http://127.0.0.1:4173/) for the local landing and app-flow references.

### Development commands

```powershell
# In apps/api
..\..\.venv\Scripts\python.exe -m pytest tests -q

# In apps/web
npm.cmd run build
npm.cmd run format:check

# From the repository root, with a local Docker engine
.\infra\local\verify-postgres.ps1
```

The optional local MLflow projection can be run from `apps/api` with:

```powershell
..\..\.venv\Scripts\python.exe -m magnetron.tracking --project PROJECT_ID
```

It exports allowlisted metadata only, not raw project inputs or targets. Consult [local operations](docs/LOCAL_OPERATIONS.md) and the [verification evidence](docs/OFFLINE_HARDENING_REVIEW.md) for prerequisites and the scope of each test.

## Repository map

| Directory | Responsibility |
| --- | --- |
| `apps/api/` | Backend, workflow contracts, harness logic, evaluators, persistence and API tests |
| `apps/web/` | React workspace, dataset creation/improvement and evidence review |
| `config/` | Development profiles, versioned policies and disabled model research candidates |
| `fixtures/` | Authored development cases and locally evaluated assets |
| `infra/` | Local container, evaluation, document and database tooling |
| `runtime_skill_templates/` | Reviewed starting points for task-specific runtime instructions |
| `docs/` | Architecture decisions, research plans, verification records and operating limits |

## Roadmap

The project is deliberately data- and evaluation-first. We want each stage to earn its claims through reproducible evidence.

- [x] Local dataset creation, improvement and review workflows
- [x] Seven-family authored contracts and bounded local evaluation paths
- [x] Reviewed document ingestion, context retrieval and custom verifier definitions
- [ ] Qualify actual model/recipe combinations on representative real tasks using fresh independent evaluation cases
- [ ] Expand semantic, domain-specific, multimedia and cross-modal evaluators with calibrated judgments
- [ ] Establish dependable live generation pipelines with measured cost per qualified example
- [ ] Develop export and training integrations for fine-tuning and capability transfer into smaller models
- [ ] Benchmark specialized models against stronger-model baselines using held-out datasets, measuring task quality, inference cost, latency and resource requirements
- [ ] Expand to controlled production operation with validated privacy, security, reliability and release processes

The ultimate research question is how much capability we can transfer into smaller models through better data, evaluation and training. We will publish and document evidence as experiments mature, including trade-offs and negative results. No roadmap item implies current availability.

Track the detailed [implementation checklist](docs/IMPLEMENTATION_CHECKLIST.md) and [qualification plan](docs/LIVE_INTEGRATION_APPROVALS.md).

## Contributing

Magnetron welcomes constructive contributions from AI engineers, model researchers, dataset specialists, domain experts and developers interested in reproducible AI systems.

Useful starting points include:

- New task representations, validation rules and difficult evaluation cases.
- Better generation or evaluation recipes, with reproducible baselines and clear limitations.
- Dataset import/export tools, provider adapters, documentation and local developer experience.
- Reproducible failure reports and regression tests for existing workflows.

Open an [issue](https://github.com/PrathmeshAdsod/Magnetron/issues) to discuss substantive changes before investing in a large implementation. For pull requests, describe the problem, the proposed change, its evidence and the tests you actually ran. Keep development fixtures clearly labeled; do not submit private data, credentials, protected evaluation cases or unlicensed artifacts. Preserve permission, budget, source and release boundaries.

Start with the [current architecture decisions](02_CURRENT_DECISIONS.md), [implementation checklist](docs/IMPLEMENTATION_CHECKLIST.md) and [local operations guide](docs/LOCAL_OPERATIONS.md).

## License

Magnetron-authored source code and documentation are available under the [Apache License, Version 2.0](LICENSE). Third-party dependencies, fonts, media and reference materials retain their own licenses and notices. See [source provenance](SOURCE_PROVENANCE.md), the [font license](apps/web/public/fonts/LICENSE.txt), [Geist](design/prototypes/assets/GEIST-LICENSE.txt) and [Lenis](design/prototypes/assets/LENIS-LICENSE.txt) notices, and local evaluation provenance for the [image](fixtures/local-evaluation/flower.provenance.json), [speech](fixtures/local-evaluation/speech.provenance.json) and [video](fixtures/local-evaluation/waterfall.provenance.json) fixtures for further details. No rights to third-party material or user-supplied data are granted beyond their respective terms.

---

**Magnetron is founded on a simple belief:** better AI does not always require a bigger model. It requires a deeper understanding of the capability, better training data, and honest evidence of what the resulting system can do.
