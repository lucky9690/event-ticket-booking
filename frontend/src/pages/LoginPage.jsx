import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { tokenStore } from '../api.js'
import { AuthProvider } from '../auth.jsx'
import LoginPage from './LoginPage.jsx'

const json = (body, status = 200) =>
  new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  })

const asha = { id: '1', name: 'Asha', email: 'asha@example.com', role: 'user' }

function renderLoginPage() {
  render(
    <MemoryRouter initialEntries={['/login']}>
      <AuthProvider>
        <Routes>
          <Route path="/login" element={<LoginPage />} />
          <Route path="/" element={<p>Home page</p>} />
        </Routes>
      </AuthProvider>
    </MemoryRouter>,
  )
}

async function fillInAndSubmit() {
  const user = userEvent.setup()
  await user.type(screen.getByLabelText(/email/i), 'asha@example.com')
  await user.type(screen.getByLabelText(/password/i), 'Secret123')
  await user.click(screen.getByRole('button', { name: /log in/i }))
}

describe('LoginPage', () => {
  beforeEach(() => {
    vi.stubGlobal('fetch', vi.fn())
  })
  afterEach(() => {
    vi.unstubAllGlobals()
  })

  it('logs in, saves the token and opens the home page', async () => {
    fetch.mockImplementation(async (url) =>
      url.endsWith('/api/auth/login')
        ? json({ access_token: 'abc', token_type: 'bearer' })
        : json(asha),
    )
    renderLoginPage()

    await fillInAndSubmit()

    expect(await screen.findByText('Home page')).toBeInTheDocument()
    expect(tokenStore.get()).toBe('abc')
  })

  it('shows the error and stays on the page when the login is wrong', async () => {
    fetch.mockImplementation(async () =>
      json({ detail: 'Invalid email or password' }, 401),
    )
    renderLoginPage()

    await fillInAndSubmit()

    expect(await screen.findByText('Invalid email or password')).toBeInTheDocument()
    expect(screen.queryByText('Home page')).not.toBeInTheDocument()
    expect(tokenStore.get()).toBeNull()
  })
})