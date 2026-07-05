import os
import json
from dotenv import load_dotenv
from groq import Groq

from models import ParsedContent, Rubric, EvaluationResult, CriterionScore

load_dotenv()

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

MODEL = "llama-3.3-70b-versatile"


def build_prompt(content: ParsedContent, rubric: Rubric) -> str:
    """Turn parsed content + a rubric into a single prompt string for the model."""
    criteria_block = "\n".join(
        f'- id: "{c.id}", name: "{c.name}", max_score: {c.max_score}, '
        f'weight: {c.weight}, description: "{c.description}"'
        for c in rubric.criteria
    )

    return f"""You are an expert examiner evaluating a student's {content.source_type} submission
against a fixed rubric. Be strict, fair, and specific in your justifications.

SUBMISSION TYPE: {content.source_type}
FILENAME: {content.filename}

PARSED STRUCTURE (extracted elements in order):
{content.raw_text}

RUBRIC CRITERIA:
{criteria_block}

Evaluate the submission against EACH criterion above. For each one, give a score
out of that criterion's max_score, with a short concrete justification referencing
the actual content.

Respond with ONLY valid JSON, no markdown fences, no preamble, in exactly this shape:
{{
  "criterion_scores": [
    {{"criterion_id": "...", "criterion_name": "...", "score": 0, "max_score": 0, "justification": "..."}}
  ],
  "summary_feedback": "2-3 sentence overall summary",
  "strengths": ["...", "..."],
  "improvements": ["...", "..."]
}}
"""


def evaluate(content: ParsedContent, rubric: Rubric) -> EvaluationResult:
    """Send parsed content + rubric to Groq, get back scores, return a structured result."""
    prompt = build_prompt(content, rubric)

    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=1500,
    )

    raw_text = response.choices[0].message.content.strip()

    # Defensive cleanup in case the model wraps output in markdown code fences anyway
    cleaned = raw_text.replace("```json", "").replace("```", "").strip()

    try:
        parsed = json.loads(cleaned)
    except json.JSONDecodeError as e:
        raise ValueError(f"Model did not return valid JSON: {e}\nRaw output: {raw_text}")

    criterion_scores = [CriterionScore(**cs) for cs in parsed["criterion_scores"]]

    # Weighted overall score: each criterion's score/max contributes according to its weight
    overall_score = sum(
        cs.score * next(c.weight for c in rubric.criteria if c.id == cs.criterion_id)
        for cs in criterion_scores
    )
    overall_max = sum(
        cs.max_score * next(c.weight for c in rubric.criteria if c.id == cs.criterion_id)
        for cs in criterion_scores
    )

    return EvaluationResult(
        filename=content.filename,
        rubric_id=rubric.id,
        overall_score=round(overall_score, 2),
        overall_max=round(overall_max, 2),
        criterion_scores=criterion_scores,
        summary_feedback=parsed["summary_feedback"],
        strengths=parsed["strengths"],
        improvements=parsed["improvements"],
    )


if __name__ == "__main__":
    from parser import parse_text_file

    content = parse_text_file("sample.txt")
    with open("rubrics/default_rubric.json") as f:
        rubric = Rubric(**json.load(f))

    result = evaluate(content, rubric)
    print(f"Overall score: {result.overall_score} / {result.overall_max}")
    print(f"Summary: {result.summary_feedback}\n")
    for cs in result.criterion_scores:
        print(f"{cs.criterion_name}: {cs.score}/{cs.max_score} — {cs.justification}")
    print(f"\nStrengths: {result.strengths}")
    print(f"Improvements: {result.improvements}")