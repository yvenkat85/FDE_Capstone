import { Component, input, output } from '@angular/core';

@Component({
  selector: 'app-next-best-action-section',
  template: `
    <section class="section-card action-card">
      @if (loading()) {
        <p class="muted">Loading next best action…</p>
      } @else if (error()) {
        <h3>Next best action</h3>
        <p class="error" role="alert">{{ error() }}</p>
      } @else if (label()) {
        <div class="action-layout">
          <div>
            <h3>Next best action</h3>
            <p class="label">{{ label() }}</p>
            <p class="reason">{{ reason() }}</p>
            @if (sourceIds().length > 0) {
              <p class="sources">{{ sourceIds().join(', ') }}</p>
            }
            @if (decision()) {
              <p class="decision">Your decision: {{ decision() }}</p>
            }
            @if (saveError()) {
              <p class="error" role="alert">{{ saveError() }}</p>
            }
          </div>
          @if (!decision()) {
            <div class="buttons">
              <button type="button" class="dismiss" (click)="decide.emit('dismiss')">Dismiss</button>
              <button type="button" class="accept" (click)="decide.emit('accept')">Accept</button>
            </div>
          }
        </div>
      } @else {
        <h3>Next best action</h3>
        <p class="empty">No data is available</p>
      }
    </section>
  `,
  styleUrls: ['./section-card.scss', './next-best-action-section.scss'],
})
export class NextBestActionSection {
  readonly loading = input(false);
  readonly error = input<string | null>(null);
  readonly label = input<string | null>(null);
  readonly reason = input<string | null>(null);
  readonly sourceIds = input<string[]>([]);
  readonly decision = input<string | null>(null);
  readonly saveError = input<string | null>(null);
  readonly decide = output<'accept' | 'dismiss'>();
}
