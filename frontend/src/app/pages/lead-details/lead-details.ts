import { DatePipe } from '@angular/common';
import { HttpErrorResponse } from '@angular/common/http';
import { Component, OnInit, inject, input, signal } from '@angular/core';
import { Router, RouterLink } from '@angular/router';

import { LeadActivity, LeadDetails } from '../../models/lead';
import { LeadContextService } from '../../services/lead-context.service';
import { LeadsService } from '../../services/leads.service';

@Component({
  selector: 'app-lead-details',
  imports: [DatePipe, RouterLink],
  templateUrl: './lead-details.html',
  styleUrl: './lead-details.scss',
})
export class LeadDetailsPage implements OnInit {
  readonly id = input.required<string>();

  private readonly leadsApi = inject(LeadsService);
  private readonly context = inject(LeadContextService);
  private readonly router = inject(Router);

  readonly lead = signal<LeadDetails | null>(null);
  readonly leadLoading = signal(true);
  readonly leadError = signal<string | null>(null);
  readonly activities = signal<LeadActivity[]>([]);
  readonly activitiesLoading = signal(true);
  readonly activitiesError = signal<string | null>(null);

  ngOnInit(): void {
    const leadId = this.id();
    this.leadsApi.get(leadId).subscribe({
      next: (lead) => {
        this.lead.set(lead);
        this.leadLoading.set(false);
      },
      error: (err: unknown) => {
        this.lead.set(null);
        this.leadLoading.set(false);
        this.leadError.set(this.leadMessage(err));
      },
    });
    this.leadsApi.activities(leadId).subscribe({
      next: (page) => {
        this.activities.set(page.activities);
        this.activitiesLoading.set(false);
      },
      error: (err: unknown) => {
        this.activities.set([]);
        this.activitiesLoading.set(false);
        if (err instanceof HttpErrorResponse && err.status === 401) {
          void this.router.navigateByUrl('/sign-in');
          return;
        }
        if (err instanceof HttpErrorResponse && err.status === 404) {
          this.activitiesError.set('The lead is not available');
          return;
        }
        this.activitiesError.set('Activity could not be loaded');
      },
    });
  }

  analyse(): void {
    const lead = this.lead();
    if (lead) {
      this.context.remember(lead, this.activities());
    }
    void this.router.navigate(['/leads', this.id(), 'analysis']);
  }

  private leadMessage(err: unknown): string {
    if (err instanceof HttpErrorResponse && err.status === 401) {
      void this.router.navigateByUrl('/sign-in');
      return 'The lead is not available';
    }
    if (err instanceof HttpErrorResponse && err.status === 404) {
      return 'The lead is not available';
    }
    return 'Lead could not be loaded';
  }
}
