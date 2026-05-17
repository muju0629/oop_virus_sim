import type { Region, RegionId } from "../types/game";

interface RegionSeed {
  id: RegionId;
  name: string;
  population: number;
  density: number;
  elderlyRatio: number;
  transitHub?: boolean;
  border?: boolean;
  x: number;
  y: number;
  path: string;
}

export const regionSeeds: RegionSeed[] = [
  { id: "IC", name: "인천", population: 3000000, density: 0.2, elderlyRatio: 0.15, border: true, x: 21, y: 25, path: "M11 22 L24 16 L31 24 L26 35 L13 34 Z" },
  { id: "SE", name: "서울", population: 9400000, density: 0.42, elderlyRatio: 0.16, transitHub: true, x: 35, y: 24, path: "M29 18 L42 17 L47 27 L39 34 L29 30 Z" },
  { id: "GG", name: "경기", population: 13600000, density: 0.28, elderlyRatio: 0.15, transitHub: true, x: 36, y: 34, path: "M24 13 L50 12 L59 28 L52 47 L31 51 L18 40 L26 31 L21 22 Z M30 18 L29 30 L39 34 L47 27 L42 17 Z" },
  { id: "GW", name: "강원", population: 1530000, density: 0.06, elderlyRatio: 0.23, x: 68, y: 24, path: "M50 8 L78 10 L91 30 L82 48 L58 45 L50 29 Z" },
  { id: "CB", name: "충북", population: 1600000, density: 0.08, elderlyRatio: 0.2, x: 52, y: 51, path: "M44 42 L59 41 L66 57 L56 69 L42 62 Z" },
  { id: "CN", name: "충남", population: 2130000, density: 0.09, elderlyRatio: 0.22, x: 30, y: 56, path: "M17 46 L43 47 L42 65 L31 77 L13 68 L11 55 Z" },
  { id: "SJ", name: "세종", population: 390000, density: 0.12, elderlyRatio: 0.11, x: 40, y: 55, path: "M36 51 L44 51 L45 59 L37 60 Z" },
  { id: "DJ", name: "대전", population: 1450000, density: 0.16, elderlyRatio: 0.16, transitHub: true, x: 42, y: 65, path: "M37 61 L47 61 L49 70 L39 73 L34 67 Z" },
  { id: "GB", name: "경북", population: 2550000, density: 0.1, elderlyRatio: 0.27, x: 68, y: 64, path: "M61 45 L83 47 L91 68 L78 89 L59 84 L55 69 L66 57 Z" },
  { id: "DG", name: "대구", population: 2360000, density: 0.18, elderlyRatio: 0.2, transitHub: true, x: 64, y: 75, path: "M58 69 L70 68 L75 78 L67 86 L57 81 Z" },
  { id: "JB", name: "전북", population: 1760000, density: 0.08, elderlyRatio: 0.25, x: 35, y: 80, path: "M23 73 L49 70 L55 87 L41 99 L20 93 L15 82 Z" },
  { id: "JN", name: "전남", population: 1800000, density: 0.07, elderlyRatio: 0.26, x: 28, y: 108, path: "M15 93 L43 98 L50 118 L35 137 L13 130 L6 112 Z" },
  { id: "GJ", name: "광주", population: 1430000, density: 0.18, elderlyRatio: 0.16, transitHub: true, x: 31, y: 107, path: "M25 101 L37 102 L39 112 L29 117 L22 110 Z" },
  { id: "GN", name: "경남", population: 3260000, density: 0.13, elderlyRatio: 0.2, x: 58, y: 101, path: "M50 86 L77 88 L82 108 L66 125 L45 118 L41 99 Z" },
  { id: "US", name: "울산", population: 1100000, density: 0.17, elderlyRatio: 0.15, border: true, x: 84, y: 93, path: "M78 85 L90 84 L94 96 L83 105 L78 98 Z" },
  { id: "BS", name: "부산", population: 3300000, density: 0.24, elderlyRatio: 0.21, border: true, x: 78, y: 113, path: "M70 105 L86 104 L91 118 L78 130 L67 121 Z" },
  { id: "JJ", name: "제주", population: 680000, density: 0.09, elderlyRatio: 0.17, border: true, x: 37, y: 153, path: "M22 149 C29 141 45 141 55 149 C49 159 32 163 20 157 Z" },
];

export function createRegions(): Region[] {
  return regionSeeds.map((region) => {
    const initialInfected: Partial<Record<RegionId, number>> = {
      IC: 3200,
      SE: 5400,
    };
    return {
      id: region.id,
      name: region.name,
      population: region.population,
      density: region.density,
      elderlyRatio: region.elderlyRatio,
      transitHub: region.transitHub,
      border: region.border,
      infected: initialInfected[region.id] ?? 0,
      recovered: 0,
      dead: 0,
      hospitalStress: 0,
      supplyStress: 0,
      protestRisk: 0,
      spreadModifier: 1,
      maskModifier: 1,
      mobilityModifier: 1,
      lastNewCases: 0,
      lastNewDeaths: 0,
    };
  });
}

export function getRegionPoint(id: RegionId) {
  return regionSeeds.find((region) => region.id === id) ?? regionSeeds[0];
}

export function getRegionSeed(id: RegionId) {
  return regionSeeds.find((region) => region.id === id) ?? regionSeeds[0];
}
