import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';
import { provideRouter, Router } from '@angular/router';

import { routes } from '../../app.routes';
import { SignInPage } from './sign-in';

describe('SignInPage', () => {
  let http: HttpTestingController;
  let router: Router;

  beforeEach(async () => {
    localStorage.clear();
    sessionStorage.clear();
    await TestBed.configureTestingModule({
      imports: [SignInPage],
      providers: [
        provideRouter(routes),
        provideHttpClient(),
        provideHttpClientTesting(),
      ],
    }).compileComponents();
    http = TestBed.inject(HttpTestingController);
    router = TestBed.inject(Router);
  });

  afterEach(() => {
    http.verify();
    localStorage.clear();
    sessionStorage.clear();
  });

  it('R9.AC1 successful sign-in navigates to Leads', async () => {
    const fixture = TestBed.createComponent(SignInPage);
    fixture.detectChanges();
    const page = fixture.componentInstance;
    page.form.setValue({ userName: 'rep.one@example.test', password: 'synthetic-pass' });

    const navigate = spyOn(router, 'navigateByUrl').and.resolveTo(true);
    page.submit();

    const request = http.expectOne('/api/session');
    expect(request.request.method).toBe('POST');
    request.flush({ signedIn: true });
    await fixture.whenStable();

    expect(navigate).toHaveBeenCalledWith('/leads');
  });

  it('R9.AC2 empty fields show a prompt and send no request', () => {
    const fixture = TestBed.createComponent(SignInPage);
    fixture.detectChanges();
    fixture.componentInstance.submit();
    fixture.detectChanges();

    http.expectNone('/api/session');
    const text = (fixture.nativeElement as HTMLElement).textContent ?? '';
    expect(text).toContain('Enter both email and password.');
  });

  it('R10.AC1 failed sign-in stays on Sign in and shows no lead data', async () => {
    const fixture = TestBed.createComponent(SignInPage);
    fixture.detectChanges();
    const page = fixture.componentInstance;
    page.form.setValue({ userName: 'rep.one@example.test', password: 'wrong-pass' });
    const navigate = spyOn(router, 'navigateByUrl');

    page.submit();
    http.expectOne('/api/session').flush({ detail: 'Sign-in failed' }, { status: 401, statusText: 'Unauthorized' });
    fixture.detectChanges();
    await fixture.whenStable();

    expect(navigate).not.toHaveBeenCalled();
    const text = (fixture.nativeElement as HTMLElement).textContent ?? '';
    expect(text).toContain('Sign-in failed');
    expect(text).not.toContain('Lead');
  });

  it('R10.AC2 unavailable service shows the retry-later message', async () => {
    const fixture = TestBed.createComponent(SignInPage);
    fixture.detectChanges();
    const page = fixture.componentInstance;
    page.form.setValue({ userName: 'rep.one@example.test', password: 'synthetic-pass' });

    page.submit();
    http.expectOne('/api/session').flush(
      { detail: 'Sign-in is unavailable' },
      { status: 503, statusText: 'Service Unavailable' },
    );
    fixture.detectChanges();
    await fixture.whenStable();

    const text = (fixture.nativeElement as HTMLElement).textContent ?? '';
    expect(text).toContain('Sign-in is unavailable. Try again later.');
  });

  it('NFR4.AC1 browser storage contains no user name, password or token', async () => {
    const fixture = TestBed.createComponent(SignInPage);
    fixture.detectChanges();
    const page = fixture.componentInstance;
    page.form.setValue({ userName: 'rep.one@example.test', password: 'synthetic-pass' });
    spyOn(router, 'navigateByUrl').and.resolveTo(true);

    page.submit();
    http.expectOne('/api/session').flush({ signedIn: true });
    await fixture.whenStable();

    const stored = `${JSON.stringify(localStorage)}${JSON.stringify(sessionStorage)}`;
    expect(stored).not.toContain('rep.one@example.test');
    expect(stored).not.toContain('synthetic-pass');
    expect(stored.toLowerCase()).not.toContain('token');
  });
});
