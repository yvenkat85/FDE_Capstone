import { Component, input } from '@angular/core';
import { AiStatement } from '../models/lead';

@Component({
  selector: 'app-ai-summary-section',
  template: `
    <section class="section-card">
      <div class="title-row">
        <h3>AI summary</h3>
        <span class="tag">AI-generated</span>
      </div>
      @if (loading()) {
        <p class="muted">Loading AI summary...</p>
      } @else if (error()) {
        <p class="error" role="alert">{{ error() }}</p>
      } @else if (statements().length === 0) {
        <p class="empty">No data is available</p>
      } @else {
        <ul>
          @for (statement of statements(); track statement.text) {
            <li>
              <span>{{ statement.text }}</span>
              <span class="status">{{ statement.sourceIds.join(', ') }}</span>
            </li>
          }
        </ul>
        <p class="note">Every statement links to its PlayClay source</p>
      }
    </section>
  `,
  styleUrl: './section-card.scss',
  styles: [
    `
      .title-row {
        display: flex;
        align-items: center;
        gap: 0.5rem;
        margin-bottom: 0.75rem;
      }
      .title-row h3 {
        margin: 0;
      }
      .tag {
        padding: 0.1rem 0.5rem;
        border-radius: 999px;
        background: #ece8fb;
        color: #6a47c9;
        font-size: 0.7rem;
        font-weight: 500;
      }
      li {
        border-bottom: 0;
        padding: 0.35rem 0;
      }
      .note {
        margin: 0.6rem 0 0;
        color: #6b6b72;
        font-size: 0.72rem;
      }
    `,
  ],
})
export class AiSummarySection {
  readonly loading = input(false);
  readonly error = input<string | null>(null);
  readonly statements = input<AiStatement[]>([]);
}
