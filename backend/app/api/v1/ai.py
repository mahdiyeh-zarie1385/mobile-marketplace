"""AI endpoints: seller description generation and buyer assistant chat."""

from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.dependencies import (
    get_ai_provider,
    get_current_seller_profile,
    get_product_repository,
    get_rate_limiter,
)
from app.api.v1.schemas import (
    AiChatRequest,
    AiChatResponse,
    AiDescriptionRequest,
    AiDescriptionResponse,
)
from app.modules.ai.application.ask_assistant import AskAssistant
from app.modules.ai.application.generate_description import GenerateDescription
from app.modules.ai.ports.ai_provider import AiTextProvider
from app.modules.catalog.ports.product_repository import ProductRepository
from app.modules.identity.ports.rate_limiter import RateLimiter

router = APIRouter(prefix="/api/v1/ai", tags=["ai"])


@router.post("/chat", response_model=AiChatResponse)
def chat(
    payload: AiChatRequest,
    provider: Annotated[AiTextProvider, Depends(get_ai_provider)],
    repository: Annotated[ProductRepository, Depends(get_product_repository)],
    limiter: Annotated[RateLimiter, Depends(get_rate_limiter)],
) -> AiChatResponse:
    limiter.check("ai:chat")
    result = AskAssistant(provider, repository).execute(payload.question)
    return AiChatResponse(answer=result.answer, ai_mode=result.ai_mode)


@router.post("/description", response_model=AiDescriptionResponse)
def description(
    payload: AiDescriptionRequest,
    seller_profile: Annotated[dict[str, object], Depends(get_current_seller_profile)],
    provider: Annotated[AiTextProvider, Depends(get_ai_provider)],
    limiter: Annotated[RateLimiter, Depends(get_rate_limiter)],
) -> AiDescriptionResponse:
    limiter.check(f"ai:description:{seller_profile['id']}")
    result = GenerateDescription(provider).execute(payload.title)
    return AiDescriptionResponse(
        description=result.description, ai_mode=result.ai_mode
    )
