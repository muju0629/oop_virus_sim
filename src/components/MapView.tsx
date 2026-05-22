import { useMemo, useState } from "react";
import neighborsGeo from "../data/geo/neighbors_geo_simple.json";
import skoreaGeo from "../data/geo/skorea_provinces_geo_simple.json";
import type { GameEvent, Region, RegionId, StoryEnding, StoryPhaseType, Transmission } from "../types/game";

type Coordinate = [number, number];
type Point = { x: number; y: number };
type PolygonCoordinates = Coordinate[][];
type MultiPolygonCoordinates = PolygonCoordinates[];

interface KoreaFeature {
  type: "Feature";
  properties: { code: string; name: string; name_eng: string; base_year: string };
  geometry: { type: "Polygon" | "MultiPolygon"; coordinates: PolygonCoordinates | MultiPolygonCoordinates };
}

interface KoreaGeoJson {
  type: "FeatureCollection";
  features: KoreaFeature[];
}

interface NeighborFeature {
  type: "Feature";
  properties: { name: string; nameKo: string };
  geometry: { type: "Polygon" | "MultiPolygon"; coordinates: PolygonCoordinates | MultiPolygonCoordinates };
}

interface NeighborGeoJson {
  type: "FeatureCollection";
  features: NeighborFeature[];
}

const geoJson = skoreaGeo as KoreaGeoJson;
const neighborGeoJson = neighborsGeo as NeighborGeoJson;
const mapWidth = 760;
const mapHeight = 760;
const mapPadding = 12;
const projectionLatitude = 36.2;

const codeByRegion: Record<RegionId, string> = {
  SE: "11",
  BS: "21",
  DG: "22",
  IC: "23",
  GJ: "24",
  DJ: "25",
  US: "26",
  SJ: "29",
  GG: "31",
  GW: "32",
  CB: "33",
  CN: "34",
  JB: "35",
  JN: "36",
  GB: "37",
  GN: "38",
  JJ: "39",
};

const regionByCode = Object.fromEntries(Object.entries(codeByRegion).map(([regionId, code]) => [code, regionId])) as Record<string, RegionId>;

const shortNames: Record<RegionId, string> = {
  SE: "서울",
  BS: "부산",
  DG: "대구",
  IC: "인천",
  GJ: "광주",
  DJ: "대전",
  US: "울산",
  SJ: "세종",
  GG: "경기",
  GW: "강원",
  CB: "충북",
  CN: "충남",
  JB: "전북",
  JN: "전남",
  GB: "경북",
  GN: "경남",
  JJ: "제주",
};

const labelAnchors: Record<string, { lon: number; lat: number; dx?: number; dy?: number }> = {
  "11": { lon: 126.978, lat: 37.566, dx: -26, dy: -18 },
  "21": { lon: 129.075, lat: 35.18, dx: 24, dy: 12 },
  "22": { lon: 128.601, lat: 35.872, dx: 20, dy: -8 },
  "23": { lon: 126.705, lat: 37.456, dx: -44, dy: 10 },
  "24": { lon: 126.852, lat: 35.16, dx: -22, dy: -8 },
  "25": { lon: 127.385, lat: 36.351, dx: 18, dy: 18 },
  "26": { lon: 129.311, lat: 35.539, dx: 33, dy: 0 },
  "29": { lon: 127.289, lat: 36.48, dx: -28, dy: -14 },
  "31": { lon: 127.15, lat: 37.35, dx: 12, dy: 22 },
  "32": { lon: 128.25, lat: 37.72 },
  "33": { lon: 127.75, lat: 36.82, dx: 12, dy: 2 },
  "34": { lon: 126.85, lat: 36.52, dx: -8, dy: 12 },
  "35": { lon: 127.12, lat: 35.76, dx: -4, dy: 8 },
  "36": { lon: 126.9, lat: 34.82 },
  "37": { lon: 128.72, lat: 36.38 },
  "38": { lon: 128.2, lat: 35.22, dx: -12, dy: 4 },
  "39": { lon: 126.54, lat: 33.38 },
};

const visualBounds = { minLon: 124.6, maxLon: 130.25, minLat: 32.75, maxLat: 38.72 };

const projectRaw = ([lon, lat]: Coordinate) => ({ x: lon * Math.cos((projectionLatitude * Math.PI) / 180), y: lat });
const projectedVisualBounds = {
  min: projectRaw([visualBounds.minLon, visualBounds.minLat]),
  max: projectRaw([visualBounds.maxLon, visualBounds.maxLat]),
};

