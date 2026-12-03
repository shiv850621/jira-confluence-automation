import { cleanup, render, screen } from '@testing-library/react';
import { afterEach, describe, expect, it } from 'vitest';
import { App } from './App.jsx';

afterEach(cleanup);

describe('report dashboard scaffold', () => {
  it('clearly identifies the page and its current implementation state', () => {
    render(<App />);

    expect(
      screen.getByRole('heading', { level: 1, name: 'Weekly status report' }),
    ).toBeTruthy();
    expect(screen.getByRole('status').textContent).toContain(
      'not available yet',
    );
  });
});
