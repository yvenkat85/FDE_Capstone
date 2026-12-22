import { Component, input } from '@angular/core';

import { AiStatement } from '../models/lead';

@Component({
  selector: 'app-ai-summary-section',
  template: `
    <section class="section-card">
      <h3>AI summary</h3>
      @if (loading()) {
        <p class="muted">Loading AI summary…</p>
      } @else if (error()) {
        <p class="error" role="alert">{{ error() }}</p>
      } @else if (statements().length === 0) {
        <p class="empty">No data is available</p>
      } @else {
        <ul>
          @for (statement of statements(); track statement.text) {
            <li>
              <span>{{ statement.text }}</span>
              <span class="status">{{ statement.sourceIds.join(', ') }}</span>
            </li>
          }
        </ul>
      }
    </section>
  `,
  styleUrl: './section-card.scss',
})
export class AiSummarySection {
  readonly loading = input(false);
  readonly error = input<string | null>(null);
  readonly statements = input<AiStatement[]>([]);
}