const project = ([lon, lat]: Coordinate) => {
  const raw = projectRaw([lon, lat]);
  const usableWidth = mapWidth - mapPadding * 2;
  const usableHeight = mapHeight - mapPadding * 2;
  const projectedWidth = projectedVisualBounds.max.x - projectedVisualBounds.min.x;
  const projectedHeight = projectedVisualBounds.max.y - projectedVisualBounds.min.y;
  const scale = Math.min(usableWidth / projectedWidth, usableHeight / projectedHeight);
  const renderedWidth = projectedWidth * scale;
  const renderedHeight = projectedHeight * scale;
  return {
    x: (mapWidth - renderedWidth) / 2 + (raw.x - projectedVisualBounds.min.x) * scale,
    y: (mapHeight - renderedHeight) / 2 + (projectedVisualBounds.max.y - raw.y) * scale,
  };
};

const getFeaturePolygons = (feature: KoreaFeature): PolygonCoordinates[] =>
  feature.geometry.type === "Polygon" ? [feature.geometry.coordinates as PolygonCoordinates] : feature.geometry.coordinates as MultiPolygonCoordinates;

const ringToPath = (ring: Coordinate[]) =>
  ring.map((coordinate, index) => {
    const point = project(coordinate);
    return `${index === 0 ? "M" : "L"} ${point.x.toFixed(2)} ${point.y.toFixed(2)}`;
  }).join(" ");

const featureToPath = (feature: KoreaFeature) => getFeaturePolygons(feature).map((polygon) => `${polygon.map(ringToPath).join(" ")} Z`).join(" ");
const neighborFeatureToPath = (feature: NeighborFeature) => getFeaturePolygons(feature as unknown as KoreaFeature).map((polygon) => `${polygon.map(ringToPath).join(" ")} Z`).join(" ");

const neighborLabelAnchors: Record<string, Coordinate> = {
  China: [124.95, 37.25],
  "North Korea": [127.7, 38.5],
  Russia: [130.02, 38.43],
  Japan: [129.85, 34.42],
};

const projectedFeatures = [...geoJson.features]
  .sort((a, b) => a.properties.code.localeCompare(b.properties.code))
  .map((feature) => ({ feature, path: featureToPath(feature) }));

const projectedNeighborCountries = neighborGeoJson.features.map((feature) => ({
  feature,
  path: neighborFeatureToPath(feature),
  labelPoint: project(neighborLabelAnchors[feature.properties.name]),
}));

const getIntensityClass = (region: Region) => {
  const rate = region.infected / Math.max(1, region.population - region.dead);
  if (rate > 0.16) return "level-5";
  if (rate > 0.075) return "level-4";
  if (rate > 0.028) return "level-3";
  if (rate > 0.006) return "level-2";
  if (rate > 0) return "level-1";
  return "level-0";
};

const getRegionPoint = (regionId: RegionId) => {
  const anchor = labelAnchors[codeByRegion[regionId]];
  return project([anchor.lon, anchor.lat]);
};

const getArrowPath = (transmission: Transmission, index: number) => {
  const from = getRegionPoint(transmission.fromRegionId);
  const to = getRegionPoint(transmission.toRegionId);
  const midX = (from.x + to.x) / 2;
  const midY = (from.y + to.y) / 2;
  const dx = to.x - from.x;
  const dy = to.y - from.y;
  const length = Math.max(1, Math.hypot(dx, dy));
  const curve = 28 + (index % 3) * 10;
  return `M ${from.x} ${from.y} Q ${midX + (-dy / length) * curve} ${midY + (dx / length) * curve} ${to.x} ${to.y}`;
};

const getSupplyPath = (toRegionId: RegionId, index: number) => {
  const from = getRegionPoint("SE");
  const to = getRegionPoint(toRegionId);
  const midX = (from.x + to.x) / 2;
  const midY = (from.y + to.y) / 2;
  const dx = to.x - from.x;
  const dy = to.y - from.y;
  const length = Math.max(1, Math.hypot(dx, dy));
  const curve = 18 + (index % 5) * 8;
  return `M ${from.x} ${from.y} Q ${midX + (-dy / length) * curve} ${midY + (dx / length) * curve} ${to.x} ${to.y}`;
};

