import { DatePipe } from '@angular/common';
import { HttpErrorResponse } from '@angular/common/http';
import { Component, OnInit, computed, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Router } from '@angular/router';

import { LeadRow } from '../../models/lead';
import { LeadsService } from '../../services/leads.service';

export const PAGE_SIZE = 30;

@Component({
  selector: 'app-leads',
  imports: [DatePipe, FormsModule],
  templateUrl: './leads.html',
  styleUrl: './leads.scss',
})
export class LeadsPage implements OnInit {
  private readonly leadsApi = inject(LeadsService);
  private readonly router = inject(Router);

  readonly loading = signal(true);
  readonly error = signal<string | null>(null);
  readonly leads = signal<LeadRow[]>([]);
  readonly total = signal<number | null>(null);
  readonly offset = signal(0);
  readonly nameQuery = signal('');
  readonly companyQuery = signal('');

  readonly visibleLeads = computed(() => {
    const name = this.nameQuery().trim().toLowerCase();
    const company = this.companyQuery().trim().toLowerCase();
    return this.leads().filter((lead) => {
      const nameOk = !name || (lead.name ?? '').toLowerCase().includes(name);
      const companyOk = !company || (lead.company ?? '').toLowerCase().includes(company);
      return nameOk && companyOk;
    });
  });

  readonly pageCount = computed(() => {
    const total = this.total();
    if (total === null || total === 0) {
      return 1;
    }
    return Math.ceil(total / PAGE_SIZE);
  });

  readonly currentPage = computed(() => Math.floor(this.offset() / PAGE_SIZE) + 1);

  ngOnInit(): void {
    this.load();
  }

  open(lead: LeadRow): void {
    void this.router.navigate(['/leads', lead.id]);
  }

  signOut(): void {
    void this.router.navigateByUrl('/sign-in');
  }

  previous(): void {
    if (this.offset() === 0) {
      return;
    }
    this.offset.update((value) => Math.max(0, value - PAGE_SIZE));
    this.load();
  }

  next(): void {
    if (!this.hasNext()) {
      return;
    }
    this.offset.update((value) => value + PAGE_SIZE);
    this.load();
  }

  hasNext(): boolean {
    const total = this.total();
    if (total === null) {
      return this.leads().length === PAGE_SIZE;
    }
    return this.offset() + this.leads().length < total;
  }

  rangeLabel(): string {
    const count = this.leads().length;
    if (count === 0) {
      return '';
    }
    const start = this.offset() + 1;
    const end = this.offset() + count;
    const total = this.total();
    const pages = this.pageCount();
    const totalText = total === null ? '' : ` (${total} items)`;
    return `${start}–${end} · ${this.currentPage()} of ${pages} pages${totalText}`;
  }

  private load(): void {
    this.loading.set(true);
    this.error.set(null);
    this.leadsApi.list(this.offset(), PAGE_SIZE).subscribe({
      next: (page) => {
        this.leads.set(page.leads);
        this.total.set(page.total);
        this.loading.set(false);
      },
      error: (err: unknown) => {
        this.leads.set([]);
        this.total.set(null);
        this.loading.set(false);
        if (err instanceof HttpErrorResponse && err.status === 401) {
          void this.router.navigateByUrl('/sign-in');
          return;
        }
        this.error.set('Leads could not be loaded');
      },
    });
  }
}
