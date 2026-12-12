export interface Product {
  id: string
  seller_profile_id: string
  title: string
  description: string
  price: string
  price_minor_units: number
  currency: string
  discount_price: string | null
  discount_currency: string | null
  discount_percent: number
  stock_quantity: number
  category: string
  images: string[]
  status: string
  created_at: string
  updated_at: string
}

export interface ProductPayload {
  title: string
  description: string
  price: string
  currency: string
  stock_quantity: number
  category: string
  images: string[]
  discount_price?: string
  discount_currency?: string
}

export interface ProductList {
  items: Product[]
  total: number
  page: number
  page_size: number
}

export interface CatalogProduct {
  id: string
  title: string
  description: string
  price: string
  currency: string
  discount_price: string | null
  discount_currency: string | null
  discount_percent: number
  stock_quantity: number
  category: string
  images: string[]
  shop_name: string
  created_at: string
}

export interface CatalogParams {
  q: string
  category: string
  min_price: string
  max_price: string
  currency: string
  min_discount_percent: number | null
  page: number
  page_size: number
}

export interface CatalogList {
  items: CatalogProduct[]
  total: number
  page: number
  page_size: number
}
