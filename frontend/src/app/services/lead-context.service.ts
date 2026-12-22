import { Injectable } from '@angular/core';

import { LeadActivity, LeadDetails } from '../models/lead';

export interface LeadContext {
  lead: LeadDetails;
  activities: LeadActivity[];
}

/** In-memory handoff from Lead Details to Lead Analysis. Never written to browser storage. */
@Injectable({ providedIn: 'root' })
export class LeadContextService {
  private current: LeadContext | null = null;

  remember(lead: LeadDetails, activities: LeadActivity[]): void {
    this.current = { lead, activities };
  }

  peek(leadId: string): LeadContext | null {
    if (this.current?.lead.id !== leadId) {
      return null;
    }
    return this.current;
  }

  clear(): void {
    this.current = null;
  }
}
