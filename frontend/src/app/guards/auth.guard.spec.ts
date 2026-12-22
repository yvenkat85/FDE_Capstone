import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { fakeAsync, TestBed, tick } from '@angular/core/testing';
import { provideRouter, Router } from '@angular/router';

import { routes } from '../app.routes';

describe('authGuard', () => {
  let http: HttpTestingController;
  let router: Router;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      providers: [provideRouter(routes), provideHttpClient(), provideHttpClientTesting()],
    }).compileComponents();
    http = TestBed.inject(HttpTestingController);
    router = TestBed.inject(Router);
  });

  afterEach(() => http.verify());

  it('R11.AC1 expired session on any page opens Sign in with no lead data', fakeAsync(() => {
    void router.navigateByUrl('/leads');
    tick();
    http.expectOne('/api/session').flush({ detail: 'Not signed in' }, { status: 401, statusText: 'Unauthorized' });
    tick();

    expect(router.url).toBe('/sign-in');
  }));

  it('R11.AC2 unsigned /leads/L/analysis opens Sign in', fakeAsync(() => {
    void router.navigateByUrl('/leads/L/analysis');
    tick();
    http.expectOne('/api/session').flush({ detail: 'Not signed in' }, { status: 401, statusText: 'Unauthorized' });
    tick();

    expect(router.url).toBe('/sign-in');
  }));
});
