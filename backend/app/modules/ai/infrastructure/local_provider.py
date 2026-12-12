"""Deterministic local fallback that obeys the assistant system rules."""

from app.modules.ai.domain.system_prompt import CatalogItem, build_system_instruction, price_in_toman
from app.modules.ai.ports.ai_provider import AiTextProvider


class LocalAiProvider(AiTextProvider):
    mode = "local"

    def __init__(self, rates: dict[str, str]) -> None:
        self._rates = rates

    def complete(self, system: str, user: str) -> str:
        title = user.strip() or "محصول"
        return (
            f"توضیح پیشنهادی برای {title}: یک محصول کاربردی، با کیفیت و مناسب "
            "برای استفاده روزانه. این متن پیشنهادی است و مشخصات اضافی اختراع نشده است."
        )

    def answer(self, question: str, items: list[CatalogItem]) -> str:
        tokens = [token for token in question.strip().lower().split() if len(token) > 2]
        matches = [
            item
            for item in items
            if any(token in str(item.get("title", "")).lower() for token in tokens)
        ] or items[:2]

        if not matches:
            return "محصولی در کاتالوگ واقعی یافت نشد."

        parts: list[str] = []
        for item in matches[:3]:
            toman = price_in_toman(
                int(item.get("price_minor_units", 0)),
                str(item.get("currency", "EUR")),
                self._rates,
            )
            discount = item.get("discount_percent", 0)
            stock = int(item.get("stock_quantity", 0))
            availability = "ناموجود" if stock <= 0 else (
                "موجودی محدود" if stock <= 5 else "موجود"
            )
            parts.append(
                f"{item.get('title', '')}: {toman:,} تومان، تخفیف {discount}٪، {availability}."
            )
        return " ".join(parts)


def system_for(items: list[CatalogItem], rates: dict[str, str]) -> str:
    return build_system_instruction(items, rates)
