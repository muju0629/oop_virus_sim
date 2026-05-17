import type { GameState, RegionalActionId } from "../types/game";

const regionalActions: { id: RegionalActionId; label: string; cost: number; description: string }[] = [
  { id: "regional_screening", label: "집중 검사", cost: 18, description: "은닉감염↓ / 의료부담↑" },
  { id: "regional_beds", label: "병상 집중", cost: 22, description: "사망위험↓ / 확산 억제 약함" },
  { id: "regional_lockdown", label: "이동 제한", cost: 26, description: "전파↓↓ / 신뢰↓ 피로↑" },
];

export function RegionalActionPanel({ state, onAction }: { state: GameState; onAction: (id: RegionalActionId) => void }) {
  const region = state.regions.find((item) => item.id === state.selectedRegionId) ?? state.regions[0];
  const lockedByTurn = state.turn < 3;
  const disabled = lockedByTurn || state.phase !== "decision" || state.status === "won" || state.status === "lost";

  return (
    <section className="regional-action-panel">
      <div className="panel-heading">
        <div>
          <p className="eyebrow">Regional response</p>
          <h2>{region.name} 집중 대응</h2>
          {lockedByTurn && <small className="panel-note">3턴부터 지역별 현장 대응을 선택할 수 있습니다.</small>}
        </div>
      </div>
      <div className="regional-action-grid">
        {regionalActions.map((action) => (
          <button key={action.id} disabled={disabled || state.player.budget < action.cost} onClick={() => onAction(action.id)}>
            <strong>{action.label}</strong>
            <span>{action.cost}억</span>
            <small>{action.description}</small>
          </button>
        ))}
      </div>
    </section>
  );
}
