import { render, screen } from '@testing-library/react';
import App from './App';

test('renders home page', () => {
  render(<App />);
  const linkElement = screen.getByText(/eCommerce/i);
  expect(linkElement).toBeInTheDocument();
});
