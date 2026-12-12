import { flushPromises, mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { beforeEach, describe, expect, it, vi } from 'vitest'

vi.mock('../../src/modules/ai/api', () => ({
  aiApi: {
    generateDescription: vi.fn(),
    ask: vi.fn(),
  },
}))

import AssistantWidget from '../../src/components/ui/AssistantWidget.vue'
import { aiApi } from '../../src/modules/ai/api'
import ProductFormPage from '../../src/modules/catalog/pages/ProductFormPage.vue'

const mockedAi = vi.mocked(aiApi)

describe('AI features', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    vi.clearAllMocks()
  })

  it('generates a product description from the title', async () => {
    mockedAi.generateDescription.mockResolvedValue({
      description: 'توضیح هوشمند محصول',
      ai_mode: 'local',
    })
    const wrapper = mount(ProductFormPage, { props: { id: null } })
    await wrapper.get('input[name="title"]').setValue('قاب گوشی')

    await wrapper.get('[data-test="generate-description"]').trigger('click')
    await flushPromises()

    expect(mockedAi.generateDescription).toHaveBeenCalledWith('قاب گوشی')
    expect((wrapper.get('textarea[name="description"]').element as HTMLTextAreaElement).value).toBe(
      'توضیح هوشمند محصول',
    )
  })

  it('answers a buyer question in the assistant widget', async () => {
    mockedAi.ask.mockResolvedValue({
      answer: 'قاب گوشی ۱,۱۹۹,۴۰۰ تومان، تخفیف ۲۵٪، ناموجود.',
      ai_mode: 'local',
    })
    const wrapper = mount(AssistantWidget)
    await wrapper.get('[data-test="assistant-open"]').trigger('click')
    await wrapper.get('[data-test="assistant-input"]').setValue('قاب گوشی')

    await wrapper.get('[data-test="assistant-send"]').trigger('click')
    await flushPromises()

    expect(mockedAi.ask).toHaveBeenCalledWith('قاب گوشی')
    expect(wrapper.get('[data-test="assistant-answer"]').text()).toContain('تومان')
  })
})
