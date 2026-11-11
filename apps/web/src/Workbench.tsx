import { useEffect, useRef, useState } from "react";
import { api } from "./client";
import type { Project } from "./types";
import SourceAnnotation from "./SourceAnnotation";
import LocalEvaluation from "./LocalEvaluation";

type RecordData = {
  id: string;
  case_id: string;
  partition: string;
  inputs: Record<string, unknown>;
  target: Record<string, unknown>;
  quarantined: boolean;
  artifacts: Record<string, { media_type: string }>;
  evidence_needs: { key: string; claim: string }[];
};
type Assessment = {
  record_digest: string;
  gate: string;
  checks: { key: string; outcome: string; reason: string }[];
};
type DataPage = {
  records: { record: RecordData; assessment: Assessment }[];
  protected_count: number;
  visible_count: number;
  offset: number;
};
type Catalog = { id: string; title: string; support_envelope: string };
type Overview = {
  catalog: Catalog[];
  checkpoint: {
    id: string;
    digest: string;
    sequence: number;
    row_count: number;
    authored_controls_available?: boolean;
  } | null;
  studies: { id: string; state: string }[];
};
type Proposal = {
  id: string;
  kind: string;
  row_id: string;
  reason: string;
  after: { target: Record<string, unknown> } | null;
};
type Study = {
  id: string;
  revision: number;
  state: string;
  base_id: string;
  proposals: Proposal[];
  decisions: Record<string, string>;
  approved: boolean;
  result_id: string | null;
  report: {
    diagnosis_count: number;
    total_records: number;
    protected_records: number;
    coverage_cases: string[];
    objective: string;
  };
  checks: null | {
    local_pass: boolean;
    candidate_digest: string;
    pass: number;
    fail: number;
    hold: number;
    duplicates: number;
    quarantined: number;
    quarantined_unknown?: number;
    coverage_pass_counts: Record<string, number>;
    protected_audit: Record<string, number>;
    exact_audit_input_overlap: number;
  };
  job: null | {
    id: string;
    stage: string;
    cursor: number;
    total: number;
    status: string;
  };
};
type InputProgram = {
  context: {
    snapshot_id?: string;
    chunks: {
      chunk_id: string;
      source_id: string;
      source_digest: string;
      text: string;
      source_title: string;
    }[];
  };
  learner: unknown;
};
const pretty = (value: unknown) => JSON.stringify(value, null, 2);
const words = (value: string) => value.replaceAll("_", " ");

