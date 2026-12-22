import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable, catchError, map, of } from 'rxjs';

import { SessionState } from '../models/session';

@Injectable({ providedIn: 'root' })
export class SessionService {
  private readonly http = inject(HttpClient);

  signIn(userName: string, password: string): Observable<SessionState> {
    return this.http.post<SessionState>(
      '/api/session',
      { userName, password },
      { withCredentials: true },
    );
  }

  current(): Observable<SessionState | null> {
    return this.http.get<SessionState>('/api/session', { withCredentials: true }).pipe(
      catchError(() => of(null)),
    );
  }

  signOut(): Observable<unknown> {
    return this.http.delete('/api/session', { withCredentials: true });
  }

  isSignedIn(): Observable<boolean> {
    return this.current().pipe(map((session) => session?.signedIn === true));
  }
}
