#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
대한민국 팬데믹 시뮬레이터 v2.0
바이러스 주식회사 - 터미널 에디션
"""

import random
import time
import sys
import os
import math

# ── ANSI 컬러 ────────────────────────────────────────────────
class C:
    RESET  = "\033[0m"
    BOLD   = "\033[1m"
    DIM    = "\033[2m"
    RED    = "\033[91m"
    LRED   = "\033[31m"
    YELLOW = "\033[93m"
    GREEN  = "\033[92m"
    CYAN   = "\033[96m"
    SKY    = "\033[38;5;45m"
    BLUE   = "\033[94m"
    PURPLE = "\033[95m"
    WHITE  = "\033[97m"
    GRAY   = "\033[90m"
    BG_RED = "\033[41m"
    BG_YELLOW = "\033[43m"

def clr(text, *codes):
    return "".join(codes) + str(text) + C.RESET

def clear():
    os.system('cls' if os.name == 'nt' else 'clear')

def slow_print(text, delay=0.018):
    for ch in text:
        print(ch, end='', flush=True)
        time.sleep(delay)
    print()

def bar(val, maxval=100, width=20, fill='█', empty='░',
        color_high=C.GREEN, color_mid=C.YELLOW, color_low=C.RED):
    ratio = max(0, min(1, val / maxval))
    filled = int(ratio * width)
    col = color_high if ratio > 0.5 else (color_mid if ratio > 0.25 else color_low)
    return col + fill * filled + C.GRAY + empty * (width - filled) + C.RESET

def danger_bar(val, maxval=100, width=20):
    """높을수록 위험 (감염자용)"""
    ratio = max(0, min(1, val / maxval))
    filled = int(ratio * width)
    col = C.RED if ratio > 0.6 else (C.YELLOW if ratio > 0.3 else C.GREEN)
    return col + '█' * filled + C.GRAY + '░' * (width - filled) + C.RESET


# ══════════════════════════════════════════════════════════════
# 대한민국 ASCII 지도 — 좌표 그리드 방식
# 각 셀 = 화면 2글자. 그리드 21행 × 14열
# 게임 지역: SE 서울  GG 경기  IC 인천  BS 부산
#            DG 대구  GB 경북  JB 전북  CN 충남
# 지도전용:  GW 강원  CB 충북  SJ 세종  DJ 대전
#            JN 전남  GJ 광주  GN 경남  US 울산  JJ 제주
# ══════════════════════════════════════════════════════════════

MAP_GAME_REGIONS = {
    "GW", "GG", "SE", "IC", "CB", "CN", "SJ", "DJ",
    "GB", "DG", "JB", "JN", "GJ", "GN", "BS", "US", "JJ",
}
MAP_REGION_KR = {
    "GW":"강원","GG":"경기","SE":"서울","IC":"인천",
    "CB":"충북","CN":"충남","SJ":"세종","DJ":"대전",
    "GB":"경북","DG":"대구","JB":"전북","JN":"전남",
    "GJ":"광주","GN":"경남","BS":"부산","US":"울산",
    "JJ":"제주",
}

# (행, 열) → 지역ID 딕셔너리
MAP_ROWS = 31
MAP_COLS = 22

MAP_GRID: dict = {}

def _fill(rid, cells):
    for r, c in cells:
        MAP_GRID[(r, c)] = rid


# ── 대한민국 실루엣 기반 좌표 배치 ─────────────────────────
# 북동부 산악권은 넓게, 수도권은 서쪽에 압축하고,
# 동해안은 남쪽으로 길게 떨어지며 남해안은 좌우로 퍼지게 배치한다.

_fill("GW", [
    (1,10),(1,11),(1,12),(1,13),(1,14),
    (2,9),(2,10),(2,11),(2,12),(2,13),(2,14),(2,15),
    (3,9),(3,10),(3,11),(3,12),(3,13),(3,14),(3,15),(3,16),
    (4,8),(4,9),(4,10),(4,11),(4,12),(4,13),(4,14),(4,15),(4,16),
    (5,8),(5,9),(5,10),(5,11),(5,12),(5,13),(5,14),(5,15),(5,16),
    (6,9),(6,10),(6,11),(6,12),(6,13),(6,14),(6,15),(6,16),
    (7,10),(7,11),(7,12),(7,13),(7,14),(7,15),(7,16),
])

_fill("IC", [
    (4,3),(4,4),
    (5,2),(5,3),(5,4),
    (6,3),(6,4),
])

_fill("GG", [
    (3,5),(3,6),(3,7),(3,8),
    (4,5),(4,6),(4,7),
    (5,5),(5,6),(5,7),(5,8),
    (6,5),(6,6),(6,7),(6,8),(6,9),
    (7,5),(7,6),(7,7),(7,8),(7,9),
    (8,6),(8,7),(8,8),(8,9),
])

_fill("SE", [
    (5,6),(5,7),
    (6,6),
])

_fill("CB", [
    (8,10),(8,11),(8,12),
    (9,9),(9,10),(9,11),(9,12),
    (10,9),(10,10),(10,11),(10,12),
    (11,10),(11,11),(11,12),
])

_fill("CN", [
    (9,4),(9,5),(9,6),(9,7),(9,8),
    (10,3),(10,4),(10,5),(10,6),(10,7),(10,8),
    (11,3),(11,4),(11,5),(11,6),(11,7),(11,8),(11,9),
    (12,4),(12,5),(12,6),(12,7),(12,8),
    (13,4),(13,5),(13,6),(13,7),
])

_fill("SJ", [
    (11,8),
])

_fill("DJ", [
    (12,8),
])

_fill("GB", [
    (8,13),(8,14),(8,15),(8,16),
    (9,13),(9,14),(9,15),(9,16),(9,17),
    (10,13),(10,14),(10,15),(10,16),(10,17),
    (11,13),(11,14),(11,15),(11,16),(11,17),
    (12,12),(12,13),(12,14),(12,15),(12,16),(12,17),
    (13,11),(13,12),(13,13),(13,14),(13,15),(13,16),
    (14,11),(14,12),(14,13),(14,14),(14,15),(14,16),
    (15,12),(15,13),(15,14),(15,15),
])

_fill("DG", [
    (14,12),(14,13),
    (15,12),(15,13),
])

_fill("US", [
    (16,16),(16,17),
    (17,17),
])

_fill("JB", [
    (14,5),(14,6),(14,7),(14,8),(14,9),(14,10),
    (15,5),(15,6),(15,7),(15,8),(15,9),(15,10),(15,11),
    (16,5),(16,6),(16,7),(16,8),(16,9),(16,10),(16,11),
    (17,6),(17,7),(17,8),(17,9),(17,10),
])

_fill("JN", [
    (18,3),(18,4),(18,5),(18,6),(18,7),(18,8),(18,9),
    (19,2),(19,3),(19,4),(19,5),(19,6),(19,7),(19,8),(19,9),
    (20,2),(20,3),(20,4),(20,5),(20,6),(20,7),(20,8),
    (21,3),(21,4),(21,5),(21,6),(21,7),
    (22,4),(22,5),(22,6),
])

_fill("GJ", [
    (19,5),
    (20,5),
])

_fill("GN", [
    (16,12),(16,13),(16,14),(16,15),
    (17,11),(17,12),(17,13),(17,14),(17,15),(17,16),
    (18,10),(18,11),(18,12),(18,13),(18,14),(18,15),(18,16),
    (19,10),(19,11),(19,12),(19,13),(19,14),(19,15),
    (20,9),(20,10),(20,11),(20,12),(20,13),
])

_fill("BS", [
    (19,16),(19,17),
    (20,15),(20,16),
])

_fill("JJ", [
    (27,6),(27,7),(27,8),(27,9),
    (28,5),(28,6),(28,7),(28,8),(28,9),(28,10),
])

# 라벨 위치 (각 지역 중간 셀)
def _compute_labels():
    region_cells: dict = {}
    for (r, c), rid in MAP_GRID.items():
        region_cells.setdefault(rid, []).append((r, c))
    lbl = {}
    for rid, cells in region_cells.items():
        cells.sort()
        lbl[rid] = cells[len(cells) // 2]
    return lbl

MAP_LABELS = _compute_labels()
MAP_LABELS.update({
    "SE": (5, 6), "GG": (6, 7), "IC": (5, 3),
    "GW": (4, 14), "CB": (10, 11), "CN": (11, 4),
    "SJ": (11, 8), "DJ": (12, 8), "GB": (11, 16),
    "DG": (14, 12), "JB": (15, 8), "JN": (20, 3),
    "GJ": (19, 5), "GN": (18, 13), "BS": (20, 15),
    "US": (16, 16), "JJ": (28, 7),
})


def _inf_color(ratio: float, is_game: bool) -> str:
    if not is_game:                return C.GRAY
    if ratio < 0.003:              return C.GREEN
    elif ratio < 0.015:            return C.YELLOW
    elif ratio < 0.05:             return "\033[38;5;208m"
    elif ratio < 0.12:             return C.RED
    else:                          return C.LRED

def _inf_fill(ratio: float, is_game: bool) -> str:
    if not is_game:                return "░░"
    if ratio < 0.003:              return "  "
    elif ratio < 0.015:            return "░░"
    elif ratio < 0.05:             return "▒▒"
    elif ratio < 0.12:             return "▓▓"
    else:                          return "██"


def render_map(inf_data: dict) -> list:
    """
    inf_data: {"SE": 0.08, "GG": 0.02, ...}  지역ID → 감염률(0~1)
    반환: 컬러 ANSI 문자열 리스트 (각 줄)
    """
    lines = []
    for r in range(MAP_ROWS):
        line = ""
        c = 0
        while c < MAP_COLS:
            rid = MAP_GRID.get((r, c))
            if rid is None:
                line += C.GRAY + "  " + C.RESET
                c += 1
            else:
                is_game = rid in MAP_GAME_REGIONS
                ratio   = inf_data.get(rid, 0.0)
                col     = _inf_color(ratio, is_game)
                fill    = _inf_fill(ratio, is_game)
                if MAP_LABELS.get(rid) == (r, c):
                    kr = MAP_REGION_KR.get(rid, rid)
                    line += col + C.BOLD + kr + C.RESET
                    c += 2
                else:
                    line += col + fill + C.RESET
                    c += 1
        lines.append(line)
    return lines


def render_map_boxed(inf_data: dict) -> list:
    """테두리 + 범례 포함 지도 렌더링"""
    inner = render_map(inf_data)
    W = MAP_COLS * 2
    title = " 감염 현황도 "
    pad_l = (W - len(title)) // 2
    pad_r = W - pad_l - len(title)
    out = []
    out.append(C.GRAY + "  ╔" + "═"*pad_l + C.CYAN + C.BOLD + title
               + C.RESET + C.GRAY + "═"*pad_r + "╗" + C.RESET)
    for line in inner:
        out.append(C.GRAY + "  ║" + C.RESET + line + C.GRAY + "║" + C.RESET)
    out.append(C.GRAY + "  ╚" + "═"*W + "╝" + C.RESET)
    legend = (
        "  "
        + C.GREEN  + "■" + C.RESET + " 안전(<0.3%)  "
        + C.YELLOW + "■" + C.RESET + " 주의(~1.5%)  "
        + "\033[38;5;208m■" + C.RESET + " 위험(~5%)  "
        + C.RED    + "■" + C.RESET + " 심각(~12%)  "
        + C.LRED   + "■" + C.RESET + " 붕괴(>12%)"
    )
    out.append(legend)
    return out


# ══════════════════════════════════════════════════════════════
# 게임 데이터 클래스
# ══════════════════════════════════════════════════════════════

class Virus:
    def __init__(self):
        self.name = "NV-27"
        self.infectivity = 0.155
        self.lethality = 0.030
        self.evasion = 0.04
        self.detection_escape = 0.02
        self.airborne = False
        self.avian = False
        self.symptom_delay = 0
        self.variant_history = []
        self.r0 = 4.4   # 기초감염재생산수 (코로나보다 빠른 확산)

    def passive_growth(self, turn):
        self.infectivity += 0.006 + (turn * 0.0009)
        self.lethality += 0.00075
        self.evasion += 0.002
        self.detection_escape += 0.0015
        self.infectivity = min(self.infectivity, 0.78)
        self.lethality = min(self.lethality, 0.160)
        self.evasion = min(self.evasion, 0.85)
        self.detection_escape = min(self.detection_escape, 0.70)

    def mutate(self, turn, player):
        """한국 실제 변이 역사 기반 변이 풀"""
        # 실제 코로나19 변이 이름 패턴 반영
        mutation_pool = [
            ("airborne",      "공기전파 강화형"),
            ("avian",         "조류 매개형"),
            ("lethal",        "치명형"),
            ("stealth",       "잠복기 연장형"),
            ("immune_escape", "면역회피형"),
            ("mixed",         "복합변이"),
            ("super_spreader","슈퍼전파 특성"),
        ]
        weights = [1.2, 0.8, 1.0, 1.2, 1.0, 0.8, 1.0]

        if player.last_action in ("distance", "mask"):
            weights[0] += 1.5; weights[3] += 1.5
        if player.last_action in ("screening", "quarantine"):
            weights[4] += 2.5
        if player.last_action == "hospital":
            weights[2] += 1.5

        mut_type, mut_label = random.choices(mutation_pool, weights=weights, k=1)[0]

        # 한국 주요 변이 이름 (알파→델타→오미크론 흐름 반영)
        variant_names_by_turn = {
            range(1,4):  ["알파형", "베타형"],
            range(4,7):  ["감마형", "델타형", "델타플러스"],
            range(7,11): ["오미크론 BA.1", "오미크론 BA.2", "오미크론 BA.4"],
            range(11,17):["오미크론 XBB", "XBB.1.5", "BQ.1.1", "CH.1.1"],
        }
        vname = f"NV-27 {mut_label}"
        for r, names in variant_names_by_turn.items():
            if turn in r:
                vname = random.choice(names) + f" ({mut_label})"
                break

        result = {"type": mut_type, "name": vname, "desc": ""}

        if mut_type == "airborne":
            self.airborne = True
            self.infectivity += 0.055
            self.symptom_delay += 1
            result["desc"] = "지하철·실내 등 밀폐공간에서의 에어로졸 전파가 공식 확인됐습니다."
        elif mut_type == "avian":
            self.avian = True
            self.infectivity += 0.040
            self.detection_escape += 0.04
            result["desc"] = "가금류 및 야생조류를 매개로 한 환경성 전파 경로가 추가됐습니다."
        elif mut_type == "lethal":
            self.lethality += 0.018
            result["desc"] = "중증 폐렴·다장기부전 유발 비율이 증가한 치명형 변이가 보고됐습니다."
        elif mut_type == "stealth":
            self.detection_escape += 0.07
            self.symptom_delay += 2
            result["desc"] = "무증상 잠복기에도 높은 전파력을 유지하는 스텔스형 변이입니다."
        elif mut_type == "immune_escape":
            self.evasion += 0.09
            result["desc"] = "기존 항체·백신 면역을 부분 회피하는 변이가 해외서 동시 보고됐습니다."
        elif mut_type == "mixed":
            self.infectivity += 0.035
            self.lethality += 0.010
            self.evasion += 0.04
            result["desc"] = "감염력·치사율·면역회피를 동시에 강화한 복합변이입니다."
        elif mut_type == "super_spreader":
            self.infectivity += 0.070
            self.r0 += 0.8
            result["desc"] = "소수 감염자가 수십 명을 감염시키는 슈퍼전파 특성이 확인됐습니다."

        # 상한 적용
        self.infectivity = min(self.infectivity, 0.82)
        self.lethality = min(self.lethality, 0.180)
        self.evasion = min(self.evasion, 0.88)
        self.detection_escape = min(self.detection_escape, 0.78)

        self.variant_history.append(result)
        return result


class Region:
    def __init__(self, name, population, density, elderly_ratio,
                 transit_hub=False, border=False):
        self.name = name
        self.population = population
        self.density = density
        self.elderly_ratio = elderly_ratio
        self.transit_hub = transit_hub   # 교통 허브 → 초기 확산 가속
        self.border = border             # 국경/항구 → 해외유입 리스크
        if transit_hub or border:
            self.infected = random.randint(1800, 5200)
        else:
            self.infected = random.randint(700, 2600)
        self.dead = 0
        self.recovered = 0
        self.hospital_stress = 0.0
        self.food_stress = 0.0
        self.protest_risk = 0.0
        self.lockdown = False
        self.spread_modifier = 1.0
        self.mask_modifier = 1.0
        self.mobility_modifier = 1.0

    @property
    def infection_ratio(self):
        return self.infected / self.population if self.population > 0 else 0

    @property
    def cumulative_cases(self):
        return min(self.population, self.infected + self.recovered + self.dead)

    @property
    def cumulative_ratio(self):
        return self.cumulative_cases / self.population if self.population > 0 else 0

    def update(self, virus, player):
        susceptible = max(0,
            self.population - self.infected - self.dead - self.recovered)

        density_bonus = 1 + self.density * 1.55
        elderly_bonus = 1 + self.elderly_ratio * 0.6

        if self.transit_hub:
            density_bonus *= 1.22
        if self.border:
            density_bonus *= 1.10

        vaccine_effect = player.vaccine_progress * (1 - virus.evasion) * 0.0035
        vaccine_effect = min(vaccine_effect, 0.34)

        tf = (virus.infectivity * density_bonus
              * self.spread_modifier * self.mask_modifier
              * self.mobility_modifier * (1 - vaccine_effect))

        if virus.airborne:  tf *= 1.15
        if virus.avian:     tf *= 1.05
        tf *= (1 + virus.detection_escape * 0.40)
        tf *= (1 + virus.symptom_delay * 0.05)
        tf *= (1 + (1 - player.compliance_rate()) * 0.28)

        community_seed = min(0.022, self.infection_ratio * 0.62 + 0.00030)
        new_infected = int(self.infected * tf * 0.50)
        new_infected += int(susceptible * community_seed * tf)
        if self.food_stress > 0.4:
            new_infected = int(new_infected * 1.55)
        if player.public_trust < 35:
            new_infected = int(new_infected * 1.50)
        new_infected = min(new_infected, susceptible)

        overload = 1.0 + max(0, self.hospital_stress - 0.45) * 2.4
        deaths = int(self.infected * virus.lethality * elderly_bonus * overload * 0.260)

        recovered = int(self.infected * max(0.024, 0.060 - virus.lethality * 0.42))

        self.infected = max(0, self.infected + new_infected - recovered - deaths)
        self.recovered += recovered
        self.dead += deaths
        self.infected = min(self.infected, self.population - self.dead)

        infected_ratio = self.infected / self.population
        self.hospital_stress = min(1.0, infected_ratio * 10.2 + virus.lethality * 4.0)
        self.food_stress = min(1.0, self.food_stress + infected_ratio * 0.12)
        self.protest_risk = min(1.0,
            self.protest_risk + max(0, (1 - player.public_trust / 100)) * 0.07)

    def reset_modifiers(self):
        self.spread_modifier = 1.0
        self.mask_modifier = 1.0
        self.mobility_modifier = 1.0


class Player:
    def __init__(self):
        self.budget = 400
        self.vaccine_progress = 0
        self.public_fear = 25
        self.public_trust = 65
        self.supply_stability = 72
        self.medical_capacity = 60
        self.quarantine_capacity = 55
        self.policy_fatigue = 0
        self.last_action = "none"
        self.consecutive_no_action = 0

    def compliance_rate(self):
        trust_part = self.public_trust / 125
        fatigue_part = self.policy_fatigue / 180
        return max(0.35, min(1.0, 0.45 + trust_part - fatigue_part))

    def apply_action(self, action, regions, virus):
        prev_action = self.last_action
        self.last_action = action
        msg = ""

        costs = {
            "medical": 20, "distance": 35, "mask": 22,
            "hospital": 45, "quarantine": 28, "supply": 30,
            "briefing": 18, "screening": 32, "none": 0
        }
        cost = costs.get(action, 0)
        if self.budget < cost:
            return clr(f"  ⚠ 예산 부족! 필요: {cost} / 보유: {self.budget}", C.RED)

        self.budget -= cost

        if action == "medical":
            self.medical_capacity += 6
            self.public_trust += 1
            self.policy_fatigue = max(0, self.policy_fatigue - 2)
            for r in regions:
                r.hospital_stress = max(0, r.hospital_stress - 0.05)
            msg = clr("  💉 의료진 파견·군의관 투입 — 현장 대응력 보강", C.GREEN)

        elif action == "distance":
            compliance = self.compliance_rate()
            mobility_cut = 1 - 0.34 * compliance
            spread_cut = 1 - 0.22 * compliance
            for r in regions:
                r.mobility_modifier *= mobility_cut
                r.spread_modifier *= spread_cut
                r.protest_risk = min(1.0, r.protest_risk + 0.09)
            self.public_fear += 7
            self.public_trust -= 3 + (2 if prev_action == "distance" else 0)
            self.supply_stability -= 6 + (3 if prev_action == "distance" else 0)
            self.policy_fatigue += 12 + (7 if prev_action == "distance" else 0)
            msg = clr(f"  🔒 고강도 사회적 거리두기 발동 — 순응도 {int(compliance*100)}%, 이동 제한 강화", C.YELLOW)

        elif action == "mask":
            compliance = self.compliance_rate()
            mask_cut = 1 - 0.29 * compliance
            for r in regions:
                r.mask_modifier *= mask_cut
            self.public_trust += 2 if compliance >= 0.65 else 0
            self.public_fear -= 3
            self.policy_fatigue += 7 + (4 if prev_action == "mask" else 0)
            msg = clr(f"  😷 실내 마스크 착용 의무화 — 순응도 {int(compliance*100)}%, 실내 전파 억제", C.GREEN)

        elif action == "hospital":
            self.medical_capacity += 12
            self.public_trust += 3
            self.policy_fatigue = max(0, self.policy_fatigue - 1)
            for r in regions:
                r.hospital_stress = max(0, r.hospital_stress - 0.12)
            msg = clr("  🏥 긴급 병상 확보, 생활치료센터 추가 지정", C.GREEN)

        elif action == "quarantine":
            self.quarantine_capacity += 9
            self.public_trust += 1
            self.policy_fatigue = max(0, self.policy_fatigue - 1)
            msg = clr("  🛂 역학조사·접촉자 추적 시스템 강화 (K-방역 체계)", C.CYAN)

        elif action == "supply":
            self.supply_stability += 14
            self.public_fear -= 5
            self.policy_fatigue = max(0, self.policy_fatigue - 4)
            for r in regions:
                r.food_stress = max(0, r.food_stress - 0.18)
            msg = clr("  🛒 공적 마스크·생필품 공급 안정화 조치", C.GREEN)

        elif action == "briefing":
            self.public_trust += 7
            self.public_fear -= 4
            self.policy_fatigue = max(0, self.policy_fatigue - 8)
            msg = clr("  📢 정부 합동 브리핑 + SNS 허위정보 대응팀 가동", C.CYAN)

        elif action == "screening":
            self.quarantine_capacity += 7
            self.public_trust += 1
            self.policy_fatigue = max(0, self.policy_fatigue - 1)
            virus.detection_escape = max(0.0, virus.detection_escape - 0.025)
            for r in regions:
                r.spread_modifier *= 0.94
            msg = clr("  🧪 임시검사소·표본감시 확대 — 은닉 감염 추적 강화", C.CYAN)

        elif action == "none":
            self.public_fear += 3
            self.public_trust -= 3
            self.policy_fatigue = max(0, self.policy_fatigue - 3)
            self.consecutive_no_action += 1
            msg = clr("  😐 이번 턴 주요 조치 없음 — 민심 동요 증가", C.GRAY)

        if action != "none":
            self.consecutive_no_action = 0

        self.normalize()
        return msg

    def end_of_turn_economy(self, regions):
        total_infected = sum(r.infected for r in regions)
        total_dead = sum(r.dead for r in regions)
        eco_drag = total_infected // 900000 + total_dead // 75000
        supply_b = max(0, (self.supply_stability - 50) // 10)
        med_b = max(0, (self.medical_capacity - 50) // 12)
        income = 18 + supply_b + med_b - eco_drag
        income = max(10, income)
        self.budget += income
        self.supply_stability -= 2
        self.medical_capacity -= 1
        self.quarantine_capacity -= 1
        self.policy_fatigue = max(0, self.policy_fatigue - 2)
        self.normalize()
        return income

    def normalize(self):
        self.vaccine_progress = min(self.vaccine_progress, 100)
        self.public_fear = max(0, min(self.public_fear, 100))
        self.public_trust = max(0, min(self.public_trust, 100))
        self.supply_stability = max(0, min(self.supply_stability, 100))
        self.medical_capacity = max(0, min(self.medical_capacity, 100))
        self.quarantine_capacity = max(0, min(self.quarantine_capacity, 100))
        self.policy_fatigue = max(0, min(self.policy_fatigue, 100))


# ══════════════════════════════════════════════════════════════
# 실제 한국 코로나 역사 기반 이벤트
# ══════════════════════════════════════════════════════════════

HISTORICAL_EVENTS = [
    # (이벤트명, 효과함수key, 설명, 최소턴)
    ("신천지 대구교회 집단감염",   "daegu_cluster",   "대구·경북 방역선이 뚫렸습니다. 폐쇄 공간 집단감염이 권역 의료망을 즉시 압박합니다.", 1),
    ("이태원 클럽 집단감염",       "itaewon_cluster", "수도권 심야 동선이 폭발했습니다. 익명 접촉자가 추적망 밖으로 빠져나가고 있습니다.", 3),
    ("쿠팡 물류센터 집단감염",     "logistics_cluster","수도권 물류 심장이 멈췄습니다. 배송 지연과 생필품 공포구매가 동시에 번집니다.", 3),
    ("해외 밀입국자 발견",         "border_breach",   "검역망이 공개적으로 뚫렸습니다. 항만·공항 유입 감염이 지역사회에 섞였습니다.", 2),
    ("마스크 대란·사재기",         "mask_shortage",   "약국 앞 줄이 폭동 직전입니다. 마스크 품귀와 가격 급등이 공포를 키웁니다.", 1),
    ("요양병원 집단감염",          "nursing_home",    "고위험 시설에서 사망 경보가 울렸습니다. 요양병원 병동 단위 감염이 확인됐습니다.", 2),
    ("학교 등교 관련 논란",        "school_debate",   "학부모 여론이 갈라졌습니다. 학교 운영 혼선이 정부 신뢰를 갉아먹습니다.", 3),
    ("병원 의료진 번아웃 보도",    "medical_burnout", "중증병동이 사람부터 무너지고 있습니다. 의료진 이탈 조짐이 공개됐습니다.", 4),
    ("스텔스 변이 지역사회 전파",  "omicron_ba2",     "검사에 잘 잡히지 않는 스텔스 변이가 우세종으로 올라섰습니다. 재확산 속도가 급상승합니다.", 5),
    ("SNS 괴담 확산",              "misinformation",  "허위 정보가 방역 지침보다 빠릅니다. 시민 협조율이 눈에 띄게 떨어집니다.", 2),
    ("지방선거·대규모 집회 우려",  "mass_gathering",  "대규모 군중 접촉이 임박했습니다. 정치 일정이 방역선을 밀어붙입니다.", 4),
    ("전국 PCR 검사 대기 수 시간", "pcr_overload",    "검사소가 포화됐습니다. 대기줄이 길어지며 은닉 감염자가 거리로 돌아갑니다.", 3),
    ("중국 관광객 입국 논란",      "china_tourists",  "입국자 확진이 인천공항에서 연쇄 확인됐습니다. 입국 제한 논란이 전국으로 번집니다.", 2),
    ("자영업자 손실보상 시위",     "small_biz_protest","거리두기 피로가 거리로 터져 나왔습니다. 생계 분노가 방역 명령과 충돌합니다.", 5),
    ("원숭이두창 유사 신규 보고",  "new_pathogen",    "정체불명 감염 의심 신고가 접수됐습니다. 방역 자원이 두 전선으로 갈라집니다.", 6),
    ("겨울철 독감 동시유행",       "twin_epidemic",   "독감 유행이 덮쳤습니다. 응급실은 같은 증상의 환자로 가득 차기 시작합니다.", 5),
    ("미국 임상시험 중단 위기",    "us_trial_delay",  "미국 백신 임상 일정이 흔들립니다. 백신 도착 시계가 뒤로 밀릴 수 있습니다.", 4),
]

GENERIC_EVENT_RESPONSES = [
    ("A", "중앙 현장대응반 급파", 26, "🚑", "field_command"),
    ("B", "예비비 긴급 투입",     34, "💰", "emergency_reserve"),
]

EVENT_RESPONSES = {
    "daegu_cluster": [
        ("A", "대구·경북 이동 차단",    34, "🚧", "cluster_lockdown"),
        ("B", "중환자 이송권역 재편",    42, "🏥", "cluster_medical"),
    ],
    "itaewon_cluster": [
        ("A", "익명 검사 면책 선언",    24, "🧪", "anonymous_testing"),
        ("B", "통신기록 강제 동선조회",  32, "📍", "seoul_trace"),
    ],
    "logistics_cluster": [
        ("A", "택배 우회망 강제 편성",   36, "🚚", "logistics_alt"),
        ("B", "물류센터 48시간 셧다운", 26, "🧪", "logistics_quarantine"),
    ],
    "border_breach": [
        ("A", "입국편 임시 중단",       36, "🛂", "border_shutdown"),
        ("B", "공항 격리검사 통로 설치", 28, "🧪", "entry_testing"),
    ],
    "mask_shortage": [
        ("A", "마스크 배급권 발행",      32, "😷", "mask_ration"),
        ("B", "창고 압수·가격상한",      22, "⚖", "hoarding_crackdown"),
    ],
    "nursing_home": [
        ("A", "요양시설 외부 차단",      30, "🛡", "nursing_shield"),
        ("B", "고위험 환자 야간 이송",   38, "🚑", "nursing_transfer"),
    ],
    "school_debate": [
        ("A", "전국 학교 즉시 폐쇄",     28, "💻", "school_remote"),
        ("B", "등교 책임 지자체 이관",   18, "🏫", "school_hybrid"),
    ],
    "medical_burnout": [
        ("A", "군의관·공보의 강제배치",  34, "🧑‍⚕", "burnout_shift"),
        ("B", "위험수당·숙소 즉시 지급", 26, "💵", "burnout_pay"),
    ],
    "omicron_ba2": [
        ("A", "변이 표본 전수분석",      34, "🧬", "variant_testing"),
        ("B", "실내 마스크 벌칙 부활",   24, "😷", "variant_mask"),
    ],
    "misinformation": [
        ("A", "전문가 생방송 청문회",    18, "📢", "misinfo_experts"),
        ("B", "플랫폼 게시글 긴급차단",  24, "📱", "misinfo_platform"),
    ],
    "mass_gathering": [
        ("A", "집회 금지명령 발동",      30, "🚫", "gathering_ban"),
        ("B", "동선분리·현장검사",      24, "🧭", "gathering_route"),
    ],
    "pcr_overload": [
        ("A", "고위험군 PCR 우선권",     24, "🧾", "pcr_triage"),
        ("B", "신속항원 전면 전환",      30, "🧪", "rapid_tests"),
    ],
    "china_tourists": [
        ("A", "입국 전후 검사 의무화",  28, "🛂", "entry_testing"),
        ("B", "인천공항 격리동선 분리",  34, "✈", "border_shutdown"),
    ],
    "small_biz_protest": [
        ("A", "현금 손실보상 선지급",    48, "💰", "smallbiz_comp"),
        ("B", "업종별 야간 시차영업",    24, "🕘", "smallbiz_stagger"),
    ],
    "new_pathogen": [
        ("A", "제2감염 합동상황실",      30, "🏢", "new_pathogen_cell"),
        ("B", "검체 분석 공개 의뢰",     26, "🔬", "variant_testing"),
    ],
    "twin_epidemic": [
        ("A", "코로나·독감 진료분리",    34, "🏥", "twin_clinic"),
        ("B", "독감 접종센터 분산",      28, "💉", "twin_vaccine"),
    ],
    "us_trial_delay": [
        ("A", "한국 임상자료 즉시 공유", 24, "📊", "trial_data_share"),
        ("B", "국제 임상협력단 파견",   34, "🌐", "trial_bridge"),
    ],
}

EVENT_RESPONSE_PREVIEWS = {
    "cluster_lockdown": "확산 급감 / 신뢰·물류 손상",
    "cluster_medical": "사망 억제 / 확산 차단은 약함",
    "anonymous_testing": "숨은 감염자 유도 / 추적 속도 느림",
    "seoul_trace": "추적망 복구 / 사생활 반발",
    "logistics_alt": "생필품 안정 / 방역 차단 약함",
    "logistics_quarantine": "감염 차단 / 배송 지연",
    "border_shutdown": "유입 차단 / 신뢰·공급 손상",
    "entry_testing": "검역 보강 / 유입 차단 약함",
    "mask_ration": "병원·시민 공급 안정 / 배급 불만",
    "hoarding_crackdown": "공포 진정 / 의료 보호장비 해결 약함",
    "nursing_shield": "시설 내 사망 억제 / 의료진 부담",
    "nursing_transfer": "중환자 보호 / 병상 압박",
    "school_remote": "학교 확산 차단 / 학부모 반발",
    "school_hybrid": "민심 안정 / 확산 차단 약함",
    "burnout_shift": "의료 붕괴 지연 / 현장 피로 누적",
    "burnout_pay": "이탈 억제 / 즉시 병상 효과 약함",
    "variant_testing": "변이 추적 / 현장 인력 소모",
    "variant_mask": "실내전파 억제 / 피로도 상승",
    "misinfo_experts": "신뢰 회복 / 확산 즉효 약함",
    "misinfo_platform": "괴담 차단 / 검열 반발",
    "gathering_ban": "군중 접촉 차단 / 민심 손상",
    "gathering_route": "갈등 완화 / 확산 차단 약함",
    "pcr_triage": "검사망 회복 / 경증 환자 반발",
    "rapid_tests": "대기열 해소 / 정확도 논란",
    "smallbiz_comp": "불복 진정 / 큰 예산 소모",
    "smallbiz_stagger": "경제 충격 완화 / 방역 효과 제한",
    "new_pathogen_cell": "자원 분산 통제 / 즉시 확산 차단 약함",
    "twin_clinic": "응급실 분리 / 인력 소모",
    "twin_vaccine": "공포 진정 / 병상 효과 약함",
    "trial_data_share": "백신 지연 완화 / 국내 통제 효과 약함",
    "trial_bridge": "백신·검역 동시 보강 / 비용 큼",
    "field_command": "최악 지역 안정 / 전국 효과 제한",
    "emergency_reserve": "즉시 보강 / 장기 해결 약함",
}

EMERGENCY_POLICIES = [
    ("10", "전국 의료 동원령", 85, "🚨", "medical_mobilization",
     "병상·의료진을 즉시 대폭 보강", "정책 피로도와 현장 반발 증가"),
    ("11", "군 병원 전환", 70, "🪖", "military_hospitals",
     "최악 권역 병상부담 급감", "공급 안정도와 신뢰도 하락"),
    ("12", "생필품 배급제", 65, "📦", "rationing",
     "공급망 붕괴를 강하게 지연", "정책 피로도 상승"),
    ("13", "수도권 완전 봉쇄", 90, "⛔", "capital_lockdown",
     "수도권 폭발 확산 억제", "신뢰도·공급 안정도 큰 하락"),
]

CRISIS_DEFS = {
    "daegu_cluster": {
        "name": "대구·경북 의료권 붕괴 위험", "type": "medical",
        "turns": 3, "severity": 2,
        "quote": "대구의 한 응급의학과 교수는 '병상이 아니라 사람이 먼저 바닥나고 있다'고 말했습니다.",
    },
    "itaewon_cluster": {
        "name": "수도권 접촉추적 붕괴", "type": "tracing",
        "turns": 3, "severity": 2,
        "quote": "서울시 역학조사관은 '전화번호 하나 없이 사라진 접촉자가 너무 많다'고 토로했습니다.",
    },
    "logistics_cluster": {
        "name": "전국 생필품 공황구매", "type": "supply",
        "turns": 4, "severity": 2,
        "quote": "물류업계 관계자는 '창고는 있는데 나를 사람이 없다'고 밝혔습니다.",
    },
    "border_breach": {
        "name": "항만·공항 유입 감염 확산", "type": "border",
        "turns": 3, "severity": 2,
        "quote": "검역소 내부 문건에는 '입국자 추적 실패 사례가 누적 중'이라고 적혔습니다.",
    },
    "mask_shortage": {
        "name": "병원 보호장비 부족", "type": "ppe",
        "turns": 3, "severity": 2,
        "quote": "한 간호사는 '마스크를 아껴 쓰라는 지시가 더 무섭다'고 말했습니다.",
    },
    "nursing_home": {
        "name": "요양시설 연쇄 사망 위험", "type": "elderly",
        "turns": 4, "severity": 3,
        "quote": "요양보호사는 '방 하나가 통째로 격리됐고, 가족에게 전화할 시간도 없다'고 전했습니다.",
    },
    "school_debate": {
        "name": "학부모 불신 확산", "type": "compliance",
        "turns": 3, "severity": 1,
        "quote": "학부모 단체는 '오늘 지침과 내일 지침이 다르면 누가 따르겠느냐'고 반발했습니다.",
    },
    "medical_burnout": {
        "name": "의료진 이탈 조짐", "type": "medical",
        "turns": 4, "severity": 3,
        "quote": "중환자실 간호사는 '퇴근하면 다시 들어올 자신이 없다'고 말했습니다.",
    },
    "omicron_ba2": {
        "name": "스텔스 변이 은닉 확산", "type": "variant",
        "turns": 4, "severity": 2,
        "quote": "질병청 분석관은 '검사 지표보다 실제 확산이 최소 며칠 앞서 있다'고 경고했습니다.",
    },
    "misinformation": {
        "name": "정책 순응도 붕괴", "type": "compliance",
        "turns": 4, "severity": 2,
        "quote": "지역 보건소에는 '정부 숫자를 못 믿겠다'는 항의 전화가 폭주했습니다.",
    },
    "mass_gathering": {
        "name": "군중 접촉 후폭풍", "type": "mobility",
        "turns": 3, "severity": 2,
        "quote": "현장 취재진은 '마스크를 쓴 사람보다 구호를 외치는 사람이 더 많았다'고 전했습니다.",
    },
    "pcr_overload": {
        "name": "검사 대기열 붕괴", "type": "tracing",
        "turns": 3, "severity": 2,
        "quote": "검사 대기자는 '여섯 시간을 기다리다 그냥 집으로 돌아간 사람이 많다'고 말했습니다.",
    },
    "china_tourists": {
        "name": "입국 방역 정치 갈등", "type": "border",
        "turns": 3, "severity": 1,
        "quote": "공항 검역 직원은 '현장보다 브리핑룸이 더 시끄럽다'고 말했습니다.",
    },
    "small_biz_protest": {
        "name": "자영업자 불복 확산", "type": "compliance",
        "turns": 4, "severity": 2,
        "quote": "한 음식점 주인은 '감염보다 폐업이 먼저 온다'고 울분을 터뜨렸습니다.",
    },
    "new_pathogen": {
        "name": "방역 자원 분산", "type": "medical",
        "turns": 3, "severity": 1,
        "quote": "감염내과 전문의는 '한 전선도 못 막았는데 두 번째 전선이 생겼다'고 했습니다.",
    },
    "twin_epidemic": {
        "name": "호흡기 환자 동시 폭증", "type": "medical",
        "turns": 4, "severity": 2,
        "quote": "응급실 관계자는 '코로나인지 독감인지 확인하기 전에 침상이 찬다'고 말했습니다.",
    },
    "us_trial_delay": {
        "name": "백신 도착 지연 공포", "type": "vaccine",
        "turns": 3, "severity": 1,
        "quote": "미국 임상 담당자는 '한국 데이터 없이는 일정 회복이 어렵다'고 전했습니다.",
    },
}

def get_event_responses(event_key):
    return EVENT_RESPONSES.get(event_key, GENERIC_EVENT_RESPONSES)

def event_response_cost(cost):
    return max(12, int(cost * 0.78))

CRISIS_IMPACT_TEXT = {
    "supply": "물류·생필품 공급이 무너집니다.",
    "ppe": "보호장비 부족으로 의료진 이탈과 치명률 상승이 옵니다.",
    "medical": "병상 압박과 의료진 이탈이 사망률을 밀어 올립니다.",
    "elderly": "고위험 시설 사망자가 빠르게 늘어납니다.",
    "tracing": "숨은 감염이 통계 밖에서 전국으로 번집니다.",
    "border": "항만·공항 유입 감염이 계속 지역사회에 섞입니다.",
    "variant": "검사 회피와 전파력이 동시에 올라갑니다.",
    "mobility": "이동량과 방역 피로가 다시 폭발합니다.",
    "compliance": "정부 신뢰와 정책 순응이 무너집니다.",
    "vaccine": "해외 백신 일정이 뒤로 밀립니다.",
}

def crisis_impact_text(crisis):
    return CRISIS_IMPACT_TEXT.get(crisis["type"], "다음 턴 피해가 누적됩니다.")

def event_response_preview(response_id):
    return EVENT_RESPONSE_PREVIEWS.get(response_id, "즉시 대응 / 다른 부담 발생")

def _named_regions(regions, *names):
    return [r for r in regions if r.name in names]

def _worst_regions(regions, n=3):
    return sorted(regions, key=lambda x: x.infected, reverse=True)[:n]

def apply_event_response_effect(response_id, player, regions, virus):
    targets = []

    if response_id == "cluster_lockdown":
        targets = _named_regions(regions, "대구", "경북")
        for r in targets:
            r.spread_modifier *= 0.48
            r.mobility_modifier *= 0.65
            r.hospital_stress = max(0, r.hospital_stress - 0.10)
        player.public_trust -= 2
        player.public_fear += 3
        player.supply_stability -= 3
        return "대구·경북 확산 고리를 강하게 끊었습니다."

    if response_id == "cluster_medical":
        targets = _named_regions(regions, "대구", "경북")
        player.medical_capacity += 8
        player.public_trust += 2
        for r in targets:
            r.hospital_stress = max(0, r.hospital_stress - 0.25)
        return "권역 병상과 중환자 대응 여력을 집중했습니다."

    if response_id in ("seoul_trace", "anonymous_testing"):
        targets = _named_regions(regions, "서울", "경기", "인천")
        cut = 0.55 if response_id == "seoul_trace" else 0.68
        for r in targets:
            r.spread_modifier *= cut
        player.quarantine_capacity += 10 if response_id == "seoul_trace" else 6
        player.public_trust += 2
        player.public_fear -= 2
        virus.detection_escape = max(0.0, virus.detection_escape - 0.03)
        return "수도권 은닉 감염자를 빠르게 찾아내기 시작했습니다."

    if response_id == "logistics_alt":
        player.supply_stability += 18
        player.public_fear -= 3
        for r in regions:
            r.food_stress = max(0, r.food_stress - 0.18)
        return "대체 물류망으로 생필품 불안을 눌렀습니다."

    if response_id == "logistics_quarantine":
        player.quarantine_capacity += 4
        player.supply_stability -= 3
        for r in regions:
            r.spread_modifier *= 0.92
        return "물류시설 감염 확산을 선제검사로 늦췄습니다."

    if response_id in ("border_shutdown", "entry_testing"):
        targets = _named_regions(regions, "인천", "부산")
        for r in targets:
            r.spread_modifier *= 0.52 if response_id == "border_shutdown" else 0.62
        player.quarantine_capacity += 12 if response_id == "border_shutdown" else 8
        player.public_trust -= 2 if response_id == "border_shutdown" else 0
        player.supply_stability -= 3 if response_id == "border_shutdown" else 1
        virus.detection_escape = max(0.0, virus.detection_escape - 0.025)
        return "입국·항만 유입 감염을 강하게 줄였습니다."

    if response_id == "mask_ration":
        player.supply_stability += 14
        player.public_trust += 3
        player.public_fear -= 2
        for r in regions:
            r.mask_modifier *= 0.82
        return "마스크 공급과 착용률이 동시에 안정됐습니다."

    if response_id == "hoarding_crackdown":
        player.supply_stability += 8
        player.public_trust += 2
        player.public_fear -= 3
        for r in regions:
            r.food_stress = max(0, r.food_stress - 0.08)
        return "사재기 불안과 가격 급등을 진정시켰습니다."

    if response_id in ("nursing_shield", "nursing_transfer"):
        targets = sorted(regions, key=lambda x: x.elderly_ratio, reverse=True)[:3]
        for r in targets:
            r.spread_modifier *= 0.48 if response_id == "nursing_shield" else 0.70
            r.hospital_stress = max(0, r.hospital_stress - (0.20 if response_id == "nursing_shield" else 0.30))
        player.medical_capacity += 3 if response_id == "nursing_shield" else 6
        player.public_trust += 1
        return "고위험 시설의 사망 위험을 낮췄습니다."

    if response_id in ("school_remote", "school_hybrid"):
        for r in regions:
            r.spread_modifier *= 0.90 if response_id == "school_remote" else 0.95
        player.public_trust += -2 if response_id == "school_remote" else 2
        player.public_fear += 1 if response_id == "school_remote" else -1
        player.supply_stability -= 2 if response_id == "school_remote" else 0
        return "학교발 확산 위험을 조정했습니다."

    if response_id in ("burnout_shift", "burnout_pay"):
        player.medical_capacity += 18 if response_id == "burnout_shift" else 10
        player.public_trust += 2 if response_id == "burnout_shift" else 4
        player.public_fear -= 2 if response_id == "burnout_pay" else 0
        return "의료 현장의 붕괴 속도를 늦췄습니다."

    if response_id in ("variant_testing", "pcr_triage", "rapid_tests"):
        player.quarantine_capacity += 9 if response_id != "rapid_tests" else 6
        virus.detection_escape = max(0.0, virus.detection_escape - (0.07 if response_id == "pcr_triage" else 0.05))
        for r in regions:
            r.spread_modifier *= 0.94 if response_id != "rapid_tests" else 0.96
        return "검사 체계가 변이와 은닉 감염을 더 빨리 잡기 시작했습니다."

    if response_id == "variant_mask":
        for r in regions:
            r.mask_modifier *= 0.65
        player.public_trust -= 1
        player.public_fear += 2
        return "실내 전파 속도를 눈에 띄게 낮췄습니다."

    if response_id in ("misinfo_experts", "misinfo_platform"):
        player.public_trust += 11 if response_id == "misinfo_experts" else 7
        player.public_fear -= 6 if response_id == "misinfo_experts" else 4
        virus.detection_escape = max(0.0, virus.detection_escape - 0.01)
        return "불신과 공포 확산을 억제했습니다."

    if response_id in ("trial_data_share", "trial_bridge"):
        player.vaccine_progress += 4 if response_id == "trial_data_share" else 6
        player.public_trust += 2
        player.quarantine_capacity += 3 if response_id == "trial_bridge" else 0
        return "미국 백신 임상 지연을 일부 만회했습니다."

    if response_id in ("gathering_ban", "gathering_route"):
        for r in regions:
            r.spread_modifier *= 0.82 if response_id == "gathering_ban" else 0.91
            r.mobility_modifier *= 0.85 if response_id == "gathering_ban" else 0.96
        player.public_trust -= 5 if response_id == "gathering_ban" else 1
        player.public_fear += 3 if response_id == "gathering_ban" else 0
        return "대규모 접촉으로 번질 가능성을 낮췄습니다."

    if response_id == "smallbiz_comp":
        player.public_trust += 10
        player.public_fear -= 4
        player.supply_stability -= 2
        return "자영업자 반발을 크게 누그러뜨렸습니다."

    if response_id == "smallbiz_stagger":
        player.public_trust += 3
        player.supply_stability -= 3
        for r in regions:
            r.spread_modifier *= 0.90
        return "경제 충격을 줄이면서 접촉량을 낮췄습니다."

    if response_id == "new_pathogen_cell":
        player.quarantine_capacity += 8
        player.medical_capacity += 6
        player.public_fear -= 2
        return "방역 자원 분산을 통제했습니다."

    if response_id in ("twin_clinic", "twin_vaccine"):
        player.medical_capacity += 10 if response_id == "twin_clinic" else 5
        player.public_fear -= 3 if response_id == "twin_vaccine" else 0
        for r in regions:
            r.hospital_stress = max(0, r.hospital_stress - (0.16 if response_id == "twin_clinic" else 0.08))
        return "호흡기 환자 폭증으로 인한 병상 압박을 낮췄습니다."

    if response_id == "field_command":
        player.quarantine_capacity += 5
        player.medical_capacity += 5
        player.public_trust += 2
        for r in _worst_regions(regions, 2):
            r.spread_modifier *= 0.75
            r.hospital_stress = max(0, r.hospital_stress - 0.10)
        return "가장 위험한 지역에 현장 지휘권을 집중했습니다."

    if response_id == "emergency_reserve":
        player.supply_stability += 8
        player.medical_capacity += 5
        player.public_fear -= 2
        return "예비비로 당장 무너지는 지표를 보강했습니다."

    return "긴급 대응을 시행했습니다."

def apply_event_effects(event_key, player, regions, virus):
    """이벤트 실제 효과 적용"""
    r = regions  # 단축

    if event_key == "daegu_cluster":
        daegu = next((x for x in r if x.name == "대구"), None)
        gyeongbuk = next((x for x in r if x.name == "경북"), None)
        if daegu:
            daegu.infected += random.randint(35000, 76000)
            daegu.hospital_stress = min(1.0, daegu.hospital_stress + 0.38)
        if gyeongbuk:
            gyeongbuk.infected += random.randint(18000, 42000)
        player.public_fear += 12
        player.public_trust -= 5

    elif event_key == "itaewon_cluster":
        seoul = next((x for x in r if x.name == "서울"), None)
        if seoul:
            seoul.infected += random.randint(24000, 58000)
        player.public_trust -= 7
        player.public_fear += 8

    elif event_key == "logistics_cluster":
        player.supply_stability -= 14
        player.public_fear += 5
        for region in r:
            region.food_stress = min(1.0, region.food_stress + 0.12)

    elif event_key == "border_breach":
        targets = random.sample(r, k=2)
        for t in targets:
            t.infected += random.randint(12000, 32000)
        player.public_trust -= 9
        player.quarantine_capacity -= 5

    elif event_key == "mask_shortage":
        player.supply_stability -= 18
        player.public_fear += 10
        for region in r:
            region.mask_modifier = min(region.mask_modifier * 1.15, 1.0)

    elif event_key == "nursing_home":
        elderly_regions = sorted(r, key=lambda x: x.elderly_ratio, reverse=True)[:3]
        for er in elderly_regions:
            er.dead += random.randint(150, 600)
            er.hospital_stress = min(1.0, er.hospital_stress + 0.15)
        player.public_fear += 8

    elif event_key == "school_debate":
        player.public_trust -= 6
        player.public_fear += 4

    elif event_key == "medical_burnout":
        player.medical_capacity -= 12
        player.public_trust -= 5

    elif event_key == "omicron_ba2":
        virus.infectivity = min(0.82, virus.infectivity + 0.11)
        virus.detection_escape = min(0.78, virus.detection_escape + 0.09)
        virus.symptom_delay += 1
        player.public_fear += 10

    elif event_key == "misinformation":
        player.public_trust -= 10
        player.public_fear += 7

    elif event_key == "mass_gathering":
        for region in random.sample(r, k=3):
            region.spread_modifier *= 1.22
            region.infected += random.randint(8000, 24000)

    elif event_key == "pcr_overload":
        virus.detection_escape = min(0.70, virus.detection_escape + 0.06)
        player.quarantine_capacity -= 7

    elif event_key == "china_tourists":
        incheon = next((x for x in r if x.name == "인천"), None)
        if incheon:
            incheon.infected += random.randint(18000, 42000)
        player.public_trust -= 5

    elif event_key == "small_biz_protest":
        player.public_trust -= 8
        player.public_fear += 5
        for region in r:
            region.protest_risk = min(1.0, region.protest_risk + 0.15)

    elif event_key == "new_pathogen":
        player.medical_capacity -= 6
        player.quarantine_capacity -= 4
        player.public_fear += 6

    elif event_key == "twin_epidemic":
        player.medical_capacity -= 10
        for region in r:
            region.hospital_stress = min(1.0, region.hospital_stress + 0.08)

    elif event_key == "us_trial_delay":
        player.vaccine_progress = max(0, player.vaccine_progress - random.randint(5, 10))
        player.public_fear += 5
        player.public_trust -= 3

    player.normalize()


# ══════════════════════════════════════════════════════════════
# UI 렌더러
# ══════════════════════════════════════════════════════════════

class UI:

    @staticmethod
    def header(turn, max_turns, year, month):
        w = 70
        title = f"대한민국 팬데믹 대응본부 | {year}년 {month}월 | TURN {turn}/{max_turns}"
        print(clr("═" * w, C.BOLD, C.CYAN))
        print(clr(f"  {title}", C.BOLD, C.WHITE))
        print(clr("═" * w, C.BOLD, C.CYAN))

    @staticmethod
    def core_dashboard(game):
        player = game.player
        collapse_risk = game.get_collapse_risk()
        total_cases = sum(r.cumulative_cases for r in game.regions)
        total_dead = sum(r.dead for r in game.regions)
        total_pop = sum(r.population for r in game.regions)
        case_ratio = total_cases / total_pop if total_pop > 0 else 0
        dead_ratio = total_dead / total_pop if total_pop > 0 else 0

        def core_row(label, value, detail, danger=False, sky=False):
            if sky:
                color = C.SKY
                b = bar(value, color_high=C.SKY, color_mid=C.SKY, color_low=C.SKY)
            elif danger:
                color = C.RED if value >= 70 else (C.YELLOW if value >= 40 else C.GREEN)
                b = danger_bar(value)
            else:
                color = C.GREEN if value >= 65 else (C.YELLOW if value >= 40 else C.RED)
                b = bar(value)
            print(f"  {label:<12} {b} {clr(f'{value:>3}%', color)}  {clr(detail, C.GRAY)}")

        print(clr("\n── 핵심 상황판 ───────────────────────────────────", C.BOLD, C.WHITE))
        core_row("백신 개발", player.vaccine_progress,
                 f"목표 100%, 남은 {max(0, 100 - player.vaccine_progress)}%p", sky=True)
        core_row("국가 붕괴", collapse_risk,
                 f"누적감염 {case_ratio*100:.1f}% / 사망 {dead_ratio*100:.1f}%", danger=True)
        core_row("정책 순응", int(player.compliance_rate() * 100),
                 f"피로도 {player.policy_fatigue}, 신뢰도 {player.public_trust}")
        core_row("후폭풍", min(100, len(game.active_crises) * 25),
                 f"{len(game.active_crises)}건 진행 중", danger=True)

    @staticmethod
    def stats_panel(player, virus):
        print(clr("\n── 세부 지표 ─────────────────────────────────────", C.BOLD, C.DIM))
        print(f"  예산 {clr(f'{player.budget}억', C.YELLOW)}  "
              f"공급 {clr(player.supply_stability, C.WHITE)}  "
              f"의료 {clr(player.medical_capacity, C.WHITE)}  "
              f"검역 {clr(player.quarantine_capacity, C.WHITE)}  "
              f"공포 {clr(player.public_fear, C.WHITE)}")
        print(f"  신뢰 {clr(player.public_trust, C.WHITE)}  "
              f"순응 {clr(int(player.compliance_rate()*100), C.WHITE)}  "
              f"피로 {clr(player.policy_fatigue, C.WHITE)}")
        print(f"  감염력: {clr(f'{virus.infectivity:.3f}', C.RED)}  "
              f"치사율: {clr(f'{virus.lethality:.4f}', C.RED)}  "
              f"백신회피: {clr(f'{virus.evasion:.3f}', C.YELLOW)}  "
              f"검사회피: {clr(f'{virus.detection_escape:.3f}', C.YELLOW)}")
        traits = []
        if virus.airborne:     traits.append(clr("[공기전파]", C.RED, C.BOLD))
        if virus.avian:        traits.append(clr("[조류매개]", C.YELLOW, C.BOLD))
        if virus.symptom_delay > 0: traits.append(clr(f"[잠복+{virus.symptom_delay}]", C.PURPLE))
        if traits:
            print(f"  특성: {' '.join(traits)}")
        if virus.variant_history:
            last = virus.variant_history[-1]
            print(f"  최신변이: {clr(last['name'], C.PURPLE)}")

    @staticmethod
    def region_panel(regions):
        print(clr("\n── 지역별 현황 (상위 6) ──────────────────────────", C.BOLD))
        ranked = sorted(regions, key=lambda x: x.infected, reverse=True)
        print(f"  {'지역':<6} {'감염자':>10} {'사망자':>8} {'병상부담':>8} {'식료품':>6}")
        print(clr("  " + "─" * 44, C.GRAY))
        for r in ranked[:6]:
            inf_col = C.RED if r.infection_ratio > 0.05 else (C.YELLOW if r.infection_ratio > 0.01 else C.GREEN)
            hs_col  = C.RED if r.hospital_stress > 0.7 else (C.YELLOW if r.hospital_stress > 0.4 else C.GREEN)
            fs_col  = C.YELLOW if r.food_stress > 0.4 else C.GREEN
            print(f"  {r.name:<6} "
                  f"{clr(f'{r.infected:>10,}', inf_col)} "
                  f"{clr(f'{r.dead:>8,}', C.GRAY)} "
                  f"{clr(f'{r.hospital_stress:>8.2f}', hs_col)} "
                  f"{clr(f'{r.food_stress:>6.2f}', fs_col)}")

    @staticmethod
    def priority_panel(game):
        risk = game.assess_priority_risk()
        color = C.RED if risk["level"] == "위험" else (C.YELLOW if risk["level"] == "주의" else C.CYAN)
        print(clr("\n── 최우선 위험 ───────────────────────────────────", C.BOLD, color))
        print(clr(f"  {risk['title']} [{risk['level']}]", color, C.BOLD))
        print(f"  이유: {risk['reason']}")
        print(clr(f"  방치 시: {risk['if_ignored']}", C.GRAY))
        print(clr(f"  추천 대응: {risk['suggestion']}", C.CYAN))

    @staticmethod
    def crisis_panel(active_crises):
        if not active_crises:
            return
        print(clr("\n── 진행 중인 후폭풍 ──────────────────────────────", C.BOLD, C.RED))
        for crisis in sorted(active_crises, key=lambda c: c["severity"], reverse=True)[:2]:
            tag = "폭발 임박" if crisis["turns"] <= 1 else "진행 중"
            tag_col = C.RED if crisis["turns"] <= 1 else C.YELLOW
            print(f"  {clr(crisis['name'], C.YELLOW, C.BOLD)} "
                  f"| {clr(tag, tag_col, C.BOLD)} "
                  f"| {crisis['turns']}턴")
            print(clr(f"     방치 시: {crisis_impact_text(crisis)}", C.GRAY))

    @staticmethod
    def map_panel(regions):
        print(clr("\n── 감염 분포 지도 ────────────────────────────────", C.BOLD))

        # 게임 지역명(한글) → 지도 지역ID(영문) 매핑
        name_to_id = {
            "서울": "SE", "경기": "GG", "인천": "IC",
            "강원": "GW", "충북": "CB", "충남": "CN",
            "세종": "SJ", "대전": "DJ",
            "경북": "GB", "대구": "DG", "전북": "JB",
            "전남": "JN", "광주": "GJ", "경남": "GN",
            "부산": "BS", "울산": "US", "제주": "JJ",
        }
        # 지도전용 지역은 인접 게임지역 감염률 × 계수로 추정
        estimated = {
            "GW": ("경기", 0.55),   # 강원 ← 경기
            "CB": ("충남", 0.70),   # 충북 ← 충남
            "SJ": ("충남", 0.50),   # 세종 ← 충남
            "DJ": ("충남", 0.80),   # 대전 ← 충남
            "JN": ("전북", 0.80),   # 전남 ← 전북
            "GJ": ("전북", 0.60),   # 광주 ← 전북
            "GN": ("경북", 0.70),   # 경남 ← 경북
            "US": ("경북", 0.60),   # 울산 ← 경북
            "JJ": (None,   0.003),  # 제주 (고정 낮음)
        }

        region_map = {r.name: r for r in regions}
        inf_data = {}

        # 게임 지역 직접 매핑
        for kr_name, rid in name_to_id.items():
            r = region_map.get(kr_name)
            if r:
                inf_data[rid] = r.cumulative_ratio

        # 추정 지역 계산
        for rid, (src_kr, factor) in estimated.items():
            if rid in inf_data:
                continue
            if src_kr:
                r = region_map.get(src_kr)
                inf_data[rid] = r.cumulative_ratio * factor if r else 0.003
            else:
                inf_data[rid] = factor

        for line in render_map_boxed(inf_data):
            print(line)

    @staticmethod
    def totals(regions):
        total_inf = sum(r.infected for r in regions)
        total_cases = sum(r.cumulative_cases for r in regions)
        total_dead = sum(r.dead for r in regions)
        total_pop = sum(r.population for r in regions)
        inf_ratio = total_cases / total_pop
        dead_ratio = total_dead / total_pop
        inf_col  = C.LRED if inf_ratio > 0.80 else (C.RED if inf_ratio > 0.45 else (C.YELLOW if inf_ratio > 0.10 else C.GREEN))
        dead_col = C.LRED if dead_ratio > 0.25 else (C.RED if dead_ratio > 0.08 else (C.YELLOW if dead_ratio > 0.02 else C.GRAY))
        print(clr("\n── 전국 피해 현황 ─────────────────────────────────", C.BOLD))
        print(f"  누적 감염자: {clr(f'{total_cases:>12,}명', inf_col)}  "
              f"({clr(f'{inf_ratio*100:.2f}%', inf_col)} 누적 감염률)")
        print(f"  현재 감염자: {clr(f'{total_inf:>12,}명', C.RED)}")
        print(f"  전국 사망자: {clr(f'{total_dead:>12,}명', dead_col)}  "
              f"누적 치명률: {clr(f'{total_dead/(total_cases+1)*100:.2f}%', dead_col)}")

    @staticmethod
    def action_menu(budget, used_actions=None):
        used_actions = used_actions or set()
        print(clr(f"\n── 정책 선택 | 가용 예산 {budget}억 ───────────────────────", C.BOLD))
        actions = [
            ("1", "medical", "의료진 파견·군의관 투입", 20, "💉"),
            ("2", "distance", "고강도 사회적 거리두기", 35, "🔒"),
            ("3", "mask", "마스크·환기 캠페인", 22, "😷"),
            ("4", "hospital", "긴급 병상·중환자 확대", 45, "🏥"),
            ("5", "quarantine", "검역·역학조사 강화", 28, "🛂"),
            ("6", "supply", "생필품 공급 안정화", 30, "🛒"),
            ("7", "briefing", "정부 브리핑·허위정보 대응", 18, "📢"),
            ("8", "screening", "검사소·표본감시 확대", 32, "🧪"),
            ("9", "none", "이번 턴 조치 없음", 0, "💤"),
        ]
        for num, action_id, name, cost, ico in actions:
            if action_id in used_actions and action_id != "none":
                continue
            cost_col = C.RED if cost > budget else C.GREEN
            print(f"  {clr(num, C.BOLD, C.WHITE)}. {ico} {name:<22} "
                  f"[{clr(f'{cost:>3}억', cost_col)}]")

    @staticmethod
    def emergency_action_menu(budget, available):
        if not available:
            return
        print(clr("\n── 비상 정책 ──────────────────────────────────────", C.BOLD, C.RED))
        for key, name, cost, ico, _aid, effect, downside in available:
            cost_col = C.RED if cost > budget else C.GREEN
            print(f"  {clr(key, C.BOLD, C.WHITE)}. {ico} {name:<22} "
                  f"[{clr(f'{cost:>3}억', cost_col)}]")
            print(clr(f"     {effect} / 대가: {downside}", C.GRAY))

    @staticmethod
    def regional_action_menu(budget, options):
        if not options:
            return
        print(clr("\n── 지역 집중 대응 ─────────────────────────────────", C.BOLD, C.CYAN))
        for idx, region in enumerate(options, start=1):
            key = f"R{idx}"
            cost = 42
            cost_col = C.RED if cost > budget else C.GREEN
            print(f"  {clr(key, C.BOLD, C.WHITE)}. 🎯 {region.name:<8} 집중 지원 "
                  f"[{clr(f'{cost:>3}억', cost_col)}]")
            print(clr(f"     병상 {region.hospital_stress:.2f} / 현재 감염 {region.infected:,}명", C.GRAY))

    @staticmethod
    def event_action_menu(budget, event_name, options):
        print(clr("\n── 긴급 사건 대응 ─────────────────────────────────", C.BOLD, C.YELLOW))
        print(f"  발생 사건: {clr(event_name, C.YELLOW, C.BOLD)}")
        for key, name, cost, ico, _ in options:
            cost = event_response_cost(cost)
            cost_col = C.RED if cost > budget else C.GREEN
            print(f"  {clr(key, C.BOLD, C.WHITE)}. {ico} {name:<22} "
                  f"[{clr(f'{cost:>3}억', cost_col)}]")
            print(clr(f"     {event_response_preview(_)}", C.GRAY))
        print(f"  {clr('9', C.BOLD, C.WHITE)}. 💤 사건 대응 보류           "
              f"[{clr('  0억', C.GREEN)}]")
        print(clr("     이번 사건은 후폭풍으로 남습니다.", C.GRAY))
        print()

    @staticmethod
    def field_report_lines(game, total_cases, total_dead, new_infected, new_dead):
        p = game.player
        v = game.virus
        worst = max(game.regions, key=lambda r: r.hospital_stress * 2 + r.infected)
        compliance = int(p.compliance_rate() * 100)
        lines = []

        if p.supply_stability <= 15:
            lines.append("대형마트 일부 지점이 구매 제한을 시작했습니다. 생필품 진열대가 비어가고 있습니다.")
        elif p.supply_stability <= 30:
            lines.append("편의점과 약국에서 생필품 재고가 빠르게 사라지고 있습니다. 시민들은 배송 지연을 호소합니다.")
        elif p.supply_stability <= 45:
            lines.append("온라인 배송 예정일이 뒤로 밀리고 있습니다. 물류센터 인력 부족이 공개적으로 보고됐습니다.")

        if p.policy_fatigue >= 85:
            lines.append("거리두기 안내문 앞에서 시민들이 고개를 돌립니다. 현장 단속반은 '명령이 먹히지 않는다'고 말했습니다.")
        elif p.policy_fatigue >= 65 or compliance <= 50:
            lines.append(f"번화가 유동인구가 좀처럼 줄지 않습니다. 현재 방역 순응도는 {compliance}%로 떨어졌습니다.")
        elif compliance <= 65:
            lines.append(f"마스크와 거리두기 지침은 유지됐지만 참여율이 흔들립니다. 순응도 {compliance}%가 한계선으로 지목됩니다.")

        if p.medical_capacity <= 15 or worst.hospital_stress >= 0.95:
            lines.append(f"{worst.name} 응급실 앞 구급차 대기열이 길어지고 있습니다. 의료진은 중환자 분류를 시작했습니다.")
        elif p.medical_capacity <= 35 or worst.hospital_stress >= 0.82:
            lines.append(f"{worst.name} 병상 여력이 빠르게 줄고 있습니다. 전원 요청이 인접 권역으로 밀려납니다.")

        if p.public_trust <= 15:
            lines.append("정부 브리핑 생중계 댓글창이 항의로 뒤덮였습니다. 일부 지자체는 중앙 지침과 다른 안내를 내기 시작했습니다.")
        elif p.public_trust <= 35:
            lines.append("시민들은 확진자 발표보다 지역 소문을 먼저 믿고 있습니다. 보건소 문의 전화가 폭주합니다.")

        if p.quarantine_capacity <= 20 or v.detection_escape >= 0.45:
            lines.append("검사소 대기열이 다시 길어졌습니다. 무증상 감염자가 통계 밖에서 움직인다는 우려가 커집니다.")
        elif v.detection_escape >= 0.25:
            lines.append("방역당국은 실제 감염 규모가 공식 집계보다 앞서 있을 수 있다고 인정했습니다.")

        if new_infected >= 5_000_000:
            lines.append("하루 사이 수백만 명이 새로 감염됐습니다. 통신사 재난문자 발송량이 역대 최대치를 기록했습니다.")
        elif new_infected >= 1_500_000:
            lines.append("신규 감염 폭증으로 보건소 접수 시스템이 지연되고 있습니다.")

        if new_dead >= 500_000:
            lines.append("장례식장과 화장 시설 예약이 마비됐습니다. 지자체가 임시 안치 공간 확보에 들어갔습니다.")
        elif new_dead >= 100_000:
            lines.append("사망자 증가 속도가 의료진 예측치를 넘어섰습니다. 장례·응급 행정이 동시에 압박받습니다.")

        if v.airborne:
            lines.append("지하철과 엘리베이터 같은 밀폐 공간 감염 사례가 잇따라 보고되고 있습니다.")
        if v.avian:
            lines.append("방역당국은 조류 매개 환경 전파 가능성을 들어 농가와 시장 방역을 강화했습니다.")

        if not lines:
            lines.append("아직 현장은 통제 가능하다는 평가가 나오지만, 다음 변이와 이벤트가 변수로 남아 있습니다.")

        return lines[:2]

    @staticmethod
    def news_flash(game, mutation=None, event_name=None, event_desc=None,
                   new_infected=0, new_dead=0, crisis_messages=None,
                   event_quote=None):
        total_inf  = sum(r.infected for r in game.regions)
        total_cases = sum(r.cumulative_cases for r in game.regions)
        total_dead = sum(r.dead for r in game.regions)
        total_pop  = sum(r.population for r in game.regions)
        worst = max(game.regions, key=lambda r: r.infected)
        p = game.player
        v = game.virus

        print(clr("\n" + "═" * 70, C.BOLD, C.RED))
        print(clr(f"  📡 속보 브리핑 | {game.year}년 {game.month}월", C.BOLD, C.WHITE))
        print(clr("═" * 70, C.BOLD, C.RED))

        if mutation:
            print(clr(f"  🧬 변이 발생: {mutation['name']}", C.BOLD, C.PURPLE))
            print(clr(f"     → {mutation['desc']}", C.PURPLE))
        if event_name:
            print(clr(f"  🚨🚨 국가재난문자 최고단계: {event_name}", C.BOLD, C.BG_RED, C.WHITE))
            print(clr(f"     {event_desc}", C.BOLD, C.RED))
            if event_quote:
                print(clr(f"     현장 인터뷰: \"{event_quote}\"", C.WHITE))
            print(clr("     선택한 대응의 여파가 현장에 반영되고 있습니다.", C.YELLOW, C.BOLD))

        print(f"  누적 감염 {clr(f'{total_cases:,}', C.LRED)}명 / "
              f"현재 감염 {clr(f'{total_inf:,}', C.RED)}명 / "
              f"사망 {clr(f'{total_dead:,}', C.GRAY)}명 집계")
        print(f"  이번 턴 증가: 감염 {clr(f'+{new_infected:,}', C.LRED)}명 / "
              f"사망 {clr(f'+{new_dead:,}', C.RED)}명")
        print(f"  중점관리지역: {clr(worst.name, C.BOLD)} — "
              f"감염 {clr(f'{worst.infected:,}', C.RED)}명 "
              f"(병상부담 {clr(f'{worst.hospital_stress:.2f}', C.YELLOW)})")

        inf_ratio = total_cases / total_pop
        dead_ratio = total_dead / total_pop
        if inf_ratio >= 0.80:
            alert_msg = "국가 경제망이 사실상 정지했습니다. 정상 행정 기능이 무너지고 있습니다."
            alert_col = C.LRED
        elif dead_ratio >= 0.25:
            alert_msg = "사망자 폭증으로 장례·의료·치안 체계가 동시에 압박받고 있습니다."
            alert_col = C.RED
        elif p.supply_stability <= 20:
            alert_msg = "물류와 생필품 공급망이 임계점 아래로 떨어졌습니다."
            alert_col = C.RED
        elif p.public_trust <= 25:
            alert_msg = "정부 발표보다 소문이 빠릅니다. 방역 명령 이행률이 급락하고 있습니다."
            alert_col = C.RED
        elif worst.hospital_stress >= 0.90:
            alert_msg = f"{worst.name} 의료권역이 포화 상태입니다. 이송 대기자가 쌓이고 있습니다."
            alert_col = C.YELLOW
        else:
            alert_msg = f"{worst.name} 확산세가 가장 가파릅니다. 다음 턴 대응 우선순위가 필요합니다."
            alert_col = C.YELLOW
        print(clr(f"  🏛 국가 경보: {alert_msg}", alert_col, C.BOLD))

        field_lines = UI.field_report_lines(game, total_cases, total_dead,
                                            new_infected, new_dead)
        print(clr("\n  ── 현장 보도 ───────────────────────────────", C.BOLD, C.WHITE))
        for line in field_lines:
            print(clr(f"  • {line}", C.WHITE))

        if crisis_messages:
            print(clr("\n  ── 후폭풍 보고 ─────────────────────────────", C.BOLD, C.RED))
            keywords = ("경고", "임박", "폭발", "차단", "제어", "진정")
            important = [m for m in crisis_messages if any(k in m for k in keywords)]
            report_lines = important[:2] if important else crisis_messages[:2]
            for msg in report_lines:
                color = C.RED if "폭발" in msg or "임박" in msg else (C.CYAN if "차단" in msg or "제어" in msg else C.GRAY)
                print(clr(f"  • {msg}", color))

        print(clr("═" * 70, C.BOLD, C.CYAN))


# ══════════════════════════════════════════════════════════════
# 메인 게임 클래스
# ══════════════════════════════════════════════════════════════

class Game:
    def __init__(self):
        self.turn = 0
        self.max_turns = 22
        self.virus = Virus()
        self.player = Player()
        self.year  = 2030
        self.month = 3

        # 대한민국 17개 시도 (실제 인구 규모 기반)
        self.regions = [
            Region("서울",  9400000, density=0.42, elderly_ratio=0.16, transit_hub=True),
            Region("경기", 13600000, density=0.28, elderly_ratio=0.15, transit_hub=True),
            Region("인천",  3000000, density=0.20, elderly_ratio=0.15, border=True),
            Region("강원",  1530000, density=0.06, elderly_ratio=0.23),
            Region("충북",  1600000, density=0.08, elderly_ratio=0.20),
            Region("충남",  2130000, density=0.09, elderly_ratio=0.22),
            Region("세종",   390000, density=0.12, elderly_ratio=0.11),
            Region("대전",  1450000, density=0.16, elderly_ratio=0.16, transit_hub=True),
            Region("경북",  2550000, density=0.10, elderly_ratio=0.27),
            Region("대구",  2360000, density=0.18, elderly_ratio=0.20, transit_hub=True),
            Region("전북",  1760000, density=0.08, elderly_ratio=0.25),
            Region("전남",  1800000, density=0.07, elderly_ratio=0.26),
            Region("광주",  1430000, density=0.18, elderly_ratio=0.16, transit_hub=True),
            Region("경남",  3260000, density=0.13, elderly_ratio=0.20),
            Region("부산",  3300000, density=0.24, elderly_ratio=0.21, border=True),
            Region("울산",  1100000, density=0.17, elderly_ratio=0.15, border=True),
            Region("제주",   680000, density=0.09, elderly_ratio=0.17, border=True),
        ]

        self.used_events = set()
        self.event_log = []  # (턴, 이벤트명)
        self.action_log = [] # (턴, 액션)
        self.vaccine_log = [] # (턴, 증가량)
        self.used_base_actions = set()
        self.used_emergency_actions = set()
        self.used_regional_regions = set()
        self.used_event_responses = set()
        self.active_crises = []
        self.last_new_infected = 0
        self.last_new_dead = 0

    def advance_date(self):
        self.month += 1
        if self.month > 12:
            self.month = 1
            self.year += 1

    def get_random_event(self):
        available = [e for e in HISTORICAL_EVENTS
                     if e[0] not in self.used_events and self.turn >= e[3]]
        if not available:
            return None, None, None

        risk = 0.40 + self.turn * 0.025
        if random.random() > risk:
            return None, None, None

        event = random.choice(available)
        self.used_events.add(event[0])
        apply_event_effects(event[1], self.player, self.regions, self.virus)
        self.event_log.append((self.turn, event[0]))
        return event[0], event[1], event[2]

    def advance_us_vaccine(self):
        """미국 제약사의 백신 개발은 매턴 진행되며, 한국 상황이 안정적이면 자료 공유와 임상 협력이 빨라진다."""
        p = self.player
        total_inf = sum(r.infected for r in self.regions)
        total_dead = sum(r.dead for r in self.regions)

        gain = random.randint(3, 6)
        if p.public_trust >= 62:
            gain += 1
        if p.supply_stability >= 62:
            gain += 1
        if p.medical_capacity >= 70:
            gain += 1
        if total_inf < 350000:
            gain += 1
        if total_inf > 4000000:
            gain -= 1
        if total_inf > 14000000:
            gain -= 1
        if total_dead > 700000:
            gain -= 1
        if p.public_trust < 35:
            gain -= 1

        gain = max(3, gain)
        p.vaccine_progress = min(100, p.vaccine_progress + gain)
        self.vaccine_log.append((self.turn, gain))
        return gain

    def emergency_policies_available(self):
        total_cases = sum(r.cumulative_cases for r in self.regions)
        total_pop = sum(r.population for r in self.regions)
        worst_stress = max(r.hospital_stress for r in self.regions)
        late_crisis = (
            self.turn >= 9
            or total_cases / total_pop >= 0.40
            or worst_stress >= 0.85
            or len(self.active_crises) >= 2
        )
        if not late_crisis:
            return []

        priority = self.assess_priority_risk()["title"]
        wanted = []
        if "경제" in priority or self.player.supply_stability <= 35:
            wanted.append("rationing")
        if "의료" in priority or worst_stress >= 0.90 or self.player.medical_capacity <= 25:
            wanted.extend(["medical_mobilization", "military_hospitals"])
        if "수도권" in priority:
            wanted.append("capital_lockdown")
        if not wanted:
            wanted = ["medical_mobilization", "rationing"]

        filtered = [
            p for p in EMERGENCY_POLICIES
            if p[4] in wanted and p[4] not in self.used_emergency_actions
        ]
        return filtered[:2]

    def regional_response_options(self):
        crisis_types = {c["type"] for c in self.active_crises}
        regional_crisis = bool(crisis_types & {"medical", "tracing", "elderly", "ppe"})
        worst_stress = max(r.hospital_stress for r in self.regions)
        if not regional_crisis and worst_stress < 0.90 and self.player.medical_capacity > 25:
            return []

        candidates = [
            r for r in self.regions
            if r.name not in self.used_regional_regions
            and (r.hospital_stress >= 0.75 or r.infected >= 120000 or r.dead >= 20000)
        ]
        ranked = sorted(
            candidates,
            key=lambda r: (
                r.hospital_stress * 3.0
                + min(1.0, r.infected / 500000) * 1.2
                + min(1.0, r.dead / 100000) * 0.8
                + r.food_stress * 0.4
            ),
            reverse=True,
        )
        return ranked[:2]

    def assess_priority_risk(self):
        p = self.player
        total_cases = sum(r.cumulative_cases for r in self.regions)
        total_dead = sum(r.dead for r in self.regions)
        total_pop = sum(r.population for r in self.regions)
        case_ratio = total_cases / total_pop
        dead_ratio = total_dead / total_pop
        worst = max(self.regions, key=lambda r: r.hospital_stress * 2 + r.cumulative_ratio)

        if case_ratio >= 0.76 and p.supply_stability <= 45:
            return {
                "level": "위험",
                "title": "경제 붕괴 임박",
                "reason": f"누적 감염률 {case_ratio*100:.1f}%, 공급 안정도 {p.supply_stability}",
                "if_ignored": "누적 감염 80%와 공급망 악화가 겹치면 즉시 경제 붕괴 판정",
                "suggestion": "생필품 공급 안정화, 생필품 배급제, 물류 관련 긴급 대응",
            }
        if worst.hospital_stress >= 0.92 or p.medical_capacity <= 18:
            return {
                "level": "위험",
                "title": f"{worst.name} 의료권역 붕괴",
                "reason": f"{worst.name} 병상부담 {worst.hospital_stress:.2f}, 의료 대응력 {p.medical_capacity}",
                "if_ignored": "후반 사망률이 급등하고 의료체계 붕괴로 이어질 수 있음",
                "suggestion": "긴급 병상 확대, 지역 집중 대응, 전국 의료 동원령",
            }
        if self.active_crises:
            crisis = max(self.active_crises, key=lambda c: c["severity"])
            return {
                "level": "위험" if crisis["severity"] >= 3 else "주의",
                "title": f"후폭풍 방치 위험: {crisis['name']}",
                "reason": f"강도 {crisis['severity']}, {crisis['turns']}턴 남음",
                "if_ignored": "후폭풍 종료 시 악화 체인으로 번져 영구적 손실 발생",
                "suggestion": "후폭풍 유형에 맞는 정책 또는 이벤트 긴급 대응",
            }
        if p.compliance_rate() <= 0.48 or p.policy_fatigue >= 70:
            return {
                "level": "주의",
                "title": "정책 순응도 붕괴 위험",
                "reason": f"순응도 {int(p.compliance_rate()*100)}%, 피로도 {p.policy_fatigue}",
                "if_ignored": "거리두기·마스크 효과가 줄고 시민 불복 이벤트가 더 치명적이 됨",
                "suggestion": "정부 브리핑, 생필품 안정화, 반복 거리두기 중단",
            }
        if p.vaccine_progress < self.turn * 4 and self.turn >= 8:
            return {
                "level": "주의",
                "title": "백신 개발 지연",
                "reason": f"{self.turn}턴 기준 백신 개발 {p.vaccine_progress}%",
                "if_ignored": "백신 도착 전에 경제·의료 붕괴가 먼저 올 가능성 증가",
                "suggestion": "미국 임상 이벤트 대응, 신뢰도·의료 대응력 유지",
            }
        if dead_ratio >= 0.10:
            return {
                "level": "주의",
                "title": "사망자 누적 가속",
                "reason": f"인구 대비 사망률 {dead_ratio*100:.1f}%",
                "if_ignored": "장례·치안·의료 체계가 동시에 압박받음",
                "suggestion": "병상 확대, 군 병원 전환, 고위험 시설 후폭풍 차단",
            }
        return {
            "level": "관리",
            "title": f"{worst.name} 확산세 감시",
            "reason": f"{worst.name} 누적 감염률 {worst.cumulative_ratio*100:.1f}%, 병상부담 {worst.hospital_stress:.2f}",
            "if_ignored": "다음 이벤트나 변이와 겹치면 권역 붕괴로 튈 수 있음",
            "suggestion": "검역·검사 강화 또는 지역 집중 대응",
        }

    def intro(self):
        clear()
        intro_text = f"""
{clr("══════════════════════════════════════════════════════════════════════", C.BOLD, C.CYAN)}
{clr("         대한민국 팬데믹 시뮬레이터  v2.0", C.BOLD, C.WHITE)}
{clr("         바이러스 주식회사 — 터미널 에디션", C.GRAY)}
{clr("══════════════════════════════════════════════════════════════════════", C.BOLD, C.CYAN)}

