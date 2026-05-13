import type { Difficulty } from "../types/game";

export const difficulties: Difficulty[] = [
  {
    id: "easy",
    label: "쉬움",
    description: "예산과 백신 진행이 넉넉하고 돌발 이벤트가 적습니다.",
    initialBudget: 470,
    infectivityMultiplier: 0.88,
    eventRiskMultiplier: 0.78,
    vaccineGainOffset: 2,
  },
  {
    id: "normal",
    label: "보통",
    description: "기본 확산 속도와 대응 자원으로 시작합니다.",
    initialBudget: 400,
    infectivityMultiplier: 1,
    eventRiskMultiplier: 1,
    vaccineGainOffset: 0,
  },
  {
    id: "hard",
    label: "어려움",
    description: "확산이 빠르고 이벤트 압박이 큽니다.",
    initialBudget: 335,
    infectivityMultiplier: 1.16,
    eventRiskMultiplier: 1.24,
    vaccineGainOffset: -1,
  },
];

export function getDifficulty(id: string) {
  return difficulties.find((difficulty) => difficulty.id === id) ?? difficulties[1];
}
