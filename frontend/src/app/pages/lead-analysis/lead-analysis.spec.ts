import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';
import { provideRouter } from '@angular/router';

import { routes } from '../../app.routes';
import { LeadAnalysisPage } from './lead-analysis';

const ANALYSIS = {
  leadId: 'lead-complete',
  rulesVersion: 'v1.0',
  lead: {
    id: 'lead-complete',
    name: 'Rep Lead',
    company: 'Example Co',
    status: 'Working',
  },
  snapshot: {
    status: 'Working',
    source: 'Webinar',
    owner: 'Rep One',
    leadAgeDays: 7,
    completenessPercent: 80,
    missingFields: ['Rating'],
  },
  fit: {
    rulesVersion: 'v1.0',
    score: 73.5,
    label: 'Strong fit',
    criteria: [
      { name: 'Industry', value: 'Manufacturing', result: 'Match' },
      { name: 'Buyer role', value: 'Sales Manager', result: 'Partial match' },
      { name: 'Lead source', value: 'Webinar', result: 'Partial match' },
      { name: 'Engagement status', value: 'Working', result: 'Match' },
      { name: 'Lead rating', value: null, result: 'Not available' },
    ],
  },
  activity: {
    noActivity: false,
    activities: [
      {
        id: 'activity-1',
        type: 'Call',
        occurredAt: '2026-12-16T10:30:00',
        subject: 'Intro call',
      },
    ],
  },
  aiSummary: {
    error: null,
    statements: [{ text: 'Status is Working.', sourceIds: ['field:status'] }],
  },
  risks: {
    error: null,
    statements: [{ text: 'Rating is missing.', sourceIds: ['field:rating'] }],
  },
  nextBestAction: {
    error: null,
    action: {
      actionId: 'call_first_contact',
      label: 'Call the lead for first contact',
      reason: 'Status is Working.',
      sourceIds: ['field:status'],
    },
    decision: null,
  },
};

const SECTION_HEADINGS = [
  'Snapshot',
  'Fit',
  'Activity',
  'AI summary',
  'Risks and gaps',
  'Next best action',
];

