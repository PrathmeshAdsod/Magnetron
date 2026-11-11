import { useEffect, useState } from "react";
import { api } from "./client";

type Finding = { key: string; outcome: string; reason: string };
type Job = {
  id: string;
  revision: number;
  state: string;
  current: boolean;
  result_digest: string | null;
  progress: { kind: string; cursor: number; total: number; attempts: number };
  result: {
    kind: string;
    checks?: Finding[];
    criteria?: string[];
    inspection?: {
      duration_ms?: number;
      dimensions?: number[];
      preview?: { media_type: string };
      [key: string]: unknown;
    };
    transcript_metrics?: unknown;
    [key: string]: unknown;
  } | null;
  reviews: {
    reviewer_count: number;
    disagreement: boolean;
    checks: Finding[];
    transcripts_agree: boolean;
  } | null;
};
const title = (v: string) => v.replaceAll("_", " ");

export default function LocalEvaluation({
  projectId,
  checkpointId,
  recordId,
  recordDigest,
  jobId,
  onUpdated,
}: {
  projectId: string;
  checkpointId?: string;
  recordId?: string;
  recordDigest?: string;
  jobId?: string;
  onUpdated?: () => Promise<void>;
}) {
  const base = `/projects/${projectId}/local-evaluations`;
  const [jobs, setJobs] = useState<Job[]>([]),
    [busy, setBusy] = useState(false),
    [error, setError] = useState("");
  const [consent, setConsent] = useState(false),
    [notice, setNotice] = useState("");
  const [votes, setVotes] = useState<Record<string, string>>({}),
    [notes, setNotes] = useState<Record<string, string>>({});
  const [transcript, setTranscript] = useState(""),
    [start, setStart] = useState("0"),
    [end, setEnd] = useState("");
  const [region, setRegion] = useState(""),
    [full, setFull] = useState(false),
    [limits, setLimits] = useState(false);
  const job = jobs[0],
    media = job?.result?.inspection,
    criteria = job?.result?.criteria || [];
  async function load() {
    const values = jobId
      ? [await api<Job>(`${base}/${jobId}`)]
      : await api<Job[]>(
          `${base}?checkpoint_id=${checkpointId}&row_id=${recordId}`,
        );
    setJobs(values);
    return values;
  }
  useEffect(() => {
    let active = true;
    const request = jobId
      ? api<Job>(`${base}/${jobId}`).then((v) => [v])
      : api<Job[]>(`${base}?checkpoint_id=${checkpointId}&row_id=${recordId}`);
    request
      .then((v) => {
        if (active) setJobs(v);
      })
      .catch((e) => {
        if (active) setError((e as Error).message);
      });
    return () => {
      active = false;
    };
  }, [base, checkpointId, recordId, jobId]);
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
  return (
    <section className="local-evaluation" aria-busy={busy}>
      <p className="eyebrow">Evidence before acceptance</p>
      <h3>
        {job?.progress.kind === "code"
          ? "Isolated code evaluation"
          : job?.progress.kind === "speech"
            ? "Recorded speech review"
            : job?.progress.kind === "image"
              ? "Visual evidence review"
              : job?.progress.kind === "video"
                ? "Temporal media review"
                : "Local execution & media review"}
      </h3>
      <p className="fine">
        {job?.progress.kind === "code"
          ? "Live calls are off. A separate local grader checks the candidate’s actual outputs. The candidate cannot grant itself a pass."
          : "Live calls are off. Originals, normalized previews and reviewer observations stay bound to this record. File integrity and content qualification are separate checks."}
      </p>
      {error && (
        <p className="error-box" role="alert">
          {error}
        </p>
      )}
      {notice && (
        <p className="notice" role="status">
          {notice}
        </p>
      )}
      {!jobId && (
        <>
          <label className="research-consent">
            <input
              type="checkbox"
              checked={consent}
              disabled={busy}
              onChange={(e) => setConsent(e.target.checked)}
            />
            I authorize this record’s bounded local code or media evaluation.
          </label>
          <button
            className="button primary"
            disabled={busy || !consent || Boolean(job?.current)}
            onClick={() =>
              run(async () => {
                const next = await api<Job>(base, {
                  checkpoint_id: checkpointId,
                  row_id: recordId,
                  record_digest: recordDigest,
                  rights_confirmed: true,
                });
                setJobs([next]);
                setNotice("Job saved. Waiting for the separate local worker.");
                await onUpdated?.();
              })
            }
          >
            Queue local evaluation
          </button>
        </>
      )}
      <div className="local-evaluation-actions">
        <button
          className="button"
          disabled={busy}
          onClick={() =>
            run(async () => {
              await load();
              await onUpdated?.();
            })
          }
        >
          Refresh evaluation results
        </button>
        {job && ["queued", "running"].includes(job.state) && !jobId && (
          <button
            className="button"
            disabled={busy}
            onClick={() =>
              run(async () => {
                setJobs([
                  await api<Job>(`${base}/${job.id}/cancel`, {
                    expected_revision: job.revision,
                  }),
                ]);
                await onUpdated?.();
              })
            }
          >
            Cancel evaluation
          </button>
        )}
        {job && ["running", "held"].includes(job.state) && !jobId && (
          <button
            className="button"
            disabled={busy}
            onClick={() =>
              run(async () => {
                setJobs([
                  await api<Job>(`${base}/${job.id}/recover`, {
                    expected_revision: job.revision,
                  }),
                ]);
              })
            }
          >
            Recover held / expired worker
          </button>
        )}
      </div>
      {job && (
        <>
          <p role="status">
            <span className="tag">{title(job.state)}</span>{" "}
            {job.progress.cursor} / {job.progress.total} steps ·{" "}
            {job.progress.attempts} attempts
          </p>
          {!job.current && (
            <p className="notice">
              This evidence is stale. The record, sources, evaluator or project
              authority changed. It cannot authorize acceptance.
            </p>
          )}
          {job.state === "queued" && (
            <details>
              <summary>Local operator instructions</summary>
              <p className="fine">
                Run the separate worker from apps/api. One command handles at
                most four steps and exits. This local adapter is not approved
                for hostile multi-tenant production use.
              </p>
              <pre className="payload">{`..\\..\\.venv\\Scripts\\python.exe -m magnetron.local_eval_worker --project ${projectId} --job ${job.id} --actor demoowner --drain`}</pre>
            </details>
          )}
          {job.result?.checks && (
            <dl className="research-checks">
              {job.result.checks.map((c) => (
                <div key={c.key}>
                  <dt>
                    {title(c.key)}
                    <small>{c.reason}</small>
                  </dt>
                  <dd>
                    <span className="tag">{c.outcome}</span>
                  </dd>
                </div>
              ))}
            </dl>
          )}
          {media && (
            <>
              <p className="eyebrow">Normalized preview</p>
              {media.preview?.media_type.startsWith("image/") ? (
                <img
                  className="evaluation-preview"
                  src={`/api${base}/${job.id}/preview`}
                  alt="Normalized source for local visual review"
                />
              ) : media.preview?.media_type.startsWith("audio/") ? (
                <audio
                  className="evaluation-preview"
                  src={`/api${base}/${job.id}/preview`}
                  controls
                  preload="metadata"
                />
              ) : (
                <video
                  className="evaluation-preview"
                  src={`/api${base}/${job.id}/preview`}
                  controls
                  preload="metadata"
                />
              )}
              <p className="fine">
                Preview transformations may change details. Review the{" "}
                <a
                  href={`/api${base}/${job.id}/source`}
                  target="_blank"
                  rel="noreferrer"
                >
                  full original observation
                </a>{" "}
                before annotating. Region coordinates refer to the oriented
                original; intervals refer to source time.
              </p>
              {!jobId && (
                <p className="fine">
                  <a
                    href={`?project=${projectId}&view=media-review&job=${job.id}`}
                  >
                    Open the project media-review page
                  </a>{" "}
                  for another authorized reviewer.
                </p>
              )}
              {job.result?.transcript_metrics && (
                <details>
                  <summary>Transcript reference metrics</summary>
                  <pre className="payload">
                    {JSON.stringify(job.result.transcript_metrics, null, 2)}
                  </pre>
                  <p className="fine">
                    Reference agreement does not prove acoustic truth, speaker
                    identity, meaning or prosody.
                  </p>
                </details>
              )}
              <div className="notice">
                Content qualification remains on hold. Local observations are
                unqualified annotations; two distinct current reviewers must
                agree. Disagreement cannot be averaged into a pass.
              </div>
              <p>
                {job.reviews?.reviewer_count || 0} current{" "}
                {job.reviews?.reviewer_count === 1 ? "reviewer" : "reviewers"}
                {job.reviews?.disagreement
                  ? " · disagreement needs further review"
                  : ""}
              </p>
              {job.reviews && (
                <dl className="research-checks">
                  {job.reviews.checks.map((c) => (
                    <div key={c.key}>
                      <dt>
                        {title(c.key)}
                        <small>{c.reason}</small>
                      </dt>
                      <dd>
                        <span className="tag">{c.outcome}</span>
                      </dd>
                    </div>
                  ))}
                </dl>
              )}
              <details className="semantic-import">
                <summary>Record a media observation</summary>
                <form
                  onSubmit={(e) => {
                    e.preventDefault();
                    run(async () => {
                      const interval =
                        job.progress.kind === "image"
                          ? {
                              region: region
                                .split(",")
                                .map((v) => Number(v.trim())),
                            }
                          : { start_ms: Number(start), end_ms: Number(end) };
                      const next = await api<Job>(
                        `${base}/${job.id}/observations`,
                        {
                          result_digest: job.result_digest,
                          observations: criteria.map((c) => ({
                            criterion: c,
                            outcome: votes[c] || "uncertain",
                            note: notes[c] || "",
                            ...interval,
                          })),
                          transcript:
                            job.progress.kind === "speech" ? transcript : null,
                          viewed_original_in_full: full,
                          acknowledge_unqualified_review: limits,
                        },
                      );
                      setJobs([next]);
                      setNotice(
                        "Observation saved with your current project identity. Qualification is still separate.",
                      );
                      setFull(false);
                      setLimits(false);
                      await onUpdated?.();
                    });
                  }}
                >
                  <div className="semantic-annotation-form">
                    {job.progress.kind === "image" ? (
                      <label className="field">
                        Oriented-source region: left, top, right, bottom
                        <input
                          value={region}
                          onChange={(e) => setRegion(e.target.value)}
                          placeholder={`0, 0, ${media.dimensions?.[0]}, ${media.dimensions?.[1]}`}
                          required
                        />
                      </label>
                    ) : (
                      <>
                        <label className="field">
                          Observation start (milliseconds)
                          <input
                            type="number"
                            min="0"
                            max={media.duration_ms}
                            value={start}
                            onChange={(e) => setStart(e.target.value)}
                            required
                          />
                        </label>
                        <label className="field">
                          Observation end (milliseconds)
                          <input
                            type="number"
                            min="1"
                            max={media.duration_ms}
                            value={end}
                            onChange={(e) => setEnd(e.target.value)}
                            required
                          />
                        </label>
                      </>
                    )}
                    {job.progress.kind === "speech" && (
                      <label className="field">
                        Listener transcript
                        <textarea
                          value={transcript}
                          onChange={(e) => setTranscript(e.target.value)}
                          maxLength={3000}
                          required
                        />
                      </label>
                    )}
                    {criteria.map((c) => (
                      <fieldset key={c} className="evaluation-criterion">
                        <legend>{title(c)}</legend>
                        <label className="field">
                          Observation outcome
                          <select
                            value={votes[c] || "uncertain"}
                            onChange={(e) =>
                              setVotes({ ...votes, [c]: e.target.value })
                            }
                          >
                            <option value="uncertain">
                              Uncertain / insufficient evidence
                            </option>
                            <option value="pass">
                              Supported in this observation
                            </option>
                            <option value="fail">
                              Contradicted in this observation
                            </option>
                          </select>
                        </label>
                        <label className="field">
                          Evidence note
                          <textarea
                            value={notes[c] || ""}
                            onChange={(e) =>
                              setNotes({ ...notes, [c]: e.target.value })
                            }
                            minLength={10}
                            maxLength={500}
                            required
                          />
                        </label>
                      </fieldset>
                    ))}
                  </div>
                  <label className="research-consent">
                    <input
                      type="checkbox"
                      checked={full}
                      onChange={(e) => setFull(e.target.checked)}
                    />
                    I reviewed the full original, including relevant audio and
                    time windows.
                  </label>
                  <label className="research-consent">
                    <input
                      type="checkbox"
                      checked={limits}
                      onChange={(e) => setLimits(e.target.checked)}
                    />
                    I understand this is an unqualified local annotation, not a
                    scientific release approval.
                  </label>
                  <button
                    className="button primary"
                    disabled={busy || !full || !limits || !job.current}
                  >
                    Save bound observation
                  </button>
                </form>
              </details>
            </>
          )}
          {job.result && (
            <details>
              <summary>Inspect execution and file evidence</summary>
              <pre className="payload">
                {JSON.stringify(job.result, null, 2)}
              </pre>
            </details>
          )}
        </>
      )}
    </section>
  );
}
