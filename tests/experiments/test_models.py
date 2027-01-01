from decimal import Decimal

import pytest
from pydantic import ValidationError

from quick_test.experiments import DEFAULT_OPENAI_MODEL, MODEL_REGISTRY
from quick_test.experiments.models import ModelRegistry


def test_model_registry_loads_packaged_rates() -> None:
    """Load Luna's exact rates and capabilities from the packaged registry."""
    model = MODEL_REGISTRY["openai", DEFAULT_OPENAI_MODEL]

    assert model.model_id == "gpt-6-luna"
    assert model.streaming and model.structured_outputs
    assert model.pricing.rates.input == Decimal("0.10")
    assert model.pricing.long_context_rates.output == Decimal("0.75")


def test_model_registry_rejects_duplicate_entries() -> None:
    """Reject an ambiguous provider and model ID pair."""
    model = MODEL_REGISTRY["openai", DEFAULT_OPENAI_MODEL]

    with pytest.raises(ValidationError, match="pairs must be unique"):
        ModelRegistry(models=(model, model))


def test_model_registry_rejects_unknown_pricing_fields() -> None:
    """Reject unexpected keys in nested pricing data."""
    model = MODEL_REGISTRY["openai", DEFAULT_OPENAI_MODEL].model_dump()
    model["pricing"]["unknown_rate"] = "0.01"

    with pytest.raises(ValidationError, match="extra_forbidden"):
        ModelRegistry.model_validate({"models": [model]})
