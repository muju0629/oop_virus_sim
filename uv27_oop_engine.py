#!/usr/bin/env python3
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from functools import cached_property
from typing import ClassVar, Dict, List, Optional


# ---------------------------------------------------------------------------
# Type aliases
# ---------------------------------------------------------------------------

RegionId = str
ChoiceTag = str


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def clamp(value: float, minimum: float = 0.0, maximum: float = 100.0) -> float:
    return max(minimum, min(maximum, value))


# 전파 애니메이션: 첫 번째 구간 기본 케이스 수, 구간 당 증가량
_TRANSMISSION_BASE_CASES = 4_200
_TRANSMISSION_INCREMENT  = 1_850


# ---------------------------------------------------------------------------
# Game flow state machine
# ---------------------------------------------------------------------------

class GamePhase(Enum):
    """현재 게임 흐름 상태를 나타내는 Enum.

    문자열 대신 Enum을 사용함으로써 오타로 인한 런타임 오류를 방지한다.
    to_state()에서 .value로 직렬화해 프론트엔드에 전달한다.
    """
    SETUP     = "setup"
    DECISION  = "decision"
    RESOLVING = "resolving"
    ENDED     = "ended"


# ---------------------------------------------------------------------------
# Serializable base — 직렬화 계약
# ---------------------------------------------------------------------------

class Serializable(ABC):
    """to_dict()를 구현해야 하는 객체의 공통 인터페이스.

    모든 상태 객체(Region, Metrics, Choice 등)가 이 추상 클래스를 상속하여
    StoryEngine.to_state()에서 일관된 방식으로 직렬화할 수 있도록 한다.
    """
    @abstractmethod
    def to_dict(self) -> Dict[str, object]:
        ...


# ---------------------------------------------------------------------------
# Region — 캡슐화: 지역 감염 상태를 내부에서 관리
# ---------------------------------------------------------------------------

@dataclass
class Region(Serializable):
    """한국 행정구역 단위의 감염 상태와 의료 부담을 관리하는 클래스."""

    id:                RegionId
    name:              str
    population:        int
    density:           float
    elderly_ratio:     float
    transit_hub:       bool  = False
    border:            bool  = False
    infected:          int   = 0
    recovered:         int   = 0
    dead:              int   = 0
    hospital_stress:   float = 0.0   # 0.0(여유) ~ 1.0(포화)
    supply_stress:     float = 0.0
    protest_risk:      float = 0.0
    spread_modifier:   float = 1.0
    mask_modifier:     float = 1.0
    mobility_modifier: float = 1.0
    last_new_cases:    int   = 0
    last_new_deaths:   int   = 0

    @property
    def active_cases(self) -> int:
        """현재 활성 감염자 수 (infected의 의미론적 별칭)."""
        return self.infected

    @property
    def cumulative_cases(self) -> int:
        return self.infected + self.recovered + self.dead

    def apply_outbreak(self, new_cases: int, medical_relief: float = 1.0) -> None:
        """신규 감염자를 반영하고 병원 부담(hospital_stress)을 갱신한다.

        Args:
            new_cases:      이번 페이즈에서 추가되는 신규 감염자 수.
            medical_relief: 의료 선택지를 선택했을 때 사망률을 낮추는 계수 (< 1.0).
        """
        deaths = round(new_cases * 0.006 * medical_relief)
        self.infected = min(
            self.population - self.dead,
            self.infected + new_cases - deaths,
        )
        self.dead += deaths
        self.last_new_cases  = new_cases
        self.last_new_deaths = deaths

        # hospital_stress 는 [0, 1] 범위; 인구 대비 신규 환자 비율에 비례해 증가
        stress_delta = (new_cases / self.population) * 9.0
        self.hospital_stress = clamp(self.hospital_stress + stress_delta, 0.0, 1.0)

    def calm_after_vaccine(self) -> None:
        """백신 도입 후 감염자를 회복으로 전환하고 병원 부담을 경감한다."""
        self.recovered      += self.infected
        self.infected        = 0
        self.last_new_cases  = 0
        self.last_new_deaths = 0
        self.hospital_stress = min(self.hospital_stress, 0.12)

    def to_dict(self) -> Dict[str, object]:
        return {
            "id":               self.id,
            "name":             self.name,
            "population":       self.population,
            "density":          self.density,
            "elderlyRatio":     self.elderly_ratio,
            "transitHub":       self.transit_hub,
            "border":           self.border,
            "infected":         self.infected,
            "recovered":        self.recovered,
            "dead":             self.dead,
            "hospitalStress":   self.hospital_stress,
            "supplyStress":     self.supply_stress,
            "protestRisk":      self.protest_risk,
            "spreadModifier":   self.spread_modifier,
            "maskModifier":     self.mask_modifier,
            "mobilityModifier": self.mobility_modifier,
            "lastNewCases":     self.last_new_cases,
            "lastNewDeaths":    self.last_new_deaths,
        }


# ---------------------------------------------------------------------------
# Metrics — 국가 단위 게임 지표
# ---------------------------------------------------------------------------

