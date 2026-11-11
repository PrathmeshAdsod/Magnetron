import { useEffect, useState } from "react";
import { api } from "./client";

type Chunk = {
  chunk_id: string;
  source_id: string;
  source_digest: string;
  source_title: string;
  text: string;
};
type SourcePack = {
  snapshot_id: string;
  chunks: Chunk[];
  need_chunk_ids: Record<string, string[]>;
};
export default function SourceAnnotation({
  base,
  checkpointId,
  recordId,
  recordDigest,
  needs,
  onSaved,
}: {
  base: string;
  checkpointId: string;
  recordId: string;
  recordDigest: string;
  needs: { key: string; claim: string }[];
  onSaved: () => Promise<void>;
}) {
  const [pack, setPack] = useState<SourcePack | null>(null),
    [busy, setBusy] = useState(false),
    [error, setError] = useState("");
  const [need, setNeed] = useState(needs[0]?.key || ""),
    [chunkId, setChunkId] = useState(""),
    [quote, setQuote] = useState(""),
    [relation, setRelation] = useState("unresolved"),
    [rationale, setRationale] = useState(""),
    [confirm, setConfirm] = useState(false);
  const firstNeed = needs[0]?.key || "";
  useEffect(() => {
    setPack(null);
    setNeed(firstNeed);
    setChunkId("");
    setQuote("");
    setRelation("unresolved");
    setConfirm(false);
    setError("");
  }, [base, checkpointId, recordId, recordDigest, firstNeed]);
  const eligibleChunks =
    pack?.chunks.filter((c) =>
      (pack.need_chunk_ids?.[need] || []).includes(c.chunk_id),
    ) || [];
  const selected = eligibleChunks.find((c) => c.chunk_id === chunkId);
  async function run(work: () => Promise<void>) {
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
  return (
    <details className="semantic-import">
      <summary>Review this record’s source support</summary>
      <p className="fine">
        An explicit owner annotation binds a claim, exact source passage and
        current snapshot. It does not certify factual truth or replace qualified
        domain review.
      </p>
      {error && (
        <p role="alert" className="error-box">
          {error}
        </p>
      )}
      <button
        className="button"
        disabled={busy}
        onClick={() =>
          run(async () => {
            const input = await api<{
              context: SourcePack;
            }>(
              `${base}/checkpoints/${checkpointId}/records/${recordId}/input-program`,
            );
            setPack(input.context);
            setChunkId(input.context.need_chunk_ids?.[need]?.[0] || "");
            setQuote("");
            setRelation("unresolved");
            setConfirm(false);
          })
        }
      >
        Load bounded source passages
      </button>
      {pack && (
        <div className="semantic-annotation-form">
          <label className="field">
            Claim obligation
            <select
              value={need}
              onChange={(e) => {
                setNeed(e.target.value);
                setChunkId(pack.need_chunk_ids?.[e.target.value]?.[0] || "");
                setQuote("");
                setRelation("unresolved");
                setConfirm(false);
              }}
              disabled={busy}
            >
              {needs.map((n) => (
                <option key={n.key} value={n.key}>
                  {n.key}: {n.claim}
                </option>
              ))}
            </select>
          </label>
          <label className="field">
            Source passage
            <select
              value={chunkId}
              onChange={(e) => {
                setChunkId(e.target.value);
                setQuote("");
                setRelation("unresolved");
                setConfirm(false);
              }}
              disabled={busy}
            >
              <option value="">Choose a retrieved passage</option>
              {eligibleChunks.map((c) => (
                <option key={c.chunk_id} value={c.chunk_id}>
                  {c.source_title} · {c.chunk_id}
                </option>
              ))}
            </select>
          </label>
          {selected && (
            <blockquote className="payload">{selected.text}</blockquote>
          )}
          <label className="field">
            Exact supporting or conflicting quote
            <textarea
              value={quote}
              onChange={(e) => {
                setQuote(e.target.value);
                setConfirm(false);
              }}
              rows={3}
              disabled={busy}
            />
          </label>
          <label className="field">
            Relationship to the claim
            <select
              value={relation}
              onChange={(e) => {
                setRelation(e.target.value);
                setConfirm(false);
              }}
              disabled={busy}
            >
              <option value="unresolved">Unresolved</option>
              <option value="supports">Supports the declared claim</option>
              <option value="contradicts">
                Contradicts the declared claim
              </option>
            </select>
          </label>
          <label className="field">
            Scope and rationale
            <textarea
              value={rationale}
              onChange={(e) => {
                setRationale(e.target.value);
                setConfirm(false);
              }}
              rows={3}
              disabled={busy}
            />
          </label>
          <label className="research-consent">
            <input
              type="checkbox"
              checked={confirm}
              onChange={(e) => setConfirm(e.target.checked)}
              disabled={busy}
            />
            I reviewed this claim/source assignment. This records my assertion,
            not independent scientific qualification.
          </label>
          <button
            className="button"
            disabled={
              busy ||
              !confirm ||
              !selected ||
              quote.trim().length < 10 ||
              rationale.trim().length < 20
            }
            onClick={() =>
              run(async () => {
                await api(`${base}/source-annotations`, {
                  checkpoint_id: checkpointId,
                  row_id: recordId,
                  record_digest: recordDigest,
                  snapshot_id: pack.snapshot_id,
                  need_key: need,
                  source_id: selected!.source_id,
                  source_digest: selected!.source_digest,
                  chunk_id: chunkId,
                  exact_quote: quote,
                  relation,
                  rationale,
                  confirm_owner_annotation: true,
                });
                setConfirm(false);
                await onSaved();
              })
            }
          >
            Record source annotation
          </button>
          {eligibleChunks.length === 0 && (
            <p className="notice">
              No passage covers this information need within the current budget.
              Prepare and review additional context before continuing.
            </p>
          )}
        </div>
      )}
    </details>
  );
}
