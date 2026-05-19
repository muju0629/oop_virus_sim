export type RegionId =
  | "SE"
  | "GG"
  | "IC"
  | "GW"
  | "CB"
  | "CN"
  | "SJ"
  | "DJ"
  | "GB"
  | "DG"
  | "JB"
  | "JN"
  | "GJ"
  | "GN"
  | "BS"
  | "US"
  | "JJ";

export type ActionId =
  | "medical"
  | "distance"
  | "mask"
  | "hospital"
  | "quarantine"
  | "supply"
  | "briefing"
  | "screening"
  | "none";

export type RegionalActionId = "regional_screening" | "regional_beds" | "regional_lockdown";

export type DifficultyId = "easy" | "normal" | "hard";

export type GamePhase = "setup" | "decision" | "resolving" | "eventChoice" | "ended";

export interface Region {
  id: RegionId;
  name: string;
  population: number;
  density: number;
  elderlyRatio: number;
  transitHub?: boolean;
  border?: boolean;
  infected: number;
  recovered: number;
  dead: number;
  hospitalStress: number;
  supplyStress: number;
  protestRisk: number;
  spreadModifier: number;
  maskModifier: number;
  mobilityModifier: number;
  lastNewCases: number;
  lastNewDeaths: number;
}

export interface Virus {
  name: string;
  infectivity: number;
  lethality: number;
  evasion: number;
  detectionEscape: number;
  r0: number;
  airborne: boolean;
  stealth: boolean;
  variantHistory: string[];
}

export interface Player {
  budget: number;
  vaccineProgress: number;
  publicFear: number;
  publicTrust: number;
  supplyStability: number;
  medicalCapacity: number;
  quarantineCapacity: number;
  policyFatigue: number;
  lastAction: ActionId;
}

export interface GameEvent {
  title: string;
  description: string;
  turn: number;
  severity: "주의" | "위험" | "비상";
}

export interface Transmission {
  fromRegionId: RegionId;
  toRegionId: RegionId;
  cases: number;
}

export interface TurnOutcome {
  actionTitle: string;
  preventedCases: number;
  addedCases: number;
  deaths: number;
  trustDelta: number;
  budgetDelta: number;
  stageTitle: string;
}

export interface Difficulty {
  id: DifficultyId;
  label: string;
  description: string;
  initialBudget: number;
  infectivityMultiplier: number;
  eventRiskMultiplier: number;
  vaccineGainOffset: number;
}

export interface EmergencyOption {
  id: string;
  label: string;
  cost: number;
  description: string;
  preview: string;
}

export interface EmergencyEvent {
  id: string;
  title: string;
  description: string;
  regionIds: RegionId[];
  options: EmergencyOption[];
  turn: number;
}

export interface GameState {
  turn: number;
  maxTurns: number;
  year: number;
  month: number;
  status: "ready" | "running" | "won" | "lost";
  phase: GamePhase;
  difficultyId: DifficultyId;
  resultTitle?: string;
  resultBody?: string;
  virus: Virus;
  player: Player;
  regions: Region[];
  log: GameEvent[];
  selectedRegionId: RegionId;
  lastNewCases: number;
  lastNewDeaths: number;
  changedRegionIds: RegionId[];
  eventRegionIds: RegionId[];
  transmissions: Transmission[];
  usedActionIds: ActionId[];
  pendingEvent: EmergencyEvent | null;
  lastOutcome: TurnOutcome | null;
  resolvingSummary?: string;
}

export interface ActionDef {
  id: ActionId;
  label: string;
  cost: number;
  intent: string;
  downside: string;
}

export type ChoiceTag = "trust" | "economy" | "medical" | "control" | "transparency";

export type EndingType = "trustCollapse" | "economicCollapse" | "medicalCollapse" | "scarredStability";

export type StoryPhaseType = "regional" | "emergency" | "national" | "ending";

export interface StoryChoice {
  id: string;
  label: string;
  description: string;
  apparentEffect: string;
  hiddenCost: string;
  tags: ChoiceTag[];
  result: string;
  news: string;
  deltas: Partial<Record<ChoiceTag | "vaccine" | "collapse", number>>;
  endingType?: EndingType;
}

export interface StoryPhase {
  id: string;
  title: string;
  subtitle: string;
  type: StoryPhaseType;
  regions: RegionId[];
  briefing: string;
  ticker: string;
  choices: StoryChoice[];
}

export interface DecisionRecord {
  phaseId: string;
  phaseTitle: string;
  choiceId: string;
  label: string;
  tags: ChoiceTag[];
  result: string;
}

export interface StoryMetrics {
  trust: number;
  economy: number;
  medical: number;
  control: number;
  transparency: number;
  vaccine: number;
  collapse: number;
}

export interface StoryEnding {
  type: EndingType;
  title: string;
  grade: string;
  summary: string;
  responsibility: string;
  finalLine: string;
}

export interface StoryState {
  phaseIndex: number;
  phase: "setup" | "decision" | "resolving" | "ended";
  metrics: StoryMetrics;
  lastMetricDeltas: Partial<Record<keyof StoryMetrics, number>>;
  lastActiveCasesDelta: number;
  regions: Region[];
  selectedRegionId: RegionId;
  changedRegionIds: RegionId[];
  eventRegionIds: RegionId[];
  transmissions: Transmission[];
  log: GameEvent[];
  decisions: DecisionRecord[];
  lastChoice: StoryChoice | null;
  lastResult: string;
  ending: StoryEnding | null;
}
