import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  FunnelChart,
  Funnel,
  LabelList,
} from 'recharts';
import type { Opportunity } from '../types';
import {
  getTotalOpportunityCount,
  getTotalRevenue,
  getTotalFactoredRevenue,
  countByPartnerAndSize,
  countByPartnerAndStage,
  countByRegion,
  countByMonthAndStage,
  countByRegionAndSize,
  countBySalesStage,
  avgRevenueByPartnerAndSize,
  revenueByStageAndPartner,
  factoredRevenueBySize,
  formatCurrency,
} from '../data/aggregations';
import { CHART_COLORS } from '../theme';
import { DashboardCard } from './DashboardCard';
import { KPICard } from './KPICard';

interface DashboardProps {
  data: Opportunity[];
}

const formatMillions = (v: number) => `$${(v / 1_000_000).toFixed(0)}M`;
const formatBillions = (v: number) => `$${(v / 1_000_000_000).toFixed(1)}bn`;

export function Dashboard({ data }: DashboardProps) {
  const partnerSizeData = countByPartnerAndSize(data);
  const partnerStageData = countByPartnerAndStage(data);
  const regionData = countByRegion(data);
  const monthStageData = countByMonthAndStage(data);
  const regionSizeData = countByRegionAndSize(data);
  const funnelData = countBySalesStage(data);
  const avgRevenueData = avgRevenueByPartnerAndSize(data);
  const revenueStageData = revenueByStageAndPartner(data);
  const factoredBySize = factoredRevenueBySize(data);

  const totalRevenue = getTotalRevenue(data);
  const totalFactored = getTotalFactoredRevenue(data);

  return (
    <div className="dashboard-grid">
      <KPICard title="Opportunity Count" value={String(getTotalOpportunityCount(data))} />

      <DashboardCard title="Opportunity Count by Partner Driven, Opportunity Size">
        <ResponsiveContainer width="100%" height={180}>
          <BarChart data={partnerSizeData} margin={{ top: 8, right: 8, left: -20, bottom: 0 }}>
            <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#E8ECF0" />
            <XAxis dataKey="partner" tick={{ fontSize: 11 }} />
            <YAxis tick={{ fontSize: 11 }} />
            <Tooltip />
            <Legend wrapperStyle={{ fontSize: 11 }} />
            <Bar dataKey="Small" fill={CHART_COLORS.Small} />
            <Bar dataKey="Medium" fill={CHART_COLORS.Medium} />
            <Bar dataKey="Large" fill={CHART_COLORS.Large} />
          </BarChart>
        </ResponsiveContainer>
      </DashboardCard>

      <DashboardCard title="Opportunity Count by Partner Driven, Sales Stage">
        <ResponsiveContainer width="100%" height={180}>
          <BarChart data={partnerStageData} margin={{ top: 8, right: 8, left: -20, bottom: 0 }}>
            <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#E8ECF0" />
            <XAxis dataKey="partner" tick={{ fontSize: 11 }} />
            <YAxis tick={{ fontSize: 11 }} />
            <Tooltip />
            <Legend wrapperStyle={{ fontSize: 11 }} />
            <Bar dataKey="Lead" fill={CHART_COLORS.Lead} />
            <Bar dataKey="Qualify" fill={CHART_COLORS.Qualify} />
            <Bar dataKey="Solution" fill={CHART_COLORS.Solution} />
          </BarChart>
        </ResponsiveContainer>
      </DashboardCard>

      <DashboardCard title="Opportunity Count by Region">
        <ResponsiveContainer width="100%" height={180}>
          <PieChart>
            <Pie
              data={regionData}
              dataKey="value"
              nameKey="name"
              cx="50%"
              cy="50%"
              outerRadius={70}
              label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
              labelLine={false}
            >
              {regionData.map((entry) => (
                <Cell key={entry.name} fill={CHART_COLORS[entry.name as keyof typeof CHART_COLORS]} />
              ))}
            </Pie>
            <Tooltip />
            <Legend wrapperStyle={{ fontSize: 11 }} />
          </PieChart>
        </ResponsiveContainer>
      </DashboardCard>

      <KPICard title="Revenue" value={formatCurrency(totalRevenue, true)} />

      <DashboardCard title="Opportunity Count by Month, Sales Stage" className="span-2">
        <ResponsiveContainer width="100%" height={200}>
          <BarChart data={monthStageData} margin={{ top: 8, right: 8, left: -10, bottom: 0 }}>
            <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#E8ECF0" />
            <XAxis dataKey="month" tick={{ fontSize: 10 }} />
            <YAxis tickFormatter={(v) => `${v}%`} tick={{ fontSize: 11 }} domain={[0, 100]} />
            <Tooltip formatter={(v: number) => `${v.toFixed(1)}%`} />
            <Legend wrapperStyle={{ fontSize: 11 }} />
            <Bar dataKey="Lead" stackId="a" fill={CHART_COLORS.Lead} />
            <Bar dataKey="Qualify" stackId="a" fill={CHART_COLORS.Qualify} />
            <Bar dataKey="Solution" stackId="a" fill={CHART_COLORS.Solution} />
            <Bar dataKey="Proposal" stackId="a" fill={CHART_COLORS.Proposal} />
            <Bar dataKey="Finalize" stackId="a" fill={CHART_COLORS.Finalize} />
          </BarChart>
        </ResponsiveContainer>
      </DashboardCard>

      <DashboardCard title="Opportunity Count by Region, Opportunity Size">
        <ResponsiveContainer width="100%" height={200}>
          <BarChart
            data={regionSizeData}
            layout="vertical"
            margin={{ top: 8, right: 16, left: 8, bottom: 0 }}
          >
            <CartesianGrid strokeDasharray="3 3" horizontal={false} stroke="#E8ECF0" />
            <XAxis type="number" tick={{ fontSize: 11 }} />
            <YAxis type="category" dataKey="region" tick={{ fontSize: 11 }} width={50} />
            <Tooltip />
            <Legend wrapperStyle={{ fontSize: 11 }} />
            <Bar dataKey="Small" fill={CHART_COLORS.Small} />
            <Bar dataKey="Medium" fill={CHART_COLORS.Medium} />
            <Bar dataKey="Large" fill={CHART_COLORS.Large} />
          </BarChart>
        </ResponsiveContainer>
      </DashboardCard>

      <DashboardCard title="Opportunity Count by Sales Stage">
        <ResponsiveContainer width="100%" height={200}>
          <FunnelChart>
            <Tooltip />
            <Funnel dataKey="count" data={funnelData} isAnimationActive>
              <LabelList
                position="right"
                fill="#2D3740"
                stroke="none"
                dataKey="stage"
                fontSize={11}
              />
              <LabelList
                position="center"
                fill="#fff"
                stroke="none"
                dataKey="percentage"
                formatter={(v: number) => `${v.toFixed(0)}%`}
                fontSize={10}
              />
              {funnelData.map((entry, index) => (
                <Cell
                  key={entry.stage}
                  fill={
                    [
                      CHART_COLORS.Lead,
                      CHART_COLORS.Qualify,
                      CHART_COLORS.Solution,
                      CHART_COLORS.Proposal,
                      CHART_COLORS.Finalize,
                    ][index]
                  }
                />
              ))}
            </Funnel>
          </FunnelChart>
        </ResponsiveContainer>
      </DashboardCard>

      <DashboardCard title="Average Revenue by Partner Driven, Opportunity Size">
        <ResponsiveContainer width="100%" height={200}>
          <BarChart data={avgRevenueData} margin={{ top: 8, right: 8, left: -10, bottom: 0 }}>
            <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#E8ECF0" />
            <XAxis dataKey="partner" tick={{ fontSize: 11 }} />
            <YAxis tickFormatter={formatMillions} tick={{ fontSize: 11 }} />
            <Tooltip formatter={(v: number) => formatMillions(v)} />
            <Legend wrapperStyle={{ fontSize: 11 }} />
            <Bar dataKey="Small" fill={CHART_COLORS.Small} />
            <Bar dataKey="Medium" fill={CHART_COLORS.Medium} />
            <Bar dataKey="Large" fill={CHART_COLORS.Large} />
          </BarChart>
        </ResponsiveContainer>
      </DashboardCard>

      <DashboardCard title="Revenue by Sales Stage, Partner Driven" className="span-2">
        <ResponsiveContainer width="100%" height={200}>
          <BarChart data={revenueStageData} margin={{ top: 8, right: 8, left: -10, bottom: 0 }}>
            <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#E8ECF0" />
            <XAxis dataKey="stage" tick={{ fontSize: 11 }} />
            <YAxis tickFormatter={formatBillions} tick={{ fontSize: 11 }} />
            <Tooltip formatter={(v: number) => formatBillions(v)} />
            <Legend wrapperStyle={{ fontSize: 11 }} />
            <Bar dataKey="No" fill={CHART_COLORS.No} name="No" />
            <Bar dataKey="Yes" fill={CHART_COLORS.Yes} name="Yes" />
          </BarChart>
        </ResponsiveContainer>
      </DashboardCard>

      <DashboardCard title="Average Revenue by Partner Driven, Opportunity Size">
        <ResponsiveContainer width="100%" height={200}>
          <BarChart
            data={[...avgRevenueData].reverse()}
            layout="vertical"
            margin={{ top: 8, right: 16, left: 8, bottom: 0 }}
          >
            <CartesianGrid strokeDasharray="3 3" horizontal={false} stroke="#E8ECF0" />
            <XAxis type="number" tickFormatter={formatMillions} tick={{ fontSize: 11 }} />
            <YAxis type="category" dataKey="partner" tick={{ fontSize: 11 }} width={30} />
            <Tooltip formatter={(v: number) => formatMillions(v)} />
            <Legend wrapperStyle={{ fontSize: 11 }} />
            <Bar dataKey="Small" fill={CHART_COLORS.Small} />
            <Bar dataKey="Medium" fill={CHART_COLORS.Medium} />
            <Bar dataKey="Large" fill={CHART_COLORS.Large} />
          </BarChart>
        </ResponsiveContainer>
      </DashboardCard>

      <div className="factored-column">
        <KPICard title="Factored Revenue" value={formatCurrency(totalFactored, true)} />
        <DashboardCard title="Factored Revenue by Opportunity Size">
          <ResponsiveContainer width="100%" height={140}>
            <BarChart data={factoredBySize} margin={{ top: 8, right: 8, left: -10, bottom: 0 }}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#E8ECF0" />
              <XAxis dataKey="size" tick={{ fontSize: 11 }} />
              <YAxis tickFormatter={formatMillions} tick={{ fontSize: 11 }} />
              <Tooltip formatter={(v: number) => formatMillions(v)} />
              <Bar dataKey="value" fill={CHART_COLORS.Small} name="Factored Revenue" />
            </BarChart>
          </ResponsiveContainer>
        </DashboardCard>
      </div>
    </div>
  );
}
