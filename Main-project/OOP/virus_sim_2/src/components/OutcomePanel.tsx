import type { GameState } from "../types/game";

export function OutcomePanel({ state }: { state: GameState }) {
  if (!state.lastOutcome) return null;
  const outcome = state.lastOutcome;

  return (
    <section className="outcome-panel">
      <div className="panel-heading">
        <div>
          <p className="eyebrow">Turn result</p>
          <h2>{outcome.stageTitle}</h2>
        </div>
      </div>
      <div className="outcome-grid">
        <p><span>시행 대응</span><strong>{outcome.actionTitle}</strong></p>
        <p><span>추정 억제</span><strong>{outcome.preventedCases.toLocaleString("ko-KR")}명</strong></p>
        <p><span>단계 확산</span><strong>{outcome.addedCases.toLocaleString("ko-KR")}명</strong></p>
        <p><span>신규 사망</span><strong>{outcome.deaths.toLocaleString("ko-KR")}명</strong></p>
        <p><span>신뢰도 변화</span><strong>{outcome.trustDelta > 0 ? "+" : ""}{outcome.trustDelta}</strong></p>
        <p><span>예산 변화</span><strong>{outcome.budgetDelta > 0 ? "+" : ""}{outcome.budgetDelta}억</strong></p>
      </div>
    </section>
  );
}
