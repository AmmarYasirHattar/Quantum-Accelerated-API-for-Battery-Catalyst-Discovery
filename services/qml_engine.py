"""Mock hybrid quantum-classical inference engine for material property prediction.

The module prefers Torch + PennyLane when available. If they are not installed,
it automatically falls back to a deterministic pure-Python path so the API and
tests remain runnable in lightweight environments.
"""

from __future__ import annotations

import hashlib
import math
import re

try:
    import pennylane as qml
except ImportError:  # pragma: no cover - environment dependent
    qml = None

try:
    import torch
except ImportError:  # pragma: no cover - environment dependent
    torch = None


if torch is not None:

    class ClassicalGNN(torch.nn.Module):
        """A tiny stand-in for a classical graph neural network encoder."""

        def __init__(self) -> None:
            super().__init__()
            self.fc1 = torch.nn.Linear(8, 16)
            self.fc2 = torch.nn.Linear(16, 2)

        def forward(self, x: torch.Tensor) -> torch.Tensor:
            """Project handcrafted molecular features into a compact latent vector."""
            x = torch.relu(self.fc1(x))
            return torch.tanh(self.fc2(x))

else:

    class ClassicalGNN:
        """Fallback classical encoder used when torch is unavailable."""

        def eval(self) -> "ClassicalGNN":
            """Mirror torch model API for compatibility."""
            return self

        def __call__(self, x: list[float]) -> list[float]:
            """Produce a deterministic 2D latent vector from an 8D feature vector."""
            first = sum(x[:4]) / 4.0
            second = sum(x[4:]) / 4.0
            return [math.tanh(first), math.tanh(second)]


if qml is not None and torch is not None:
    QUBIT_DEVICE = qml.device("default.qubit", wires=2)

    @qml.qnode(QUBIT_DEVICE, interface="torch")
    def quantum_circuit(features: torch.Tensor, weights: torch.Tensor) -> torch.Tensor:
        """Run a toy parameterized quantum circuit and return an expectation value."""
        qml.AngleEmbedding(features, wires=[0, 1], rotation="Y")
        qml.BasicEntanglerLayers(weights, wires=[0, 1])
        return qml.expval(qml.PauliZ(0))

else:

    def quantum_circuit(features: list[float], weights: list[list[float]]) -> float:
        """Fallback differentiable-like scalar output when qml/torch are unavailable."""
        angle_0 = features[0] + weights[0][0]
        angle_1 = features[1] + weights[0][1]
        return float(math.cos(angle_0) * math.sin(angle_1))


class InferenceEngine:
    """Orchestrates mock classical and quantum inference for API requests."""

    _SMILES_PATTERN = re.compile(r"^[A-Za-z0-9@+\-\[\]\(\)=#$\\/.]+$")

    def __init__(self) -> None:
        self.classical_model = ClassicalGNN().eval()
        if torch is not None:
            self.quantum_weights = torch.tensor([[0.21, -0.47]], dtype=torch.float32)
        else:
            self.quantum_weights = [[0.21, -0.47]]
        self.property_scale = {
            "bandgap": 3.5,
            "catalytic_activity": 1.8,
            "formation_energy": -2.7,
            "stability_index": 0.95,
        }

    def predict_property(
        self,
        *,
        smiles: str | None,
        cif_data: str | None,
        target_property: str,
    ) -> float:
        """Compute a deterministic mock prediction from structural inputs."""
        if smiles:
            self._validate_smiles(smiles)
            source = smiles
        elif cif_data:
            source = cif_data.strip()
            if not source:
                raise ValueError("Provided CIF data is empty.")
        else:
            raise ValueError("No structure provided. Supply 'smiles' or 'cif_data'.")

        feature_vector = self._featurize_source(source)

        # In a production pipeline, this tensor would come from a graph encoder over atoms/bonds
        # and would likely have batch dimensions, attention-derived embeddings, and richer channels.
        # Here we keep it deterministic and single-sample to make tests predictable.
        if torch is not None:
            with torch.no_grad():
                latent_embedding = self.classical_model(feature_vector)
        else:
            latent_embedding = self.classical_model(feature_vector)

        # Real systems typically map the classical embedding to quantum-compatible parameters via
        # normalization + dimensionality reduction, then dispatch to hardware/simulator with shot
        # controls. This mock call demonstrates the handoff contract: Torch tensor -> QNode input.
        qnode_output = quantum_circuit(latent_embedding, self.quantum_weights)

        scale = self.property_scale.get(target_property, 1.0)
        if hasattr(qnode_output, "item"):
            prediction = float(qnode_output.item() * scale)
        else:
            prediction = float(qnode_output * scale)
        return prediction

    def estimate_confidence(self, prediction_value: float) -> float:
        """Return a bounded confidence value derived from prediction magnitude."""
        confidence = 0.55 + (1.0 / (1.0 + abs(prediction_value))) * 0.4
        return float(max(0.0, min(1.0, confidence)))

    @classmethod
    def _validate_smiles(cls, smiles: str) -> None:
        """Basic SMILES syntax gate for invalid payload rejection."""
        if not smiles.strip():
            raise ValueError("SMILES string is empty.")
        if not cls._SMILES_PATTERN.fullmatch(smiles):
            raise ValueError("SMILES string contains invalid characters.")

    @staticmethod
    def _featurize_source(source: str) -> "torch.Tensor | list[float]":
        """Generate a deterministic 8-d feature vector from source text."""
        digest = hashlib.sha256(source.encode("utf-8")).digest()
        values = [((byte / 255.0) * 2.0 - 1.0) for byte in digest[:8]]
        if torch is not None:
            raw = torch.tensor(values, dtype=torch.float32)
            return raw.unsqueeze(0)
        return values
