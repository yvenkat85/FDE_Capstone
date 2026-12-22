import { Component, input } from '@angular/core';
import { FitCriterion } from '../models/lead';

@Component({
  selector: 'app-fit-section',
  template: `
    <section class="section-card">
      <h3>Fit</h3>
      @if (loading()) {
        <p class="muted">Loading fit...</p>
      } @else if (label()) {
        <p class="summary">
          <strong>{{ label() }}</strong>
          @if (score() !== null) {
            <span> ({{ score() }}%)</span>
          }
          · ICP rules {{ rulesVersion() }}
        </p>
        <table>
          <thead>
            <tr>
              <th>ICP criterion</th>
              <th>Lead value</th>
              <th>Result</th>
            </tr>
          </thead>
          <tbody>
            @for (criterion of criteria(); track criterion.name) {
              <tr>
                <td>{{ criterion.name }}</td>
                <td>{{ criterion.value || 'Not available' }}</td>
                <td>
                  <span class="result" [class.good]="criterion.result === 'Match'">{{ criterion.result }}</span>
                </td>
              </tr>
            }
          </tbody>
        </table>
      } @else {
        <p class="empty">No data is available</p>
      }
    </section>
  `,
  styleUrl: './section-card.scss',
  styles: [
    `
      .summary {
        font-size: 0.95rem;
      }
      table {
        width: 100%;
        border: 1px solid #e3e3e6;
        border-radius: 8px;
        border-collapse: separate;
        border-spacing: 0;
        overflow: hidden;
      }
      th {
        padding: 0.6rem 0.8rem;
        background: #f7f7f8;
        color: #6b6b72;
        font-size: 0.7rem;
        font-weight: 500;
        letter-spacing: 0.04em;
        text-align: left;
        text-transform: uppercase;
      }
      td {
        padding: 0.7rem 0.8rem;
        border-top: 1px solid #eef0f3;
      }
      .result {
        color: #555;
      }
      .result.good {
        color: #15803d;
        font-weight: 600;
      }
    `,
  ],
})
export class FitSection {
  readonly loading = input(false);
  readonly label = input<string | null>(null);
  readonly score = input<number | null>(null);
  readonly rulesVersion = input<string | null>(null);
  readonly criteria = input<FitCriterion[]>([]);
}
