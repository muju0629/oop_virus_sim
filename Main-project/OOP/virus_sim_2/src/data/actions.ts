import type { ActionDef } from "../types/game";

export const actions: ActionDef[] = [
  {
    id: "medical",
    label: "의료진 파견",
    cost: 20,
    intent: "의료 대응력과 현장 안정도를 올립니다.",
    downside: "직접 확산 억제력은 제한적입니다.",
  },
  {
    id: "distance",
    label: "사회적 거리두기",
    cost: 35,
    intent: "전국 이동량과 접촉 전파를 크게 줄입니다.",
    downside: "신뢰도, 공급 안정도, 정책 피로가 악화됩니다.",
  },
  {
    id: "mask",
    label: "실내 마스크 의무화",
    cost: 22,
    intent: "실내 전파율을 낮추고 공포를 완화합니다.",
    downside: "반복 시행 시 정책 피로가 누적됩니다.",
  },
  {
    id: "hospital",
    label: "긴급 병상 확보",
    cost: 45,
    intent: "병상 부담과 사망 위험을 줄입니다.",
    downside: "비용이 크고 전파 자체를 막지는 못합니다.",
  },
  {
    id: "quarantine",
    label: "접촉자 추적 강화",
    cost: 28,
    intent: "검역 역량을 높이고 숨은 감염을 줄입니다.",
    downside: "대규모 확산 이후에는 단독 효과가 약합니다.",
  },
  {
    id: "supply",
    label: "생필품 공급 안정화",
    cost: 30,
    intent: "공급망 불안과 지역 스트레스를 낮춥니다.",
    downside: "의료 붕괴를 직접 막지는 못합니다.",
  },
  {
    id: "briefing",
    label: "정부 합동 브리핑",
    cost: 18,
    intent: "신뢰도를 회복하고 정책 피로를 낮춥니다.",
    downside: "확산 억제 효과는 간접적입니다.",
  },
  {
    id: "screening",
    label: "임시 검사소 확대",
    cost: 32,
    intent: "은닉 감염과 검사 회피를 줄입니다.",
    downside: "검역 역량 소모가 큽니다.",
  },
  {
    id: "none",
    label: "기존 대응 유지",
    cost: 0,
    intent: "새 전국 정책 없이 기존 현장 체계를 유지하며 시간을 보냅니다.",
    downside: "추가 억제력은 낮지만 백신 개발 시간을 확보합니다.",
  },
];
