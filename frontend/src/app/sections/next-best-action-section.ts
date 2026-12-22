import { Component, input, output } from '@angular/core';

@Component({
  selector: 'app-next-best-action-section',
  template: `
    <section class="section-card">
      <h3>Next best action</h3>
      @if (loading()) {
        <p class="muted">Loading next best action…</p>
      } @else if (error()) {
        <p class="error" role="alert">{{ error() }}</p>
      } @else if (label()) {
        <p>
          <strong>{{ label() }}</strong>
        </p>
        <p>{{ reason() }}</p>
        <p class="status">{{ sourceIds().join(', ') }}</p>
        @if (decision()) {
          <p>Your decision: {{ decision() }}</p>
        } @else {
          <p>
            <button type="button" (click)="decide.emit('accept')">Accept</button>
            <button type="button" (click)="decide.emit('dismiss')">Dismiss</button>
          </p>
        }
        @if (saveError()) {
          <p class="error" role="alert">{{ saveError() }}</p>
        }
      } @else {
        <p class="empty">No data is available</p>
      }
    </section>
  `,
  styleUrl: './section-card.scss',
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
