export interface ContactInfo {
  email?: string
  phone?: string
  website?: string
}

export interface SellerProfilePayload {
  name: string
  shop_name: string
  bio: string
  contact_info: ContactInfo
}

export interface SellerProfile extends SellerProfilePayload {
  id: string
  user_id: string
  slug: string
  status: string
  created_at: string
  updated_at: string
}

export interface PublicSellerProfile {
  id: string
  name: string
  shop_name: string
  slug: string
  bio: string
  contact_info: ContactInfo
  created_at: string
}
