from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import shutil
import tempfile
import os
import json

from parser import parse_text_file, parse_image_file
from models import Rubric
from evaluator import evaluate

app = FastAPI(title="Rubrics-Based Evaluator API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

TEXT_EXTENSIONS = {".txt", ".py", ".java", ".c", ".cpp"}
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg"}
RUBRICS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "rubrics")


def load_rubric(rubric_id: str) -> Rubric:
    """Find a rubric JSON file whose internal id matches rubric_id."""
    for fname in os.listdir(RUBRICS_DIR):
        if not fname.endswith(".json"):
            continue
        path = os.path.join(RUBRICS_DIR, fname)
        with open(path, "r") as f:
            data = json.load(f)
        if data.get("id") == rubric_id:
            return Rubric(**data)
    raise HTTPException(status_code=404, detail=f"Rubric '{rubric_id}' not found")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    suffix = os.path.splitext(file.filename)[1].lower()
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        shutil.copyfileobj(file.file, tmp)
        tmp_path = tmp.name

    try:
        if suffix in TEXT_EXTENSIONS:
            parsed = parse_text_file(tmp_path)
        elif suffix in IMAGE_EXTENSIONS:
            parsed = parse_image_file(tmp_path)
        else:
            raise HTTPException(status_code=400, detail=f"Unsupported file type: {suffix}")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        os.unlink(tmp_path)

    return parsed.model_dump()


@app.post("/evaluate")
async def evaluate_file(file: UploadFile = File(...), rubric_id: str = Form(...)):
    """Parse an uploaded file AND run it through the rubric evaluation engine."""
    suffix = os.path.splitext(file.filename)[1].lower()
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        shutil.copyfileobj(file.file, tmp)
        tmp_path = tmp.name

    try:
        if suffix in TEXT_EXTENSIONS:
            parsed = parse_text_file(tmp_path)
        elif suffix in IMAGE_EXTENSIONS:
            parsed = parse_image_file(tmp_path)
        else:
            raise HTTPException(status_code=400, detail=f"Unsupported file type: {suffix}")

        rubric = load_rubric(rubric_id)
        result = evaluate(parsed, rubric)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        os.unlink(tmp_path)

    return result.model_dump()

@app.get("/rubrics")
def list_rubrics():
    """Return metadata for every rubric available in the rubrics/ folder."""
    rubrics = []
    for fname in os.listdir(RUBRICS_DIR):
        if fname.endswith(".json"):
            with open(os.path.join(RUBRICS_DIR, fname)) as f:
                data = json.load(f)
            rubrics.append({"id": data["id"], "title": data["title"]})
    return {"rubrics": rubrics}