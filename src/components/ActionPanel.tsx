import { actions } from "../data/actions";
import type { ActionId, GameState } from "../types/game";

interface ActionPanelProps {
  state: GameState;
  onAction: (action: ActionId) => void;
}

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
              <span className="action-title">{action.label}</span>
              <span className="action-cost">{action.cost}억</span>
              <span className="action-intent">{action.intent}</span>
              <span className="action-downside">{action.downside}</span>
            </button>
          );
        })}
      </div>
    </section>
  );
}
