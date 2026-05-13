import { actions } from "../data/actions";
import { getDifficulty } from "../data/difficulties";
import { createRegions } from "../data/regions";
import type { ActionId, DifficultyId, GameEvent, GameState, Player, Region, RegionId, Transmission, Virus } from "../types/game";

const clamp = (value: number, min = 0, max = 100) => Math.max(min, Math.min(max, value));

const neighbors: Record<RegionId, RegionId[]> = {
  IC: ["SE", "GG", "CN"],
  SE: ["GG", "IC"],
  GG: ["SE", "IC", "GW", "CB", "CN"],
  GW: ["GG", "CB", "GB"],
  CB: ["GG", "GW", "CN", "SJ", "DJ", "GB"],
  CN: ["IC", "GG", "CB", "SJ", "DJ", "JB"],
  SJ: ["CN", "CB", "DJ"],
  DJ: ["SJ", "CN", "CB", "JB", "GB"],
  GB: ["GW", "CB", "DJ", "DG", "GN", "US"],
  DG: ["GB", "GN"],
  JB: ["CN", "DJ", "JN", "GJ", "GN"],
  JN: ["JB", "GJ", "GN", "JJ"],
  GJ: ["JN", "JB"],
  GN: ["JB", "JN", "GB", "DG", "US", "BS"],
  US: ["GB", "GN", "BS"],
  BS: ["GN", "US", "JJ"],
  JJ: ["JN", "BS"],
};

function compliance(player: Player) {
  return clamp(0.45 + player.publicTrust / 125 - player.policyFatigue / 180, 0.35, 1);
}

function createVirus(difficultyId: DifficultyId): Virus {
  const difficulty = getDifficulty(difficultyId);
  return {
    name: "NV-27",
    infectivity: 0.155 * difficulty.infectivityMultiplier,
    lethality: 0.03,
    evasion: 0.04,
    detectionEscape: 0.02,
    r0: 4.4 * difficulty.infectivityMultiplier,
    airborne: false,
    stealth: false,
    variantHistory: [],
  };
}

function createPlayer(difficultyId: DifficultyId): Player {
  return {
    budget: getDifficulty(difficultyId).initialBudget,
    vaccineProgress: 0,
    publicFear: 25,
    publicTrust: 65,
    supplyStability: 72,
    medicalCapacity: 60,
    quarantineCapacity: 55,
    policyFatigue: 0,
    lastAction: "none",
  };
}

export function createInitialState(difficultyId: DifficultyId = "normal"): GameState {
  return {
    turn: 0,
    maxTurns: 22,
    year: 2030,
    month: 3,
    status: "ready",
    phase: "setup",
    difficultyId,
    virus: createVirus(difficultyId),
    player: createPlayer(difficultyId),
    regions: createRegions(),
    log: [
      {
        title: "상황 접수",
        description: "인천공항 추가 확진 이후 지역사회 전파 가능성이 공식 보고됐습니다.",
        turn: 0,
        severity: "주의",
      },
    ],
    selectedRegionId: "SE",
    lastNewCases: 0,
    lastNewDeaths: 0,
    changedRegionIds: [],
    eventRegionIds: [],
    transmissions: [],
    usedActionIds: [],
  };
}

export function startGame(difficultyId: DifficultyId): GameState {
  const state = createInitialState(difficultyId);
  return {
    ...state,
    phase: "decision",
    status: "ready",
  };
}

export function finishResolving(current: GameState): GameState {
  if (current.phase !== "resolving") return current;
  if (current.status === "won" || current.status === "lost") {
    return { ...current, phase: "ended" };
  }
  return { ...current, phase: "decision", status: "ready", transmissions: [] };
}

function normalizePlayer(player: Player) {
  player.vaccineProgress = clamp(player.vaccineProgress);
  player.publicFear = clamp(player.publicFear);
  player.publicTrust = clamp(player.publicTrust);
  player.supplyStability = clamp(player.supplyStability);
  player.medicalCapacity = clamp(player.medicalCapacity);
  player.quarantineCapacity = clamp(player.quarantineCapacity);
  player.policyFatigue = clamp(player.policyFatigue);
}

function createLog(state: GameState, title: string, description: string, severity: GameEvent["severity"] = "주의"): GameEvent {
  return { title, description, turn: state.turn, severity };
}

