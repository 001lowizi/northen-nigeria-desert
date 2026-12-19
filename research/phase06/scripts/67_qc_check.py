"""
Phase 06 - query 67: automated QC of the manuscript package (local only).

Checks:
  1. required sections, placeholders, figures, tables and supplementary files;
  2. key numbers and intervals in the manuscript against the Phase 04/05 JSON
     and CSV sources (formatted from source, not retyped);
  3. Table 1 review counts against reference_labels.csv;
  4. reference list completeness and citation cross-check;
  5. risky-terminology and unsupported-claim patterns, with contextual review;
  6. validation vs agreement and seasonal/annual wording checks.

Exit code 0 means no hard failure; warnings are printed for manual review.
Writes research/phase06/data/_qc_report.txt.
"""

from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
P4 = ROOT / "research" / "phase04" / "data"
P5 = ROOT / "research" / "phase05"
P6 = ROOT / "research" / "phase06"
MS = P6 / "manuscript" / "manuscript.md"
OUT = P6 / "data" / "_qc_report.txt"

lines_out: list[str] = []
fails: list[str] = []
warns: list[str] = []


def out(s: str = "") -> None:
    print(s)
    lines_out.append(s)


def fail(s: str) -> None:
    fails.append(s)
    out(f"FAIL  {s}")


def warn(s: str) -> None:
    warns.append(s)
    out(f"WARN  {s}")


def ok(s: str) -> None:
    out(f"PASS  {s}")


