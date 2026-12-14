from pydantic import BaseModel, Field


class EvaluationResult(BaseModel):
    accuracy: float = Field(ge=0, le=1)
    completeness: float = Field(ge=0, le=1)
    faithfulness: float = Field(ge=0, le=1)
    justification: str

    @property
    def overall_score(self) -> float:
        return round(
            (
                self.accuracy
                + self.completeness
                + self.faithfulness
            ) / 3,
            2,
        )