function applyAction(state: GameState, actionId: ActionId): GameEvent {
  const action = actions.find((item) => item.id === actionId) ?? actions[actions.length - 1];
  const player = state.player;
  const virus = state.virus;

  if (player.budget < action.cost) {
    return createLog(state, "예산 부족", `${action.label} 시행에는 ${action.cost}억이 필요합니다.`, "주의");
  }

  player.budget -= action.cost;
  player.lastAction = actionId;

  if (actionId === "medical") {
    player.medicalCapacity += 6;
    player.publicTrust += 1;
    player.policyFatigue -= 2;
    state.regions.forEach((region) => {
      region.hospitalStress = Math.max(0, region.hospitalStress - 0.05);
    });
  }

  if (actionId === "distance") {
    const rate = compliance(player);
    state.regions.forEach((region) => {
      region.mobilityModifier *= 1 - 0.34 * rate;
      region.spreadModifier *= 1 - 0.22 * rate;
      region.protestRisk = Math.min(1, region.protestRisk + 0.09);
    });
    player.publicFear += 7;
    player.publicTrust -= 3;
    player.supplyStability -= 6;
    player.policyFatigue += 12;
  }

  if (actionId === "mask") {
    const rate = compliance(player);
    state.regions.forEach((region) => {
      region.maskModifier *= 1 - 0.29 * rate;
    });
    player.publicFear -= 3;
    player.policyFatigue += 7;
  }

  if (actionId === "hospital") {
    player.medicalCapacity += 12;
    player.publicTrust += 3;
    state.regions.forEach((region) => {
      region.hospitalStress = Math.max(0, region.hospitalStress - 0.12);
    });
  }

  if (actionId === "quarantine") {
    player.quarantineCapacity += 9;
    player.publicTrust += 1;
    virus.detectionEscape = Math.max(0, virus.detectionEscape - 0.02);
  }

  if (actionId === "supply") {
    player.supplyStability += 14;
    player.publicFear -= 5;
    player.policyFatigue -= 4;
    state.regions.forEach((region) => {
      region.supplyStress = Math.max(0, region.supplyStress - 0.18);
    });
  }

  if (actionId === "briefing") {
    player.publicTrust += 7;
    player.publicFear -= 4;
    player.policyFatigue -= 8;
  }

  if (actionId === "screening") {
    player.quarantineCapacity += 7;
    virus.detectionEscape = Math.max(0, virus.detectionEscape - 0.025);
    state.regions.forEach((region) => {
      region.spreadModifier *= 0.94;
    });
  }

  if (actionId === "none") {
    player.publicFear += 3;
    player.publicTrust -= 3;
    player.policyFatigue -= 3;
  }

  normalizePlayer(player);
  return createLog(state, action.label, action.intent, actionId === "none" ? "주의" : "위험");
}

function mutateVirus(state: GameState): GameEvent | null {
  const chance = Math.min(0.32 + state.turn * 0.018, 0.76);
  if (Math.random() > chance) return null;

  const roll = Math.random();
  if (roll < 0.28) {
    state.virus.airborne = true;
    state.virus.infectivity = Math.min(0.82, state.virus.infectivity + 0.055);
    state.virus.variantHistory.push("공기전파 강화형");
    return createLog(state, "공기전파 강화형 변이", "밀폐 공간과 대중교통 전파력이 상승했습니다.", "위험");
  }

  if (roll < 0.56) {
    state.virus.stealth = true;
    state.virus.detectionEscape = Math.min(0.78, state.virus.detectionEscape + 0.07);
    state.virus.variantHistory.push("스텔스 잠복형");
    return createLog(state, "스텔스 잠복형 변이", "무증상 전파와 검사 회피가 동시에 증가했습니다.", "위험");
  }

  state.virus.lethality = Math.min(0.18, state.virus.lethality + 0.014);
  state.virus.variantHistory.push("중증화 변이");
  return createLog(state, "중증화 변이", "고령층과 병상 포화 지역의 사망 위험이 높아졌습니다.", "비상");
}

