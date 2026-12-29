import { Component, inject } from '@angular/core';
import { toSignal } from '@angular/core/rxjs-interop';
import { NavigationEnd, Router, RouterLink, RouterLinkActive, RouterOutlet } from '@angular/router';
import { filter, map, startWith } from 'rxjs';

@Component({
  selector: 'app-root',
  imports: [RouterOutlet, RouterLink, RouterLinkActive],
  templateUrl: './app.html',
  styleUrl: './app.scss',
})
export class App {
  private readonly router = inject(Router);
  readonly isSignIn = toSignal(
    this.router.events.pipe(
      filter((event): event is NavigationEnd => event instanceof NavigationEnd),
      map((event) => event.urlAfterRedirects.startsWith('/sign-in')),
      startWith(this.router.url.startsWith('/sign-in') || this.router.url === '/'),
    ),
    { initialValue: true },
  );
  readonly isAnalysis = toSignal(
    this.router.events.pipe(
      filter((event): event is NavigationEnd => event instanceof NavigationEnd),
      map((event) => event.urlAfterRedirects.includes('/analysis')),
      startWith(this.router.url.includes('/analysis')),
    ),
    { initialValue: this.router.url.includes('/analysis') },
  );
  readonly isLeadDetails = toSignal(
    this.router.events.pipe(
      filter((event): event is NavigationEnd => event instanceof NavigationEnd),
      map((event) => /^\/leads\/[^/]+$/.test(event.urlAfterRedirects.split('?')[0])),
      startWith(/^\/leads\/[^/]+$/.test(this.router.url.split('?')[0])),
    ),
    { initialValue: /^\/leads\/[^/]+$/.test(this.router.url.split('?')[0]) },
  );
}
