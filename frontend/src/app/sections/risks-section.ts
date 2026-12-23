import { Component, input } from '@angular/core';

import { AiStatement } from '../models/lead';

@Component({
  selector: 'app-risks-section',
  template: `
    <section class="section-card">
      <div class="card-head">
        <h3>Risks and gaps</h3>
      </div>
      @if (loading()) {
        <p class="muted">Loading risks and gaps…</p>
      } @else if (error()) {
        <p class="error" role="alert">{{ error() }}</p>
      } @else if (statements().length === 0) {
        <p class="empty">No data is available</p>
      } @else {
        <ul>
          @for (statement of statements(); track statement.text) {
            <li>
              <span class="icon" [class.info]="isInfo(statement)">
                {{ isInfo(statement) ? 'i' : '!' }}
              </span>
              <div>
                <p class="title">{{ statement.text }}</p>
                <p class="source">{{ statement.sourceIds.join(', ') }}</p>
              </div>
            </li>
          }
        </ul>
      }
    </section>
  `,
  styleUrls: ['./section-card.scss', './risks-section.scss'],
})
export class RisksSection {
  readonly loading = input(false);
  readonly error = input<string | null>(null);
  readonly statements = input<AiStatement[]>([]);

  isInfo(statement: AiStatement): boolean {
    const text = statement.text.toLowerCase();
    return text.includes('not available') || text.includes('does not provide');
  }
}
