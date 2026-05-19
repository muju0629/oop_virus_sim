# UV-27 바이러스 상황 패널

Python 객체지향 시뮬레이션 엔진과 React + TypeScript + Vite 시각화 화면으로 구성된 팬데믹 대응 게임입니다.

## 객체지향 구현

핵심 OOP 구현은 `uv27_oop_sim.py`에 있습니다.

- `Region`: 서울, 경기, 대구, 경북 같은 지역 객체
- `Metrics`: 정부 신뢰, 의료 여력, 백신 도착률, 국가 붕괴도 같은 국가 지표 객체
- `Choice`: 플레이어 선택지 객체
- `Phase`: 일반 페이즈 부모 클래스
- `EmergencyPhase`, `EndingPhase`: `Phase`를 상속해 다른 감염 압력을 적용하는 자식 클래스
- `StoryEngine`: 전체 게임 진행, 선택 처리, 감염 확산, 엔딩 처리를 담당하는 엔진 객체

객체지향 요소:

- 캡슐화: 지역별 감염자 수와 병상 부담은 `Region` 내부에서 관리합니다.
- 상속: `EmergencyPhase`, `EndingPhase`는 `Phase`를 상속합니다.
- 다형성: 각 페이즈는 `case_pressure()`를 다르게 구현해 같은 엔진 로직에서도 다른 확산 강도를 만듭니다.
- 역할 분리: Python 엔진은 게임 규칙, React 앱은 화면 표시를 담당합니다.

## 구현 범위

- Python OOP 기반 7페이즈 시뮬레이션 엔진
- React 기반 UV-27 상황 패널
- SVG 기반 한국 지도
- 주변국 지도 실루엣
- 2x2 선택지
- 페이즈별 뉴스 속보
- 감염 밀도 색상 스펙트럼
- 백신 도착 비행 경로
- 선택 결과와 다음 페이즈 연결 브리핑

## Python OOP 실행

```bash
python3 uv27_oop_sim.py
```

이 명령은 Python 클래스 기반 시뮬레이션을 터미널에서 자동 진행합니다.

## Web 실행

```bash
npm install
npm run dev
```

## 빌드

```bash
npm run build
```
