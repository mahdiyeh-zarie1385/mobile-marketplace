"""Red tests for the buyer assistant system instruction and local fallback."""

from app.modules.ai.domain.system_prompt import build_system_instruction, price_in_toman
from app.modules.ai.infrastructure.local_provider import LocalAiProvider

RATES = {"EUR": "60000", "USD": "55000", "JPY": "400"}

PRODUCT = {
    "title": "قاب گوشی",
    "price_minor_units": 1999,
    "currency": "EUR",
    "discount_percent": 25,
    "stock_quantity": 0,
    "shop_name": "فروشگاه علی",
}


def test_system_instruction_contains_the_exact_rules() -> None:
    prompt = build_system_instruction([PRODUCT], RATES)

    assert "فقط محصولات موجود در کاتالوگ واقعی" in prompt
    assert "قیمت دقیق به تومان" in prompt
    assert "درصد تخفیف" in prompt
    assert "موجودی" in prompt
    assert "قاب گوشی" in prompt
    assert "1,199,400" in prompt


def test_price_in_toman_uses_configured_rates() -> None:
    assert price_in_toman(1999, "EUR", RATES) == 1_199_400
    assert price_in_toman(1000, "JPY", RATES) == 400_000


def test_local_provider_obeys_the_same_rules() -> None:
    provider = LocalAiProvider(RATES)

    answer = provider.answer("قاب گوشی", [PRODUCT])

    assert "قاب گوشی" in answer
    assert "1,199,400" in answer
    assert "25" in answer
    assert "ناموجود" in answer or "موجودی" in answer


def test_local_provider_reports_limited_stock() -> None:
    provider = LocalAiProvider(RATES)
    low_stock = {**PRODUCT, "stock_quantity": 2}

    answer = provider.answer("قاب", [low_stock])

    assert "محدود" in answer
