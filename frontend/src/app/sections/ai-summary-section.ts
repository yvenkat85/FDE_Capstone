import { Component, computed, input } from '@angular/core';

import { AiStatement } from '../models/lead';

@Component({
  selector: 'app-ai-summary-section',
  template: `
    <section class="section-card">
      <div class="card-head">
        <div class="title-row">
          <h3>AI summary</h3>
          <span class="badge">AI-generated</span>
        </div>
        <p class="card-meta">Every statement links to its PlayClay source</p>
      </div>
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
              @for (sourceId of statement.sourceIds; track sourceId) {
                <span class="source">{{ sourceId }}</span>
              }
            </li>
          }
        </ul>
        <p class="footnote">{{ wordCount() }} words · statements that can't be linked to a source are not shown</p>
      }
    </section>
  `,
  styleUrls: ['./section-card.scss', './ai-summary-section.scss'],
})
export class AiSummarySection {
  readonly loading = input(false);
  readonly error = input<string | null>(null);
  readonly statements = input<AiStatement[]>([]);

  readonly wordCount = computed(() =>
    this.statements()
      .map((statement) => statement.text.trim())
      .join(' ')
      .split(/\s+/)
      .filter(Boolean).length,
  );
}
