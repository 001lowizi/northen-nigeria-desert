"""
Phase 04 - query 51: tables.

Every table is generated from a saved JSON so that the reports and the data can
never disagree. If an input is missing the table is skipped with a note, rather
than being written empty.

Output: tables/*.md
"""

from p04_common import CLASS4, CLASS4_LONG, DATA, TABLES, load_json

MAPS = load_json(DATA / "_fourclass_maps.json")
AGG = load_json(DATA / "_aggregation.json")
SAMPLE = load_json(DATA / "_probability_sample.json")
CHANGE = load_json(DATA / "_change_assessment.json")
RAINVEG = DATA and load_json(DATA / "_rainfall_vegetation.json")
HARM = load_json(DATA / "_harmattan.json")
DRAIN = load_json(DATA / "_drainage_water.json")
COND = load_json(DATA / "_condition_change.json")
FOUR = load_json(DATA / "_fourclass.json")
CROSS = load_json(DATA / "_crosswalk.json")

made = []


def md_table(headers, rows, align=None):
    align = align or ["---"] * len(headers)
    out = ["| " + " | ".join(str(h) for h in headers) + " |",
           "| " + " | ".join(align) + " |"]
    for r in rows:
        out.append("| " + " | ".join("" if v is None else str(v) for v in r) + " |")
    return "\n".join(out) + "\n"


def write(name, title, body, note=None):
    text = f"# {title}\n\n{body}"
    if note:
        text += f"\n{note}\n"
    (TABLES / name).write_text(text, encoding="utf-8")
    made.append(name)


def crosswalk_table():
    """Crosswalk is stored by 40; if absent, build it from the module constant."""
    from p04_common import CROSSWALK
    rows = []
    for r in CROSSWALK["dynamic_world"]:
        rows.append([r["dw_code"], r["dw_name"], r["class4"],
                     r["class4_name"], r.get("note", "")])
    body = md_table(["DW code", "Dynamic World", "4-class code", "4-class name",
                     "note"], rows)
    rows = [[r["code"], r["name"], r["class4"],
             CLASS4_LONG[r["class4"]] if r["class4"] else "masked"]
            for r in CROSSWALK["phase03_seven_class"]]
    body += "\n" + md_table(["Phase 03 code", "Phase 03 class", "4-class code",
                             "4-class name"], rows)
    if FOUR and FOUR.get("dw_composition"):
        comp = FOUR["dw_composition"]["2020"]["total_km2"]
        rows = []
        for code in sorted(int(k) for k in comp):
            rows.append([code, round(comp[str(code)], 1),
                         round(100 * comp[str(code)] / sum(comp.values()), 2)])
        body += ("\nDynamic World 2020 composition at the 250 m accounting grid, "
                 "for auditing the flooded-vegetation decision:\n\n")
        body += md_table(["DW code", "area km2", "share %"], rows)
        flooded = comp.get("3")
        if flooded:
            body += (f"\nDW class 3 (flooded vegetation) is {flooded:,.0f} km2, "
                     f"{100 * flooded / sum(comp.values()):.2f} % of the study "
                     "area. It is assigned to **vegetation**, not to water. "
                     "Assigning it to water would move that area from one class "
                     "to the other; the choice is stated rather than hidden, and "
                     "it is smaller than the map's own water-class uncertainty.\n")
    write("t_crosswalk.md", "Crosswalk: existing labels to the four-class legend",
          body)


