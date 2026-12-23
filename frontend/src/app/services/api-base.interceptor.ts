import { DOCUMENT } from '@angular/common';
import { HttpInterceptorFn } from '@angular/common/http';
import { inject } from '@angular/core';

/**
 * Sends /api requests to the backend named in index.html (meta "api-base-url").
 * The pipeline fills it in for GitHub Pages. It is empty on localhost, where the proxy is used.
 */
export const apiBaseInterceptor: HttpInterceptorFn = (request, next) => {
  const meta = inject(DOCUMENT).querySelector<HTMLMetaElement>('meta[name="api-base-url"]');
  const base = meta?.content ?? '';
  if (!base || !request.url.startsWith('/api/')) {
    return next(request);
  }
  return next(request.clone({ url: `${base}${request.url}` }));
};
