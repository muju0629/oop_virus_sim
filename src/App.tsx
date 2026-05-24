import { useEffect, useMemo, useState } from "react";
import { EventLog } from "./components/EventLog";
import { MapView } from "./components/MapView";
import { storyPhases } from "./data/phases";
import { createInitialStoryState } from "./engine/storyEngine";
import type { ChoiceTag, RegionId, StoryChoice, StoryMetrics, StoryState } from "./types/game";
import "./App.css";

const format = new Intl.NumberFormat("ko-KR");
const API_BASE = "http://127.0.0.1:8000";

async function postStory(path: string, body: Record<string, string> = {}) {
  try {
    const response = await fetch(`${API_BASE}${path}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    if (!response.ok) {
      throw new Error(`Python story API failed: ${response.status}`);
    }
    return response.json() as Promise<StoryState>;
  } catch {
    throw new Error(`Python 백엔드에 연결할 수 없습니다. 먼저 'npm run backend'를 실행하세요. (${API_BASE})`);
  }
}

const tagLabels: Record<ChoiceTag, string> = {
  trust: "신뢰",
  economy: "경제",
  medical: "의료",
  control: "통제",
  transparency: "파악",
};

const metricCards: Array<{ key: keyof StoryMetrics; label: string; tone: "good" | "warn" | "bad" | "default" }> = [
  { key: "vaccine", label: "백신 도착", tone: "good" },
  { key: "collapse", label: "국가 붕괴도", tone: "bad" },
  { key: "trust", label: "정부 신뢰", tone: "good" },
  { key: "economy", label: "경제 체력", tone: "warn" },
  { key: "medical", label: "의료 여력", tone: "good" },
  { key: "transparency", label: "현장 파악력", tone: "warn" },
];

const phaseOrdinals = ["첫 번째", "두 번째", "세 번째", "네 번째", "다섯 번째", "여섯 번째", "마지막"];

function formatDelta(delta = 0, suffix = "%") {
  if (!delta) return "-";
  const value = suffix === "명" ? format.format(Math.round(Math.abs(delta))) : String(Math.round(Math.abs(delta)));
  return `${delta > 0 ? "+" : "-"}${value}${suffix}`;
}

function phaseTypeLabel(type: string) {
  if (type === "emergency") return "긴급";
  if (type === "ending") return "최종";
  if (type === "national") return "전국";
  return "지역";
}

function SetupScreen({ error, loading, onStart }: { error: string | null; loading: boolean; onStart: () => void }) {
  return (
    <section className="setup-panel story-setup">
      <div className="setup-copy">
        <p className="eyebrow">Crisis briefing</p>
        <h2>중앙질병관리본부 상황실 입장전...</h2>
        <p className="setup-story">
          인천공항을 통해 입국한 외교단 일부가 한국외대 외교관 초청 행사 및 강연에 참석한 뒤 학생들이 원인미상의 고열과 폐렴 증상을 보입니다.
          감염병 전문가들은 신종 바이러스 가능성을 제기하고, 정부는 긴급히 대응상황실을 가동하기로 결정합니다.
          플레이어는 대한민국 대통령으로써 지금부터 대응상황실에 입장합니다.
        </p>
        {error ? <p className="api-error">{error}</p> : null}
        <button className="start-button" disabled={loading} onClick={onStart}>{loading ? "연결 중" : "입장"}</button>
      </div>
    </section>
  );
}

function getBridgeBriefing(state: StoryState) {
  if (state.phase !== "decision" || state.decisions.length === 0) return null;
  const previous = state.decisions[state.decisions.length - 1];
  const phase = storyPhases[state.phaseIndex];
  const affectedRegions = phase.regions
    .map((id) => state.regions.find((region) => region.id === id)?.name)
    .filter(Boolean)
    .slice(0, 4)
    .join(", ");
  return `지난 선택은 '${previous.label}'였다. 그 사이 ${affectedRegions || "주요 권역"}의 감염 밀도가 올라가면서 상황은 다음 단계로 악화됐다.`;
}

function getCurrentBriefing(briefing: string, hasBridge: boolean) {
  if (!hasBridge) return briefing;
  const [firstSentence] = briefing.split(". ");
  return firstSentence.endsWith(".") ? firstSentence : `${firstSentence}.`;
}

function PhaseBriefing({ state }: { state: StoryState }) {
  const phase = storyPhases[state.phaseIndex];
  const bridge = getBridgeBriefing(state);
  const currentBriefing = getCurrentBriefing(phase.briefing, Boolean(bridge));
  return (
    <section className="briefing-panel">
      <div className="panel-heading">
        <div>
          <p className="eyebrow">Field briefing</p>
          <h2>{phase.title}</h2>
        </div>
        <span className={`phase-type ${phase.type}`}>{phaseTypeLabel(phase.type)}</span>
      </div>
      <strong>{phase.subtitle}</strong>
      <p className={bridge ? "bridge-briefing" : ""}>{bridge ? `${bridge} ${currentBriefing}` : currentBriefing}</p>
    </section>
  );
}

function ChoiceCard({ choice, disabled, onChoose }: { choice: StoryChoice; disabled: boolean; onChoose: (id: string) => void }) {
  return (
    <button className="choice-card" disabled={disabled} onClick={() => onChoose(choice.id)}>
      <strong>{choice.label}</strong>
      <span>{choice.description}</span>
      <div className="choice-effect">
        <p><b>효과</b>{choice.apparentEffect}</p>
      </div>
      <div className="choice-tags">
        {choice.tags.map((tag) => <small key={tag}>{tagLabels[tag]}</small>)}
      </div>
    </button>
  );
}

function ChoicePanel({ state, onChoose }: { state: StoryState; onChoose: (id: string) => void }) {
  const phase = storyPhases[state.phaseIndex];
  const disabled = state.phase !== "decision";
  return (
    <section className={`action-panel choice-panel ${disabled ? "locked" : ""}`}>
      <div className="panel-heading">
        <div>
          <p className="eyebrow">
            {state.phase === "resolving" ? "결과 관찰" : phase.type === "ending" ? "최종 분기" : phase.type === "emergency" ? "긴급 결정" : "지역 결정"}
          </p>
          <h2 style={{ color: "#9c1d1d" }}>어떤 대응을 선택하시겠습니까?</h2>
        </div>
      </div>
      <div className={`choice-grid count-${phase.choices.length}`}>
        {phase.choices.map((choice) => (
          <ChoiceCard key={choice.id} choice={choice} disabled={disabled} onChoose={onChoose} />
        ))}
      </div>
    </section>
  );
}

function PhaseStatusBar({ state }: { state: StoryState }) {
  const phase = storyPhases[state.phaseIndex];
  const label = `${phaseOrdinals[state.phaseIndex] ?? `${state.phaseIndex + 1}번째`} 페이즈`;
  const stateLabel = state.phase === "resolving" ? "변화 관찰 중" : phase.type === "ending" ? "최종 결정 대기" : "결정 대기";
  return (
    <section className={`phase-status-bar ${state.phase} ${phase.type}`}>
      <div className="phase-status-main">
        <span>{label}</span>
        <h2>{phase.title}</h2>
        <p>{state.phase === "resolving" ? state.lastResult : phase.ticker}</p>
      </div>
      <strong>{stateLabel}</strong>
    </section>
  );
}

function StatusMetric({ label, value, delta, tone, suffix = "%", invertDeltaColor = false }: { label: string; value: string; delta?: number; tone: string; suffix?: string; invertDeltaColor?: boolean }) {
  const safeDelta = delta ?? 0;
  const hasDelta = safeDelta !== 0;
  const deltaClass = safeDelta > 0
    ? invertDeltaColor ? "down" : "up"
    : invertDeltaColor ? "up" : "down";
  return (
    <article className={`status-metric ${tone}`}>
      <span>{label}</span>
      <div>
        <strong>{value}</strong>
        <small className={hasDelta ? deltaClass : ""}>{formatDelta(safeDelta, suffix)}</small>
      </div>
    </article>
  );
}

function EndingReport({ state, onReset }: { state: StoryState; onReset: () => void }) {
  if (!state.ending) return null;
  const ending = state.ending as typeof state.ending & { grade?: string; summary?: string };
  const evaluation = ending.evaluation ?? ending.grade ?? "";
  const message = ending.message ?? ending.summary ?? "";
  const totalCases = state.regions.reduce((sum, region) => sum + region.infected + region.recovered + region.dead, 0);
  const totalDeaths = state.regions.reduce((sum, region) => sum + region.dead, 0);
  const collapse = Math.round(state.metrics.collapse);

  return (
    <section className="ending-report story-ending-report">
      <div className="ending-head">
        <div>
          <p className="eyebrow">결론</p>
          <h2>{state.ending.title}</h2>
          <span className="ending-subtitle">{state.ending.subtitle}</span>
          <strong>{evaluation}</strong>
          <p className="ending-final-line">{state.ending.finalLine}</p>
        </div>
        <button onClick={onReset}>처음부터</button>
      </div>
      <div className="ending-summary-row">
        <p>
          <span>최종 피해 집계</span>
          <strong>누적 감염 {format.format(totalCases)}명 · 사망 {format.format(totalDeaths)}명 · 국가 붕괴도 {collapse}%</strong>
        </p>
      </div>
      <div className="ending-body">
        <article className="ending-message">
          <h3>최종 보고</h3>
          <p>{message}</p>
        </article>
        <article className="ending-decision-history">
          <h3>선택 기록</h3>
          <div className="ending-decision-list">
            {state.decisions.map((decision, index) => (
              <div key={`${decision.phaseId}-${decision.choiceId}`} className={`ending-decision-item ${decision.phaseTitle.includes("긴급 이벤트") ? "emergency" : ""}`}>
                <span>{index + 1}. {decision.phaseTitle}</span>
                <strong>{decision.label}</strong>
                <p>{decision.result}</p>
              </div>
            ))}
          </div>
        </article>
      </div>
    </section>
  );
}

export default function App() {
  const [state, setState] = useState(() => createInitialStoryState());
  const [apiError, setApiError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const currentPhase = storyPhases[state.phaseIndex];

  useEffect(() => {
    if (state.phase !== "resolving") return;
    let cancelled = false;
    const timeout = window.setTimeout(() => {
      postStory("/api/story/advance")
        .then((nextState) => {
          setApiError(null);
          if (!cancelled) setState(nextState);
        })
        .catch((error) => {
          setApiError(error instanceof Error ? error.message : "Python 백엔드 연결에 실패했습니다.");
          console.error(error);
        });
    }, 7200);
    return () => {
      cancelled = true;
      window.clearTimeout(timeout);
    };
  }, [state.phase, state.phaseIndex]);

  const totalActive = useMemo(() => state.regions.reduce((sum, region) => sum + region.infected, 0), [state.regions]);

  const handleSelectRegion = (id: RegionId) => {
    setState((current) => ({ ...current, selectedRegionId: id }));
    postStory("/api/story/select-region", { regionId: id })
      .then((nextState) => {
        setApiError(null);
        setState(nextState);
      })
      .catch((error) => {
        setApiError(error instanceof Error ? error.message : "Python 백엔드 연결에 실패했습니다.");
        console.error(error);
      });
  };

  const handleChoice = (choiceId: string) => {
    postStory("/api/story/choose", { choiceId })
      .then((nextState) => {
        setApiError(null);
        setState(nextState);
      })
      .catch((error) => {
        setApiError(error instanceof Error ? error.message : "Python 백엔드 연결에 실패했습니다.");
        console.error(error);
      });
  };

  const reset = () => {
    setApiError(null);
    setState(createInitialStoryState());
  };

  const start = () => {
    setLoading(true);
    setApiError(null);
    postStory("/api/story/start")
      .then(setState)
      .catch((error) => {
        setApiError(error instanceof Error ? error.message : "Python 백엔드 연결에 실패했습니다.");
        console.error(error);
      })
      .finally(() => {
        setLoading(false);
      });
  };

  return (
    <main className={`app-shell story-shell ${state.phase === "resolving" ? "is-resolving" : ""}`}>
      <header className="topbar">
        <div>
          <p className="eyebrow">Central situation room</p>
          <h1>UV-27 바이러스 상황 패널</h1>
        </div>
      </header>

      {state.phase === "setup" ? (
        <SetupScreen error={apiError} loading={loading} onStart={start} />
      ) : state.phase === "ended" ? (
        <EndingReport state={state} onReset={reset} />
      ) : (
        <>
          <PhaseStatusBar state={state} />
          <EventLog state={state} decisions={state.decisions} />

          <section className="status-strip story-dashboard">
            <StatusMetric label="감염 추정" value={`${format.format(totalActive)}명`} delta={state.lastActiveCasesDelta} tone="infected" suffix="명" invertDeltaColor />
            {metricCards.map((metric) => {
              const value = Math.round(state.metrics[metric.key]);
              return <StatusMetric key={metric.key} label={metric.label} value={`${value}%`} delta={state.lastMetricDeltas[metric.key]} tone={metric.tone} invertDeltaColor={metric.key === "collapse"} />;
            })}
          </section>

          <div className="main-grid story-grid">
            <MapView state={state} phaseTicker={currentPhase.ticker} phaseType={currentPhase.type} vaccineProgress={state.metrics.vaccine} onSelect={handleSelectRegion} />
            <aside className="side-column story-side">
              <PhaseBriefing state={state} />
              <ChoicePanel state={state} onChoose={handleChoice} />
            </aside>
          </div>
        </>
      )}
    </main>
  );
}
