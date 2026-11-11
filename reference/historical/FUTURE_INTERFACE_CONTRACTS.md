# 25. Training and compression: standardize now, launch later

## No dependency from data release

The Release A graph ends at DatasetRelease. It must work with training/compression packages absent from the runtime. A data release emits a stable optional event that a future learning service can consume, but no subscriber is required for data delivery.

Define a TrainingRequest, DatasetConsumptionProfile, TrainingRun, ModelEvaluation and ModelRelease as versioned future contracts. Provide sample fixtures and a no-execution compatibility checker now. This tests that the data can be read without scheduling GPUs or exposing an unimplemented product.

## Fields worth preserving now

Dataset releases need task type, schema, permitted training purposes, output/label semantics, source/derivation lineage, group-aware split manifest, evaluation limitations, length/media statistics, required preprocessing, export profile versions and known exclusions. Preference pairs, agent trajectories and multimodal links must not be flattened away by a text-only exporter.

A future TrainingRequest binds immutable dataset references, permitted purpose, candidate model requirements, resource authorization, training recipe, protected evaluation contract and intended deployment conditions. Adapters consume the canonical release through a DatasetConsumptionProfile rather than relying on a harness’s private files.

## Separate future lifecycle

Eligibility → compatible model shortlist → controlled adaptation experiments → held-out model evaluation → deployment-aware comparison → approved model/adapter export. Research findings are workload-specific and versioned. Lower parameter count is not itself compression success, and fine-tuning does not automatically reduce serving cost.

Training intent can influence Release A’s data requirements. Training execution and demonstrated improvement remain later. Do not make hidden student training a mandatory dependency of every data order. Optional external customer evidence can inform later research, with provenance and control limitations recorded.

## Independent launch gate

Before enabling training/compression: demonstrate end-to-end compatible consumption for each advertised task family; checkpoint/restart integrity; protected evaluation; model/provider/license compliance; measured quality and operating constraints; artifact portability; rollback/deletion limitations; and honest economics for the tested deployment.

Do not freeze a universal SFT/LoRA method for every modality. Standardize experiment lifecycle, artifacts, rights and evidence; specialize training backends by model/task. Release B’s public support matrix will be narrower than “every model” unless qualification proves otherwise.

# 26. Simulation and decisions: extension without scope leakage

## Reserve contracts, not a hidden second platform

Future simulation uses EnvironmentSpec, EpisodeManifest, ObservationActionSequence and SimulationEvidence records. These declare environment/version identity, initial conditions, actions, observations, timestamps, outcomes, stochastic settings, calibration and intended use. They can reuse SampleBundle and EvidenceRecord without making the initial data pipeline depend on a simulator.

A future SimulationAdapter exposes reset/step/observe or an equivalent batch episode contract, resource limits, checkpointing, determinism limits and safety constraints. The precise environment execution strategy remains a later product-design decision. Do not implement “generic simulation” now under the name of a data harness.

## Shared foundations

Identity, source permissions, artifacts, budgets, orchestration, evidence, approval, plugins and release semantics are reusable. Dynamics validity, environment calibration, physical plausibility, policy rewards and real-world transfer require specialized methods. A simulator state flag is not automatically evidence that a rendered observation makes the event perceptible.

## Decision API

The earlier Decision API product is deferred from Release A. Decision-oriented training records can exist in Tables/Time Series or Agents when qualified, but generating such data is not the same as operating a live decision service. Online decisions, action authorization and operational actuation need their own later serving and assurance contracts.

## Prevent future-service coupling

No Release A workflow imports future simulation or training packages. No database trigger assumes a model will be trained after a dataset release. No public success state requires a future consumer. Unknown event types are safely ignored or routed to a versioned handler; breaking schema changes fail closed rather than silently corrupting outputs.

Keep extension contracts minimal and motivated by actual current data fields. We are not trying to predict every robotics or RL API. Add new payload variants compatibly where possible and create new major schemas when meaning changes.

## Benefit of this decision

The company preserves its longer-term platform thesis while avoiding simultaneous scientific and operational commitments across data, training, model serving and simulation. This reduces the first delivery surface. It does not prove profitability or demand, which still require real customer outcomes.

# No-execution compatibility fixtures

Prepare at least these fixture classes during Release A: text supervised example; preference pair; observed tool-use trajectory; image/text pair with region references; video/text interval bundle; audio/transcript alignment; relational/time-series dataset; static 3D/recorded observation bundle.

A future-consumer checker should read each canonical release, resolve asset references, validate group/split semantics and report supported/unsupported transformation. It must not schedule training, fabricate metrics, or claim adapter compatibility with an untested model.

Future TrainingRequest binds dataset release(s), intended purpose, permitted model/license constraints, task/sequence/media requirements, resource ceiling, training-recipe identity, protected evaluation spec and artifact delivery constraints. Initial values are requirements, not a frozen winning student model.

Future SimulationEvidence must distinguish requested scenario, simulator state, observable outputs, verified events and real-world transfer evidence. Missing observations or untested physics are explicit limitations.
