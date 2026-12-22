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
        <p class="muted">Loading activity...</p>
      } @else if (error()) {
        <p class="error" role="alert">{{ error() }}</p>
      } @else if (activities().length === 0) {
        <p class="empty">No activity yet</p>
      } @else {
        <ul>
          @for (activity of activities(); track activity.id) {
            <li>
              <span class="dot"></span>
              <div class="body">
                <span>{{ activity.subject }}</span>
                <small>
                  @if (activity.type) {
                    {{ activity.type }} ·
                  }
                  {{ activity.occurredAt | date: 'd MMM y' }}
                </small>
              </div>
            </li>
          }
        </ul>
      }
    </section>
  `,
  styleUrl: './section-card.scss',
  styles: [
    `
      li {
        flex-wrap: nowrap;
        align-items: flex-start;
        border-bottom: 0;
        padding: 0.35rem 0;
      }
      .dot {
        flex: none;
        width: 7px;
        height: 7px;
        margin-top: 0.4rem;
        border-radius: 50%;
        background: #2f4cc0;
      }
      .body {
        display: flex;
        flex-direction: column;
      }
      small {
        color: #6b6b72;
        font-size: 0.72rem;
      }
    `,
  ],
})
export class ActivitySection {
  readonly activities = input<LeadActivity[]>([]);
  readonly loading = input(false);
  readonly error = input<string | null>(null);
}
