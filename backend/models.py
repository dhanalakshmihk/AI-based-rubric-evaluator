from pydantic import BaseModel
from typing import List, Optional


class ParsedElement(BaseModel):
    """One structural unit extracted by the parser — a single pseudocode line, for now."""
    element_type: str   # e.g. "start", "decision", "loop", "statement"
    text: str
    order: int
    metadata: Optional[dict] = None


class ParsedContent(BaseModel):
    """Normalized output of parsing — same shape regardless of input type."""
    source_type: str     # "text" or "image"
    filename: str
    elements: List[ParsedElement]
    raw_text: str


class RubricCriterion(BaseModel):
    """A single scoring dimension inside a rubric, e.g. 'Logical Correctness'."""
    id: str
    name: str
    description: str
    max_score: int = 10
    weight: float = 1.0  # relative importance; weights across a rubric's criteria should sum to 1.0


class Rubric(BaseModel):
    """A complete rubric: a named collection of weighted criteria."""
    id: str
    title: str
    criteria: List[RubricCriterion]


class CriterionScore(BaseModel):
    """A single criterion's score, as returned by the evaluator."""
    criterion_id: str
    criterion_name: str
    score: float
    max_score: int
    justification: str


class EvaluationResult(BaseModel):
    """The full evaluation result — what gets returned to the frontend."""
    filename: str
    rubric_id: str
    overall_score: float
    overall_max: float
    criterion_scores: List[CriterionScore]
    summary_feedback: str
    strengths: List[str]
    improvements: List[str]


if __name__ == "__main__":
    import json
    with open("rubrics/default_rubric.json") as f:
        data = json.load(f)
    rubric = Rubric(**data)
    print(f"Loaded rubric: {rubric.title}")
    print(f"Number of criteria: {len(rubric.criteria)}")
    for c in rubric.criteria:
        print(f"  - {c.name} (weight={c.weight}, max={c.max_score})")