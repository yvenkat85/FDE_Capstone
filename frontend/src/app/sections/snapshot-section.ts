import { Component, input } from '@angular/core';

@Component({
  selector: 'app-snapshot-section',
  template: `
    <section class="section-card">
      <h3>Snapshot</h3>
      @if (loading()) {
        <p class="muted">Loading snapshot...</p>
      } @else if (error()) {
        <p class="error" role="alert">{{ error() }}</p>
      } @else if (status() || source() || owner() || leadAgeDays() !== null || completenessPercent() !== null) {
        <div class="snapshot">
          <dl>
            <div>
              <dt>Status</dt>
              <dd>{{ status() }}</dd>
            </div>
            <div>
              <dt>Source</dt>
              <dd>{{ source() }}</dd>
            </div>
            <div>
              <dt>Owner</dt>
              <dd>{{ owner() }}</dd>
            </div>
            <div>
              <dt>Lead age</dt>
              <dd>
                @if (leadAgeDays() !== null) {
                  {{ leadAgeDays() === 1 ? '1 day' : leadAgeDays() + ' days' }}
                }
              </dd>
            </div>
          </dl>
          @if (completenessPercent() !== null) {
            <div class="completeness">
              <p class="head">
                <strong>Data completeness</strong>
                <strong class="percent">{{ completenessPercent() }}%</strong>
              </p>
              <div class="bar"><span [style.width.%]="completenessPercent()"></span></div>
              @if (missingFields().length > 0) {
                <p>Missing: <strong>{{ missingFields().join(', ') }}</strong></p>
              }
            </div>
          }
        </div>
      } @else {
        <p class="empty">No data is available</p>
      }
    </section>
  `,
  styleUrl: './section-card.scss',
  styles: [
    `
      .snapshot {
        display: grid;
        grid-template-columns: minmax(0, 2fr) minmax(14rem, 1fr);
        gap: 1.5rem;
        align-items: start;
      }
      .completeness {
        margin: 0;
      }
      .head {
        display: flex;
        justify-content: space-between;
      }
      @media (max-width: 800px) {
        .snapshot {
          grid-template-columns: 1fr;
        }
      }
    `,
  ],
})
export class SnapshotSection {
  readonly loading = input(false);
  readonly error = input<string | null>(null);
  readonly status = input<string | null>(null);
  readonly source = input<string | null>(null);
  readonly owner = input<string | null>(null);
  readonly leadAgeDays = input<number | null>(null);
  readonly completenessPercent = input<number | null>(null);
  readonly missingFields = input<string[]>([]);
}