function maybeCreateEvent(state: GameState): (GameEvent & { regionIds: RegionId[] }) | null {
  const difficulty = getDifficulty(state.difficultyId);
  const risk = (0.23 + state.turn * 0.018) * difficulty.eventRiskMultiplier;
  if (Math.random() > risk) return null;

  const events = [
    {
      title: "대구권 집단감염",
      description: "폐쇄 공간 집단감염으로 대구와 경북 의료망이 압박받습니다.",
      regionIds: ["DG", "GB"] as RegionId[],
      apply: () => {
        state.regions.filter((region) => region.id === "DG" || region.id === "GB").forEach((region) => {
          region.infected += Math.round(region.population * 0.009);
          region.hospitalStress = Math.min(1, region.hospitalStress + 0.24);
        });
        state.player.publicFear += 8;
      },
    },
    {
      title: "수도권 동선 추적 실패",
      description: "익명 접촉자가 늘며 서울, 경기, 인천 확산 압력이 커집니다.",
      regionIds: ["SE", "GG", "IC"] as RegionId[],
      apply: () => {
        state.regions.filter((region) => ["SE", "GG", "IC"].includes(region.id)).forEach((region) => {
          region.spreadModifier *= 1.18;
        });
        state.player.quarantineCapacity -= 6;
        state.player.publicTrust -= 5;
      },
    },
    {
      title: "생필품 공황구매",
      description: "공급망 불안이 확산되어 시민 불안과 지역 스트레스가 증가합니다.",
      regionIds: ["CN", "DJ", "GG"] as RegionId[],
      apply: () => {
        state.player.supplyStability -= 14;
        state.player.publicFear += 6;
        state.regions.forEach((region) => {
          region.supplyStress = Math.min(1, region.supplyStress + 0.14);
        });
      },
    },
    {
      title: "의료진 번아웃 보도",
      description: "중환자실 피로가 공개되며 의료 대응력이 흔들립니다.",
      regionIds: ["SE", "DG", "BS"] as RegionId[],
      apply: () => {
        state.player.medicalCapacity -= 9;
        state.player.publicFear += 4;
        [...state.regions].sort((a, b) => b.hospitalStress - a.hospitalStress).slice(0, 3).forEach((region) => {
          region.hospitalStress = Math.min(1, region.hospitalStress + 0.18);
        });
      },
    },
  ];

  const event = events[Math.floor(Math.random() * events.length)];
  event.apply();
  normalizePlayer(state.player);
  return { ...createLog(state, event.title, event.description, state.turn > 8 ? "비상" : "위험"), regionIds: event.regionIds };
}

function updateRegion(region: Region, state: GameState) {
  const { virus, player } = state;
  const susceptible = Math.max(0, region.population - region.infected - region.recovered - region.dead);
  const densityBonus = 1 + region.density * 1.55 + (region.transitHub ? 0.18 : 0) + (region.border ? 0.08 : 0);
  const vaccineEffect = Math.min(0.34, player.vaccineProgress * (1 - virus.evasion) * 0.0035);
  const policyEffect = player.quarantineCapacity >= 70 ? 0.93 : player.quarantineCapacity <= 30 ? 1.08 : 1;

  let transmission =
    virus.infectivity *
    densityBonus *
    region.spreadModifier *
    region.maskModifier *
    region.mobilityModifier *
    policyEffect *
    (1 - vaccineEffect);

  if (virus.airborne) transmission *= 1.12;
  if (virus.stealth) transmission *= 1.1;
  transmission *= 1 + virus.detectionEscape * 0.35;
  transmission *= 1 + (1 - compliance(player)) * 0.22;

  const seed = Math.min(0.018, (region.infected / region.population) * 0.55 + 0.00022);
  let newCases = Math.round(region.infected * transmission * 0.42 + susceptible * seed * transmission);
  if (region.supplyStress > 0.4) newCases = Math.round(newCases * 1.35);
  if (player.publicTrust < 35) newCases = Math.round(newCases * 1.25);
  newCases = Math.min(newCases, susceptible);

  const elderlyBonus = 1 + region.elderlyRatio * 0.55;
  const overload = 1 + Math.max(0, region.hospitalStress - 0.45) * 2.2;
  const medicalRelief = player.medicalCapacity >= 75 ? 0.82 : player.medicalCapacity <= 25 ? 1.2 : 1;
  const deaths = Math.min(region.infected, Math.round(region.infected * virus.lethality * elderlyBonus * overload * medicalRelief * 0.22));
  const recovered = Math.min(region.infected - deaths, Math.round(region.infected * Math.max(0.024, 0.06 - virus.lethality * 0.42)));

  region.infected = Math.max(0, Math.min(region.population - region.dead, region.infected + newCases - recovered - deaths));
  region.recovered += recovered;
  region.dead += deaths;
  region.lastNewCases = newCases;
  region.lastNewDeaths = deaths;
  region.hospitalStress = Math.min(1, (region.infected / region.population) * 10.2 + virus.lethality * 4);
  region.supplyStress = Math.min(1, region.supplyStress + (region.infected / region.population) * 0.12);
  region.protestRisk = Math.min(1, region.protestRisk + Math.max(0, 1 - player.publicTrust / 100) * 0.04);

  return { newCases, deaths };
}

