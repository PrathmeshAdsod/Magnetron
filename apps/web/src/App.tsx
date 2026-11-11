import React, { useEffect, useRef, useState } from "react";
import type { Checkpoint, Detail, Project, Row, Run } from "./types";
import Creation from "./Creation";
import DatasetWorkflow from "./DatasetWorkflow";
import Context from "./Context";
import Research from "./Research";
import Workbench from "./Workbench";
import LocalEvaluation from "./LocalEvaluation";
import { api } from "./client";

const families = [
  "Language & Reasoning",
  "Agents & Computer Use",
  "Images",
  "Video",
  "Audio & Speech",
  "Tables & Time Series",
  "Robotics & 3D",
];
type View =
  | "overview"
  | "dataset"
  | "improve"
  | "changes"
  | "versions"
  | "evidence"
  | "brief"
  | "creation"
  | "context"
  | "research"
  | "media-review"
  | "workbench";
// The workbench remains local and does not change the production capability catalog.
function Glyph({ name = "arrow" }: { name?: string }) {
  const paths: Record<string, React.ReactNode> = {
    arrow: (
      <>
        <path d="M4 12h16m-6-6 6 6-6 6" />
      </>
    ),
    grid: (
      <>
        <rect x="4" y="4" width="6" height="6" rx="1" />
        <rect x="14" y="4" width="6" height="6" rx="1" />
        <rect x="4" y="14" width="6" height="6" rx="1" />
        <rect x="14" y="14" width="6" height="6" rx="1" />
      </>
    ),
    data: (
      <>
        <ellipse cx="12" cy="6" rx="8" ry="3" />
        <path d="M4 6v6c0 4 16 4 16 0V6M4 12v6c0 4 16 4 16 0v-6" />
      </>
    ),
    improve: (
      <>
        <path d="m4 17 6-6 4 3 6-9m-6 0h6v6" />
      </>
    ),
    version: (
      <>
        <circle cx="7" cy="5" r="2" />
        <circle cx="7" cy="19" r="2" />
        <circle cx="17" cy="10" r="2" />
        <path d="M7 7v10m0-5h5a5 5 0 0 0 5-5" />
      </>
    ),
    check: <path d="m5 12 4 4L19 6" />,
    lock: (
      <>
        <rect x="5" y="10" width="14" height="11" rx="2" />
        <path d="M8 10V6a4 4 0 0 1 8 0v4" />
      </>
    ),
    file: (
      <>
        <path d="M14 3H5v18h14V8zM14 3v5h5M8 12h8m-8 4h6" />
      </>
    ),
    plus: <path d="M12 5v14M5 12h14" />,
    down: <path d="m6 9 6 6 6-6" />,
    back: <path d="m13 5-7 7 7 7M6 12h14" />,
  };
  return (
    <svg
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.5"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      {paths[name] || paths.file}
    </svg>
  );
}
function Tag({ children }: { children: React.ReactNode }) {
  return <span className="tag">{children}</span>;
}
function Button({
  children,
  onClick,
  primary = false,
  disabled = false,
}: {
  children: React.ReactNode;
  onClick?: () => void;
  primary?: boolean;
  disabled?: boolean;
}) {
  return (
    <button
      className={"button " + (primary ? "primary" : "")}
      onClick={onClick}
      disabled={disabled}
    >
      {children}
    </button>
  );
}
function Modal({
  title,
  children,
  onClose,
}: {
  title: string;
  children: React.ReactNode;
  onClose: () => void;
}) {
  const ref = useRef<HTMLDialogElement>(null),
    opener = useRef(document.activeElement as HTMLElement);
  useEffect(() => {
    ref.current?.showModal();
    ref.current?.querySelector("button")?.focus();
    return () => opener.current?.focus();
  }, []);
  return (
    <dialog
      ref={ref}
      aria-labelledby="modal-title"
      onCancel={onClose}
      onClose={onClose}
      onKeyDown={(e) => {
        if (e.key !== "Tab") return;
        const items = [
          ...e.currentTarget.querySelectorAll<HTMLElement>(
            "button:not(:disabled),input:not(:disabled),select:not(:disabled),textarea:not(:disabled),a[href]",
          ),
        ];
        if (e.shiftKey && document.activeElement === items[0]) {
          e.preventDefault();
          items.at(-1)?.focus();
        } else if (!e.shiftKey && document.activeElement === items.at(-1)) {
          e.preventDefault();
          items[0]?.focus();
        }
      }}
    >
      <div className="modal-heading">
        <span className="eyebrow">Magnetron workspace</span>
        <button
          className="icon-button"
          onClick={onClose}
          aria-label="Close dialog"
          autoFocus
        >
          ×
        </button>
      </div>
      <h2 id="modal-title">{title}</h2>
      {children}
    </dialog>
  );
}