{clr("서기 2030년 1월.", C.BOLD, C.WHITE)}

이집트 북부 난민 캠프에서 귀국한 30대 남성에게서 불명의 급성 열성 질환이
확인됐다. 초기엔 국지적 감염으로 판단했지만, 72시간 뒤 인천공항 검역에서
추가 확진자가 발생했고 — 지역사회 전파가 현실이 됐다.

바이러스는 코로나19와 닮은 호흡기 감염병이었지만 {clr("전파 속도와 중증화율이 훨씬 높았다.", C.RED, C.BOLD)}
폐렴, 신경학적 이상, 다장기 손상. 미국 제약사는 백신 개발에 착수했지만
백신 회피형 변이가 이미 등장했다. 미국 제약사는 긴급 백신 개발을 시작했고,
개발률은 매달 상승하지만 현장 데이터와 임상 협력이 안정적일수록 더 빨라진다.

서방은 이미 봉쇄됐다. 대한민국은 {clr("고립됐다.", C.RED, C.BOLD)}

당신은 {clr("정부 방역 대응본부 총괄 책임자", C.BOLD, C.WHITE)}다.
예산과 민심과 의료 체계가 무너지기 전에 백신 개발 100%까지 시간을 벌어라.

{clr("목표:", C.BOLD)} 미국 백신 개발 100%까지 대한민국의 의료·경제·민심 유지
{clr("패배:", C.RED)} 국민 80% 감염+공급망 붕괴 / 국민 절반 사망 / 신뢰 붕괴 / 의료체계 붕괴 / 예산 고갈

