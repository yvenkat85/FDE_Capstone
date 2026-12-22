import { Component, input, output } from '@angular/core';

@Component({
  selector: 'app-next-best-action-section',
  template: `
    <section class="section-card">
      <h3>Next best action</h3>
      @if (loading()) {
        <p class="muted">Loading next best action...</p>
      } @else if (error()) {
        <p class="error" role="alert">{{ error() }}</p>
      } @else if (label()) {
        <div class="action">
          <div>
            <p class="title">{{ label() }}</p>
            <p class="muted">{{ reason() }} <span class="status">{{ sourceIds().join(', ') }}</span></p>
          </div>
          @if (decision()) {
            <p>Your decision: {{ decision() }}</p>
          } @else {
            <div class="buttons">
              <button type="button" (click)="decide.emit('dismiss')">Dismiss</button>
              <button type="button" class="primary" (click)="decide.emit('accept')">Accept</button>
            </div>
          }
        </div>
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
