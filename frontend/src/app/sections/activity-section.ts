import { DatePipe } from '@angular/common';
import { Component, computed, input } from '@angular/core';

import { LeadActivity } from '../models/lead';

@Component({
  selector: 'app-activity-section',
  imports: [DatePipe],
  template: `
    <section class="section-card">
      <div class="card-head">
        <h3>Activity</h3>
        @if (rulesVersion()) {
          <p class="card-meta">Rules {{ rulesVersion() }}</p>
        }
      </div>
      @if (loading()) {
        <p class="muted">Loading activity…</p>
      } @else if (error()) {
        <p class="error" role="alert">{{ error() }}</p>
      } @else if (activities().length === 0) {
        <p class="empty">No activity yet</p>
      } @else {
        <div class="stats">
          <div>
            <strong>{{ last30Count() }}</strong>
            <span>Last 30 days</span>
          </div>
          <div>
            <strong>{{ daysSinceLast() }}</strong>
            <span>Since last touch</span>
          </div>
          <div>
            <strong [class.warm]="rating()">{{ rating() || '—' }}</strong>
            <span>Engagement</span>
          </div>
        </div>
        <ul>
          @for (activity of activities(); track activity.id) {
            <li>
              <span class="dot" [class.recent]="isRecent(activity.occurredAt)"></span>
              <div>
                <p class="subject">{{ activity.subject || activity.type || 'Activity' }}</p>
                <p class="when">{{ activity.occurredAt | date: 'd MMM yyyy' }}</p>
              </div>
            </li>
          }
        </ul>
      }
    </section>
  `,
  styleUrls: ['./section-card.scss', './activity-section.scss'],
})
export class ActivitySection {
  readonly activities = input<LeadActivity[]>([]);
  readonly loading = input(false);
  readonly error = input<string | null>(null);
  readonly rulesVersion = input<string | null>(null);
  readonly rating = input<string | null>(null);

  readonly last30Count = computed(() => {
    const cutoff = Date.now() - 30 * 24 * 60 * 60 * 1000;
    return this.activities().filter((activity) => {
      const time = this.timeOf(activity.occurredAt);
      return time !== null && time >= cutoff;
    }).length;
  });

  readonly daysSinceLast = computed(() => {
    const times = this.activities()
      .map((activity) => this.timeOf(activity.occurredAt))
      .filter((time): time is number => time !== null);
    if (times.length === 0) {
      return '—';
    }
    const latest = Math.max(...times);
    const days = Math.max(0, Math.floor((Date.now() - latest) / (24 * 60 * 60 * 1000)));
    return days === 1 ? '1 d' : `${days} d`;
  });

  isRecent(value: string | null): boolean {
    const time = this.timeOf(value);
    if (time === null) {
      return false;
    }
    return Date.now() - time <= 14 * 24 * 60 * 60 * 1000;
  }

  private timeOf(value: string | null): number | null {
    if (!value) {
      return null;
    }
    const parsed = Date.parse(value);
    return Number.isNaN(parsed) ? null : parsed;
  }
}
