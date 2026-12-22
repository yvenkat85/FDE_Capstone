import { Routes } from '@angular/router';

import { authGuard } from './guards/auth.guard';
import { LeadAnalysisPage } from './pages/lead-analysis/lead-analysis';
import { LeadDetailsPage } from './pages/lead-details/lead-details';
import { LeadsPage } from './pages/leads/leads';
import { SignInPage } from './pages/sign-in/sign-in';

export const routes: Routes = [
  { path: '', pathMatch: 'full', redirectTo: 'sign-in' },
  { path: 'sign-in', component: SignInPage },
  { path: 'leads', component: LeadsPage, canActivate: [authGuard] },
  {
    path: 'leads/:id',
    component: LeadDetailsPage,
    canActivate: [authGuard],
  },
  {
    path: 'leads/:id/analysis',
    component: LeadAnalysisPage,
    canActivate: [authGuard],
  },
];
