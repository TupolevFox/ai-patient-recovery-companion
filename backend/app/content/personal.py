"""Personal layer: fixed rules that add warnings to a condition page (docs/content-library.md).

Each rule is plain code with its own test, never AI judgement. Rules only add: they never remove
content or red flags, and they defer to the clinician instead of changing advice or medicines.
Medicine lists cover only names the cited pages support.
"""
import re
from dataclasses import dataclass
from app.schemas.content import ConditionDocument, Ref, PersonalWarning

@dataclass(frozen=True)
class Patient:
    conditions: frozenset[str]  # recorded library diagnoses
    medications: tuple[str, ...]  # names as entered
    other_conditions: str = ""
    allergies: str = ""
    pregnant: bool = False

NSAIDS = ["ibuprofen", "nurofen", "advil", "brufen", "naproxen", "naprosyn", "aleve"]
OPIOIDS = ["codeine", "co-codamol", "dihydrocodeine", "morphine", "oxycodone"]
ANTACIDS = ["antacids?", "indigestion", "gaviscon", "rennie", "tums", "maalox"]
IRON = ["ferrous", "ferric", "iron"]

IBUPROFEN = Ref(publisher="NHS", title="Ibuprofen for adults", url="https://www.nhs.uk/medicines/ibuprofen-for-adults/")
NAPROXEN = Ref(publisher="NHS", title="Naproxen", url="https://www.nhs.uk/medicines/naproxen/")
FERROUS = Ref(publisher="NHS", title="Taking ferrous sulfate with other medicines", url="https://www.nhs.uk/medicines/ferrous-sulfate/taking-ferrous-sulfate-with-other-medicines-and-herbal-supplements/")
OPIOID_PAGES = [Ref(publisher="NHS", title=title, url=f"https://www.nhs.uk/medicines/{slug}/") for slug, title in
                [("codeine", "Codeine"), ("dihydrocodeine", "Dihydrocodeine"), ("morphine", "Morphine"), ("oxycodone", "Oxycodone")]]
POTASSIUM = Ref(publisher="MedlinePlus", title="Potassium", url="https://medlineplus.gov/potassium.html")

def matching(names, terms) -> list[str]:
    pattern = re.compile(r"\b(" + "|".join(terms) + r")\b", re.I)
    return [name for name in names if pattern.search(name)]

def listed(names: list[str]) -> str:
    return ", ".join(names)

def has_hypertension(p: Patient) -> bool:
    return "hypertension" in p.conditions or bool(re.search(r"hypertension|high blood pressure", p.other_conditions, re.I))

# Each rule: (patient, page condition id, library) -> (rule id, text, sources, flags) or None.
# A flag is (do/avoid field, term): the items it marks "check with your clinician".
def nsaid_blood_pressure(p, page, _):
    if not has_hypertension(p):
        return None
    if nsaids := matching(p.medications, NSAIDS):
        return ("nsaid_blood_pressure", f"You've recorded {listed(nsaids)} and high blood pressure. The NHS says ibuprofen and naproxen "
                "may not mix well with medicines to lower blood pressure. Check with your pharmacist or clinician that this is right for you.",
                [IBUPROFEN, NAPROXEN], [("action", "pain relief")])
    if page == "appendectomy_laparoscopic":
        return ("nsaid_blood_pressure", "You have high blood pressure recorded. Before using anti-inflammatory painkillers such as ibuprofen "
                "or naproxen after surgery, check with your pharmacist or clinician: the NHS says they may not mix well with medicines to lower blood pressure.",
                [IBUPROFEN, NAPROXEN], [("action", "pain relief")])
    return None

def opioid_constipation(p, page, _):
    if opioids := matching(p.medications, OPIOIDS):
        return ("opioid_constipation", f"You've recorded {listed(opioids)}. The NHS lists constipation as a common side effect of these painkillers. "
                "Tell your pharmacist or clinician if it becomes a problem.", OPIOID_PAGES, [])
    return None

def iron_antacids(p, page, _):
    antacids = matching(p.medications, ANTACIDS)
    if antacids and ("iron_deficiency_anemia" in p.conditions or matching(p.medications, IRON)):
        return ("iron_antacids", f"You've recorded {listed(antacids)}. The NHS advises checking with a pharmacist or doctor before taking "
                "iron tablets such as ferrous sulfate alongside antacids or other indigestion remedies.", [FERROUS], [("action", "antacid")])
    return None

def potassium_kidney(p, page, library):
    if re.search(r"kidney|renal|\bckd\b", p.other_conditions, re.I) and any("potassium" in f"{x.action} {x.why}".lower() for x in library[page].sections.do_avoid):
        return ("potassium_kidney", "You've recorded a kidney condition. MedlinePlus explains that with chronic kidney disease the kidneys may not "
                "remove extra potassium from the blood, so potassium-rich foods aren't right for everyone. Check the marked diet advice with your clinician.",
                [POTASSIUM], [("why", "potassium")])
    return None

def pregnancy(p, page, _):
    if p.pregnant:
        return ("pregnancy", "You've recorded that you're pregnant. Advice on this page may be different in pregnancy, so check it with your midwife or clinician.", [], [])
    return None

def other_conditions(p, page, library):
    others = [library[c].title for c in sorted(p.conditions - {page}) if c in library]
    if others:
        return ("other_conditions", f"You also have {listed(others)} recorded. Each has its own page here. If advice on the pages seems to pull in "
                "different directions, ask your clinician which comes first for you.", [], [])
    return None

NO_ALLERGIES = re.compile(r"^\s*(none|no|nil|n/?a|nkda|none known|no known( drug)? allergies)\.?\s*$", re.I)

def allergies(p, page, _):
    if p.allergies.strip() and not NO_ALLERGIES.match(p.allergies):
        return ("allergies", f"You've recorded allergies: {p.allergies.strip()}. Check any food or product suggested here against them.", [], [])
    return None

RULES = [nsaid_blood_pressure, opioid_constipation, iron_antacids, potassium_kidney, pregnancy, other_conditions, allergies]

def warnings(p: Patient, page: str, library: dict[str, ConditionDocument]) -> list[PersonalWarning]:
    found = []
    items = library[page].sections.do_avoid
    for rule in RULES:
        if result := rule(p, page, library):
            rule_id, text, sources, marks = result
            flags = [i for i, x in enumerate(items) if any(term in getattr(x, field).lower() for field, term in marks)]
            found.append(PersonalWarning(rule=rule_id, text=text, sources=sources, flags=flags))
    return found
