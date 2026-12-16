"""Red tests for coupon validation, admin management, and cart discount (F-032)."""

from datetime import date, timedelta
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

import app.api.dependencies as deps
from app.main import create_app
from app.modules.coupons.application.apply_coupon import ApplyCoupon
from app.modules.coupons.application.manage_coupons import (
    CreateCoupon,
    DeactivateCoupon,
    ListCoupons,
)
from app.modules.coupons.domain.coupon import create_coupon
from app.modules.coupons.domain.errors import (
    CouponInvalidError,
    CouponNotFoundError,
    CouponValidationError,
)
from app.modules.identity.application.register_user import RegisterUser
from app.modules.identity.domain.user import User
from tests.fakes import (
    FakeAuditLogRepository,
    FakeCouponRepository,
    FakePasswordHasher,
    FakeUserRepository,
    make_user,
)

BUYER = make_user(email="buyer@example.com", roles=("buyer",))
ADMIN = make_user(email="admin@example.com", roles=("admin",))

LINES = [
    {"title": "قاب", "unit_price_minor_units": 20000, "currency": "IRR", "quantity": 1}
]


def future_date() -> date:
    return date.today() + timedelta(days=30)


def future() -> str:
    return future_date().isoformat()


def future_us() -> str:
    day = future_date()
    return f"{day.month:02d}/{day.day:02d}/{day.year}"


def test_create_coupon_normalizes_code_and_validates_percentage() -> None:
    coupon = create_coupon("  sazan-25 ", 25, future())

    assert coupon.code == "SAZAN-25"
    assert coupon.discount_percentage == 25
    assert coupon.is_active is True

    with pytest.raises(CouponValidationError):
        create_coupon("x", 25, future())
    with pytest.raises(CouponValidationError):
        create_coupon("CODE", 0, future())
    with pytest.raises(CouponValidationError):
        create_coupon("CODE", 101, future())


def test_create_coupon_accepts_common_date_formats() -> None:
    day = future_date()
    assert create_coupon("OFF10", 20, future_us()).expiry_date == day
    assert create_coupon("OFF10", 20, day.isoformat()).expiry_date == day
    assert create_coupon("OFF10", 20, day.strftime("%Y/%m/%d")).expiry_date == day


def test_create_coupon_rejects_past_expiry_but_allows_today() -> None:
    with pytest.raises(CouponValidationError, match="today or in the future"):
        create_coupon("OFF10", 20, "12/14/2026")

    yesterday = (date.today() - timedelta(days=1)).isoformat()
    with pytest.raises(CouponValidationError, match="today or in the future"):
        create_coupon("OFF10", 20, yesterday)

    # A coupon expiring today is still usable until the day ends (is_usable uses >=).
    assert create_coupon("OFF10", 20, date.today().isoformat()).expiry_date == date.today()


def test_create_coupon_rejects_invalid_expiry_with_clear_message() -> None:
    with pytest.raises(CouponValidationError, match=r"YYYY-MM-DD.*MM/DD/YYYY"):
        create_coupon("OFF10", 20, "14/12/2026")
    with pytest.raises(CouponValidationError, match=r"YYYY-MM-DD.*MM/DD/YYYY"):
        create_coupon("OFF10", 20, "  ")
    with pytest.raises(CouponValidationError, match=r"YYYY-MM-DD.*MM/DD/YYYY"):
        create_coupon("OFF10", 20, "not-a-date")


def test_admin_create_coupon_endpoint_accepts_us_date_format() -> None:
    client, _ = build_client(ADMIN)

    response = client.post(
        "/api/v1/admin/coupons",
        json={
            "code": "off10",
            "discount_percentage": 20,
            "expiry_date": future_us(),
        },
    )

    assert response.status_code == 201
    assert response.json()["code"] == "OFF10"
    assert response.json()["expiry_date"] == future_date().isoformat()


def test_admin_create_coupon_endpoint_rejects_past_expiry() -> None:
    client, _ = build_client(ADMIN)

    response = client.post(
        "/api/v1/admin/coupons",
        json={"code": "off10", "discount_percentage": 20, "expiry_date": "12/14/2026"},
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"
    assert "today or in the future" in response.json()["error"]["message"]


def test_apply_coupon_calculates_discount_in_minor_units() -> None:
    repo = FakeCouponRepository()
    repo.add(create_coupon("SAZAN25", 25, future()))

    result = ApplyCoupon(repo).execute(" sazan25 ", LINES)

    assert result.original_total == 20000
    assert result.discount_amount == 5000
    assert result.final_total == 15000
    assert result.currency == "IRR"


def test_inactive_and_expired_coupons_are_rejected() -> None:
    repo = FakeCouponRepository()
    inactive = create_coupon("OFF", 10, future())
    inactive.is_active = False
    repo.add(inactive)
    # Creation now rejects past dates, so simulate a coupon that expired over time.
    expired = create_coupon("OLD", 10, future())
    expired.expiry_date = date.today() - timedelta(days=1)
    repo.add(expired)

    with pytest.raises(CouponInvalidError):
        ApplyCoupon(repo).execute("OFF", LINES)
    with pytest.raises(CouponInvalidError):
        ApplyCoupon(repo).execute("OLD", LINES)


def test_unknown_coupon_is_rejected() -> None:
    with pytest.raises(CouponNotFoundError):
        ApplyCoupon(FakeCouponRepository()).execute("MISSING", LINES)


def test_admin_can_create_list_and_deactivate() -> None:
    repo = FakeCouponRepository()
    audit = FakeAuditLogRepository()

    created = CreateCoupon(repo, audit).execute(
        ADMIN.id, "WELCOME10", 10, future()
    )
    assert created.code == "WELCOME10"
    assert ListCoupons(repo).execute().items[0].code == "WELCOME10"

    deactivated = DeactivateCoupon(repo, audit).execute(ADMIN.id, created.id)
    assert deactivated.is_active is False
    assert len(audit.entries) == 2  # type: ignore[attr-defined]


def build_client(current_user: User):
    app = create_app()
    coupons = FakeCouponRepository()
    audit = FakeAuditLogRepository()
    app.dependency_overrides[deps.get_coupon_repository] = lambda: coupons
    app.dependency_overrides[deps.get_audit_log_repository] = lambda: audit
    app.dependency_overrides[deps.get_current_user] = lambda: current_user
    return TestClient(app), coupons


def test_admin_coupon_endpoints_and_buyer_block() -> None:
    client, _ = build_client(ADMIN)

    response = client.post(
        "/api/v1/admin/coupons",
        json={"code": "admin10", "discount_percentage": 10, "expiry_date": future()},
    )
    assert response.status_code == 201
    assert response.json()["code"] == "ADMIN10"
    assert client.get("/api/v1/admin/coupons").status_code == 200

    buyer_client, _ = build_client(BUYER)
    assert buyer_client.get("/api/v1/admin/coupons").status_code == 403


def test_buyer_apply_coupon_endpoint() -> None:
    client, coupons = build_client(BUYER)
    coupons.add(create_coupon("CART20", 20, future()))

    response = client.post(
        "/api/v1/cart/apply-coupon",
        json={"code": "cart20", "items": LINES},
    )

    assert response.status_code == 200
    assert response.json()["discount_amount"] == 4000
    assert response.json()["final_total"] == 16000


def test_buyer_apply_invalid_coupon_endpoint() -> None:
    client, _ = build_client(BUYER)

    response = client.post(
        "/api/v1/cart/apply-coupon", json={"code": "NOPE", "items": LINES}
    )

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "COUPON_NOT_FOUND"
