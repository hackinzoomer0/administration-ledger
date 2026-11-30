export type Json =
  string | number | boolean | null | Json[] | { [key: string]: Json };
export interface EventRecord {
  id: string;
  date: string;
  added?: string;
  precision: string;
  issues: string[];
  kind: string;
  actor: string;
  text: string;
  source: string;
  url?: string;
  tier: string;
  context?: string;
  rationale?: string;
  fxnote?: string;
  origin?: string;
  weight: number;
  by?: string[];
  fx?: Record<string, number>;
}
export interface Issue {
  code: string;
  name: string;
  decision: string;
  heldBy: string;
  pending: string;
}
export interface Faction {
  id: string;
  name: string;
  short: string;
  overview: string[];
  positions: Record<string, { title: string; paras: string[] }[]>;
  members: string[][];
  donors: string[][];
  edges: string[][];
  wants: string;
  why: string;
  gained: string;
  lost: string;
  weak: string;
  dissolved?: string;
  [key: string]: unknown;
}
export interface Person {
  id: string;
  name: string;
  role: string;
  home?: string;
  also: string[];
  positions: Record<string, { label: string; view: string; status?: string }>;
  rosters: {
    f: string;
    role: string;
    backs: string;
    onSide: string;
    driver: string;
  }[];
  read?: string;
  drive?: string;
  pattern?: string[];
  flip?: string;
  [key: string]: unknown;
}
export interface Donor {
  id: string;
  name: string;
  identity: string;
  factions: string[];
  people: string[];
  issues: string[];
  supports?: string[];
  amounts: string[];
  beneficiaries: string[];
  views: string[];
  motive: string;
  gain: string;
  tier: string;
  [key: string]: unknown;
}
export interface Candidate {
  id: string;
  name: string;
  nomination_likelihood_pct: number;
  forecast_rationale: string;
  positions: Record<
    string,
    { summary: string; evidence: Json[]; uncertainty: string }
  >;
  strengths_for_base: string[];
  weaknesses_for_base: string[];
  upside_triggers: string[];
  downside_triggers: string[];
  strongest_counterargument: string;
  [key: string]: unknown;
}
export interface Wargame {
  comparison_review?: {
    candidates: Record<
      string,
      {
        numerical_alternative?: {
          scenario_id: string;
          probabilities_pct: Record<string, number>;
          adjudication: string;
        };
      }
    >;
  };
  projection_review?: {
    standard: string;
    current_landscape: EvidenceRef & { assessment: string; as_of: string };
    scenarios: Record<
      string,
      EvidenceRef & {
        projected_landscape: string;
        likelihood_reason: string;
        candidate_paths: Record<
          string,
          EvidenceRef & {
            candidate_response: string;
            voter_response: string;
            donor_media_response: string;
            organization_coalition: string;
            feedback: string;
            share_justification: string;
            countercase: string;
          }
        >;
      }
    >;
  };
  model_version: string;
  summary: string;
  debate_mode: string;
  field_risk: string;
  weighting_note: string;
  partition_rule: string;
  judgments: Record<
    string,
    EvidenceRef & { finding: string; countercase: string; resolution: string }
  >;
  scenarios: (EvidenceRef & {
    id: string;
    name: string;
    weight_pct: number;
    definition: string;
    weight_reason: string;
    sequence: string;
    falsifier: string;
    shares_pct: Record<string, number>;
    candidate_reasoning: Record<string, string>;
  })[];
  candidate_debates: Record<
    string,
    EvidenceRef & {
      best_case: string;
      failure_case: string;
      rebuttal: string;
      verdict: string;
      entry_assessment: string;
      next_move: string;
      rival_attack: string;
      durability_test: string;
    }
  >;
  predictions: (EvidenceRef & {
    id: string;
    claim: string;
    resolve_by: string;
    likelihood: string;
    active?: boolean;
    retirement_reason?: string;
    test: string;
    status: string;
    resolution: string;
  })[];
}
export interface Snapshot {
  comparison?: string;
  roster_ids?: string[];
  wargame?: Wargame;
  wargame_ref?: string;
  monitoring?: {
    summary: string;
    prediction_updates: (EvidenceRef & {
      id: string;
      status: string;
      resolution: string;
    })[];
  };
  type?: string;
  id: string;
  date: string;
  summary: string;
  gaps: string[];
  probabilities_pct: Record<string, number>;
  assessments: Record<
    string,
    {
      delta_pp: number | null;
      reason: string;
      review_status: string;
      source_ids: string[];
      event_ids: string[];
      faction_links: Json[];
    }
  >;
}
export interface Nomination {
  as_of_date: string;
  candidates: Candidate[];
  sources: {
    id: string;
    url: string;
    publisher: string;
    description: string;
    publication_date?: string;
  }[];
  issue_definitions: { id: string; label: string }[];
  tracking: { history: Snapshot[] };
  forecast_methodology: {
    target: string;
    base_case: string;
    critical_uncertainties: string[];
    [key: string]: unknown;
  };
  [key: string]: unknown;
}
export interface LedgerData {
  assessment: CurrentAssessment;
  issueAssessments: Record<string, IssueAssessment>;
  events: EventRecord[];
  issues: Issue[];
  factions: Faction[];
  people: Person[];
  donors: Donor[];
  nomination: Nomination;
}

