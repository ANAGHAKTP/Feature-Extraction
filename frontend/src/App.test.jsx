import { describe, it, expect, beforeEach, vi } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import '@testing-library/jest-dom';
import App from './App';
import axios from 'axios';

// Mock axios
vi.mock('axios');

describe('App', () => {
  beforeEach(() => {
    // Clear all mocks before each test
    vi.clearAllMocks();
  });

  it('renders the component correctly', () => {
    render(<App />);
    expect(screen.getByText('Feature Extraction Engine')).toBeInTheDocument();
  });

  it('handles file selection', () => {
    render(<App />);

    // Simulate file input change
    const file = new File(['hello'], 'hello.png', { type: 'image/png' });
    const input = document.querySelector('input[type="file"]');

    Object.defineProperty(input, 'files', {
      value: [file],
    });

    fireEvent.change(input);

    // Check if "extract features ✨" button appears
    expect(screen.getByText('extract features ✨')).toBeInTheDocument();
  });

  it('handles API error on upload (simulated error response)', async () => {
    // Mock axios post to return a rejected promise with a simulated error response
    axios.post.mockRejectedValueOnce({
      response: {
        status: 500,
        data: { error: 'Simulated Server Error' }
      },
      message: 'Network Error'
    });

    render(<App />);

    // Select a file
    const file = new File(['hello'], 'hello.png', { type: 'image/png' });
    const input = document.querySelector('input[type="file"]');
    Object.defineProperty(input, 'files', { value: [file] });
    fireEvent.change(input);

    // Click upload
    const uploadBtn = screen.getByText('extract features ✨');
    fireEvent.click(uploadBtn);

    // Check if error message is displayed
    await waitFor(() => {
      expect(screen.getByText(/Network Error \(Status: 500\): Simulated Server Error/i)).toBeInTheDocument();
    });
  });
});