describe('LeadAnalysisPage', () => {
  let http: HttpTestingController;

  beforeEach(async () => {
    localStorage.clear();
    sessionStorage.clear();
    await TestBed.configureTestingModule({
      imports: [LeadAnalysisPage],
      providers: [provideRouter(routes), provideHttpClient(), provideHttpClientTesting()],
    }).compileComponents();
    http = TestBed.inject(HttpTestingController);
  });

  afterEach(() => http.verify());

  function createPage() {
    const fixture = TestBed.createComponent(LeadAnalysisPage);
    fixture.componentRef.setInput('id', 'lead-complete');
    fixture.detectChanges();
    return fixture;
  }

  function headings(fixture: { nativeElement: HTMLElement }): string[] {
    return Array.from(fixture.nativeElement.querySelectorAll('h3')).map(
      (heading) => heading.textContent?.trim() ?? '',
    );
  }

  it('R1.AC1 shows all six analysis sections for the lead', () => {
    const fixture = createPage();
    http.expectOne('/api/leads/lead-complete/analysis').flush(ANALYSIS);
    fixture.detectChanges();

    expect(headings(fixture)).toEqual(SECTION_HEADINGS);
    const text = (fixture.nativeElement as HTMLElement).textContent ?? '';
    expect(text).toContain('Rep Lead');
    expect(text).toContain('Working');
    expect(text).toContain('Intro call');
    expect(`${JSON.stringify(localStorage)}${JSON.stringify(sessionStorage)}`).not.toContain(
      'Rep Lead',
    );
  });

  it('R1.AC2 one empty section says no data and the other five still show', () => {
    const fixture = createPage();
    http.expectOne('/api/leads/lead-complete/analysis').flush({
      ...ANALYSIS,
      activity: { noActivity: true, activities: [] },
      aiSummary: { error: null, statements: [] },
    });
    fixture.detectChanges();

    const text = (fixture.nativeElement as HTMLElement).textContent ?? '';
    expect(text).toContain('No data is available');
    expect(headings(fixture)).toEqual(SECTION_HEADINGS);
    expect(text).toContain('Working');
  });

  it('R2.AC1 Fit shows the rules version and criterion results', () => {
    const fixture = createPage();
    http.expectOne('/api/leads/lead-complete/analysis').flush(ANALYSIS);
    fixture.detectChanges();

    const text = (fixture.nativeElement as HTMLElement).textContent ?? '';
    expect(text).toContain('Strong fit');
    expect(text).toContain('73.5%');
    expect(text).toContain('v1.0');
    expect(text).toContain('Manufacturing');
  });

  it('R2.AC3 missing ICP criterion shows Not available', () => {
    const fixture = createPage();
    http.expectOne('/api/leads/lead-complete/analysis').flush(ANALYSIS);
    fixture.detectChanges();

    expect((fixture.nativeElement as HTMLElement).textContent).toContain('Not available');
  });

  it('R3a.AC1 no activities shows No activity yet', () => {
    const fixture = createPage();
    http.expectOne('/api/leads/lead-complete/analysis').flush({
      ...ANALYSIS,
      activity: { noActivity: true, activities: [] },
    });
    fixture.detectChanges();

    expect((fixture.nativeElement as HTMLElement).textContent).toContain('No activity yet');
  });

  it('R3a.AC2 at least one activity does not show No activity yet', () => {
    const fixture = createPage();
    http.expectOne('/api/leads/lead-complete/analysis').flush(ANALYSIS);
    fixture.detectChanges();

    expect((fixture.nativeElement as HTMLElement).textContent).not.toContain('No activity yet');
  });

  it('R3b.AC1 missing completeness field is below 100% and named', () => {
    const fixture = createPage();
    http.expectOne('/api/leads/lead-complete/analysis').flush(ANALYSIS);
    fixture.detectChanges();

    const text = (fixture.nativeElement as HTMLElement).textContent ?? '';
    expect(text).toContain('80%');
    expect(text).toContain('Rating');
  });

  it('R3b.AC2 all completeness fields filled shows 100%', () => {
    const fixture = createPage();
    http.expectOne('/api/leads/lead-complete/analysis').flush({
      ...ANALYSIS,
      snapshot: { ...ANALYSIS.snapshot, completenessPercent: 100, missingFields: [] },
    });
    fixture.detectChanges();

    expect((fixture.nativeElement as HTMLElement).textContent).toContain('100%');
  });

  it('AI sections show their text without the raw source ids', () => {
    const fixture = createPage();
    http.expectOne('/api/leads/lead-complete/analysis').flush(ANALYSIS);
    fixture.detectChanges();

    const text = (fixture.nativeElement as HTMLElement).textContent ?? '';
    expect(text).toContain('Status is Working.');
    expect(text).toContain('Rating is missing.');
    expect(text).not.toContain('field:');
    expect(text).toContain('Call the lead for first contact');
  });

  it('R6.AC1 Accept records the decision on the page', () => {
    const fixture = createPage();
    http.expectOne('/api/leads/lead-complete/analysis').flush(ANALYSIS);
    fixture.detectChanges();

    const accept = Array.from(
      (fixture.nativeElement as HTMLElement).querySelectorAll('button'),
    ).find((button) => button.textContent?.trim() === 'Accept');
    accept?.click();
    http.expectOne('/api/leads/lead-complete/analysis/next-action').flush({ decision: 'Accepted' });
    fixture.detectChanges();

    expect((fixture.nativeElement as HTMLElement).textContent).toContain('Your decision: Accepted');
  });

  it('R6.AC3 a failed decision tells the rep it was not saved', () => {
    const fixture = createPage();
    http.expectOne('/api/leads/lead-complete/analysis').flush(ANALYSIS);
    fixture.detectChanges();

    const dismiss = Array.from(
      (fixture.nativeElement as HTMLElement).querySelectorAll('button'),
    ).find((button) => button.textContent?.trim() === 'Dismiss');
    dismiss?.click();
    http
      .expectOne('/api/leads/lead-complete/analysis/next-action')
      .flush({ detail: 'The decision was not saved' }, { status: 500, statusText: 'Error' });
    fixture.detectChanges();

    expect((fixture.nativeElement as HTMLElement).textContent).toContain(
      'The decision was not saved',
    );
  });

  it('R1.AC3 forbidden lead shows no analysis', () => {
    const fixture = createPage();
    http.expectOne('/api/leads/lead-complete/analysis').flush(
      { detail: 'The lead is not available' },
      { status: 404, statusText: 'Not Found' },
    );
    fixture.detectChanges();

    const text = (fixture.nativeElement as HTMLElement).textContent ?? '';
    expect(text).toContain('The lead is not available');
    expect(headings(fixture)).toEqual([]);
    expect(text).not.toContain('Rep Lead');
    expect(text).not.toContain('Snapshot');
  });
});
