import {
  type Opportunity,
  type OpportunitySize,
  type Region,
  type SalesStage,
  STAGE_PROBABILITY,
} from '../types';

const REGION_WEIGHTS: Record<Region, number> = {
  East: 0.32,
  Central: 0.38,
  West: 0.3,
};

const STAGE_WEIGHTS: Record<SalesStage, number> = {
  Lead: 0.28,
  Qualify: 0.24,
  Solution: 0.2,
  Proposal: 0.16,
  Finalize: 0.12,
};

const SIZE_WEIGHTS: Record<OpportunitySize, number> = {
  Small: 0.4,
  Medium: 0.38,
  Large: 0.22,
};

const REVENUE_RANGES: Record<OpportunitySize, [number, number]> = {
  Small: [500_000, 2_000_000],
  Medium: [2_000_000, 6_000_000],
  Large: [6_000_000, 15_000_000],
};


export interface SampleDataOptions {
  count?: number;
  seed?: number;
}

/** Simple seeded PRNG for reproducible demo refreshes when seed is provided */
function createRng(seed?: number): () => number {
  if (seed === undefined) return Math.random;
  let s = seed;
  return () => {
    s = (s * 16807 + 0) % 2147483647;
    return (s - 1) / 2147483646;
  };
}

export function generateSampleOpportunities(options: SampleDataOptions = {}): Opportunity[] {
  const { count = 487, seed } = options;
  const rng = createRng(seed);
  const random = () => rng();

  const pick = <T extends string>(weights: Record<T, number>): T => {
    const entries = Object.entries(weights) as [T, number][];
    const total = entries.reduce((sum, [, w]) => sum + w, 0);
    let roll = random() * total;
    for (const [key, weight] of entries) {
      roll -= weight;
      if (roll <= 0) return key;
    }
    return entries[entries.length - 1][0];
  };

  const opportunities: Opportunity[] = [];

  for (let i = 0; i < count; i++) {
    const opportunitySize = pick(SIZE_WEIGHTS);
    const salesStage = pick(STAGE_WEIGHTS);
    const [minRev, maxRev] = REVENUE_RANGES[opportunitySize];
    const revenue = minRev + random() * (maxRev - minRev);
    const factoredRevenue = revenue * STAGE_PROBABILITY[salesStage];
    const month = Math.floor(random() * 12);
    const day = 1 + Math.floor(random() * 28);

    opportunities.push({
      id: `OPP-${String(i + 1).padStart(4, '0')}`,
      date: new Date(2025, month, day),
      region: pick(REGION_WEIGHTS),
      salesStage,
      opportunitySize,
      partnerDriven: random() < 0.42 ? 'Yes' : 'No',
      revenue,
      factoredRevenue,
    });
  }

  return opportunities;
}

export async function loadSampleData(options?: SampleDataOptions): Promise<Opportunity[]> {
  await new Promise((resolve) => setTimeout(resolve, 400));
  return generateSampleOpportunities(options);
}