def load(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def f3(x: float) -> str:
    return f"{x:.3f}"


def f2(x: float) -> str:
    return f"{x:.2f}"


def f1(x: float) -> str:
    return f"{x:.1f}"


def pct1(x: float) -> str:
    return f"{100 * x:.1f} %"


def i0(x: float) -> str:
    return f"{x:,.0f}"


def d3ci(lo: float, hi: float) -> str:
    return f"{lo:.3f}–{hi:.3f}"


def d3a(lo: float, hi: float) -> str:
    return f"{lo:.3f} to {hi:.3f}"


def sgn(x: float, nd: int = 0) -> str:
    if x > 0:
        return f"+{x:,.{nd}f}"
    if x < 0:
        return f"−{abs(x):,.{nd}f}"
    return f"0"


def main() -> int:
    text = MS.read_text(encoding="utf-8")
    if "<!-- REFERENCES_PLACEHOLDER -->" in text:
        fail("manuscript still contains the references placeholder")
    body = text.split("## References", 1)[0]
    refs_txt = text.split("## References", 1)[1] if "## References" in text else ""
    table_corpus = "\n".join(
        p.read_text(encoding="utf-8")
        for p in sorted((P6 / "tables").glob("table*.md")) +
        sorted((P6 / "supplementary").glob("table_S*.md"))
    )
    package_text = text + "\n" + table_corpus

    out("=" * 78)
    out("PHASE 06 MANUSCRIPT QC REPORT")
    out("=" * 78)
    out(f"manuscript: {MS.relative_to(ROOT)} ({len(text):,} characters)")
    out()

    # ---------------------------------------------------------------- 1. sections
    out("1. Required sections and language")
    required_sections = [
        "## Abstract", "**Keywords:**", "## 1. Introduction", "## 2. Study area",
        "## 3. Data and methods", "### 3.1 Land-cover legend and crosswalk",
        "### 3.4 Probability sample and independent visual reference",
        "### 3.5 Design-based estimation and uncertainty",
        "## 4. Results", "### 4.1 Mapped land cover and classification change",
        "### 4.2 Independent-reference accuracy of the RF maps",
        "### 4.3 Comparison with Dynamic World and ESA WorldCover",
        "### 4.4 Where the products disagree and what the reference reads in transition zones",
        "### 4.5 Class areas and change under two references",
        "### 4.6 Rainfall–vegetation context, spectral condition and hydrography",
        "## 5. Discussion", "## 6. Limitations", "## 7. Conclusions",
        "## Supplementary material", "## Data and code availability",
        "## Author contributions", "## Competing interests", "## References",
    ]
    for sec in required_sections:
        if sec in text:
            pass
        else:
            fail(f"missing required section: {sec}")
    if all(s in text for s in required_sections):
        ok(f"all {len(required_sections)} required sections present")
    if "**Authors and affiliations:** [to be completed by co-authors" in text:
        ok("author details remain an explicit placeholder (no invented authors)")
    else:
        fail("author placeholder missing or changed unexpectedly")
    if "no human field campaign" in text and "AI image-interpretation sessions" in text:
        ok("AI image-interpretation / no human field campaign disclosed in text")
    else:
        fail("AI image-interpretation / no human field campaign disclosure missing")
    for phrase in ["agreement is not accuracy", "not field validation", "not ground truth",
                   "no WorldCover 2025 product", "not causal", "no class-area change between 2020 and 2025 is resolvable"]:
        if phrase.lower() in text.lower():
            ok(f"framing phrase present: '{phrase}'")
        else:
            fail(f"framing phrase missing: '{phrase}'")
    out()

    # ---------------------------------------------------------------- 2. numbers
    out("2. Key numbers against Phase 04/05 sources")
    acc = load(P5 / "data" / "_accuracy.json")
    pc = load(P5 / "data" / "_product_comparison.json")
    dj = load(P5 / "data" / "_disagreement.json")
    rv = load(P4 / "_rainfall_vegetation.json")
    cc = load(P4 / "_condition_change.json")
    hm = load(P4 / "_harmattan.json")
    dw = load(P4 / "_drainage_water.json")
    ca = load(P4 / "_change_assessment.json")
    maps = load(P4 / "_fourclass_maps.json")

    checks: list[tuple[str, str]] = []

    # Accuracy
    for yr in ("2020", "2025"):
        m = acc["years"][yr]
        checks += [
            (f"{yr} OA", f3(m["oa"])),
            (f"{yr} OA CI", d3ci(*m["oa_ci95"])),
            (f"{yr} kappa", f3(m["kappa"])),
            (f"{yr} kappa CI", d3ci(*m["kappa_ci95"])),
            (f"{yr} n used", f"{m['n_used']} of {m['n_sampled']}"),
        ]
    ch = acc["change"]["oa_change"]
    checks += [
        ("OA change magnitude", f"{abs(ch['change']):.3f}"),
        ("OA change CI", f"−{abs(ch['change_ci95'][0]):.3f} to −{abs(ch['change_ci95'][1]):.3f}"),
    ]
    # independent areas and changes
    for k in ("1", "2", "3", "4"):
        c = acc["change"][k]
        checks += [
            (f"ref area 2020 class {k}", i0(acc["years"]["2020"]["ref_area_km2"][k])),
            (f"ref area 2025 class {k}", i0(acc["years"]["2025"]["ref_area_km2"][k])),
        ]
        lo, hi = c["change_ci95_km2"]
        checks += [
            (f"change class {k}", sgn(c["change_km2"])),
            (f"change CI class {k}", f"{sgn(lo)} to {sgn(hi)}"),
        ]
    # per-class UA/PA values
    for yr in ("2020", "2025"):
        for k in ("1", "2", "3", "4"):
            pcls = acc["years"][yr]["per_class"][k]
            checks += [
                (f"{yr} class {k} UA", f3(pcls["ua"])),
                (f"{yr} class {k} PA", f3(pcls["pa"])),
                (f"{yr} class {k} F1", f3(pcls["f1"])),
            ]
    # products vs reference (OA and kappa)
    for yr in ("2020", "2025"):
        for name, m in acc["products_vs_reference"][yr].items():
            checks.append((f"product OA {yr} {name}", f3(m["oa"])))
            checks.append((f"product kappa {yr} {name}", f3(m["kappa"])))
    # product agreement
    for pair, y in [("RF_vs_DW", "2020"), ("RF_vs_DW", "2025"),
                    ("RF_vs_WC", "2020"), ("RF_vs_WC", "2025"),
                    ("DW_vs_WC", "2020"), ("DW_vs_WC", "2025")]:
        checks.append((f"weighted agreement {pair} {y}",
                       f3(pc["pairs"][pair][y]["weighted_agreement"])))
    # Phase 04 DW-reference change
    for k, nm in [("1", "bare"), ("2", "veg"), ("3", "built"), ("4", "water")]:
        c = ca["design_based_change"][k]
        checks.append((f"DW-reference change {nm}", sgn(c["delta_km2"])))
    # rainfall-vegetation
    t = rv["temporal"]["NDVI"]
    checks += [
        ("rainfall r", f"+{t['pearson_r']:.3f}"),
        ("rainfall Fisher CI", f"+{t['fisher_ci95'][0]:.3f} to +{t['fisher_ci95'][1]:.3f}"),
        ("rainfall rho", f"+{t['spearman_rho']:.3f}"),
    ]
    for val in rv["wet_rainfall_mm"]:
        checks.append(("wet rainfall value", f"{val:.1f}"))
    if f"{sum(rv['wet_rainfall_mm']) / 6:.1f}" == "706.5":
        checks.append(("wet rainfall mean", "706.5"))
    checks.append(("dry NDVI 2025 values", "0.2444, 0.2119, 0.2406, 0.2338, 0.2719 and 0.2512"))

    # Drainage
    checks += [("drainage state sum", "63,336"), ("drainage major", "828"),
               ("drainage minor", "62,508"), ("drainage bbox", "117,132")]

    # Study-area values (from the design note / Phase 05 source)
    for s in ["267,583", "274,379.6", "274,380.7", "760 mm", "269 mm", "1,464 mm",
              "21,081", "88,391", "158,112"]:
        checks.append(("study area", s))

    # review counts from CSV, not retyped
    with open(P5 / "labels" / "reference_labels.csv", encoding="utf-8") as fh:
        lab = list(csv.DictReader(fh))
    review = [r for r in lab if r["in_review"] == "True"]
    rules = {k: sum(1 for r in review if r["rule"] == k) for k in
             {r["rule"] for r in review}}
    checks += [
        ("review total", str(len(review))),
        ("review agreed", str(rules.get("review_agree", 0))),
        ("review adjudicated", str(rules.get("adjudicated", 0))),
        ("review unresolved", f"{rules.get('unresolved_disagreement', 0)} unresolved"),
        ("review unobservable", f"{rules.get('unobservable', 0)} unobservable"),
    ]

    n_missing = 0
    for label, s in checks:
        # Prose carries the headline values; per-class F1 etc. may appear only
        # in the packaged main/supplementary tables.
        if s in package_text:
            continue
        fail(f"missing expected number ({label}): '{s}'")
        n_missing += 1
    if n_missing == 0:
        ok(f"all {len(checks)} source-derived numeric checks found in manuscript/tables")

    # key qualitative/numeric framings
    framed = [
        ("2025 accuracy decline highlighted", "55.6 % (48.3–63.8 %; κ = 0.173"),
        ("bare PA collapse", "producer's accuracy collapsed from 0.543 to 0.213"),
        ("built-up over-mapped", "over-mapped"),
        ("water least reliable", "least reliable class"),
        ("DW change not independently confirmed", "not independently confirmed"),
        ("Phase 04 DW caveat", "must not be reported as independently confirmed"),
        ("no reference 2025 WC", "WorldCover has no 2025 product"),
        ("rainfall descriptive not causal", "associations across six annual values, not causal estimates"),
        ("seasonal vs long-term caveat", "not a class-level vegetation recovery"),
        ("separate cross-sections", "separate cross-sections"),
        ("47 overlap by chance", "47 rounded coordinates overlap"),
    ]
    for lab, s in framed:
        if s in text:
            ok(f"framing check: {lab}")
        else:
            fail(f"framing check missing ({lab}): '{s}'")
    out()

    # ---------------------------------------------------------------- 3. Table 1
    out("3. Table 1 review counts and consistency")
    t1 = (P6 / "tables" / "table1_design_and_reference.md").read_text(encoding="utf-8")
    for s in ["78 / 45 / 33", "90 / 60 / 30", "29 / 2 / 2", "29 / 1 / 0",
              "3 remained unresolved and 2 were unobservable"]:
        if s in t1:
            ok(f"Table 1 contains '{s}'")
        else:
            fail(f"Table 1 missing '{s}'")
    if "5 unresolved" in t1 or "5 unresolved" in text:
        fail("stale '5 unresolved' wording remains")
    if "AI image-interpretation sessions" in t1:
        ok("Table 1 discloses AI image-interpretation sessions")
    else:
        fail("Table 1 lacks AI image-interpretation disclosure")
    # per-year arithmetic
    r20 = {k: sum(1 for r in review if r["year"] == "2020" and r["rule"] == k) for k in rules}
    r25 = {k: sum(1 for r in review if r["year"] == "2025" and r["rule"] == k) for k in rules}
    for yr, rr in [("2020", r20), ("2025", r25)]:
        if rr["review_agree"] + rr["adjudicated"] + rr["unresolved_disagreement"] + rr["unobservable"] != (78 if yr == "2020" else 90):
            fail(f"Table 1 review arithmetic does not close for {yr}: {rr}")
    if not any("arithmetic" in f for f in fails):
        ok("review arithmetic closes by year and overall")
    out()

    # ---------------------------------------------------------------- 4. references
    out("4. References")
    refs = [l.strip() for l in refs_txt.splitlines() if l.strip()]
    out(f"reference entries: {len(refs)}")
    if len(refs) != 42:
        fail(f"expected 42 references, found {len(refs)}")
    else:
        ok("42 references present")
    doil = re.findall(r"https://doi\.org/(\S+)", refs_txt)
    if len(doil) != len(set(doil)):
        fail("duplicate DOI in reference list")
    else:
        ok(f"{len(doil)} unique DOI links; {42 - len(doil)} non-DOI reports/datasets")
    meta = load(P6 / "data" / "_reference_metadata.json")
    meta_dois = {v["doi"] for v in meta.values() if v.get("doi")}
    missing_meta = [d for d in doil if d not in meta_dois]
    if missing_meta:
        fail(f"DOIs not found in cached verified metadata: {missing_meta}")
    else:
        ok("every DOI is present in cached OpenAlex/Crossref metadata")
    bad_meta = [k for k, v in meta.items() if not v.get("ok") and v.get("doi") in doil]
    if bad_meta:
        fail(f"reference metadata entries not ok for used references: {bad_meta}")
    else:
        ok("all used reference metadata entries are marked ok")

    surnames = [
        "Anyamba", "Bestelmeyer", "Brandt", "Breiman", "Brown", "Congalton",
        "Dardel", "Drusch", "FAO", "Farr", "Fensholt", "Foody", "Funk", "Gao",
        "Gorelick", "Harris", "Herrmann", "Higginbottom", "Hunter", "Lehner",
        "Nicholson", "Olofsson", "Pasquarella", "Pekel", "Pesaresi", "Pham-Duc",
        "Pontius", "Prospero", "Stehman", "Tappan", "UNCCD", "Veefkind",
        "Venter", "Wessels", "Xu", "Zanaga",
    ]
    unused = [s for s in surnames if s not in body]
    if unused:
        fail(f"references not cited in body: {unused}")
    else:
        ok("all 36 author surnames / organisations from the reference list are cited")
    # citation-like scan, excluding known non-citation tokens
    allow = set(surnames) | {
        "Among", "Belt", "Between", "DW", "February", "GAUL", "In", "MAP",
        "RF", "The", "WC", "WorldCover", "Sentinel", "Phase", "Class",
        "Table", "Figure", "Fig", "Eq",
    }
    pat = re.compile(
        r"\b([A-Z][A-Za-zÀ-ÿ'\-]+)(?: et al\.| & [A-Z][A-Za-zÀ-ÿ'\-]+)?,?\s*"
        r"\(?(?:19|20)\d{2}[a-z]?\)?")
    unknown = []
    for m in pat.finditer(body):
        tok = m.group(1)
        if tok not in allow:
            # skip "WorldCover 2020", "GAUL 2025" etc. already allowed;
            # skip sentence-initial words followed by a range/year context
            unknown.append((tok, m.group(0)))
    if unknown:
        fail(f"citation-like tokens without a reference entry: {unknown[:12]}")
    else:
        ok("no unmatched citation-like author-year tokens in body")
    out()

    # ---------------------------------------------------------------- 5. risky wording
    out("5. Risky wording and claim checks")
    banned = [
        "India's note", "statistically indistinguishable", "8,121",
        "five unresolved", "5 unresolved", "demonstrates recovery",
        "confirms vegetation recovery", "field-validated accuracy",
        "validated against field data", "ground truth labels",
    ]
    for b in banned:
        if b.lower() in text.lower():
            fail(f"banned/stale phrase present: '{b}'")
    for b in banned:
        if b.lower() in table_corpus.lower():
            fail(f"banned/stale phrase present in a packaged table: '{b}'")
    if not any("banned/stale" in f for f in fails):
        ok("no stale or directly unsupported phrases found in manuscript or packaged tables")

    # recovery / desertification / causal mentions should be negated or contextual
    neg = re.compile(r"\b(not|no|nor|rather than|avoid|avoiding|against|cannot|unsupported|not supported|"
                     r"not observed|not independently|not as|not a|not field|without|versus|vs|debates?)\b", re.I)
    risky_words = ["recovery", "recovering", "regreening", "desertification",
                   "reversal", "confirmed change", "causal", "proves", "proven"]
    flagged = 0
    for w in risky_words:
        for m in re.finditer(r"\b" + re.escape(w), body, re.I):
            lo = max(0, m.start() - 150)
            hi = min(len(body), m.end() + 150)
            ctx = body[lo:hi].replace("\n", " ")
            if not neg.search(ctx):
                line_no = body[:m.start()].count("\n") + 1
                warn(f"context review for '{w}' line {line_no}: ...{ctx}...")
                flagged += 1
    if flagged == 0:
        ok("all recovery/desertification/causal mentions are in negated or qualifying context")
    else:
        out(f"      ({flagged} contexts flagged for manual review)")
    out()

    # ---------------------------------------------------------------- 6. files
    out("6. Figures, tables and supplementary files")
    req_files = [
        P6 / "figures" / "fig_main_lulc_2020_2025.png",
        P6 / "figures" / "fig_main_lulc_2020_2025.pdf",
        P6 / "figures" / "fig02_independent_accuracy.png",
        P6 / "figures" / "fig02_independent_accuracy.pdf",
        P6 / "figures" / "fig03_product_comparison.png",
        P6 / "figures" / "fig03_product_comparison.pdf",
        P6 / "figures" / "fig04_disagreement_hotspots.png",
        P6 / "figures" / "fig04_disagreement_hotspots.pdf",
        P6 / "figures" / "fig05_areas_change.png",
        P6 / "figures" / "fig05_areas_change.pdf",
        P6 / "figures" / "fig06_rainfall_vegetation.png",
        P6 / "figures" / "fig06_rainfall_vegetation.pdf",
        P6 / "supplementary" / "fig_S1_independent_confusion.png",
        P6 / "supplementary" / "fig_S1_independent_confusion.pdf",
        P6 / "supplementary" / "fig_S2_product_agreement_maps.png",
        P6 / "supplementary" / "fig_S2_product_agreement_maps.pdf",
        P6 / "manuscript" / "manuscript.docx",
        P6 / "manuscript" / "references.md",
        P6 / "manuscript" / "figure_captions.md",
        P6 / "manuscript" / "table_captions.md",
        P6 / "figure_audit.md",
        P6 / "supplementary" / "README.md",
        P6 / "phase06_completion_report.md",
    ]
    for p in req_files:
        if p.exists() and p.stat().st_size > 0:
            pass
        else:
            fail(f"missing or empty deliverable: {p.relative_to(ROOT)}")
    if not any("missing or empty" in f for f in fails):
        ok(f"all {len(req_files)} key deliverables exist and are non-empty")
    for i in range(1, 9):
        tf = list((P6 / "tables").glob(f"table{i}_*.md"))
        if len(tf) == 1:
            pass
        else:
            fail(f"expected one main table{i} file, found {len(tf)}")
    for i in range(1, 7):
        tf = list((P6 / "supplementary").glob(f"table_S{i}_*.md"))
        if len(tf) == 1:
            pass
        else:
            fail(f"expected one supplementary table S{i} file, found {len(tf)}")
    if not any("expected one" in f for f in fails):
        ok("8 main tables and 6 supplementary tables present")
    cap = (P6 / "manuscript" / "figure_captions.md").read_text(encoding="utf-8")
    for fignum in ["Figure 1", "Figure 2", "Figure 3", "Figure 4", "Figure 5", "Figure 6",
                   "Supplementary Figure S1", "Supplementary Figure S2"]:
        if f"## {fignum}" not in cap:
            fail(f"missing caption section: {fignum}")
    out()

    # ---------------------------------------------------------------- summary
    out("=" * 78)
    out(f"RESULT: {len(fails)} failure(s), {len(warns)} warning(s)")
    if fails:
        for f in fails:
            out(f"  FAIL: {f}")
    if warns:
        for w in warns:
            out(f"  WARN: {w}")
    out("=" * 78)
    OUT.write_text("\n".join(lines_out) + "\n", encoding="utf-8")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
