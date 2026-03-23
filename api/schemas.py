"""Pydantic schemas used by inference endpoints."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class MaterialInferenceRequest(BaseModel):
    """Input payload for material property inference requests."""

    model_config = ConfigDict(extra="forbid")

    smiles: str | None = Field(
        default=None,
        description="SMILES string representing a molecular structure.",
        min_length=1,
    )
    cif_data: str | None = Field(
        default=None,
        description="Raw CIF text representing a crystal structure.",
        min_length=1,
    )
    target_property: Literal[
        "bandgap",
        "catalytic_activity",
        "formation_energy",
        "stability_index",
    ] = Field(description="Requested physical property to predict.")

    @model_validator(mode="after")
    def validate_structure_source(self) -> "MaterialInferenceRequest":
        """Ensure at least one structural representation is provided."""
        if not self.smiles and not self.cif_data:
            raise ValueError("Either 'smiles' or 'cif_data' must be provided.")
        return self


class MaterialInferenceResponse(BaseModel):
    """Inference response payload returned by the prediction endpoint."""

    prediction_value: float = Field(description="Predicted material property value.")
    confidence_score: float = Field(
        ge=0.0,
        le=1.0,
        description="Confidence estimate for the prediction.",
    )
    compute_time_ms: int = Field(
        ge=0,
        description="Server-side compute time in milliseconds.",
    )
