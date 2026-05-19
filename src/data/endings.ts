import type { ChoiceTag, EndingType, StoryEnding, StoryMetrics } from "../types/game";

const endingBase: Record<EndingType, Omit<StoryEnding, "summary" | "responsibility"> & { summary: (notes: string[]) => string; responsibility: (metrics: StoryMetrics) => string }> = {
  trustCollapse: {
    type: "trustCollapse",
    title: "질서는 내려졌지만, 국가는 따르지 않았다",
    grade: "신뢰 붕괴 엔딩",
    summary: (notes) =>
      `국가는 마지막 72시간을 벌기 위해 비상통제권을 발동했다. 감염 속도는 실제로 느려졌지만, 시민들은 더 이상 정부의 명령을 공공의 안전으로 받아들이지 않았다. ${notes.join(" ")}`,
    responsibility: () =>
      "청문회에서 당신은 확산을 막기 위한 불가피한 결정이었다고 답했다. 그러나 사람들은 감염보다 먼저 정부의 통제를 기억했다.",
    finalLine: "국가는 감염을 늦췄지만, 국민을 설득하지 못했다.",
  },
  economicCollapse: {
    type: "economicCollapse",
    title: "돈은 풀렸지만, 거리는 비어 있었다",
    grade: "경제 붕괴 엔딩",
    summary: (notes) =>
      `지원금은 빠르게 지급됐고 발표 직후 여론은 잠시 안정됐다. 하지만 사람들은 소비하지 않았다. 감염 공포와 반복된 통제의 기억은 소비보다 저축을 선택하게 만들었다. ${notes.join(" ")}`,
    responsibility: () =>
      "당신은 국민 생계를 지키기 위한 결정이었다고 말했다. 그러나 폐업한 골목과 얼어붙은 고용 지표는 그 결정을 변명해주지 못했다.",
    finalLine: "국가는 현금을 지급했지만, 미래에 대한 믿음을 지급하지는 못했다.",
  },
  medicalCollapse: {
    type: "medicalCollapse",
    title: "병원은 열려 있었지만, 치료할 사람은 없었다",
    grade: "의료 붕괴 엔딩",
    summary: (notes) =>
      `전국 의료 체계는 하나의 지휘 체계로 묶였다. 처음 며칠 동안 사망률은 낮아지는 것처럼 보였다. 하지만 의료진은 이미 한계에 가까웠다. ${notes.join(" ")}`,
    responsibility: () =>
      "당신은 생명을 살리기 위한 총동원이었다고 말했다. 의료진 유가족들은 그 말을 듣고 청문회장을 떠났다.",
    finalLine: "국가는 병상을 세었지만, 그 병상을 지킬 사람을 세지 않았다.",
  },
  scarredStability: {
    type: "scarredStability",
    title: "진실은 공개됐고, 책임은 남았다",
    grade: "상처뿐인 안정 엔딩",
    summary: (notes) =>
      `백신 접종 우선순위, 사망자 통계, 병상 배정 기준, 정책 회의록 일부가 공개됐다. 접종 혼란은 줄었지만 책임 공방도 시작됐다. ${notes.join(" ")}`,
    responsibility: () =>
      "당신의 이름은 방역 성공보다 청문회 증인 명단에 먼저 올랐다. 최악은 막았지만, 모든 피해를 막지는 못했다.",
    finalLine: "국가는 살아남았고, 책임은 기록으로 남았다.",
  },
};

export function createEnding(type: EndingType, tagCounts: Record<ChoiceTag, number>, metrics: StoryMetrics): StoryEnding {
  const notes: string[] = [];
  if (tagCounts.control >= 3) notes.push("초기부터 반복된 통제와 동선 추적은 재난 이후에도 감시 체계 논쟁으로 남았다.");
  if (tagCounts.economy >= 3) notes.push("경제를 지키려는 결정은 많았지만, 지원과 제한이 반복되며 시장은 방향을 잃었다.");
  if (tagCounts.medical >= 3) notes.push("의료 자원은 계속 투입됐지만, 피로가 누적된 현장은 백신 도착 뒤에도 회복되지 않았다.");
  if (tagCounts.transparency >= 2) notes.push("기록과 정보 공개는 가짜뉴스를 줄였지만, 동시에 책임을 피할 수 없게 만들었다.");
  if (metrics.trust < 35) notes.push("정부 신뢰는 이미 낮아져 어떤 발표도 설득보다 방어처럼 들렸다.");
  if (metrics.economy < 35) notes.push("지원금과 통제 사이에서 골목상권은 다음 해를 버티지 못했다.");
  if (metrics.medical < 35) notes.push("의료진의 번아웃은 별도의 재난으로 기록됐다.");
  if (notes.length === 0) notes.push("최악의 지표는 피했지만, 유족과 피해 업종 앞에서 숫자는 충분한 답이 되지 못했다.");

  const base = endingBase[type];
  return {
    type,
    title: base.title,
    grade: base.grade,
    summary: base.summary(notes),
    responsibility: base.responsibility(metrics),
    finalLine: base.finalLine,
  };
}
