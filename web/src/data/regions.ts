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
}

export const regionSeeds: RegionSeed[] = [
  { id: "SE", name: "서울", population: 9400000, density: 0.42, elderlyRatio: 0.16, transitHub: true, x: 35, y: 20 },
  { id: "GG", name: "경기", population: 13600000, density: 0.28, elderlyRatio: 0.15, transitHub: true, x: 34, y: 28 },
  { id: "IC", name: "인천", population: 3000000, density: 0.2, elderlyRatio: 0.15, border: true, x: 23, y: 27 },
  { id: "GW", name: "강원", population: 1530000, density: 0.06, elderlyRatio: 0.23, x: 58, y: 17 },
  { id: "CB", name: "충북", population: 1600000, density: 0.08, elderlyRatio: 0.2, x: 50, y: 40 },
  { id: "CN", name: "충남", population: 2130000, density: 0.09, elderlyRatio: 0.22, x: 31, y: 47 },
  { id: "SJ", name: "세종", population: 390000, density: 0.12, elderlyRatio: 0.11, x: 39, y: 44 },
  { id: "DJ", name: "대전", population: 1450000, density: 0.16, elderlyRatio: 0.16, transitHub: true, x: 41, y: 51 },
  { id: "GB", name: "경북", population: 2550000, density: 0.1, elderlyRatio: 0.27, x: 64, y: 52 },
  { id: "DG", name: "대구", population: 2360000, density: 0.18, elderlyRatio: 0.2, transitHub: true, x: 59, y: 65 },
  { id: "JB", name: "전북", population: 1760000, density: 0.08, elderlyRatio: 0.25, x: 39, y: 66 },
  { id: "JN", name: "전남", population: 1800000, density: 0.07, elderlyRatio: 0.26, x: 34, y: 82 },
  { id: "GJ", name: "광주", population: 1430000, density: 0.18, elderlyRatio: 0.16, transitHub: true, x: 37, y: 78 },
  { id: "GN", name: "경남", population: 3260000, density: 0.13, elderlyRatio: 0.2, x: 55, y: 79 },
  { id: "BS", name: "부산", population: 3300000, density: 0.24, elderlyRatio: 0.21, border: true, x: 69, y: 82 },
  { id: "US", name: "울산", population: 1100000, density: 0.17, elderlyRatio: 0.15, border: true, x: 72, y: 72 },
  { id: "JJ", name: "제주", population: 680000, density: 0.09, elderlyRatio: 0.17, border: true, x: 39, y: 112 },
];

export function createRegions(): Region[] {
  return regionSeeds.map((region, index) => {
    const base = region.transitHub || region.border ? 1600 + index * 73 : 700 + index * 39;
    return {
      id: region.id,
      name: region.name,
      population: region.population,
      density: region.density,
      elderlyRatio: region.elderlyRatio,
      transitHub: region.transitHub,
      border: region.border,
      infected: base,
      recovered: 0,
      dead: 0,
      hospitalStress: 0,
      supplyStress: 0,
      protestRisk: 0,
      spreadModifier: 1,
      maskModifier: 1,
      mobilityModifier: 1,
    };
  });
}

export function getRegionPoint(id: RegionId) {
  return regionSeeds.find((region) => region.id === id) ?? regionSeeds[0];
}
