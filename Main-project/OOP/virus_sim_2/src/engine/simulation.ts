import { actions } from "../data/actions";
import { getDifficulty } from "../data/difficulties";
import { createRegions } from "../data/regions";
import type { ActionId, DifficultyId, EmergencyEvent, GameEvent, GameState, Player, Region, RegionId, RegionalActionId, Transmission, Virus } from "../types/game";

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

const stagePlan = [
  {
    start: 1,
    end: 2,
    title: "인천공항 유입 → 서울 외교 행사",
    focus: ["IC", "SE"] as RegionId[],
    news: "한국외대 외교관 초청 행사 및 강연 참석자 사이에서 원인불명 호흡기 증상이 확인됐습니다. 인천공항 입국 동선과 서울 캠퍼스 접촉망이 겹치고 있습니다.",
  },
  {
    start: 3,
    end: 5,
    title: "대전·세종 행정망 → 부산·제주 이동",
    focus: ["DJ", "SJ", "BS", "JJ"] as RegionId[],
    news: "행정기관 합동회의와 주말 항공·항만 이동이 겹치며 대전, 세종, 부산, 제주에서 동시 의심 사례가 보고됐습니다.",
  },
  {
    start: 6,
    end: 8,
    title: "울산·경남 산업벨트 → 호남·강원 확산",
    focus: ["US", "GN", "GJ", "JN", "JB", "GW"] as RegionId[],
    news: "산업단지 교대 근무와 지역 간 출장 동선이 겹치며 남해안, 호남, 강원 의료권에 압박이 번지고 있습니다.",
  },
  {
    start: 9,
    end: 10,
    title: "전국 동시 유행",
    focus: ["SE", "GG", "IC", "GW", "CB", "CN", "SJ", "DJ", "GB", "DG", "JB", "JN", "GJ", "GN", "BS", "US", "JJ"] as RegionId[],
    news: "전국 모든 권역에서 지역사회 전파가 확인됐습니다. 남은 대응은 피해 규모를 줄이는 싸움입니다.",
  },
];

function getStage(turn: number) {
  return stagePlan.find((stage) => turn >= stage.start && turn <= stage.end) ?? stagePlan[stagePlan.length - 1];
}

function compliance(player: Player) {
  return clamp(0.45 + player.publicTrust / 125 - player.policyFatigue / 180, 0.35, 1);
}