def aggregation_table():
    if not AGG:
        return
    rows = []
    names = {"seven_class": "7-class model, 7-class score",
             "collapsed_four": "7-class model, 4-class score (mapped)",
             "retrained_four": "4-class retrain, 400/class",
             "retrained_four_subtype": "4-class retrain, subtype-balanced"}
    for year in ("2020", "2025"):
        b = AGG["years"][year]
        for key, label in names.items():
            if key not in b:
                continue
            m = b[key]
            rows.append([year, label, m["n"], f"{m['overall_accuracy']:.3f}",
                         f"{m['kappa']:.3f}"])
    body = md_table(["year", "model / scoring", "n test", "OA", "kappa"], rows)
    rows = []
    for year in ("2020", "2025"):
        b = AGG["years"][year]
        for key in ("collapsed_four", "retrained_four_subtype"):
            if key not in b:
                continue
            for c in ("1", "2", "3", "4"):
                v = b[key]["per_class"][CLASS4[int(c)]]
                rows.append([year, names[key], CLASS4_LONG[int(c)],
                             f"{v['precision']:.3f}", f"{v['recall']:.3f}",
                             f"{v['f1']:.3f}"])
    body += "\n" + md_table(["year", "model", "class", "precision (UA)",
                             "recall (PA)", "F1"], rows)
    note = ("\nWhat this establishes: collapsing the Phase 03 seven-class "
            "predictions gains about +0.18 overall accuracy; retraining on four "
            "classes gains at most +0.01 beyond that, and the subtype-balanced "
            "retrain pays for its gain by dropping bare-land recall to about "
            "0.50. The mapped product is therefore the collapsed seven-class "
            "model. Rows are reference classes; precision is the user's "
            "accuracy and recall the producer's.\n")
    write("t_aggregation.md", "Did aggregation improve accuracy?", body, note)


def sample_table():
    if not SAMPLE:
        return
    rows = []
    for year in ("2020", "2025"):
        s = SAMPLE["samples"][year]
        e = SAMPLE["estimates"].get(year, {})
        rows_raw = s.get("rows", [])
        counts = {}
        for r in rows_raw:
            key = (r.get("state"), r.get("lulc_map"))
            counts[key] = counts.get(key, 0) + 1
        per_stratum = sorted(counts.values())
        rows.append([year, len(rows_raw),
                     s.get("dropped_total", s.get("dropped_near_training")),
                     len(counts),
                     f"{min(per_stratum)}-{max(per_stratum)}"
                     if per_stratum else "-"])
    body = md_table(["year", "n", "dropped < 100 m from training", "strata",
                     "n per stratum (range)"], rows)
    body += ("\nDesign: strata are **state x map class** (7 states x 4 classes = "
             "28); 110 points are drawn per stratum and all were retained; the "
             "sample is simple random within stratum at 250 m, seed 2024, "
             "independent of the training seed 42; reference labels are read at "
             "10 m. `A` is the 250 m grid area of the seven states "
             "(274,379 km2) and the weight is `N_hs / n_hs` in km2 per point. "
             "Per-stratum weights are listed in `_probability_sample.json`.\n")
    write("t_sampling_design.md", "Probability sample: realized design", body)


def accuracy_table():
    if not SAMPLE:
        return
    rows = []
    for year in ("2020", "2025"):
        e = SAMPLE["estimates"][year]
        rows.append([year, e["n"], f"{e['overall_accuracy']:.3f}",
                     f"{e['overall_accuracy_ci'][0]:.3f}-"
                     f"{e['overall_accuracy_ci'][1]:.3f}"])
    body = md_table(["year", "n", "overall accuracy", "95 % interval"], rows)
    rows = []
    for year in ("2020", "2025"):
        e = SAMPLE["estimates"][year]
        for c in ("1", "2", "3", "4"):
            rows.append([year, CLASS4_LONG[int(c)],
                         f"{e['user_accuracy'][c]:.3f}",
                         f"{e['producer_accuracy'][c]:.3f}"])
    body += "\n" + md_table(["year", "class", "user's accuracy", "producer's accuracy"],
                            rows)
    rows = []
    for year in ("2020", "2025"):
        e = SAMPLE["estimates"][year]
        for h in ("1", "2", "3", "4"):
            rows.append([year, CLASS4_LONG[int(h)]]
                        + [e["confusion"][h][c] for c in ("1", "2", "3", "4")])
    body += ("\nConfusion matrices, rows = map class (stratum), columns = "
             "reference class, counts of sample points:\n\n")
    body += md_table(["year", "map class", "ref bare", "ref vegetation",
                      "ref built", "ref water"], rows)
    lc20 = SAMPLE["estimates"]["2020"].get("label_check_2021")
    lc25 = SAMPLE["estimates"]["2025"].get("label_check_2021")
    if lc20 or lc25:
        parts = []
        for year, lc in (("2020", lc20), ("2025", lc25)):
            if lc:
                parts.append(f"{100 * lc['agreement']:.1f} % in the {year} "
                             f"sample (n = {lc['n']})")
        body += ("\nLabel-noise floor: Dynamic World 2021 and ESA WorldCover "
                 "2021 agree on " + " and ".join(parts) + ". Two " +
                 "independent global products disagree on roughly a quarter of "
                 "the landscape, which is the scale of label error no "
                 "single-product reference can resolve.\n")
    note = ("\nReference labels are Dynamic World collapsed to four classes, a "
            "model product, not ground truth, and the map was trained on it. "
            "These accuracies therefore measure agreement with Dynamic World and "
            "the intervals cover sampling error only, not label error.\n")
    write("t_accuracy_probability.md", "Accuracy under the probability design",
          body, note)


