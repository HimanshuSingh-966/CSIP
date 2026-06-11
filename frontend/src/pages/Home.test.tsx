import { describe, it, expect } from 'vitest'
import { render, screen } from '@testing-library/react'
import { BrowserRouter } from 'react-router-dom'
import { Home } from './Home'

describe('Home', () => {
  it('renders hero and CTA', () => {
    render(
      <BrowserRouter>
        <Home />
      </BrowserRouter>,
    )
    expect(screen.getByText(/Grow Smarter/i)).toBeInTheDocument()
    expect(screen.getByRole('link', { name: /Start Soil Analysis/i })).toBeInTheDocument()
  })
})