export interface EvidenceRef {
  event_ids: string[];
  source_ids?: string[];
}
export interface PowerContest extends EvidenceRef {
  id: string;
  issue_id: string;
  title: string;
  status:
    | "pending"
    | "contested"
    | "strengthening"
    | "weakening"
    | "unchanged"
    | "not_reviewed";
  assessment: string;
  summary: string;
  authority: string;
  leverage: string;
  change: string;
  basis: { actions: string; positions: string; money: string };
  watch: string;
  faction_ids: string[];
  reviewed_at: string;
}
export interface CandidateAssessment extends EvidenceRef {
  candidate_id: string;
  person_id: string | null;
  path: string;
  coalition: string;
  advantage: string;
  vulnerability: string;
  positions: string;
  money: string;
  reviewed_at: string;
}
export interface CurrentAssessment {
  power_shifts: {
    faction_id: string;
    actor: string;
    before: number;
    after: number;
    role_change: string;
    implication: string;
  }[];
  power_method: {
    title: string;
    scale: string;
    status: string;
    condition: string;
    policy_projection: string;
    event_ids: string[];
  };
  research_as_of: string;
  last_substantive_change: string;
  review: { run_id: string; date: string; type: string; scope: string };
  administration: {
    headline: string;
    summary: string;
    contests: PowerContest[];
    lead_review?: { run_id: string; contest_ids: string[]; reason: string };
  };
  nomination: {
    scenario_labels?: {
      wargame_ref: string;
      scenarios: Record<string, { title: string; summary: string }>;
    };
    headline: string;
    summary: string;
    snapshot_id: string;
    candidates: CandidateAssessment[];
  };
  cross_implications: (EvidenceRef & {
    id: string;
    title: string;
    assessment: string;
    faction_ids: string[];
  })[];
  relationships: (EvidenceRef & {
    id: string;
    source: string;
    target: string;
    issues: string[];
    kind: string;
    assessment: string;
  })[];
}

export interface IssueAssessment {
  actors: {
    person_id: string;
    role: string;
    faction_id: string | null;
    position: string;
    goal: string;
    financial_relationships: {
      name: string;
      relationship: string;
      relevance: string;
    }[];
    basis_note: string;
  }[];
  policy: string;
  dispute: string;
  player_ids: string[];
  research_as_of: string;
  scope: string;
  event_ids: string[];
  factions: {
    faction_id: string;
    position: string;
    actions: string;
    goals: string;
    actors: string[];
    observations: string[];
  }[];
}

export interface CandidateBase {
  classification: string;
  likely_constituencies: string[];
  constraints: string[];
  documented_organizational_relationships: {
    text: string;
    source_ids: string[];
  }[];
}
export interface CandidateBacker {
  name: string;
  relationship: string;
  period: string;
  confirmed_2028_commitment: boolean;
  source_ids: string[];
}
export interface CandidateHistory {
  period: string;
  event: string;
  source_ids: string[];
}
export interface CandidateExposure {
  title: string;
  status: string;
  details: string;
  political_implication: string;
  source_ids: string[];
}

export interface ImpeachmentSource {
  id: string;
  title: string;
  url: string;
  publication_date: string | null;
  accessed_on: string;
  limitation: string;
}
export interface ImpeachmentCase extends EvidenceRef {
  id: string;
  person_id: string | null;
  name: string;
  office: string;
  eligibility: "eligible" | "unresolved" | "ineligible";
  tenure: "in_office" | "left_relevant_office" | "unverified";
  title: string;
  allegations: string;
  defense: string;
  watch: string;
}
export interface ImpeachmentForecast {
  outcomes: {
    house: "pending" | "occurred";
    conviction: "pending" | "occurred";
    proceeding_ids: string[];
  };
  house_pct: number | null;
  conviction_given_impeachment_pct: number | null;
  joint_pct: number | null;
  joint_range_pct: [number, number] | null;
  reason: string;
  confidence: string;
  momentum: {
    direction: string;
    assessment: string;
    observation_ids: string[];
  };
  basis: EvidenceRef & {
    allegations: string;
    defense: string;
    office: string;
    eligibility: string;
    watch: string;
  };
}
export interface ImpeachmentReview {
  id: string;
  as_of: string;
  deadline: string;
  run_id: string;
  type: string;
  summary: string;
  coverage: string;
  context: EvidenceRef & {
    state: string;
    assessment: string;
    observation_ids: string[];
    pathways: { id: string; title: string; assessment: string }[];
  };
  forecasts: Record<string, ImpeachmentForecast>;
}
export interface ImpeachmentData {
  methodology: {
    id: string;
    target: string;
    limits: string;
    arithmetic: string;
    momentum_rule: string;
    departure_rule: string;
    cadence: string;
  };
  sources: ImpeachmentSource[];
  cases: ImpeachmentCase[];
  proceedings: (EvidenceRef & {
    id: string;
    case_id: string;
    date: string;
    kind: string;
    summary: string;
    supersedes: string | null;
  })[];
  momentum_observations: (EvidenceRef & {
    id: string;
    date: string;
    kind: string;
    assessment: string;
    countercase: string;
    political_response: string;
    coalition: string;
    scope: string;
    proceeding_ids: string[];
  })[];
  history: ImpeachmentReview[];
  tests: (EvidenceRef & {
    id: string;
    case_id: string | null;
    resolve_by: string;
    claim: string;
    status: string;
    resolution: string;
  })[];
}
