import { useMemo, useState } from "react";
import { ActionPanel } from "./components/ActionPanel";
import { EventLog } from "./components/EventLog";
import { MapView } from "./components/MapView";
import { Metric } from "./components/Metric";
import { RegionPanel } from "./components/RegionPanel";
import { advanceTurn, collapseRisk, createInitialState, getTotals } from "./engine/simulation";
import type { ActionId, RegionId } from "./types/game";
import "./App.css";

const format = new Intl.NumberFormat("ko-KR");

export default function App() {
  const [state, setState] = useState(createInitialState);
  const totals = useMemo(() => getTotals(state), [state]);
  const risk = useMemo(() => collapseRisk(state), [state]);

  const handleAction = (action: ActionId) => {
    setState((current) => advanceTurn(current, action));
  };

  const handleSelectRegion = (id: RegionId) => {
    setState((current) => ({ ...current, selectedRegionId: id }));
  };

  const reset = () => setState(createInitialState());

  return (
    <main className="app-shell">
      <header className="topbar">
        <div>
          <p className="eyebrow">2030 Korea response command</p>
          <h1>대한민국 팬데믹 시뮬레이터</h1>
        </div>
        <div className="turn-block">
          <span>{state.year}.{String(state.month).padStart(2, "0")}</span>
          <strong>턴 {state.turn}/{state.maxTurns}</strong>
        </div>
      </header>

      {(state.status === "won" || state.status === "lost") && (
        <section className={`result-banner ${state.status}`}>
          <div>
            <p className="eyebrow">{state.status === "won" ? "Outcome secured" : "Command failed"}</p>
            <h2>{state.resultTitle}</h2>
            <p>{state.resultBody}</p>
          </div>
          <button onClick={reset}>새 시뮬레이션</button>
        </section>
      )}

      <section className="dashboard">
        <Metric label="백신 개발" value={`${Math.round(state.player.vaccineProgress)}%`} tone="good" progress={state.player.vaccineProgress} />
        <Metric label="국가 붕괴도" value={`${risk}%`} tone={risk > 70 ? "bad" : risk > 42 ? "warn" : "default"} progress={risk} />
        <Metric label="현재 감염자" value={`${format.format(totals.infected)}명`} tone="bad" />
        <Metric label="누적 감염률" value={`${(totals.caseRatio * 100).toFixed(2)}%`} tone="warn" progress={totals.caseRatio * 100} />
        <Metric label="신뢰도" value={`${Math.round(state.player.publicTrust)}`} tone={state.player.publicTrust < 35 ? "bad" : "good"} progress={state.player.publicTrust} />
        <Metric label="의료 대응력" value={`${Math.round(state.player.medicalCapacity)}`} tone={state.player.medicalCapacity < 30 ? "bad" : "good"} progress={state.player.medicalCapacity} />
      </section>

      <div className="main-grid">
        <MapView state={state} onSelect={handleSelectRegion} />
        <aside className="side-column">
          <RegionPanel state={state} />
          <section className="virus-panel">
            <div className="panel-heading">
              <div>
                <p className="eyebrow">Pathogen</p>
                <h2>{state.virus.name}</h2>
              </div>
              <span className="risk-pill">R0 {state.virus.r0.toFixed(1)}</span>
            </div>
            <div className="virus-grid">
              <p><span>감염력</span><strong>{state.virus.infectivity.toFixed(3)}</strong></p>
              <p><span>치명률</span><strong>{(state.virus.lethality * 100).toFixed(2)}%</strong></p>
              <p><span>검사 회피</span><strong>{(state.virus.detectionEscape * 100).toFixed(1)}%</strong></p>
              <p><span>신규 감염</span><strong>{format.format(state.lastNewCases)}명</strong></p>
              <p><span>신규 사망</span><strong>{format.format(state.lastNewDeaths)}명</strong></p>
              <p><span>변이 기록</span><strong>{state.virus.variantHistory.length}</strong></p>
            </div>
          </section>
        </aside>
        <ActionPanel state={state} onAction={handleAction} />
        <EventLog state={state} />
      </div>
    </main>
  );
}
