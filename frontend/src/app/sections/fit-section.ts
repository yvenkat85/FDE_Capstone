import { Component, computed, input } from '@angular/core';

import { FitCriterion } from '../models/lead';

@Component({
  selector: 'app-fit-section',
  template: `
    <section class="section-card">
      <div class="card-head">
        <div>
          <h3>Fit</h3>
          @if (label()) {
            <p class="summary">
              <strong>{{ metCount() }} of {{ criteria().length }}</strong>
              ICP criteria met
              · {{ unknownCount() }} not available
              · {{ label() }}
              @if (score() !== null) {
                <span> ({{ score() }}%)</span>
              }
            </p>
          }
        </div>
        @if (rulesVersion()) {
          <p class="card-meta">Rules-based · no AI · rules {{ rulesVersion() }}</p>
        }
      </div>

      @if (loading()) {
        <p class="muted">Loading fit…</p>
      } @else if (label()) {
        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>ICP criterion</th>
                <th>Lead value</th>
                <th>Rule</th>
                <th>Result</th>
              </tr>
            </thead>
            <tbody>
              @for (criterion of criteria(); track criterion.name) {
                <tr>
                  <td>{{ criterion.name }}</td>
                  <td [class.missing]="!criterion.value">{{ criterion.value || 'Missing' }}</td>
                  <td>{{ criterion.rule || 'Not available' }}</td>
                  <td>
                    <span class="result" [class.met]="criterion.result === 'Match'"
                      [class.unavailable]="criterion.result === 'Not available'"
                      [class.partial]="criterion.result === 'Partial match'"
                      [class.other]="criterion.result !== 'Match' && criterion.result !== 'Not available' && criterion.result !== 'Partial match'">
                      {{ resultLabel(criterion.result) }}
                    </span>
                  </td>
                </tr>
              }
            </tbody>
          </table>
        </div>
        <p class="footnote">“Not available” means PlayClay doesn’t provide data for this criterion.</p>
      } @else {
        <p class="empty">No data is available</p>
      }
    </section>
  `,
  styleUrls: ['./section-card.scss', './fit-section.scss'],
})
export class FitSection {
  readonly loading = input(false);
  readonly label = input<string | null>(null);
  readonly score = input<number | null>(null);
  readonly rulesVersion = input<string | null>(null);
  readonly criteria = input<FitCriterion[]>([]);

  readonly metCount = computed(
    () => this.criteria().filter((criterion) => criterion.result === 'Match').length,
  );
  readonly unknownCount = computed(
    () => this.criteria().filter((criterion) => criterion.result === 'Not available').length,
  );

  resultLabel(result: string): string {
    if (result === 'Match') {
      return '✓ Met';
    }
    if (result === 'Not available') {
      return 'Not available';
    }
    return result;
  }
}