function spreadBetweenRegions(state: GameState): Transmission[] {
  const transmissions: Transmission[] = [];
  const byId = new Map(state.regions.map((region) => [region.id, region]));
  const sources = [...state.regions].sort((a, b) => b.infected / b.population - a.infected / a.population).slice(0, 7);

  sources.forEach((source) => {
    const candidates = neighbors[source.id] ?? [];
    candidates.forEach((toRegionId) => {
      const target = byId.get(toRegionId);
      if (!target) return;
      const routePressure = source.infected / source.population;
      const mobility = source.mobilityModifier * (source.transitHub || target.transitHub ? 1.25 : 1);
      const chance = Math.min(0.38, routePressure * 14 * mobility + (source.border ? 0.025 : 0));
      if (Math.random() > chance) return;

      const susceptible = Math.max(0, target.population - target.infected - target.recovered - target.dead);
      const imported = Math.min(susceptible, Math.max(8, Math.round(source.infected * (0.0007 + Math.random() * 0.0018))));
      if (imported <= 0) return;
      target.infected += imported;
      target.lastNewCases += imported;
      transmissions.push({ fromRegionId: source.id, toRegionId, cases: imported });
    });
  });

  return transmissions.sort((a, b) => b.cases - a.cases).slice(0, 8);
}

function updateResult(state: GameState) {
  const totals = getTotals(state);
  const player = state.player;
  const worstStress = Math.max(...state.regions.map((region) => region.hospitalStress));

  if (player.vaccineProgress >= 100) {
    state.status = "won";
    state.resultTitle = totals.caseRatio >= 0.8 ? "참혹한 승리" : "백신 도착";
    state.resultBody = "백신 개발 완료까지 국가 기능을 유지했습니다.";
    return;
  }

  if (totals.deadRatio >= 0.5) {
    state.status = "lost";
    state.resultTitle = "국가 기능 마비";
    state.resultBody = "사망자가 인구 절반에 도달했습니다.";
    return;
  }

  if (totals.caseRatio >= 0.8 && player.supplyStability <= 35) {
    state.status = "lost";
    state.resultTitle = "경제와 물류 붕괴";
    state.resultBody = "누적 감염과 공급망 악화가 동시에 임계치를 넘었습니다.";
    return;
  }

  if (player.budget <= 0 || (player.medicalCapacity <= 8 && worstStress >= 0.92)) {
    state.status = "lost";
    state.resultTitle = "대응 체계 붕괴";
    state.resultBody = "예산 또는 의료 대응력이 더 이상 버티지 못합니다.";
    return;
  }

  if (state.turn >= state.maxTurns) {
    state.status = player.vaccineProgress >= 85 ? "won" : "lost";
    state.resultTitle = player.vaccineProgress >= 85 ? "부분 성공" : "장기전 실패";
    state.resultBody = player.vaccineProgress >= 85 ? "백신 완성 직전까지 피해를 제한했습니다." : "백신 도착 전에 피해가 통제 범위를 넘었습니다.";
  }
}

