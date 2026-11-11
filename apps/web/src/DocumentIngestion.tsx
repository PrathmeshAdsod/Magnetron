import { useEffect, useState } from "react";
import { api } from "./client";

type Job = {
  id: string;
  revision: number;
  plan_id: string;
  state: string;
  filename: string;
  format: string;
  original_digest: string;
  original_bytes: number;
  source_id: string | null;
  attempts: number;
  extracted_chars: number;
  missing_pages: number[];
  warnings: string[];
  last_error: { reason: string } | null;
};
type State = { jobs: Job[]; parser_ready: boolean };
type Plan = {
  id: string;
  payload: {
    needs: { key: string; question: string }[];
    jurisdiction: string;
    as_of: string;
  };
};

export default function DocumentIngestion({
  projectId,
  plan,
  owner,
  onChanged,
}: {
  projectId: string;
  plan: Plan;
  owner: boolean;
  onChanged: () => Promise<void>;
}) {
  const base = `/projects/${projectId}/context/ingestions`;
  const [state, setState] = useState<State | null>(null),
    [error, setError] = useState(""),
    [busy, setBusy] = useState(false),
    [file, setFile] = useState<File | null>(null),
    [format, setFormat] = useState("pdf"),
    [consent, setConsent] = useState(false);
  const [notice, setNotice] = useState("");
  async function refresh() {
    setState(await api<State>(base));
  }
  useEffect(() => {
    let active = true;
    if (owner)
      api<State>(base)
        .then((s) => {
          if (active) setState(s);
        })
        .catch((e) => {
          if (active) setError(e.message);
        });
    return () => {
      active = false;
    };
  }, [base, plan.id, owner]);
  async function run(task: () => Promise<void>) {
    setBusy(true);
    setError("");
    setNotice("");
    try {
      await task();
      await refresh();
      await onChanged();
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  if (!owner)
    return (
      <section className="panel margin-top">
        <h3>Document intake</h3>
        <p>
          A project owner manages private originals, parser jobs and extraction
          review.
        </p>
      </section>
    );
  return (
    <section className="panel margin-top" aria-busy={busy}>
      <p className="eyebrow">2B / Preserved document originals</p>
      <h2>Bring the source. Keep its evidence.</h2>
      <p>
        PDF, DOCX, text, Markdown, HTML, CSV and JSONL. Originals stay private
        to this project. Local parsing is isolated from the API; no model, OCR
        or web call is made.
      </p>
      <p className="fine">
        Up to 4 MB, 200,000 extracted characters, 40 PDF pages and 1,000
        sections. Unsupported forms, tracked changes, notes and active content
        stop extraction. Always compare the original with the normalized text
        before source approval.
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
      <form
        className="semantic-annotation-form"
        onSubmit={(e) => {
          e.preventDefault();
          const f = new FormData(e.currentTarget);
          run(async () => {
            if (!file) throw new Error("Choose an original file.");
            if (file.size > 4_000_000)
              throw new Error("Choose an original within 4 MB.");
            const bytes = new Uint8Array(await file.arrayBuffer());
            let text = "";
            for (let i = 0; i < bytes.length; i += 32768)
              text += String.fromCharCode(...bytes.subarray(i, i + 32768));
            await api(base, {
              plan_id: plan.id,
              title: f.get("title"),
              filename: file.name,
              format,
              data_base64: btoa(text),
              need_keys: f.getAll("needs"),
              jurisdiction: f.get("jurisdiction"),
              effective_from: f.get("effective"),
              rights_confirmed: consent,
            });
            setConsent(false);
            setNotice(
              "Original preserved. Parsing is queued for the local operator; refresh after that saved job runs.",
            );
          });
        }}
      >
        <label className="field">
          Original document
          <input
            type="file"
            accept=".pdf,.docx,.txt,.md,.html,.htm,.csv,.jsonl"
            required
            onChange={(e) => {
              setFile(e.target.files?.[0] ?? null);
              setError("");
            }}
          />
        </label>
        <label className="field">
          Document format
          <select value={format} onChange={(e) => setFormat(e.target.value)}>
            {[
              ["pdf", "PDF"],
              ["docx", "DOCX"],
              ["text", "UTF-8 text"],
              ["markdown", "Markdown"],
              ["html", "HTML"],
              ["csv", "CSV"],
              ["jsonl", "JSONL"],
            ].map(([value, label]) => (
              <option key={value} value={value}>
                {label}
              </option>
            ))}
          </select>
        </label>
        <label className="field">
          Document title
          <input name="title" minLength={3} maxLength={200} required />
        </label>
        <label className="field">
          Document jurisdiction / scope
          <input
            name="jurisdiction"
            defaultValue={plan.payload.jurisdiction}
            minLength={2}
            maxLength={150}
            required
          />
        </label>
        <label className="field">
          Document effective from
          <input
            name="effective"
            type="date"
            defaultValue={plan.payload.as_of}
            required
          />
        </label>
        <fieldset>
          <legend>Information needs covered by this source</legend>
          {plan.payload.needs.map((need) => (
            <label key={need.key} className="research-consent">
              <input
                type="checkbox"
                name="needs"
                value={need.key}
                defaultChecked
              />
              {need.key} · {need.question}
            </label>
          ))}
        </fieldset>
        <label className="research-consent">
          <input
            type="checkbox"
            checked={consent}
            onChange={(e) => setConsent(e.target.checked)}
          />
          I have permission to store and process this original locally for this
          project.
        </label>
        <button
          className="button primary"
          disabled={busy || !consent || !file || !state?.parser_ready}
        >
          Preserve and queue document →
        </button>
      </form>
      {state && !state.parser_ready && (
        <p className="notice">
          The reviewed local parser image is not ready. An operator must build
          and pin it before admission.
        </p>
      )}
      <div className="actions margin-top">
        <button
          className="button"
          disabled={busy}
          onClick={() =>
            run(async () => {
              await refresh();
              setNotice("Saved ingestion results refreshed.");
            })
          }
        >
          Refresh ingestion
        </button>
        <span className="fine">Queued jobs do not run from this browser.</span>
      </div>
      <div className="semantic-case-grid margin-top">
        {state?.jobs
          .filter((job) => job.plan_id === plan.id)
          .map((job) => (
            <article key={job.id}>
              <div className="panel-heading">
                <strong>{job.filename}</strong>
                <span className="tag">{job.state.replaceAll("_", " ")}</span>
              </div>
              <p>
                {job.original_bytes.toLocaleString()} original bytes ·{" "}
                {job.extracted_chars.toLocaleString()} normalized characters ·{" "}
                {job.attempts} parser attempts
              </p>
              <a href={`/api${base}/${job.id}/original`}>
                Download preserved original
              </a>
              {job.last_error && (
                <p className="notice">{job.last_error.reason}</p>
              )}
              {job.warnings.map((warning, i) => (
                <p className="fine" key={i}>
                  {warning}
                </p>
              ))}
              {job.state === "queued" && (
                <details className="semantic-import">
                  <summary>Local operator instructions</summary>
                  <p className="fine">
                    Run once from apps/api using the fixture operator identity.
                    This does not activate a background worker.
                  </p>
                  <pre className="payload">{`../../.venv/Scripts/python.exe -m magnetron.document_worker --project ${projectId} --job ${job.id} --actor demoowner`}</pre>
                </details>
              )}
              {job.source_id && (
                <p>
                  Review the normalized source and its current status in{" "}
                  <a href="#context-library">Review the evidence</a>.
                </p>
              )}
              {job.state === "needs_transcript" && (
                <details className="semantic-import">
                  <summary>Supply reviewed missing-page text</summary>
                  <p>
                    Pages {job.missing_pages.join(", ")} have insufficient
                    native text. No OCR has run. Provide an original-bound
                    transcript or explicitly mark a genuinely blank page. Native
                    text pages cannot be replaced.
                  </p>
                  <form
                    onSubmit={(e) => {
                      e.preventDefault();
                      const f = new FormData(e.currentTarget);
                      run(async () => {
                        await api(`${base}/${job.id}/transcript`, {
                          expected_revision: job.revision,
                          original_digest: job.original_digest,
                          pages: JSON.parse(String(f.get("pages"))),
                          method: f.get("method"),
                          provenance: f.get("provenance"),
                          confirm_original_review: f.get("reviewed") === "on",
                        });
                        setNotice(
                          "Transcript bound to the exact original. Source approval remains separate.",
                        );
                      });
                    }}
                  >
                    <label className="field">
                      Missing-page transcript JSON
                      <textarea
                        name="pages"
                        rows={6}
                        maxLength={850000}
                        required
                        defaultValue={JSON.stringify(
                          job.missing_pages.map((page) => ({
                            page,
                            disposition: "transcribed",
                            text: "",
                          })),
                          null,
                          2,
                        )}
                      />
                    </label>
                    <label className="field">
                      Transcript provenance
                      <input
                        name="provenance"
                        minLength={20}
                        maxLength={1000}
                        required
                      />
                    </label>
                    <label className="field">
                      Transcript method
                      <select name="method">
                        <option value="owner_transcription">
                          Owner transcription
                        </option>
                        <option value="externally_obtained_ocr">
                          Previously obtained OCR text
                        </option>
                      </select>
                    </label>
                    <label className="research-consent">
                      <input type="checkbox" name="reviewed" required />I
                      reviewed the original pages and acknowledge this is an
                      owner assertion, not measured OCR accuracy.
                    </label>
                    <button className="button" disabled={busy}>
                      Bind reviewed transcript
                    </button>
                  </form>
                </details>
              )}
              <div className="actions margin-top">
                {!["review_ready", "canceled"].includes(job.state) && (
                  <button
                    className="button"
                    disabled={busy}
                    onClick={() =>
                      run(async () => {
                        await api(`${base}/${job.id}/cancel`, {
                          expected_revision: job.revision,
                        });
                      })
                    }
                  >
                    Cancel ingestion
                  </button>
                )}
                {["held", "running"].includes(job.state) && (
                  <button
                    className="button"
                    disabled={busy}
                    onClick={() =>
                      run(async () => {
                        await api(`${base}/${job.id}/recover`, {
                          expected_revision: job.revision,
                        });
                      })
                    }
                  >
                    Recover expired / held job
                  </button>
                )}
              </div>
            </article>
          ))}
      </div>
    </section>
  );
}
