import { Component, computed, input } from '@angular/core';

@Component({
  selector: 'app-snapshot-section',
  template: `
    <section class="section-card">
      <div class="snapshot-layout">
        <div>
          <h3>Snapshot</h3>
          @if (loading()) {
            <p class="muted">Loading snapshot…</p>
          } @else if (error()) {
            <p class="error" role="alert">{{ error() }}</p>
          } @else if (hasData()) {
            <dl>
              <div>
                <dt>Contact</dt>
                <dd [class.missing]="!name()">{{ name() || 'Missing' }}</dd>
              </div>
              <div>
                <dt>Job title</dt>
                <dd [class.missing]="!title()">{{ title() || 'Missing' }}</dd>
              </div>
              <div>
                <dt>Company</dt>
                <dd [class.missing]="!company()">{{ company() || 'Missing' }}</dd>
              </div>
              <div>
                <dt>Stage</dt>
                <dd [class.missing]="!status()">{{ status() || 'Missing' }}</dd>
              </div>
              <div>
                <dt>Owner</dt>
                <dd [class.missing]="!owner()">{{ owner() || 'Missing' }}</dd>
              </div>
              <div>
                <dt>Source</dt>
                <dd [class.missing]="!source()">{{ source() || 'Missing' }}</dd>
              </div>
              <div>
                <dt>Industry</dt>
                <dd [class.missing]="!industry()">{{ industry() || 'Missing' }}</dd>
              </div>
              <div>
                <dt>Lead age</dt>
                <dd [class.missing]="leadAgeDays() === null">
                  @if (leadAgeDays() !== null) {
                    {{ leadAgeDays() === 1 ? '1 day' : leadAgeDays() + ' days' }}
                  } @else {
                    Missing
                  }
                </dd>
              </div>
            </dl>
          } @else {
            <p class="empty">No data is available</p>
          }
        </div>

        @if (completenessPercent() !== null) {
          <aside class="completeness">
            <div class="completeness-head">
              <span>Data completeness</span>
              <strong>{{ completenessPercent() }}%</strong>
            </div>
            <div class="bar" aria-hidden="true">
              <span [style.width.%]="completenessPercent()"></span>
            </div>
            @if (missingFields().length > 0) {
              <p class="missing-line">Missing: {{ missingFields().join(', ') }}</p>
            }
            <p class="filled">{{ filledCount() }} of {{ completenessFieldCount() }} completeness fields filled</p>
          </aside>
        }
      </div>
    </section>
  `,
  styleUrls: ['./section-card.scss', './snapshot-section.scss'],
})
export class SnapshotSection {
  readonly loading = input(false);
  readonly error = input<string | null>(null);
  readonly name = input<string | null>(null);
  readonly title = input<string | null>(null);
  readonly company = input<string | null>(null);
  readonly industry = input<string | null>(null);
  readonly status = input<string | null>(null);
  readonly source = input<string | null>(null);
  readonly owner = input<string | null>(null);
  readonly leadAgeDays = input<number | null>(null);
  readonly completenessPercent = input<number | null>(null);
  readonly missingFields = input<string[]>([]);
  readonly completenessFieldCount = input(5);

  readonly hasData = computed(
    () =>
      !!(
        this.name() ||
        this.title() ||
        this.company() ||
        this.status() ||
        this.source() ||
        this.owner() ||
        this.industry() ||
        this.leadAgeDays() !== null ||
        this.completenessPercent() !== null
      ),
  );

  readonly filledCount = computed(() => {
    const total = this.completenessFieldCount();
    const missing = this.missingFields().length;
    return Math.max(0, total - missing);
  });
}
