import { useEffect, useState } from "react";
import { api } from "./client";

type Part = {
  id: string;
  kind: string;
  role: string;
  text?: string;
  modality?: string;
};
type Case = {
  record: { id: string; family: string; parts: Part[] };
  control_limit: string;
  evaluations: Record<string, string>;
};
type Entry = {
  id: string;
  sequence: number;
  kind: string;
  digest: string;
  payload: {
    cases?: Case[];
    results?: {
      record_id: string;
      valid_result: string;
      corruption_result: string;
    }[];
    hypothesis?: string;
    state?: string;
    feedback?: string;
    interpretation?: string;
    limitations?: string;
  };
};
type State = {
  sequence: number;
  family: string;
  context: { ready: boolean; reason: string };
  control_limit: string;
  capability_qualified: false;
  records: Entry[];
};

function readable(value: string) {
  return value.replaceAll("_", " ");
}
function pretty(value: string) {
  try {
    return JSON.stringify(JSON.parse(value), null, 2);
  } catch {
    return value;
  }
}

export default function Research({
  projectId,
  role,
  onContext,
}: {
  projectId: string;
  role: string;
  onContext: () => void;
}) {
  const [state, setState] = useState<State | null>(null),
    [busy, setBusy] = useState(false),
    [error, setError] = useState("");
  const [complexity, setComplexity] = useState(2),
    [seed, setSeed] = useState(12),
    [consent, setConsent] = useState(false);
  const [feedback, setFeedback] = useState(""),
    [scope, setScope] = useState("project");
  const owner = role === "owner",
    editable = role !== "viewer";
  const base = `/projects/${projectId}/research`;
  async function refresh() {
    setState(await api<State>(base));
  }
  useEffect(() => {
    let active = true;
    setState(null);
    setError("");
    api<State>(base)
      .then((v) => {
        if (active) setState(v);
      })
      .catch((e) => {
        if (active) setError(e.message);
      });
    return () => {
      active = false;
    };
  }, [base]);
  async function act(path: string, body: unknown) {
    setBusy(true);
    setError("");
    try {
      await api(base + path, body);
      await refresh();
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  const controls = state?.records.find((r) => r.kind === "controls"),
    cases = controls?.payload.cases || [];
  const calibration = state?.records.find((r) => r.kind === "calibration");
  return (
    <div className="creation-flow research-flow">
      <div className="panel-heading">
        <div>
          <p className="eyebrow">Research before scale</p>
          <h2>Make the evidence visible.</h2>
          <p className="muted">
            Review the task, examine failures, and keep changes tied to their
            evidence.
          </p>
        </div>
        <span className="tag">Development · unqualified</span>
      </div>
      {error && (
        <div className="notice danger" role="alert">
          {error}
          <button
            className="button"
            disabled={busy}
            onClick={() => refresh().catch((e) => setError(e.message))}
          >
            Reload
          </button>
        </div>
      )}
      {!state && !error && <p role="status">Loading research evidence…</p>}
      {state && (
        <>
          <section className="panel">
            <div className="panel-heading">
              <div>
                <p className="eyebrow">{state.family}</p>
                <h3>Current evidence boundary</h3>
              </div>
              <span className="tag">Qualification pending</span>
            </div>
            <p>{state.control_limit}</p>
            <p className="muted">
              The reference cases below test specific local methods. They do not
              establish the full harness’s quality, real-world accuracy, privacy
              guarantees or downstream benefit.
            </p>
            <div className="notice">
              <span>
                {state.context.ready
                  ? "A reviewed context snapshot is available. Semantic support still needs evaluation."
                  : state.context.reason}
              </span>
              <button className="button" onClick={onContext}>
                Sources & context →
              </button>
            </div>
          </section>
          <details className="panel">
            <summary>Study history · {state.sequence} recorded events</summary>
            <div className="panel-heading">
              <div>
                <p className="eyebrow">Research ledger</p>
                <h3>
                  {state.records.length
                    ? "A traceable research record"
                    : "Start with the task and its evidence"}
                </h3>
              </div>
              <span className="tag">{state.sequence} recorded events</span>
            </div>
            {!state.records.length && (
              <p className="muted">
                Studies, sample checks and scoped feedback appear here as they
                are recorded. No live model experiment has run.
              </p>
            )}
            {state.records.slice(0, 12).map((entry) => (
              <div className="research-event" key={entry.id}>
                <div>
                  <strong>{readable(entry.kind)}</strong>
                  <span className="muted"> · revision {entry.sequence}</span>
                </div>
                <p>
                  {entry.payload.hypothesis ||
                    entry.payload.feedback ||
                    entry.payload.limitations ||
                    (entry.kind === "controls"
                      ? "Authored reference samples with explicit checks and remaining unknowns."
                      : readable(
                          entry.payload.state || "measured local fixture",
                        ))}
                </p>
              </div>
            ))}
          </details>
          {cases.length > 0 && (
            <section className="panel">
              <div className="panel-heading">
                <div>
                  <p className="eyebrow">Reference samples</p>
                  <h3>Inspect the input and its target.</h3>
                </div>
                <span className="tag">Authored development data</span>
              </div>
              {cases.map((item) => (
                <article className="research-case" key={item.record.id}>
                  <h4>{item.record.id}</h4>
                  {item.record.parts
                    .filter((p) => p.role === "learner_input")
                    .map((part) =>
                      part.kind === "text" ? (
                        <pre className="research-code" key={part.id}>
                          {pretty(part.text || "")}
                        </pre>
                      ) : (
                        <div className="research-media" key={part.id}>
                          {!owner ? (
                            <p className="muted">
                              Owner access is required for this development
                              artifact.
                            </p>
                          ) : part.modality === "image" ? (
                            <img
                              src={`/api${base}/${controls!.id}/assets/${item.record.id}/${part.id}`}
                              alt="Authored geometric diagram for this reference task"
                            />
                          ) : part.modality === "video" ? (
                            <video
                              controls
                              preload="metadata"
                              src={`/api${base}/${controls!.id}/assets/${item.record.id}/${part.id}`}
                              aria-label="Authored moving geometry reference"
                            />
                          ) : part.modality === "audio" ? (
                            <audio
                              controls
                              preload="metadata"
                              src={`/api${base}/${controls!.id}/assets/${item.record.id}/${part.id}`}
                              aria-label="Authored tone-event reference"
                            />
                          ) : (
                            <a
                              className="button"
                              href={`/api${base}/${controls!.id}/assets/${item.record.id}/${part.id}`}
                            >
                              Download structured observation
                            </a>
                          )}
                        </div>
                      ),
                    )}
                  <details>
                    <summary>Inspect the target</summary>
                    {item.record.parts
                      .filter((p) => p.role === "target")
                      .map((p) => (
                        <pre key={p.id} className="research-code">
                          {pretty(p.text || "")}
                        </pre>
                      ))}
                  </details>
                  <dl className="research-checks">
                    {Object.entries(item.evaluations).map(([name, result]) => (
                      <div key={name}>
                        <dt>{readable(name)}</dt>
                        <dd>
                          <span className="tag">{result}</span>
                        </dd>
                      </div>
                    ))}
                  </dl>
                </article>
              ))}
            </section>
          )}
          {calibration?.payload.results && (
            <section className="panel">
              <p className="eyebrow">Evaluator checks</p>
              <h3>Can the check detect a controlled error?</h3>
              <p className="muted">
                These deliberate corruptions test a narrow procedural checker.
                Natural errors, expert calibration and generalization remain
                separate work.
              </p>
              <div className="table-wrap">
                <table>
                  <thead>
                    <tr>
                      <th>Record</th>
                      <th>Original</th>
                      <th>Corrupted</th>
                    </tr>
                  </thead>
                  <tbody>
                    {calibration.payload.results.map((r) => (
                      <tr key={r.record_id}>
                        <td>{r.record_id}</td>
                        <td>{r.valid_result}</td>
                        <td>{r.corruption_result}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </section>
          )}
          <section className="panel">
            <p className="eyebrow">Scoped feedback</p>
            <h3>Describe what needs to change.</h3>
            <form
              onSubmit={async (e) => {
                e.preventDefault();
                if (!state) return;
                await act("/feedback", {
                  expected_sequence: state.sequence,
                  scope,
                  subject_id:
                    scope === "record"
                      ? cases[0]?.record.id
                      : scope === "category"
                        ? "authored-control"
                        : projectId,
                  feedback,
                  interpretation:
                    "Pending internal interpretation and customer scope review.",
                  proposed_intervention:
                    "No change applied; evaluate a targeted intervention before revising the recipe.",
                  confirmation_required: true,
                });
              }}
            >
              <label className="field">
                Applies to
                <select
                  value={scope}
                  onChange={(e) => setScope(e.target.value)}
                  disabled={!editable || busy}
                >
                  <option value="project">This project</option>
                  <option value="category">This reference category</option>
                  <option value="record" disabled={!cases.length}>
                    First visible record
                  </option>
                </select>
              </label>
              <label className="field">
                Feedback
                <textarea
                  minLength={10}
                  maxLength={2000}
                  required
                  value={feedback}
                  onChange={(e) => setFeedback(e.target.value)}
                  disabled={!editable || busy}
                  placeholder="Explain the issue and the outcome you need."
                />
              </label>
              <p className="muted">
                Recorded for review. Feedback does not automatically change an
                approved production policy.
              </p>
              <button
                className="button primary"
                disabled={!editable || busy || feedback.trim().length < 10}
              >
                {busy ? "Saving…" : "Record feedback"}
              </button>
            </form>
          </section>
          {owner && (
            <details className="panel development-controls">
              <summary>Development tools · authored examples only</summary>
              <p className="muted">
                Exercise the local research path using synthetic reference data.
                This does not call a model provider or authorize real
                production.
              </p>
              <div className="two-columns">
                <label className="field">
                  Control complexity
                  <select
                    value={complexity}
                    onChange={(e) => setComplexity(Number(e.target.value))}
                    disabled={busy}
                  >
                    {[1, 2, 3, 4].map((v) => (
                      <option key={v} value={v}>
                        {v}
                      </option>
                    ))}
                  </select>
                </label>
                <label className="field">
                  Reproducible seed
                  <input
                    type="number"
                    min={0}
                    max={999980}
                    value={seed}
                    onChange={(e) => setSeed(Number(e.target.value))}
                    disabled={busy}
                  />
                </label>
              </div>
              <label className="research-consent">
                <input
                  type="checkbox"
                  checked={consent}
                  onChange={(e) => setConsent(e.target.checked)}
                  disabled={busy}
                />
                Use only authorized Magnetron-authored fixture data; I
                understand these examples are unqualified.
              </label>
              <div className="research-actions">
                <button
                  className="button primary"
                  disabled={
                    busy ||
                    !consent ||
                    !state.context.ready ||
                    !Number.isInteger(seed) ||
                    seed < 0 ||
                    seed > 999980
                  }
                  onClick={() =>
                    act("/controls", {
                      expected_sequence: state.sequence,
                      complexity,
                      seed,
                      quantity: 1,
                      fixture_only: true,
                      rights_confirmed: true,
                    })
                  }
                >
                  {busy ? "Preparing…" : "Create authored sample"}
                </button>
                <button
                  className="button"
                  disabled={
                    busy || !controls || !consent || !state.context.ready
                  }
                  onClick={() =>
                    act("/calibration", {
                      expected_sequence: state.sequence,
                      controls_id: controls!.id,
                      fixture_only: true,
                      rights_confirmed: true,
                    })
                  }
                >
                  Check controlled errors
                </button>
              </div>
            </details>
          )}
          <p className="muted" role="status" aria-live="polite">
            {busy
              ? "Recording bounded local research…"
              : "Production policy unchanged. Scientific qualification pending."}
          </p>
        </>
      )}
    </div>
  );
}