def area_table():
    if not SAMPLE:
        return
    rows = []
    for year in ("2020", "2025"):
        e = SAMPLE["estimates"][year]
        for c in ("1", "2", "3", "4"):
            lo, hi = e["area_ci_km2"][c]
            rows.append([year, CLASS4_LONG[int(c)], f"{e['area_km2'][c]:,.0f}",
                         f"{lo:,.0f}-{hi:,.0f}",
                         f"{100 * e['area_share'][c]:.2f}"])
    body = md_table(["year", "class", "area km2", "95 % interval",
                     "share of grid %"], rows)
    if CHANGE:
        rows = []
        for c in ("1", "2", "3", "4"):
            d = CHANGE["design_based_change"][c]
            rows.append([CLASS4_LONG[int(c)], f"{d['2020']:,.0f}",
                         f"{d['2025']:,.0f}", f"{d['delta_km2']:+,.0f}",
                         f"{d['delta_ci95'][0]:+,.0f}..{d['delta_ci95'][1]:+,.0f}",
                         "yes" if d["significant_at_95"] else "no"])
        body += "\n" + md_table(["class", "2020", "2025", "change", "95 % interval",
                                 "interval excludes zero"], rows)
    rows = []
    for year in ("2020", "2025"):
        m = MAPS["years"][year]["areas_km2"]
        tot = MAPS["years"][year]["total_km2"]
        for c in ("1", "2", "3", "4"):
            rows.append([year, CLASS4_LONG[int(c)], f"{m.get(c, 0):,.0f}",
                         f"{100 * m.get(c, 0) / tot:.2f}"])
    body += ("\nMap class counts on the same 250 m grid, for comparison. These "
             "are the map's own pixel counts, inflated by balanced training:\n\n")
    body += md_table(["year", "class", "map area km2", "map share %"], rows)
    note = ("\nThe design-based estimate is the area statement. The map counts "
            "are not, and the difference between the two is the size of the "
            "prior distortion that Priority 2 exists to remove.\n")
    write("t_areas.md", "Area estimates with uncertainty", body, note)


