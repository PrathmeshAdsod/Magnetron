import { useEffect, useState } from "react";
import { api } from "./client";
import type { Project } from "./types";
import DocumentIngestion from "./DocumentIngestion";
import CustomVerifiers from "./CustomVerifiers";

type Plan = {
  id: string;
  sequence: number;
  payload: {
    mode: string;
    rationale: string;
    needs: { key: string; question: string }[];
    jurisdiction: string;
    as_of: string;
    timezone?: string;
    max_age_hours: number;
    top_k: number;
    context_chars: number;
    allowed_domains: string[];
    retrieval_aliases?: string[][];
  };
};
type Source = {
  id: string;
  title: string;
  status: string;
  kind: string;
  digest: string;
  plan_id: string;
  attributes: {
    need_keys: string[];
    captured_at: string;
    jurisdiction: string;
    effective_from: string;
    effective_to: string | null;
    citations?: { title: string; url: string }[];
    ingestion_id?: string;
  };
};
type Grant = {
  id: string;
  plan_id: string;
  ceiling: number;
  reserved: number;
  spent: number;
  allow_row_gaps: boolean;
  revoked: boolean;
};
type Search = {
  id: string;
  status: string;
  payload: { public_query: string; row_reference?: string };
  source_id: string | null;
};
type State = {
  plan: Plan | null;
  snapshot: { id: string; sequence: number; digest: string } | null;
  sources: Source[];
  grants: Grant[];
  searches: Search[];
  ready: boolean;
  reason: string;
};
type Pack = {
  status: string;
  serialized_chunk_chars: number;
  budget_chars: number;
  semantic_support: string;
  chunks: {
    chunk_id: string;
    source_title: string;
    text: string;
    start: number;
    end: number;
    score: number;
    kind: string;
    citations: { title: string; url: string }[];
    locator?: Record<string, string | number>;
  }[];
};

