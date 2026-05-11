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

export interface GameState {
  turn: number;
  maxTurns: number;
  year: number;
  month: number;
  status: "ready" | "running" | "won" | "lost";
  resultTitle?: string;
  resultBody?: string;
  virus: Virus;
  player: Player;
  regions: Region[];
  log: GameEvent[];
  selectedRegionId: RegionId;
  lastNewCases: number;
  lastNewDeaths: number;
}

export interface ActionDef {
  id: ActionId;
  label: string;
  cost: number;
  intent: string;
  downside: string;
}
