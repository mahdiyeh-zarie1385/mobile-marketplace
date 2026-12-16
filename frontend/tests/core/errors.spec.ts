import { describe, expect, it } from 'vitest'

import { apiErrorMessage } from '../../src/core/errors'

const fallback = 'ایجاد کوپن ناموفق بود.'

describe('apiErrorMessage', () => {
  it('uses the backend envelope message when present', () => {
    expect(
      apiErrorMessage(
        { response: { data: { error: { code: 'VALIDATION_ERROR', message: 'Bad expiry' } } } },
        fallback,
      ),
    ).toBe('Bad expiry')
  })

  it('uses a plain FastAPI detail message when present', () => {
    expect(apiErrorMessage({ response: { data: { detail: 'Not authenticated' } } }, fallback)).toBe(
      'Not authenticated',
    )
  })

  it('includes the status when the body has no usable message', () => {
    expect(apiErrorMessage({ response: { status: 500, data: {} } }, fallback)).toBe(
      'ایجاد کوپن ناموفق بود. (500)',
    )
  })

  it('returns the fallback when there is no response', () => {
    expect(apiErrorMessage(new Error('Network down'), fallback)).toBe(fallback)
  })
})
