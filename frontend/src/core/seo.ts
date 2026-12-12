export interface SeoProduct {
  title: string
  description: string
  images: string[]
  price: string
  currency: string
  stock_quantity: number
  shop_name: string
}

const JSON_LD_ID = 'product-jsonld'

export function setSeo(title: string, description: string): void {
  document.title = title

  let meta = document.querySelector<HTMLMetaElement>('meta[name="description"]')
  if (!meta) {
    meta = document.createElement('meta')
    meta.setAttribute('name', 'description')
    document.head.appendChild(meta)
  }
  meta.setAttribute('content', description)
}

export function clearProductJsonLd(): void {
  document.getElementById(JSON_LD_ID)?.remove()
}

export function setProductJsonLd(product: SeoProduct): void {
  clearProductJsonLd()

  const script = document.createElement('script')
  script.id = JSON_LD_ID
  script.type = 'application/ld+json'
  script.textContent = JSON.stringify({
    '@context': 'https://schema.org',
    '@type': 'Product',
    name: product.title,
    description: product.description,
    image: product.images,
    brand: { '@type': 'Brand', name: product.shop_name },
    offers: {
      '@type': 'Offer',
      price: product.price,
      priceCurrency: product.currency,
      availability:
        product.stock_quantity > 0
          ? 'https://schema.org/InStock'
          : 'https://schema.org/OutOfStock',
    },
  })
  document.head.appendChild(script)
}
