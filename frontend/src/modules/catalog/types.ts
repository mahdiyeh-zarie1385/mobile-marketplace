export interface Product {
  id: string
  seller_profile_id: string
  title: string
  description: string
  price: string
  price_minor_units: number
  currency: string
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
}

export interface ProductList {
  items: Product[]
  total: number
  page: number
  page_size: number
}
