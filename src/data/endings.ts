import type { EndingType, StoryEnding } from "../types/game";

const endings: Record<EndingType, StoryEnding> = {
  trust: {
    type: "trust",
    title: "사람들은 정부보다 서로를 더 두려워했다",
    subtitle: "폭동 · 무정부 상태",
    evaluation: "불신 사회 엔딩",
    message:
      "강한 통제는 확산을 늦췄다.\n하지만 사람들은 바이러스보다 서로를 먼저 의심하기 시작했다.\n정부 발표보다 소문이 더 빨랐고,\n공동체는 끝내 하나의 진실로 돌아오지 못했다.\n백신은 도착했다.\n그러나 불신은 사라지지 않았다.",
    finalLine: "국가는 유지됐지만, 국민은 서로를 잃었다.",
  },
  medical: {
    type: "medical",
    title: "병원은 살아남았지만, 의료는 무너졌다",
    subtitle: "의료 시스템 붕괴",
    evaluation: "의료 소진 엔딩",
    message:
      "당신은 의료 시스템을 지키기 위해 모든 자원을 투입했다.\n중환자 병동은 버텼지만,\n그 대가로 수많은 일반 의료와 의료 인력이 사라졌다.\n의료진은 현장을 떠났고,\n대한민국은 더 이상 의료 선진국으로 불리지 않았다.\n백신은 도착했다.\n하지만 의료의 미래는 돌아오지 않았다.",
    finalLine: "환자는 살렸지만, 의료의 미래는 지키지 못했다.",
  },
  budget: {
    type: "budget",
    title: "거리는 멈췄고, 경제도 멈췄다",
    subtitle: "내수경제 붕괴",
    evaluation: "장기 침체 엔딩",
    message:
      "도시는 조용해졌다.\n하지만 그것은 안전 때문이 아니라, 사람들이 소비를 멈췄기 때문이었다.\n자영업은 무너졌고,\n청년들은 미래 대신 생존을 이야기하기 시작했다.\n백신은 도착했다.\n사람들은 다시 거리로 나왔지만, 경제는 돌아오지 않았다.",
    finalLine: "바이러스는 끝났지만, 사람들은 다시 지갑을 열지 않았다.",
  },
  freedom: {
    type: "freedom",
    title: "대한민국은 바이러스를 통제했다. 그리고 국민도 함께 통제했다",
    subtitle: "감시국가",
    evaluation: "통제 사회 엔딩",
    message:
      "모든 이동과 접촉은 기록되었다.\n정부는 그것이 국민을 지키기 위한 선택이라고 설명했다.\n그리고 실제로 효과는 있었다.\n확산은 통제됐고, 세계는 대한민국의 방역을 성공 사례로 소개했다.\n하지만 사람들은 점점 감시에 익숙해졌다.\n백신은 도착했다.\n그러나 감시는 끝나지 않았다.",
    finalLine: "사람들은 안전을 얻었지만, 자유를 잃는 것에 익숙해졌다.",
  },
};

export function createEnding(type: EndingType): StoryEnding {
  return endings[type];
}