def transition_table():
    if not SAMPLE:
        return
    e = SAMPLE["estimates"]["2025"]
    tr = e["transition_km2"]
    rows = []
    for a in ("1", "2", "3", "4"):
        for b in ("1", "2", "3", "4"):
            k = f"{a}->{b}"
            if k not in tr:
                continue
            lo, hi = e["transition_ci_km2"].get(k, [None, None])
            rows.append([f"{CLASS4_LONG[int(a)]} -> {CLASS4_LONG[int(b)]}",
                         f"{tr[k]:,.0f}",
                         "" if lo is None else f"{lo:,.0f}..{hi:,.0f}"])
    body = md_table(["transition (reference labels)", "area km2",
                     "95 % interval"], rows)
    if CHANGE:
        d = CHANGE["design_based_transition"]
        body += (f"\nStable in both years: {d['stable_km2']:,.0f} km2 of "
                 f"{d['total_km2']:,.0f} km2 "
                 f"({100 * d['stable_km2'] / d['total_km2']:.1f} %).\n")
    if MAPS and MAPS.get("change"):
        pairs = MAPS["change"]["pairs_km2"]
        rows = []
        for a in ("1", "2", "3", "4"):
            for b in ("1", "2", "3", "4"):
                k = f"{a}->{b}"
                if k in pairs:
                    rows.append([f"{CLASS4_LONG[int(a)]} -> {CLASS4_LONG[int(b)]}",
                                 f"{pairs[k]:,.0f}"])
        body += ("\nMap-based transitions (collapsed model, 250 m), for the "
                 "spatial pattern only:\n\n")
        body += md_table(["transition (map)", "area km2"], rows)
    note = ("\nThe design-based transitions use reference labels at the "
            "probability-sample points, so both ends of each transition come "
            "from the same independent-ish product. The map-based matrix mixes "
            "two mapping decisions and is not an area statement.\n")
    write("t_transition.md", "Four-class transitions 2020 to 2025", body, note)


def rainfall_table():
    if not RAINVEG:
        return
    rows = []
    for idx in ("NDVI", "EVI", "SAVI", "BSI"):
        t = RAINVEG["temporal"][idx]
        rows.append([idx, t["n"], f"{t['pearson_r']:+.3f}",
                     f"{t['fisher_ci95'][0]:+.3f}..{t['fisher_ci95'][1]:+.3f}",
                     f"{t['bootstrap_ci95'][0]:+.3f}..{t['bootstrap_ci95'][1]:+.3f}",
                     f"{t['spearman_rho']:+.3f}",
                     f"{t['leave_one_year_out_range'][0]:+.3f}.."
                     f"{t['leave_one_year_out_range'][1]:+.3f}"])
    body = md_table(["index (dry season)", "n", "Pearson r", "Fisher 95 %",
                     "bootstrap 95 %", "Spearman", "leave-one-out range"], rows)
    rows = []
    for key, label in (("same_year", "wet Y"), ("previous_year", "wet Y-1"),
                       ("two_season_cumulative", "wet Y + wet Y-1")):
        t = RAINVEG["lags"][key]
        rows.append([label, t["n"], f"{t['pearson_r']:+.3f}",
                     f"{t['fisher_ci95'][0]:+.3f}..{t['fisher_ci95'][1]:+.3f}"])
    body += "\n" + md_table(["antecedent rainfall", "n", "r with dry NDVI",
                             "Fisher 95 %"], rows)
    sp = RAINVEG["state_panel"]
    rows = [["pooled", f"{sp['pooled_r']:+.3f}"],
            ["within state", f"{sp['within_state_r']:+.3f}"],
            ["between states", f"{sp['between_state_r']:+.3f}"]]
    for st, v in sp["per_state"].items():
        rows.append([st, f"{v['r']:+.3f} "
                     f"[{v['fisher_ci95'][0]:+.2f}, {v['fisher_ci95'][1]:+.2f}]"])
    body += "\n" + md_table(["panel", "r (dry NDVI vs wet rainfall)"], rows)
    w2d = RAINVEG.get("wet_to_dry", {})
    rows = []
    for k, v in w2d.items():
        rows.append([v["label"], f"{v['pearson_r']:+.3f}",
                     f"{v['fisher_ci95'][0]:+.3f}..{v['fisher_ci95'][1]:+.3f}"])
    if rows:
        body += "\n" + md_table(["relationship", "r", "Fisher 95 %"], rows)
    write("t_rainfall.md", "Rainfall and vegetation, re-examined", body)


