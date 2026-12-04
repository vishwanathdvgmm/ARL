"""Normalized domain error taxonomy for ARL model providers."""

from __future__ import annotations


class ModelProviderError(Exception):
    """Base exception for all normalized ARL model provider errors."""

    code: str = "model_provider_error"
    retryable: bool = False

    def __init__(
        self,
        message: str,
        *,
        code: str | None = None,
        retryable: bool | None = None,
    ) -> None:
        super().__init__(message)
        if code is not None:
            self.code = code
        if retryable is not None:
            self.retryable = retryable


class ModelAuthenticationError(ModelProviderError):
    """Missing or invalid provider credentials (non-retryable)."""

    code = "model_authentication_error"
    retryable = False


class ModelRateLimitError(ModelProviderError):
    """Upstream rate limit exceeded (retryable)."""

    code = "model_rate_limit_error"
    retryable = True

    def __init__(
        self, message: str, *, retry_after_seconds: float | None = None
    ) -> None:
        super().__init__(message)
        self.retry_after_seconds = retry_after_seconds


class ModelTimeoutError(ModelProviderError):
    """Provider request exceeded configured timeout (retryable)."""

    code = "model_timeout_error"
    retryable = True


class ModelCapabilityError(ModelProviderError):
    """Requested feature (tools, structured output, etc.) is unsupported by the model."""

    code = "model_capability_error"
    retryable = False


class ModelInvalidOutputError(ModelProviderError):
    """Model output failed structured schema validation (non-retryable)."""

    code = "model_invalid_output_error"
    retryable = False


class ModelProviderUnavailableError(ModelProviderError):
    """Network or upstream provider outage (retryable)."""

    code = "model_provider_unavailable_error"
    retryable = True


class ModelBudgetExceededError(ModelProviderError):
    """Project or cost policy budget exceeded (non-retryable)."""

    code = "model_budget_exceeded_error"
    retryable = False
