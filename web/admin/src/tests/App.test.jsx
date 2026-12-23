import { fireEvent, render, screen } from '@testing-library/react';
import { it, expect, vi } from 'vitest';
import App from '../App';

vi.mock('face-api.js', () => ({}));
vi.mock('../services/api', () => ({
  getAttendees: async () => [{ id: 1, name: 'An', ticket_code: 'TEST-01', created_at: '2026-05-01' }],
  getCheckInLogs: async () => [{ status: 'Hợp lệ' }, { status: 'Cảnh báo' }],
}));

it('opens guest management after login and filters tickets', async () => {
  render(<App />);
  expect(screen.queryByRole('table')).toBeNull();
  for (const label of ['Tên đăng nhập', 'Mật khẩu']) {
    fireEvent.change(screen.getByPlaceholderText(label), { target: { value: 'admin' } });
  }
  fireEvent.click(screen.getByText('TRUY CẬP HỆ THỐNG'));
  expect(await screen.findByText('TEST-01')).toBeInTheDocument();
  fireEvent.change(screen.getByPlaceholderText(/Tìm Tên/), { target: { value: 'xyz' } });
  expect(screen.queryByText('TEST-01')).toBeNull();
  fireEvent.click(screen.getByText('Tổng Quan'));
  const label = await screen.findByText('Cảnh Báo');
  expect(label.parentElement).toHaveTextContent('Cảnh Báo1');
});
