import { Component, input } from '@angular/core';

import { FitCriterion } from '../models/lead';

@Component({
  selector: 'app-fit-section',
  template: `
    <section class="section-card">
      <h3>Fit</h3>
      @if (loading()) {
        <p class="muted">Loading fit…</p>
      } @else if (label()) {
        <p>
          <strong>{{ label() }}</strong>
          @if (score() !== null) {
            <span> ({{ score() }}%)</span>
          }
          · ICP rules {{ rulesVersion() }}
        </p>
        <ul>
          @for (criterion of criteria(); track criterion.name) {
            <li>
              <span>{{ criterion.name }}</span>
              <span>{{ criterion.value || 'Not available' }}</span>
              <span class="status">{{ criterion.result }}</span>
            </li>
          }
        </ul>
      } @else {
        <p class="empty">No data is available</p>
      }
    </section>
  `,
  styleUrl: './section-card.scss',
})
export class FitSection {
  readonly loading = input(false);
  readonly label = input<string | null>(null);
  readonly score = input<number | null>(null);
  readonly rulesVersion = input<string | null>(null);
  readonly criteria = input<FitCriterion[]>([]);
}
