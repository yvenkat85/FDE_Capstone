export interface LeadRow {
  id: string;
  name: string | null;
  company: string | null;
  email: string | null;
  phone: string | null;
  source: string | null;
  status: string | null;
  owner: string | null;
  createdDate: string | null;
}

export interface LeadPage {
  leads: LeadRow[];
  total: number | null;
  offset: number;
  limit: number;
}

export interface LeadDetails extends LeadRow {
  lastModified: string | null;
  firstName: string | null;
  lastName: string | null;
  industry: string | null;
  title: string | null;
  rating: string | null;
}

export interface FitCriterion {
  name: string;
  value: string | null;
  result: string;
  rule?: string | null;
}

export interface LeadAnalysis {
  leadId: string;
  rulesVersion: string;
  computedAt?: string | null;
  lead: {
    id: string;
    name: string | null;
    company: string | null;
    status: string | null;
    title?: string | null;
    industry?: string | null;
    owner?: string | null;
    source?: string | null;
    rating?: string | null;
  };
  snapshot: {
    name?: string | null;
    title?: string | null;
    company?: string | null;
    status: string | null;
    source: string | null;
    owner: string | null;
    industry?: string | null;
    rating?: string | null;
    leadAgeDays: number | null;
    completenessPercent: number;
    missingFields: string[];
    completenessFieldCount?: number;
  };
  fit: {
    rulesVersion: string;
    score: number | null;
    label: string;
    criteria: FitCriterion[];
  };
  activity: {
    noActivity: boolean;
    error: string | null;
    activities: LeadActivity[];
  };
  aiSummary: AiSection;
  risks: AiSection;
  nextBestAction: {
    error: string | null;
    action: {
      actionId: string;
      label: string;
      reason: string;
      sourceIds: string[];
    } | null;
    decision: string | null;
  };
}

export interface AiStatement {
  text: string;
  sourceIds: string[];
}

export interface AiSection {
  error: string | null;
  statements: AiStatement[];
}

export interface LeadActivity {
  id: string;
  type: string | null;
  occurredAt: string | null;
  subject: string | null;
}

export interface ActivityPage {
  activities: LeadActivity[];
  total: number | null;
}
