import { HttpClient, provideHttpClient, withInterceptors } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';

import { apiBaseInterceptor } from './api-base.interceptor';

describe('apiBaseInterceptor', () => {
  let client: HttpClient;
  let http: HttpTestingController;
  let meta: HTMLMetaElement;

  beforeEach(() => {
    meta = document.createElement('meta');
    meta.name = 'api-base-url';
    document.head.appendChild(meta);
    TestBed.configureTestingModule({
      providers: [
        provideHttpClient(withInterceptors([apiBaseInterceptor])),
        provideHttpClientTesting(),
      ],
    });
    client = TestBed.inject(HttpClient);
    http = TestBed.inject(HttpTestingController);
  });

  afterEach(() => {
    http.verify();
    meta.remove();
  });

  it('sends API requests to the hosted backend with the session cookie', () => {
    meta.content = 'https://api.example.test';
    client.get('/api/leads', { withCredentials: true }).subscribe();
    const request = http.expectOne('https://api.example.test/api/leads');
    expect(request.request.withCredentials).toBeTrue();
    request.flush({});
  });

  it('keeps the local address when no backend is set', () => {
    client.get('/api/leads').subscribe();
    http.expectOne('/api/leads').flush({});
  });
});
