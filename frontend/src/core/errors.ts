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
}

interface ApiFailure {
  response?: { data?: { error?: { code?: string } } }
}

export function mapAuthError(error: unknown): string {
  const code = (error as ApiFailure)?.response?.data?.error?.code
  return (code && MESSAGES[code]) || 'Something went wrong. Please try again.'
}
