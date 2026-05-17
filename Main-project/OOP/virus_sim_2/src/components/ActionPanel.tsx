import { actions } from "../data/actions";
import type { ActionId, GameState } from "../types/game";

interface ActionPanelProps {
  state: GameState;
  onAction: (action: ActionId) => void;
}

const tradeoffs: Record<ActionId, { good: string; bad: string }> = {
  medical: { good: "의료력+ 사망위험↓", bad: "확산 억제 약함" },
  distance: { good: "전파↓↓ 이동↓", bad: "신뢰↓ 피로↑ 공급↓" },
  mask: { good: "전파↓ 공포↓", bad: "피로↑ 즉효 중간" },
  hospital: { good: "병상↑ 사망↓", bad: "비용 큼" },
  quarantine: { good: "은닉감염↓ 추적↑", bad: "후반 단독효과 약함" },
  supply: { good: "공급↑ 공포↓", bad: "감염 억제 약함" },
  briefing: { good: "신뢰↑ 피로↓", bad: "지도 변화 작음" },
  screening: { good: "검사회피↓", bad: "비용↑ 의료부담↑" },
  none: { good: "시간 확보 예산 보존", bad: "추가 억제 약함" },
};

export function ActionPanel({ state, onAction }: ActionPanelProps) {
  const ended = state.status === "won" || state.status === "lost";
  const locked = state.phase !== "decision";
  return (
    <section className="action-panel">
      <div className="panel-heading">
        <div>
          <p className="eyebrow">Policy deck</p>
          <h2>이번 달 대응</h2>
        </div>
        <span className="budget">{state.player.budget}억</span>
      </div>
      <div className="action-grid">
        {actions.filter((action) => !state.usedActionIds.includes(action.id)).map((action) => {
          const disabled = ended || locked || state.player.budget < action.cost;
          return (
            <button key={action.id} className="action-card" disabled={disabled} onClick={() => onAction(action.id)}>
              <span className="action-head">
                <span className="action-title">{action.label}</span>
                <span className="action-cost">{action.cost}억</span>
              </span>
              <span className="tradeoff-row">
                <span className="tradeoff good">{tradeoffs[action.id].good}</span>
                <span className="tradeoff bad">{tradeoffs[action.id].bad}</span>
              </span>
            </button>
          );
        })}
      </div>
    </section>
  );
}
