import { DatePipe } from '@angular/common';
import { HttpErrorResponse } from '@angular/common/http';
import { Component, OnInit, computed, inject, input, signal } from '@angular/core';
import { Router, RouterLink } from '@angular/router';

import { LeadActivity, LeadDetails } from '../../models/lead';
import { LeadContextService } from '../../services/lead-context.service';
import { LeadsService } from '../../services/leads.service';

const STATUS_STEPS = ['New', 'Open', 'Working'];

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
  readonly showEmptyFields = signal(false);

  readonly initials = computed(() => this.letters(this.lead()?.name, 'L'));

  readonly ownerInitials = computed(() => this.letters(this.lead()?.owner, 'O'));

  readonly daysAsLead = computed(() => {
    const created = this.lead()?.createdDate;
    if (!created) {
      return null;
    }
    const parsed = Date.parse(created);
    if (Number.isNaN(parsed)) {
      return null;
    }
    return Math.max(0, Math.floor((Date.now() - parsed) / 86_400_000));
  });

  readonly lastActivity = computed(() => {
    const dated = this.activities()
      .map((activity) => ({ activity, time: Date.parse(activity.occurredAt ?? '') }))
      .filter((item) => !Number.isNaN(item.time))
      .sort((a, b) => b.time - a.time);
    return dated[0]?.activity ?? null;
  });

  readonly emptyFieldCount = computed(() => {
    const lead = this.lead();
    if (!lead) {
      return 0;
    }
    return [
      lead.company,
      lead.source,
      lead.email,
      lead.phone,
      lead.createdDate,
      lead.status,
      lead.owner,
      lead.title,
      lead.industry,
      lead.rating,
      lead.firstName,
      lead.lastName,
      lead.lastModified,
    ].filter((value) => !value?.trim()).length;
  });

  readonly statusSteps = computed(() => {
    const current = this.lead()?.status?.trim() ?? '';
    const steps = [...STATUS_STEPS];
    if (current && !steps.some((step) => step.toLowerCase() === current.toLowerCase())) {
      steps.push(current);
    }
    return steps;
  });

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

  isCurrentStatus(step: string): boolean {
    return (this.lead()?.status ?? '').toLowerCase() === step.toLowerCase();
  }

  monthLabel(value: string | null): string {
    if (!value) {
      return '';
    }
    const parsed = new Date(value);
    if (Number.isNaN(parsed.getTime())) {
      return '';
    }
    return parsed.toLocaleString('en-GB', { month: 'long', year: 'numeric' }).toUpperCase();
  }

  display(value: string | null | undefined): string {
    return value?.trim() ? value : 'Missing';
  }

  visible(value: string | null | undefined): boolean {
    return Boolean(value?.trim()) || this.showEmptyFields();
  }

  toggleEmptyFields(): void {
    this.showEmptyFields.update((open) => !open);
  }

  private letters(value: string | null | undefined, fallback: string): string {
    const name = value?.trim();
    if (!name) {
      return fallback;
    }
    return name
      .split(/\s+/)
      .slice(0, 2)
      .map((part) => part[0]?.toUpperCase() ?? '')
      .join('');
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
