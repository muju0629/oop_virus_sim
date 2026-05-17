import { useEffect, useMemo, useState } from "react";
import { ActionPanel } from "./components/ActionPanel";
import { EventLog } from "./components/EventLog";
import { MapView } from "./components/MapView";
import { Metric } from "./components/Metric";
import { OutcomePanel } from "./components/OutcomePanel";
import { RegionPanel } from "./components/RegionPanel";
import { RegionalActionPanel } from "./components/RegionalActionPanel";
import { difficulties } from "./data/difficulties";
import { advanceTurn, applyRegionalAction, chooseEmergencyOption, collapseRisk, createInitialState, finishResolving, getTotals, startGame } from "./engine/simulation";
import type { ActionId, DifficultyId, RegionId, RegionalActionId } from "./types/game";
import "./App.css";

const format = new Intl.NumberFormat("ko-KR");

function SetupScreen({ selected, onSelect, onStart }: { selected: DifficultyId; onSelect: (id: DifficultyId) => void; onStart: () => void }) {
  return (
    <section className="setup-panel">
      <div>
        <p className="eyebrow">Scenario setup</p>
        <h2>한국외대 외교관 초청 행사 집단 감염</h2>
        <p className="setup-story">
          인천공항을 통해 입국한 외교단 일부가 한국외대 외교관 초청 행사 및 강연에 참석한 뒤 고열과 폐렴 증상을 보입니다.
          질병관리청은 서울 접촉망을 추적하지만, 이미 인천공항 입국 동선과 캠퍼스 리셉션 동선이 겹쳤습니다.
          10턴 안에 백신 도착까지 국가 기능을 유지해야 합니다.
        </p>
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

function EmergencyPanel({ state, onChoose }: { state: ReturnType<typeof createInitialState>; onChoose: (id: string) => void }) {
  if (!state.pendingEvent) return null;
  return (
    <section className="emergency-panel">
      <div>
        <p className="eyebrow">긴급 이벤트</p>
        <h2>{state.pendingEvent.title}</h2>
        <p>{state.pendingEvent.description}</p>
      </div>
      <div className="emergency-options">
        {state.pendingEvent.options.map((option) => (
          <button key={option.id} disabled={state.player.budget < option.cost} onClick={() => onChoose(option.id)}>
            <strong>{option.label}</strong>
            <span>{option.cost}억 · {option.preview}</span>
            <small>{option.description}</small>
          </button>
        ))}
      </div>
    </section>
  );
}

function getEndingReport(state: ReturnType<typeof createInitialState>, totals: ReturnType<typeof getTotals>, risk: number) {
  const worstRegion = [...state.regions].sort((a, b) => b.dead + b.infected - (a.dead + a.infected))[0];
  const used = new Set(state.usedActionIds);
  const heavyControl = used.has("distance") || used.has("quarantine") || used.has("screening");
  const medicalFocus = used.has("medical") || used.has("hospital");
  const publicFocus = used.has("briefing") || used.has("supply") || used.has("mask");
  const trust = state.player.publicTrust;
  const supply = state.player.supplyStability;

  const headline =
    state.status === "won"
      ? trust < 42
        ? "백신은 도착했지만, 신뢰는 돌아오지 않았다"
        : totals.dead > 50000
          ? "방어는 성공했고, 희생은 기록으로 남았다"
          : "유행은 꺾였지만 국가는 이전으로 돌아가지 못했다"
      : risk > 82
        ? "전국 유행은 통제를 벗어났고, 책임은 한 사람에게 모였다"
        : "백신은 늦었고, 결정의 대가는 사회에 남았다";

  const grade =
    state.status === "won"
      ? totals.dead > 80000
        ? "참혹한 안정"
        : trust < 38
          ? "정치적 생존, 사회적 균열"
          : "불완전한 방어"
      : state.player.medicalCapacity < 20
        ? "의료 체계 붕괴"
        : "통제된 붕괴";

  const policyLine = heavyControl
    ? "강한 통제는 감염 고리를 늦췄지만, 시민들은 동선 추적과 제한 조치를 재난 이후에도 기억했다."
    : publicFocus
      ? "정부는 설득과 공급 안정에 무게를 뒀지만, 현장의 전파 속도는 설명보다 빨랐다."
      : medicalFocus
        ? "의료 자원을 전선에 밀어 넣은 결정은 사망을 줄였지만, 확산 자체를 멈추지는 못했다."
        : "결정은 신중했지만, 바이러스는 빈 시간을 확산의 기회로 바꾸었다.";

  const economyLine =
    supply < 35
      ? "대면 서비스업과 지역 물류는 급격히 위축됐고, 비대면 유통과 원격 진료 산업만 비정상적으로 성장했다."
      : supply < 58
        ? "경제는 멈추지 않았지만, 자영업 폐업과 지역 공급망 재편은 유행 이후의 정치 의제가 됐다."
        : "공급망은 버텼지만, 항공·관광·행사 산업은 장기간 축소되고 방역 비용은 새 고정비가 됐다.";

  const trustLine =
    trust < 35
      ? "정부 신뢰는 급락했다. 사람들은 방역 성과보다 통제와 정보 공개 논란을 먼저 떠올렸다."
      : trust < 60
        ? "정부 신뢰는 갈라졌다. 누군가는 빠른 결정을 지지했고, 누군가는 같은 결정을 생계의 파괴로 기억했다."
        : "정부 신뢰는 일정 부분 유지됐지만, 국가 권한이 어디까지 허용되는가에 대한 논쟁은 수년간 이어졌다.";

  const medicalLine =
    state.player.medicalCapacity < 35
      ? "의료진은 마지막까지 버텼지만, 번아웃과 현장 이탈은 유행이 끝난 뒤에도 회복되지 않았다."
      : "의료 체계는 무너지지 않았지만, 수도권 중심 병상 배분과 지방 감염병 병원 부족이 드러났다.";

  return { worstRegion, headline, grade, policyLine, economyLine, trustLine, medicalLine };
}

function EndingReport({ state, totals, risk, onReset }: { state: ReturnType<typeof createInitialState>; totals: ReturnType<typeof getTotals>; risk: number; onReset: () => void }) {
  const report = getEndingReport(state, totals, risk);
  return (
    <section className={`ending-report ${state.status}`}>
      <div className="ending-head">
        <div>
          <p className="eyebrow">After-action inquiry</p>
          <h2>{report.headline}</h2>
          <strong>{report.grade}</strong>
        </div>
        <button onClick={onReset}>새 시뮬레이션</button>
      </div>
      <div className="ending-stats">
        <p><span>누적 감염</span><strong>{format.format(totals.cases)}명</strong></p>
        <p><span>사망</span><strong>{format.format(totals.dead)}명</strong></p>
        <p><span>백신 개발</span><strong>{Math.round(state.player.vaccineProgress)}%</strong></p>
        <p><span>정부 신뢰</span><strong>{Math.round(state.player.publicTrust)}</strong></p>
        <p><span>경제 충격</span><strong>{Math.round(100 - state.player.supplyStability)}</strong></p>
        <p><span>최대 피해 지역</span><strong>{report.worstRegion.name}</strong></p>
      </div>
      <div className="ending-body">
        <article>
          <h3>사후 조사 보고서</h3>
          <p>당신의 결정은 확산의 속도를 바꿨지만 희생을 없애지는 못했다. {report.policyLine}</p>
        </article>
        <article>
          <h3>책임</h3>
          <p>국회 청문회는 총괄 책임자인 당신을 증인석에 세웠다. 통계는 일부 결정을 설명했지만, 유족과 피해 업종 앞에서 숫자는 방어 논리가 되지 못했다.</p>
        </article>
        <article>
          <h3>이후의 대한민국</h3>
          <p>{report.economyLine} {report.trustLine} {report.medicalLine}</p>
        </article>
      </div>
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
    }, 5800);
    return () => window.clearTimeout(timeout);
  }, [state.phase, state.turn]);

  const handleStart = () => setState(startGame(selectedDifficulty));

  const handleAction = (action: ActionId) => {
    setState((current) => advanceTurn(current, action));
  };

  const handleEmergencyChoice = (optionId: string) => {
    setState((current) => chooseEmergencyOption(current, optionId));
  };

  const handleRegionalAction = (actionId: RegionalActionId) => {
    setState((current) => applyRegionalAction(current, actionId));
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
        : state.phase === "eventChoice"
          ? "긴급 대응 선택"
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
          {(state.status === "won" || state.status === "lost") && <EndingReport state={state} totals={totals} risk={risk} onReset={reset} />}

          <section className={`phase-banner ${state.phase}`}>
            <strong>{phaseText}</strong>
            <span>{state.phase === "resolving" ? state.resolvingSummary : state.phase === "eventChoice" ? "지도 위 ! 이벤트를 확인하고 긴급 대응을 선택하세요." : "지도를 클릭해 지역 데이터를 조회하고 이번 턴 대응을 선택하세요."}</span>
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
              <OutcomePanel state={state} />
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
            <RegionalActionPanel state={state} onAction={handleRegionalAction} />
            <EventLog state={state} />
          </div>
          <EmergencyPanel state={state} onChoose={handleEmergencyChoice} />
        </>
      )}
    </main>
  );
}