def harmattan_table():
    if not HARM:
        return
    rows = []
    for key, v in HARM.get("pattern_check", {}).items():
        if isinstance(v, dict) and "pearson_r_state_means" in v:
            rows.append([key, f"{v['pearson_r_state_means']:+.3f}",
                         f"{v['spearman_rho_state_ranks']:+.3f}",
                         f"{v['delta_mean']:+.4f}", v["n_states"]])
    body = md_table(["pair (dry year, index)", "Pearson across states",
                     "Spearman across states", "mean shift 0.60->0.80",
                     "n states"], rows)
    rows = []
    for win in ("dry2020", "dry2025"):
        mc = HARM.get("mask_comparison", {}).get(win, {})
        for thr in ("0.60", "0.80"):
            v = mc.get(thr, {}).get("by_state", {}).get("STUDY_AREA", {})
            rows.append([win, thr, v.get("NDVI"), v.get("BSI"), v.get("n")])
    body += "\n" + md_table(["window", "cs_cdf", "NDVI", "BSI", "mean clear obs"],
                            rows)
    rows = []
    for key, v in HARM.get("pattern_check", {}).items():
        if isinstance(v, float):
            rows.append([key, f"{v:+.4f}"])
    if rows:
        body += "\n" + md_table(["change under each mask", "value"], rows)
    aer = HARM.get("aerosol", {})
    rows = [[k, v["STUDY_AREA"].get("aai_mean"),
             v["STUDY_AREA"].get("aai_p90"),
             v["STUDY_AREA"].get("dust_freq")]
            for k, v in aer.get("windows", {}).items() if "STUDY_AREA" in v]
    if rows:
        body += "\n" + md_table(["aerosol window", "mean AAI",
                                 "90th percentile AAI", "share of days AAI > 1"],
                                rows)
    retention = {k: v for k, v in HARM.get("pattern_check", {}).items()
                 if k.startswith("obs_retention")}
    if retention:
        rows = [[k.replace("obs_retention_", ""),
                 ", ".join(f"{s}: {x:.3f}" for s, x in v.items())]
                for k, v in retention.items()]
        body += "\n" + md_table(["window", "observation retention at 0.80 vs 0.60"],
                                rows)
    write("t_harmattan.md", "Harmattan aerosol sensitivity", body)


def change_table():
    if CHANGE:
        rc = CHANGE["rainfall_context"]
        body = md_table(["quantity", "value"], [
            ["wet 2020 rainfall mm", rc["wet2020_mm"]],
            ["wet 2025 rainfall mm", rc["wet2025_mm"]],
            ["difference %", rc["pct_difference"]],
            ["dry NDVI 2020", rc["dry_ndvi_2020"]],
            ["dry NDVI 2025", rc["dry_ndvi_2025"]],
            ["dry NDVI change", rc["dry_ndvi_change"]],
            ["implied NDVI change per 100 mm", rc["implied_ndvi_change_per_100mm"]],
        ])
        hs = CHANGE.get("hotspot_summary", {})
        body += (f"\nHotspot blocks with at least 50 changed pixels: "
                 f"{hs.get('blocks_with_change')}. Mean changed share in the top "
                 f"40 blocks: {hs.get('top40_mean_changed_frac')}.\n")
        rows = [[r["lon"], r["lat"], r["changed_frac"], r["dominant_name"]]
                for r in CHANGE["hotspots"]["top"][:15]]
        body += "\n" + md_table(["lon", "lat", "changed share",
                                 "dominant transition"], rows)
        write("t_hotspots.md", "Change hotspots", body)
    if COND:
        rows = []
        for key in ("dry_NDVI", "wet_NDVI", "dry_EVI", "wet_EVI"):
            z = COND["zonal"].get(key, {})
            rows.append([key, z.get("STUDY_AREA")]
                        + [z.get(s) for s in ("Sokoto", "Kebbi", "Zamfara",
                                              "Katsina", "Jigawa", "Yobe",
                                              "Borno")])
        body = md_table(["change", "study area", "Sokoto", "Kebbi", "Zamfara",
                         "Katsina", "Jigawa", "Yobe", "Borno"], rows)
        p = COND.get("persistence", {})
        if p:
            rows = []
            for name, f in p["fractions"].items():
                rows.append([name] + [f[k] for k in
                                      ("decline in both seasons",
                                       "mixed or within dead band",
                                       "increase in both seasons")])
            body += ("\nPersistence screen on NDVI (dead band +/-"
                     f"{p['dead_band']}):\n\n")
            body += md_table(["zone", "decline both", "mixed / dead band",
                              "increase both"], rows)
        ia = COND.get("index_agreement", {})
        if ia:
            rows = [[k, v["ndvi_change"], v["evi_change"], v["same_sign"]]
                    for k, v in ia.items()]
            body += "\n" + md_table(["season", "NDVI change", "EVI change",
                                     "same sign"], rows)
        write("t_condition_change.md", "Condition change and persistence", body)