const getQuadraticPoint = (start: Point, control: Point, end: Point, ratio: number) => {
  const inverse = 1 - ratio;
  return {
    x: inverse * inverse * start.x + 2 * inverse * ratio * control.x + ratio * ratio * end.x,
    y: inverse * inverse * start.y + 2 * inverse * ratio * control.y + ratio * ratio * end.y,
  };
};

const getQuadraticAngle = (start: Point, control: Point, end: Point, ratio: number) => {
  const inverse = 1 - ratio;
  const dx = 2 * inverse * (control.x - start.x) + 2 * ratio * (end.x - control.x);
  const dy = 2 * inverse * (control.y - start.y) + 2 * ratio * (end.y - control.y);
  return (Math.atan2(dy, dx) * 180) / Math.PI;
};

const format = new Intl.NumberFormat("ko-KR");

interface MapViewProps {
  state: {
    regions: Region[];
    changedRegionIds: RegionId[];
    eventRegionIds: RegionId[];
    transmissions: Transmission[];
    log: GameEvent[];
    selectedRegionId: RegionId;
    phase?: string;
    ending?: StoryEnding | null;
    decisions?: unknown[];
  };
  phaseTicker: string;
  phaseType: StoryPhaseType;
  vaccineProgress: number;
  onSelect: (id: RegionId) => void;
}

