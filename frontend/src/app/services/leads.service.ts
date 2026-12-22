import { HttpClient, HttpParams } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';

import { ActivityPage, LeadAnalysis, LeadDetails, LeadPage } from '../models/lead';

@Injectable({ providedIn: 'root' })
export class LeadsService {
  private readonly http = inject(HttpClient);

  list(offset: number, limit: number): Observable<LeadPage> {
    const params = new HttpParams().set('offset', offset).set('limit', limit);
    return this.http.get<LeadPage>('/api/leads', { params, withCredentials: true });
  }

  get(id: string): Observable<LeadDetails> {
    return this.http.get<LeadDetails>(`/api/leads/${id}`, { withCredentials: true });
  }

  activities(id: string): Observable<ActivityPage> {
    return this.http.get<ActivityPage>(`/api/leads/${id}/activities`, { withCredentials: true });
  }

  analysis(id: string): Observable<LeadAnalysis> {
    return this.http.get<LeadAnalysis>(`/api/leads/${id}/analysis`, { withCredentials: true });
  }

  decide(id: string, decision: 'accept' | 'dismiss'): Observable<{ decision: string }> {
    return this.http.post<{ decision: string }>(
      `/api/leads/${id}/analysis/next-action`,
      { decision },
      { withCredentials: true },
    );
  }
}
