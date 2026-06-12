export type Region = 'East' | 'Central' | 'West';
export type SalesStage = 'Lead' | 'Qualify' | 'Solution' | 'Proposal' | 'Finalize';
export type OpportunitySize = 'Small' | 'Medium' | 'Large';
export type PartnerDriven = 'Yes' | 'No';

export interface Opportunity {
  id: string;
  date: Date;
  region: Region;
  salesStage: SalesStage;
  opportunitySize: OpportunitySize;
  partnerDriven: PartnerDriven;
  revenue: number;
  factoredRevenue: number;
}

export const REGIONS: Region[] = ['East', 'Central', 'West'];
export const SALES_STAGES: SalesStage[] = ['Lead', 'Qualify', 'Solution', 'Proposal', 'Finalize'];
export const OPPORTUNITY_SIZES: OpportunitySize[] = ['Small', 'Medium', 'Large'];
export const PARTNER_OPTIONS: PartnerDriven[] = ['Yes', 'No'];

export const STAGE_PROBABILITY: Record<SalesStage, number> = {
  Lead: 0.1,
  Qualify: 0.25,
  Solution: 0.5,
  Proposal: 0.75,
  Finalize: 0.95,
};

export const MONTHS = [
  'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
  'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec',
] as const;
