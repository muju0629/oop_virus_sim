#!/usr/bin/env python3
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Optional


RegionId = str


def clamp(value: float, minimum: float = 0, maximum: float = 100) -> float:
    return max(minimum, min(maximum, value))


@dataclass
class Region:
    """One Korean administrative region in the simulation."""

    code: RegionId
    name: str
    population: int
    infected: int = 0
    recovered: int = 0
    deaths: int = 0
    hospital_stress: float = 0.0
    last_new_cases: int = 0

    @property
    def active_cases(self) -> int:
        return self.infected

    @property
    def cumulative_cases(self) -> int:
        return self.infected + self.recovered + self.deaths

    def apply_outbreak(self, new_cases: int, medical_modifier: float = 1.0) -> None:
        deaths = round(new_cases * 0.006 * medical_modifier)
        self.infected = min(self.population - self.deaths, self.infected + new_cases - deaths)
        self.deaths += deaths
        self.last_new_cases = new_cases
        self.hospital_stress = clamp(self.hospital_stress + (new_cases / self.population) * 9, 0, 1)

    def calm_after_vaccine(self) -> None:
        self.recovered += self.infected
        self.infected = 0
        self.last_new_cases = 0
        self.hospital_stress = min(self.hospital_stress, 0.12)


@dataclass
class Metrics:
    """National-level game metrics."""

    trust: float = 65
    economy: float = 72
    medical: float = 76
    field_awareness: float = 18
    control: float = 20
    vaccine: float = 0
    collapse: float = 6

    def apply(self, deltas: Dict[str, float]) -> None:
        for key, delta in deltas.items():
            if not hasattr(self, key):
                continue
            current = getattr(self, key)
            setattr(self, key, clamp(current + delta))

    def add_background_pressure(self) -> None:
        pressure = max(0, 55 - self.trust) * 0.02
        pressure += max(0, 55 - self.economy) * 0.025
        pressure += max(0, 55 - self.medical) * 0.03
        self.collapse = clamp(self.collapse + pressure)


@dataclass
class Choice:
    """A player decision inside a phase."""

    label: str
    description: str
    tags: List[str]
    deltas: Dict[str, float]
    result: str
    ending_type: Optional[str] = None

    def affects(self, tag: str) -> bool:
        return tag in self.tags


@dataclass
class Phase:

    title: str
    briefing: str
    region_ids: List[RegionId]
    choices: List[Choice]
    base_cases: int
    fixed_deltas: Dict[str, float] = field(default_factory=dict)
    fixed_result: str = "상황은 다음 단계로 진행됐다."

    @property
    def label(self) -> str:
        return "지역"

    def case_pressure(self) -> int:
        return self.base_cases


class EmergencyPhase(Phase):
    @property
    def label(self) -> str:
        return "긴급"

    def case_pressure(self) -> int:
        return round(self.base_cases * 1.12)


class EndingPhase(Phase):
    @property
    def label(self) -> str:
        return "최종"

    def case_pressure(self) -> int:
        return round(self.base_cases * 0.72)


@dataclass
class DecisionRecord:
    phase_title: str
    choice_label: str
    result: str


