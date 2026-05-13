interface MetricProps {
  label: string;
  value: string;
  tone?: "default" | "good" | "warn" | "bad";
  progress?: number;
}

export function Metric({ label, value, tone = "default", progress }: MetricProps) {
  return (
    <div className={`metric ${tone}`}>
      <span>{label}</span>
      <strong>{value}</strong>
      {progress !== undefined && (
        <div className="meter">
          <i style={{ width: `${Math.max(0, Math.min(100, progress))}%` }} />
        </div>
      )}
    </div>
  );
}
