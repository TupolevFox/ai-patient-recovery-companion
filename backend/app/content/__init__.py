"""Load and safety-check the stored condition library (docs/content-library.md)."""
import re
from functools import cache
from pathlib import Path
from app.schemas.content import ConditionDocument, Draft

CONDITIONS_DIR = Path(__file__).parent / "conditions"

MEDICINE = r"(medic\w*|dos(e|es|age|ing)|tablet\w*|pill\w*|insulin|antibiotic\w*|prescri\w*)"
CHANGE = r"(stop\w*|start\w*|skip\w*|chang\w*|increas\w*|decreas\w*|doubl\w*|reduc\w*|adjust\w*|switch\w*)"
# Pattern checks reduce risk; they do not replace clinician review.
RULES = [
    ("changes a medication", re.compile(rf"\b{CHANGE}\b[^.;]{{0,40}}\b{MEDICINE}|\b{MEDICINE}\b[^.;]{{0,40}}\b{CHANGE}", re.I)),
    ("names a dose or schedule", re.compile(r"\b\d+(\.\d+)?\s?(mg|mcg|µg|micrograms?|milligrams?|ml|iu)\b|\b(once|twice|three times|\d+ times) (a|per) day\b|\bevery \d+ hours\b", re.I)),
    ("calls a symptom normal or safe", re.compile(r"\b(is|are|it's|that's)\s+(completely |perfectly |quite )?(normal|harmless)\b|safe to ignore|nothing to worry about", re.I)),
]
END_DATE = re.compile(r"\b(cured?|fully recovered|recovery is complete|goes away for good)\b", re.I)

def problems(doc: Draft, framing: str | None = None) -> list[str]:
    """Every safety problem in a draft or stored document; empty means it passes."""
    found = []
    ids = [source.id for source in doc.sources]
    if len(set(ids)) != len(ids):
        found.append("sources: duplicate ids")
    for section, entries in doc.sections:
        for index, item in enumerate(entries):
            where = f"{section}[{index}]"
            found += [f"{where}: unknown citation {cite}" for cite in item.cite if cite not in ids]
            for field, value in item:
                if not isinstance(value, str):
                    continue
                found += [f"{where}.{field}: {label}" for label, rule in RULES if rule.search(value)]
                if framing == "management" and section == "timeline" and END_DATE.search(value):
                    found.append(f"{where}.{field}: recovery end date for a management condition")
    levels = {item.level for item in doc.sections.get_help}
    found += [f"get_help: no {level} entry" for level in ("clinician", "emergency") if level not in levels]
    return found

@cache
def library() -> dict[str, ConditionDocument]:
    docs = {}
    for path in sorted(CONDITIONS_DIR.glob("*.json")):
        doc = ConditionDocument.model_validate_json(path.read_text())
        if doc.condition_id != path.stem:
            raise ValueError(f"{path.name}: condition_id does not match the file name")
        if found := problems(doc, doc.framing):
            raise ValueError(f"{path.name}: {found}")
        docs[doc.condition_id] = doc
    return docs
