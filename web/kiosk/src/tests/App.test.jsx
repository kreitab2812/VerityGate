import { render, screen, waitFor, act } from '@testing-library/react';
import { it, expect, vi } from 'vitest';
import App from '../App';

vi.mock('react-webcam', () => ({ default: () => null }));
vi.mock('face-api.js', () => ({
  nets: {
    tinyFaceDetector: { loadFromUri: async () => {} },
    faceLandmark68TinyNet: { loadFromUri: async () => {} },
  },
}));

it('connects through the gateway and allows another scan after a failed match', async () => {
  let socket;
  vi.stubGlobal('WebSocket', class {
    constructor(url) { this.url = url; socket = this; }
    close() {}
  });
  render(<App />);
  await waitFor(() => expect(socket?.url).toMatch(/\/api\/ws\/scan$/));
  act(() => socket.onopen());
  act(() => socket.onmessage({ data: JSON.stringify({ status: 'failed' }) }));
  expect(screen.getByText('Vui lòng thử lại...')).toBeInTheDocument();
  act(() => socket.onmessage({ data: JSON.stringify({ status: 'success', name: 'An', message: 'Hợp lệ' }) }));
  expect(screen.getByText('An')).toBeInTheDocument();
  vi.unstubAllGlobals();
});
