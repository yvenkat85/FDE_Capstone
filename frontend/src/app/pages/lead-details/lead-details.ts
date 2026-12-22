import { DatePipe } from '@angular/common';
import { HttpErrorResponse } from '@angular/common/http';
import { Component, OnInit, computed, inject, input, signal } from '@angular/core';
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
  readonly showEmpty = signal(false);

  readonly stages = ['New', 'Open', 'Working', 'Converted', 'Not Converted'];

  readonly stageIndex = computed(() => {
    const status = this.lead()?.status?.trim().toLowerCase();
    return this.stages.findIndex((stage) => stage.toLowerCase() === status);
  });

  readonly initials = computed(() => {
    const name = this.lead()?.name?.trim() ?? '';
    const parts = name.split(/\s+/).filter(Boolean);
    return parts
      .slice(0, 2)
      .map((part) => part[0].toUpperCase())
      .join('');
  });

  readonly daysAsLead = computed(() => {
    const created = this.lead()?.createdDate;
    if (!created) {
      return null;
    }
    const time = new Date(created).getTime();
    if (Number.isNaN(time)) {
      return null;
    }
    return Math.max(0, Math.floor((Date.now() - time) / 86_400_000));
  });

  readonly lastActivity = computed(() => {
    const times = this.activities()
      .map((activity) => activity.occurredAt)
      .filter((value): value is string => !!value)
      .sort();
    return times.length ? times[times.length - 1] : null;
  });

  private readonly aboutFields = computed(() => {
    const lead = this.lead();
    if (!lead) {
      return [];
    }
    const created = lead.createdDate
      ? this.datePipe.transform(lead.createdDate, 'MM-dd-yyyy')
      : null;
    const modified = lead.lastModified
      ? this.datePipe.transform(lead.lastModified, 'MM-dd-yyyy')
      : null;
    return [
      { label: 'Company', value: lead.company },
      { label: 'Source', value: lead.source },
      { label: 'Email', value: lead.email },
      { label: 'Phone', value: lead.phone },
      { label: 'Created', value: created },
      { label: 'First name', value: lead.firstName },
      { label: 'Last name', value: lead.lastName },
      { label: 'Title', value: lead.title },
      { label: 'Industry', value: lead.industry },
      { label: 'Rating', value: lead.rating },
      { label: 'Modified', value: modified },
    ];
  });

  readonly filledFields = computed(() => this.aboutFields().filter((field) => !!field.value));
  readonly emptyFields = computed(() => this.aboutFields().filter((field) => !field.value));

  private readonly datePipe = new DatePipe('en-US');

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