export default function Context({
  project,
  role,
  onCreate,
}: {
  project: Project;
  role: string;
  onCreate: () => void;
}) {
  const [state, setState] = useState<State | null>(null),
    [error, setError] = useState(""),
    [notice, setNotice] = useState(""),
    [busy, setBusy] = useState(false),
    [editing, setEditing] = useState(false),
    [mode, setMode] = useState("grounded"),
    [selected, setSelected] = useState<(Source & { text: string }) | null>(
      null,
    ),
    [pack, setPack] = useState<Pack | null>(null),
    [draftText, setDraftText] = useState("");
  const [sourceDecision, setSourceDecision] = useState("approve");
  const prefix = `/projects/${project.id}/context`,
    plan = state?.plan;
  const grant = state
    ? [...state.grants]
        .reverse()
        .find((g) => g.plan_id === plan?.id && !g.revoked)
    : undefined;
  async function load() {
    setState(await api<State>(prefix));
  }
  useEffect(() => {
    setState(null);
    setError("");
    setSelected(null);
    setPack(null);
    setDraftText("");
    load().catch((e) => setError(e.message));
  }, [project.id, project.revision]);
  async function act(task: () => Promise<unknown>, message: string) {
    setBusy(true);
    setError("");
    try {
      await task();
      await load();
      setNotice(message);
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  if (!state)
    return (
      <section className="panel">
        <h2>Preparing the context workspace…</h2>
        {error && <p role="alert">{error}</p>}
      </section>
    );
  return (
    <div className="context-flow">
      {error && (
        <div className="notice error" role="alert">
          {error}
          <button onClick={() => load().catch((e) => setError(e.message))}>
            Reload context
          </button>
        </div>
      )}
      {notice && (
        <div className="notice" role="status">
          {notice}
        </div>
      )}
      <section className="context-hero panel">
        <div>
          <p className="eyebrow">Before the first sample</p>
          <h2>
            Better data starts
            <br />
            with the right context.
          </h2>
          <p>
            Define what needs evidence. Bring your documents, scope public
            research, then freeze a reviewed source set for each run.
          </p>
        </div>
        <div className="context-status">
          <span className="tag">
            {state.ready
              ? "Scope ready · quality unqualified"
              : "Context preparation required"}
          </span>
          <p>{state.reason}</p>
          <span className="fine">
            Private to this project · no cross-project retrieval
          </span>
        </div>
      </section>
      <div className="context-steps" aria-label="Context preparation steps">
        <span>01 Information needs</span>
        <span>02 Sources & research</span>
        <span>03 Review & freeze</span>
        <span>04 Retrieve for each row</span>
      </div>
      <section className="panel margin-top">
        <div className="panel-heading">
          <h2>1. The context plan</h2>
          {plan && <span className="tag">Plan v{plan.sequence}</span>}
        </div>
        {!plan || editing ? (
          <form
            key={plan?.id || "new"}
            onSubmit={(e) => {
              e.preventDefault();
              const f = new FormData(e.currentTarget);
              act(async () => {
                await api(`${prefix}/plans`, {
                  expected_sequence: plan?.sequence || 0,
                  mode: f.get("mode"),
                  rationale: f.get("rationale"),
                  needs:
                    f.get("mode") === "self_contained"
                      ? []
                      : String(f.get("needs"))
                          .split("\n")
                          .filter((s) => s.trim())
                          .map((s) => {
                            const i = s.indexOf("|");
                            if (i < 1)
                              throw new Error(
                                "Use key | information question for each need.",
                              );
                            return {
                              key: s.slice(0, i).trim(),
                              question: s.slice(i + 1).trim(),
                            };
                          }),
                  jurisdiction: f.get("jurisdiction"),
                  as_of: f.get("asof"),
                  timezone: f.get("timezone"),
                  max_age_hours: Number(f.get("freshness")),
                  top_k: Number(f.get("topk")),
                  context_chars: Number(f.get("chars")),
                  retrieval_aliases: JSON.parse(
                    String(f.get("aliases") || "[]"),
                  ),
                  allowed_domains: String(f.get("domains"))
                    .split("\n")
                    .map((s) => s.trim())
                    .filter(Boolean),
                });
                setEditing(false);
                setSelected(null);
                setPack(null);
              }, "Context plan versioned. New evidence review is required before another run.");
            }}
          >
            <div className="two-columns">
              <div>
                <label className="field">
                  Evidence requirement
                  <select
                    name="mode"
                    value={mode}
                    onChange={(e) => setMode(e.target.value)}
                  >
                    <option value="grounded">
                      Grounded in documents / current information
                    </option>
                    <option value="self_contained">
                      Self-contained authored task · no external facts
                    </option>
                  </select>
                </label>
                <label className="field">
                  Why does this evidence scope fit the task?
                  <textarea
                    name="rationale"
                    required
                    minLength={20}
                    maxLength={1500}
                    rows={3}
                    defaultValue={plan?.payload.rationale}
                  />
                </label>
                {mode === "grounded" && (
                  <label className="field">
                    Information needs · key | question
                    <textarea
                      name="needs"
                      required
                      rows={4}
                      maxLength={6000}
                      placeholder={
                        "policy | What does the authorized return policy permit?\nexceptions | When must an exception be escalated?"
                      }
                      defaultValue={plan?.payload.needs
                        .map((n) => `${n.key} | ${n.question}`)
                        .join("\n")}
                    />
                    <span className="field-hint">
                      Use short lowercase keys. These are coverage requirements,
                      not proof that a source answers them.
                    </span>
                  </label>
                )}
              </div>
              <div>
                <div className="two-columns">
                  <label className="field">
                    Jurisdiction / policy scope
                    <input
                      name="jurisdiction"
                      required
                      minLength={2}
                      maxLength={150}
                      placeholder="e.g. India · central law"
                      defaultValue={plan?.payload.jurisdiction}
                    />
                  </label>
                  <label className="field">
                    Facts effective as of
                    <input
                      name="asof"
                      type="date"
                      required
                      defaultValue={
                        plan?.payload.as_of ||
                        new Date().toISOString().slice(0, 10)
                      }
                    />
                  </label>
                  <label className="field">
                    Facts timezone
                    <input
                      name="timezone"
                      defaultValue={plan?.payload.timezone || "UTC"}
                      required
                      minLength={2}
                      maxLength={80}
                    />
                    <span className="field-hint">
                      Explicit IANA zone for the date boundary, such as UTC or
                      Asia/Kolkata. Jurisdiction does not infer a timezone.
                    </span>
                  </label>
                </div>
                <label className="field">
                  Maximum source age · hours
                  <input
                    name="freshness"
                    type="number"
                    min={1}
                    max={87600}
                    required
                    defaultValue={plan?.payload.max_age_hours || 24}
                  />
                  <span className="field-hint">
                    Age is measured from capture. Reviewing old content again
                    does not refresh it.
                  </span>
                </label>
                <label className="field">
                  Approved public source domains · one per line
                  <textarea
                    name="domains"
                    rows={3}
                    maxLength={5000}
                    placeholder={"example.gov\nregulator.example"}
                    defaultValue={plan?.payload.allowed_domains.join("\n")}
                  />
                  <span className="field-hint">
                    Only needed for search. Domain scope alone does not
                    establish authority or accuracy.
                  </span>
                </label>
                <details>
                  <summary>Retrieval limits</summary>
                  <div className="two-columns">
                    <label className="field">
                      Maximum chunks per row
                      <input
                        name="topk"
                        type="number"
                        min={1}
                        max={8}
                        required
                        defaultValue={plan?.payload.top_k || 4}
                      />
                    </label>
                    <label className="field">
                      Context character budget
                      <input
                        name="chars"
                        type="number"
                        min={1000}
                        max={12000}
                        required
                        defaultValue={plan?.payload.context_chars || 4000}
                      />
                    </label>
                  </div>
                  <p className="fine">
                    A conservative character cap includes chunk metadata.
                    Model-specific token accounting is required before live
                    generation.
                  </p>
                  <label className="field">
                    Explicit query aliases (JSON, optional)
                    <textarea
                      name="aliases"
                      rows={3}
                      maxLength={6000}
                      defaultValue={JSON.stringify(
                        plan?.payload.retrieval_aliases || [],
                      )}
                    />
                    <small>
                      Reviewed equivalent terms, such as [["reimbursement",
                      "refund"]]. These improve matching only; they do not
                      establish factual or semantic equivalence.
                    </small>
                  </label>
                </details>
              </div>
            </div>
            <div className="actions">
              <button className="button primary" disabled={busy}>
                Save context plan →
              </button>
              {plan && (
                <button
                  type="button"
                  className="button"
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
              <dt>Information needs</dt>
              <dd>
                {plan.payload.needs.map((n) => (
                  <p key={n.key}>
                    <strong>{n.key}</strong> · {n.question}
                  </p>
                ))}
                {!plan.payload.needs.length &&
                  "Explicitly self-contained; no external factual evidence required."}
              </dd>
              <dt>Scope</dt>
              <dd>
                {plan.payload.jurisdiction} · effective {plan.payload.as_of} ·
                maximum age {plan.payload.max_age_hours}h
              </dd>
              <dt>Row context</dt>
              <dd>
                Up to {plan.payload.top_k} chunks ·{" "}
                {plan.payload.context_chars.toLocaleString()} characters ·
                bounded lexical retrieval
              </dd>
              <dt>Rationale</dt>
              <dd>{plan.payload.rationale}</dd>
              <dt>Search domains</dt>
              <dd>
                {plan.payload.allowed_domains.join(", ") ||
                  "No web scope configured"}
              </dd>
            </dl>
            <button
              className="button"
              disabled={busy}
              onClick={() => {
                setMode(plan.payload.mode);
                setEditing(true);
              }}
            >
              Revise context plan
            </button>
          </>
        )}
      </section>
      {plan && !editing && (
        <>
          {plan.payload.mode === "grounded" && (
            <div className="context-columns margin-top">
              <section className="panel">
                <p className="eyebrow">2A · Your documents</p>
                <h2>Keep internal knowledge private.</h2>
                <p>
                  Plain UTF-8 text and Markdown, up to 24,000 characters per
                  document. Local storage only in this build. Nothing here is
                  sent to OpenAI.
                </p>
                <form
                  onSubmit={(e) => {
                    e.preventDefault();
                    const f = new FormData(e.currentTarget);
                    act(async () => {
                      await api(`${prefix}/documents`, {
                        plan_id: plan.id,
                        title: f.get("title"),
                        text: draftText,
                        need_keys: f.getAll("need"),
                        jurisdiction: f.get("jurisdiction"),
                        effective_from: f.get("from"),
                        effective_to: f.get("to") || null,
                        rights_confirmed: f.get("rights") === "on",
                      });
                      setDraftText("");
                    }, "Document captured as immutable chunks. Review it before inclusion.");
                  }}
                >
                  <label className="field">
                    Document title
                    <input
                      name="title"
                      required
                      minLength={3}
                      maxLength={200}
                    />
                  </label>
                  <label className="field">
                    Choose a .txt or .md file
                    <input
                      type="file"
                      accept=".txt,.md,text/plain,text/markdown"
                      onChange={async (e) => {
                        const file = e.target.files?.[0];
                        if (!file) return;
                        if (
                          !/\.(txt|md)$/i.test(file.name) ||
                          file.size > 96000
                        ) {
                          setError(
                            "Choose a UTF-8 .txt or .md file within the document limit.",
                          );
                          return;
                        }
                        try {
                          const text = new TextDecoder("utf-8", {
                            fatal: true,
                          }).decode(await file.arrayBuffer());
                          if (text.length > 24000 || text.includes("\0"))
                            throw new Error(
                              "Document exceeds the text limit or contains binary content.",
                            );
                          setDraftText(text);
                        } catch (err) {
                          setError((err as Error).message);
                        }
                      }}
                    />
                  </label>
                  <label className="field">
                    Document text
                    <textarea
                      value={draftText}
                      onChange={(e) => setDraftText(e.target.value)}
                      required
                      minLength={20}
                      maxLength={24000}
                      rows={5}
                    />
                  </label>
                  <fieldset className="context-fieldset">
                    <legend>Information needs this document addresses</legend>
                    {plan.payload.needs.map((n) => (
                      <label className="check-label" key={n.key}>
                        <input type="checkbox" name="need" value={n.key} />
                        {n.key}
                      </label>
                    ))}
                  </fieldset>
                  <label className="field">
                    Jurisdiction / policy scope
                    <input
                      name="jurisdiction"
                      required
                      defaultValue={plan.payload.jurisdiction}
                    />
                  </label>
                  <div className="two-columns">
                    <label className="field">
                      Effective from
                      <input
                        name="from"
                        type="date"
                        required
                        defaultValue={plan.payload.as_of}
                      />
                    </label>
                    <label className="field">
                      Effective through · optional
                      <input name="to" type="date" />
                    </label>
                  </div>
                  <label className="check-label">
                    <input name="rights" type="checkbox" required />I have
                    permission to store and use this document for this project.
                  </label>
                  <button className="button primary" disabled={busy}>
                    Capture private document →
                  </button>
                </form>
              </section>
              <section className="panel">
                <p className="eyebrow">2B · Public research</p>
                <h2>Research within a clear scope.</h2>
                <p>
                  OpenAI web-search adapter prepared. Live Internet calls are
                  disabled. The local search fixture tests queueing, limits and
                  review using fictional policy notes.
                </p>
                {!grant ? (
                  <form
                    onSubmit={(e) => {
                      e.preventDefault();
                      const f = new FormData(e.currentTarget);
                      act(
                        () =>
                          api(`${prefix}/search-authorizations`, {
                            plan_id: plan.id,
                            ceiling: Number(f.get("ceiling")),
                            allow_row_gaps: f.get("gaps") === "on",
                            fixture_only: true,
                          }),
                        "Separate fixture search scope saved. No paid call authorized.",
                      );
                    }}
                  >
                    <label className="field">
                      Search ceiling · fixture calls
                      <input
                        name="ceiling"
                        type="number"
                        min={1}
                        max={20}
                        required
                      />
                    </label>
                    <label className="check-label">
                      <input name="gaps" type="checkbox" />
                      Include row-level evidence gap searches in this scope.
                    </label>
                    <label className="check-label">
                      <input type="checkbox" required />
                      Authorize local authored search fixtures only.
                    </label>
                    <button
                      className="button"
                      disabled={busy || !plan.payload.allowed_domains.length}
                    >
                      Authorize search fixture scope
                    </button>
                  </form>
                ) : (
                  <>
                    <div className="context-meter">
                      <strong>
                        {grant.spent} used · {grant.reserved} reserved
                      </strong>
                      <span>of {grant.ceiling} fixture calls</span>
                    </div>
                    <button
                      className="button"
                      disabled={busy}
                      onClick={() =>
                        act(
                          () =>
                            api(
                              `${prefix}/search-authorizations/${grant.id}/revoke`,
                              {},
                            ),
                          "Search scope stopped. Unsubmitted reservations are released; possible execution retains exposure.",
                        )
                      }
                    >
                      Stop this search scope
                    </button>
                    <form
                      onSubmit={(e) => {
                        e.preventDefault();
                        const f = new FormData(e.currentTarget);
                        act(
                          () =>
                            api(`${prefix}/searches`, {
                              grant_id: grant.id,
                              need_key: f.get("need"),
                              public_query: f.get("query"),
                              public_query_confirmed: f.get("public") === "on",
                              row_reference: f.get("row") || null,
                            }),
                          "Search intent reserved and queued. Equivalent gaps reuse their existing operation.",
                        );
                      }}
                    >
                      <label className="field">
                        Information need
                        <select name="need">
                          {plan.payload.needs.map((n) => (
                            <option key={n.key} value={n.key}>
                              {n.key}
                            </option>
                          ))}
                        </select>
                      </label>
                      <label className="field">
                        Public search query
                        <textarea
                          name="query"
                          required
                          minLength={10}
                          maxLength={500}
                          rows={3}
                        />
                        <span className="field-hint">
                          Use public terms only. Never paste internal document
                          text, private row contents or identifiers.
                        </span>
                      </label>
                      {grant.allow_row_gaps && (
                        <label className="field">
                          Row reference · optional
                          <input
                            name="row"
                            maxLength={80}
                            placeholder="Internal reference kept out of the search request"
                          />
                        </label>
                      )}
                      <label className="check-label">
                        <input name="public" type="checkbox" required />
                        This query contains only information approved for public
                        search.
                      </label>
                      <button
                        className="button"
                        disabled={
                          busy || grant.spent + grant.reserved >= grant.ceiling
                        }
                      >
                        Queue fixture search →
                      </button>
                    </form>
                  </>
                )}
                <div className="context-jobs">
                  {state.searches.map((job) => (
                    <div className="context-job" key={job.id}>
                      <div>
                        <strong>{job.payload.public_query}</strong>
                        <small>
                          {job.status.replaceAll("_", " ")}
                          {job.payload.row_reference && " · row gap"}
                        </small>
                      </div>
                      {job.status === "queued" && (
                        <button
                          className="button"
                          disabled={busy}
                          onClick={() =>
                            act(
                              () =>
                                api(
                                  `${prefix}/development/searches/${job.id}/step`,
                                  {},
                                ),
                              "Authored search note captured for review. No web search occurred.",
                            )
                          }
                        >
                          Run fixture
                        </button>
                      )}
                    </div>
                  ))}
                </div>
              </section>
            </div>
          )}
          {plan.payload.mode === "grounded" && (
            <DocumentIngestion
              projectId={project.id}
              plan={plan}
              owner={role === "owner"}
              onChanged={load}
            />
          )}
          <section className="panel margin-top" id="context-library">
            <div className="panel-heading">
              <h2>3. Review the evidence</h2>
              <span className="tag">
                {
                  state.sources.filter(
                    (s) => s.plan_id === plan.id && s.status === "approved",
                  ).length
                }{" "}
                approved sources
              </span>
            </div>
            <p>
              Check authority, applicability, effective dates, contradictions
              and usage rights. Approval records your review; it does not
              establish factual correctness.
            </p>
            <div className="context-source-list">
              {state.sources
                .filter((s) => s.plan_id === plan.id)
                .map((source) => (
                  <div className="context-source" key={source.id}>
                    <span className="source-icon" aria-hidden="true">
                      ↗
                    </span>
                    <div>
                      <strong>{source.title}</strong>
                      <small>
                        {source.kind.replaceAll("_", " ")} ·{" "}
                        {source.attributes.need_keys.join(", ")} ·{" "}
                        {source.status.replaceAll("_", " ")}
                      </small>
                    </div>
                    <button
                      className="button"
                      disabled={busy}
                      onClick={() =>
                        act(async () => {
                          setSelected(
                            await api(`${prefix}/sources/${source.id}`),
                          );
                          setSourceDecision("approve");
                        }, "Source opened for review.")
                      }
                    >
                      Inspect source
                    </button>
                  </div>
                ))}
              {!state.sources.some((s) => s.plan_id === plan.id) && (
                <div className="context-empty">
                  {plan.payload.mode === "self_contained"
                    ? "No external sources requested. The explicit self-contained scope can be frozen."
                    : "Your evidence library is empty. Add a document or run an authored search fixture."}
                </div>
              )}
            </div>
            {selected && selected.plan_id === plan.id && (
              <div className="source-review">
                <div className="panel-heading">
                  <h3>{selected.title}</h3>
                  <button className="button" onClick={() => setSelected(null)}>
                    Close source
                  </button>
                </div>
                <pre>{selected.text}</pre>
                <dl className="details">
                  <dt>Policy scope</dt>
                  <dd>{selected.attributes.jurisdiction}</dd>
                  <dt>Effective period</dt>
                  <dd>
                    {selected.attributes.effective_from} through{" "}
                    {selected.attributes.effective_to || "no end date supplied"}
                  </dd>
                  <dt>Captured</dt>
                  <dd>{selected.attributes.captured_at}</dd>
                  <dt>Evidence type</dt>
                  <dd>
                    {selected.kind.replaceAll("_", " ")} · source assertions
                    require review
                  </dd>
                </dl>
                <div className="digest">
                  <span>Source SHA-256</span>
                  <code>{selected.digest}</code>
                </div>
                {selected.attributes.citations?.map((c, i) => (
                  <a key={i} href={c.url} target="_blank" rel="noreferrer">
                    {c.title} ↗
                  </a>
                ))}
                <form
                  key={selected.id + selected.status}
                  onSubmit={(e) => {
                    e.preventDefault();
                    const f = new FormData(e.currentTarget);
                    act(async () => {
                      await api(`${prefix}/sources/${selected.id}/review`, {
                        decision: f.get("decision"),
                        reason: f.get("reason"),
                        confirm_original_review:
                          f.get("originalReviewed") === "on",
                      });
                      setSelected(null);
                      setPack(null);
                    }, "Source decision recorded. Revocation immediately blocks affected unfinished runs.");
                  }}
                >
                  <label className="field">
                    Review decision
                    <select
                      name="decision"
                      value={sourceDecision}
                      onChange={(e) => setSourceDecision(e.target.value)}
                    >
                      <option value="approve">
                        Approve for this evidence scope
                      </option>
                      <option value="quarantine">
                        Quarantine · unresolved or conflicting
                      </option>
                      <option value="revoke">Revoke · stop future use</option>
                    </select>
                  </label>
                  {selected.kind === "ingested_document" && (
                    <>
                      <p className="fine">
                        Extraction is unqualified. Compare the preserved
                        original, all material pages/sections and the normalized
                        text before approving. Missing OCR/complex layout is not
                        silently certified.
                      </p>
                      <a
                        href={`/api/projects/${project.id}/context/ingestions/${selected.attributes.ingestion_id}/original`}
                      >
                        Download original for source review
                      </a>
                      <label className="research-consent">
                        <input
                          type="checkbox"
                          name="originalReviewed"
                          required={sourceDecision === "approve"}
                        />
                        I inspected the original and normalized evidence and
                        accept the stated extraction scope.
                      </label>
                    </>
                  )}
                  <label className="field">
                    Review rationale
                    <textarea
                      name="reason"
                      minLength={10}
                      maxLength={500}
                      required
                      rows={2}
                    />
                  </label>
                  <button
                    className="button"
                    disabled={busy || selected.status === "revoked"}
                  >
                    Record source decision
                  </button>
                </form>
              </div>
            )}
            <div className="context-freeze">
              <div>
                <strong>Freeze the reviewed context</strong>
                <p className="fine">
                  Runs pin this version. New snapshots invalidate unfinished
                  approvals. Sources that become stale or revoked stop further
                  admission.
                </p>
              </div>
              <button
                className="button primary"
                disabled={busy}
                onClick={() =>
                  act(
                    () =>
                      api(`${prefix}/snapshots`, {
                        plan_id: plan.id,
                        expected_snapshot_sequence:
                          state.snapshot?.sequence || 0,
                      }),
                    "Evidence snapshot frozen. It is available for requirement-bound research.",
                  )
                }
              >
                Freeze evidence snapshot →
              </button>
            </div>
            {state.snapshot && (
              <div className="digest">
                <span>Snapshot v{state.snapshot.sequence}</span>
                <code>{state.snapshot.digest}</code>
              </div>
            )}
          </section>
          {state.snapshot && plan.payload.mode === "grounded" && (
            <section className="panel margin-top">
              <div className="panel-heading">
                <h2>4. Inspect what a row receives</h2>
                <span className="tag">
                  Local hybrid ranking · support unqualified
                </span>
              </div>
              <p>
                Retrieve a small evidence pack with exact document offsets. A
                match is a candidate, not a verified answer. Empty results hold
                generation and call for scoped research.
              </p>
              <form
                className="context-query"
                onSubmit={(e) => {
                  e.preventDefault();
                  const f = new FormData(e.currentTarget);
                  act(
                    async () =>
                      setPack(
                        await api(`${prefix}/retrieve`, {
                          snapshot_id: state.snapshot!.id,
                          need_key: f.get("need"),
                          query: f.get("query"),
                        }),
                      ),
                    "Retrieval completed locally. No embedding or web call made.",
                  );
                }}
              >
                <label className="field">
                  Information need
                  <select name="need">
                    {plan.payload.needs.map((n) => (
                      <option key={n.key} value={n.key}>
                        {n.key}
                      </option>
                    ))}
                  </select>
                </label>
                <label className="field">
                  Row question / context query
                  <input name="query" required minLength={3} maxLength={1000} />
                </label>
                <button className="button" disabled={busy}>
                  Inspect retrieval
                </button>
              </form>
              {pack && (
                <div className="context-pack" role="status">
                  <p>
                    <strong>
                      {pack.status === "evidence_gap"
                        ? "Evidence gap · hold this row"
                        : `${pack.chunks.length} candidate chunks`}
                    </strong>{" "}
                    · {pack.serialized_chunk_chars.toLocaleString()} /{" "}
                    {pack.budget_chars.toLocaleString()} characters
                  </p>
                  {pack.chunks.map((c) => (
                    <article key={c.chunk_id}>
                      <div>
                        <strong>{c.source_title}</strong>
                        <small>
                          Characters {c.start}–{c.end} · retrieval score{" "}
                          {c.score}
                        </small>
                      </div>
                      {c.locator && (
                        <p className="fine">
                          {Object.entries(c.locator)
                            .map(([key, value]) => `${key}: ${value}`)
                            .join(" · ")}
                        </p>
                      )}
                      <p>{c.text}</p>
                      <code>{c.chunk_id}</code>
                    </article>
                  ))}
                  {pack.status === "evidence_gap" && (
                    <p>
                      No suitable lexical candidate. Prepare a public-safe query
                      above, capture new evidence, review it and freeze a new
                      snapshot. The current run cannot silently adopt new
                      sources.
                    </p>
                  )}
                </div>
              )}
            </section>
          )}
          <CustomVerifiers project={project} owner={role === "owner"} />
          <div className="actions margin-top">
            <button
              className="button primary"
              disabled={!state.ready || busy}
              onClick={onCreate}
            >
              {project.mode === "improve"
                ? "Continue to dataset improvement"
                : "Continue to dataset creation"}{" "}
              →
            </button>
            <span className="fine">
              Snapshot review covers scope. Scientific qualification remains a
              separate gate.
            </span>
          </div>
        </>
      )}
    </div>
  );
}
