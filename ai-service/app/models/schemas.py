"""Response models.

``AnalysisResult`` serialises to exactly the JSON the Spring backend already
receives (status, severity, explanation, imageWidth, imageHeight,
averageBrightness, modelUsed, privacyProcessing), so nothing outside
ai-service needs to change.
"""
from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel


class AnalysisResult(BaseModel):
    # frozen => hashable and safe to share between requests (results are cached).
    # protected_namespaces=() because "model_used" would otherwise trigger a
    # pydantic warning about the reserved "model_" prefix.
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        frozen=True,
        protected_namespaces=(),
    )

    status: str
    severity: str
    explanation: str
    image_width: int
    image_height: int
    average_brightness: float
    model_used: bool
    privacy_processing: str


class HealthResponse(BaseModel):
    status: str = "ok"
    model: str = "baseline-image-validation"
    trained_classifier: bool = False
