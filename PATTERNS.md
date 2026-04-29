# Design Patterns

## Strategy — Pricing

**File:** `shared/pricing.py`

Three concrete strategies implement a common `PricingStrategy` interface:

| Strategy | Class | Rule |
|---|---|---|
| Hourly | `HourlyPricing` | `hourly_rate × hours` |
| Daily | `DailyPricing` | `daily_rate × days` |
| Monthly | `MonthlyPricing` | `monthly_rate × months (30 d)` |

The caller selects the strategy by passing a `RateType` enum to `calculate_cost()`. Adding a new pricing tier requires only a new class — no changes to the booking logic.

## Repository — Data Access

**Files:** `clients/user_repository.py`, `clients/zone_repository.py`, `clients/booking_repository.py`

Each repository hides all SQLAlchemy queries behind a typed Python interface. Controllers depend on repository methods, not on `Session` or SQL. This makes the data layer swappable (e.g., switching from SQLite to PostgreSQL) without touching business logic, and trivially mockable in tests.

## Dependency Injection — FastAPI DI

**File:** `api/dependencies.py`

`get_current_user` and `get_admin_user` are FastAPI dependencies injected into route handlers. Controllers receive the ORM session via `Depends(get_session)`. In tests, `app.dependency_overrides[get_session]` replaces the real session with an in-memory one — zero coupling between test setup and production code.

## Layer Separation (Clean Architecture)

The dependency rule is enforced structurally:

```
api  →  controllers  →  clients  →  models
                ↘               ↗
                    shared
```

- `models` knows nothing about any other layer.
- `clients` imports only `models`.
- `controllers` import `clients` and `models`.
- `api` imports `controllers` and `models`; never touches `clients` directly.
- `shared` (errors, responses, pricing, security) is a horizontal utility layer imported by any layer that needs it — it imports nothing from the other four layers.