export default function Workbench({
  project,
  role,
  onContext,
  onUpdated,
}: {
  project: Project;
  role: string;
  onContext: () => void;
  onUpdated: () => Promise<void>;
}) {
  const base = `/projects/${project.id}/workbench`;
  const [overview, setOverview] = useState<Overview | null>(null),
    [page, setPage] = useState<DataPage | null>(null),
    [study, setStudy] = useState<Study | null>(null);
  const [busy, setBusy] = useState(false),
    [error, setError] = useState(""),
    [notice, setNotice] = useState(""),
    [consent, setConsent] = useState(false),
    [limits, setLimits] = useState(false);
  const [selected, setSelected] = useState(""),
    [objective, setObjective] = useState(
      "Repair supported semantic errors, preserve difficult coverage, and retain evidence for every changed record.",
    ),
    [sampleLimit, setSampleLimit] = useState(100);
  const [importText, setImportText] = useState(""),
    [program, setProgram] = useState<InputProgram | null>(null);
  const stop = useRef(false);
  const [freshSeed, setFreshSeed] = useState(4500),
    [freshConsent, setFreshConsent] = useState(false);
  const owner = role === "owner",
    editable = role !== "viewer";
  const cp = overview?.checkpoint;
  const active =
    page?.records.find((v) => v.record.id === selected) || page?.records[0];
  const historical = Boolean(study && cp && study.base_id !== cp.id);
  const locked =
    study?.state === "released" || study?.state === "canceled" || historical;

  async function refresh() {
    const state = await api<Overview>(base);
    setOverview(state);
    if (state.checkpoint && owner) {
      const records = await api<DataPage>(
        `${base}/checkpoints/${state.checkpoint.id}/records`,
      );
      setPage(records);
    } else setPage(null);
    return state;
  }
  useEffect(() => {
    let current = true;
    api<Overview>(base)
      .then(async (state) => {
        if (!current) return;
        setOverview(state);
        if (state.checkpoint && owner) {
          const records = await api<DataPage>(
            `${base}/checkpoints/${state.checkpoint.id}/records`,
          );
          if (current) setPage(records);
        }
        if (state.studies[0] && editable) {
          const run = await api<Study>(
            `${base}/studies/${state.studies[0].id}`,
          );
          if (current) setStudy(run);
        }
      })
      .catch((e) => {
        if (current) setError(e.message);
      });
    return () => {
      current = false;
      stop.current = true;
    };
  }, [base, owner, editable]);

  async function action(work: () => Promise<void>) {
    setBusy(true);
    setError("");
    setNotice("");
    try {
      await work();
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  async function runJob(run: Study) {
    stop.current = false;
    setStudy(run);
    for (
      let batch = 0;
      batch < 50 && run.job?.status === "queued" && !stop.current;
      batch++
    ) {
      run = await api<Study>(`${base}/studies/${run.id}/jobs/step`, {
        expected_revision: run.revision,
      });
      setStudy(run);
    }
    setNotice(
      run.job?.status === "complete"
        ? "Evaluation finished. Results and limitations are recorded."
        : "Local worker stopped after a bounded batch. The saved job can be resumed.",
    );
    if (run.result_id) {
      await refresh();
      await onUpdated();
    }
  }
  if (!overview && !error)
    return (
      <section className="panel">
        <h2>Preparing the dataset workflow…</h2>
      </section>
    );

  return (
    <div className="semantic-flow" aria-busy={busy}>
      <section className="semantic-intro">
        <div>
          <p className="eyebrow">Understand. Repair. Verify.</p>
          <h2>A stronger next checkpoint.</h2>
          <p>
            Inspect the task and its evidence, review precise interventions,
            then test the whole candidate without rewriting the original.
          </p>
        </div>
        <span className="tag">Local contracts · unqualified</span>
      </section>
      {error && (
        <div className="error-box" role="alert">
          {error}
          <button
            className="button"
            onClick={() =>
              action(async () => {
                await refresh();
                if (study)
                  setStudy(await api<Study>(`${base}/studies/${study.id}`));
              })
            }
            disabled={busy}
          >
            Reload current state
          </button>
        </div>
      )}
      <section className="panel semantic-boundary">
        <div>
          <p className="eyebrow">{project.family}</p>
          <h3>The evidence defines the boundary.</h3>
          <p>
            Structured rules and observed pixels, time, signals or geometry can
            be checked locally. Missing domain, speech, arbitrary-code or
            natural-media evidence stays unknown.
          </p>
        </div>
        <button className="button" onClick={onContext}>
          Sources & context →
        </button>
      </section>
      <details className="panel semantic-catalog">
        <summary>Four advanced workload paths</summary>
        <div className="semantic-case-grid">
          {overview?.catalog.map((c) => (
            <article key={c.id}>
              <span className="mono">{c.id}</span>
              <h3>{c.title}</h3>
              <p>{c.support_envelope}</p>
              <span className="fine">
                Partial local casebook coverage · qualification pending
              </span>
            </article>
          ))}
        </div>
      </details>

      {!cp ? (
        <section className="panel semantic-start">
          <p className="eyebrow">01 / Preserve the source</p>
          <h3>Start with a typed dataset.</h3>
          <p>
            Bring authorized records under this family’s task contract, or use
            the authored development set. Source preparation must be reviewed
            first.
          </p>
          {project.head && (
            <p className="notice">
              This project has a historical mechanical checkpoint. Keep it
              preserved and use a new isolated project for the typed workflow.
            </p>
          )}
          <label className="research-consent">
            <input
              type="checkbox"
              checked={consent}
              onChange={(e) => setConsent(e.target.checked)}
              disabled={busy || !owner}
            />
            I authorize local processing of this data and understand that no
            real model or cloud service is called.
          </label>
          <button
            className="button primary"
            disabled={busy || !owner || !consent || !!project.head}
            onClick={() =>
              action(async () => {
                await api(`${base}/fixtures`, {
                  fixture_only: true,
                  rights_confirmed: true,
                  seeds_per_case: 2,
                  seed: 20,
                  include_defects: true,
                });
                await refresh();
                await onUpdated();
                setNotice(
                  "Authored source checkpoint preserved, including separate protected groups.",
                );
              })
            }
          >
            Load authored advanced dataset →
          </button>
          {[
            "Agents & Computer Use",
            "Audio & Speech",
            "Images",
            "Video",
          ].includes(project.family) && (
            <button
              className="button"
              disabled={busy || !owner || !consent || !!project.head}
              onClick={() =>
                action(async () => {
                  await api(
                    `/projects/${project.id}/local-evaluations/examples`,
                    { fixture_only: true, rights_confirmed: true },
                  );
                  await refresh();
                  await onUpdated();
                  setNotice(
                    "Local evaluation tasks loaded. Public media includes source attribution; content qualification remains pending.",
                  );
                })
              }
            >
              Load code / recorded-media examples →
            </button>
          )}
          <details className="semantic-import">
            <summary>Import authorized JSON locally</summary>
            <p className="fine">
              Use a semantic-record-v1 records array with this project ID,
              owner_supplied origin and owner_annotation or none reference
              class. Media uses project-scoped artifact references. Unstructured
              prose needs reviewed annotations or a future eligible judge.
            </p>
            <label className="field">
              Dataset JSON
              <textarea
                rows={7}
                value={importText}
                onChange={(e) => setImportText(e.target.value)}
                disabled={busy || !owner}
                placeholder='{"records": [...]}'
              />
            </label>
            <label className="field">
              Read a local JSON file
              <input
                type="file"
                accept=".json,application/json"
                disabled={busy || !owner}
                onChange={async (e) => {
                  const file = e.target.files?.[0];
                  if (!file) return;
                  if (file.size > 8_000_000) {
                    setError(
                      "Narrow the import to 8MB for this local review interface.",
                    );
                    return;
                  }
                  setImportText(await file.text());
                }}
              />
            </label>
            <button
              className="button"
              disabled={
                busy || !owner || !consent || !importText || !!project.head
              }
              onClick={() =>
                action(async () => {
                  const value = JSON.parse(importText);
                  await api(`${base}/imports`, {
                    records: Array.isArray(value) ? value : value.records,
                    origin: "owner_supplied",
                    rights_confirmed: true,
                  });
                  await refresh();
                  await onUpdated();
                  setImportText("");
                })
              }
            >
              Preserve imported checkpoint
            </button>
          </details>
        </section>
      ) : (
        <>
          <section className="panel semantic-source-heading">
            <div>
              <p className="eyebrow">01 / Preserved source</p>
              <h3>Checkpoint v{cp.sequence}</h3>
              <p>
                {cp.row_count} stored records · {page?.protected_count ?? "—"}{" "}
                protected from this review
              </p>
            </div>
            <a
              className="button"
              href={`/api${base}/checkpoints/${cp.id}/export`}
            >
              Download review bundle
            </a>
          </section>
          {page && (
            <section className="semantic-inspector">
              <div
                className="semantic-record-list"
                aria-label="Semantic dataset records"
              >
                {page.records.map(({ record, assessment }) => (
                  <button
                    key={record.id}
                    onClick={() => {
                      setSelected(record.id);
                      setProgram(null);
                    }}
                    aria-pressed={active?.record.id === record.id}
                  >
                    <span className="mono">{record.case_id}</span>
                    <strong>{record.id}</strong>
                    <small>
                      {record.quarantined
                        ? "quarantined"
                        : words(assessment.gate)}
                    </small>
                  </button>
                ))}
                <div className="semantic-pagination">
                  <button
                    className="button"
                    disabled={busy || page.offset === 0}
                    onClick={() =>
                      action(async () => {
                        setPage(
                          await api<DataPage>(
                            `${base}/checkpoints/${cp.id}/records?offset=${Math.max(0, page.offset - 8)}`,
                          ),
                        );
                        setSelected("");
                      })
                    }
                  >
                    Previous
                  </button>
                  <button
                    className="button"
                    disabled={busy || page.offset + 8 >= page.visible_count}
                    onClick={() =>
                      action(async () => {
                        setPage(
                          await api<DataPage>(
                            `${base}/checkpoints/${cp.id}/records?offset=${page.offset + 8}`,
                          ),
                        );
                        setSelected("");
                      })
                    }
                  >
                    Next
                  </button>
                </div>
              </div>
              <article className="panel semantic-record">
                {active && (
                  <>
                    <div className="panel-heading">
                      <h3>{active.record.id}</h3>
                      <span className="tag">
                        {words(active.assessment.gate)}
                      </span>
                    </div>
                    <p className="eyebrow">Legitimate learner input</p>
                    <pre className="payload">
                      {pretty(active.record.inputs)}
                    </pre>
                    <div className="semantic-media">
                      {Object.entries(active.record.artifacts).map(
                        ([name, a]) => {
                          const src = `/api${base}/checkpoints/${cp.id}/records/${active.record.id}/assets/${name}`;
                          return (
                            <figure key={name}>
                              {a.media_type.startsWith("image/") ? (
                                <img
                                  src={src}
                                  alt={`Observed ${name} for ${active.record.case_id}`}
                                />
                              ) : a.media_type.startsWith("video/") ? (
                                <video src={src} controls preload="metadata" />
                              ) : a.media_type.startsWith("audio/") ? (
                                <audio src={src} controls preload="metadata" />
                              ) : (
                                <a href={src}>Inspect {name}</a>
                              )}
                              <figcaption>
                                {name} · actual stored observation
                              </figcaption>
                            </figure>
                          );
                        },
                      )}
                    </div>
                    <details>
                      <summary>Inspect the current target</summary>
                      <pre className="payload">
                        {pretty(active.record.target)}
                      </pre>
                    </details>
                    <dl className="research-checks">
                      {active.assessment.checks.map((c) => (
                        <div key={c.key}>
                          <dt>
                            {words(c.key)}
                            <small>{c.reason}</small>
                          </dt>
                          <dd>
                            <span className="tag">{c.outcome}</span>
                          </dd>
                        </div>
                      ))}
                    </dl>
                    {owner && active.record.inputs.local_evaluation && (
                      <LocalEvaluation
                        key={active.record.id + active.assessment.record_digest}
                        projectId={project.id}
                        checkpointId={cp.id}
                        recordId={active.record.id}
                        recordDigest={active.assessment.record_digest}
                        onUpdated={async () => {
                          const records = await api<DataPage>(
                            `${base}/checkpoints/${cp.id}/records?offset=${page.offset}`,
                          );
                          setPage(records);
                        }}
                      />
                    )}
                    <details>
                      <summary>Inspect the bounded input program</summary>
                      <button
                        className="button"
                        disabled={busy}
                        onClick={() =>
                          action(async () =>
                            setProgram(
                              await api<InputProgram>(
                                `${base}/checkpoints/${cp.id}/records/${active.record.id}/input-program`,
                              ),
                            ),
                          )
                        }
                      >
                        Load input and retrieved context
                      </button>
                      {program && (
                        <>
                          <p className="fine">
                            The program excludes target and evaluator-only
                            reference fields. Retrieved text is not proof of
                            semantic support.
                          </p>
                          <pre className="payload">{pretty(program)}</pre>
                        </>
                      )}
                    </details>
                    {owner && active.record.evidence_needs.length > 0 && (
                      <SourceAnnotation
                        key={active.record.id}
                        base={base}
                        checkpointId={cp.id}
                        recordId={active.record.id}
                        recordDigest={active.assessment.record_digest}
                        needs={active.record.evidence_needs}
                        onSaved={async () => {
                          setPage(
                            await api<DataPage>(
                              `${base}/checkpoints/${cp.id}/records?offset=${page.offset}`,
                            ),
                          );
                          setNotice(
                            "Source relationship recorded as an owner assertion. Qualification remains separate.",
                          );
                        }}
                      />
                    )}
                  </>
                )}
              </article>
            </section>
          )}

          <section className="panel semantic-diagnosis">
            <p className="eyebrow">02 / Understand the dataset</p>
            <h3>Diagnose before changing.</h3>
            <p>
              Use diverse, dependence-group-distinct development records to find
              issues. Full-candidate checks and untouched audit groups stay
              separate.
            </p>
            <div className="two-columns">
              <label className="field">
                Desired improvement
                <textarea
                  rows={3}
                  value={objective}
                  onChange={(e) => setObjective(e.target.value)}
                  disabled={busy || !editable}
                />
              </label>
              <label className="field">
                Diagnosis ceiling
                <input
                  type="number"
                  min="1"
                  max="500"
                  value={sampleLimit}
                  onChange={(e) => setSampleLimit(Number(e.target.value))}
                  disabled={busy || !editable}
                />
                <span className="fine">
                  A diagnosis ceiling is not a population accuracy claim.
                </span>
              </label>
            </div>
            <button
              className="button primary"
              disabled={busy || !editable || objective.trim().length < 20}
              onClick={() =>
                action(async () => {
                  setStudy(
                    await api<Study>(`${base}/studies`, {
                      checkpoint_id: cp.id,
                      expected_digest: cp.digest,
                      objective,
                      sample_limit: sampleLimit,
                      rights_confirmed: true,
                      allow_authored_additions: false,
                    }),
                  );
                  setLimits(false);
                })
              }
            >
              Diagnose this checkpoint →
            </button>
          </section>
        </>
      )}

      {overview && overview.studies.length > 0 && (
        <label className="field semantic-study-picker">
          Study history
          <select
            value={study?.id || ""}
            onChange={(e) =>
              action(async () =>
                setStudy(await api<Study>(`${base}/studies/${e.target.value}`)),
              )
            }
            disabled={busy || !editable}
          >
            {!study && <option value="">Select a study</option>}
            {overview.studies.map((s) => (
              <option key={s.id} value={s.id}>
                {s.id.slice(0, 8)} · {words(s.state)}
              </option>
            ))}
            {study && !overview.studies.some((s) => s.id === study.id) && (
              <option value={study.id}>Current study</option>
            )}
          </select>
        </label>
      )}
      {cp && owner && cp.authored_controls_available && (
        <details className="panel semantic-import">
          <summary>Local authored control cohorts</summary>
          <p>
            For another development cycle, preserve the current data and append
            distinct authored audit and sealed controls. Consumed groups remain
            consumed. New IDs alone do not establish independence.
          </p>
          <label className="field">
            New control seed
            <input
              type="number"
              min="0"
              max="900000"
              value={freshSeed}
              onChange={(e) => setFreshSeed(Number(e.target.value))}
              disabled={busy}
            />
          </label>
          <label className="research-consent">
            <input
              type="checkbox"
              checked={freshConsent}
              onChange={(e) => setFreshConsent(e.target.checked)}
              disabled={busy}
            />
            Append only authored local controls; preserve existing records. This
            does not establish real-data qualification.
          </label>
          <button
            className="button"
            disabled={busy || !freshConsent}
            onClick={() =>
              action(async () => {
                await api(`${base}/fresh-local-controls`, {
                  expected_head: cp.id,
                  expected_digest: cp.digest,
                  seed: freshSeed,
                  fixture_only: true,
                  rights_confirmed: true,
                });
                setStudy(null);
                setFreshConsent(false);
                await refresh();
                await onUpdated();
                setNotice(
                  "Existing data preserved in a child checkpoint with new protected controls. Start a new diagnosis for the next cycle.",
                );
              })
            }
          >
            Prepare fresh authored controls
          </button>
        </details>
      )}
      {study && (
        <section className="semantic-study">
          {historical && (
            <p className="notice">
              Historical study: these results describe its earlier source
              checkpoint. Start a new diagnosis above to assess the current
              checkpoint.
            </p>
          )}
          <section className="panel">
            <div className="panel-heading">
              <div>
                <p className="eyebrow">03 / Review the intervention</p>
                <h3>Change only what the evidence supports.</h3>
              </div>
              <span className="tag">{words(study.state)}</span>
            </div>
            <p>
              {study.report.diagnosis_count} diagnosed of{" "}
              {study.report.total_records} records.{" "}
              {study.report.protected_records} protected. Required cases:{" "}
              {study.report.coverage_cases.join(", ")}.
            </p>
            <p className="fine">
              Every target repair, removal, quarantine and addition has its own
              decision. Review does not grant scientific qualification or
              production authority.
            </p>
            {study.proposals.length === 0 && (
              <p className="notice">
                No supported changes were found in the diagnosis sample. No-op
                is a valid comparator; independently check before concluding
                more.
              </p>
            )}
            <div className="semantic-proposals">
              {study.proposals.map((p) => (
                <article key={p.id}>
                  <div className="panel-heading">
                    <strong>
                      {words(p.kind)} · {p.row_id}
                    </strong>
                    <span className="tag">
                      {study.decisions[p.id] || "pending"}
                    </span>
                  </div>
                  <p>{p.reason}</p>
                  {p.after && (
                    <details>
                      <summary>Inspect the proposed target</summary>
                      <pre className="payload">{pretty(p.after.target)}</pre>
                    </details>
                  )}
                  <div className="research-actions">
                    {["accept", "reject"].map((decision) => (
                      <button
                        className="button"
                        key={decision}
                        aria-pressed={study.decisions[p.id] === decision}
                        disabled={
                          busy ||
                          !editable ||
                          locked ||
                          study.job?.status === "running" ||
                          study.state === "release_checking"
                        }
                        onClick={() =>
                          action(async () => {
                            setStudy(
                              await api<Study>(
                                `${base}/studies/${study.id}/decisions`,
                                {
                                  expected_revision: study.revision,
                                  proposal_id: p.id,
                                  decision,
                                },
                              ),
                            );
                            setLimits(false);
                          })
                        }
                      >
                        {decision === "accept"
                          ? "Accept direction"
                          : "Reject direction"}
                      </button>
                    ))}
                  </div>
                </article>
              ))}
            </div>
            <button
              className="button primary"
              disabled={
                busy ||
                !editable ||
                locked ||
                !!study.checks ||
                Object.keys(study.decisions).length !==
                  study.proposals.length ||
                !!(study.job && study.job.status !== "complete")
              }
              onClick={() =>
                action(async () =>
                  runJob(
                    await api<Study>(`${base}/studies/${study.id}/checks`, {
                      expected_revision: study.revision,
                    }),
                  ),
                )
              }
            >
              Run independent checks →
            </button>
          </section>
          {study.job && (
            <section className="panel semantic-job">
              <p className="eyebrow">Saved local evaluation</p>
              <h3>
                {study.job.stage === "release"
                  ? "Independent release recheck"
                  : "Whole-candidate and protected audit"}
              </h3>
              <progress
                max={study.job.total}
                value={study.job.cursor}
                aria-label="Completed record evaluations"
              />
              <p>
                {study.job.cursor} / {study.job.total} unique record evaluations
                captured · {words(study.job.status)}
              </p>
              <div className="research-actions">
                {busy ? (
                  <button
                    className="button"
                    onClick={() => {
                      stop.current = true;
                    }}
                  >
                    Pause after this batch
                  </button>
                ) : study.job.status === "queued" ? (
                  <button
                    className="button"
                    onClick={() => action(async () => runJob(study))}
                  >
                    Resume saved job
                  </button>
                ) : study.job.status === "running" ? (
                  <button
                    className="button"
                    onClick={() =>
                      action(async () =>
                        setStudy(
                          await api<Study>(
                            `${base}/studies/${study.id}/jobs/recover`,
                            { expected_revision: study.revision },
                          ),
                        ),
                      )
                    }
                  >
                    Reconcile expired local lease
                  </button>
                ) : null}
              </div>
              <p className="fine">
                The local worker evaluates at most two records per request.
                Closing this page leaves a saved job; no paid provider or
                permanent polling loop is active.
              </p>
            </section>
          )}
          {study.checks && (
            <section className="panel semantic-audit">
              <p className="eyebrow">04 / Evidence before approval</p>
              <h3>
                {study.checks.local_pass
                  ? "The local contract checks pass."
                  : "This candidate remains held."}
              </h3>
              <div className="semantic-counts">
                {(
                  [
                    ["Pass", study.checks.pass],
                    ["Fail", study.checks.fail],
                    ["Unknown / error", study.checks.hold],
                    ["Quarantined", study.checks.quarantined],
                  ] as const
                ).map(([label, value]) => (
                  <div key={label}>
                    <strong>{value}</strong>
                    <span>{label}</span>
                  </div>
                ))}
              </div>
              <p className="fine">
                Pass, fail and unknown counts refer to active candidates.
                Quarantined records are excluded; their original diagnostic
                checks remain in the source history.
              </p>
              <p>
                Passing coverage by case:{" "}
                {Object.entries(study.checks.coverage_pass_counts)
                  .map(([key, value]) => `${key}: ${value}`)
                  .join(" · ")}
              </p>
              <p className="fine">
                Untouched audit outcomes:{" "}
                {Object.entries(study.checks.protected_audit)
                  .map(([key, value]) => `${key}: ${value}`)
                  .join(" · ")}
                . Exact audit-input overlap:{" "}
                {study.checks.exact_audit_input_overlap}. Natural-error
                calibration, broader generalization and downstream benefit
                remain unmeasured.
              </p>
              {!study.checks.local_pass && (
                <p className="notice">
                  Unknown required evidence, lost coverage, duplicates or a
                  regression cannot be approved away. Inspect the failing checks
                  and obtain new evidence. Consumed audit groups are not
                  silently reused for another comparison.
                </p>
              )}
              {study.checks.local_pass && !locked && (
                <>
                  <label className="research-consent">
                    <input
                      type="checkbox"
                      checked={limits}
                      onChange={(e) => setLimits(e.target.checked)}
                      disabled={busy || !owner}
                    />
                    I reviewed this exact candidate and its local limitations.
                    This does not authorize real production or establish
                    scientific quality.
                  </label>
                  <div className="research-actions">
                    <button
                      className="button"
                      disabled={busy || !owner || !limits || study.approved}
                      onClick={() =>
                        action(async () =>
                          setStudy(
                            await api<Study>(
                              `${base}/studies/${study.id}/approval`,
                              {
                                expected_revision: study.revision,
                                candidate_digest:
                                  study.checks!.candidate_digest,
                                acknowledge_local_limits: true,
                              },
                            ),
                          ),
                        )
                      }
                    >
                      Approve this local direction
                    </button>
                    <button
                      className="button primary"
                      disabled={
                        busy ||
                        !owner ||
                        !limits ||
                        !study.approved ||
                        study.state === "release_checking"
                      }
                      onClick={() =>
                        action(async () =>
                          runJob(
                            await api<Study>(
                              `${base}/studies/${study.id}/fixture-release`,
                              {
                                expected_revision: study.revision,
                                candidate_digest:
                                  study.checks!.candidate_digest,
                                acknowledge_local_limits: true,
                                fixture_only: true,
                                expected_head: study.base_id,
                              },
                              `semantic-release-${study.id}-${study.revision}`,
                            ),
                          ),
                        )
                      }
                    >
                      Recheck and create child checkpoint →
                    </button>
                  </div>
                </>
              )}
              {study.result_id && (
                <p className="notice">
                  Child checkpoint preserved. The original, change history and
                  protected populations remain intact. Use the review bundle to
                  inspect the local result.
                </p>
              )}
            </section>
          )}
          {!locked && (
            <button
              className="button"
              disabled={busy || !editable}
              onClick={() =>
                action(async () =>
                  setStudy(
                    await api<Study>(`${base}/studies/${study.id}/cancel`, {
                      expected_revision: study.revision,
                    }),
                  ),
                )
              }
            >
              Cancel this study
            </button>
          )}
        </section>
      )}
      <p className="fine" role="status" aria-live="polite">
        {busy
          ? "Processing a bounded local operation…"
          : notice ||
            "Private to this project. Original checkpoint preserved. Live integrations disabled."}
      </p>
    </div>
  );
}
