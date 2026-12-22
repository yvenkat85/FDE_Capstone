import { Component, inject } from '@angular/core';
import { toSignal } from '@angular/core/rxjs-interop';
import { NavigationEnd, Router, RouterOutlet } from '@angular/router';
import { filter, finalize, map, startWith } from 'rxjs';
import { SessionService } from './services/session.service';

@Component({
  selector: 'app-root',
  imports: [RouterOutlet],
  templateUrl: './app.html',
  styleUrl: './app.scss',
})
export class App {
  private readonly router = inject(Router);
  private readonly session = inject(SessionService);
  readonly isSignIn = toSignal(
    this.router.events.pipe(
      filter((event): event is NavigationEnd => event instanceof NavigationEnd),
      map((event) => event.urlAfterRedirects.startsWith('/sign-in')),
      startWith(this.router.url.startsWith('/sign-in') || this.router.url === '/'),
    ),
    { initialValue: true },
  );

  signOut(): void {
    this.session
      .signOut()
      .pipe(finalize(() => void this.router.navigateByUrl('/sign-in')))
      .subscribe({ error: () => undefined });
  }
}
