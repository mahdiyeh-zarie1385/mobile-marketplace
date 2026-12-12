import { createPinia, setActivePinia } from 'pinia'
import { beforeEach, describe, expect, it } from 'vitest'

import { useToastStore } from '../../src/stores/toast'

describe('toast store', () => {
  beforeEach(() => setActivePinia(createPinia()))

  it('records success and error notifications', () => {
    const toast = useToastStore()

    toast.success('محصول ذخیره شد')
    toast.error('خطا در ذخیره')

    expect(toast.items).toHaveLength(2)
    expect(toast.items[0].type).toBe('success')
    expect(toast.items[1].type).toBe('error')
  })

  it('dismisses a notification by id', () => {
    const toast = useToastStore()
    toast.success('انجام شد')
    const id = toast.items[0].id

    toast.dismiss(id)

    expect(toast.items).toHaveLength(0)
  })
})
