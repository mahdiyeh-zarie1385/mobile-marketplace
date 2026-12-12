import { beforeEach, describe, expect, it } from 'vitest'

import { clearProductJsonLd, setProductJsonLd, setSeo } from '../../src/core/seo'
import { router } from '../../src/router'

const product = {
  title: 'قاب گوشی',
  description: 'قاب محافظ',
  images: ['https://cdn.example.com/case.jpg'],
  price: '19.99',
  currency: 'EUR',
  stock_quantity: 0,
  shop_name: 'فروشگاه علی',
}

describe('SEO helpers', () => {
  beforeEach(() => {
    document.head.innerHTML = ''
    clearProductJsonLd()
  })

  it('sets document title and meta description', () => {
    setSeo('قاب گوشی', 'خرید قاب گوشی با بهترین قیمت')

    expect(document.title).toBe('قاب گوشی')
    const meta = document.querySelector('meta[name="description"]')
    expect(meta?.getAttribute('content')).toBe('خرید قاب گوشی با بهترین قیمت')
  })

  it('writes Product JSON-LD with honest availability', () => {
    setProductJsonLd(product)

    const script = document.getElementById('product-jsonld')
    expect(script).not.toBeNull()
    const data = JSON.parse(script?.textContent ?? '{}')
    expect(data['@type']).toBe('Product')
    expect(data.name).toBe('قاب گوشی')
    expect(data.offers.price).toBe('19.99')
    expect(data.offers.priceCurrency).toBe('EUR')
    expect(data.offers.availability).toContain('OutOfStock')
  })

  it('updates instead of duplicating the JSON-LD script', () => {
    setProductJsonLd(product)
    setProductJsonLd({ ...product, stock_quantity: 5 })

    expect(document.querySelectorAll('#product-jsonld')).toHaveLength(1)
    const data = JSON.parse(
      document.getElementById('product-jsonld')?.textContent ?? '{}',
    )
    expect(data.offers.availability).toContain('InStock')
  })

  it('defines SEO metadata on the product detail route', () => {
    const route = router.getRoutes().find((item) => item.path === '/products/:id')

    expect(route?.meta.seoTitle).toBeTruthy()
  })
})
