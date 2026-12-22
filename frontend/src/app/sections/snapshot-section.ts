import { Component, input } from '@angular/core';

@Component({
  selector: 'app-snapshot-section',
  template: `
    <section class="section-card">
      <h3>Snapshot</h3>
      @if (loading()) {
        <p class="muted">Loading snapshot…</p>
      } @else if (error()) {
        <p class="error" role="alert">{{ error() }}</p>
      } @else if (status() || source() || owner() || leadAgeDays() !== null || completenessPercent() !== null) {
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
          <div>
            <dt>Data completeness</dt>
            <dd>
              @if (completenessPercent() !== null) {
                {{ completenessPercent() }}%
              }
            </dd>
          </div>
        </dl>
        @if (missingFields().length > 0) {
          <p>Missing: {{ missingFields().join(', ') }}</p>
        }
      } @else {
        <p class="empty">No data is available</p>
      }
    </section>
  `,
  styleUrl: './section-card.scss',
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
