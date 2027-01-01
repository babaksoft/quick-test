"""Capabilities and dated pricing for models used in the labs."""

from collections.abc import Mapping
from datetime import date
from decimal import Decimal
from importlib.resources import files
from types import MappingProxyType
from typing import Annotated, Self

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    NonNegativeInt,
    PositiveInt,
    model_validator,
)

Rate = Annotated[Decimal, Field(ge=0, allow_inf_nan=False)]
ModelId = Annotated[
    str, Field(min_length=1, max_length=512, pattern=r"^[A-Za-z0-9][A-Za-z0-9._:/@-]*$")
]


class TokenUsage(BaseModel):
    """Billable token counts reported by the provider for one response.

    Attributes:
        input_tokens:
            Total input tokens across all billing categories.
        output_tokens:
            Total billed output tokens, including any reasoning tokens.
        cached_input_tokens:
            Input tokens read from cache, if reported.
        cache_write_tokens:
            Input tokens written to cache, if reported.
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    input_tokens: NonNegativeInt = Field(description="Total billed input tokens.")
    output_tokens: NonNegativeInt = Field(
        description="Total billed output tokens, including reasoning tokens."
    )
    cached_input_tokens: NonNegativeInt | None = Field(
        default=None, description="Input tokens read from cache, if reported."
    )
    cache_write_tokens: NonNegativeInt | None = Field(
        default=None, description="Input tokens written to cache, if reported."
    )


class TokenRates(BaseModel):
    """Prices in USD per million tokens for one model and rate tier.

    Attributes:
        input:
            Rate for input that is neither read from nor written to cache.
        cached_input:
            Rate for input read from cache.
        output:
            Rate for billed model output.
        cache_write:
            Total rate for input written to cache.
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    input: Rate = Field(description="USD per million ordinary input tokens.")
    cached_input: Rate = Field(description="USD per million cache-read input tokens.")
    output: Rate = Field(description="USD per million billed output tokens.")
    cache_write: Rate = Field(description="USD per million cache-write input tokens.")

    def cost(self, usage: TokenUsage) -> Decimal | None:
        """Calculate the cost of the reported token breakdown.

        Args:
            usage:
                Provider-reported token counts for one response.

        Returns:
            Cost in USD, or None when a cache count is unavailable.

        Raises:
            ValueError:
                If the cache counts exceed total input tokens.
        """
        cached = usage.cached_input_tokens
        writes = usage.cache_write_tokens
        if cached is None or writes is None:
            return None
        uncached = usage.input_tokens - cached - writes
        if uncached < 0:
            raise ValueError("Cache reads and writes exceed total input tokens.")
        return (
            uncached * self.input
            + cached * self.cached_input
            + writes * self.cache_write
            + usage.output_tokens * self.output
        ) / Decimal(1_000_000)


class CostProfile(BaseModel):
    """Standard API rates and the date they were verified with the provider.

    Attributes:
        as_of:
            Date the provider's published rates were verified.
        source_url:
            Official provider pricing page.
        rates:
            Rates for requests at or below the long-context threshold.
        long_context_threshold:
            Largest input token count at the base rates.
        long_context_rates:
            Rates applied above the threshold.
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    as_of: date = Field(description="Date the published rates were verified.")
    source_url: str = Field(
        min_length=9,
        max_length=2048,
        pattern=r"^https://[^\s]+$",
        description="HTTPS URL of the official provider pricing page.",
    )
    rates: TokenRates = Field(description="Base rates for standard API requests.")
    long_context_threshold: PositiveInt = Field(
        description="Maximum input token count eligible for the base rates."
    )
    long_context_rates: TokenRates = Field(
        description="Rates for the whole request above the input token threshold."
    )

    def rates_for(self, input_tokens: int) -> TokenRates:
        """Choose the applicable rate tier.

        Args:
            input_tokens:
                Total input tokens, including cached tokens.

        Returns:
            The rates for the supplied input token count.
        """
        if input_tokens > self.long_context_threshold:
            return self.long_context_rates
        return self.rates


class ModelSpec(BaseModel):
    """Capabilities, token limits, and rates for a provider's model.

    Attributes:
        provider:
            Registry identifier for the API provider.
        model_id:
            Identifier to send to the provider.
        streaming:
            Whether the model produces streaming responses.
        structured_outputs:
            Whether the model supports schema-constrained output.
        function_calling:
            Whether the model can request calls to client tools.
        image_input:
            Whether the model accepts images as input.
        context_window:
            Maximum combined input and output tokens.
        max_output_tokens:
            Maximum output tokens in one response.
        pricing:
            Dated provider rates for this model.
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    provider: str = Field(
        min_length=1,
        max_length=64,
        pattern=r"^[a-z][a-z0-9_-]*$",
        description="Lowercase registry identifier for the provider.",
    )
    model_id: ModelId = Field(description="Model identifier accepted by the provider.")
    streaming: bool = Field(description="Whether streaming responses are supported.")
    structured_outputs: bool = Field(
        description="Whether schema-constrained output is supported."
    )
    function_calling: bool = Field(
        description="Whether calls to client-defined tools are supported."
    )
    image_input: bool = Field(description="Whether image inputs are supported.")
    context_window: PositiveInt = Field(
        description="Maximum combined input and output tokens."
    )
    max_output_tokens: PositiveInt = Field(
        description="Maximum output tokens in one response."
    )
    pricing: CostProfile = Field(description="Dated provider rates for this model.")


class ModelRegistry(BaseModel):
    """Schema for the packaged model registry JSON.

    Attributes:
        models:
            Models with unique provider and model identifier pairs.
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    models: tuple[ModelSpec, ...] = Field(
        min_length=1, description="Registered models with capabilities and pricing."
    )

    @model_validator(mode="after")
    def _validate_unique_models(self) -> Self:
        """Check that the provider and model ID uniquely identify each entry.

        Returns:
            The validated registry.

        Raises:
            ValueError:
                If two entries use the same provider and model ID.
        """
        keys = {(model.provider, model.model_id) for model in self.models}
        if len(keys) != len(self.models):
            raise ValueError("Model provider and ID pairs must be unique.")
        return self


def _load_model_registry() -> Mapping[tuple[str, str], ModelSpec]:
    """Load and index the packaged registry.

    Returns:
        An immutable mapping keyed by provider and model ID.

    Raises:
        OSError:
            If the packaged JSON file cannot be read.
        ValidationError:
            If the file does not conform to the registry schema.
    """
    data = files("quick_test.experiments").joinpath("model_registry.json")
    registry = ModelRegistry.model_validate_json(data.read_bytes())
    return MappingProxyType(
        {(model.provider, model.model_id): model for model in registry.models}
    )


DEFAULT_OPENAI_MODEL = "gpt-6-luna"
MODEL_REGISTRY = _load_model_registry()