class StoryEngine:
    """Coordinates regions, phases, metrics, and player choices."""

    def __init__(self) -> None:
        self.regions: Dict[RegionId, Region] = self._create_regions()
        self.metrics = Metrics()
        self.phases = self._create_phases()
        self.phase_index = 0
        self.decisions: List[DecisionRecord] = []
        self.finished = False

    @property
    def current_phase(self) -> Phase:
        return self.phases[self.phase_index]

    @property
    def active_cases(self) -> int:
        return sum(region.active_cases for region in self.regions.values())

    @property
    def cumulative_cases(self) -> int:
        return sum(region.cumulative_cases for region in self.regions.values())

    def choose(self, choice_index: int) -> DecisionRecord:
        if self.finished:
            raise RuntimeError("The simulation has already ended.")

        phase = self.current_phase
        choice = phase.choices[choice_index]
        self.metrics.apply(phase.fixed_deltas)
        self.metrics.vaccine = min(88, self.metrics.vaccine + 6) if not isinstance(phase, EndingPhase) else 100
        self.metrics.add_background_pressure()
        self._apply_phase_outbreak(phase)

        active_pressure = min(12, self.active_cases / 500_000) if isinstance(phase, EndingPhase) else min(24, self.active_cases / 180_000)
        self.metrics.collapse = clamp(self.metrics.collapse + active_pressure)

        record = DecisionRecord(phase.title, choice.label, phase.fixed_result)
        self.decisions.append(record)

        if isinstance(phase, EndingPhase):
            self._finish(choice)
        else:
            self.phase_index += 1

        return record

    def _apply_phase_outbreak(self, phase: Phase) -> None:
        pressure = phase.case_pressure()
        for index, region_id in enumerate(phase.region_ids):
            region = self.regions[region_id]
            added = round((pressure / len(phase.region_ids)) * (1 + index * 0.08))
            region.apply_outbreak(added)

    def _finish(self, choice: Choice) -> None:
        self.metrics.collapse = clamp(self.metrics.collapse - 16)
        for region in self.regions.values():
            region.calm_after_vaccine()
        self.finished = True

    def summary(self) -> str:
        worst = max(self.regions.values(), key=lambda region: region.cumulative_cases)
        return (
            f"감염 추정 {self.active_cases:,}명 | 누적 {self.cumulative_cases:,}명 | "
            f"백신 {self.metrics.vaccine:.0f}% | 붕괴도 {self.metrics.collapse:.0f}% | "
            f"최대 피해 지역 {worst.name}"
        )

    @staticmethod
    def _create_regions() -> Dict[RegionId, Region]:
        populations = {
            "SE": ("서울", 9_400_000),
            "GG": ("경기", 13_600_000),
            "IC": ("인천", 3_000_000),
            "GW": ("강원", 1_530_000),
            "CB": ("충북", 1_600_000),
            "CN": ("충남", 2_120_000),
            "SJ": ("세종", 390_000),
            "DJ": ("대전", 1_450_000),
            "GB": ("경북", 2_600_000),
            "DG": ("대구", 2_360_000),
            "JB": ("전북", 1_760_000),
            "JN": ("전남", 1_810_000),
            "GJ": ("광주", 1_430_000),
            "GN": ("경남", 3_250_000),
            "BS": ("부산", 3_300_000),
            "US": ("울산", 1_100_000),
            "JJ": ("제주", 680_000),
        }
        regions = {code: Region(code, name, population) for code, (name, population) in populations.items()}
        regions["SE"].infected = 6_400
        regions["IC"].infected = 2_200
        return regions

    @staticmethod
    def _create_phases() -> List[Phase]:
        return [
            Phase(
                "인천공항/서울: 첫 감염 보고",
                "입국 동선과 외교관 초청 행사가 하나의 접촉망으로 묶이기 시작했다.",
                ["IC", "SE"],
                [
                    Choice("입국자 전수 명단 확보", "입국자와 행사 참석자 명단을 대조한다.", ["control", "field_awareness"], {"control": 8, "field_awareness": 4, "trust": -3, "collapse": 6}, "추적 속도는 빨라졌지만 감시 논란도 시작됐다."),
                    Choice("서울 행사장 즉시 폐쇄", "행사장과 주변 동선을 봉쇄한다.", ["control"], {"control": 10, "trust": -5, "economy": -2, "collapse": 5}, "접촉망은 좁혀졌지만 과잉 대응 비판이 커졌다."),
                ],
                52_000,
                {"control": 8, "field_awareness": 4, "trust": -3, "collapse": 6},
                "초기 대응은 시작됐지만 인천과 서울 접촉망은 이미 다음 단계로 번졌다.",
            ),
            EmergencyPhase(
                "긴급 이벤트: 무증상 전파자 확인",
                "증상 없는 참석자가 수도권을 이동한 기록이 뒤늦게 확인됐다.",
                ["IC", "SE", "GG"],
                [
                    Choice("참석자 전원 공개 동선 추적", "위험 동선을 공개한다.", ["control", "field_awareness"], {"control": 10, "field_awareness": 6, "trust": -7, "collapse": 8}, "접촉자는 빨리 찾았지만 사생활 침해 논란이 붙었다."),
                    Choice("비공개 개별 통보 유지", "접촉자에게만 개별 통보한다.", ["trust"], {"trust": 5, "control": -3, "collapse": 11}, "충돌은 줄었지만 익명 접촉자 규모가 커졌다."),
                ],
                130_000,
                {"control": 5, "field_awareness": 4, "trust": -2, "collapse": 10},
                "수도권 무증상 이동 기록이 확인되며 접촉망 규모가 더 커졌다.",
            ),
            Phase(
                "대전/세종: 행정망 감염",
                "세종청사와 산하기관 회의가 내륙 출장망을 흔든다.",
                ["DJ", "SJ", "CN", "CB"],
                [
                    Choice("중앙부처 순환 근무 중단", "세종과 대전 사이 순환 근무를 멈춘다.", ["control"], {"control": 8, "economy": -3, "trust": -2, "collapse": 8}, "행정망 감염은 늦어졌지만 의사결정도 느려졌다."),
                    Choice("대전 의료권 병상 선점", "대전·충청권 병상을 미리 확보한다.", ["medical"], {"medical": 5, "trust": -3, "collapse": 7}, "병상은 확보됐지만 일반 진료가 밀렸다."),
                ],
                300_000,
                {"control": 5, "medical": 2, "economy": -3, "collapse": 8},
                "행정 기능은 유지됐지만 대전·세종·충청권 감염망은 끊기지 않았다.",
            ),
            Phase(
                "부산/제주: 항만과 관광 동선",
                "항만 물류와 관광 동선이 동시에 흔들린다.",
                ["BS", "JJ", "GN", "US"],
                [
                    Choice("부산항 물류 검역 강화", "항만 노동자와 물류 경로를 관리한다.", ["control", "economy"], {"control": 8, "economy": -7, "collapse": 9}, "항만 전파는 줄었지만 물류가 지연됐다."),
                    Choice("지역 병원 응급 대응팀 파견", "부산과 제주에 긴급 인력을 보낸다.", ["medical"], {"medical": 4, "trust": 1, "collapse": 8}, "현장은 버텼지만 다른 지역 응급실이 비었다."),
                ],
                650_000,
                {"control": 5, "medical": 1, "economy": -6, "collapse": 9},
                "항만과 관광 동선이 겹치며 남부권 의료 부담이 커졌다.",
            ),
            EmergencyPhase(
                "긴급 이벤트: 물류센터·항만 노동자 집단 감염",
                "배송망과 병원 물자 공급이 동시에 위험해진다.",
                ["GG", "IC", "BS", "CN"],
                [
                    Choice("물류센터 72시간 셧다운", "고위험 물류센터를 멈춘다.", ["control", "economy"], {"control": 12, "economy": -12, "collapse": 12}, "감염 고리는 끊겼지만 약품 배송이 늦어졌다."),
                    Choice("필수 물류 유지·야간 전수 검사", "배송망을 유지하고 야간 검사한다.", ["economy", "medical"], {"economy": 4, "medical": -7, "collapse": 14}, "공급망은 유지됐지만 검사 인력이 소진됐다."),
                ],
                1_100_000,
                {"economy": -4, "medical": -5, "control": 4, "collapse": 13},
                "물류망은 버텼지만 배송 인력과 항만 노동자 감염이 전국 공급망을 압박했다.",
            ),
            Phase(
                "울산/경남 -> 경북/대구·호남/강원: 산업벨트 확산",
                "교대 근무와 출장 동선이 내륙 산업권과 권역 병상으로 번진다.",
                ["US", "GN", "GB", "DG", "GJ", "JN", "JB", "GW"],
                [
                    Choice("산업단지 교대조 분리", "울산·경남·경북·대구 작업조 접촉을 줄인다.", ["control", "economy"], {"control": 8, "economy": -8, "collapse": 12}, "전파는 늦었지만 납품 지연이 커졌다."),
                    Choice("대구·경북·호남·강원 병상 공동 배정", "권역 병상을 공동 운영한다.", ["medical", "trust"], {"medical": 8, "trust": -4, "collapse": 10}, "사망은 줄었지만 지역 간 갈등이 생겼다."),
                ],
                1_750_000,
                {"medical": 5, "economy": -7, "trust": -3, "collapse": 11},
                "산업벨트 감염은 경북·대구와 호남·강원 의료권까지 확산됐다.",
            ),
            EndingPhase(
                "전국 비상대책회의: 최종 결재안",
                "백신 긴급 승인까지 72시간. 마지막 결재가 재난의 이름을 결정한다.",
                ["SE", "GG", "IC", "GW", "CB", "CN", "SJ", "DJ", "GB", "DG", "JB", "JN", "GJ", "GN", "BS", "US", "JJ"],
                [
                    Choice("국가 비상통제권 발동", "전국 이동 제한을 시행한다.", ["control"], {"control": 20, "trust": -15, "collapse": 12}, "질서는 내려졌지만 신뢰는 닳아 있었다.", "trustCollapse"),
                    Choice("백신 우선 공개와 피해 기록 보존", "백신 계획과 정책 기록을 공개한다.", ["field_awareness"], {"field_awareness": 20, "trust": 7, "collapse": 8}, "국가는 살아남았지만 책임도 문서로 남았다.", "scarredStability"),
                ],
                2_400_000,
                {"field_awareness": 10, "trust": 2, "collapse": 10},
                "최종 결재 이후 백신 공급이 시작되며 감염 지도는 소강 상태로 전환됐다.",
            ),
        ]


def run_demo(choices: Optional[Iterable[int]] = None) -> StoryEngine:
    engine = StoryEngine()
    scripted_choices = list(choices) if choices is not None else [0, 1, 1, 1, 1, 1, 1]

    print("UV-27 Python OOP Simulation")
    print("=" * 32)
    for choice_index in scripted_choices:
        phase = engine.current_phase
        print(f"\n[{phase.label}] {phase.title}")
        print(phase.briefing)
        for index, choice in enumerate(phase.choices):
            print(f"  {index}. {choice.label} - {choice.description}")
        record = engine.choose(choice_index)
        print(f"선택: {record.choice_label}")
        print(f"결과: {record.result}")
        print(engine.summary())
        if engine.finished:
            break

    return engine


if __name__ == "__main__":
    run_demo()
