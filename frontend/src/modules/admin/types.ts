export interface AdminCoupon {
  id: string
  code: string
  discount_percentage: number
  is_active: boolean
  expiry_date: string
  created_at: string
}

export interface AdminUser {
  id: string
  email: string
  roles: string[]
  status: string
  email_verified: boolean
  created_at: string
}

export interface AdminSeller {
  id: string
  user_id: string
  name: string
  shop_name: string
  slug: string
  bio: string
  contact_info: Record<string, string>
  status: string
  created_at: string
}

export interface AdminProduct {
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
}

export interface AdminPage<T> {
  items: T[]
  total: number
  page: number
  page_size: number
}
