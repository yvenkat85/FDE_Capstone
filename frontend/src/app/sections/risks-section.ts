import { Component, input } from '@angular/core';
import { AiStatement } from '../models/lead';

@Component({
  selector: 'app-risks-section',
  template: `
    <section class="section-card">
      <h3>Risks and gaps</h3>
      @if (loading()) {
        <p class="muted">Loading risks and gaps...</p>
      } @else if (error()) {
        <p class="error" role="alert">{{ error() }}</p>
      } @else if (statements().length === 0) {
        <p class="empty">No data is available</p>
      } @else {
        <ul>
          @for (statement of statements(); track statement.text) {
            <li>
              <span class="warn" aria-hidden="true">&#9650;</span>
              <span class="text">{{ statement.text }}</span>
              <span class="status">{{ statement.sourceIds.join(', ') }}</span>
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
        border-bottom: 0;
        padding: 0.4rem 0;
      }
      .warn {
        color: #d9701a;
        font-size: 0.8rem;
      }
      .text {
        flex: 1;
      }
    `,
  ],
})
export class RisksSection {
  readonly loading = input(false);
  readonly error = input<string | null>(null);
  readonly statements = input<AiStatement[]>([]);
}
