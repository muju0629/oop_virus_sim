import type { DecisionRecord, GameEvent } from "../types/game";

export function EventLog({ state, decisions = [] }: { state: { log: GameEvent[] }; decisions?: DecisionRecord[] }) {
  const recentDecisions = decisions.slice(-4).reverse();

  return (
    <section className="event-log">
      <div className="panel-heading">
        <div>
          <p className="eyebrow">상황실 기록</p>
          <h2>상황 기록</h2>
        </div>
      </div>
      <div className="log-list">
        {recentDecisions.map((decision, index) => (
          <article key={`${decision.phaseId}-${decision.choiceId}`} className="log-item decision">
            <span>결정 {decisions.length - index}</span>
            <strong>{decision.label}</strong>
            <p>{decision.result}</p>
          </article>
        ))}
        {state.log.map((event, index) => (
          <article key={`${event.turn}-${event.title}-${index}`} className={`log-item ${event.severity}`}>
            <span>턴 {event.turn}</span>
            <strong>{event.title}</strong>
            <p>{event.description}</p>
          </article>
        ))}
      </div>
    </section>
  );
}
