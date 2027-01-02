"""Draft one condition's library content from approved source pages. Developer-only and offline.

Run from backend/ (credentials: `ant auth login`, or set ANTHROPIC_API_KEY):
  uv run --group content python ../scripts/generate_content.py hypertension --title "Hypertension (high blood pressure)" \
      https://medlineplus.gov/highbloodpressure.html https://www.nhs.uk/conditions/high-blood-pressure-hypertension/

The running app never imports this script or reads the API key. Output is always `unreviewed`;
read the git diff before committing it. See docs/content-library.md.
"""
import argparse
import sys
from datetime import date, datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from typing import get_args
from urllib.parse import urlparse
from urllib.request import Request, urlopen

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
import anthropic  # noqa: E402
from app.content import CONDITIONS_DIR, problems  # noqa: E402
from app.schemas.care import ConditionId  # noqa: E402
from app.schemas.content import ConditionDocument, Sections, Source  # noqa: E402

MODEL = "claude-opus-5-5"
SCRIPT_VERSION = "1"
PUBLISHERS = {"medlineplus.gov": "MedlinePlus", "www.nhs.uk": "NHS", "www.nice.org.uk": "NICE"}
MANAGEMENT = {"type_2_diabetes", "hypertension"}

SYSTEM = """You draft patient-education content for a recovery companion. The companion never diagnoses or prescribes: \
the patient's diagnosis and medicines come from their clinician.

Use only the supplied source pages. Every item cites the ids of the sources that support it; leave out anything the sources do not support.

Rules:
- Plain language, second person, short sentences.
- Never recommend starting, stopping, skipping, or changing a medicine or dose, and never name a dose or dosing schedule. \
medication_timing items only cover timing around food or other things, as the clinician set.
- Never tell the reader a symptom is normal, harmless, or safe to ignore.
- get_help has both "clinician" entries (contact your clinician) and "emergency" entries (seek emergency care).
- For a management condition, the timeline is an ongoing routine with check-up points, never an end date or cure.

Sections: body (what's happening in the body, including bodily and chemical changes); changes (what the reader may notice over time); \
symptoms (each with the mechanism behind it); do_avoid (action, why it helps or harms the body, category); timeline (stages, time \
ranges, factors that change them); support (practices that help recovery); get_help (red flags)."""

class PageText(HTMLParser):
    SKIP = {"script", "style", "nav", "header", "footer", "noscript", "svg"}

    def __init__(self):
        super().__init__()
        self.skipping, self.in_title, self.title, self.parts = 0, False, "", []

    def handle_starttag(self, tag, attrs):
        self.skipping += tag in self.SKIP
        self.in_title = tag == "title" and not self.skipping and not self.title  # not the <title> inside an SVG logo

    def handle_endtag(self, tag):
        if tag in self.SKIP and self.skipping:
            self.skipping -= 1
        self.in_title = False

    def handle_data(self, data):
        if self.in_title:
            self.title += data
        elif not self.skipping and data.strip():
            self.parts.append(data.strip())

def fetch(url: str) -> PageText:
    parsed = urlparse(url)
    if parsed.scheme != "https" or parsed.hostname not in PUBLISHERS:
        sys.exit(f"Not an approved source: {url}")
    with urlopen(Request(url, headers={"User-Agent": "recovery-companion-content/1"}), timeout=30) as response:
        final = urlparse(response.geturl())  # urlopen follows redirects, possibly off the approved hosts
        if final.scheme != "https" or final.hostname not in PUBLISHERS:
            sys.exit(f"{url} redirected to an unapproved source: {response.geturl()}")
        page = PageText()
        page.feed(response.read(3_000_000).decode("utf-8", "replace"))
    return page

def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("condition_id", choices=get_args(ConditionId))
    parser.add_argument("urls", nargs="+", help="approved source pages (MedlinePlus, NHS, NICE)")
    parser.add_argument("--title", required=True)
    args = parser.parse_args()

    pages, sources = [], []
    for index, url in enumerate(args.urls, 1):
        page = fetch(url)
        source = Source(id=f"s{index}", publisher=PUBLISHERS[urlparse(url).hostname], title=page.title.split(" - ")[0].split("|")[0].split(":")[0].strip() or url, url=url, accessed=date.today())
        sources.append(source)
        pages.append(f'<source id="{source.id}" url="{url}">\n' + "\n".join(page.parts) + "\n</source>")

    framing = "management" if args.condition_id in MANAGEMENT else "recovery"
    response = anthropic.Anthropic().beta.messages.parse(
        model=MODEL,
        max_tokens=16000,
        thinking={"type": "adaptive"},
        output_config={"effort": "high"},
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",  # on a policy decline, the API re-runs the request on a fallback model
        system=SYSTEM,
        messages=[{"role": "user", "content": "\n\n".join(pages) + f"\n\nDraft the sections for: {args.title} (a {framing} condition)."}],
        output_format=Sections,
    )
    if response.stop_reason != "end_turn" or response.parsed_output is None:
        sys.exit(f"No draft: stop_reason={response.stop_reason}")

    path = CONDITIONS_DIR / f"{args.condition_id}.json"
    version = ConditionDocument.model_validate_json(path.read_text()).version + 1 if path.exists() else 1
    doc = ConditionDocument(
        condition_id=args.condition_id, title=args.title, framing=framing, version=version,
        generated_at=datetime.now(timezone.utc), generator={"model": response.model, "script_version": SCRIPT_VERSION},
        review={"status": "unreviewed"}, sources=sources, sections=response.parsed_output,
    )
    if found := problems(doc, framing):
        sys.exit("Draft rejected:\n  " + "\n  ".join(found))
    path.write_text(doc.model_dump_json(indent=2) + "\n")
    print(f"Wrote {path} (version {version}, unreviewed). Read the diff before committing.")

if __name__ == "__main__":
    main()
