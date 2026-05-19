import { createEnding } from "../data/endings";
import { storyPhases } from "../data/phases";
import { createRegions } from "../data/regions";
import type { ChoiceTag, DecisionRecord, GameEvent, Region, RegionId, StoryChoice, StoryMetrics, StoryState, Transmission } from "../types/game";

const clamp = (value: number, min = 0, max = 100) => Math.max(min, Math.min(max, value));

const initialMetrics: StoryMetrics = {
  trust: 65,
  economy: 72,
  medical: 76,
  control: 20,
  transparency: 18,
  vaccine: 0,
  collapse: 6,
};

const phaseCasePressure = [52000, 130000, 300000, 650000, 1100000, 1750000, 2400000];
const endingCollapseRelief = {
  trustCollapse: 6,
  economicCollapse: 9,
  medicalCollapse: 13,
  scarredStability: 24,
} as const;

function createLog(turn: number, title: string, description: string, severity: GameEvent["severity"] = "위험"): GameEvent {
  return { turn, title, description, severity };
}

function applyDeltas(metrics: StoryMetrics, choice: StoryChoice) {
  const next = { ...metrics };
  Object.entries(choice.deltas).forEach(([key, value]) => {
    const metricKey = key as keyof StoryMetrics;
    const scaledValue = metricKey === "collapse" ? (value ?? 0) * 0.35 : value ?? 0;
    next[metricKey] = clamp(next[metricKey] + scaledValue);
  });
  next.vaccine = clamp(next.vaccine + 6);
  next.collapse = clamp(next.collapse + Math.max(0, 55 - next.trust) * 0.02 + Math.max(0, 55 - next.economy) * 0.025 + Math.max(0, 55 - next.medical) * 0.03);
  return next;
}

function applyRegionalPressure(regions: Region[], phaseIndex: number, regionIds: RegionId[], choice: StoryChoice) {
  const pressure = phaseCasePressure[phaseIndex] ?? 120000;
  const controlRelief = choice.tags.includes("control") ? 0.78 : 1;
  const medicalRelief = choice.tags.includes("medical") ? 0.9 : 1;
  const next = structuredClone(regions);
  next.forEach((region) => {
    region.lastNewCases = 0;
    region.lastNewDeaths = 0;
  });
  regionIds.forEach((id, index) => {
    const region = next.find((item) => item.id === id);
    if (!region) return;
    const added = Math.round((pressure / Math.max(1, regionIds.length)) * (1 + index * 0.08) * controlRelief);
    const deaths = Math.round(added * 0.006 * medicalRelief);
    region.infected = Math.min(region.population - region.dead, region.infected + added - deaths);
    region.dead += deaths;
    region.lastNewCases = added;
    region.lastNewDeaths = deaths;
    region.hospitalStress = clamp(region.hospitalStress * 100 + added / region.population * 900, 0, 100) / 100;
  });
  return next;
}

function createTransmissions(regionIds: RegionId[]): Transmission[] {
  if (regionIds.length < 2) return [];
  return regionIds.slice(1, 5).map((toRegionId, index) => ({
    fromRegionId: regionIds[index],
    toRegionId,
    cases: 4200 + index * 1850,
  }));
}

function countTags(decisions: DecisionRecord[]) {
  return decisions.reduce(
    (counts, decision) => {
      decision.tags.forEach((tag) => {
        counts[tag] += 1;
      });
      return counts;
    },
    { trust: 0, economy: 0, medical: 0, control: 0, transparency: 0 } satisfies Record<ChoiceTag, number>,
  );
}

function getActiveCases(regions: Region[]) {
  return regions.reduce((sum, region) => sum + region.infected, 0);
}

function getMetricDeltas(before: StoryMetrics, after: StoryMetrics): Partial<Record<keyof StoryMetrics, number>> {
  return {
    trust: after.trust - before.trust,
    economy: after.economy - before.economy,
    medical: after.medical - before.medical,
    control: after.control - before.control,
    transparency: after.transparency - before.transparency,
    vaccine: after.vaccine - before.vaccine,
    collapse: after.collapse - before.collapse,
  };
}

function calmRegionsAfterVaccine(regions: Region[]) {
  return structuredClone(regions).map((region) => ({
    ...region,
    recovered: region.recovered + region.infected,
    infected: 0,
    lastNewCases: 0,
    lastNewDeaths: 0,
    hospitalStress: Math.min(region.hospitalStress, 0.12),
  }));
}

