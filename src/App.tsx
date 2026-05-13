import { useEffect, useMemo, useState } from "react";
import { ActionPanel } from "./components/ActionPanel";
import { EventLog } from "./components/EventLog";
import { MapView } from "./components/MapView";
import { Metric } from "./components/Metric";
import { RegionPanel } from "./components/RegionPanel";
import { difficulties } from "./data/difficulties";
import { advanceTurn, collapseRisk, createInitialState, finishResolving, getTotals, startGame } from "./engine/simulation";
import type { ActionId, DifficultyId, RegionId } from "./types/game";
import "./App.css";

const format = new Intl.NumberFormat("ko-KR");

function SetupScreen({ selected, onSelect, onStart }: { selected: DifficultyId; onSelect: (id: DifficultyId) => void; onStart: () => void }) {
  return (
    <section className="setup-panel">
      <div>
        <p className="eyebrow">Scenario setup</p>
        <h2>난이도 선택</h2>
      </div>
      <div className="difficulty-grid">
        {difficulties.map((difficulty) => (
          <button
            key={difficulty.id}
            className={`difficulty-card ${selected === difficulty.id ? "selected" : ""}`}
            onClick={() => onSelect(difficulty.id)}
          >
            <strong>{difficulty.label}</strong>
            <span>{difficulty.description}</span>
          </button>
        ))}
      </div>
      <button className="start-button" onClick={onStart}>시뮬레이션 시작</button>
    </section>
  );
}

export default function App() {
  const [selectedDifficulty, setSelectedDifficulty] = useState<DifficultyId>("normal");
  const [state, setState] = useState(() => createInitialState("normal"));
  const totals = useMemo(() => getTotals(state), [state]);
  const risk = useMemo(() => collapseRisk(state), [state]);
  const difficulty = difficulties.find((item) => item.id === state.difficultyId) ?? difficulties[1];

  useEffect(() => {
    if (state.phase !== "resolving") return;
    const timeout = window.setTimeout(() => {
      setState((current) => finishResolving(current));
    }, 1900);
    return () => window.clearTimeout(timeout);
  }, [state.phase, state.turn]);

  const handleStart = () => setState(startGame(selectedDifficulty));

  const handleAction = (action: ActionId) => {
    setState((current) => advanceTurn(current, action));
  };

  const handleSelectRegion = (id: RegionId) => {
    setState((current) => ({ ...current, selectedRegionId: id }));
  };

  const reset = () => {
    setSelectedDifficulty("normal");
    setState(createInitialState("normal"));
  };

  const phaseText =
    state.phase === "setup"
      ? "대기 중"
      : state.phase === "resolving"
        ? "확산 변화 계산 중"
        : state.phase === "ended"
          ? "종료"
          : "정지 화면";

  return (
    <main className="app-shell">
      <header className="topbar">
        <div>
          <p className="eyebrow">Engine based SVG outbreak sim</p>
          <h1>대한민국 팬데믹 시뮬레이터</h1>
        </div>
        <div className="turn-block">
          <span>{state.year}.{String(state.month).padStart(2, "0")} / {difficulty.label}</span>
          <strong>턴 {state.turn}/{state.maxTurns}</strong>
        </div>
      </header>

      {state.phase === "setup" ? (
        <SetupScreen selected={selectedDifficulty} onSelect={setSelectedDifficulty} onStart={handleStart} />
      ) : (
        <>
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

          <section className={`phase-banner ${state.phase}`}>
            <strong>{phaseText}</strong>
            <span>{state.phase === "resolving" ? state.resolvingSummary : "지도를 클릭해 지역 데이터를 조회하고 이번 턴 대응을 선택하세요."}</span>
          </section>

          <section className="dashboard">
            <Metric label="백신 개발" value={`${Math.round(state.player.vaccineProgress)}%`} tone="good" progress={state.player.vaccineProgress} />
            <Metric label="국가 붕괴도" value={`${risk}%`} tone={risk > 70 ? "bad" : risk > 42 ? "warn" : "default"} progress={risk} />
            <Metric label="현재 감염자" value={`${format.format(totals.infected)}명`} tone="bad" />
            <Metric label="신규 감염" value={`${format.format(state.lastNewCases)}명`} tone="warn" />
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
                  <p><span>신규 사망</span><strong>{format.format(state.lastNewDeaths)}명</strong></p>
                  <p><span>이동 전파</span><strong>{state.transmissions.length}건</strong></p>
                  <p><span>변이 기록</span><strong>{state.virus.variantHistory.length}</strong></p>
                </div>
              </section>
            </aside>
            <ActionPanel state={state} onAction={handleAction} />
            <EventLog state={state} />
          </div>
        </>
      )}
    </main>
  );
}
