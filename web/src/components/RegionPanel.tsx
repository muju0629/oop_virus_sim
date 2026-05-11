import type { GameState } from "../types/game";

const format = new Intl.NumberFormat("ko-KR");

export function RegionPanel({ state }: { state: GameState }) {
  const region = state.regions.find((item) => item.id === state.selectedRegionId) ?? state.regions[0];
  const ratio = (region.infected / region.population) * 100;
  return (
    <section className="region-panel">
      <div className="panel-heading">
        <div>
          <p className="eyebrow">Selected region</p>
          <h2>{region.name}</h2>
        </div>
        <span className="risk-pill">{ratio.toFixed(2)}%</span>
      </div>
      <div className="region-stats">
        <p><span>현재 감염</span><strong>{format.format(region.infected)}명</strong></p>
        <p><span>회복</span><strong>{format.format(region.recovered)}명</strong></p>
        <p><span>사망</span><strong>{format.format(region.dead)}명</strong></p>
        <p><span>병상 부담</span><strong>{Math.round(region.hospitalStress * 100)}%</strong></p>
        <p><span>공급 스트레스</span><strong>{Math.round(region.supplyStress * 100)}%</strong></p>
        <p><span>인구</span><strong>{format.format(region.population)}명</strong></p>
      </div>
    </section>
  );
}
