import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';
import { provideRouter, Router } from '@angular/router';

import { routes } from '../../app.routes';
import { LeadsPage } from './leads';

const COMPLETE = {
  id: 'lead-complete',
  name: 'Rep Lead',
  company: 'Example Co',
  email: 'lead.one@example.test',
  phone: '90000 10001',
  source: 'Email',
  status: 'New',
  owner: 'Rep One',
  createdDate: '2026-12-15T15:18:33.597Z',
};

describe('LeadsPage', () => {
  let http: HttpTestingController;
  let router: Router;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [LeadsPage],
      providers: [provideRouter(routes), provideHttpClient(), provideHttpClientTesting()],
    }).compileComponents();
    http = TestBed.inject(HttpTestingController);
    router = TestBed.inject(Router);
  });

  afterEach(() => http.verify());

  it('R12.AC1 lists name, company, status, source, owner and created date', () => {
    const fixture = TestBed.createComponent(LeadsPage);
    fixture.detectChanges();
    http.expectOne((request) => request.url.startsWith('/api/leads')).flush({
      leads: [COMPLETE],
      total: 1,
      offset: 0,
      limit: 30,
    });
    fixture.detectChanges();

    const text = (fixture.nativeElement as HTMLElement).textContent ?? '';
    expect(text).toContain('Rep Lead');
    expect(text).toContain('Example Co');
    expect(text).toContain('New');
    expect(text).toContain('Email');
    expect(text).toContain('Rep One');
    expect(text).toContain('Created');
  });

  it('R12.AC2 empty result shows the no-leads message', () => {
    const fixture = TestBed.createComponent(LeadsPage);
    fixture.detectChanges();
    http.expectOne((request) => request.url.startsWith('/api/leads')).flush({
      leads: [],
      total: 0,
      offset: 0,
      limit: 30,
    });
    fixture.detectChanges();

    expect((fixture.nativeElement as HTMLElement).textContent).toContain('There are no leads to show');
  });

  it('R12.AC3 missing column values stay empty', () => {
    const fixture = TestBed.createComponent(LeadsPage);
    fixture.detectChanges();
    http.expectOne((request) => request.url.startsWith('/api/leads')).flush({
      leads: [
        {
          id: 'lead-sparse',
          name: 'Sparse Lead',
          company: null,
          email: null,
          phone: null,
          source: null,
          status: null,
          owner: null,
          createdDate: null,
        },
      ],
      total: 1,
      offset: 0,
      limit: 30,
    });
    fixture.detectChanges();

    const row = (fixture.nativeElement as HTMLElement).querySelector('[data-lead-id="lead-sparse"]');
    expect(row?.textContent).toContain('Sparse Lead');
    expect(row?.textContent).not.toContain('Unknown');
    expect(row?.textContent).not.toContain('N/A');
  });

  it('R12.AC4 lists only the leads returned for the session', () => {
    const fixture = TestBed.createComponent(LeadsPage);
    fixture.detectChanges();
    http.expectOne((request) => request.url.startsWith('/api/leads')).flush({
      leads: [COMPLETE],
      total: 1,
      offset: 0,
      limit: 30,
    });
    fixture.detectChanges();

    const text = (fixture.nativeElement as HTMLElement).textContent ?? '';
    expect(text).toContain('Rep Lead');
    expect(text).not.toContain('Other Lead');
  });

  it('R13.AC1 selecting a lead opens Lead Details for that lead', async () => {
    const fixture = TestBed.createComponent(LeadsPage);
    fixture.detectChanges();
    http.expectOne((request) => request.url.startsWith('/api/leads')).flush({
      leads: [COMPLETE],
      total: 1,
      offset: 0,
      limit: 30,
    });
    fixture.detectChanges();

    const navigate = spyOn(router, 'navigate').and.resolveTo(true);
    const row = (fixture.nativeElement as HTMLElement).querySelector(
      '[data-lead-id="lead-complete"]',
    ) as HTMLElement;
    row.click();

    expect(navigate).toHaveBeenCalledWith(['/leads', 'lead-complete']);
  });

  it('R18.AC2 lead source failure shows the error and lists no leads', () => {
    const fixture = TestBed.createComponent(LeadsPage);
    fixture.detectChanges();
    http.expectOne((request) => request.url.startsWith('/api/leads')).flush(
      { detail: 'Leads could not be loaded' },
      { status: 502, statusText: 'Bad Gateway' },
    );
    fixture.detectChanges();

    const text = (fixture.nativeElement as HTMLElement).textContent ?? '';
    expect(text).toContain('Leads could not be loaded');
    expect(text).not.toContain('Rep Lead');
  });

  it('R16.AC2 rejected token opens Sign in', async () => {
    const fixture = TestBed.createComponent(LeadsPage);
    fixture.detectChanges();
    const navigate = spyOn(router, 'navigateByUrl').and.resolveTo(true);
    http.expectOne((request) => request.url.startsWith('/api/leads')).flush(
      { detail: 'Not signed in' },
      { status: 401, statusText: 'Unauthorized' },
    );
    fixture.detectChanges();
    await fixture.whenStable();

    expect(navigate).toHaveBeenCalledWith('/sign-in');
  });
});