export function MapView({ state, phaseTicker, phaseType, vaccineProgress, onSelect }: MapViewProps) {
  const [hoveredRegionId, setHoveredRegionId] = useState<RegionId | null>(null);
  const regionById = useMemo(() => new Map(state.regions.map((region) => [region.id, region])), [state.regions]);
  const changed = new Set(state.changedRegionIds);
  const eventRegions = new Set(state.eventRegionIds);
  const tickerText = phaseTicker;
  const hoveredRegion = hoveredRegionId ? regionById.get(hoveredRegionId) : null;
  const hoveredPoint = hoveredRegion ? getRegionPoint(hoveredRegion.id) : null;
  const showInitialDarkMap = state.phase === "decision" && (state.decisions?.length ?? 0) === 0;
  const showFinalVaccineEffect = Boolean(state.ending);
  const showEventMarkers = phaseType !== "ending" && !showFinalVaccineEffect;
  const vaccineSupplyRegionIds = state.regions.map((region) => region.id).filter((id) => id !== "SE");
  const seoulPoint = getRegionPoint("SE");
  const vaccineStart = { x: 665, y: -185 };
  const vaccineControl = { x: 940, y: 125 };
  const vaccineEntryRatio = 0.72;
  const vaccineVisibleRatio = Math.max(0, Math.min(1, (vaccineProgress - 80) / 20));
  const vaccinePathRatio = vaccineEntryRatio + vaccineVisibleRatio * (1 - vaccineEntryRatio);
  const vaccinePoint = getQuadraticPoint(vaccineStart, vaccineControl, seoulPoint, vaccinePathRatio);
  const vaccineAngle = getQuadraticAngle(vaccineStart, vaccineControl, seoulPoint, vaccinePathRatio);

  const handleRegionClick = (id: RegionId) => {
    onSelect(id);
  };

  return (
    <section className="map-panel">
      <div className="panel-heading">
        <div>
          <p className="eyebrow">전국 감시망</p>
          <h2>대한민국 예상 감염 전파 지도</h2>
        </div>
        <div className="legend spectrum-legend" aria-label="감염 밀도 색상 범례">
          <span>감염 밀도</span>
          <div>
            <small>낮음</small>
            <i />
            <small>높음</small>
          </div>
        </div>
      </div>

      <div className="news-ticker">
        <span>{tickerText}</span>
      </div>

      <svg
        className="korea-map geo-map"
        viewBox={`0 0 ${mapWidth} ${mapHeight}`}
        role="img"
        aria-label="대한민국 시도별 감염 전파 지도"
      >
        <defs>
          <marker id="arrowHead" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto">
            <path d="M 0 0 L 6 3 L 0 6 z" className="transmission-arrow-head" />
          </marker>
          <clipPath id="landClip">
            {projectedFeatures.map(({ feature, path }) => (
              <path key={`${feature.properties.code}-clip`} d={path} />
            ))}
          </clipPath>
        </defs>

        <g className="map-zoom-layer">
          <g className="neighbor-lands" aria-hidden="true">
            {projectedNeighborCountries.map((country) => (
              <g key={country.feature.properties.name}>
                <path d={country.path} />
                <text x={country.labelPoint.x} y={country.labelPoint.y}>{country.feature.properties.nameKo}</text>
              </g>
            ))}
          </g>

          {projectedFeatures.map(({ feature, path }) => {
            const regionId = regionByCode[feature.properties.code];
            const region = regionById.get(regionId);
            if (!region) return null;
            return (
              <path
                key={feature.properties.code}
                className={`map-region-shape ${showInitialDarkMap || showFinalVaccineEffect ? "level-0" : getIntensityClass(region)} ${state.selectedRegionId === region.id ? "selected" : ""} ${changed.has(region.id) && !showFinalVaccineEffect ? "pulse" : ""}`}
                d={path}
                onClick={() => handleRegionClick(region.id)}
                onMouseEnter={() => setHoveredRegionId(region.id)}
                onMouseLeave={() => setHoveredRegionId(null)}
              />
            );
          })}

          {!showFinalVaccineEffect && state.transmissions.map((transmission, index) => (
            <path key={`${transmission.fromRegionId}-${transmission.toRegionId}-${index}`} className="transmission-arrow" d={getArrowPath(transmission, index)} markerEnd="url(#arrowHead)" />
          ))}

          {!showFinalVaccineEffect && (
          <g className="vaccine-route">
            <path d={`M ${vaccineStart.x} ${vaccineStart.y} Q ${vaccineControl.x} ${vaccineControl.y} ${seoulPoint.x} ${seoulPoint.y}`} />
            <circle cx={seoulPoint.x} cy={seoulPoint.y} r="8" />
            <g className={`vaccine-plane ${vaccineProgress < 80 ? "hidden" : ""}`} transform={`translate(${vaccinePoint.x} ${vaccinePoint.y}) rotate(${vaccineAngle})`}>
              <path d="M 18 0 C 8 -5 -8 -5 -18 -2 L -18 2 C -8 5 8 5 18 0 Z M 0 -3 L -8 -16 L -3 -16 L 8 -3 Z M 0 3 L -8 16 L -3 16 L 8 3 Z M -12 -2 L -20 -8 L -18 -2 Z M -12 2 L -20 8 L -18 2 Z" />
            </g>
          </g>
          )}

          {showFinalVaccineEffect && (
            <g className="vaccine-supply-network">
              <circle className="vaccine-supply-hub" cx={seoulPoint.x} cy={seoulPoint.y} r="13" />
              {vaccineSupplyRegionIds.map((regionId, index) => (
                <path
                  key={`vaccine-supply-${regionId}`}
                  className="vaccine-supply-line"
                  style={{ animationDelay: `${index * 80}ms` }}
                  d={getSupplyPath(regionId, index)}
                />
              ))}
            </g>
          )}

          {showEventMarkers && state.eventRegionIds.map((regionId) => {
            const point = getRegionPoint(regionId);
            const region = regionById.get(regionId);
            return (
              <g key={regionId} className="event-marker" onClick={() => handleRegionClick(regionId)}>
                <title>{region ? `${region.name} ${format.format(region.lastNewCases || region.infected)}명 전염 보고` : "전염 보고"}</title>
                <circle className="event-ring" cx={point.x} cy={point.y} r="30" />
                <circle className="event-dot" cx={point.x} cy={point.y} r="15" />
                <text className="event-bang" x={point.x} y={point.y + 7} textAnchor="middle">!</text>
              </g>
            );
          })}

          {state.regions.map((region) => {
            const anchor = labelAnchors[codeByRegion[region.id]];
            const point = project([anchor.lon, anchor.lat]);
            return (
              <text key={`${region.id}-label`} className={`map-label ${eventRegions.has(region.id) ? "event" : ""}`} x={point.x + (anchor.dx ?? 0)} y={point.y + (anchor.dy ?? 0)} onClick={() => handleRegionClick(region.id)}>
                {shortNames[region.id]}
              </text>
            );
          })}

          {hoveredRegion && hoveredPoint && (
            <g className="region-hover-card" transform={`translate(${Math.min(hoveredPoint.x + 22, mapWidth - 230)} ${Math.max(hoveredPoint.y - 78, 16)})`}>
              <rect width="210" height="116" rx="8" />
              <text className="hover-title" x="14" y="25">{hoveredRegion.name}</text>
              <text x="14" y="52">감염 추정 {format.format(hoveredRegion.infected)}명</text>
              <text x="14" y="75">신규 {format.format(hoveredRegion.lastNewCases)}명</text>
              <text x="14" y="98">사망 {format.format(hoveredRegion.dead)}명</text>
            </g>
          )}
        </g>
      </svg>
    </section>
  );
}
