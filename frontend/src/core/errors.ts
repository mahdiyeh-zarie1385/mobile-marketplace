const MESSAGES: Record<string, string> = {
  AUTH_INVALID_CREDENTIALS: 'Invalid email or password.',
  AUTH_EMAIL_ALREADY_EXISTS: 'An account with this email already exists.',
  AUTH_INVALID_TOKEN: 'Your session has expired. Please sign in again.',
  AUTH_RATE_LIMITED: 'Too many attempts. Please try again later.',
  VALIDATION_ERROR: 'Please check your input and try again.',
  SELLER_PROFILE_ALREADY_EXISTS: 'A seller profile already exists for this account.',
  SELLER_PROFILE_NOT_FOUND: 'Seller not found.',
  SELLER_PROFILE_ERROR: 'Unable to save the seller profile.',
  PRODUCT_FORBIDDEN: 'Only sellers can manage products.',
  PRODUCT_NOT_FOUND: 'Product not found.',
  PRODUCT_ERROR: 'Unable to save the product.',
  COUPON_NOT_FOUND: 'کد کوپن یافت نشد.',
  COUPON_INVALID: 'کد کوپن نامعتبر یا منقضی است.',
  COUPON_ERROR: 'اعمال کوپن ناموفق بود.',
}

interface ApiFailure {
  response?: { data?: { error?: { code?: string } } }
}

export function mapAuthError(error: unknown): string {
  const code = (error as ApiFailure)?.response?.data?.error?.code
  return (code && MESSAGES[code]) || 'Something went wrong. Please try again.'
}

interface ApiMessageFailure {
  response?: {
    status?: number
    data?: { error?: { message?: unknown }; detail?: unknown }
  }
}

/** Prefer the server's explicit message so validation failures are diagnosable. */
export function apiErrorMessage(error: unknown, fallback: string): string {
  const failure = (error as ApiMessageFailure)?.response
  const message = failure?.data?.error?.message ?? failure?.data?.detail
  if (typeof message === 'string' && message.trim()) return message
  return failure?.status ? `${fallback} (${failure.status})` : fallback
}

const PERSIAN_MESSAGES: Record<string, string> = {
  AUTH_INVALID_CREDENTIALS: 'ایمیل یا رمز عبور اشتباه است.',
  AUTH_EMAIL_ALREADY_EXISTS: 'حسابی با این ایمیل از قبل وجود دارد.',
  AUTH_INVALID_TOKEN: 'جلسه شما منقضی شده است. لطفاً دوباره وارد شوید.',
  AUTH_RATE_LIMITED: 'تلاش‌های زیادی انجام شد. لطفاً کمی بعد دوباره تلاش کنید.',
  VALIDATION_ERROR: 'لطفاً ورودی‌های خود را بررسی کنید.',
  COUPON_NOT_FOUND: 'کد کوپن یافت نشد.',
  COUPON_INVALID: 'کد کوپن نامعتبر یا منقضی است.',
  COUPON_ERROR: 'اعمال کوپن ناموفق بود.',
}

// Used only by the Persian auth pages so other modules keep their existing messages.
export function mapAuthErrorFa(error: unknown): string {
  const code = (error as ApiFailure)?.response?.data?.error?.code
  return (
    (code && PERSIAN_MESSAGES[code]) ||
    'مشکلی پیش آمد. لطفاً دوباره تلاش کنید.'
  )
}
