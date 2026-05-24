# UV-27 바이러스 상황 패널

Python 객체지향 스토리 엔진과 React + TypeScript + Vite 시각화 화면으로 구성된 팬데믹 대응 게임입니다.

플레이어의 선택, 감염 확산, 국가 지표 변화, 엔딩 판정은 Python OOP 엔진이 처리하고 React는 Python API가 반환한 상태를 화면에 표시합니다.

## 객체지향 구현

핵심 OOP 구현은 `uv27_oop_engine.py`에 있습니다.

- `Region`: 서울, 경기, 대구, 경북 같은 지역 객체
- `Metrics`: 정부 신뢰, 의료 여력, 백신 도착률, 국가 붕괴도 같은 국가 지표 객체
- `Choice`: 플레이어 선택지 객체
- `Phase`: 일반 페이즈 부모 클래스
- `EmergencyPhase`, `EndingPhase`: `Phase`를 상속해 다른 감염 압력을 적용하는 자식 클래스
- `StoryEngine`: 전체 게임 진행, 선택 처리, 감염 확산, 엔딩 처리를 담당하는 엔진 객체
- `api_server.py`: React 화면과 Python 엔진을 연결하는 HTTP API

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

## Python OOP API 실행

백엔드는 Python 표준 라이브러리만 사용합니다. Python 3가 설치되어 있으면 별도 패키지 설치 없이 실행할 수 있습니다.

```bash
npm run backend
```

이 명령은 `http://127.0.0.1:8000`에서 Python OOP 게임 엔진 API를 실행합니다.

## Web 실행

프론트엔드는 React + TypeScript + Vite 기반입니다. 백엔드 터미널은 켜 둔 상태에서, 별도 터미널을 열어 실행합니다.

```bash
npm install
npm run dev
```

Vite가 출력하는 로컬 주소(기본값 `http://localhost:5173`)로 접속합니다.
React 화면은 플레이어 선택을 Python API로 보내고, Python `StoryEngine`이 계산한 결과를 받아 화면을 갱신합니다.

## 전체 실행 순서

1. 저장소를 클론합니다.
2. `npm install`로 프론트엔드 의존성을 설치합니다.
3. 첫 번째 터미널에서 `npm run backend`로 Python API를 실행합니다.
4. 두 번째 터미널에서 `npm run dev`로 Vite 개발 서버를 실행합니다.
5. 브라우저에서 Vite 로컬 주소를 엽니다.

## 빌드

```bash
npm run build
```

## 테스트

Python 엔진의 지역 상태 변화, 지표 계산, 페이즈 상속/다형성, 선택 처리 흐름은 `unittest`로 검증합니다.

```bash
python3 -m unittest discover -s tests
```

## 문서

발표용 UML 다이어그램 JPG 파일은 `docs/` 폴더에 있습니다.