export function createInitialStoryState(): StoryState {
  const firstPhase = storyPhases[0];
  return {
    phaseIndex: 0,
    phase: "setup",
    metrics: initialMetrics,
    lastMetricDeltas: {},
    lastActiveCasesDelta: 0,
    regions: createRegions(),
    selectedRegionId: "SE",
    changedRegionIds: [],
    eventRegionIds: [],
    transmissions: [],
    log: [createLog(0, "뉴스 속보: 한국외대 외교관 초청 행사 집단 감염", "인천공항 입국 동선과 서울 행사장 접촉망 조사가 시작됐다.", "주의")],
    decisions: [],
    lastChoice: null,
    lastResult: firstPhase.briefing,
    ending: null,
  };
}

export function startStory(): StoryState {
  const firstPhase = storyPhases[0];
  return { ...createInitialStoryState(), phase: "decision", eventRegionIds: firstPhase.regions };
}

export function chooseStoryOption(current: StoryState, choiceId: string): StoryState {
  if (current.phase !== "decision") return current;
  const phase = storyPhases[current.phaseIndex];
  const choice = phase.choices.find((item) => item.id === choiceId);
  if (!choice) return current;
  const metrics = applyDeltas(current.metrics, choice);
  if (phase.type !== "ending") metrics.vaccine = Math.min(metrics.vaccine, 88);
  const regions = applyRegionalPressure(current.regions, current.phaseIndex, phase.regions, choice);
  const activeCollapsePressure = phase.type === "ending" ? Math.min(12, getActiveCases(regions) / 500000) : Math.min(24, getActiveCases(regions) / 180000);
  metrics.collapse = clamp(metrics.collapse + activeCollapsePressure);
  const lastMetricDeltas = getMetricDeltas(current.metrics, metrics);
  const lastActiveCasesDelta = getActiveCases(regions) - getActiveCases(current.regions);
  const decisions = [
    ...current.decisions,
    {
      phaseId: phase.id,
      phaseTitle: phase.title,
      choiceId: choice.id,
      label: choice.label,
      tags: choice.tags,
      result: choice.result,
    },
  ];
  const common = {
    ...current,
    phase: "resolving" as const,
    metrics,
    lastMetricDeltas,
    lastActiveCasesDelta,
    regions,
    changedRegionIds: phase.regions,
    eventRegionIds: phase.regions,
    transmissions: createTransmissions(phase.regions),
    decisions,
    lastChoice: choice,
    lastResult: choice.result,
    log: [createLog(current.phaseIndex + 1, `뉴스 속보: ${phase.title}`, choice.news, phase.type === "ending" ? "비상" : "위험"), ...current.log].slice(0, 10),
  };
  if (phase.type === "ending" && choice.endingType) {
    const endingMetrics = { ...metrics, vaccine: 100, collapse: Math.max(0, metrics.collapse - endingCollapseRelief[choice.endingType]) };
    const calmRegions = calmRegionsAfterVaccine(regions);
    return {
      ...common,
      metrics: endingMetrics,
      lastMetricDeltas: getMetricDeltas(current.metrics, endingMetrics),
      lastActiveCasesDelta: -getActiveCases(current.regions),
      regions: calmRegions,
      changedRegionIds: phase.regions,
      eventRegionIds: [],
      transmissions: createTransmissions(phase.regions),
      lastResult: `${choice.result} 백신 공급 항공편이 서울 권역에 도착하며 감염 지도는 소강 상태로 전환되고 있다.`,
      ending: createEnding(choice.endingType, countTags(decisions), endingMetrics),
    };
  }
  return common;
}

export function advanceStoryPhase(current: StoryState): StoryState {
  if (current.phase !== "resolving") return current;
  const nextIndex = Math.min(current.phaseIndex + 1, storyPhases.length - 1);
  if (current.ending) {
    return { ...current, phase: "ended", eventRegionIds: [], transmissions: [] };
  }
  return {
    ...current,
    phaseIndex: nextIndex,
    phase: "decision",
    eventRegionIds: storyPhases[nextIndex].regions,
    transmissions: [],
    lastChoice: null,
  };
}