{clr("══════════════════════════════════════════════════════════════════════", C.BOLD, C.CYAN)}
"""
        print(intro_text)
        input(clr("  [ Enter 키를 누르면 시작합니다 ]", C.BOLD, C.YELLOW))

    def show_full_status(self):
        clear()
        UI.header(self.turn, self.max_turns, self.year, self.month)
        UI.core_dashboard(self)
        UI.priority_panel(self)
        UI.crisis_panel(self.active_crises)
        UI.totals(self.regions)
        UI.map_panel(self.regions)

    def get_action(self, event_key=None, event_name=None):
        base_mapping = {
            "1": "medical", "2": "distance", "3": "mask",
            "4": "hospital", "5": "quarantine", "6": "supply",
            "7": "briefing", "8": "screening", "9": "none",
        }
        mapping = {}
        extra_hint = ""

        if event_key:
            event_options = [
                option for option in get_event_responses(event_key)
                if option[4] not in self.used_event_responses
            ]
            UI.event_action_menu(self.player.budget, event_name, event_options)
            for key, _name, _cost, _ico, response_id in event_options:
                mapping[key] = f"event:{response_id}"
                mapping[key.lower()] = f"event:{response_id}"
            mapping["9"] = "none"
            extra_hint = "A-B/9"
        else:
            UI.action_menu(self.player.budget, self.used_base_actions)
            mapping = {
                key: action_id for key, action_id in base_mapping.items()
                if action_id == "none" or action_id not in self.used_base_actions
            }
            emergency_options = self.emergency_policies_available()
            if emergency_options:
                UI.emergency_action_menu(self.player.budget, emergency_options)
                for key, _name, _cost, _ico, action_id, _effect, _downside in emergency_options:
                    mapping[key] = f"emergency:{action_id}"
                extra_hint = "/비상번호"
            else:
                regional_options = self.regional_response_options()
                if regional_options:
                    UI.regional_action_menu(self.player.budget, regional_options)
                    for idx, region in enumerate(regional_options, start=1):
                        mapping[f"R{idx}"] = f"regional:{region.name}"
                        mapping[f"r{idx}"] = f"regional:{region.name}"
                    extra_hint = f"/R1-R{len(regional_options)}"

        while True:
            try:
                prompt = f"  선택 ({extra_hint if event_key else '1-9' + extra_hint}) >> "
                choice = input(clr(prompt, C.BOLD, C.WHITE)).strip()
                if choice in mapping:
                    return mapping[choice]
                print(clr("  표시된 선택지 중에서 골라 주세요.", C.RED))
            except (EOFError, KeyboardInterrupt):
                print()
                sys.exit(0)

    def apply_player_action(self, action, event_key=None):
        if action.startswith("event:"):
            return self.apply_event_response(action, event_key)
        if action.startswith("emergency:"):
            return self.apply_emergency_policy(action)
        if action.startswith("regional:"):
            return self.apply_regional_response(action)

        before_budget = self.player.budget
        action_msg = self.player.apply_action(action, self.regions, self.virus)
        if action != "none" and self.player.budget < before_budget:
            self.used_base_actions.add(action)
        return action_msg

    def apply_event_response(self, action, event_key):
        response_id = action.split(":", 1)[1]
        option = next((x for x in get_event_responses(event_key)
                       if x[4] == response_id), None)
        if not option:
            return clr("  ⚠ 선택한 긴급 대응을 찾을 수 없습니다.", C.RED)

        _key, name, cost, ico, _response_id = option
        cost = event_response_cost(cost)
        if self.player.budget < cost:
            return clr(f"  ⚠ 예산 부족! 필요: {cost} / 보유: {self.player.budget}", C.RED)

        self.player.budget -= cost
        self.player.last_action = response_id
        self.used_event_responses.add(response_id)
        detail = apply_event_response_effect(response_id, self.player,
                                             self.regions, self.virus)
        self.player.public_trust += 1
        self.player.consecutive_no_action = 0
        self.player.normalize()
        return clr(f"  {ico} 긴급 대응: {name} — {detail}", C.CYAN)

    def apply_emergency_policy(self, action):
        action_id = action.split(":", 1)[1]
        option = next((x for x in EMERGENCY_POLICIES if x[4] == action_id), None)
        if not option:
            return clr("  ⚠ 비상 정책을 찾을 수 없습니다.", C.RED)

        _key, name, cost, ico, _action_id, _effect, _downside = option
        if self.player.budget < cost:
            return clr(f"  ⚠ 예산 부족! 필요: {cost} / 보유: {self.player.budget}", C.RED)

        self.player.budget -= cost
        self.player.last_action = action_id
        self.used_emergency_actions.add(action_id)

        if action_id == "medical_mobilization":
            self.player.medical_capacity += 28
            self.player.public_trust -= 4
            self.player.policy_fatigue += 12
            for r in self.regions:
                r.hospital_stress = max(0, r.hospital_stress - 0.18)
            detail = "전국 의료 자원을 강제로 재배치했습니다."

        elif action_id == "military_hospitals":
            self.player.medical_capacity += 18
            self.player.supply_stability -= 8
            self.player.public_trust -= 3
            for r in _worst_regions(self.regions, 5):
                r.hospital_stress = max(0, r.hospital_stress - 0.30)
            detail = "군 병원과 임시 중환자 병동을 최악 권역에 열었습니다."

        elif action_id == "rationing":
            self.player.supply_stability += 26
            self.player.public_fear -= 5
            self.player.public_trust -= 2
            self.player.policy_fatigue += 10
            for r in self.regions:
                r.food_stress = max(0, r.food_stress - 0.28)
            detail = "생필품 배급제로 공황구매를 강제로 진정시켰습니다."

        elif action_id == "capital_lockdown":
            targets = _named_regions(self.regions, "서울", "경기", "인천")
            for r in targets:
                r.mobility_modifier *= 0.38
                r.spread_modifier *= 0.55
                r.protest_risk = min(1.0, r.protest_risk + 0.20)
            self.player.public_trust -= 9
            self.player.supply_stability -= 12
            self.player.public_fear += 8
            self.player.policy_fatigue += 22
            detail = "수도권 이동을 사실상 멈췄습니다. 사회적 반발도 함께 커집니다."

        else:
            detail = "비상 정책을 시행했습니다."

        self.player.consecutive_no_action = 0
        self.player.normalize()
        return clr(f"  {ico} 비상 정책: {name} — {detail}", C.RED, C.BOLD)

    def apply_regional_response(self, action):
        region_name = action.split(":", 1)[1]
        region = next((r for r in self.regions if r.name == region_name), None)
        cost = 42
        if not region:
            return clr("  ⚠ 지역을 찾을 수 없습니다.", C.RED)
        if self.player.budget < cost:
            return clr(f"  ⚠ 예산 부족! 필요: {cost} / 보유: {self.player.budget}", C.RED)

        self.player.budget -= cost
        self.player.last_action = "regional_response"
        self.used_regional_regions.add(region.name)
        region.spread_modifier *= 0.55
        region.mobility_modifier *= 0.72
        region.mask_modifier *= 0.78
        region.hospital_stress = max(0, region.hospital_stress - 0.35)
        region.food_stress = max(0, region.food_stress - 0.10)
        self.player.medical_capacity += 3
        self.player.quarantine_capacity += 3
        self.player.supply_stability -= 2
        self.player.public_trust += 2
        self.player.policy_fatigue += 3
        self.player.consecutive_no_action = 0
        self.player.normalize()
        return clr(f"  🎯 지역 집중 대응: {region.name} — 병상·검역·물자를 한 권역에 집중했습니다.", C.CYAN, C.BOLD)

    def add_crisis_from_event(self, event_key):
        data = CRISIS_DEFS.get(event_key)
        if not data:
            return None

        existing = next((c for c in self.active_crises
                         if c["name"] == data["name"]), None)
        if existing:
            existing["turns"] = max(existing["turns"], data["turns"])
            existing["severity"] = min(4, existing["severity"] + 1)
            return f"후폭풍 악화: {existing['name']} 강도 {existing['severity']}"

        crisis = dict(data)
        crisis["source"] = event_key
        self.active_crises.append(crisis)
        return f"후폭풍 경고: {crisis['name']} - {crisis['turns']}턴 안에 막지 않으면 {crisis_impact_text(crisis)}"

    def mitigate_crises(self, action):
        if not self.active_crises:
            return []

        action_types = {
            "supply": {"supply", "ppe"},
            "hospital": {"medical", "elderly"},
            "medical": {"medical", "ppe"},
            "quarantine": {"tracing", "border", "variant"},
            "screening": {"tracing", "variant", "border"},
            "briefing": {"compliance", "vaccine"},
            "mask": {"ppe", "variant"},
            "distance": {"mobility", "tracing"},
            "regional_response": {"medical", "tracing", "supply"},
        }
        response_types = {
            "cluster_lockdown": {"medical", "mobility"},
            "cluster_medical": {"medical", "elderly"},
            "anonymous_testing": {"tracing", "variant"},
            "seoul_trace": {"tracing"},
            "logistics_alt": {"supply"},
            "logistics_quarantine": {"supply", "tracing"},
            "border_shutdown": {"border"},
            "entry_testing": {"border", "tracing"},
            "mask_ration": {"ppe", "supply"},
            "hoarding_crackdown": {"supply", "compliance"},
            "nursing_shield": {"elderly", "medical"},
            "nursing_transfer": {"elderly", "medical"},
            "burnout_shift": {"medical"},
            "burnout_pay": {"medical", "compliance"},
            "variant_testing": {"variant", "tracing"},
            "variant_mask": {"variant", "ppe"},
            "misinfo_experts": {"compliance"},
            "misinfo_platform": {"compliance"},
            "gathering_ban": {"mobility"},
            "gathering_route": {"mobility", "tracing"},
            "pcr_triage": {"tracing"},
            "rapid_tests": {"tracing"},
            "smallbiz_comp": {"compliance"},
            "smallbiz_stagger": {"compliance", "mobility"},
            "new_pathogen_cell": {"medical"},
            "twin_clinic": {"medical"},
            "twin_vaccine": {"medical", "compliance"},
            "trial_data_share": {"vaccine"},
            "trial_bridge": {"vaccine", "tracing"},
            "medical_mobilization": {"medical", "ppe", "elderly"},
            "military_hospitals": {"medical", "elderly"},
            "rationing": {"supply", "ppe", "compliance"},
            "capital_lockdown": {"mobility", "tracing"},
        }

        if action.startswith("event:"):
            target_types = response_types.get(action.split(":", 1)[1], set())
        elif action.startswith("emergency:"):
            target_types = response_types.get(action.split(":", 1)[1], set())
        elif action.startswith("regional:"):
            target_types = {"medical", "tracing"}
        else:
            target_types = action_types.get(action, set())

        messages = []
        for crisis in list(self.active_crises):
            if crisis["type"] in target_types:
                crisis["severity"] -= 1
                crisis["turns"] = max(1, crisis["turns"] - 1)
                if crisis["severity"] <= 0:
                    self.active_crises.remove(crisis)
                    messages.append(f"후폭풍 차단: {crisis['name']}")
                else:
                    messages.append(f"후폭풍 제어: {crisis['name']} - 폭발까지 {crisis['turns']}턴")
        return messages

    def apply_active_crises(self):
        messages = []
        p = self.player

        for crisis in list(self.active_crises):
            sev = crisis["severity"]
            ctype = crisis["type"]

            if ctype == "supply":
                p.supply_stability -= 3 * sev
                for r in self.regions:
                    r.food_stress = min(1.0, r.food_stress + 0.025 * sev)
            elif ctype == "ppe":
                p.medical_capacity -= 2 * sev
                p.supply_stability -= 2 * sev
                self.virus.lethality = min(0.180, self.virus.lethality + 0.0008 * sev)
            elif ctype == "medical":
                p.medical_capacity -= 3 * sev
                for r in _worst_regions(self.regions, 3):
                    r.hospital_stress = min(1.0, r.hospital_stress + 0.035 * sev)
            elif ctype == "elderly":
                for r in sorted(self.regions, key=lambda x: x.elderly_ratio, reverse=True)[:3]:
                    extra = int(r.infected * 0.0018 * sev)
                    r.dead = min(r.population, r.dead + extra)
                    r.infected = max(0, r.infected - extra)
            elif ctype == "tracing":
                p.quarantine_capacity -= 2 * sev
                self.virus.detection_escape = min(0.78, self.virus.detection_escape + 0.010 * sev)
            elif ctype == "border":
                p.quarantine_capacity -= sev
                for r in _named_regions(self.regions, "인천", "부산", "울산", "제주"):
                    spill = int(r.population * 0.0008 * sev)
                    r.infected = min(r.population - r.dead, r.infected + spill)
            elif ctype == "variant":
                self.virus.detection_escape = min(0.78, self.virus.detection_escape + 0.012 * sev)
                self.virus.infectivity = min(0.82, self.virus.infectivity + 0.003 * sev)
            elif ctype == "mobility":
                p.policy_fatigue += 3 * sev
                for r in self.regions:
                    r.mobility_modifier *= 1 + 0.025 * sev
            elif ctype == "compliance":
                p.public_trust -= 2 * sev
                p.policy_fatigue += 4 * sev
            elif ctype == "vaccine":
                p.vaccine_progress = max(0, p.vaccine_progress - sev)
                p.public_fear += sev

            crisis["turns"] -= 1
            if crisis["turns"] == 1:
                messages.append(f"후폭풍 임박: {crisis['name']} - 다음 턴 폭발")

            if crisis["turns"] <= 0:
                self.escalate_or_end_crisis(crisis, messages)
                if crisis in self.active_crises:
                    self.active_crises.remove(crisis)

        p.normalize()
        return messages

    def escalate_or_end_crisis(self, crisis, messages):
        sev = crisis["severity"]
        if sev < 2:
            messages.append(f"후폭풍 자연 진정: {crisis['name']}")
            return

        ctype = crisis["type"]
        if ctype == "supply":
            self.player.supply_stability -= 10
            for r in self.regions:
                r.food_stress = min(1.0, r.food_stress + 0.12)
            messages.append("후폭풍 폭발: 생필품 공황구매가 전국 공급망 붕괴로 번졌습니다.")
        elif ctype in ("medical", "ppe", "elderly"):
            self.player.medical_capacity -= 10
            self.virus.lethality = min(0.180, self.virus.lethality + 0.006)
            messages.append("후폭풍 폭발: 의료진 이탈과 장비 부족이 사망률을 끌어올렸습니다.")
        elif ctype in ("tracing", "border", "variant"):
            self.virus.detection_escape = min(0.78, self.virus.detection_escape + 0.04)
            self.virus.infectivity = min(0.82, self.virus.infectivity + 0.012)
            messages.append("후폭풍 폭발: 은닉 감염이 전국 확산으로 이어졌습니다.")
        elif ctype in ("compliance", "mobility"):
            self.player.public_trust -= 10
            self.player.policy_fatigue += 14
            messages.append("후폭풍 폭발: 정책 순응도 붕괴로 방역 효과가 급락했습니다.")
        elif ctype == "vaccine":
            self.player.vaccine_progress = max(0, self.player.vaccine_progress - 5)
            messages.append("후폭풍 폭발: 해외 백신 일정 지연이 장기화됐습니다.")

    def apply_quarantine_effects(self):
        q = self.player.quarantine_capacity
        if q >= 70:
            for r in self.regions:
                r.spread_modifier *= 0.91
        elif q <= 30:
            for r in self.regions:
                r.spread_modifier *= 1.07

    def apply_medical_effects(self):
        if self.player.medical_capacity >= 75:
            for r in self.regions:
                r.hospital_stress = max(0, r.hospital_stress - 0.07)

    def update_regions(self):
        for r in self.regions:
            r.update(self.virus, self.player)

        if self.virus.avian and random.random() < 0.60:
            target = random.choice(self.regions)
            spill = int(target.population * random.uniform(0.002, 0.006))
            target.infected = min(target.population - target.dead,
                                  target.infected + spill)

        if self.player.public_trust < 28:
            for r in self.regions:
                r.infected = min(r.population - r.dead, int(r.infected * 1.08))

        if self.player.supply_stability < 28:
            for r in self.regions:
                r.food_stress = min(1.0, r.food_stress + 0.12)

    def check_end(self):
        total_dead = sum(r.dead for r in self.regions)
        total_cases = sum(r.cumulative_cases for r in self.regions)
        total_pop = sum(r.population for r in self.regions)
        p = self.player

        if total_dead >= total_pop * 0.50:
            self.end_game("mass_death")
            return True
        if p.vaccine_progress >= 100:
            if p.public_trust >= 25:
                if total_cases >= total_pop * 0.80:
                    self.end_game("tragic_win")
                else:
                    self.end_game("win")
            else:
                self.end_game("timeout_fail")
            return True
        if p.budget <= 0:
            self.end_game("bankrupt")
            return True
        if total_cases >= total_pop * 0.80 and p.supply_stability <= 35:
            self.end_game("economic_collapse")
            return True
        if (p.public_trust <= 5 and p.public_fear >= 85
                and total_cases >= total_pop * 0.70):
            self.end_game("civil_collapse")
            return True
        if p.medical_capacity <= 8 and any(r.hospital_stress >= 0.92 for r in self.regions):
            self.end_game("medical_collapse")
            return True
        if self.get_collapse_risk() >= 100:
            print(clr("\n  🚨 국가 붕괴도가 100%에 도달했습니다! 방역망과 국가 기능이 완전히 마비되었습니다.", C.BOLD, C.BG_RED, C.WHITE))
            self.end_game("collapse")
            return True

        if self.turn >= self.max_turns:
            if p.vaccine_progress >= 85 and total_dead < total_pop * 0.18:
                self.end_game("partial_success")
            else:
                self.end_game("timeout_fail")
            return True

        return False

    def get_collapse_risk(self):
        total_cases = sum(r.cumulative_cases for r in self.regions)
        total_dead = sum(r.dead for r in self.regions)
        total_pop = sum(r.population for r in self.regions)
        worst_stress = max(r.hospital_stress for r in self.regions)

        case_ratio = total_cases / total_pop if total_pop > 0 else 0
        dead_ratio = total_dead / total_pop if total_pop > 0 else 0
        
        economic_risk = case_ratio / 0.80 * 100
        death_risk = dead_ratio / 0.50 * 100
        medical_risk = worst_stress * 80 + max(0, 35 - self.player.medical_capacity)
        supply_risk = max(0, 45 - self.player.supply_stability) * 2.0 + case_ratio * 35
        
        collapse_risk = int(max(economic_risk, death_risk, medical_risk, supply_risk))
        return max(0, min(100, collapse_risk))

    def end_game(self, result):
        total_dead = sum(r.dead for r in self.regions)
        total_inf  = sum(r.infected for r in self.regions)
        total_cases = sum(r.cumulative_cases for r in self.regions)
        total_pop  = sum(r.population for r in self.regions)
        p = self.player

        clear()
        print(clr("═" * 70, C.BOLD))

        if result == "win":
            print(clr("""
    ██╗    ██╗██╗███╗   ██╗
    ██║    ██║██║████╗  ██║
    ██║ █╗ ██║██║██╔██╗ ██║
    ██║███╗██║██║██║╚██╗██║
    ╚███╔███╔╝██║██║ ╚████║
     ╚══╝╚══╝ ╚═╝╚═╝  ╚═══╝""", C.GREEN, C.BOLD))
            print(clr("\n  미국 백신 개발이 완료될 때까지 대한민국은 버텨냈습니다.", C.GREEN))

        elif result not in ("partial_success", "tragic_win"):
            print(clr(r"""
   ██████╗  █████╗ ███╗   ███╗███████╗     ██████╗ ██╗   ██╗███████╗██████╗ 
  ██╔════╝ ██╔══██╗████╗ ████║██╔════╝    ██╔═══██╗██║   ██║██╔════╝██╔══██╗
  ██║  ███╗███████║██╔████╔██║█████╗      ██║   ██║██║   ██║█████╗  ██████╔╝
  ██║   ██║██╔══██║██║╚██╔╝██║██╔══╝      ██║   ██║╚██╗ ██╔╝██╔══╝  ██╔══██╗
  ╚██████╔╝██║  ██║██║ ╚═╝ ██║███████╗    ╚██████╔╝ ╚████╔╝ ███████╗██║  ██║
   ╚═════╝ ╚═╝  ╚═╝╚═╝     ╚═╝╚══════╝     ╚═════╝   ╚═══╝  ╚══════╝╚═╝  ╚═╝