export default function App() {
  const route = new URLSearchParams(location.search);
  const [workspaceName, setWorkspaceName] = useState("Your workspace");
  const [projects, setProjects] = useState<Project[]>([]),
    [pid, setPid] = useState(route.get("project") || ""),
    [view, setView] = useState<View>((route.get("view") as View) || "overview"),
    [detail, setDetail] = useState<Detail | null>(null),
    [rows, setRows] = useState<Row[]>([]),
    [selectedVersion, setSelectedVersion] = useState(""),
    [rowId, setRowId] = useState(""),
    [changeId, setChangeId] = useState("C1");
  const [busy, setBusy] = useState(false),
    [loading, setLoading] = useState(true),
    [error, setError] = useState(""),
    [notice, setNotice] = useState(""),
    [newOpen, setNewOpen] = useState(false),
    [releaseOpen, setReleaseOpen] = useState(false),
    [mode, setMode] = useState<"create" | "improve">("create"),
    [runId, setRunId] = useState("");
  useEffect(() => {
    api<{ account: string }>("/session")
      .then((s) => setWorkspaceName(s.account))
      .catch(() => {});
  }, []);
  const project = detail?.project,
    head = detail?.checkpoints.find((c) => c.id === project?.head),
    checkpoint =
      detail?.checkpoints.find((c) => c.id === selectedVersion) || head;
  const run = detail?.runs.find((r) => r.id === runId) || detail?.runs[0],
    change = run?.changes.find((c) => c.id === changeId) || run?.changes[0],
    row = rows.find((r) => r.id === rowId) || rows[0];
  const canEdit = detail?.role !== "viewer",
    canRelease = detail?.role === "owner";
  function go(next: View, projectId = pid) {
    setView(next);
    setPid(projectId);
    setError("");
    setNotice("");
    history.pushState(
      {},
      "",
      projectId ? `?project=${projectId}&view=${next}` : "?view=overview",
    );
    window.scrollTo(0, 0);
    requestAnimationFrame(() => document.getElementById("page-title")?.focus());
  }
  async function refresh(projectId = pid) {
    const list = await api<Project[]>("/projects");
    setProjects(list);
    if (projectId) {
      const d = await api<Detail>(`/projects/${projectId}`);
      setDetail(d);
      return d;
    }
    return null;
  }
  useEffect(() => {
    let active = true;
    setLoading(true);
    setError("");
    (async () => {
      try {
        const list = await api<Project[]>("/projects");
        if (active) setProjects(list);
        if (pid) {
          const d = await api<Detail>(`/projects/${pid}`);
          if (active) {
            setDetail(d);
            setSelectedVersion(d.project.head || "");
            setRunId("");
          }
        } else if (active) setDetail(null);
      } catch (e) {
        if (active) setError((e as Error).message);
      } finally {
        if (active) setLoading(false);
      }
    })();
    return () => {
      active = false;
    };
  }, [pid]);
  const rowCheckpoint =
    view === "changes" && run ? run.base_id : checkpoint?.id;
  useEffect(() => {
    let active = true;
    if (!pid || !rowCheckpoint) {
      setRows([]);
      return;
    }
    api<Row[]>(`/projects/${pid}/checkpoints/${rowCheckpoint}/rows`)
      .then((data) => {
        if (active) {
          setRows(data);
          setRowId(data[0]?.id || "");
        }
      })
      .catch((e) => {
        if (active) setError(e.message);
      });
    return () => {
      active = false;
    };
  }, [pid, rowCheckpoint]);
  useEffect(() => {
    const back = () => {
      const p = new URLSearchParams(location.search);
      setPid(p.get("project") || "");
      setView((p.get("view") as View) || "overview");
    };
    window.addEventListener("popstate", back);
    return () => window.removeEventListener("popstate", back);
  }, []);
  async function act(work: () => Promise<void>) {
    setBusy(true);
    setError("");
    try {
      await work();
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  async function loadFixture() {
    await act(async () => {
      await api(`/projects/${pid}/fixture-checkpoint`, {});
      const d = await refresh();
      setSelectedVersion(d?.project.head || "");
      setNotice(
        "Eight authored fixture rows saved as an immutable starting checkpoint.",
      );
    });
  }
  async function decide(decision: "accept" | "reject") {
    if (!run || !change) return;
    await act(async () => {
      const updated = await api<Run>(
        `/projects/${pid}/improvements/${run.id}/decisions`,
        { expected_revision: run.revision, change_id: change.id, decision },
      );
      setRunId(updated.id);
      await refresh();
      setNotice(
        "Direction saved. Changed decisions invalidate previous checks.",
      );
    });
  }
  const pageTitles: Record<View, string> = {
    "media-review": "Project media review",
    overview: "Project overview",
    creation: "Create your dataset",
    context: "Sources & context",
    research: "Research & evaluation",
    workbench: "Advanced workflows & improvement",
    dataset: "Your dataset",
    improve: "Improve from a checkpoint",
    changes: "Review the proposed changes",
    versions: "Dataset checkpoints",
    evidence: "Evidence & evaluation history",
    brief: "The dataset brief",
  };
  const pending =
    run?.changes.filter((c) => c.decision === "pending").length || 0;
  return (
    <>
      <a className="skip" href="#main">
        Skip to content
      </a>
      <div className="implementation-bar">
        <span>
          <i />
          Local implementation · fictional workspace · authored fixtures
        </span>
        <span>No inference, spending or cloud services connected</span>
      </div>
      <div className="workspace">
        <aside className="sidebar">
          <a
            className="wordmark"
            href="http://127.0.0.1:4173/prototypes/01-studio.html"
          >
            magnetron
          </a>
          <div className="workspace-switch">
            <span className="avatar">Y</span>
            <div>
              <strong>{workspaceName}</strong>
              <small>Local account</small>
            </div>
            <Glyph name="down" />
          </div>
          <p className="nav-label">Workspace</p>
          <button
            className={"nav-item " + (!pid ? "active" : "")}
            onClick={() => go("overview", "")}
          >
            <Glyph name="grid" />
            All projects<span className="count">{projects.length}</span>
          </button>
          {pid && (
            <>
              <p className="nav-label project-nav-label">This project</p>
              <nav aria-label="Project navigation">
                {(
                  [
                    "overview",
                    "brief",
                    "context",
                    "creation",
                    "dataset",
                    "improve",
                    "versions",
                    "evidence",
                    "research",
                    "workbench",
                  ] as View[]
                ).map((v, i) => (
                  <button
                    key={v}
                    className={
                      "nav-item " +
                      (view === v || (v === "improve" && view === "changes")
                        ? "active"
                        : "")
                    }
                    onClick={() => go(v)}
                  >
                    <Glyph
                      name={
                        [
                          "grid",
                          "file",
                          "file",
                          "plus",
                          "data",
                          "improve",
                          "version",
                          "check",
                          "improve",
                          "check",
                        ][i]
                      }
                    />
                    {
                      [
                        "Overview",
                        "Dataset brief",
                        "Sources & context",
                        "Create dataset",
                        "Dataset",
                        "Improvement",
                        "Checkpoints",
                        "Evidence",
                        "Research & evaluation",
                        "Advanced workflows",
                      ][i]
                    }
                  </button>
                ))}
              </nav>
            </>
          )}
          <div className="sidebar-bottom">
            <Glyph name="lock" />
            <strong>Private to each project</strong>
            <p>
              Sources, feedback and dataset versions stay within their project.
            </p>
          </div>
        </aside>
        <div className="main-wrap">
          <header className="topbar">
            <div className="breadcrumb">
              <button onClick={() => go("overview", "")}>Workspace</button>
              {pid && (
                <>
                  <span>/</span>
                  <strong>{project?.title || "Project"}</strong>
                </>
              )}
            </div>
            <span className="account-avatar" aria-label="Local account">
              Y
            </span>
          </header>
          <main id="main" tabIndex={-1}>
            {error && (
              <div className="notice error" role="alert">
                <strong>Something needs attention.</strong>
                <p>{error}</p>
                <button
                  onClick={() =>
                    act(async () => {
                      await refresh();
                      setNotice("Workspace reloaded.");
                    })
                  }
                >
                  Reload current data
                </button>
              </div>
            )}
            {notice && (
              <div className="notice" role="status">
                {notice}
              </div>
            )}
            {loading ? (
              <section className="loading" aria-live="polite">
                <div className="skeleton" />
                <h1 id="page-title" tabIndex={-1}>
                  Opening your workspace…
                </h1>
                <p>Loading project-scoped state from the local API.</p>
              </section>
            ) : !pid ? (
              <>
                <div className="page-heading">
                  <div>
                    <p className="eyebrow">Workspace / Projects</p>
                    <h1 id="page-title" tabIndex={-1}>
                      A place for every dataset.
                    </h1>
                    <p>
                      Create something new, or make an existing dataset better.
                    </p>
                  </div>
                  <Button
                    primary
                    onClick={() => {
                      setMode("create");
                      setNewOpen(true);
                    }}
                  >
                    <Glyph name="plus" />
                    New project
                  </Button>
                </div>
                <div className="project-grid">
                  {projects.map((p) => (
                    <button
                      className="project-card"
                      key={p.id}
                      onClick={() => go("overview", p.id)}
                    >
                      <div className="project-card-top">
                        <span className="project-icon">
                          <Glyph
                            name={p.mode === "improve" ? "improve" : "data"}
                          />
                        </span>
                        <Tag>
                          {p.mode === "improve"
                            ? "Improve a dataset"
                            : "Create a dataset"}
                        </Tag>
                      </div>
                      <h2>{p.title}</h2>
                      <p>{p.goal}</p>
                      <div className="project-meta">
                        <span>{p.family}</span>
                        <Glyph />
                      </div>
                      <div className="project-card-footer">
                        <Glyph name="lock" />
                        Isolated project
                        <span>{p.head ? "Checkpoint saved" : "Draft"}</span>
                      </div>
                    </button>
                  ))}
                  <button
                    className="new-project-card"
                    onClick={() => {
                      setMode("improve");
                      setNewOpen(true);
                    }}
                  >
                    <span className="project-icon">
                      <Glyph name="plus" />
                    </span>
                    <h2>Start with your next goal.</h2>
                    <p>
                      One account. Separate project context, sources and
                      versions.
                    </p>
                  </button>
                </div>
                <div className="workspace-note">
                  <Glyph name="lock" />
                  <div>
                    <strong>Connected account. Independent projects.</strong>
                    <p>
                      Nothing is shared between projects automatically. A future
                      sharing feature will need explicit source, purpose and
                      access approval.
                    </p>
                  </div>
                </div>
              </>
            ) : project ? (
              <>
                <div className="page-heading">
                  <div>
                    <p className="eyebrow">
                      {project.mode === "improve"
                        ? "Dataset improvement"
                        : "Dataset creation"}{" "}
                      / {view === "changes" ? "Improvement" : view}
                    </p>
                    <h1 id="page-title" tabIndex={-1}>
                      {pageTitles[view] || pageTitles.overview}
                    </h1>
                    <p>
                      {view === "overview"
                        ? project.goal
                        : view === "improve"
                          ? "Understand the dataset, test a focused change, then create a new version."
                          : view === "dataset"
                            ? "Inspect the checkpoint without editing the original."
                            : view === "changes"
                              ? "Keep the intent. Inspect the impact. Decide row by row."
                              : view === "versions"
                                ? "A new checkpoint records changes; the original stays intact."
                                : view === "evidence"
                                  ? "See what was checked, on which data, and what remains unknown."
                                  : "The outcome and constraints remain the starting point."}
                    </p>
                  </div>
                  <Tag>{project.family}</Tag>
                </div>
                {view === "overview" && (
                  <>
                    <div className="summary-grid">
                      <div className="summary">
                        <span>Current checkpoint</span>
                        <strong>
                          {head ? `v${head.sequence}` : "No checkpoint"}
                        </strong>
                        <small>
                          {head
                            ? "Original and derived versions are preserved"
                            : "Start from an authorized dataset or research brief"}
                        </small>
                      </div>
                      <div className="summary">
                        <span>Records in checkpoint</span>
                        <strong>{head ? head.row_count : "—"}</strong>
                        <small>
                          {head
                            ? "Actual authored fixture count"
                            : "No records have been created"}
                        </small>
                      </div>
                      <div className="summary">
                        <span>Latest improvement</span>
                        <strong className="summary-text">
                          {run
                            ? run.status === "released"
                              ? "Checkpoint created"
                              : run.status === "held"
                                ? "Needs attention"
                                : run.status === "fixture_checked"
                                  ? "Fixture checks passed"
                                  : "In review"
                            : "Not started"}
                        </strong>
                        <small>
                          {run
                            ? "Local mechanics; semantic quality unmeasured"
                            : "No automatic changes or background spending"}
                        </small>
                      </div>
                    </div>
                    <div className="two-columns">
                      <section className="panel primary-panel">
                        <p className="eyebrow">
                          {head
                            ? "Your next step"
                            : "Start with the right foundation"}
                        </p>
                        <h2>
                          {head
                            ? "Make the next version deliberate."
                            : project.mode === "improve"
                              ? "Bring a dataset. Define better."
                              : "Define the data you need."}
                        </h2>
                        <p>
                          {head
                            ? "Use dataset-level findings to choose an intervention. Review the affected rows, protect existing coverage, and validate a new checkpoint."
                            : project.mode === "improve"
                              ? "A preserved source checkpoint anchors diagnosis and every proposed change. Real ingestion will require rights, sanitation and privacy checks."
                              : "Creation remains the main workflow: a precise brief, bounded internal research, sample feedback, fresh qualification and controlled production."}
                        </p>
                        <div className="actions">
                          {head ? (
                            <Button
                              primary
                              onClick={() =>
                                go(
                                  head.evidence_class ===
                                    "local_semantic_unqualified"
                                    ? "workbench"
                                    : "improve",
                                )
                              }
                            >
                              Improve this checkpoint
                              <Glyph />
                            </Button>
                          ) : (
                            <Button
                              primary
                              onClick={() =>
                                go(
                                  project.mode === "create"
                                    ? "creation"
                                    : "brief",
                                )
                              }
                            >
                              {project.mode === "create"
                                ? "Continue creation"
                                : "Review the brief"}
                              <Glyph />
                            </Button>
                          )}
                          {!head &&
                            project.mode === "improve" &&
                            project.family === "Language & Reasoning" && (
                              <Button disabled={busy} onClick={loadFixture}>
                                Load included fixture
                              </Button>
                            )}
                        </div>
                        <p className="fine">
                          {head
                            ? "No original rows are overwritten."
                            : "The included fixture is eight authored rows. Real uploads and model generation are not connected in this increment."}
                        </p>
                      </section>
                      <section className="panel">
                        <p className="eyebrow">
                          One research pattern. Two starting points.
                        </p>
                        <ol className="steps">
                          <li>
                            <span>01</span>
                            <div>
                              <strong>Define the outcome</strong>
                              <p>
                                New dataset brief or existing checkpoint plus
                                improvement goal.
                              </p>
                            </div>
                          </li>
                          <li>
                            <span>02</span>
                            <div>
                              <strong>Research before changing</strong>
                              <p>
                                Diagnosis, targeted hypotheses, representative
                                previews and scoped feedback.
                              </p>
                            </div>
                          </li>
                          <li>
                            <span>03</span>
                            <div>
                              <strong>Qualify, authorize, release</strong>
                              <p>
                                Fresh evidence and explicit production scope
                                remain separate gates.
                              </p>
                            </div>
                          </li>
                        </ol>
                      </section>
                    </div>
                  </>
                )}
                {view === "brief" && (
                  <div className="two-columns">
                    <section className="panel">
                      <p className="eyebrow">Project requirement · draft</p>
                      <h2>{project.title}</h2>
                      <dl className="details">
                        <dt>Outcome</dt>
                        <dd>{project.goal}</dd>
                        <dt>Starting point</dt>
                        <dd>
                          {project.mode === "create"
                            ? "Create a new dataset"
                            : "Improve an existing dataset checkpoint"}
                        </dd>
                        <dt>Family</dt>
                        <dd>{project.family}</dd>
                        <dt>Reuse boundary</dt>
                        <dd>
                          This project only. No cross-project retrieval or
                          inherited feedback.
                        </dd>
                      </dl>
                      <Button
                        primary
                        onClick={() => go(head ? "improve" : "overview")}
                      >
                        {head ? "Continue to improvement" : "Return to setup"}
                        <Glyph />
                      </Button>
                    </section>
                    <section className="panel">
                      <h2>Creation stays at the center.</h2>
                      <p>
                        Requirements → research permission → internal
                        experiments → sample review → fresh qualification →
                        production approval → controlled production → dataset
                        and evidence.
                      </p>
                      <p>
                        That approved flow remains the implementation target.
                        The local service now exercises versioned requirements,
                        separate fixture grants, bounded fake-worker execution
                        and checkpoint delivery. Live research, production and
                        seven-family qualification remain pending.
                      </p>
                      <a
                        className="text-link"
                        href="http://127.0.0.1:4173/app-flow/"
                      >
                        View the approved creation flow ↗
                      </a>
                    </section>
                  </div>
                )}
                {view === "media-review" && (
                  <section className="panel">
                    <h2>Review the observation.</h2>
                    <LocalEvaluation
                      projectId={project.id}
                      jobId={
                        new URLSearchParams(window.location.search).get(
                          "job",
                        ) || "missing"
                      }
                    />
                  </section>
                )}
                {view === "context" && (
                  <Context
                    key={project.id}
                    project={project}
                    role={detail?.role || "viewer"}
                    onCreate={() =>
                      go(project.mode === "improve" ? "improve" : "creation")
                    }
                  />
                )}
                {view === "creation" && (
                  <>
                    <DatasetWorkflow
                      key={project.id}
                      project={project}
                      role={detail?.role || "viewer"}
                      onUpdated={async () => {
                        await refresh();
                      }}
                      onContext={() => go("context")}
                      onImprove={() => go("workbench")}
                    />
                    {project.family === "Language & Reasoning" && (
                      <details className="panel">
                        <summary>Earlier language fixture workflow</summary>
                        <p className="fine">
                          Historical fixtures remain inspectable. One creation
                          controller may own this project at a time.
                        </p>
                        <Creation
                          project={project}
                          onUpdated={async () => {
                            await refresh();
                          }}
                          onInspect={() => go("versions")}
                          onContext={() => go("context")}
                        />
                      </details>
                    )}
                  </>
                )}
                {view === "research" && (
                  <Research
                    key={project.id}
                    projectId={project.id}
                    role={detail?.role || "viewer"}
                    onContext={() => go("context")}
                  />
                )}
                {(view === "workbench" ||
                  (view === "improve" &&
                    head?.evidence_class === "local_semantic_unqualified")) && (
                  <Workbench
                    key={project.id}
                    project={project}
                    role={detail?.role || "viewer"}
                    onContext={() => go("context")}
                    onUpdated={async () => {
                      await refresh();
                    }}
                  />
                )}
                {view === "dataset" &&
                  (!checkpoint ? (
                    <Empty
                      title="No checkpoint yet."
                      text="Load the included authored fixture from the project overview to inspect the local workflow."
                      action={() => go("overview")}
                      label="Open project setup"
                    />
                  ) : (
                    <>
                      <div className="dataset-toolbar">
                        <label>
                          Checkpoint{" "}
                          <select
                            value={checkpoint.id}
                            onChange={(e) => setSelectedVersion(e.target.value)}
                          >
                            {detail.checkpoints.map((c) => (
                              <option key={c.id} value={c.id}>
                                v{c.sequence}
                                {c.id === project.head
                                  ? " · Current"
                                  : " · Historical"}
                              </option>
                            ))}
                          </select>
                        </label>
                        <Tag>
                          {checkpoint.row_count} records · authored fixture
                        </Tag>
                        <a
                          className="button"
                          href={
                            checkpoint.evidence_class ===
                            "local_semantic_unqualified"
                              ? `/api/projects/${pid}/workbench/checkpoints/${checkpoint.id}/export`
                              : `/api/projects/${pid}/checkpoints/${checkpoint.id}/export`
                          }
                        >
                          Download fixture{" "}
                          {(checkpoint.export_format || "json").toUpperCase()}
                          <Glyph name="file" />
                        </a>
                      </div>
                      <div className="inspector">
                        <div className="record-list" aria-label="Dataset rows">
                          {rows.map((r) => (
                            <button
                              key={r.id}
                              onClick={() => setRowId(r.id)}
                              className={r.id === row?.id ? "selected" : ""}
                              aria-pressed={r.id === row?.id}
                            >
                              <span className="mono">{r.id}</span>
                              <strong>{r.category}</strong>
                              <small>
                                {r.quarantined
                                  ? "Quarantined"
                                  : r.split === "sealed"
                                    ? "Protected"
                                    : r.split}
                              </small>
                            </button>
                          ))}
                        </div>
                        <section className="panel row-content">
                          {row && (
                            <>
                              <div className="panel-heading">
                                <h2>{row.id}</h2>
                                <Tag>
                                  {row.quarantined ? "Quarantined" : row.split}
                                </Tag>
                              </div>
                              <p className="eyebrow">Learner input / context</p>
                              <div className="payload">{row.input}</div>
                              <p className="eyebrow">Target</p>
                              <div className="payload">
                                {row.target || <em>Empty target</em>}
                              </div>
                              <dl className="row-meta">
                                <dt>Category</dt>
                                <dd>{row.category}</dd>
                                <dt>Source group</dt>
                                <dd className="mono">{row.group}</dd>
                              </dl>
                              <p className="fine">
                                Read-only checkpoint. Propose changes through an
                                improvement run so history and evidence are
                                preserved.
                              </p>
                            </>
                          )}
                        </section>
                      </div>
                    </>
                  ))}
                {view === "improve" &&
                  head?.evidence_class !== "local_semantic_unqualified" &&
                  (!head ? (
                    <Empty
                      title="Start with a checkpoint."
                      text="Preserve the input dataset before diagnosing or changing it. Real dataset ingestion is a later integration; use the local fixture to test the workflow."
                      action={() => go("overview")}
                      label="Open project setup"
                    />
                  ) : (
                    <>
                      <section className="panel margin-top context-gate">
                        <div>
                          <p className="eyebrow">Before diagnosis</p>
                          <h2>Review the sources for this improvement.</h2>
                          <p>
                            Use a current context snapshot for document-grounded
                            changes. The backend holds diagnosis and release
                            when the evidence scope is missing, stale or
                            revoked.
                          </p>
                        </div>
                        <button
                          className="button"
                          onClick={() => go("context")}
                        >
                          Sources & context →
                        </button>
                      </section>
                      <div className="flow-strip">
                        <span className="current">01 Diagnose</span>
                        <i />
                        <span>02 Review changes</span>
                        <i />
                        <span>03 Check & checkpoint</span>
                      </div>
                      <div className="two-columns">
                        <section className="panel">
                          <div className="panel-heading">
                            <h2>Define what better means.</h2>
                            <Tag>From v{head.sequence}</Tag>
                          </div>
                          <form
                            onSubmit={(e) => {
                              e.preventDefault();
                              const data = new FormData(e.currentTarget);
                              act(async () => {
                                const result = await api<Run>(
                                  `/projects/${pid}/improvements`,
                                  {
                                    checkpoint_id: head.id,
                                    objective: data.get("objective"),
                                    sample_limit: Number(data.get("sample")),
                                    rights_confirmed:
                                      data.get("rights") === "on",
                                  },
                                );
                                await refresh();
                                setRunId(result.id);
                                setChangeId("C1");
                                go("changes");
                              });
                            }}
                          >
                            <label className="field">
                              Improvement objective
                              <textarea
                                name="objective"
                                required
                                minLength={10}
                                maxLength={3000}
                                defaultValue={project.goal}
                                rows={4}
                              />
                            </label>
                            <label className="field">
                              Maximum diagnosis examples
                              <input
                                name="sample"
                                type="number"
                                min="1"
                                max="5000"
                                defaultValue="500"
                                required
                              />
                              <span className="field-hint">
                                An upper limit, not a promise of statistical
                                coverage. Protected groups are excluded.
                              </span>
                            </label>
                            <label className="check-label">
                              <input name="rights" type="checkbox" required />I
                              confirm this run uses only the included authored
                              fixture.
                            </label>
                            <button
                              className="button primary"
                              disabled={busy || !canEdit}
                              type="submit"
                            >
                              {busy ? "Preparing…" : "Diagnose fixture"}
                              <Glyph />
                            </button>
                          </form>
                        </section>
                        <section className="panel subtle">
                          <p className="eyebrow">
                            Diagnosis is a starting point
                          </p>
                          <h2>
                            A sample finds questions.
                            <br />
                            Evidence decides changes.
                          </h2>
                          <p>
                            For 10,000 rows, a diverse 500-example sample can
                            reveal issues and suggest interventions. It cannot
                            establish that the remaining 9,500 rows share those
                            defects.
                          </p>
                          <ul className="plain-list">
                            <li>
                              <Glyph name="check" />
                              Cheap structural checks scan every row.
                            </li>
                            <li>
                              <Glyph name="check" />
                              Diagnosis balances categories and source groups.
                            </li>
                            <li>
                              <Glyph name="check" />
                              Fresh qualification stays separate from research.
                            </li>
                            <li>
                              <Glyph name="check" />
                              Changes need affected-row and dataset checks.
                            </li>
                          </ul>
                          <div className="inset-note">
                            Here, selection and structural checks execute
                            locally. Semantic issues and proposed edits are
                            authored test fixtures. No model or embedding
                            endpoint is called.
                          </div>
                        </section>
                      </div>
                      {detail.runs.length > 0 && (
                        <section className="panel margin-top">
                          <h2>Improvement history</h2>
                          {detail.runs.map((r) => (
                            <button
                              className="history-row"
                              key={r.id}
                              onClick={() => {
                                setRunId(r.id);
                                go("changes");
                              }}
                            >
                              <div>
                                <strong>{r.report.objective}</strong>
                                <small>
                                  {r.report.sample_ids.length} diagnosis
                                  examples ·{" "}
                                  {new Date(r.created_at).toLocaleDateString()}
                                </small>
                              </div>
                              <Tag>{r.status.replaceAll("_", " ")}</Tag>
                              <Glyph />
                            </button>
                          ))}
                        </section>
                      )}
                    </>
                  ))}
                {view === "changes" &&
                  (!run ? (
                    <Empty
                      title="No improvement run yet."
                      text="Start with an objective and a preserved checkpoint."
                      action={() => go("improve")}
                      label="Define an improvement"
                    />
                  ) : (
                    <>
                      <div className="flow-strip">
                        <span>01 Diagnose</span>
                        <i />
                        <span className="current">02 Review changes</span>
                        <i />
                        <span>03 Check & checkpoint</span>
                      </div>
                      <div className="diagnosis-summary">
                        <div>
                          <p className="eyebrow">
                            Dataset-level diagnosis · fixture mechanics
                          </p>
                          <h2>{run.report.objective}</h2>
                          <p>
                            {run.report.sample_ids.length} distinct development
                            groups selected from {run.report.total_rows} rows.
                            All {run.report.scan.scanned} rows scanned for
                            structural issues.
                          </p>
                        </div>
                        <div className="diagnosis-facts">
                          <span>
                            <strong>{run.report.scan.duplicates.length}</strong>{" "}
                            exact duplicate
                          </span>
                          <span>
                            <strong>{run.report.scan.blank_rows.length}</strong>{" "}
                            empty target
                          </span>
                          <span>
                            <strong>{run.changes.length}</strong> proposed
                            changes
                          </span>
                        </div>
                      </div>
                      <p className="fine">
                        Semantic findings are authored proposals. No population
                        defect rate or quality improvement is claimed. Protected
                        rows are excluded from optimization.
                      </p>
                      {run.changes.length > 0 ? (
                        <>
                          <div className="change-workbench">
                            <div
                              className="change-list"
                              aria-label="Proposed changes"
                            >
                              {run.changes.map((c) => (
                                <button
                                  key={c.id}
                                  onClick={() => setChangeId(c.id)}
                                  className={
                                    c.id === change?.id ? "selected" : ""
                                  }
                                  aria-pressed={c.id === change?.id}
                                >
                                  <span className="change-kind">{c.kind}</span>
                                  <strong>{c.row_id}</strong>
                                  <small>
                                    {c.decision === "pending"
                                      ? "Needs review"
                                      : c.decision === "accept"
                                        ? "Accepted direction"
                                        : "Rejected"}
                                  </small>
                                </button>
                              ))}
                            </div>
                            <section className="panel change-detail">
                              {change && (
                                <>
                                  <div className="panel-heading">
                                    <h2>
                                      {change.kind[0].toUpperCase() +
                                        change.kind.slice(1)}{" "}
                                      {change.row_id}
                                    </h2>
                                    <Tag>{change.decision}</Tag>
                                  </div>
                                  <p>{change.reason}</p>
                                  <div className="diff-grid">
                                    <div>
                                      <p className="eyebrow">
                                        Before / preserved checkpoint
                                      </p>
                                      <div className="payload">
                                        {change.kind === "add" ? (
                                          <em>A new row.</em>
                                        ) : (
                                          rows.find(
                                            (r) => r.id === change.row_id,
                                          )?.target || <em>Empty target</em>
                                        )}
                                      </div>
                                    </div>
                                    <div>
                                      <p className="eyebrow">
                                        Proposed outcome
                                      </p>
                                      <div className="payload after">
                                        {change.kind === "remove"
                                          ? "Excluded from the next checkpoint; original remains in history."
                                          : change.kind === "quarantine"
                                            ? "Retained as quarantined. Excluded from the export."
                                            : change.after?.target}
                                      </div>
                                    </div>
                                  </div>
                                  {change.kind === "add" && (
                                    <>
                                      <p className="eyebrow">
                                        New learner input
                                      </p>
                                      <div className="payload">
                                        {change.after?.input}
                                      </div>
                                    </>
                                  )}
                                  <p className="fine">
                                    {change.kind === "update"
                                      ? "Stable row identity, source group and split are preserved."
                                      : "Every accepted operation is recorded in the new checkpoint’s change manifest."}
                                  </p>
                                  <div className="actions">
                                    <Button
                                      primary
                                      disabled={
                                        busy ||
                                        !canEdit ||
                                        run.status === "released"
                                      }
                                      onClick={() => decide("accept")}
                                    >
                                      <Glyph name="check" />
                                      Accept direction
                                    </Button>
                                    <Button
                                      disabled={
                                        busy ||
                                        !canEdit ||
                                        run.status === "released"
                                      }
                                      onClick={() => decide("reject")}
                                    >
                                      Reject change
                                    </Button>
                                  </div>
                                  <p className="fine">
                                    Applies only to {change.row_id}. Accepting
                                    this direction does not authorize production
                                    or prove quality.
                                  </p>
                                </>
                              )}
                            </section>
                          </div>
                          <section className="review-footer">
                            <div>
                              <strong>
                                {run.changes.length - pending} of{" "}
                                {run.changes.length} changes reviewed
                              </strong>
                              <p>
                                Current base:{" "}
                                {detail.checkpoints.find(
                                  (c) => c.id === run.base_id,
                                )?.sequence
                                  ? `v${detail.checkpoints.find((c) => c.id === run.base_id)?.sequence}`
                                  : "historical checkpoint"}{" "}
                                · Original checkpoint remains intact.
                              </p>
                            </div>
                            <Button
                              primary
                              disabled={
                                busy ||
                                pending > 0 ||
                                !canEdit ||
                                run.status === "released" ||
                                project.head !== run.base_id
                              }
                              onClick={() =>
                                act(async () => {
                                  await api(
                                    `/projects/${pid}/improvements/${run.id}/checks`,
                                    { expected_revision: run.revision },
                                  );
                                  await refresh();
                                  setNotice(
                                    "Fixture checks finished. Inspect their scope and limitations below.",
                                  );
                                })
                              }
                            >
                              Run fixture checks
                              <Glyph />
                            </Button>
                          </section>
                        </>
                      ) : (
                        <Empty
                          title="No authored changes for this checkpoint."
                          text="This fixture has no further scripted proposals. Continuous improvement requires a new hypothesis and fresh evidence; it does not loop edits automatically."
                          action={() => go("versions")}
                          label="Inspect checkpoints"
                        />
                      )}
                      {run.checks && (
                        <section className="panel checks-panel">
                          <div className="panel-heading">
                            <h2>
                              {run.checks.mechanical_pass
                                ? "Mechanical checks passed."
                                : "Candidate held for review."}
                            </h2>
                            <Tag>Fixture evidence only</Tag>
                          </div>
                          <div className="checks-grid">
                            <div>
                              <strong>Schema, duplicates & splits</strong>
                              <p>
                                {run.checks.mechanical_pass
                                  ? "Passed on this candidate"
                                  : "Unresolved structural defects"}
                              </p>
                            </div>
                            <div>
                              <strong>Category preservation</strong>
                              <p>
                                {run.checks.lost_categories.length
                                  ? "Required categories lost"
                                  : "No category removed"}
                              </p>
                            </div>
                            <div>
                              <strong>Semantic / fresh qualification</strong>
                              <p>Not run · real production blocked</p>
                            </div>
                          </div>
                          <p className="fine">{run.checks.limitations}</p>
                          <div className="actions">
                            <Button
                              primary
                              disabled={
                                busy ||
                                !canRelease ||
                                !run.checks.mechanical_pass ||
                                run.status === "released" ||
                                project.head !== run.base_id
                              }
                              onClick={() => setReleaseOpen(true)}
                            >
                              Create fixture checkpoint
                              <Glyph />
                            </Button>
                            {run.result_id && (
                              <Button
                                onClick={() => {
                                  setSelectedVersion(run.result_id!);
                                  go("versions");
                                }}
                              >
                                Inspect new checkpoint
                                <Glyph />
                              </Button>
                            )}
                          </div>
                        </section>
                      )}
                    </>
                  ))}
                {view === "versions" &&
                  (!head ? (
                    <Empty
                      title="Your history starts with a checkpoint."
                      text="Each subsequent version will link to its parent, change manifest and evidence."
                      action={() => go("overview")}
                      label="Open project setup"
                    />
                  ) : (
                    <>
                      <div className="version-list">
                        {detail.checkpoints.map((c) => (
                          <section className="panel version-card" key={c.id}>
                            <div className="version-rail">
                              <Glyph name="version" />
                            </div>
                            <div className="version-body">
                              <div className="panel-heading">
                                <div className="version-title">
                                  <h2>Checkpoint v{c.sequence}</h2>
                                  <Tag>
                                    {c.id === project.head
                                      ? "Current"
                                      : c.parent_id
                                        ? "Historical"
                                        : "Preserved original"}
                                  </Tag>
                                </div>
                                <span className="fine">
                                  {new Date(c.created_at).toLocaleString()}
                                </span>
                              </div>
                              <p>
                                {c.origin === "creation_fixture"
                                  ? "Created by a separate bounded fixture run. Earlier checkpoints remain preserved."
                                  : c.parent_id
                                    ? "Derived from the previous checkpoint with an explicit change manifest."
                                    : "Imported authored fixture. The starting point is preserved."}
                              </p>
                              <div className="version-stats">
                                <span>{c.row_count} stored rows</span>
                                <span>
                                  {c.origin === "creation_fixture"
                                    ? "Creation run and receipt evidence retained"
                                    : c.parent_id
                                      ? "Change manifest retained"
                                      : "No transformation applied"}
                                </span>
                                <span>Semantic quality unmeasured</span>
                              </div>
                              <div className="digest">
                                <span>SHA-256</span>
                                <code>{c.digest}</code>
                              </div>
                              <div className="actions">
                                <Button
                                  onClick={() => {
                                    setSelectedVersion(c.id);
                                    go("dataset");
                                  }}
                                >
                                  Inspect rows
                                  <Glyph />
                                </Button>
                                <a
                                  className="text-link"
                                  href={
                                    c.evidence_class ===
                                    "local_semantic_unqualified"
                                      ? `/api/projects/${pid}/workbench/checkpoints/${c.id}/export`
                                      : `/api/projects/${pid}/checkpoints/${c.id}/export`
                                  }
                                >
                                  Download fixture{" "}
                                  {(c.export_format || "json").toUpperCase()} ↗
                                </a>
                                <a
                                  className="text-link"
                                  href={`/api/projects/${pid}/checkpoints/${c.id}/manifest`}
                                  download="magnetron-fixture-manifest.json"
                                >
                                  Download manifest ↗
                                </a>
                              </div>
                            </div>
                          </section>
                        ))}
                      </div>
                      <section className="panel subtle">
                        <h2>The next cycle starts here.</h2>
                        <p>
                          Use the current checkpoint as a new baseline. Record
                          the objective, recheck rights, diagnose fresh slices,
                          and review a new change set. No automatic
                          cross-project learning or unapproved recurring
                          execution.
                        </p>
                        <Button onClick={() => go("improve")}>
                          Plan another improvement
                          <Glyph />
                        </Button>
                      </section>
                    </>
                  ))}
                {view === "evidence" && (
                  <>
                    <div className="two-columns">
                      <section className="panel">
                        <p className="eyebrow">Evidence scope</p>
                        <h2>Every conclusion has a boundary.</h2>
                        <dl className="details">
                          <dt>Deterministic checks</dt>
                          <dd>
                            Schema completeness, exact duplicates, source-group
                            split conflicts and category preservation.
                          </dd>
                          <dt>Semantic quality</dt>
                          <dd>Not measured in this increment.</dd>
                          <dt>Fresh qualification</dt>
                          <dd>
                            Not run. Protected data cannot be used by the
                            optimizer.
                          </dd>
                          <dt>Downstream model gains</dt>
                          <dd>
                            Not measured. Dataset changes do not imply learning
                            improvements.
                          </dd>
                        </dl>
                      </section>
                      <section className="panel subtle">
                        <p className="eyebrow">Continuous improvement</p>
                        <h2>Two loops. One release boundary.</h2>
                        <p>
                          <strong>Your dataset:</strong> diagnose → propose →
                          review → qualify → authorize → release a new
                          checkpoint.
                        </p>
                        <p>
                          <strong>Our methods:</strong> controlled prompt/input,
                          routing, skill and evaluator experiments → regression
                          and fresh-case checks → qualified version promotion.
                        </p>
                        <p className="fine">
                          Method improvements never silently rewrite an existing
                          project’s approved policy or share private project
                          data.
                        </p>
                      </section>
                    </div>
                    <section className="panel margin-top">
                      <div className="panel-heading">
                        <h2>Evaluation history</h2>
                        <Tag>{detail.tracking.length} recorded events</Tag>
                      </div>
                      {detail.tracking.length ? (
                        detail.tracking.map((e) => (
                          <div className="event-row" key={e.id}>
                            <span className="event-dot" />
                            <div>
                              <strong>
                                {(
                                  {
                                    CheckpointImported:
                                      "Starting checkpoint preserved",
                                    DiagnosisRecorded:
                                      "Dataset diagnosis recorded",
                                    CandidateChecked:
                                      "Candidate checks recorded",
                                    FixtureCheckpointCreated:
                                      "New fixture checkpoint created",
                                  } as Record<string, string>
                                )[e.kind] || e.kind}
                              </strong>
                              <small className="mono">
                                {e.id.slice(0, 12)} · project-scoped
                              </small>
                            </div>
                            <Tag>
                              {String(
                                e.payload.evidence_class || "Fixture evidence",
                              )}
                            </Tag>
                          </div>
                        ))
                      ) : (
                        <p>
                          No research or evaluation events yet. Loading a
                          fixture and running diagnosis will add real local
                          records here.
                        </p>
                      )}
                      <details className="integration-details">
                        <summary>Tracking integration details</summary>
                        <p>
                          Canonical events are stored before optional tracking
                          export. The metadata-only MLflow adapter is local and
                          internal; source rows, prompts and protected targets
                          are excluded. A tracking outage leaves pending events
                          and cannot grant approval or erase evidence.
                        </p>
                        <p>
                          {detail.tracking.filter((e) => e.projected).length}{" "}
                          projected ·{" "}
                          {detail.tracking.filter((e) => !e.projected).length}{" "}
                          pending local projection. Remote tracking and
                          automatic workers are disabled.
                        </p>
                      </details>
                    </section>
                  </>
                )}
              </>
            ) : (
              <Empty
                title="Project unavailable."
                text="The project may not exist or this account may not have project access."
                action={() => go("overview", "")}
                label="Return to projects"
              />
            )}
            <footer className="app-footer">
              <span>
                Local foundation · actual fixture mechanics, unmeasured data
                quality
              </span>
              <a href="http://127.0.0.1:4173/app-flow/">
                Approved flow reference ↗
              </a>
            </footer>
          </main>
        </div>
      </div>
      {newOpen && (
        <Modal
          title="What are we making better?"
          onClose={() => setNewOpen(false)}
        >
          <form
            onSubmit={(e) => {
              e.preventDefault();
              const data = new FormData(e.currentTarget);
              act(async () => {
                const p = await api<Project>("/projects", {
                  title: data.get("title"),
                  goal: data.get("goal"),
                  family: data.get("family"),
                  mode,
                });
                setNewOpen(false);
                await refresh("");
                go("overview", p.id);
              });
            }}
          >
            <div
              className="mode-choices"
              role="group"
              aria-label="Project starting point"
            >
              <button
                type="button"
                aria-pressed={mode === "create"}
                className={mode === "create" ? "selected" : ""}
                onClick={() => setMode("create")}
              >
                <Glyph name="data" />
                <strong>Create a dataset</strong>
                <span>Research and invent the data you need.</span>
              </button>
              <button
                type="button"
                aria-pressed={mode === "improve"}
                className={mode === "improve" ? "selected" : ""}
                onClick={() => setMode("improve")}
              >
                <Glyph name="improve" />
                <strong>Improve a dataset</strong>
                <span>Start from a checkpoint. Target the gaps.</span>
              </button>
            </div>
            <label className="field">
              Project name
              <input
                name="title"
                required
                minLength={2}
                maxLength={100}
                placeholder="e.g. Support policy edge cases"
              />
            </label>
            <label className="field">
              What should the dataset achieve?
              <textarea
                name="goal"
                required
                minLength={10}
                maxLength={3000}
                rows={3}
                placeholder="Describe the outcome, intended use and what must improve."
              />
            </label>
            <label className="field">
              Dataset family
              <select name="family">
                {families.map((f) => (
                  <option key={f}>{f}</option>
                ))}
              </select>
              <span className="field-hint">
                All seven families remain planned. This increment includes a
                language fixture, with no family declared production-qualified.
              </span>
            </label>
            <div className="inset-note">
              <Glyph name="lock" />
              This project starts with its own context, sources, permissions and
              history. Other projects cannot supply its data.
            </div>
            {error && (
              <p className="form-error" role="alert">
                {error}
              </p>
            )}
            <div className="actions">
              <button className="button primary" type="submit" disabled={busy}>
                {busy ? "Creating…" : "Create project"}
                <Glyph />
              </button>
              <Button onClick={() => setNewOpen(false)}>Cancel</Button>
            </div>
          </form>
        </Modal>
      )}
      {releaseOpen && run && (
        <Modal
          title="Create a new fixture checkpoint?"
          onClose={() => setReleaseOpen(false)}
        >
          <p>
            Your original checkpoint stays intact. This creates a derived
            version from the exact reviewed plan and current mechanical checks.
          </p>
          <div className="inset-note">
            Fixture-only operation. Semantic qualification and real production
            remain blocked. No budget or provider work is authorized.
          </div>
          <form
            onSubmit={(e) => {
              e.preventDefault();
              act(async () => {
                const cp = await api<Checkpoint>(
                  `/projects/${pid}/improvements/${run.id}/fixture-release`,
                  {
                    expected_revision: run.revision,
                    expected_head: run.base_id,
                    plan_digest: run.digest,
                    rights_confirmed: true,
                    fixture_only: true,
                    confirm_new_checkpoint: true,
                  },
                  `fixture-${run.id}-${run.revision}`,
                );
                setReleaseOpen(false);
                await refresh();
                setSelectedVersion(cp.id);
                go("versions");
                setNotice(
                  `Checkpoint v${cp.sequence} created. The original remains preserved.`,
                );
              });
            }}
          >
            <label className="check-label">
              <input type="checkbox" required />I confirm the reviewed changes
              and fixture-only use.
            </label>
            {error && (
              <p className="form-error" role="alert">
                {error}
              </p>
            )}
            <div className="actions">
              <button className="button primary" disabled={busy} type="submit">
                {busy ? "Creating…" : "Create fixture checkpoint"}
                <Glyph />
              </button>
              <Button onClick={() => setReleaseOpen(false)}>Back</Button>
            </div>
          </form>
        </Modal>
      )}
    </>
  );
}
function Empty({
  title,
  text,
  action,
  label,
}: {
  title: string;
  text: string;
  action: () => void;
  label: string;
}) {
  return (
    <section className="empty panel">
      <span className="empty-icon">
        <Glyph name="data" />
      </span>
      <h2>{title}</h2>
      <p>{text}</p>
      <Button primary onClick={action}>
        {label}
        <Glyph />
      </Button>
    </section>
  );
}
