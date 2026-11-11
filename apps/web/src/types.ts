export type Project = {
  id: string;
  title: string;
  goal: string;
  family: string;
  mode: "create" | "improve";
  head: string | null;
  revision: number;
};
export type Checkpoint = {
  id: string;
  parent_id: string | null;
  sequence: number;
  digest: string;
  row_count: number;
  created_at: string;
  evidence_class: string;
  export_format?: "json" | "jsonl";
  origin?: "creation_fixture" | "improvement_fixture" | "imported_fixture";
};
export type Row = {
  id: string;
  input: string;
  target: string;
  category: string;
  group: string;
  split: "development" | "qualification" | "sealed";
  quarantined: boolean;
};
export type Change = {
  id: string;
  kind: "add" | "update" | "remove" | "quarantine";
  row_id: string;
  before_digest: string | null;
  after: Row | null;
  reason: string;
  decision: "pending" | "accept" | "reject";
};
export type Scan = {
  scanned: number;
  blank_rows: string[];
  duplicates: { id: string; same_as: string }[];
  split_leakage_groups: string[];
  categories: Record<string, number>;
};
export type Run = {
  id: string;
  base_id: string;
  revision: number;
  status: string;
  digest: string;
  result_id: string | null;
  created_at: string;
  changes: Change[];
  checks: null | {
    mechanical_pass: boolean;
    structural: Scan;
    lost_categories: string[];
    semantic_status: string;
    fresh_qualification: string;
    production_eligible: boolean;
    limitations: string;
  };
  report: {
    objective: string;
    sample_ids: string[];
    total_rows: number;
    requested_sample_limit: number;
    method: string;
    scan: Scan;
    semantic_diagnosis: string;
    population_claim: string;
    provider_calls: number;
  };
};
export type Detail = {
  project: Project;
  checkpoints: Checkpoint[];
  runs: Run[];
  role: string;
  tracking: {
    id: string;
    kind: string;
    projected: boolean;
    payload: Record<string, unknown>;
  }[];
};
