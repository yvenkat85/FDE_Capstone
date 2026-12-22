import { DatePipe } from '@angular/common';
import { Component, input } from '@angular/core';

import { LeadActivity } from '../models/lead';

@Component({
  selector: 'app-activity-section',
  imports: [DatePipe],
  template: `
    <section class="section-card">
      <h3>Activity</h3>
      @if (loading()) {
        <p class="muted">Loading activity…</p>
      } @else if (error()) {
        <p class="error" role="alert">{{ error() }}</p>
      } @else if (activities().length === 0) {
        <p class="empty">No activity yet</p>
      } @else {
        <ul>
          @for (activity of activities(); track activity.id) {
            <li>
              @if (activity.type) {
                <span class="status">{{ activity.type }}</span>
              }
              <span>{{ activity.occurredAt | date: 'medium' }}</span>
              <span>{{ activity.subject }}</span>
            </li>
          }
        </ul>
      }
    </section>
  `,
  styleUrl: './section-card.scss',
})
export class ActivitySection {
  readonly activities = input<LeadActivity[]>([]);
  readonly loading = input(false);
  readonly error = input<string | null>(null);
}
