import type { Difficulty } from "../types/game";

export const difficulties: Difficulty[] = [
  {
    id: "easy",
    label: "쉬움",
    description: "10턴 안에 백신 도착까지 버티는 완화 모드입니다.",
    initialBudget: 460,
    infectivityMultiplier: 1.14,
    eventRiskMultiplier: 0.95,
    vaccineGainOffset: 2,
  },
  {
    id: "normal",
    label: "보통",
    description: "10턴 안에 전국 확산과 백신 속도 사이에서 버티는 기본 모드입니다.",
    initialBudget: 405,
    infectivityMultiplier: 1.36,
    eventRiskMultiplier: 1.18,
    vaccineGainOffset: 0,
  },
  {
    id: "hard",
    label: "어려움",
    description: "초반부터 광역 전파가 발생하고 이벤트 압박이 큽니다.",
    initialBudget: 345,
    infectivityMultiplier: 1.64,
    eventRiskMultiplier: 1.45,
    vaccineGainOffset: -1,
  },
];

export function getDifficulty(id: string) {
  return difficulties.find((difficulty) => difficulty.id === id) ?? difficulties[1];
}