@dataclass
class Metrics(Serializable):
    """국가 수준의 게임 지표를 관리하는 클래스.

    apply()는 getattr/setattr 패턴으로 동적 갱신을 처리한다.
    알 수 없는 키는 조용히 무시되므로 Choice.deltas에 오타가 있어도
    크래시 없이 통과된다 — 의도적인 방어적 설계.
    """

    trust:        float = 65.0
    economy:      float = 72.0
    medical:      float = 76.0
    control:      float = 20.0
    transparency: float = 18.0
    vaccine:      float =  0.0
    collapse:     float =  6.0

    def apply(self, deltas: Dict[str, float]) -> None:
        """선택지의 delta 딕셔너리를 각 지표에 누적한다."""
        for key, delta in deltas.items():
            if not hasattr(self, key):
                continue
            # collapse 는 과민 반응 방지를 위해 35% 감쇠
            scaled = delta * 0.35 if key == "collapse" else delta
            setattr(self, key, clamp(getattr(self, key) + scaled))

    def add_vaccine_progress(self, amount: float = 6.0) -> None:
        self.vaccine = clamp(self.vaccine + amount)

    def add_background_pressure(self) -> None:
        """신뢰·경제·의료 수치가 낮을수록 붕괴 압력이 자동으로 누적된다."""
        pressure  = max(0.0, 55.0 - self.trust)    * 0.020
        pressure += max(0.0, 55.0 - self.economy)  * 0.025
        pressure += max(0.0, 55.0 - self.medical)  * 0.030
        self.collapse = clamp(self.collapse + pressure)

    def to_dict(self) -> Dict[str, float]:
        return {
            "trust":        self.trust,
            "economy":      self.economy,
            "medical":      self.medical,
            "control":      self.control,
            "transparency": self.transparency,
            "vaccine":      self.vaccine,
            "collapse":     self.collapse,
        }


# ---------------------------------------------------------------------------
# Choice — 플레이어 선택지
# ---------------------------------------------------------------------------

@dataclass
class Choice(Serializable):
    """플레이어가 선택하는 단일 선택지를 표현하는 클래스."""

    id:              str
    label:           str
    description:     str
    apparent_effect: str
    hidden_cost:     str
    tags:            List[ChoiceTag]
    result:          str
    news:            str
    deltas:          Dict[str, float]
    ending_type:     Optional[str] = None

    def affects(self, tag: ChoiceTag) -> bool:
        """이 선택지가 특정 태그 영역에 영향을 주는지 반환한다."""
        return tag in self.tags

    def to_dict(self) -> Dict[str, object]:
        data: Dict[str, object] = {
            "id":             self.id,
            "label":          self.label,
            "description":    self.description,
            "apparentEffect": self.apparent_effect,
            "hiddenCost":     self.hidden_cost,
            "tags":           self.tags,
            "result":         self.result,
            "news":           self.news,
            "deltas":         self.deltas,
        }
        if self.ending_type:
            data["endingType"] = self.ending_type
        return data


# ---------------------------------------------------------------------------
# Phase 계층 — 추상화 + 상속 + 다형성
# ---------------------------------------------------------------------------

@dataclass
class Phase(ABC):
    """페이즈의 추상 기반 클래스.

    case_pressure()를 추상 메서드로 선언해 서브클래스가 각자의
    감염 압력 계수를 강제 구현하도록 한다 (다형성).
    Phase를 직접 인스턴스화하면 TypeError가 발생한다.
    """

    id:         str
    title:      str
    subtitle:   str
    briefing:   str
    ticker:     str
    region_ids: List[RegionId]
    choices:    List[Choice]
    base_cases: int
    phase_type: ClassVar[str]   # 각 서브클래스가 클래스 변수로 정의

    @abstractmethod
    def case_pressure(self) -> int:
        """이 페이즈의 실제 신규 감염자 압력을 반환한다."""
        ...


@dataclass
class RegularPhase(Phase):
    """일반 페이즈 — base_cases를 그대로 사용한다."""
    phase_type: ClassVar[str] = "regional"

    def case_pressure(self) -> int:
        return self.base_cases


@dataclass
class EmergencyPhase(Phase):
    """긴급 이벤트 페이즈 — 감염 압력 12% 상승."""
    phase_type: ClassVar[str] = "emergency"

    def case_pressure(self) -> int:
        return round(self.base_cases * 1.12)


@dataclass
class EndingPhase(Phase):
    """최종 결말 페이즈 — 백신 도입으로 감염 압력 28% 감소."""
    phase_type: ClassVar[str] = "ending"

    def case_pressure(self) -> int:
        return round(self.base_cases * 0.72)


# ---------------------------------------------------------------------------
# Supporting records
# ---------------------------------------------------------------------------

@dataclass
class DecisionRecord(Serializable):
    """플레이어가 내린 결정의 이력을 기록한다."""
    phase_id:    str
    phase_title: str
    choice_id:   str
    label:       str
    tags:        List[ChoiceTag]
    result:      str

    def to_dict(self) -> Dict[str, object]:
        return {
            "phaseId":    self.phase_id,
            "phaseTitle": self.phase_title,
            "choiceId":   self.choice_id,
            "label":      self.label,
            "tags":       self.tags,
            "result":     self.result,
        }


@dataclass
class GameEvent(Serializable):
    """게임 내 뉴스 이벤트 로그 항목."""
    turn:        int
    title:       str
    description: str
    severity:    str = "위험"

    def to_dict(self) -> Dict[str, object]:
        return {
            "turn":        self.turn,
            "title":       self.title,
            "description": self.description,
            "severity":    self.severity,
        }


