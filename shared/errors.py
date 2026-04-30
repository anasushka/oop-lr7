class DomainError(Exception):
    """Base class for all domain exceptions. Carries HTTP status for the api layer."""

    def __init__(self, detail: str, status_code: int) -> None:
        self.detail = detail
        self.status_code = status_code
        super().__init__(detail)


class NotFoundError(DomainError):
    def __init__(self, detail: str = "Resource not found") -> None:
        super().__init__(detail, 404)


class ConflictError(DomainError):
    def __init__(self, detail: str = "Resource conflict") -> None:
        super().__init__(detail, 409)


class UnauthorizedError(DomainError):
    def __init__(self, detail: str = "Not authenticated") -> None:
        super().__init__(detail, 401)


class ForbiddenError(DomainError):
    def __init__(self, detail: str = "Not enough permissions") -> None:
        super().__init__(detail, 403)


class ValidationError(DomainError):
    def __init__(self, detail: str = "Validation failed") -> None:
        super().__init__(detail, 422)
