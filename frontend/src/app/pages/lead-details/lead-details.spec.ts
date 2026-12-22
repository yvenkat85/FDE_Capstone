import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';
import { provideRouter, Router } from '@angular/router';

import { routes } from '../../app.routes';
import { LeadDetailsPage } from './lead-details';

const LEAD = {
  id: 'lead-complete',
  name: 'Rep Lead',
  company: 'Example Co',
  email: 'lead.one@example.test',
  phone: '90000 10001',
  source: 'Email',
  status: 'New',
  owner: 'Rep One',
  createdDate: '2026-12-15T15:18:33.597Z',
  lastModified: '2026-12-16T10:00:00.000Z',
};

describe('LeadDetailsPage', () => {
  let http: HttpTestingController;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [LeadDetailsPage],
      providers: [provideRouter(routes), provideHttpClient(), provideHttpClientTesting()],
    }).compileComponents();
    http = TestBed.inject(HttpTestingController);
  });

  afterEach(() => http.verify());

  function createPage() {
    const fixture = TestBed.createComponent(LeadDetailsPage);
    fixture.componentRef.setInput('id', 'lead-complete');
    fixture.detectChanges();
    return fixture;
  }

  it('R14.AC1 shows lead fields, activity history and Analyse lead', () => {
    const fixture = createPage();
    http.expectOne('/api/leads/lead-complete').flush(LEAD);
    http.expectOne('/api/leads/lead-complete/activities').flush({
      activities: [
        {
          id: 'activity-1',
          type: 'Call',
          occurredAt: '2026-12-16T10:30:00',
          subject: 'Intro call',
        },
      ],
    });
    fixture.detectChanges();

    const text = (fixture.nativeElement as HTMLElement).textContent ?? '';
    expect(text).toContain('Rep Lead');
    expect(text).toContain('Example Co');
    expect(text).toContain('New');
    expect(text).toContain('Intro call');
    expect(text).toContain('Analyse lead');
  });

  it('R14.AC2 has no edit, convert, log-activity or quote control', () => {
    const fixture = createPage();
    http.expectOne('/api/leads/lead-complete').flush(LEAD);
    http.expectOne('/api/leads/lead-complete/activities').flush({ activities: [] });
    fixture.detectChanges();

    const controls = Array.from(
      (fixture.nativeElement as HTMLElement).querySelectorAll('button, a'),
    )
      .map((element) => element.textContent ?? '')
      .join(' ')
      .toLowerCase();
    expect(controls).not.toContain('edit');
    expect(controls).not.toContain('convert');
    expect(controls).not.toContain('log activity');
    expect(controls).not.toContain('quote');
    const text = ((fixture.nativeElement as HTMLElement).textContent ?? '').toLowerCase();
    expect(text).not.toContain('log activity');
    expect(text).not.toContain('new quote');
    expect(text).not.toContain('rep one');
    expect(text).not.toContain('1 of');
    expect((fixture.nativeElement as HTMLElement).querySelector('input, textarea, select')).toBeNull();
  });

  it('R14.AC3 no activities shows the no-activity history message', () => {
    const fixture = createPage();
    http.expectOne('/api/leads/lead-complete').flush(LEAD);
    http.expectOne('/api/leads/lead-complete/activities').flush({ activities: [] });
    fixture.detectChanges();

    expect((fixture.nativeElement as HTMLElement).textContent).toContain('There is no activity');
  });

  it('R15.AC1 missing lead shows not available and no lead data', () => {
    const fixture = createPage();
    http.expectOne('/api/leads/lead-complete').flush(
      { detail: 'The lead is not available' },
      { status: 404, statusText: 'Not Found' },
    );
    http.expectOne('/api/leads/lead-complete/activities').flush(
      { detail: 'The lead is not available' },
      { status: 404, statusText: 'Not Found' },
    );
    fixture.detectChanges();

    const text = (fixture.nativeElement as HTMLElement).textContent ?? '';
    expect(text).toContain('The lead is not available');
    expect(text).not.toContain('Rep Lead');
    expect(text).not.toContain('Example Co');
  });

  it('R1.AC1 Analyse lead opens /leads/L/analysis and keeps lead data out of browser storage', () => {
    localStorage.clear();
    sessionStorage.clear();
    const fixture = createPage();
    http.expectOne('/api/leads/lead-complete').flush(LEAD);
    http.expectOne('/api/leads/lead-complete/activities').flush({ activities: [] });
    fixture.detectChanges();

    const router = TestBed.inject(Router);
    spyOn(router, 'navigate').and.resolveTo(true);
    (fixture.nativeElement as HTMLElement).querySelector<HTMLButtonElement>('button.analyse')?.click();

    expect(router.navigate).toHaveBeenCalledWith(['/leads', 'lead-complete', 'analysis']);
    expect(`${JSON.stringify(localStorage)}${JSON.stringify(sessionStorage)}`).not.toContain(
      'Rep Lead',
    );
  });

  it('R18.AC1 activity failure still shows lead fields and an activity error', () => {
    const fixture = createPage();
    http.expectOne('/api/leads/lead-complete').flush(LEAD);
    http.expectOne('/api/leads/lead-complete/activities').flush(
      { detail: 'Activity could not be loaded' },
      { status: 502, statusText: 'Bad Gateway' },
    );
    fixture.detectChanges();

    const text = (fixture.nativeElement as HTMLElement).textContent ?? '';
    expect(text).toContain('Example Co');
    expect(text).toContain('Activity could not be loaded');
  });
});
