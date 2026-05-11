import { getRegionPoint, regionSeeds } from "../data/regions";
import type { GameState, Region, RegionId } from "../types/game";

function regionClass(region: Region) {
  const ratio = region.infected / region.population;
  if (ratio > 0.12) return "region critical";
  if (ratio > 0.05) return "region severe";
  if (ratio > 0.015) return "region danger";
  if (ratio > 0.003) return "region watch";
  return "region calm";
}

interface MapViewProps {
  state: GameState;
  onSelect: (id: RegionId) => void;
}

export function MapView({ state, onSelect }: MapViewProps) {
  return (
    <section className="map-panel">
      <div className="panel-heading">
        <div>
          <p className="eyebrow">Regional command</p>
          <h2>대한민국 감염 현황</h2>
        </div>
        <div className="legend">
          <span className="dot calm" /> 안정
          <span className="dot danger" /> 확산
          <span className="dot critical" /> 붕괴
        </div>
      </div>
      <svg className="korea-map" viewBox="0 0 100 125" role="img" aria-label="대한민국 지역별 감염 현황">
        <path className="map-shape" d="M51 5 L68 13 L77 31 L73 47 L82 66 L72 84 L56 91 L45 103 L30 96 L20 82 L27 64 L18 48 L26 30 L39 21 Z" />
        {state.regions.map((region) => {
          const point = getRegionPoint(region.id);
          const selected = state.selectedRegionId === region.id;
          const radius = region.id === "JJ" ? 4.5 : Math.max(4.2, Math.min(8.5, Math.sqrt(region.population) / 470));
          return (
            <g key={region.id} className={selected ? "selected-node" : undefined}>
              <circle
                className={regionClass(region)}
                cx={point.x}
                cy={point.y}
                r={radius}
                onClick={() => onSelect(region.id)}
              />
              <text x={point.x} y={point.y + 1.5} textAnchor="middle">
                {region.name}
              </text>
            </g>
          );
        })}
        {regionSeeds.filter((region) => region.id !== "JJ").map((from, index) => {
          const to = regionSeeds[(index + 5) % 16];
          if (!to || from.id === to.id) return null;
          return <line key={`${from.id}-${to.id}`} className="route-line" x1={from.x} y1={from.y} x2={to.x} y2={to.y} />;
        })}
      </svg>
    </section>
  );
}