function createVirus(difficultyId: DifficultyId): Virus {
  const difficulty = getDifficulty(difficultyId);
  return {
    name: "NV-27",
    infectivity: 0.215 * difficulty.infectivityMultiplier,
    lethality: 0.036,
    evasion: 0.04,
    detectionEscape: 0.02,
    r0: 5.8 * difficulty.infectivityMultiplier,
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
    maxTurns: 10,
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
        title: "한국외대 외교관 초청 행사 집단 감염",
        description: "외교관 초청 행사 및 강연 참석자 사이에서 고열과 폐렴 증상이 동시 보고됐습니다. 입국 동선은 인천공항, 1차 접촉지는 서울입니다.",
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
    pendingEvent: null,
    lastOutcome: null,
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
  if (current.pendingEvent) {
    return { ...current, phase: "eventChoice", status: "ready" };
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
    player.publicFear += 1;
    player.publicTrust -= 1;
    player.policyFatigue -= 4;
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

function addEventCases(state: GameState, regionId: RegionId, ratio: number) {
  const region = state.regions.find((item) => item.id === regionId);
  if (!region) return;
  const susceptible = Math.max(0, region.population - region.infected - region.recovered - region.dead);
  const cases = Math.min(susceptible, Math.round(region.population * ratio));
  region.infected += cases;
  region.lastNewCases += cases;
}

function maybeCreateEvent(state: GameState): EmergencyEvent | null {
  const difficulty = getDifficulty(state.difficultyId);
  const risk = (0.42 + state.turn * 0.026) * difficulty.eventRiskMultiplier;
  if (state.turn !== 1 && Math.random() > risk) return null;
  const stage = getStage(state.turn);

  const events = [
    {
      id: "hufs_diplomat_cluster",
      title: "외교관 초청 강연 참석자 연쇄 확진",
      description: "한국외대 강연장과 인근 리셉션 동선에서 무증상 감염자가 뒤늦게 확인됐습니다.",
      regionIds: ["IC", "SE"] as RegionId[],
      options: [
        { id: "campus_trace", label: "행사 참석자 전수 추적", cost: 28, description: "서울 은닉 감염을 줄이고 검사 회피를 낮춥니다.", preview: "서울 확산 억제" },
        { id: "airport_manifest", label: "입국자 명단 역추적", cost: 32, description: "인천공항 유입 고리를 찾아 격리합니다.", preview: "인천·서울 유입 감소" },
      ],
      apply: () => {
        addEventCases(state, "IC", 0.0028);
        addEventCases(state, "SE", 0.0034);
        state.regions.filter((region) => ["IC", "SE"].includes(region.id)).forEach((region) => {
          region.spreadModifier *= 1.16;
        });
        state.player.publicFear += 7;
      },
    },
    {
      id: "daegu_cluster",
      title: "대구권 집단감염",
      description: "폐쇄 공간 집단감염으로 대구와 경북 의료망이 압박받습니다.",
      regionIds: ["DG", "GB"] as RegionId[],
      options: [
        { id: "cluster_lockdown", label: "대구·경북 이동 차단", cost: 34, description: "확산 고리를 강하게 끊습니다.", preview: "확산 억제 / 신뢰도 하락" },
        { id: "cluster_medical", label: "중환자 이송권역 재편", cost: 42, description: "사망과 병상 부담을 줄입니다.", preview: "사망 억제 / 비용 큼" },
      ],
      apply: () => {
        state.regions.filter((region) => region.id === "DG" || region.id === "GB").forEach((region) => {
          addEventCases(state, region.id, 0.0045);
          region.hospitalStress = Math.min(1, region.hospitalStress + 0.24);
        });
        state.player.publicFear += 8;
      },
    },
    {
      id: "trace_failure",
      title: "수도권 동선 추적 실패",
      description: "익명 접촉자가 늘며 서울, 경기, 인천 확산 압력이 커집니다.",
      regionIds: ["SE", "GG", "IC"] as RegionId[],
      options: [
        { id: "anonymous_testing", label: "익명 검사 면책 선언", cost: 24, description: "숨은 감염자를 검사소로 유도합니다.", preview: "검사 회피 감소" },
        { id: "seoul_trace", label: "통신기록 강제 동선조회", cost: 32, description: "수도권 추적망을 복구합니다.", preview: "확산 억제 / 신뢰도 하락" },
      ],
      apply: () => {
        state.regions.filter((region) => ["SE", "GG", "IC"].includes(region.id)).forEach((region) => {
          if (region.infected > 0) addEventCases(state, region.id, 0.0018);
          region.spreadModifier *= 1.18;
        });
        state.player.quarantineCapacity -= 6;
        state.player.publicTrust -= 5;
      },
    },
    {
      id: "nightlife_cluster",
      title: "서울 유흥시설 익명 접촉자 급증",
      description: "이태원 클럽 집단감염 당시처럼 방문자 명부 공백과 낙인 우려가 겹치며 추적망이 흔들립니다.",
      regionIds: ["SE", "GG", "IC"] as RegionId[],
      options: [
        { id: "anonymous_testing", label: "익명 검사 전면 보장", cost: 30, description: "검사 회피자를 끌어내고 수도권 은닉 감염을 낮춥니다.", preview: "수도권 은닉감염 감소" },
        { id: "seoul_trace", label: "고위험 업소 영업정지", cost: 34, description: "접촉 전파를 끊지만 반발과 신뢰 하락이 생깁니다.", preview: "전파 억제 / 신뢰도 하락" },
      ],
      apply: () => {
        state.regions.filter((region) => ["SE", "GG", "IC"].includes(region.id)).forEach((region) => {
          if (region.infected > 0) addEventCases(state, region.id, 0.0022);
          region.spreadModifier *= 1.22;
        });
        state.player.publicFear += 6;
        state.player.publicTrust -= 3;
      },
    },
    {
      id: "logistics_center",
      title: "수도권 물류센터 연쇄 확진",
      description: "쿠팡 물류센터 집단감염처럼 냉장창고와 야간 근무 동선에서 감염자가 쏟아집니다.",
      regionIds: ["GG", "IC", "CN"] as RegionId[],
      options: [
        { id: "logistics_alt", label: "물류센터 72시간 셧다운", cost: 38, description: "확산 고리를 끊지만 공급망 압박이 커집니다.", preview: "전파 억제 / 공급 불안" },
        { id: "campus_trace", label: "교대조 전수검사", cost: 29, description: "은닉 감염을 줄이고 작업장 전파를 낮춥니다.", preview: "경기·인천 감염 감소" },
      ],
      apply: () => {
        state.regions.filter((region) => ["GG", "IC", "CN"].includes(region.id)).forEach((region) => {
          addEventCases(state, region.id, 0.0026);
          region.supplyStress = Math.min(1, region.supplyStress + 0.16);
        });
        state.player.supplyStability -= 9;
      },
    },
    {
      id: "supply_panic",
      title: "생필품 공황구매",
      description: "공급망 불안이 확산되어 시민 불안과 지역 스트레스가 증가합니다.",
      regionIds: ["CN", "DJ", "GG"] as RegionId[],
      options: [
        { id: "logistics_alt", label: "택배 우회망 강제 편성", cost: 36, description: "물류 스트레스를 낮춥니다.", preview: "공급 안정 회복" },
        { id: "mask_ration", label: "마스크·생필품 배급권", cost: 32, description: "공포 구매와 품귀를 진정시킵니다.", preview: "공포 감소 / 비용 소모" },
      ],
      apply: () => {
        state.player.supplyStability -= 14;
        state.player.publicFear += 6;
        state.regions.forEach((region) => {
          region.supplyStress = Math.min(1, region.supplyStress + 0.14);
        });
      },
    },
    {
      id: "medical_burnout",
      title: "의료진 번아웃 보도",
      description: "중환자실 피로가 공개되며 의료 대응력이 흔들립니다.",
      regionIds: ["SE", "DG", "BS"] as RegionId[],
      options: [
        { id: "burnout_shift", label: "군의관·공보의 강제배치", cost: 34, description: "의료 대응력을 즉시 보강합니다.", preview: "병상 부담 감소" },
        { id: "burnout_pay", label: "위험수당·숙소 즉시 지급", cost: 26, description: "현장 이탈과 피로를 낮춥니다.", preview: "신뢰도·의료력 회복" },
      ],
      apply: () => {
        state.player.medicalCapacity -= 9;
        state.player.publicFear += 4;
        [...state.regions].sort((a, b) => b.hospitalStress - a.hospitalStress).slice(0, 3).forEach((region) => {
          region.hospitalStress = Math.min(1, region.hospitalStress + 0.18);
        });
      },
    },
  ];

  if (state.turn === 1) {
    const openingEvent = events.find((event) => event.id === "hufs_diplomat_cluster")!;
    openingEvent.apply();
    normalizePlayer(state.player);
    return {
      id: `${openingEvent.id}-${state.turn}`,
      title: openingEvent.title,
      description: openingEvent.description,
      regionIds: openingEvent.regionIds,
      options: openingEvent.options,
      turn: state.turn,
    };
  }

  const stageEvents = events.filter((event) => event.regionIds.some((id) => stage.focus.includes(id)));
  const event = (stageEvents.length ? stageEvents : events)[Math.floor(Math.random() * (stageEvents.length || events.length))];
  event.apply();
  normalizePlayer(state.player);
  return {
    id: `${event.id}-${state.turn}`,
    title: event.title,
    description: event.description,
    regionIds: event.regionIds,
    options: event.options,
    turn: state.turn,
  };
}

function updateRegion(region: Region, state: GameState) {
  const { virus, player } = state;
  const stage = getStage(state.turn);
  const susceptible = Math.max(0, region.population - region.infected - region.recovered - region.dead);
  const densityBonus = 1 + region.density * 1.9 + (region.transitHub ? 0.28 : 0) + (region.border ? 0.16 : 0) + (stage.focus.includes(region.id) ? 0.44 : 0);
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

  const hasLocalSeed = region.infected > 0 || stage.focus.includes(region.id);
  const seed = hasLocalSeed
    ? Math.min(0.034, (region.infected / region.population) * 0.72 + (region.infected > 0 ? 0.0005 : 0) + (stage.focus.includes(region.id) ? 0.0012 : 0))
    : 0;
  let newCases = Math.round(region.infected * transmission * 0.63 + susceptible * seed * transmission);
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
  const stage = getStage(state.turn);

  sources.forEach((source) => {
    if (source.infected < 25) return;
    const stageTargets = stage.focus.filter((id) => id !== source.id);
    const candidates = [...new Set([...(neighbors[source.id] ?? []), ...stageTargets.slice(0, 4)])];
    candidates.forEach((toRegionId) => {
      const target = byId.get(toRegionId);
      if (!target) return;
      const routePressure = source.infected / source.population;
      const mobility = source.mobilityModifier * (source.transitHub || target.transitHub ? 1.25 : 1);
      const stageBoost = stage.focus.includes(target.id) ? 0.24 : 0;
      const chance = Math.min(0.74, routePressure * 22 * mobility + stageBoost + (source.border ? 0.04 : 0));
      if (Math.random() > chance) return;

      const susceptible = Math.max(0, target.population - target.infected - target.recovered - target.dead);
      const calculated = Math.round(source.infected * (0.0024 + Math.random() * 0.0052) * (stage.focus.includes(target.id) ? 1.65 : 1));
      const imported = Math.min(susceptible, calculated);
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

  if (player.medicalCapacity <= 8 && worstStress >= 0.92) {
    state.status = "lost";
    state.resultTitle = "대응 체계 붕괴";
    state.resultBody = "의료 대응력이 더 이상 버티지 못합니다.";
    return;
  }

  if (state.turn >= state.maxTurns) {
    state.status = totals.caseRatio < 0.35 && worstStress < 0.75 ? "won" : "lost";
    state.resultTitle = state.status === "won" ? "10턴 방어 성공" : "전국 유행 통제 실패";
    state.resultBody = state.status === "won" ? "10턴 안에 백신 도착까지 전국 확산을 제한했습니다." : "10턴 안에 전국 감염과 의료 압박이 통제 범위를 넘었습니다.";
  }
}

export function advanceTurn(current: GameState, actionId: ActionId): GameState {
  if (current.phase !== "decision" || current.status === "won" || current.status === "lost") return current;
  if (current.usedActionIds.includes(actionId)) return current;

  const state: GameState = structuredClone(current);
  const beforeTrust = state.player.publicTrust;
  const beforeBudget = state.player.budget;
  const beforeRegionalCases = new Map(state.regions.map((region) => [region.id, region.infected + region.recovered + region.dead]));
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

  state.virus.infectivity = Math.min(0.88, state.virus.infectivity + 0.011 + state.turn * 0.0015);
  state.virus.lethality = Math.min(0.16, state.virus.lethality + 0.00075);
  state.virus.evasion = Math.min(0.85, state.virus.evasion + 0.002);
  state.virus.detectionEscape = Math.min(0.7, state.virus.detectionEscape + 0.0015);

  const actionEvent = applyAction(state, actionId);
  const stage = getStage(state.turn);
  const stageLog = createLog(state, `확산 단계: ${stage.title}`, stage.news, state.turn >= 9 ? "비상" : "위험");
  const mutationEvent = mutateVirus(state);
  const randomEvent = maybeCreateEvent(state);

  let totalNewCases = state.regions.reduce((sum, region) => sum + region.lastNewCases, 0);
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
  const income = Math.max(22, 27 + Math.floor(Math.max(0, state.player.supplyStability - 48) / 8) - Math.floor(totalNewCases / 1100000));
  state.player.budget += income;
  state.player.supplyStability -= 2;
  state.player.medicalCapacity -= 1;
  state.player.quarantineCapacity -= 1;
  state.player.policyFatigue = Math.max(0, state.player.policyFatigue - 2);
  state.player.vaccineProgress += Math.max(7, 10 + difficulty.vaccineGainOffset + (state.player.publicTrust >= 62 ? 2 : 0) + (state.player.medicalCapacity >= 70 ? 1 : 0) - (totalNewDeaths > 30000 ? 1 : 0));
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
  state.pendingEvent = randomEvent;
  state.usedActionIds = actionId === "none" ? state.usedActionIds : [...state.usedActionIds, actionId];
  state.resolvingSummary = `신규 감염 ${totalNewCases.toLocaleString("ko-KR")}명, 신규 사망 ${totalNewDeaths.toLocaleString("ko-KR")}명`;
  const focusedAddedCases = stage.focus.reduce((sum, id) => {
    const region = state.regions.find((item) => item.id === id);
    if (!region) return sum;
    const before = beforeRegionalCases.get(id) ?? 0;
    return sum + Math.max(0, region.infected + region.recovered + region.dead - before);
  }, 0);
  const action = actions.find((item) => item.id === actionId);
  state.lastOutcome = {
    actionTitle: action?.label ?? "대응",
    preventedCases: Math.max(0, Math.round(totalNewCases * (actionId === "distance" ? 0.22 : actionId === "mask" ? 0.14 : actionId === "screening" ? 0.16 : actionId === "quarantine" ? 0.12 : 0.06))),
    addedCases: focusedAddedCases,
    deaths: totalNewDeaths,
    trustDelta: state.player.publicTrust - beforeTrust,
    budgetDelta: state.player.budget - beforeBudget,
    stageTitle: stage.title,
  };
  const eventLog = randomEvent ? createLog(state, `뉴스 속보: ${randomEvent.title}`, randomEvent.description, state.turn > 8 ? "비상" : "위험") : null;
  state.log = [spreadLog, stageLog, actionEvent, mutationEvent, eventLog].filter(Boolean).concat(state.log).slice(0, 12) as GameEvent[];
  updateResult(state);
  return state;
}

export function chooseEmergencyOption(current: GameState, optionId: string): GameState {
  if (!current.pendingEvent || current.phase !== "eventChoice") return current;
  const option = current.pendingEvent.options.find((item) => item.id === optionId);
  if (!option || current.player.budget < option.cost) return current;
  const pendingEvent = current.pendingEvent;

  const state: GameState = structuredClone(current);
  const beforeBudget = state.player.budget;
  const beforeTrust = state.player.publicTrust;
  state.player.budget -= option.cost;
  const targets = state.regions.filter((region) => state.pendingEvent?.regionIds.includes(region.id));
  const beforeTargetCases = targets.reduce((sum, region) => sum + region.infected + region.recovered + region.dead, 0);

  if (["cluster_lockdown", "seoul_trace"].includes(option.id)) {
    targets.forEach((region) => {
      region.spreadModifier *= 0.58;
      region.mobilityModifier *= 0.72;
      region.infected = Math.round(region.infected * 0.94);
    });
    state.player.publicTrust -= option.id === "seoul_trace" ? 4 : 2;
    state.player.publicFear += 2;
  }

  if (["cluster_medical", "burnout_shift", "burnout_pay"].includes(option.id)) {
    state.player.medicalCapacity += option.id === "burnout_shift" ? 11 : 7;
    state.player.publicTrust += option.id === "burnout_pay" ? 4 : 1;
    targets.forEach((region) => {
      region.hospitalStress = Math.max(0, region.hospitalStress - 0.2);
    });
  }

  if (["anonymous_testing", "mask_ration"].includes(option.id)) {
    state.virus.detectionEscape = Math.max(0, state.virus.detectionEscape - 0.035);
    state.player.publicFear = Math.max(0, state.player.publicFear - 5);
    targets.forEach((region) => {
      region.spreadModifier *= 0.88;
    });
  }

  if (["logistics_alt", "mask_ration"].includes(option.id)) {
    state.player.supplyStability += 12;
    targets.forEach((region) => {
      region.supplyStress = Math.max(0, region.supplyStress - 0.22);
    });
  }

  if (["campus_trace", "airport_manifest"].includes(option.id)) {
    targets.forEach((region) => {
      region.infected = Math.round(region.infected * (option.id === "airport_manifest" ? 0.95 : 0.93));
      region.spreadModifier *= option.id === "airport_manifest" ? 0.82 : 0.78;
    });
    state.virus.detectionEscape = Math.max(0, state.virus.detectionEscape - 0.03);
    state.player.publicTrust += 1;
  }

  normalizePlayer(state.player);
  const afterTargetCases = targets.reduce((sum, region) => sum + region.infected + region.recovered + region.dead, 0);
  const removedCases = Math.max(0, beforeTargetCases - afterTargetCases);
  state.changedRegionIds = pendingEvent.regionIds;
  state.lastOutcome = {
    actionTitle: option.label,
    preventedCases: removedCases + Math.round(targets.reduce((sum, region) => sum + region.population, 0) * 0.0005),
    addedCases: 0,
    deaths: 0,
    trustDelta: state.player.publicTrust - beforeTrust,
    budgetDelta: state.player.budget - beforeBudget,
    stageTitle: pendingEvent.title,
  };
  state.resolvingSummary = `${pendingEvent.title}: ${option.label} 시행, 노출 지역 전파압 감소`;
  state.log = [
    createLog(state, `긴급 대응: ${option.label}`, `${pendingEvent.title} - ${option.description}. 지도 표시 지역에 통제권을 투입했습니다.`, "위험"),
    ...state.log,
  ].slice(0, 12);
  state.pendingEvent = null;
  state.eventRegionIds = [];
  state.transmissions = [];
  state.phase = "resolving";
  state.status = "running";
  return state;
}

export function applyRegionalAction(current: GameState, actionId: RegionalActionId): GameState {
  if (current.phase !== "decision" || current.status === "won" || current.status === "lost") return current;
  if (current.turn < 3) return current;
  const defs: Record<RegionalActionId, { label: string; cost: number }> = {
    regional_screening: { label: "선택 지역 집중 검사", cost: 18 },
    regional_beds: { label: "선택 지역 병상 집중", cost: 22 },
    regional_lockdown: { label: "선택 지역 이동 제한", cost: 26 },
  };
  const def = defs[actionId];
  if (current.player.budget < def.cost) return current;

  const state: GameState = structuredClone(current);
  const region = state.regions.find((item) => item.id === state.selectedRegionId);
  if (!region) return current;

  const beforeBudget = state.player.budget;
  const beforeTrust = state.player.publicTrust;
  const beforeInfected = region.infected;
  const beforeStress = region.hospitalStress;
  state.player.budget -= def.cost;

  if (actionId === "regional_screening") {
    region.spreadModifier *= 0.72;
    region.infected = Math.round(region.infected * 0.93);
    state.virus.detectionEscape = Math.max(0, state.virus.detectionEscape - 0.015);
    state.player.policyFatigue += 2;
  }
  if (actionId === "regional_beds") {
    region.hospitalStress = Math.max(0, region.hospitalStress - 0.24);
    state.player.medicalCapacity += 3;
  }
  if (actionId === "regional_lockdown") {
    region.mobilityModifier *= 0.58;
    region.spreadModifier *= 0.68;
    region.infected = Math.round(region.infected * 0.98);
    region.protestRisk = Math.min(1, region.protestRisk + 0.12);
    state.player.publicTrust -= 2;
    state.player.policyFatigue += 4;
  }
  normalizePlayer(state.player);
  const removedCases = Math.max(0, beforeInfected - region.infected);
  const stressDrop = Math.max(0, beforeStress - region.hospitalStress);
  state.phase = "resolving";
  state.status = "running";
  state.changedRegionIds = [region.id];
  state.eventRegionIds = [];
  state.transmissions = [];
  state.lastOutcome = {
    actionTitle: def.label,
    preventedCases: removedCases + Math.round(region.population * (actionId === "regional_lockdown" ? 0.0011 : actionId === "regional_screening" ? 0.0008 : 0.00035)),
    addedCases: 0,
    deaths: 0,
    trustDelta: state.player.publicTrust - beforeTrust,
    budgetDelta: state.player.budget - beforeBudget,
    stageTitle: `${region.name} 현장 통제`,
  };
  state.resolvingSummary =
    actionId === "regional_beds"
      ? `${region.name} 병상 부담 ${(stressDrop * 100).toFixed(0)}%p 완화`
      : `${region.name} 즉시 격리 ${removedCases.toLocaleString("ko-KR")}명, 다음 턴 전파압 감소`;
  state.log = [createLog(state, def.label, `${region.name} 지도에 통제권을 투입했습니다. ${state.resolvingSummary}`, "위험"), ...state.log].slice(0, 12);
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
  const activeSurgeRatio = state.lastNewCases / totals.population;
  const caseRisk = (totals.caseRatio / 0.2) * 100;
  const activeSurgeRisk = (activeSurgeRatio / 0.012) * 100;
  const deathRisk = (totals.deadRatio / 0.008) * 100;
  const medicalRisk = Math.max(0, worstStress - 0.42) * 90 + Math.max(0, 45 - state.player.medicalCapacity) * 0.9;
  const supplyRisk = Math.max(0, 50 - state.player.supplyStability) * 1.2;
  const trustRisk = Math.max(0, 45 - state.player.publicTrust) * 1.05;
  const weightedRisk = caseRisk * 0.42 + activeSurgeRisk * 0.18 + deathRisk * 0.18 + medicalRisk * 0.15 + supplyRisk * 0.04 + trustRisk * 0.03;
  return clamp(Math.round(weightedRisk));
}
