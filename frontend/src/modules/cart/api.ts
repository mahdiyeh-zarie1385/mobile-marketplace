import { apiClient } from '../../services/api/client'

export interface CartLinePayload {
  title: string
  unit_price_minor_units: number
  currency: string
  quantity: number
}

export interface CouponResult {
  original_total: number
  discount_amount: number
  final_total: number
  currency: string
  coupon_code: string
}

export const cartApi = {
  applyCoupon(code: string, items: CartLinePayload[]): Promise<CouponResult> {
    return apiClient.post<CouponResult>('/cart/apply-coupon', { code, items })
  },
}