export function advanceTurn(current: GameState, actionId: ActionId): GameState {
  if (current.phase !== "decision" || current.status === "won" || current.status === "lost") return current;
  if (current.usedActionIds.includes(actionId)) return current;

  const state: GameState = structuredClone(current);
  state.status = "running";
  state.phase = "resolving";
  state.turn += 1;
  state.month += 1;
  if (state.month > 12) {
    state.month = 1;
    state.year += 1;
  }

  state.regions.forEach((region) => {
    region.lastNewCases = 0;
    region.lastNewDeaths = 0;
  });

  state.virus.infectivity = Math.min(0.78, state.virus.infectivity + 0.006 + state.turn * 0.0009);
  state.virus.lethality = Math.min(0.16, state.virus.lethality + 0.00075);
  state.virus.evasion = Math.min(0.85, state.virus.evasion + 0.002);
  state.virus.detectionEscape = Math.min(0.7, state.virus.detectionEscape + 0.0015);

  const actionEvent = applyAction(state, actionId);
  const mutationEvent = mutateVirus(state);
  const randomEvent = maybeCreateEvent(state);

  let totalNewCases = 0;
  let totalNewDeaths = 0;
  state.regions.forEach((region) => {
    const change = updateRegion(region, state);
    totalNewCases += change.newCases;
    totalNewDeaths += change.deaths;
    region.spreadModifier = 1;
    region.maskModifier = 1;
    region.mobilityModifier = 1;
  });

  const transmissions = spreadBetweenRegions(state);
  totalNewCases += transmissions.reduce((sum, transmission) => sum + transmission.cases, 0);

  const difficulty = getDifficulty(state.difficultyId);
  const income = Math.max(10, 18 + Math.floor(Math.max(0, state.player.supplyStability - 50) / 10) - Math.floor(totalNewCases / 900000));
  state.player.budget += income;
  state.player.supplyStability -= 2;
  state.player.medicalCapacity -= 1;
  state.player.quarantineCapacity -= 1;
  state.player.policyFatigue = Math.max(0, state.player.policyFatigue - 2);
  state.player.vaccineProgress += Math.max(2, 5 + difficulty.vaccineGainOffset + (state.player.publicTrust >= 62 ? 1 : 0) + (state.player.medicalCapacity >= 70 ? 1 : 0) - (totalNewDeaths > 30000 ? 1 : 0));
  normalizePlayer(state.player);

  const changed = state.regions.filter((region) => region.lastNewCases > 0 || region.lastNewDeaths > 0).map((region) => region.id);
  const spreadLog =
    transmissions.length > 0
      ? createLog(
          state,
          "지역 간 전파",
          transmissions.slice(0, 3).map((item) => {
            const from = state.regions.find((region) => region.id === item.fromRegionId)?.name ?? item.fromRegionId;
            const to = state.regions.find((region) => region.id === item.toRegionId)?.name ?? item.toRegionId;
            return `${from} -> ${to} ${item.cases.toLocaleString("ko-KR")}명`;
          }).join(" / "),
          "위험",
        )
      : null;

  state.lastNewCases = totalNewCases;
  state.lastNewDeaths = totalNewDeaths;
  state.changedRegionIds = changed;
  state.eventRegionIds = randomEvent?.regionIds ?? [];
  state.transmissions = transmissions;
  state.usedActionIds = [...state.usedActionIds, actionId];
  state.resolvingSummary = `신규 감염 ${totalNewCases.toLocaleString("ko-KR")}명, 신규 사망 ${totalNewDeaths.toLocaleString("ko-KR")}명`;
  state.log = [spreadLog, actionEvent, mutationEvent, randomEvent].filter(Boolean).concat(state.log).slice(0, 12) as GameEvent[];
  updateResult(state);
  return state;
}

export function getTotals(state: GameState) {
  const population = state.regions.reduce((sum, region) => sum + region.population, 0);
  const infected = state.regions.reduce((sum, region) => sum + region.infected, 0);
  const recovered = state.regions.reduce((sum, region) => sum + region.recovered, 0);
  const dead = state.regions.reduce((sum, region) => sum + region.dead, 0);
  const cases = infected + recovered + dead;
  return {
    population,
    infected,
    recovered,
    dead,
    cases,
    caseRatio: cases / population,
    deadRatio: dead / population,
  };
}

export function collapseRisk(state: GameState) {
  const totals = getTotals(state);
  const worstStress = Math.max(...state.regions.map((region) => region.hospitalStress));
  const economicRisk = (totals.caseRatio / 0.8) * 100;
  const deathRisk = (totals.deadRatio / 0.5) * 100;
  const medicalRisk = worstStress * 80 + Math.max(0, 35 - state.player.medicalCapacity);
  const supplyRisk = Math.max(0, 45 - state.player.supplyStability) * 2 + totals.caseRatio * 35;
  return clamp(Math.round(Math.max(economicRisk, deathRisk, medicalRisk, supplyRisk)));
}
