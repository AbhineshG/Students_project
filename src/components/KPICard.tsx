interface KPICardProps {
  title: string;
  value: string;
}

export function KPICard({ title, value }: KPICardProps) {
  return (
    <div className="dashboard-card kpi-card">
      <h3 className="card-title">{title}</h3>
      <div className="kpi-value">{value}</div>
    </div>
  );
}
