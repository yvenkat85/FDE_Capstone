import { HttpErrorResponse } from '@angular/common/http';
import { Component, OnInit, inject, input, signal } from '@angular/core';
import { Router, RouterLink } from '@angular/router';

import { LeadAnalysis } from '../../models/lead';
import { ActivitySection } from '../../sections/activity-section';
import { AiSummarySection } from '../../sections/ai-summary-section';
import { FitSection } from '../../sections/fit-section';
import { NextBestActionSection } from '../../sections/next-best-action-section';
import { RisksSection } from '../../sections/risks-section';
import { SnapshotSection } from '../../sections/snapshot-section';
import { LeadContextService } from '../../services/lead-context.service';
import { LeadsService } from '../../services/leads.service';

@Component({
  selector: 'app-lead-analysis',
  imports: [
    RouterLink,
    SnapshotSection,
    FitSection,
    ActivitySection,
    AiSummarySection,
    RisksSection,
    NextBestActionSection,
  ],
  templateUrl: './lead-analysis.html',
  styleUrl: './lead-analysis.scss',
})
export class LeadAnalysisPage implements OnInit {
  readonly id = input.required<string>();

  private readonly leadsApi = inject(LeadsService);
  private readonly context = inject(LeadContextService);
  private readonly router = inject(Router);

  readonly analysis = signal<LeadAnalysis | null>(null);
  readonly loading = signal(true);
  readonly error = signal<string | null>(null);
  readonly decisionError = signal<string | null>(null);
  readonly computedLabel = signal<string | null>(null);

  ngOnInit(): void {
    const leadId = this.id();
    this.leadsApi.analysis(leadId).subscribe({
      next: (analysis) => {
        this.analysis.set(analysis);
        this.computedLabel.set(this.formatComputed(analysis.computedAt));
        this.loading.set(false);
        this.error.set(null);
      },
      error: (err: unknown) => {
        this.analysis.set(null);
        this.computedLabel.set(null);
        this.loading.set(false);
        this.context.clear();
        this.error.set(this.message(err));
      },
    });
  }

  decide(decision: 'accept' | 'dismiss'): void {
    this.decisionError.set(null);
    this.leadsApi.decide(this.id(), decision).subscribe({
      next: (result) => {
        const current = this.analysis();
        if (!current) {
          return;
        }
        this.analysis.set({
          ...current,
          nextBestAction: { ...current.nextBestAction, decision: result.decision },
        });
      },
      error: () => {
        this.decisionError.set('The decision was not saved');
      },
    });
  }

  private formatComputed(value: string | null | undefined): string | null {
    if (!value) {
      return null;
    }
    const parsed = new Date(value);
    if (Number.isNaN(parsed.getTime())) {
      return null;
    }
    return parsed.toLocaleString('en-GB', {
      day: 'numeric',
      month: 'short',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
      hour12: false,
    });
  }

  private message(err: unknown): string {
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
