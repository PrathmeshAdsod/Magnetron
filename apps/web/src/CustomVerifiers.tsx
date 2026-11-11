import { useEffect, useState } from "react";
import { api, apiJsonText } from "./client";
import type { Project } from "./types";

type Verifier = {
  id: string;
  key: string;
  version: number;
  revision: number;
  status: string;
  active: boolean;
  definition_digest: string;
  definition: { title: string; scope: string; case_ids: string[] };
  definition_json: string;
  calibration: {
    contract_pass: boolean;
    false_accepts: number;
    false_rejects: number;
    missing_input_gate: string;
  };
  engine_current: boolean;
};
export default function CustomVerifiers({
  project,
  owner,
}: {
  project: Project;
  owner: boolean;
}) {
  const base = `/projects/${project.id}/verifiers`;
  const [versions, setVersions] = useState<Verifier[]>([]),
    [busy, setBusy] = useState(false),
    [error, setError] = useState(""),
    [notice, setNotice] = useState(""),
    [consent, setConsent] = useState(false),
    [result, setResult] = useState<Record<string, unknown>>({});
  const prefixes: Record<string, string> = {
    "Language & Reasoning": "L",
    "Agents & Computer Use": "A",
    Images: "I",
    Video: "V",
    "Audio & Speech": "U",
    "Tables & Time Series": "T",
    "Robotics & 3D": "R",
  };
  const starter = {
    definition: {
      key: "structured_target",
      title: "Require a structured target",
      rationale:
        "Authored starting criterion. Review the actual client outcome before activation; this does not establish semantic correctness.",
      family: project.family,
      case_ids: [1, 2, 3, 4].map((i) => `${prefixes[project.family]}${i}`),
      scope: "row",
      rules: [
        {
          key: "target_object",
          description: "The target must be a structured JSON object.",
          op: "type",
          path: ["target"],
          expected: "object",
        },
      ],
      claim_scope: "local_contract",
    },
    calibration: [
      {
        name: "valid structure",
        sample: { target: { result: 1 } },
        expected_gate: "pass",
        rationale: "Authored valid structured output.",
      },
      {
        name: "wrong output type",
        sample: { target: ["wrong"] },
        expected_gate: "fail",
        rationale: "Substantive target schema error.",
      },
      {
        name: "missing target",
        sample: {},
        expected_gate: "hold",
        rationale: "Missing evidence cannot pass.",
      },
    ],
  };
  const [draft, setDraft] = useState(JSON.stringify(starter, null, 2));
  async function refresh() {
    const state = await api<{ versions: Verifier[] }>(base);
    setVersions(state.versions);
  }
  useEffect(() => {
    let active = true;
    if (owner)
      api<{ versions: Verifier[] }>(base)
        .then((state) => {
          if (active) setVersions(state.versions);
        })
        .catch((e) => {
          if (active) setError(e.message);
        });
    return () => {
      active = false;
    };
  }, [base, owner]);
  async function run(task: () => Promise<void>) {
    setBusy(true);
    setError("");
    setNotice("");
    try {
      await task();
      await refresh();
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  if (!owner)
    return (
      <section className="panel margin-top">
        <h3>Custom acceptance checks</h3>
        <p>A project owner reviews and activates versioned criteria.</p>
      </section>
    );
  return (
    <section className="panel margin-top" aria-busy={busy}>
      <p className="eyebrow">Custom criteria / separate from qualification</p>
      <h2>Make the requirement testable.</h2>
      <p>
        Review row or dataset rules, test valid and broken examples, then
        activate an exact version. Active changes invalidate unfinished
        evaluation and approval. These checks add to the harness; expert,
        semantic, privacy and physical evidence remain separate.
      </p>
      <p className="fine">
        Closed declarative operators only: JSON types, exact comparisons,
        ranges, lengths, membership, unique values and bounded sums. No uploaded
        code, tools, network, permissions or spending. Up to eight active keys,
        24 rules per version and 1,000 visible rows per dataset check.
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
      <details className="semantic-import">
        <summary>Author a verifier and calibration controls</summary>
        <form
          onSubmit={(e) => {
            e.preventDefault();
            run(async () => {
              const packet = JSON.parse(draft);
              if (
                !packet ||
                typeof packet !== "object" ||
                Array.isArray(packet)
              )
                throw new Error("Use a definition and controls JSON object.");
              if (Object.hasOwn(packet, "rights_confirmed"))
                throw new Error(
                  "Use the separate rights checkbox; remove rights_confirmed from the JSON.",
                );
              const original = draft.trim();
              await apiJsonText(
                base,
                original.slice(0, -1) +
                  (Object.keys(packet).length ? "," : "") +
                  '"rights_confirmed":' +
                  JSON.stringify(consent) +
                  "}",
              );
              setConsent(false);
              setNotice(
                "Draft saved and controls evaluated. It is not active until exact owner review.",
              );
            });
          }}
        >
          <label className="field">
            Verifier definition and authored controls JSON
            <textarea
              rows={16}
              maxLength={800000}
              required
              value={draft}
              onChange={(e) => {
                setDraft(e.target.value);
                setConsent(false);
              }}
            />
          </label>
          <p className="fine">
            The starting object-type check is an authored example. Replace it
            with the intended criteria and meaningful positive, negative and
            missing-evidence controls. Paths use literal key segments;
            reference/gold roots and executable operators are forbidden.
          </p>
          <label className="research-consent">
            <input
              type="checkbox"
              checked={consent}
              onChange={(e) => setConsent(e.target.checked)}
            />
            I authorize these definitions and controls for local project use.
          </label>
          <button className="button" disabled={busy || !consent}>
            Register verifier draft
          </button>
        </form>
      </details>
      <button
        className="button margin-top"
        disabled={busy}
        onClick={() => run(refresh)}
      >
        Refresh verifier versions
      </button>
      <div className="semantic-case-grid margin-top">
        {versions.map((item) => (
          <article key={item.id}>
            <div className="panel-heading">
              <strong>
                {item.definition.title} · v{item.version}
              </strong>
              <span className="tag">{item.status}</span>
            </div>
            <p>
              {item.definition.scope} checks ·{" "}
              {item.definition.case_ids.join(", ")}
            </p>
            <p>
              {item.calibration.contract_pass
                ? "Authored control contract matched"
                : "Controls need repair"}{" "}
              · {item.calibration.false_accepts} false accepts ·{" "}
              {item.calibration.false_rejects} false rejects
            </p>
            <p className="fine">
              No natural-error, expert or scientific qualification.{" "}
              {item.engine_current
                ? "Current rule engine."
                : "Engine changed; register and review a new version."}
            </p>
            <details>
              <summary>Inspect exact definition</summary>
              <pre className="payload">{item.definition_json}</pre>
              <div className="digest">
                <code>{item.definition_digest}</code>
              </div>
            </details>
            <details className="semantic-import">
              <summary>Probe a local sample</summary>
              <form
                onSubmit={(e) => {
                  e.preventDefault();
                  const f = new FormData(e.currentTarget);
                  run(async () => {
                    const sample = String(f.get("sample"));
                    JSON.parse(sample);
                    const value = await apiJsonText(
                      `${base}/${item.id}/probe`,
                      '{"sample":' + sample + "}",
                    );
                    setResult({ ...result, [item.id]: value });
                  });
                }}
              >
                <label className="field">
                  Probe sample JSON
                  <textarea
                    name="sample"
                    rows={4}
                    defaultValue={'{"target": {"result": 1}}'}
                    maxLength={64000}
                    required
                  />
                </label>
                <button
                  className="button"
                  disabled={busy || !item.engine_current}
                >
                  Run local probe
                </button>
              </form>
              {result[item.id] !== undefined && (
                <pre className="payload" role="status">
                  {JSON.stringify(result[item.id], null, 2)}
                </pre>
              )}
            </details>
            {!["retired", "rejected"].includes(item.status) && (
              <form
                className="margin-top"
                onSubmit={(e) => {
                  e.preventDefault();
                  const f = new FormData(e.currentTarget);
                  run(async () => {
                    await api(`${base}/${item.id}/review`, {
                      expected_revision: item.revision,
                      definition_digest: item.definition_digest,
                      decision: f.get("decision"),
                      rationale: f.get("rationale"),
                      acknowledge_local_limits: f.get("limits") === "on",
                    });
                    setNotice(
                      "Exact verifier review recorded. Renew any affected unfinished workflow.",
                    );
                  });
                }}
              >
                <label className="field">
                  Verifier review action
                  <select name="decision">
                    {!item.active && (
                      <option value="activate">
                        Activate this exact version
                      </option>
                    )}
                    <option value="retire">Retire this version</option>
                    {!item.active && (
                      <option value="reject">Reject this draft</option>
                    )}
                  </select>
                </label>
                <label className="field">
                  Verifier review rationale
                  <textarea
                    name="rationale"
                    minLength={20}
                    maxLength={1500}
                    rows={2}
                    required
                  />
                </label>
                <label className="research-consent">
                  <input type="checkbox" name="limits" required />I reviewed the
                  exact rules and controls. This grants local criteria only, not
                  expert qualification or production authority.
                </label>
                <button className="button" disabled={busy}>
                  Record verifier review
                </button>
              </form>
            )}
          </article>
        ))}
      </div>
      {versions.length === 0 && (
        <p className="fine">
          No custom criteria registered. The built-in harness checks remain in
          force.
        </p>
      )}
    </section>
  );
}
