import { useMemo } from "react";
import skoreaGeo from "../data/geo/skorea_provinces_geo_simple.json";
import type { GameEvent, GameState, Region, RegionId, Transmission } from "../types/game";

type Coordinate = [number, number];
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

const geoJson = skoreaGeo as KoreaGeoJson;
const mapWidth = 760;
const mapHeight = 760;
const mapPadding = -28;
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

const visualBounds = { minLon: 124.6, maxLon: 130.25, minLat: 33.05, maxLat: 38.72 };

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

const projectedFeatures = [...geoJson.features]
  .sort((a, b) => a.properties.code.localeCompare(b.properties.code))
  .map((feature) => ({ feature, path: featureToPath(feature) }));

const getIntensityClass = (region: Region) => {
  const rate = region.infected / Math.max(1, region.population - region.dead);
  if (rate > 0.12) return "level-5";
  if (rate > 0.05) return "level-4";
  if (rate > 0.015) return "level-3";
  if (rate > 0.003) return "level-2";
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

const breakingFallback = "뉴스 속보 · 인천공항 입국 동선과 서울 행사장 접촉망 역학조사 진행 중";
const toBreakingLine = (event: GameEvent) =>
  `뉴스 속보 · ${event.title.replace("뉴스 속보: ", "")} 발생 중 · ${event.description}`;

interface MapViewProps {
  state: GameState;
  onSelect: (id: RegionId) => void;
}

export function MapView({ state, onSelect }: MapViewProps) {
  const regionById = useMemo(() => new Map(state.regions.map((region) => [region.id, region])), [state.regions]);
  const changed = new Set(state.changedRegionIds);
  const eventRegions = new Set(state.eventRegionIds);
  const tickerText = state.log.filter((event) => event.title.startsWith("뉴스 속보")).slice(0, 4).map(toBreakingLine).join("     ") || breakingFallback;

  return (
    <section className="map-panel">
      <div className="panel-heading">
        <div>
          <p className="eyebrow">Regional command</p>
          <h2>대한민국 감염 전파 지도</h2>
        </div>
        <div className="legend">
          <span className="dot calm" /> 안정
          <span className="dot danger" /> 확산
          <span className="dot critical" /> 이벤트
        </div>
      </div>

      <div className="news-ticker">
        <span>{tickerText}</span>
      </div>

      <svg className="korea-map geo-map" viewBox={`0 0 ${mapWidth} ${mapHeight}`} role="img" aria-label="대한민국 시도별 감염 전파 지도">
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

        {projectedFeatures.map(({ feature, path }) => {
          const regionId = regionByCode[feature.properties.code];
          const region = regionById.get(regionId);
          if (!region) return null;
          return (
            <path
              key={feature.properties.code}
              className={`map-region-shape ${getIntensityClass(region)} ${state.selectedRegionId === region.id ? "selected" : ""} ${changed.has(region.id) ? "pulse" : ""}`}
              d={path}
              onClick={() => onSelect(region.id)}
            />
          );
        })}

        {state.transmissions.map((transmission, index) => (
          <path key={`${transmission.fromRegionId}-${transmission.toRegionId}-${index}`} className="transmission-arrow" d={getArrowPath(transmission, index)} markerEnd="url(#arrowHead)" />
        ))}

        {state.changedRegionIds.slice(0, 8).map((regionId) => {
          const point = getRegionPoint(regionId);
          return <circle key={`${regionId}-control`} className="control-ring" cx={point.x} cy={point.y} r="23" />;
        })}

        {state.eventRegionIds.map((regionId) => {
          const point = getRegionPoint(regionId);
          return (
            <g key={regionId} className="event-marker" onClick={() => onSelect(regionId)}>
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
            <text key={`${region.id}-label`} className={`map-label ${eventRegions.has(region.id) ? "event" : ""}`} x={point.x + (anchor.dx ?? 0)} y={point.y + (anchor.dy ?? 0)} onClick={() => onSelect(region.id)}>
              {shortNames[region.id]}
            </text>
          );
        })}
      </svg>
    </section>
  );
}
