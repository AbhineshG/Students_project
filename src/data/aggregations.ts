import {
  type Opportunity,
  type SalesStage,
  SALES_STAGES,
  REGIONS,
  OPPORTUNITY_SIZES,
  PARTNER_OPTIONS,
  MONTHS,
} from '../types';

export function formatCurrency(value: number, compact = false): string {
  if (compact) {
    if (value >= 1_000_000_000) return `$${(value / 1_000_000_000).toFixed(0)}bn`;
    if (value >= 1_000_000) return `$${(value / 1_000_000).toFixed(0)}M`;
    if (value >= 1_000) return `$${(value / 1_000).toFixed(0)}K`;
  }
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
    maximumFractionDigits: 0,
  }).format(value);
}

export function getTotalOpportunityCount(data: Opportunity[]): number {
  return data.length;
}

export function getTotalRevenue(data: Opportunity[]): number {
  return data.reduce((sum, o) => sum + o.revenue, 0);
}

export function getTotalFactoredRevenue(data: Opportunity[]): number {
  return data.reduce((sum, o) => sum + o.factoredRevenue, 0);
}

export function countByPartnerAndSize(data: Opportunity[]) {
  return PARTNER_OPTIONS.map((partner) => {
    const row: Record<string, string | number> = { partner };
    for (const size of OPPORTUNITY_SIZES) {
      row[size] = data.filter(
        (o) => o.partnerDriven === partner && o.opportunitySize === size,
      ).length;
    }
    return row;
  });
}

export function countByPartnerAndStage(data: Opportunity[]) {
  const stages: SalesStage[] = ['Lead', 'Qualify', 'Solution'];
  return PARTNER_OPTIONS.map((partner) => {
    const row: Record<string, string | number> = { partner };
    for (const stage of stages) {
      row[stage] = data.filter(
        (o) => o.partnerDriven === partner && o.salesStage === stage,
      ).length;
    }
    return row;
  });
}

export function countByRegion(data: Opportunity[]) {
  return REGIONS.map((region) => ({
    name: region,
    value: data.filter((o) => o.region === region).length,
  }));
}

export function countByMonthAndStage(data: Opportunity[]) {
  return MONTHS.map((month, index) => {
    const monthData = data.filter((o) => o.date.getMonth() === index);
    const total = monthData.length || 1;
    const row: Record<string, string | number> = { month };
    for (const stage of SALES_STAGES) {
      row[stage] = (monthData.filter((o) => o.salesStage === stage).length / total) * 100;
    }
    return row;
  });
}

export function countByRegionAndSize(data: Opportunity[]) {
  return REGIONS.map((region) => {
    const row: Record<string, string | number> = { region };
    for (const size of OPPORTUNITY_SIZES) {
      row[size] = data.filter(
        (o) => o.region === region && o.opportunitySize === size,
      ).length;
    }
    return row;
  });
}

export function countBySalesStage(data: Opportunity[]) {
  const total = data.length || 1;
  return SALES_STAGES.map((stage) => {
    const count = data.filter((o) => o.salesStage === stage).length;
    return {
      stage,
      count,
      percentage: (count / total) * 100,
    };
  });
}

export function avgRevenueByPartnerAndSize(data: Opportunity[]) {
  return PARTNER_OPTIONS.map((partner) => {
    const row: Record<string, string | number> = { partner };
    for (const size of OPPORTUNITY_SIZES) {
      const filtered = data.filter(
        (o) => o.partnerDriven === partner && o.opportunitySize === size,
      );
      row[size] =
        filtered.length > 0
          ? filtered.reduce((s, o) => s + o.revenue, 0) / filtered.length
          : 0;
    }
    return row;
  });
}

export function revenueByStageAndPartner(data: Opportunity[]) {
  return SALES_STAGES.map((stage) => {
    const row: Record<string, string | number> = { stage };
    for (const partner of PARTNER_OPTIONS) {
      row[partner] = data
        .filter((o) => o.salesStage === stage && o.partnerDriven === partner)
        .reduce((s, o) => s + o.revenue, 0);
    }
    return row;
  });
}

export function factoredRevenueBySize(data: Opportunity[]) {
  return [...OPPORTUNITY_SIZES].reverse().map((size) => ({
    size,
    value: data
      .filter((o) => o.opportunitySize === size)
      .reduce((s, o) => s + o.factoredRevenue, 0),
  }));
}
