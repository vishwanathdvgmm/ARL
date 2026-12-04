"""ARL-owned model provider domain contracts and error taxonomy."""

from arl.domain.models.errors import (
    ModelAuthenticationError,
    ModelBudgetExceededError,
    ModelCapabilityError,
    ModelInvalidOutputError,
    ModelProviderError,
    ModelProviderUnavailableError,
    ModelRateLimitError,
    ModelTimeoutError,
)
from arl.domain.models.protocol import (
    ModelCapabilities,
    ModelMessage,
    ModelProvider,
    ModelRequest,
    ModelResponse,
    ModelUsage,
    ProviderHealth,
    ToolCall,
    ToolDefinition,
)

__all__ = [
    "ModelAuthenticationError",
    "ModelBudgetExceededError",
    "ModelCapabilities",
    "ModelCapabilityError",
    "ModelInvalidOutputError",
    "ModelMessage",
    "ModelProvider",
    "ModelProviderError",
    "ModelProviderUnavailableError",
    "ModelRateLimitError",
    "ModelRequest",
    "ModelResponse",
    "ModelTimeoutError",
    "ModelUsage",
    "ProviderHealth",
    "ToolCall",
    "ToolDefinition",
]
