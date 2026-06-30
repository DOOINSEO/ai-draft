import { render, screen } from '@testing-library/react';
import App from './App';

beforeEach(() => {
  window.history.pushState(null, '', '/ask');
  global.fetch = jest.fn(() =>
    Promise.resolve({
      ok: true,
      json: () => Promise.resolve([]),
    }),
  );
});

afterEach(() => {
  jest.restoreAllMocks();
});

test('renders public inquiry submission workspace', () => {
  render(<App />);

  expect(screen.getByRole('heading', { name: '문의 등록' })).toBeInTheDocument();
  expect(screen.getByRole('heading', { name: '내 문의 조회' })).toBeInTheDocument();
  expect(screen.getByRole('button', { name: '문의 등록' })).toBeInTheDocument();
  expect(screen.getByRole('button', { name: '답변자' })).toBeInTheDocument();
});
