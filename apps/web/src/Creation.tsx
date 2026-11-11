import { useEffect, useRef, useState } from "react";
import { api } from "./client";
import type { Project, Row } from "./types";

type Spec = {
  id: string;
  sequence: number;
  digest: string;
  payload: {
    intended_input: string;
    intended_output: string;
    constraints: string;
    coverage: string[];
    quantity: number;
    export_format: "json" | "jsonl";
  };
};
type Workflow = {
  id: string;
  status: string;
  revision: number;
  spec_id: string;
  preview_digest: string | null;
  result_id: string | null;
  spec_digest: string;
  policy_digest: string;
};
type Operation = {
  id: string;
  workflow_id: string;
  phase: string;
  status: string;
  offset: number;
  quantity: number;
  issue: string | null;
};
type Budget = {
  id: string;
  workflow_id: string;
  phase: string;
  ceiling: number;
  reserved: number;
  spent: number;
  unit: string;
};
type CreationState = {
  context: { ready: boolean; reason: string };
  specs: Spec[];
  workflows: Workflow[];
  operations: Operation[];
  budgets: Budget[];
  policy: {
    batch_size: number;
    preview_size: number;
    maximum_fixture_rows: number;
    evaluator_version: string;
  };
  real_production_eligible: boolean;
};

export default function Creation({
  project,
  onUpdated,
  onInspect,
  onContext,
}: {
  project: Project;
  onUpdated: () => Promise<void>;
  onInspect: () => void;
  onContext: () => void;
}) {
  const [state, setState] = useState<CreationState | null>(null),
    [preview, setPreview] = useState<Row[]>([]),
    [error, setError] = useState(""),
    [notice, setNotice] = useState(""),
    [busy, setBusy] = useState(false),
    [editing, setEditing] = useState(false);
  const commandKeys = useRef(new Map<string, string>());
  const prefix = `/projects/${project.id}/creation`,
    spec = state?.specs[0],
    run = state?.workflows[0],
    operations =
      state?.operations.filter((o) => o.workflow_id === run?.id) || [],
    budgets = state?.budgets.filter((b) => b.workflow_id === run?.id) || [],
    next = operations.find((o) => o.status === "queued");
  const completed = operations
    .filter((o) => o.phase === "production" && o.status === "succeeded")
    .reduce((n, o) => n + o.quantity, 0);
  function admitFixture(path: string, body: unknown) {
    const intent = `${path}:${run?.id || "first"}:${JSON.stringify(body)}`;
    let key = commandKeys.current.get(intent);
    if (!key) {
      key = crypto.randomUUID();
      commandKeys.current.set(intent, key);
    }
    return api(path, body, key);
  }
  async function load() {
    const value = await api<CreationState>(prefix);
    setState(value);
    const current = value.workflows[0];
    if (current?.preview_digest) {
      const data = await api<{ rows: Row[] }>(
        `${prefix}/${current.id}/preview`,
      );
      setPreview(data.rows);
    } else setPreview([]);
  }
  useEffect(() => {
    setError("");
    setState(null);
    setPreview([]);
    load().catch((e) => setError(e.message));
  }, [project.id, project.revision]);
  async function perform(task: () => Promise<unknown>, message: string) {
    setBusy(true);
    setError("");
    try {
      await task();
      await load();
      await onUpdated();
      setNotice(message);
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  const statuses: Record<string, string> = {
    research_queued: "Research task queued",
    preview_ready: "Preview ready for direction review",
    direction_accepted: "Direction accepted · production not authorized",
    producing: "Fixture production in progress",
    release_review: "Execution complete · independent checks pending",
    released: "Fixture checkpoint delivered",
    held: "Held · reconciliation or review required",
    stale: "Requirement, context or policy changed · authorization stale",
    cancel_requested: "Cancellation requested · reconciling attempts",
    canceled: "Canceled · no unresolved fixture attempts",
  };
  if (!state)
    return (
      <section className="panel">
        <h2>
          {error
            ? "The creation view needs attention."
            : "Loading the creation workflow…"}
        </h2>
        {error && <p role="alert">{error}</p>}
      </section>
    );
  return (
    <div className="creation-flow">
      {error && (
        <div className="notice error" role="alert">
          {error}
          <button onClick={() => load().catch((e) => setError(e.message))}>
            Reload current state
          </button>
        </div>
      )}
      {notice && (
        <div className="notice" role="status">
          {notice}
        </div>
      )}
      <div className="flow-strip">
        <span className={!spec ? "current" : ""}>01 Define</span>
        <i />
        <span className={run?.status === "research_queued" ? "current" : ""}>
          02 Research
        </span>
        <i />
        <span
          className={
            ["preview_ready", "direction_accepted"].includes(run?.status || "")
              ? "current"
              : ""
          }
        >
          03 Review & authorize
        </span>
        <i />
        <span
          className={
            ["producing", "release_review", "released"].includes(
              run?.status || "",
            )
              ? "current"
              : ""
          }
        >
          04 Deliver
        </span>
      </div>
      <section className="panel subtle">
        <div className="panel-heading">
          <h2>Create from a clear requirement.</h2>
          <span className="tag">Local execution foundation</span>
        </div>
        <p>
          The workflow persists real requirements, approvals, reservations, task
          state and artifacts. The test provider returns authored policy
          examples, independent of your custom task wording. Semantic quality
          and fresh qualification are not measured. Real production stays
          blocked.
        </p>
        <p className="fine">
          Current development limits: {state.policy.maximum_fixture_rows} rows,
          batches of at most {state.policy.batch_size},{" "}
          {state.policy.preview_size} preview examples. Other harness families
          remain in the plan; only the language fixture executes here.
        </p>
      </section>
      <section className="panel margin-top">
        <div className="panel-heading">
          <h2>1. Version the requirement</h2>
          {spec && <span className="tag">Requirement v{spec.sequence}</span>}
        </div>
        {!spec || editing ? (
          <form
            key={spec?.id || "new"}
            onSubmit={(e) => {
              e.preventDefault();
              const f = new FormData(e.currentTarget);
              perform(async () => {
                await api(`${prefix}/specs`, {
                  expected_project_revision: project.revision,
                  intended_input: f.get("input"),
                  intended_output: f.get("output"),
                  constraints: f.get("constraints"),
                  quantity: Number(f.get("quantity")),
                  export_format: f.get("format"),
                  coverage: String(f.get("coverage"))
                    .split("\n")
                    .map((s) => s.trim())
                    .filter(Boolean),
                });
                setEditing(false);
              }, "New requirement version saved. Prior unfinished authorizations are stale; queued work is stopped.");
            }}
          >
            <div className="two-columns">
              <div>
                <label className="field">
                  What will the learner receive?
                  <textarea
                    name="input"
                    minLength={10}
                    maxLength={3000}
                    required
                    rows={3}
                    defaultValue={
                      spec?.payload.intended_input ||
                      "A customer support request and the authorized policy context."
                    }
                  />
                </label>
                <label className="field">
                  What should each target contain?
                  <textarea
                    name="output"
                    minLength={10}
                    maxLength={3000}
                    required
                    rows={3}
                    defaultValue={
                      spec?.payload.intended_output ||
                      "A grounded response that follows only the supplied policy."
                    }
                  />
                </label>
              </div>
              <div>
                <label className="field">
                  Mandatory constraints
                  <textarea
                    name="constraints"
                    minLength={10}
                    maxLength={3000}
                    required
                    rows={3}
                    defaultValue={
                      spec?.payload.constraints ||
                      "Do not invent exceptions, dates, refund approvals or missing context."
                    }
                  />
                </label>
                <label className="field">
                  Coverage slices · one per line
                  <textarea
                    name="coverage"
                    maxLength={3000}
                    required
                    rows={3}
                    defaultValue={
                      spec?.payload.coverage.join("\n") ||
                      "Policy boundaries\nMissing context\nEscalation"
                    }
                  />
                </label>
              </div>
            </div>
            <div className="creation-inline-fields">
              <label className="field">
                Target records
                <input
                  name="quantity"
                  type="number"
                  min="1"
                  max="10000"
                  required
                  defaultValue={spec?.payload.quantity}
                />
                <span className="field-hint">
                  Enter your quantity. The fixture runtime currently admits up
                  to {state.policy.maximum_fixture_rows} rows.
                </span>
              </label>
              <label className="field">
                Export format
                <select
                  name="format"
                  defaultValue={spec?.payload.export_format || "jsonl"}
                >
                  <option value="jsonl">JSONL</option>
                  <option value="json">JSON</option>
                </select>
              </label>
            </div>
            <div className="actions">
              <button className="button primary" disabled={busy} type="submit">
                Save requirement version →
              </button>
              {spec && (
                <button
                  className="button"
                  type="button"
                  onClick={() => setEditing(false)}
                >
                  Cancel edit
                </button>
              )}
            </div>
          </form>
        ) : (
          <>
            <dl className="details">
              <dt>Learner input</dt>
              <dd>{spec.payload.intended_input}</dd>
              <dt>Target</dt>
              <dd>{spec.payload.intended_output}</dd>
              <dt>Hard constraints</dt>
              <dd>{spec.payload.constraints}</dd>
              <dt>Deliverable</dt>
              <dd>
                {spec.payload.quantity} records ·{" "}
                {spec.payload.export_format.toUpperCase()} ·{" "}
                {spec.payload.coverage.join(", ")}
              </dd>
            </dl>
            <div className="digest">
              <span>SHA-256</span>
              <code>{spec.digest}</code>
            </div>
            <button
              className="button"
              style={{ marginTop: 20 }}
              disabled={busy}
              onClick={() => setEditing(true)}
            >
              Revise requirement
            </button>
            <p className="fine">
              A revision preserves history and invalidates unfinished work bound
              to an older version.
            </p>
          </>
        )}
      </section>
      {spec && !editing && (
        <>
          <section className="panel margin-top context-gate">
            <div>
              <p className="eyebrow">Before research</p>
              <h2>Prepare the evidence first.</h2>
              <p>{state.context.reason}</p>
              <p className="fine">
                Every new run binds a reviewed context snapshot. Missing, stale
                or revoked evidence blocks further work.
              </p>
            </div>
            <button className="button" onClick={onContext}>
              {state.context.ready
                ? "Inspect sources & context"
                : "Prepare sources & context"}{" "}
              →
            </button>
          </section>
          <section className="panel margin-top">
            <div className="panel-heading">
              <h2>2. Bound the research</h2>
              <span className="tag">Separate authorization</span>
            </div>
            {!run ||
            run.spec_id !== spec.id ||
            ["canceled", "stale", "released"].includes(run.status) ? (
              <form
                onSubmit={(e) => {
                  e.preventDefault();
                  const f = new FormData(e.currentTarget);
                  perform(
                    () =>
                      admitFixture(`${prefix}/research-authorizations`, {
                        spec_id: spec.id,
                        spec_digest: spec.digest,
                        ceiling: Number(f.get("ceiling")),
                        fixture_only: f.get("fixture") === "on",
                        rights_confirmed: f.get("rights") === "on",
                      }),
                    "Research intent, reservation and work event committed together. No live inference was called.",
                  );
                }}
              >
                <p>
                  Authorize only the current requirement and this fixture
                  preview. The fixture charges one test unit per row; these are
                  not currency, real provider prices or permission to spend
                  money.
                </p>
                <label className="field ceiling-field">
                  Research ceiling · fixture units
                  <input
                    name="ceiling"
                    type="number"
                    min={Math.min(
                      state.policy.preview_size,
                      spec.payload.quantity,
                    )}
                    max="1000000"
                    required
                  />
                  <span className="field-hint">
                    This preview uses{" "}
                    {Math.min(state.policy.preview_size, spec.payload.quantity)}{" "}
                    authored fixture rows.
                  </span>
                </label>
                <label className="check-label">
                  <input name="rights" type="checkbox" required />
                  Use only the local fixture generator; do not send context to
                  providers.
                </label>
                <label className="check-label">
                  <input name="fixture" type="checkbox" required />
                  Authorize this local fixture research scope only.
                </label>
                <button
                  className="button primary"
                  disabled={
                    busy ||
                    !state.context.ready ||
                    project.family !== "Language & Reasoning"
                  }
                  type="submit"
                >
                  Authorize fixture research →
                </button>
              </form>
            ) : (
              <p>
                {statuses[run.status] || run.status}. Research and production
                have different grants and budgets.
              </p>
            )}
          </section>
          {run && run.spec_id === spec.id && (
            <>
              <section className="panel margin-top">
                <div className="panel-heading">
                  <h2>3. Review direction, then authorize production</h2>
                  <span className="tag">
                    {statuses[run.status] || run.status}
                  </span>
                </div>
                {preview.length ? (
                  <>
                    <div className="creation-preview-list">
                      {preview.map((r) => (
                        <article key={r.id}>
                          <div className="panel-heading">
                            <strong className="mono">{r.id}</strong>
                            <span className="tag">{r.category}</span>
                          </div>
                          <p className="eyebrow">Learner input</p>
                          <p>{r.input}</p>
                          <p className="eyebrow">Authored target</p>
                          <p>{r.target}</p>
                        </article>
                      ))}
                    </div>
                    {run.status === "preview_ready" && (
                      <form
                        onSubmit={(e) => {
                          e.preventDefault();
                          perform(
                            () =>
                              api(`${prefix}/${run.id}/direction`, {
                                expected_revision: run.revision,
                                preview_digest: run.preview_digest,
                              }),
                            "Direction accepted. No production grant or production spending was created.",
                          );
                        }}
                      >
                        <label className="check-label">
                          <input type="checkbox" required />
                          Accept this fixture direction only. This is not
                          production approval or semantic qualification.
                        </label>
                        <button
                          className="button primary"
                          disabled={busy}
                          type="submit"
                        >
                          Accept preview direction →
                        </button>
                      </form>
                    )}
                    {run.status === "direction_accepted" && (
                      <form
                        onSubmit={(e) => {
                          e.preventDefault();
                          const f = new FormData(e.currentTarget);
                          perform(
                            () =>
                              admitFixture(
                                `${prefix}/${run.id}/production-authorizations`,
                                {
                                  expected_revision: run.revision,
                                  preview_digest: run.preview_digest,
                                  ceiling: Number(f.get("ceiling")),
                                  fixture_only: f.get("fixture") === "on",
                                  rights_confirmed: f.get("rights") === "on",
                                },
                              ),
                            "Separate fixture production scope authorized. Work is bounded by the frozen versions and ceiling.",
                          );
                        }}
                      >
                        <div className="inset-note">
                          Real production is unavailable: fresh semantic
                          qualification has not run. This authorization advances
                          only the development fixture controller.
                        </div>
                        <label className="field ceiling-field">
                          Production ceiling · fixture units
                          <input
                            name="ceiling"
                            type="number"
                            min={spec.payload.quantity}
                            max="1000000"
                            required
                          />
                          <span className="field-hint">
                            {spec.payload.quantity} target rows × 1 fixture
                            unit. Independent of the research ceiling.
                          </span>
                        </label>
                        <label className="check-label">
                          <input name="rights" type="checkbox" required />
                          Confirm included fixture use and the reviewed
                          requirement/preview versions.
                        </label>
                        <label className="check-label">
                          <input name="fixture" type="checkbox" required />
                          Authorize bounded fixture batches only; no real
                          spending.
                        </label>
                        <button
                          className="button primary"
                          disabled={busy}
                          type="submit"
                        >
                          Authorize fixture production →
                        </button>
                      </form>
                    )}
                  </>
                ) : (
                  <p>
                    The preview appears after the queued research task has been
                    processed. No timer pretends to complete it.
                  </p>
                )}
              </section>
              <section className="panel margin-top">
                <div className="panel-heading">
                  <h2>4. Track execution and delivery</h2>
                  <span className="tag">
                    {completed} / {spec.payload.quantity} fixture rows captured
                  </span>
                </div>
                <div className="creation-budget-grid">
                  {budgets.map((b) => (
                    <div className="creation-budget" key={b.id}>
                      <strong>
                        {b.phase === "research" ? "Research" : "Production"}{" "}
                        budget
                      </strong>
                      <dl>
                        <dt>Authorized ceiling</dt>
                        <dd>{b.ceiling}</dd>
                        <dt>Reserved exposure</dt>
                        <dd>{b.reserved}</dd>
                        <dt>Settled fixture units</dt>
                        <dd>{b.spent}</dd>
                        <dt>Available</dt>
                        <dd>{b.ceiling - b.reserved - b.spent}</dd>
                      </dl>
                    </div>
                  ))}
                </div>
                <div
                  className="creation-operations"
                  role="list"
                  aria-label="Durable work records"
                >
                  {operations.map((o) => (
                    <div className="event-row" key={o.id} role="listitem">
                      <span className="event-dot" />
                      <div>
                        <strong>
                          {o.phase === "research"
                            ? "Research preview"
                            : `Production rows ${o.offset + 1}–${o.offset + o.quantity}`}
                        </strong>
                        <small className="mono">
                          {o.id.slice(0, 12)}
                          {o.issue ? ` · ${o.issue}` : ""}
                        </small>
                      </div>
                      <span className="tag">{o.status}</span>
                    </div>
                  ))}
                </div>
                {run.result_id ? (
                  <div className="notice margin-top">
                    <strong>Fixture checkpoint created.</strong>
                    <p>
                      Artifacts, requirements and accounting are preserved.
                      Semantic quality, fresh qualification and downstream gains
                      remain unmeasured.
                    </p>
                    <button className="button" onClick={onInspect}>
                      Inspect checkpoints →
                    </button>
                  </div>
                ) : (
                  <p className="fine">
                    Duplicate delivery resumes this work record. Unknown
                    outcomes keep possible cost reserved; release is blocked
                    until reconciled. Captured fixture rows are not
                    scientifically qualified records.
                  </p>
                )}
                {!["released", "canceled"].includes(run.status) && (
                  <details className="integration-details">
                    <summary>Request cancellation</summary>
                    <form
                      onSubmit={(e) => {
                        e.preventDefault();
                        perform(
                          () =>
                            api(`${prefix}/${run.id}/cancel`, {
                              expected_revision: run.revision,
                            }),
                          "Cancellation recorded. In-flight or unknown outcomes must be reconciled; no refund is assumed.",
                        );
                      }}
                    >
                      <label className="check-label">
                        <input type="checkbox" required />
                        Stop new admission and reconcile existing attempts.
                        Charges already incurred are not refunded by this
                        request.
                      </label>
                      <button className="button" disabled={busy}>
                        Confirm cancellation request
                      </button>
                    </form>
                  </details>
                )}
              </section>
              <details className="development-controls margin-top">
                <summary>Development controls · local fake worker</summary>
                <p>
                  Outside the proposed customer interface. Each click processes
                  one durable task with no live provider. A deployed private
                  worker and Cloud Tasks dispatcher will replace this manual
                  trigger after qualification.
                </p>
                <div className="actions">
                  <button
                    className="button"
                    disabled={busy || !next}
                    onClick={() =>
                      next &&
                      perform(
                        () =>
                          api(`${prefix}/development/worker-step`, {
                            operation_id: next.id,
                          }),
                        "One bounded fixture task processed. Check the durable result and exposure above.",
                      )
                    }
                  >
                    Process next fixture task
                  </button>
                  <button
                    className="button"
                    disabled={busy || run.status !== "release_review"}
                    onClick={() =>
                      perform(
                        () =>
                          api(`${prefix}/${run.id}/fixture-release`, {
                            expected_revision: run.revision,
                          }),
                        "Independent fixture release checks passed; a checkpoint was created.",
                      )
                    }
                  >
                    Run final fixture release checks
                  </button>
                  <button
                    className="button"
                    disabled={busy}
                    onClick={() =>
                      perform(
                        () => api(`${prefix}/development/recover-expired`, {}),
                        "Expired claims were inspected. Possible submitted attempts remain unknown, with no automatic retry.",
                      )
                    }
                  >
                    Inspect expired claims
                  </button>
                </div>
                <p className="fine">
                  Unknown attempts stay held. This interface provides no action
                  to waive a gate, clear exposure arbitrarily or release real
                  production.
                </p>
              </details>
            </>
          )}
        </>
      )}
    </div>
  );
}