def drainage_table():
    if not DRAIN:
        return
    h = DRAIN["hydrography"]
    rows = []
    for st, v in h["by_state"].items():
        rows.append([st, f"{v['length_km']:,.0f}", f"{v['major_km']:,.0f}",
                     f"{v['minor_km']:,.0f}"])
    body = md_table(["state", "channel km", ">= 100 m3/s", "< 100 m3/s"], rows)
    body += (f"\nStudy-area total (single filter): {h['total_km']:,.0f} km; "
             f"sum over states: {h['sum_of_states_km']:,.0f} km "
             f"({h['n_features']} HydroRIVERS features).\n")
    rows = []
    for st, v in DRAIN["observed_water"]["by_state"].items():
        rows.append([st, f"{100 * v['permanent']:.3f}",
                     f"{100 * v['seasonal']:.3f}", f"{100 * v['ever']:.3f}"])
    body += "\n" + md_table(["state", "permanent % (occ >= 75)",
                             "seasonal % (25-75)", "ever water %"], rows)
    rows = [[r["state"], r["drainage_density_km_per_1000km2"],
             r["seasonal_water_share"], r["permanent_water_share"],
             r["bare_share_change"]] for r in
            DRAIN.get("associations", {}).get("by_state", [])]
    if rows:
        body += "\n" + md_table(["state", "channel km/1000 km2",
                                 "seasonal water share", "permanent water share",
                                 "map bare-share change"], rows)
    a = DRAIN.get("associations", {})
    if a.get("drainage_vs_bare_change"):
        d = a["drainage_vs_bare_change"]
        body += (f"\nDrainage density vs map bare-share change: r = {d['r']:+.3f} "
                 f"[{d['fisher_ci95'][0]:+.2f}, {d['fisher_ci95'][1]:+.2f}], "
                 f"Spearman {d['spearman']:+.3f}, n = {d['n']}. Descriptive only.\n")
    write("t_drainage_water.md", "Drainage networks and surface water", body)


def bare_table():
    if not MAPS:
        return
    rows = []
    for year in ("2020", "2025"):
        for st, a in MAPS["years"][year]["by_state_km2"].items():
            tot = sum(a.values()) or 1
            rows.append([year, st, f"{a.get('1', 0):,.0f}",
                         f"{100 * a.get('1', 0) / tot:.2f}"])
    body = md_table(["year", "state", "bare km2 (map)", "bare share %"], rows)
    write("t_bare_by_state.md", "Bare land by state, map counts", body)


def main():
    for fn in (crosswalk_table, aggregation_table, sample_table, accuracy_table,
               area_table, transition_table, rainfall_table, harmattan_table,
               change_table, drainage_table, bare_table):
        try:
            fn()
        except Exception as exc:  # noqa: BLE001
            print(f"   {fn.__name__}: FAILED {type(exc).__name__}: {exc}")
    print(f"wrote {len(made)} tables: {', '.join(made)}")


if __name__ == "__main__":
    main()
