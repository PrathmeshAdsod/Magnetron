import { useEffect, useRef, useState } from "react";
import { api } from "./client";
import type { Project } from "./types";

type Finding = { key: string; outcome: string; reason: string };
type AdditionalRequirement = {
  key: string;
  kind: string;
  description: string;
  verifier_key?: string | null;
};
type Preview = {
  record: {
    id: string;
    case_id: string;
    inputs: unknown;
    target: unknown;
    artifacts: Record<string, { media_type: string }>;
  };
  assessment: { gate?: string; checks?: Finding[] };
};
type Workflow = {
  id: string;
  revision: number;
  state: string;
  current: boolean;
  family: string;
  spec: {
    cases: string[];
    records_per_case: number;
    intended_input: string;
    intended_output: string;
    constraints: string;
    additional_requirements: AdditionalRequirement[];
  };
  preview: Preview[];
  preview_digest: string | null;
  preview_eligible: boolean;
  review_digest: string | null;
  result_id: string | null;
  progress: { cursor: number; total: number; lease_status: string };
  next_role: string | null;
  review: Record<string, unknown> | null;
  calibration: Record<
    string,
    {
      contract_pass: boolean;
      false_accepts: number;
      unresolved_controls: number;
    }
  >;
  decisions: {
    role: string;
    action: string;
    rationale: string;
    task_digest: string;
  }[];
  milestones: {
    percent: number;
    evaluated_records: number;
    requested: number;
    gate: string;
  }[];
  delivery: { record_count: number; protected_records_excluded: number } | null;
};
type Overview = {
  catalog: { id: string; title: string; support_envelope: string }[];
  context: { ready: boolean; reason: string };
  campaigns: { id: string; state: string }[];
};
const words = (v: string) => v.replaceAll("_", " ");
export default function DatasetWorkflow({
  project,
  role,
  onUpdated,
  onContext,
  onImprove,
}: {
  project: Project;
  role: string;
  onUpdated: () => Promise<void>;
  onContext: () => void;
  onImprove: () => void;
}) {
  const base = `/projects/${project.id}/dataset-workflows`;
  const [overview, setOverview] = useState<Overview | null>(null),
    [flow, setFlow] = useState<Workflow | null>(null),
    [busy, setBusy] = useState(false),
    [error, setError] = useState(""),
    [notice, setNotice] = useState("");
  const [consent, setConsent] = useState(false),
    [localScope, setLocalScope] = useState(false),
    [selected, setSelected] = useState<string[]>([]),
    [preservedRequirements, setPreservedRequirements] = useState<
      AdditionalRequirement[]
    >([]),
    [extra, setExtra] = useState(""),
    [extraKey, setExtraKey] = useState("custom_obligation"),
    [verifierKey, setVerifierKey] = useState(""),
    [extraKind, setExtraKind] = useState("custom_verifier");
  const [feedbackScope, setFeedbackScope] = useState("project");
  const [input, setInput] = useState(
      "Authorized observations and a clearly stated task under the selected local contract.",
    ),
    [output, setOutput] = useState(
      "A target supported by the supplied task evidence, with unresolved claims held.",
    ),
    [constraints, setConstraints] = useState(
      "Preserve coverage, source eligibility and protected groups. Never convert missing evidence into a pass.",
    );
  const stop = useRef(false),
    owner = role === "owner";
  useEffect(() => {
    let current = true;
    api<Overview>(base)
      .then(async (state) => {
        if (!current) return;
        setOverview(state);
        setSelected(state.catalog.map((c) => c.id));
        if (state.campaigns[0]) {
          const value = await api<Workflow>(`${base}/${state.campaigns[0].id}`);
          if (current) {
            setFlow(value);
            setSelected(value.spec.cases);
            setInput(value.spec.intended_input);
            setOutput(value.spec.intended_output);
            setConstraints(value.spec.constraints);
            const [first, ...remaining] = value.spec.additional_requirements;
            setExtra(first?.description ?? "");
            setExtraKey(first?.key ?? "custom_obligation");
            setVerifierKey(first?.verifier_key ?? "");
            setExtraKind(first?.kind ?? "custom_verifier");
            setPreservedRequirements(remaining);
          }
        }
      })
      .catch((e) => {
        if (current) setError((e as Error).message);
      });
    return () => {
      current = false;
      stop.current = true;
    };
  }, [base]);
  async function run(fn: () => Promise<void>) {
    setBusy(true);
    setError("");
    setNotice("");
    try {
      await fn();
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  async function refresh() {
    setOverview(await api<Overview>(base));
    if (flow) setFlow(await api<Workflow>(`${base}/${flow.id}`));
  }
  async function continueWork(single = false) {
    if (!flow) return;
    stop.current = false;
    let next = flow;
    for (
      let step = 0;
      step < (single ? 1 : 120) &&
      ["researching", "building", "release_checking"].includes(next.state) &&
      !stop.current;
      step++
    ) {
      next = await api<Workflow>(`${base}/${next.id}/step`, {
        expected_revision: next.revision,
      });
      setFlow(next);
    }
    setNotice(
      next.state === "released"
        ? "Local review delivery created. Scientific qualification remains separate."
        : ["researching", "building", "release_checking"].includes(next.state)
          ? "Paused between bounded tasks. Saved state can be resumed."
          : "Stage finished. Inspect the evidence and any unresolved holds.",
    );
    if (next.result_id) await onUpdated();
  }
  const active =
    flow &&
    ["researching", "building", "release_checking"].includes(flow.state);
  const closed =
    flow && ["canceled", "changes_requested", "released"].includes(flow.state);
  return (
    <div className="semantic-flow" aria-busy={busy}>
      <section className="semantic-intro">
        <div>
          <p className="eyebrow">Outcome → evidence → delivery</p>
          <h2>Create with the evidence in view.</h2>
          <p>
            The same customer journey spans all seven families. Each harness
            keeps its own task rules and evaluation boundary.
          </p>
        </div>
        <span className="tag">Local authored workflow</span>
      </section>
      <div className="notice">
        Live calls are off. These are authored development tasks. Customer
        approval, local consistency and scientific qualification remain
        separate.
      </div>
      {error && (
        <div className="error-box" role="alert">
          {error}
          <button
            className="button"
            disabled={busy}
            onClick={() => run(refresh)}
          >
            Refresh workflow state
          </button>
        </div>
      )}
      {notice && (
        <p className="notice" role="status">
          {notice}
        </p>
      )}
      {!overview && !error && (
        <section className="panel">
          <p>Loading the project workflow…</p>
        </section>
      )}
      {overview && !overview.context.ready && (
        <section className="panel">
          <h3>Prepare the sources first.</h3>
          <p>{overview.context.reason}</p>
          <button className="button primary" onClick={onContext}>
            Sources & context →
          </button>
        </section>
      )}
      {overview && (!flow || closed) && (
        <section className="panel">
          <p className="eyebrow">01 / Define the outcome</p>
          <h3>A brief that can be evaluated.</h3>
          {project.head ? (
            <p>
              A checkpoint is already preserved. Continue with{" "}
              <button className="button" onClick={onImprove}>
                Dataset improvement →
              </button>
            </p>
          ) : (
            <form
              onSubmit={(e) => {
                e.preventDefault();
                run(async () => {
                  const next = await api<Workflow>(
                    base,
                    {
                      expected_project_revision: project.revision,
                      intended_input: input,
                      intended_output: output,
                      constraints,
                      case_ids: selected,
                      records_per_case: 2,
                      additional_requirements: [
                        ...preservedRequirements,
                        ...(extra.trim()
                          ? [
                              {
                                key: extraKey,
                                kind: extraKind,
                                verifier_key:
                                  extraKind === "custom_verifier" &&
                                  verifierKey.trim()
                                    ? verifierKey.trim()
                                    : null,
                                description: extra,
                              },
                            ]
                          : []),
                      ],
                      fixture_only: true,
                      rights_confirmed: true,
                    },
                    `dataset-start-${crypto.randomUUID()}`,
                  );
                  setFlow(next);
                  await onUpdated();
                  setNotice(
                    "Brief and sources pinned. Internal tasks are queued; no provider was called.",
                  );
                });
              }}
            >
              <div className="semantic-annotation-form">
                <label className="field">
                  Legitimate consumer input
                  <textarea
                    value={input}
                    onChange={(e) => setInput(e.target.value)}
                    minLength={10}
                    maxLength={2000}
                    required
                  />
                </label>
                <label className="field">
                  Expected target semantics
                  <textarea
                    value={output}
                    onChange={(e) => setOutput(e.target.value)}
                    minLength={10}
                    maxLength={2000}
                    required
                  />
                </label>
                <label className="field">
                  Hard requirements
                  <textarea
                    value={constraints}
                    onChange={(e) => setConstraints(e.target.value)}
                    minLength={10}
                    maxLength={2000}
                    required
                  />
                </label>
              </div>
              <details className="semantic-import">
                <summary>Inspect the local task coverage</summary>
                <p className="fine">
                  All four paths are included by default. Choose a subset only
                  to test a narrower declared envelope; this does not qualify
                  the rest of the family.
                </p>
                {overview.catalog.map((c) => (
                  <label key={c.id} className="research-consent">
                    <input
                      type="checkbox"
                      checked={selected.includes(c.id)}
                      onChange={(e) =>
                        setSelected(
                          e.target.checked
                            ? [...selected, c.id]
                            : selected.filter((v) => v !== c.id),
                        )
                      }
                    />
                    <span>
                      <strong>{c.title}</strong>
                      <br />
                      {c.support_envelope}
                    </span>
                  </label>
                ))}
              </details>
              <details className="semantic-import">
                <summary>Additional or custom acceptance requirement</summary>
                <p className="fine">
                  A new obligation is held until its evaluator/evidence exists.
                  Describing a custom verifier does not install code or
                  authorize a tool.
                </p>
                {preservedRequirements.length > 0 && (
                  <p className="fine">
                    Preserved obligations from the reviewed brief:{" "}
                    {preservedRequirements
                      .map((item) => `${item.kind}: ${item.description}`)
                      .join("; ")}
                  </p>
                )}
                <label className="field">
                  Required evidence
                  <select
                    value={extraKind}
                    onChange={(e) => setExtraKind(e.target.value)}
                  >
                    <option value="custom_verifier">Custom verifier</option>
                    <option value="domain_expert">Domain expert</option>
                    <option value="semantic_judge">Semantic judge</option>
                    <option value="formal_privacy">
                      Formal privacy evidence
                    </option>
                    <option value="physical_evidence">Physical evidence</option>
                    <option value="cross_modal">Cross-modal alignment</option>
                  </select>
                </label>
                {extraKind === "custom_verifier" && (
                  <label className="field">
                    Reviewed verifier key (optional)
                    <input
                      value={verifierKey}
                      onChange={(e) => setVerifierKey(e.target.value)}
                      pattern="[a-z][a-z0-9_]{1,29}"
                      maxLength={30}
                    />
                    <small>
                      Create and explicitly activate criteria in Sources &
                      context. Only applicable row rules can satisfy this local
                      obligation; other evidence types remain separate.
                    </small>
                  </label>
                )}
                <label className="field">
                  Additional requirement
                  <textarea
                    value={extra}
                    onChange={(e) => setExtra(e.target.value)}
                    minLength={15}
                    maxLength={1000}
                  />
                </label>
              </details>
              <label className="research-consent">
                <input
                  type="checkbox"
                  checked={consent}
                  onChange={(e) => setConsent(e.target.checked)}
                />
                I authorize local fixture processing and understand these tasks
                do not establish the requested real-world capability.
              </label>
              <button
                className="button primary"
                disabled={
                  busy ||
                  !owner ||
                  !consent ||
                  !overview.context.ready ||
                  !selected.length
                }
              >
                Start local research →
              </button>
            </form>
          )}
        </section>
      )}
      {flow && (
        <>
          <section className="panel">
            <div className="panel-heading">
              <div>
                <p className="eyebrow">02 / Internal research & evaluation</p>
                <h3>{words(flow.state)}</h3>
              </div>
              <span className="tag">{flow.family}</span>
            </div>
            {!flow.current && (
              <p className="notice">
                The brief, source snapshot, implementation or owner authority
                changed. This workflow cannot admit work or release under the
                old approval.
              </p>
            )}
            <p role="status">
              {flow.progress.cursor} / {flow.progress.total} tasks finished
              {flow.next_role ? ` · next: ${words(flow.next_role)}` : ""}. Zero
              scientifically qualified records.
            </p>
            <progress
              max={flow.progress.total || 1}
              value={flow.progress.cursor}
              aria-label="Completed internal tasks"
            />
            <div className="research-actions">
              {active && (
                <>
                  <button
                    className="button primary"
                    disabled={busy || !owner || !flow.current}
                    onClick={() => run(() => continueWork())}
                  >
                    Continue local workflow
                  </button>
                  <button
                    className="button"
                    disabled={busy || !owner || !flow.current}
                    onClick={() => run(() => continueWork(true))}
                  >
                    Process one bounded task
                  </button>
                  {busy && (
                    <button
                      className="button"
                      onClick={() => {
                        stop.current = true;
                      }}
                    >
                      Pause after current task
                    </button>
                  )}
                </>
              )}
              <button
                className="button"
                disabled={busy}
                onClick={() => run(refresh)}
              >
                Refresh results
              </button>
              {!closed && (
                <button
                  className="button"
                  disabled={busy || !owner}
                  onClick={() =>
                    run(async () => {
                      setFlow(
                        await api<Workflow>(`${base}/${flow.id}/cancel`, {
                          expected_revision: flow.revision,
                        }),
                      );
                      setNotice(
                        "Admissions canceled. Late task output cannot apply.",
                      );
                    })
                  }
                >
                  Cancel workflow
                </button>
              )}
              {["running", "held"].includes(flow.progress.lease_status) && (
                <button
                  className="button"
                  disabled={busy || !owner}
                  onClick={() =>
                    run(async () =>
                      setFlow(
                        await api<Workflow>(`${base}/${flow.id}/recover`, {
                          expected_revision: flow.revision,
                        }),
                      ),
                    )
                  }
                >
                  Recover held / expired task
                </button>
              )}
            </div>
            <details className="semantic-import">
              <summary>How internal roles decide and hand off</summary>
              <p>
                Planner → control calibration → generator → evaluator → owner
                direction review → local batches → independent release checker.
                Generation hands over an immutable candidate; it cannot score
                itself or authorize production. Protected references belong to
                the release checker. Each task gets its project, version and
                minimum input references.
              </p>
              <p className="fine">
                This local run uses compiled fixture workers. Model agents are
                not connected. Skills and source text cannot expand permissions,
                budgets, task depth or release authority.
              </p>
              <ol
                className="agent-decisions"
                tabIndex={0}
                aria-label="Internal role decision history"
              >
                {flow.decisions.map((d, i) => (
                  <li key={`${d.task_digest}-${i}`}>
                    <strong>
                      {words(d.role)} · {d.action}
                    </strong>
                    <p>{d.rationale}</p>
                  </li>
                ))}
              </ol>
            </details>
            <details className="semantic-import">
              <summary>Evaluator control results</summary>
              <div className="semantic-case-grid">
                {Object.entries(flow.calibration).map(([caseId, c]) => (
                  <article key={caseId}>
                    <strong>{caseId}</strong>
                    <p>
                      {c.contract_pass
                        ? "Local control contract matched"
                        : "Controls need repair"}
                    </p>
                    <p>
                      {c.false_accepts} false accepts · {c.unresolved_controls}{" "}
                      unresolved controls.
                    </p>
                    <small>
                      Authored controls; no expert/natural-error calibration.
                    </small>
                  </article>
                ))}
              </div>
            </details>
          </section>
          {flow.preview.length > 0 && (
            <section className="panel">
              <p className="eyebrow">03 / Inspect and give feedback</p>
              <h3>Representative task preview.</h3>
              <p>
                These examples come from the declared authored construction
                method. Unknown checks remain visible.
              </p>
              <div className="semantic-case-grid">
                {flow.preview.map((p) => (
                  <article key={p.record.id}>
                    <div className="panel-heading">
                      <strong>{p.record.case_id}</strong>
                      <span className="tag">
                        {p.assessment.gate ?? "awaiting evaluation"}
                      </span>
                    </div>
                    <div className="semantic-media">
                      {Object.entries(p.record.artifacts).map(([name, ref]) => {
                        const src = `/api${base}/${flow.id}/preview/${p.record.id}/assets/${name}`;
                        return (
                          <figure key={name}>
                            {ref.media_type.startsWith("image/") ? (
                              <img
                                src={src}
                                alt={`Authored ${p.record.case_id} ${name} observation`}
                              />
                            ) : ref.media_type.startsWith("video/") ? (
                              <video src={src} controls preload="metadata" />
                            ) : ref.media_type.startsWith("audio/") ? (
                              <audio src={src} controls preload="metadata" />
                            ) : (
                              <a href={src}>Inspect {name}</a>
                            )}
                            <figcaption>
                              {name} · authored observation; qualification
                              remains separate
                            </figcaption>
                          </figure>
                        );
                      })}
                    </div>
                    <details>
                      <summary>Inspect input and target</summary>
                      <pre className="payload">
                        {JSON.stringify(
                          { input: p.record.inputs, target: p.record.target },
                          null,
                          2,
                        )}
                      </pre>
                    </details>
                    {!p.assessment.checks && (
                      <p className="fine">
                        Candidate received. The separate evaluator has not
                        returned its checks yet.
                      </p>
                    )}
                    <ul>
                      {(p.assessment.checks ?? []).map((c) => (
                        <li key={c.key}>
                          <strong>{c.outcome}</strong> · {words(c.key)}
                          <p className="fine">{c.reason}</p>
                        </li>
                      ))}
                    </ul>
                  </article>
                ))}
              </div>
              {["preview_ready", "preview_held", "direction_accepted"].includes(
                flow.state,
              ) && (
                <details className="semantic-import">
                  <summary>Request a scoped change</summary>
                  <form
                    onSubmit={(e) => {
                      e.preventDefault();
                      const data = new FormData(e.currentTarget);
                      run(async () =>
                        setFlow(
                          await api<Workflow>(`${base}/${flow.id}/feedback`, {
                            expected_revision: flow.revision,
                            scope: data.get("scope"),
                            subject_id: data.get("subject"),
                            feedback: data.get("feedback"),
                            interpretation: data.get("interpretation"),
                          }),
                        ),
                      );
                    }}
                  >
                    <label className="field">
                      Feedback scope
                      <select
                        name="scope"
                        value={feedbackScope}
                        onChange={(e) => setFeedbackScope(e.target.value)}
                      >
                        <option value="project">Project</option>
                        <option value="category">Category</option>
                        <option value="record">Record</option>
                      </select>
                    </label>
                    <label className="field">
                      Applies to
                      <select name="subject" key={feedbackScope}>
                        {feedbackScope === "project" ? (
                          <option value={project.id}>{project.title}</option>
                        ) : feedbackScope === "category" ? (
                          flow.spec.cases.map((id) => (
                            <option key={id} value={id}>
                              {id} task category
                            </option>
                          ))
                        ) : (
                          flow.preview.map((p, i) => (
                            <option key={p.record.id} value={p.record.id}>
                              Example {i + 1} · {p.record.case_id}
                            </option>
                          ))
                        )}
                      </select>
                    </label>
                    <label className="field">
                      Requested change
                      <textarea
                        name="feedback"
                        minLength={15}
                        maxLength={2000}
                        required
                      />
                    </label>
                    <label className="field">
                      Interpretation to preserve
                      <textarea
                        name="interpretation"
                        minLength={15}
                        maxLength={2000}
                        required
                      />
                    </label>
                    <button className="button" disabled={busy || !owner}>
                      Save feedback and invalidate direction
                    </button>
                  </form>
                </details>
              )}
              {["preview_ready", "preview_held"].includes(flow.state) && (
                <button
                  className="button"
                  disabled={busy || !owner || !flow.current}
                  onClick={() =>
                    run(async () => {
                      setFlow(
                        await api<Workflow>(`${base}/${flow.id}/direction`, {
                          expected_revision: flow.revision,
                          preview_digest: flow.preview_digest,
                          acknowledge_fixture_limits: true,
                        }),
                      );
                      setNotice(
                        "Direction recorded. No real production authorization was created.",
                      );
                    })
                  }
                >
                  Accept local direction only
                </button>
              )}
              <p>
                <a href={`/api${base}/${flow.id}/bundle`}>
                  Download diagnostic / delivery bundle
                </a>
              </p>
            </section>
          )}
          {flow.state === "direction_accepted" && (
            <section className="panel">
              <p className="eyebrow">04 / Separate local build scope</p>
              <h3>
                {flow.preview_eligible
                  ? "Build fresh local candidates."
                  : "Evaluator holds prevent candidate batches."}
              </h3>
              <p>
                Preview acceptance does not authorize production. The local
                build produces{" "}
                {flow.spec.cases.length * flow.spec.records_per_case} candidate
                records plus separate protected authored controls; it does not
                establish independent real-world qualification.
              </p>
              <label className="research-consent">
                <input
                  type="checkbox"
                  checked={localScope}
                  onChange={(e) => setLocalScope(e.target.checked)}
                />
                I authorize these bounded fixture batches only. No real model,
                spending or production grant.
              </label>
              <button
                className="button primary"
                disabled={
                  busy ||
                  !owner ||
                  !flow.current ||
                  !flow.preview_eligible ||
                  !localScope
                }
                onClick={() =>
                  run(async () =>
                    setFlow(
                      await api<Workflow>(
                        `${base}/${flow.id}/local-build`,
                        {
                          expected_revision: flow.revision,
                          preview_digest: flow.preview_digest,
                          acknowledge_fixture_limits: true,
                          fixture_only: true,
                          local_record_ceiling:
                            flow.spec.cases.length * flow.spec.records_per_case,
                        },
                        `dataset-build-${flow.id}`,
                      ),
                    ),
                  )
                }
              >
                Build local candidates →
              </button>
            </section>
          )}
          {flow.review && (
            <section className="panel">
              <p className="eyebrow">
                05 / Fresh audit and independent release
              </p>
              <h3>Evidence for this exact candidate.</h3>
              <pre className="payload">
                {JSON.stringify(flow.review, null, 2)}
              </pre>
              <p className="fine">
                Qualification and sealed records are excluded from download. The
                sealed population is stored without evaluation. A review
                delivery remains unqualified.
              </p>
              {flow.state === "release_review" && (
                <button
                  className="button primary"
                  disabled={busy || !owner || !flow.current}
                  onClick={() =>
                    run(async () =>
                      setFlow(
                        await api<Workflow>(
                          `${base}/${flow.id}/local-release`,
                          {
                            expected_revision: flow.revision,
                            review_digest: flow.review_digest,
                            fixture_only: true,
                          },
                          `dataset-release-${flow.id}`,
                        ),
                      ),
                    )
                  }
                >
                  Approve independent local release checks
                </button>
              )}
            </section>
          )}
          {flow.state === "released" && (
            <section className="panel">
              <p className="eyebrow">06 / Review delivery</p>
              <h3>A preserved dataset and its evidence.</h3>
              <p>
                {flow.delivery?.record_count} review records ·{" "}
                {flow.delivery?.protected_records_excluded} protected records
                excluded. Original observations, JSONL, checksums, rights
                references and limitations travel together.
              </p>
              <div className="research-actions">
                <a
                  className="button primary"
                  href={`/api${base}/${flow.id}/bundle`}
                >
                  Download local review ZIP
                </a>
                <button className="button" onClick={onImprove}>
                  Improve this checkpoint →
                </button>
              </div>
            </section>
          )}
        </>
      )}
    </div>
  );
}
