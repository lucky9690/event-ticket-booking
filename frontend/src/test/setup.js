import '@testing-library/jest-dom/vitest'
import { afterEach } from 'vitest'

// Every test starts without a saved login.
afterEach(() => {
  localStorage.clear()
})