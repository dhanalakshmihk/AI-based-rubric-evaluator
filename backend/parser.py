import os
import re
from models import ParsedContent, ParsedElement


KEYWORD_MAP = {
    "start": ["start", "begin"],
    "end": ["end", "stop", "return", "terminate"],
    "decision": ["if", "else", "elif", "case", "switch"],
    "loop": ["for", "while", "repeat", "do"],
    "input_output": ["input", "read", "print", "output", "display", "write"],
    "function_call": ["call", "function", "def ", "procedure"],
}


def classify_line(line: str) -> str:
    """Look at a single line of pseudocode and guess what 'type' of step it is."""
    lowered = line.strip().lower()
    for element_type, keywords in KEYWORD_MAP.items():
        for kw in keywords:
            if lowered.startswith(kw):
                return element_type
    return "statement"  # default fallback if nothing matches


def parse_text_file(filepath: str) -> ParsedContent:
    """Read a pseudocode/algorithm text file and turn it into structured elements."""
    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        lines = f.readlines()

    elements = []
    order = 0
    for raw_line in lines:
        stripped = raw_line.rstrip("\n")
        if not stripped.strip():
            continue

        indent_level = len(stripped) - len(stripped.lstrip(" "))
        element_type = classify_line(stripped)

        elements.append(
            ParsedElement(
                element_type=element_type,
                text=stripped.strip(),
                order=order,
                metadata={"indent_level": indent_level},
            )
        )
        order += 1

    raw_text = "\n".join(e.text for e in elements)

    return ParsedContent(
        source_type="text",
        filename=os.path.basename(filepath),
        elements=elements,
        raw_text=raw_text,
    )


def parse_image_file(filepath: str) -> ParsedContent:
    """Parse a flowchart image into structured elements using OpenCV shape detection + Tesseract OCR."""
    import cv2
    import pytesseract

    pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

    image = cv2.imread(filepath)
    if image is None:
        raise ValueError(f"Could not read image: {filepath}")

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    _, thresh = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    candidates = []
    for cnt in contours:
        area = cv2.contourArea(cnt)
        if area < 500:
            continue

        x, y, w, h = cv2.boundingRect(cnt)
        extent = area / (w * h) if (w * h) > 0 else 0

        if extent > 0.85:
            shape_type = "process"
        elif 0.35 < extent <= 0.7:
            shape_type = "decision"
        else:
            shape_type = "terminator"

        candidates.append({"x": x, "y": y, "w": w, "h": h, "type": shape_type})

    candidates.sort(key=lambda c: c["y"])

    elements = []
    for order, c in enumerate(candidates):
        cx = c["x"] + c["w"] // 2
        cy = c["y"] + c["h"] // 2

        if c["type"] == "terminator":
            crop_w = int(c["w"] * 0.6)
            crop_h = int(c["h"] * 0.5)
        else:
            crop_w = c["w"]
            crop_h = c["h"]

        x1 = max(0, cx - crop_w // 2)
        x2 = min(gray.shape[1], cx + crop_w // 2)
        y1 = max(0, cy - crop_h // 2)
        y2 = min(gray.shape[0], cy + crop_h // 2)

        crop = gray[y1:y2, x1:x2]
        text = pytesseract.image_to_string(crop, config="--psm 6").strip()
        text = re.sub(r"\s+", " ", text) or "(no text detected)"

        element_type = c["type"]
        if element_type == "terminator":
            element_type = "start" if order == 0 else "end"

        elements.append(
            ParsedElement(
                element_type=element_type,
                text=text,
                order=order,
                metadata={"bbox": [c["x"], c["y"], c["w"], c["h"]]},
            )
        )

    raw_text = "\n".join(f"[{e.element_type}] {e.text}" for e in elements)

    return ParsedContent(
        source_type="image",
        filename=os.path.basename(filepath),
        elements=elements,
        raw_text=raw_text,
    )


# Quick manual test — run "python parser.py" directly to sanity-check both parsers
if __name__ == "__main__":
    print("=== Testing parse_text_file ===")
    text_result = parse_text_file("sample.txt")
    for e in text_result.elements:
        print(f"[{e.order}] {e.element_type:15s} (indent={e.metadata['indent_level']})  {e.text}")

    print("\n=== Testing parse_image_file ===")
    image_result = parse_image_file("test_flowchart.png")
    for e in image_result.elements:
        print(f"[{e.order}] {e.element_type:15s} {e.text}")