import type { GameState } from "../types/game";

export function EventLog({ state }: { state: GameState }) {
  return (
    <section className="event-log">
      <div className="panel-heading">
        <div>
          <p className="eyebrow">Situation room</p>
          <h2>상황 로그</h2>
        </div>
      </div>
      <div className="log-list">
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
