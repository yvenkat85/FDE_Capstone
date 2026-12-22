import { HttpErrorResponse } from '@angular/common/http';
import { Component, inject, signal } from '@angular/core';
import { FormBuilder, ReactiveFormsModule } from '@angular/forms';
import { Router } from '@angular/router';

import { SessionService } from '../../services/session.service';

@Component({
  selector: 'app-sign-in',
  imports: [ReactiveFormsModule],
  templateUrl: './sign-in.html',
  styleUrl: './sign-in.scss',
})
export class SignInPage {
  private readonly session = inject(SessionService);
  private readonly router = inject(Router);

  readonly form = inject(FormBuilder).nonNullable.group({
    userName: [''],
    password: [''],
  });
  readonly busy = signal(false);
  readonly error = signal<string | null>(null);
  readonly passwordVisible = signal(false);
  readonly resetHint = signal(false);

  togglePassword(): void {
    this.passwordVisible.update((visible) => !visible);
  }

  showResetHint(event: Event): void {
    event.preventDefault();
    this.resetHint.set(true);
  }

  submit(): void {
    const { userName, password } = this.form.getRawValue();
    if (!userName.trim() || !password) {
      this.error.set('Enter both email and password.');
      return;
    }

    this.busy.set(true);
    this.error.set(null);
    this.session.signIn(userName.trim(), password).subscribe({
      next: () => {
        this.form.reset();
        void this.router.navigateByUrl('/leads');
      },
      error: (err: unknown) => {
        this.form.controls.password.reset();
        this.error.set(this.messageFor(err));
        this.busy.set(false);
      },
    });
  }

  private messageFor(err: unknown): string {
    if (err instanceof HttpErrorResponse && err.status === 503) {
      return 'Sign-in is unavailable. Try again later.';
    }
    return 'Sign-in failed';
  }
}
