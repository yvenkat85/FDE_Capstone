import { TestBed } from '@angular/core/testing';

import { ShellPage } from './shell';

describe('ShellPage', () => {
  it('should render the localhost scaffold message', async () => {
    await TestBed.configureTestingModule({
      imports: [ShellPage],
    }).compileComponents();

    const fixture = TestBed.createComponent(ShellPage);
    fixture.detectChanges();
    const compiled = fixture.nativeElement as HTMLElement;
    expect(compiled.textContent).toContain('Lead Analysis is running on localhost.');
  });
});
