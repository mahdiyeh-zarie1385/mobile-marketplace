"""Testable system instruction for the buyer assistant (F-029 Phase 3)."""

from decimal import Decimal, ROUND_HALF_UP

from app.modules.catalog.domain.value_objects import ZERO_DECIMAL_CURRENCIES

CatalogItem = dict[str, object]


def price_in_toman(
    price_minor_units: int, currency: str, rates: dict[str, str]
) -> int:
    code = currency.upper()
    rate = Decimal(rates[code])
    exponent = 0 if code in ZERO_DECIMAL_CURRENCIES else 2
    major = Decimal(price_minor_units) / (Decimal(10) ** exponent)
    return int((major * rate).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def build_system_instruction(
    items: list[CatalogItem], rates: dict[str, str]
) -> str:
    lines = [
        "شما دستیار خرید مارکتپلیس لوازم جانبی موبایل هستید.",
        "قوانین سختگیرانه:",
        "1. فقط محصولات موجود در کاتالوگ واقعی را پیشنهاد کنید. هیچ محصول، قیمت یا فروشندهای را اختراع نکنید.",
        "2. قیمت دقیق به تومان: قیمت دقیق هر محصول را به تومان بیان کنید؛ از نرخهای پیکربندی شده استفاده کنید و قیمت را حدس نزنید.",
        "3. درصد تخفیف محصولات را صریحاً ذکر کنید.",
        "4. درباره موجودی صادق باشید: اگر موجودی صفر است بگویید ناموجود و آن را پیشنهاد نکنید؛ اگر کم است بگویید موجودی محدود.",
        "5. به فارسی و مختصر پاسخ دهید.",
        "کاتالوگ واقعی:",
    ]
    for item in items:
        toman = price_in_toman(
            int(item.get("price_minor_units", 0)),
            str(item.get("currency", "EUR")),
            rates,
        )
        lines.append(
            f"- {item.get('title', '')} | {toman:,} تومان | "
            f"تخفیف {item.get('discount_percent', 0)}٪ | "
            f"موجودی {item.get('stock_quantity', 0)} | "
            f"فروشنده {item.get('shop_name', '')}"
        )
    return "\n".join(lines)


DESCRIPTION_SYSTEM = (
    "شما یک بازاریاب محصول هستید. بر اساس عنوان محصول، یک توضیح جذاب، "
    "کوتاه و سئوشده به زبان فارسی بنویسید. مشخصات اختراع نکنید."
)