""", C.RED, C.BOLD))

        if result == "bankrupt":
            print(clr("  💸 패배: 국가 방역 예산 고갈 — 재정 붕괴로 대응 불능", C.RED, C.BOLD))
        elif result == "mass_death":
            print(clr("  💀 패배: 국민 절반 이상 사망 — 국가 기능 완전 마비", C.RED, C.BOLD))
        elif result == "economic_collapse":
            print(clr("  📉 패배: 국민 80% 이상 감염 — 경제·물류 체계 전면 붕괴", C.RED, C.BOLD))
        elif result == "civil_collapse":
            print(clr("  🔥 패배: 민심 붕괴 + 사회 혼란 — 방역 거버넌스 완전 붕괴", C.RED, C.BOLD))
        elif result == "medical_collapse":
            print(clr("  🏥 패배: 의료체계 붕괴 — 중환자 방치, 사망 통제 불가", C.RED, C.BOLD))
        elif result == "partial_success":
            print(clr("  ⏳ 부분 성공: 백신 완성 직전까지 버텼지만 피해가 컸습니다", C.YELLOW, C.BOLD))
        elif result == "tragic_win":
            print(clr("  🩸 참혹한 승리: 백신은 도착했지만 이미 국민 대부분이 감염됐습니다", C.YELLOW, C.BOLD))
        elif result == "timeout_fail":
            print(clr("  ⏳ 사실상 실패: 유행 장기화, 누적 피해 심각", C.RED, C.BOLD))
        elif result == "collapse":
            print(clr("  무정부 상태에 빠진 국가를 더 이상 통제할 수 없습니다.", C.RED))
        

        print(clr("\n── 최종 통계 ─────────────────────────────────────", C.BOLD))
        print(f"  전국 누적 감염자: {clr(f'{total_cases:,}명', C.LRED)}"
              f"  ({total_cases/total_pop*100:.2f}% 누적 감염)")
        print(f"  전국 현재 감염자: {clr(f'{total_inf:,}명', C.RED)}")
        print(f"  전국 최종 사망자: {clr(f'{total_dead:,}명', C.RED)}"
              f"  ({total_dead/total_pop*100:.2f}% 인구 사망)")
        print(f"  미국 백신 개발:   {clr(f'{p.vaccine_progress}%', C.SKY)}")
        print(f"  잔여 예산:        {clr(f'{p.budget}억원', C.YELLOW)}")
        print(f"  최종 신뢰도:      {clr(str(p.public_trust), C.GREEN if p.public_trust > 50 else C.RED)}")

        if self.event_log:
            print(clr("\n── 주요 이벤트 로그 ──────────────────────────────", C.BOLD))
            for t, ev in self.event_log:
                print(f"  턴 {t:>2} | {ev}")

        print(clr("\n── 변이 기록 ─────────────────────────────────────", C.BOLD))
        for vh in self.virus.variant_history:
            print(f"  [{vh['type'].upper():<14}] {vh['name']}")

        print(clr("\n" + "═" * 70, C.BOLD))

    def run(self):
        self.intro()

        while True:
            self.turn += 1
            self.advance_date()

            # 1. 바이러스 성장 및 변이
            self.virus.passive_growth(self.turn)
            mutation = None
            mutate_chance = min(0.35 + self.turn * 0.018, 0.80)
            if random.random() < mutate_chance:
                mutation = self.virus.mutate(self.turn, self.player)

            prev_cases = sum(r.cumulative_cases for r in self.regions)
            prev_dead = sum(r.dead for r in self.regions)

            # 2. 랜덤 이벤트: 사건을 먼저 보고 그 턴에 대응한다
            ev_name, ev_key, ev_desc = self.get_random_event()
            event_quote = CRISIS_DEFS.get(ev_key, {}).get("quote") if ev_key else None

            # 3. 화면 표시
            self.show_full_status()

            # 4. 플레이어 행동
            action = self.get_action(event_key=ev_key, event_name=ev_name)
            action_msg = self.apply_player_action(action, ev_key)
            self.action_log.append((self.turn, action))

            # 5. 게임 로직
            crisis_messages = self.mitigate_crises(action)
            crisis_messages.extend(self.apply_active_crises())
            if ev_key:
                if action.startswith("event:"):
                    crisis_messages.append(f"{ev_name} 후폭풍을 긴급 대응으로 차단했습니다.")
                else:
                    crisis_msg = self.add_crisis_from_event(ev_key)
                    if crisis_msg:
                        crisis_messages.append(crisis_msg)

            self.apply_quarantine_effects()
            self.apply_medical_effects()
            self.update_regions()

            # 6. 미국 백신 개발 및 경제/뉴스
            vaccine_gain = self.advance_us_vaccine()
            income = self.player.end_of_turn_economy(self.regions)
            total_cases = sum(r.cumulative_cases for r in self.regions)
            total_dead = sum(r.dead for r in self.regions)
            self.last_new_infected = max(0, total_cases - prev_cases)
            self.last_new_dead = max(0, total_dead - prev_dead)

            clear()
            UI.header(self.turn, self.max_turns, self.year, self.month)
            if action_msg:
                print(clr("\n── 조치 결과 ─────────────────────────────────────", C.BOLD, C.WHITE))
                print(action_msg)
            UI.map_panel(self.regions)
            UI.news_flash(self, mutation=mutation,
                          event_name=ev_name, event_desc=ev_desc,
                          new_infected=self.last_new_infected,
                          new_dead=self.last_new_dead,
                          crisis_messages=crisis_messages,
                          event_quote=event_quote)
            print(clr(f"  🧬 미국 백신 개발: +{vaccine_gain}%p "
                      f"(총 {self.player.vaccine_progress}%)", C.CYAN))
            print(clr(f"  💰 재정: 이번 턴 세입/긴급예산 +{income}억 확보 "
                      f"(총 {self.player.budget}억)", C.YELLOW))

            # 7. 턴 정리
            for r in self.regions:
                r.reset_modifiers()

            # 8. 종료 체크
            if self.check_end():
                break

            input(clr("\n  [ Enter — 다음 턴 진행 ]", C.BOLD, C.GRAY))


if __name__ == "__main__":
    game = Game()
    game.run()