@dataclass
class StoryEnding(Serializable):
    """게임 종료 시 표시되는 결말 정보."""
    type:       str
    title:      str
    subtitle:   str
    message:    str
    final_line: str

    def to_dict(self) -> Dict[str, str]:
        return {
            "type":      self.type,
            "title":     self.title,
            "subtitle":  self.subtitle,
            "message":   self.message,
            "finalLine": self.final_line,
        }


# ---------------------------------------------------------------------------
# StoryEngine — 전체 게임 진행을 조율하는 엔진
# ---------------------------------------------------------------------------

class StoryEngine:
    """지역, 페이즈, 지표, 플레이어 선택을 조율하는 핵심 엔진."""

    # 엔딩 유형별 붕괴 지수 경감 수치
    ENDING_COLLAPSE_RELIEF: Dict[str, float] = {
        "trust":   6.0,
        "budget":  9.0,
        "medical": 13.0,
        "freedom": 24.0,
    }

    def __init__(self) -> None:
        self.phase_index = 0
        self.phase       = GamePhase.SETUP
        self.metrics     = Metrics()

        self.last_metric_deltas:      Dict[str, float]      = {}
        self.last_active_cases_delta: int                   = 0

        self.regions              = self._create_regions()
        self.selected_region_id   = "SE"
        self.changed_region_ids:  List[RegionId]            = []
        self.event_region_ids:    List[RegionId]            = []
        self.transmissions:       List[Dict[str, object]]   = []
        self.decisions:           List[DecisionRecord]      = []
        self.last_choice:         Optional[Choice]          = None
        self.last_result          = self.current_phase.briefing
        self.ending:              Optional[StoryEnding]     = None
        self.log: List[GameEvent] = [
            GameEvent(
                0,
                "뉴스 속보: 한국외대 외교관 초청 행사 집단 감염",
                "인천공항 입국 동선과 서울 행사장 접촉망 조사가 시작됐다.",
                "주의",
            )
        ]

    # ------------------------------------------------------------------
    # 프로퍼티
    # ------------------------------------------------------------------

    @cached_property
    def phases(self) -> List[Phase]:
        """페이즈 목록을 최초 접근 시 한 번만 생성해 캐싱한다."""
        return self._create_phases()

    @property
    def current_phase(self) -> Phase:
        return self.phases[self.phase_index]

    @property
    def active_cases(self) -> int:
        return sum(region.active_cases for region in self.regions.values())

    # ------------------------------------------------------------------
    # 공개 API
    # ------------------------------------------------------------------

    def start(self) -> Dict[str, object]:
        self.phase            = GamePhase.DECISION
        self.event_region_ids = self.current_phase.region_ids[:]
        return self.to_state()

    def choose(self, choice_id: str) -> Dict[str, object]:
        """플레이어 선택을 처리하고 모든 게임 효과를 적용한다."""
        if self.phase != GamePhase.DECISION:
            return self.to_state()

        phase  = self.current_phase
        choice = self._find_choice(phase, choice_id)

        before_metrics      = self.metrics.to_dict()
        before_active_cases = self.active_cases

        # ① 지표 효과 적용
        self._apply_choice_metrics(phase, choice)
        # ② 지역 감염 확산 적용
        self._apply_phase_outbreak(phase, choice)
        # ③ 활성 감염자 규모에 따른 추가 붕괴 압력
        self._apply_collapse_pressure(phase)

        # ④ 변화량 기록
        self.last_metric_deltas      = self._metric_deltas(before_metrics, self.metrics.to_dict())
        self.last_active_cases_delta = self.active_cases - before_active_cases

        # ⑤ 시각화 상태 갱신
        self.changed_region_ids = phase.region_ids[:]
        self.event_region_ids   = phase.region_ids[:]
        self.transmissions      = self._create_transmissions(phase.region_ids)

        # ⑥ 선택 결과 저장 및 상태 전환
        self.last_choice = choice
        self.last_result = choice.result
        self.phase       = GamePhase.RESOLVING
        self._record_choice(phase, choice)

        # ⑦ 엔딩 처리
        if isinstance(phase, EndingPhase) and choice.ending_type:
            self._finish(choice, before_metrics)

        return self.to_state()

    def advance(self) -> Dict[str, object]:
        if self.phase != GamePhase.RESOLVING:
            return self.to_state()

        if self.ending:
            self.phase            = GamePhase.ENDED
            self.event_region_ids = []
            self.transmissions    = []
            return self.to_state()

        self.phase_index      = min(self.phase_index + 1, len(self.phases) - 1)
        self.phase            = GamePhase.DECISION
        self.event_region_ids = self.current_phase.region_ids[:]
        self.transmissions    = []
        self.last_choice      = None
        return self.to_state()

    def select_region(self, region_id: RegionId) -> Dict[str, object]:
        if region_id in self.regions:
            self.selected_region_id = region_id
        return self.to_state()

    def to_state(self) -> Dict[str, object]:
        return {
            "phaseIndex":           self.phase_index,
            "phase":                self.phase.value,   # Enum → 문자열 직렬화
            "metrics":              self.metrics.to_dict(),
            "lastMetricDeltas":     self.last_metric_deltas,
            "lastActiveCasesDelta": self.last_active_cases_delta,
            "regions":              [r.to_dict() for r in self.regions.values()],
            "selectedRegionId":     self.selected_region_id,
            "changedRegionIds":     self.changed_region_ids,
            "eventRegionIds":       self.event_region_ids,
            "transmissions":        self.transmissions,
            "log":                  [e.to_dict() for e in self.log],
            "decisions":            [d.to_dict() for d in self.decisions],
            "lastChoice":           self.last_choice.to_dict() if self.last_choice else None,
            "lastResult":           self.last_result,
            "ending":               self.ending.to_dict() if self.ending else None,
        }

    # ------------------------------------------------------------------
    # choose() 보조 메서드 — 단일 책임 분리
    # ------------------------------------------------------------------

    def _apply_choice_metrics(self, phase: Phase, choice: Choice) -> None:
        """선택지 delta를 지표에 적용하고 백신 진행도·배경 압력을 갱신한다."""
        self.metrics.apply(choice.deltas)
        self.metrics.add_vaccine_progress()
        # 최종 페이즈 이전엔 백신 진행도를 88로 제한 (서사 조정)
        if not isinstance(phase, EndingPhase):
            self.metrics.vaccine = min(self.metrics.vaccine, 88.0)
        self.metrics.add_background_pressure()

    def _apply_collapse_pressure(self, phase: Phase) -> None:
        """활성 감염자 규모에 비례해 붕괴 지수에 추가 압력을 가한다."""
        if isinstance(phase, EndingPhase):
            pressure = min(12.0, self.active_cases / 500_000)
        else:
            pressure = min(24.0, self.active_cases / 180_000)
        self.metrics.collapse = clamp(self.metrics.collapse + pressure)

    def _record_choice(self, phase: Phase, choice: Choice) -> None:
        """결정 이력을 기록하고 뉴스 로그 맨 앞에 삽입한다 (최대 10개 유지)."""
        self.decisions.append(
            DecisionRecord(phase.id, phase.title, choice.id, choice.label, choice.tags, choice.result)
        )
        severity  = "비상" if isinstance(phase, EndingPhase) else "위험"
        new_event = GameEvent(self.phase_index + 1, f"뉴스 속보: {phase.title}", choice.news, severity)
        self.log  = [new_event, *self.log][:10]

    # ------------------------------------------------------------------
    # 내부 헬퍼
    # ------------------------------------------------------------------

    def _find_choice(self, phase: Phase, choice_id: str) -> Choice:
        for choice in phase.choices:
            if choice.id == choice_id:
                return choice
        raise ValueError(f"알 수 없는 선택지 ID: {choice_id!r}")

    def _apply_phase_outbreak(self, phase: Phase, choice: Choice) -> None:
        """페이즈 내 각 지역에 감염 압력을 분배해 적용한다."""
        for region in self.regions.values():
            region.last_new_cases  = 0
            region.last_new_deaths = 0

        pressure       = phase.case_pressure()
        control_relief = 0.78 if choice.affects("control") else 1.0
        medical_relief = 0.90 if choice.affects("medical") else 1.0
        region_count   = max(1, len(phase.region_ids))

        for index, region_id in enumerate(phase.region_ids):
            region = self.regions[region_id]
            # 목록 뒤쪽 지역일수록 8%씩 더 많이 유입 (전파 누적 효과)
            added = round(
                (pressure / region_count) * (1 + index * 0.08) * control_relief
            )
            region.apply_outbreak(added, medical_relief)

    def _finish(self, choice: Choice, before_metrics: Dict[str, float]) -> None:
        """엔딩 페이즈 선택 후 백신 도입과 결말 상태를 처리한다."""
        self.metrics.vaccine  = 100.0
        self.metrics.collapse = max(
            0.0,
            self.metrics.collapse - self.ENDING_COLLAPSE_RELIEF[choice.ending_type],
        )
        self.last_metric_deltas      = self._metric_deltas(before_metrics, self.metrics.to_dict())
        self.last_active_cases_delta = -self.active_cases

        for region in self.regions.values():
            region.calm_after_vaccine()

        self.event_region_ids = []
        self.last_result = (
            f"{choice.result} "
            "백신을 실은 항공기가 서울에 도착했고 이후 각 지자체별 병원으로 배포됐으며, "
            "빠르게 소강 상태로 전환되고 있다."
        )
        self.ending = self._create_ending(choice.ending_type)

    def _create_ending(self, ending_type: str) -> StoryEnding:
        endings: Dict[str, tuple] = {
            "trust": (
                "사람들은 정부보다 서로를 더 두려워했다",
                "폭동 · 무정부 상태: 불신 사회 엔딩",
                "강한 통제는 확산을 늦춘 중요한 요소였다.\n"
                "하지만 사람들은 이제 바이러스보다 서로를 먼저 의심하기 시작했다.\n"
                "정부의 공식적인 입장 발표보다 루머와 소문이 더 빨랐고,\n"
                "사람들은 정부에게 화살을 돌렸다.\n",
                "정부는 함락되고, 대한민국은 경험해보지 못한 초유의 무정부 상태에 돌입했다.",
            ),
            "medical": (
                "끝내 의료 시스템이 버텼지만, 이후 의료의 미래는 사라졌다",
                "인력 유출, 미래 의료 시스템 지속 불가능: 의료 붕괴 엔딩",
                "당신은 의료 시스템을 지키기 위해 모든 자원을 투입했다.\n"
                "중환자 병동은 버텼지만,\n"
                "그 대가로 수많은 일반 의료와 의료 인력이 사라졌다.\n"
                "대부분의 의료진이 해외로 떠나면서 심각한 의료 공백과 자원 부족현상이 일어났고,\n"
                "미래 의료 인력 양성을 할 수 없게 된 대한민국은 더 이상 의료 선진국으로 불리지 않았다.\n",
                "사람들을 살리는데 성공했지만, 대한민국의 의료의 미래는 지키지 못했다.",
            ),
            "budget": (
                "거리는 멈췄고, 경제도 멈췄다",
                "내수경제 붕괴: 장기 침체 엔딩",
                "도시는 조용해졌다.\n"
                "하지만 그것은 바이러스에 대한 면역이 생겨서가 아닌, 사람들이 소비를 멈췄기 때문이었다.\n"
                "자영업은 무너졌고,\n"
                "청년들은 미래보단 개개인의 생존을 중요시하기 시작했다.\n",
                "팬데믹은 끝났지만, 사람들은 다시 지갑을 열지 않았다.",
            ),
            "freedom": (
                "대한민국은 끝내 바이러스를 통제하는데 성공했지만, 극심한 통제는 결국 국민의 자유를 앗아갔다",
                "감시국가: 통제 사회 엔딩",
                "모든 이동과 접촉은 기록되었다. 사람들의 개인정보는 정부에게 들어갔다.\n"
                "물론 정부는 그것이 국민을 지키기 위한 불가피한 선택이라고 설명했다.\n"
                "그리고 실제로 효과는 있었다.\n"
                "확산은 통제됐고, 세계는 대한민국의 방역을 성공 사례로 소개했다.\n"
                "하지만 사람들은 백신 배포 이후에도 정부의 지속적인 모니터링과 통제에 점점 익숙해졌다.\n",
                "끝내 사람들은 안전을 얻었지만, 자유대한민국에서 자유라는 가치를 잃어버리고 만 것이다.",
            ),
        }
        if ending_type not in endings:
            raise ValueError(f"알 수 없는 엔딩 유형: {ending_type!r}")
        return StoryEnding(ending_type, *endings[ending_type])

    def _metric_deltas(
        self,
        before: Dict[str, float],
        after:  Dict[str, float],
    ) -> Dict[str, float]:
        return {key: after[key] - before[key] for key in after}

    def _create_transmissions(self, region_ids: List[RegionId]) -> List[Dict[str, object]]:
        """인접 지역 간 전파 애니메이션 데이터를 생성한다."""
        if len(region_ids) < 2:
            return []
        return [
            {
                "fromRegionId": region_ids[index],
                "toRegionId":   to_id,
                "cases":        _TRANSMISSION_BASE_CASES + index * _TRANSMISSION_INCREMENT,
            }
            for index, to_id in enumerate(region_ids[1:5])
        ]

    # ------------------------------------------------------------------
    # 정적 데이터 팩토리
    # ------------------------------------------------------------------

    @staticmethod
    def _create_regions() -> Dict[RegionId, Region]:
        # (id, name, population, density, elderly_ratio, transit_hub, border, infected)
        seeds = [
            ("IC", "인천",  3_000_000, 0.20, 0.15, False, True,  3200),
            ("SE", "서울",  9_400_000, 0.42, 0.16, True,  False, 5400),
            ("GG", "경기", 13_600_000, 0.28, 0.15, True,  False,    0),
            ("GW", "강원",  1_530_000, 0.06, 0.23, False, False,    0),
            ("CB", "충북",  1_600_000, 0.08, 0.20, False, False,    0),
            ("CN", "충남",  2_130_000, 0.09, 0.22, False, False,    0),
            ("SJ", "세종",    390_000, 0.12, 0.11, False, False,    0),
            ("DJ", "대전",  1_450_000, 0.16, 0.16, True,  False,    0),
            ("GB", "경북",  2_550_000, 0.10, 0.27, False, False,    0),
            ("DG", "대구",  2_360_000, 0.18, 0.20, True,  False,    0),
            ("JB", "전북",  1_760_000, 0.08, 0.25, False, False,    0),
            ("JN", "전남",  1_800_000, 0.07, 0.26, False, False,    0),
            ("GJ", "광주",  1_430_000, 0.18, 0.16, True,  False,    0),
            ("GN", "경남",  3_260_000, 0.13, 0.20, False, False,    0),
            ("US", "울산",  1_100_000, 0.17, 0.15, False, True,     0),
            ("BS", "부산",  3_300_000, 0.24, 0.21, False, True,     0),
            ("JJ", "제주",    680_000, 0.09, 0.17, False, True,     0),
        ]
        return {item[0]: Region(*item) for item in seeds}

    @staticmethod
    def _create_phases() -> List[Phase]:
        return [
            RegularPhase("airport-seoul", "인천/서울: 첫 감염 보고", "입국 동선과 외교관 초청 행사에 대해 역학조사를 하기로 발표한다.", "한국외대 외교관 초청 행사에 참석한 외교관들의 현재 소재파악이 불분명하다.", "뉴스 속보 · 정부는 인천공항 입국 동선과 서울 행사장 접촉망 역학조사 바로 착수 할 것", ["IC", "SE"], [
                Choice("manifest-match", "입국자 전수 명단 확보", "입국자 명단과 행사 참석자 명단을 대조한다.", "초기 감염 고리를 추적한다.", "개인정보 활용 논란이 시작된다.", ["control", "transparency"], "입국 명단과 행사 참석자 명단이 연결됐다. 추적 속도는 빨라졌지만 감시 논란도 동시에 시작됐다.", "뉴스 속보 · 입국자 명단과 행사 참석자 명단 대조 작업 진행 중", {"control": 8, "transparency": 4, "trust": -3, "vaccine": 10, "collapse": 6}),
                Choice("venue-close", "서울 행사장 즉시 폐쇄", "동대문구 강연장, 리셉션 장소, 주변 동선을 봉쇄한다.", "서울 내 접촉 확산을 늦춘다.", "외교적 항의와 과잉 대응 비판이 발생한다.", ["control"], "행사장은 폐쇄됐고 서울 접촉망은 좁혀졌다. 그러나 외교 행사 봉쇄를 두고 각종 언론 비판이 커졌다.", "뉴스 속보 · 서울 외교 행사장 폐쇄, 참석자 격리 안내", {"control": 10, "trust": -5, "economy": -2, "vaccine": 10, "collapse": 5}),
                Choice("campus-screen", "대학가 임시 검사소 설치", "한국외대 인근과 주요 대학가에 임시 검사소를 설치한다.", "숨은 감염자를 빠르게 발견한다.", "검사 인력과 예산이 소모된다.", ["medical", "transparency"], "대학가 검사소에서 무증상 감염자가 확인됐다. 강북 의료 인력의 피로도는 첫날부터 누적됐다.", "뉴스 속보 · 대학가 임시 검사소 대기열 증가", {"medical": -4, "transparency": 6, "trust": 2, "vaccine": 10, "collapse": 7}),
                Choice("route-watch", "공항·서울 이동 경로 감시 강화", "공항철도, 지하철, 주요 환승역의 방역 감시를 강화한다.", "이동 전파를 늦춘다.", "시민 불편과 감시 논란이 증가한다.", ["control"], "이동 경로 감시는 전파 속도를 늦췄지만, 시민들은 출근길 검문을 감염보다 먼저 체감했다.", "뉴스 속보 · 공항철도와 주요 환승역 방역 감시 강화", {"control": 9, "trust": -4, "economy": -2, "vaccine": 10, "collapse": 6}),
            ], 52_000),
            EmergencyPhase("event-silent-carrier", "긴급 이벤트: 무증상 전파자 확인", "행사 참석자 일부가 증상 없이 여러 지역을 이동한 사실이 뒤늦게 확인됐다.", "동선 추적팀은 참석자 일부가 증상 없이 수도권을 이동한 기록을 확인했다.", "뉴스 속보 · 외교관 행사 참석자 중 무증상 이동자 확인", ["IC", "SE", "GG"], [
                Choice("public-trace", "참석자 전원 공개 동선 추적", "확진 위험 동선을 공개하고 접촉자를 빠르게 찾는다.", "추적 속도가 빨라진다.", "사생활 침해와 낙인 논란이 커진다.", ["control", "transparency"], "공개 동선 추적은 접촉자를 빠르게 찾아냈지만, 이후 모든 브리핑마다 사생활 침해 질문이 따라붙었다.", "뉴스 속보 · 공개 동선 추적 확대, 사생활 침해 논란 동시 확산", {"control": 10, "transparency": 6, "trust": -7, "vaccine": 11, "collapse": 8}),
                Choice("private-notice", "비공개 개별 통보 유지", "접촉자에게 개별 통보하고 공개 범위를 제한한다.", "사회적 반발을 줄인다.", "추적 속도가 늦어지고 은닉 감염이 남는다.", ["trust"], "비공개 통보는 충돌을 줄였지만, 며칠 뒤 수도권 익명 접촉자 규모가 더 크게 집계됐다.", "뉴스 속보 · 비공개 통보 유지 속 수도권 익명 접촉자 증가", {"trust": 5, "control": -3, "vaccine": 11, "collapse": 11}),
            ], 130_000),
            RegularPhase("daejeon-sejong", "대전/세종: 행정망 감염", "중앙부처 회의와 산하기관 이동이 내륙 출장망을 흔들기 시작한다.", "행정기관 회의 참석자 사이에서 의심 사례가 확인됐다.", "뉴스 속보 · 세종청사와 대전 산하기관 의심 사례, 대구·경북 출장 동선 조사", ["DJ", "SJ", "CN", "CB"], [
                Choice("ministry-stop", "중앙부처 순환 근무 중단", "세종과 대전 사이의 순환 근무를 중지한다.", "행정망 전파를 줄인다.", "정부 업무 처리 속도가 느려진다.", ["control"], "순환 근무는 멈췄고 행정망 감염은 늦어졌다. 대신 각 부처의 의사결정 속도도 함께 느려졌다.", "뉴스 속보 · 세종-대전 순환 근무 중단, 행정 처리 지연 우려", {"control": 8, "economy": -3, "trust": -2, "vaccine": 10, "collapse": 8}),
                Choice("civil-test", "공무원 전수 검사", "중앙부처와 산하기관 직원을 우선 검사한다.", "행정기관 내 감염자를 빠르게 찾는다.", "검사 우선순위 형평성 논란이 발생한다.", ["medical", "control"], "전수 검사는 빠르게 감염자를 찾아냈지만, 시민들은 왜 공무원이 먼저 검사를 받느냐고 물었다.", "뉴스 속보 · 중앙부처 전수 검사 시작, 우선순위 논란", {"medical": -5, "control": 7, "trust": -4, "vaccine": 10, "collapse": 9}),
                Choice("remote-admin", "비상 행정 원격 체계 전환", "회의와 보고 체계를 원격으로 전환한다.", "접촉을 줄인다.", "행정 효율이 저하된다.", ["economy", "control"], "원격 행정 체계가 가동됐지만, 현장의 지시는 문서로 늦게 도착했다.", "뉴스 속보 · 중앙 행정 원격 체계 전환", {"economy": -4, "control": 5, "trust": 1, "vaccine": 10, "collapse": 9}),
                Choice("daejeon-beds", "대전 의료권 병상 선점", "대전·충청권 병상을 미리 확보한다.", "중증 환자 대응력을 높인다.", "일반 환자 진료가 지연된다.", ["medical"], "병상은 확보됐지만 일반 환자 예약이 밀렸다. 감염병 밖의 환자들이 첫 피해자가 됐다.", "뉴스 속보 · 대전·충청 병상 선점, 일반 진료 지연", {"medical": 5, "trust": -3, "vaccine": 10, "collapse": 7}),
            ], 300_000),
            RegularPhase("busan-jeju", "부산/제주: 항만과 관광 동선", "항공편, 항만 물류, 주말 관광이 동시에 흔들린다.", "부산항 작업자와 제주 입도객 중 의심 사례가 확인됐다.", "뉴스 속보 · 부산항 작업자와 제주 입도객 의심 사례 확인", ["BS", "JJ", "GN", "US"], [
                Choice("port-quarantine", "부산항 물류 검역 강화", "항만 노동자와 물류 이동 경로를 집중 관리한다.", "항만 전파를 줄인다.", "물류 지연과 경제 손실이 발생한다.", ["control", "economy"], "항만 검역은 강화됐지만 컨테이너 대기 시간이 늘었다. 병원 물자 배송도 늦어지기 시작했다.", "뉴스 속보 · 부산항 검역 강화, 물류 지연 발생", {"control": 8, "economy": -7, "vaccine": 10, "collapse": 9}),
                Choice("jeju-entry-test", "제주 입도객 검사 의무화", "제주행 항공·선박 이용객의 검사를 강화한다.", "섬 지역 유입을 줄인다.", "관광업 반발이 커진다.", ["control", "medical"], "제주 유입은 줄었지만 공항 대기열과 관광업 반발이 동시에 커졌다.", "뉴스 속보 · 제주 입도객 검사 의무화, 관광업계 반발", {"control": 8, "medical": -3, "economy": -5, "vaccine": 10, "collapse": 8}),
                Choice("tourism-advisory", "부산·제주 관광 제한 권고", "단기 여행과 단체 관광을 제한한다.", "이동량이 감소한다.", "소상공인 피해가 늘어난다.", ["economy", "control"], "관광 제한 권고는 이동량을 줄였지만, 숙박업과 식당가의 취소 전화가 방역 안내보다 먼저 울렸다.", "뉴스 속보 · 부산·제주 관광 제한 권고 후 예약 취소 급증", {"economy": -9, "control": 6, "trust": -2, "vaccine": 10, "collapse": 9}),
                Choice("mobile-medical", "지역 병원 응급 대응팀 파견", "부산과 제주 의료기관에 긴급 인력을 보낸다.", "지역 의료 붕괴를 늦춘다.", "다른 지역 의료 공백이 발생한다.", ["medical"], "응급 대응팀은 현장에 도착했지만, 떠나온 지역의 응급실 대기 시간이 길어졌다.", "뉴스 속보 · 부산·제주 응급 대응팀 파견", {"medical": 4, "trust": 1, "vaccine": 10, "collapse": 8}),
            ], 650_000),
            EmergencyPhase("event-logistics", "긴급 이벤트: 물류센터·항만 노동자 집단 감염", "배송망과 병원 물자 공급이 동시에 위험해진다.", "물류센터와 항만 노동자 사이에서 집단 감염이 발생했다.", "뉴스 속보 · 수도권 물류센터와 부산항 작업자 집단 감염", ["GG", "IC", "BS", "CN"], [
                Choice("logistics-shutdown", "물류센터 72시간 셧다운", "고위험 물류센터 운영을 72시간 중단한다.", "감염 확산을 줄인다.", "전국 배송망과 병원 물자 공급이 흔들린다.", ["control", "economy"], "집단 감염 고리는 끊겼지만, 약품과 생필품 배송 지연이 전국 뉴스의 첫머리를 차지했다.", "뉴스 속보 · 물류센터 72시간 셧다운, 생필품 배송 지연", {"control": 12, "economy": -12, "vaccine": 11, "collapse": 12}),
                Choice("essential-logistics", "필수 물류 유지·야간 전수 검사", "배송망은 유지하고 야간에 작업자를 전수 검사한다.", "공급망을 유지한다.", "감염 차단 효과는 제한적이다.", ["economy", "medical"], "필수 물류는 유지됐지만 야간 검사 인력은 빠르게 소진됐다. 확진자는 다음 교대조에서도 발견됐다.", "뉴스 속보 · 필수 물류 유지 속 야간 전수 검사 확대", {"economy": 4, "medical": -7, "vaccine": 11, "collapse": 14}),
            ], 1_100_000),
            RegularPhase("industry-belt", "울산/경남 → 경북/대구·호남/강원: 산업벨트 확산", "교대 근무, 출장 동선, 내륙 산업권과 권역 병상 문제가 하나로 묶인다.", "산업단지 교대 근무와 지역 간 출장 동선이 겹치며 압박이 번지고 있다.", "뉴스 속보 · 울산·경남 산업벨트에서 경북·대구와 호남·강원 의료권으로 부담 확산", ["US", "GN", "GB", "DG", "GJ", "JN", "JB", "GW"], [
                Choice("shift-separation", "산업단지 교대조 분리", "울산·경남·경북·대구 작업조 간 접촉을 줄인다.", "공장 내 집단 감염을 늦춘다.", "생산량이 감소한다.", ["control", "economy"], "교대조 분리는 감염 고리를 늦췄지만, 납품 지연은 지역 경제를 압박했다.", "뉴스 속보 · 남동권·내륙 산업단지 교대조 분리, 생산량 감소", {"control": 8, "economy": -8, "vaccine": 12, "collapse": 12}),
                Choice("factory-shutdown", "울산·경남·경북 공장 부분 셧다운", "고위험 사업장과 대구 협력업체 일부를 일시 중단한다.", "산업벨트 전파를 차단한다.", "경제 충격이 확대된다.", ["control", "economy"], "공장은 멈췄고 전파는 늦어졌다. 하지만 경북·대구 협력 부품망이 끊기며 전국 생산 일정이 흔들렸다.", "뉴스 속보 · 울산·경남·경북 고위험 공장 부분 셧다운", {"control": 12, "economy": -13, "trust": -3, "vaccine": 12, "collapse": 13}),
                Choice("shared-beds", "대구·경북·호남·강원 병상 공동 배정", "상대적으로 여유 있는 권역 병상을 공동 운영한다.", "의료 대응력을 보완한다.", "지역 간 환자 이송 갈등이 생긴다.", ["medical", "trust"], "공동 병상 배정은 사망을 줄였지만, 대구·경북과 호남·강원은 왜 우리 병상이 먼저 쓰이느냐고 물었다.", "뉴스 속보 · 대구·경북·호남·강원 병상 공동 배정, 지역 갈등 조짐", {"medical": 8, "trust": -4, "vaccine": 12, "collapse": 10}),
                Choice("priority-logistics", "전국 산업 물류 우선순위 조정", "의료·생필품 물류를 우선 배정한다.", "필수 공급망을 유지한다.", "일반 산업 피해가 증가한다.", ["economy", "medical"], "의료 물자는 도착했지만 일반 산업 납품은 밀렸다. 무엇이 필수인지 정하는 권한이 논란이 됐다.", "뉴스 속보 · 의료·생필품 물류 우선 배정", {"economy": -6, "medical": 4, "control": 3, "vaccine": 12, "collapse": 11}),
            ], 1_750_000),
            EndingPhase("final-cabinet", "전국 비상대책회의: 최종 결재안", "백신 긴급 승인까지 72시간. 어떤 선택도 피해를 없애지는 못한다.", "백신 긴급 승인까지 72시간이 남았다.", "뉴스 속보 · 백신 긴급 승인 임박, 국회와 지방정부 최종 결재안 요구", ["SE", "GG", "IC", "GW", "CB", "CN", "SJ", "DJ", "GB", "DG", "JB", "JN", "GJ", "GN", "BS", "US", "JJ"], [
                Choice("emergency-control", "국가 비상통제권 발동", "전국 이동 제한, 고위험 시설 폐쇄, 지역 간 이동 허가제를 시행한다.", "확산을 강제로 늦추고 시간을 번다.", "시민 불복과 지방정부 반발이 폭발한다.", ["control"], "국가는 질서를 명령했다. 그러나 명령을 수행할 사회적 신뢰는 이미 닳아 있었다.", "뉴스 속보 · 국가 비상통제권 발동, 일부 지역 반발", {"control": 20, "trust": -15, "vaccine": 8, "collapse": 12}, "trust"),
                Choice("relief-spending", "전 국민 생계보전 특별지출", "소상공인, 비정규직, 격리 가구에 대규모 긴급 지원금을 지급한다.", "시민 불만과 생계 충격을 완화한다.", "돈은 풀리지만 소비 심리는 돌아오지 않을 수 있다.", ["economy"], "지원금은 지급됐다. 하지만 사람들은 소비보다 불확실한 내일을 대비했다.", "뉴스 속보 · 전 국민 생계보전 특별지출 발표", {"economy": -18, "trust": 5, "vaccine": 8, "collapse": 11}, "budget"),
                Choice("medical-mobilization", "의료 체계 총동원령", "군의관, 공보의, 민간병원, 지방 의료원을 하나의 지휘 체계로 묶는다.", "사망자와 병상 부담을 줄인다.", "의료진 과로와 일반 진료 마비가 심화된다.", ["medical"], "모든 의료 자원이 한 방향으로 밀려갔다. 그러나 사람은 장비처럼 재배치되지 않았다.", "뉴스 속보 · 전국 의료 체계 총동원령 승인", {"medical": -18, "trust": 2, "vaccine": 8, "collapse": 11}, "medical"),
                Choice("surveillance-state", "방역패스·동선감시 체계 상시화", "백신 우선순위, 이동 기록, 접촉 정보를 하나의 상시 방역망으로 묶는다.", "확산을 정밀하게 통제한다.", "위기가 끝난 뒤에도 감시 체계가 남을 수 있다.", ["transparency", "control"], "기록과 감시는 하나의 체계로 통합됐다. 국가는 바이러스를 통제했지만, 시민의 일상도 함께 기록하기 시작했다.", "뉴스 속보 · 방역패스와 동선감시 체계 상시화 발표", {"transparency": 12, "control": 10, "trust": -4, "vaccine": 8, "collapse": 8}, "freedom"),
            ], 2_400_000),
        ]
