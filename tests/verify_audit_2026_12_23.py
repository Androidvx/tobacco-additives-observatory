"""
Comprehensive 18-item bilingual verification suite (PT & EN) for the 2026-12-23 Observatory Audit.
Tests Python data/agents + live Playwright headless browser execution of web/index.html & web/app.js.
"""

from __future__ import annotations

import functools
import http.server
import io
import json
import re
import socketserver
import subprocess
import sys
import tempfile
import threading
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from agents.us_subnational_agent import ANRF_PDF_URL, _canon_key, _check_anrf, _norm_name, _parse_anrf_text
from agents.us_subnational_pr_sync import sync_us_subnational_outputs
from scripts.sync_and_validate_counts import compute_counts

DATA = ROOT / "web" / "data"


def test_01_anrf_parser() -> None:
    import fitz
    import PyPDF2

    pdf_bytes = urllib.request.urlopen(
        urllib.request.Request(ANRF_PDF_URL, headers={"User-Agent": "Mozilla/5.0"}), timeout=25
    ).read()
    fitz_text = "\n".join(p.get_text("text") for p in fitz.open(stream=pdf_bytes, filetype="pdf"))
    pypdf_text = "\n".join((p.extract_text() or "") for p in PyPDF2.PdfReader(io.BytesIO(pdf_bytes)).pages)

    ed_f, tot_f, parsed_f = _parse_anrf_text(fitz_text)
    ed_p, tot_p, parsed_p = _parse_anrf_text(pypdf_text)
    assert len(parsed_f) == 147, f"fitz expected 147, got {len(parsed_f)}"
    assert len(parsed_p) == 147, f"pypdf expected 147, got {len(parsed_p)}"
    assert tot_f == 336 and tot_p == 336, f"expected total 336, got {tot_f}/{tot_p}"
    assert ed_f == "July 1, 2026" and ed_p == "July 1, 2026", f"edition mismatch: {ed_f} / {ed_p}"

    us = json.loads((DATA / "us_local.json").read_text(encoding="utf-8"))
    by_canon = {_canon_key(e["state"], e["municipality"]): e for e in us["local_jurisdictions"]}
    cats: dict[str, list[int]] = {}
    for st, muni in parsed_f:
        e = by_canon.get(_canon_key(st, muni))
        assert e is not None, f"ANRF entry missing from us_local.json: {(st, muni)}"
        cats.setdefault(e["category"], []).append(e["id"])
    assert len(cats.get("comprehensive_no_exemption", [])) == 144, cats
    assert cats.get("trigger_law_preempted") == [178], cats
    assert sorted(cats.get("litigation_contested", [])) == [433, 435], cats

    # Failure preservation guard test
    class DummySession:
        def get(self, url, timeout=25):
            class R:
                content = b"NOT A PDF"
                def raise_for_status(self): pass
            return R()

    res_err, _ = _check_anrf(
        DummySession(),
        {"sha256": "prevsha", "edition": "July 1, 2026", "count": 147, "total_restricted": 336},
        set(),
    )
    assert res_err["status"] == "error", res_err
    assert res_err["count"] == 147, res_err

    # Verify saved reports no longer show 0
    for rpt in [ROOT / "agents/output/us_subnational_latest.md", ROOT / "agents/output/weekly_digest_latest.md"]:
        txt = rpt.read_text(encoding="utf-8")
        assert "0 no-exception municipalities" not in txt, f"Found 0 in {rpt}"
        assert "147 no-exception municipalities" in txt, f"Missing 147 in {rpt}"
    print("PASS [01] ANRF PDF parser (147/336, 144+1+2, error count preservation)")


def test_02_ohio_everywhere() -> None:
    stale_re = re.compile(r"pending\s+(?:as\s+of\s+)?dec\s*2026|pendente\s+em\s+dez/2026|final\s+ruling\s+pending|final\s+decision\s+pending", re.I)
    for rel in ("web/data/references.json", "web/data/policies.json", "web/data/us_local.json"):
        txt = (ROOT / rel).read_text(encoding="utf-8")
        m = stale_re.search(txt)
        assert not m, f"Stale Ohio pending text found in {rel}: {m.group(0)}"

    refs = {r["id"]: r for r in json.loads((DATA / "references.json").read_text(encoding="utf-8"))}
    assert "2026-ohio-5102.pdf" in refs[129]["url"].lower()

    us = json.loads((DATA / "us_local.json").read_text(encoding="utf-8"))
    assert "2026-Ohio-5102" in us["surveillance_totals"]["context_text"]
    assert "2026-Ohio-5102" in us["surveillance_totals"]["context_text_pt"]
    ohio_state = [s for s in us["states"] if s["state"] == "Ohio"][0]
    assert "2026-Ohio-5102" in ohio_state["summary"] and "2026-Ohio-5102" in ohio_state["summary_pt"]

    expected_ohio = {433: "Bexley", 434: "Columbus", 435: "Grandview Heights", 436: "Heath", 437: "Toledo", 438: "Worthington"}
    by_id = {e["id"]: e for e in us["local_jurisdictions"]}
    for eid, name in expected_ohio.items():
        e = by_id[eid]
        assert e["municipality"] == name
        assert "2026-Ohio-5102" in e["description"] and "2026-Ohio-5102" in e["description_pt"]
        assert "Ordinance scope:" in e["description"] and "Escopo da norma local:" in e["description_pt"]
    print("PASS [02] Ohio 2026-Ohio-5102 updated across ref 129, USA, state summary, context, and 433-438")


def test_06_07_canada_and_brazil() -> None:
    pol = {j["iso3"]: j for j in json.loads((DATA / "policies.json").read_text(encoding="utf-8"))["jurisdictions"]}
    refs = {r["id"]: r for r in json.loads((DATA / "references.json").read_text(encoding="utf-8"))}

    # Item 06: Canada
    can = pol["CAN"]
    for rid in (137, 138, 139):
        assert rid in can["reference_ids"], f"Missing CAN ref {rid}"
    assert "section-5.1.html" in refs[137]["url"]
    assert "section-5.2.html" in refs[138]["url"]
    assert "section-sched450048.html" in refs[139]["url"]
    assert "menthone" in can["menthol_note_en"].lower() and "export" in can["menthol_note_en"].lower()
    assert "mentona" in can["menthol_note_pt"].lower() and "exportação" in can["menthol_note_pt"].lower()
    assert "2017" in can["national_summary_en"] and "2017" in can["national_summary_pt"]

    # Item 07: Brazil
    bra = pol["BRA"]
    assert 136 in bra["reference_ids"]
    assert "numeroAto=00000855" in refs[136]["url"]
    assert "RDC 855/2024" in bra["products_note_en"] and "NOT subject to the STF Tema 1252" in bra["products_note_en"]
    assert "RDC Anvisa nº 855/2024, art. 3º" in bra["products_note_pt"]
    bra_m2 = [m for m in bra["regulatory_measures"] if m["measure_id"] == "BRA-M2"][0]
    assert bra_m2["litigation_status"] == "none" and 136 in bra_m2["reference_ids"]
    print("PASS [06 & 07] Canada TVPA §§ 5.1-5.2/Sched.1 item 1.2 & Brazil RDC 855/2024 art. 3º separated from RDC 14/2012")


def test_11_12_14_15_data() -> None:
    # Item 11: Radar Albania diazepam removed & 20/18 langs
    news = json.loads((DATA / "news_updates.json").read_text(encoding="utf-8"))
    assert all("diazepam" not in str(a).lower() for a in news["articles"]), "Diazepam blotter still in articles"
    assert all("diazepam" not in str(a).lower() for a in news.get("country_recent_alerts", {}).get("ALB", [])), "Diazepam blotter still in ALB alerts"
    assert news["metadata"]["languages_configured"] == 20
    assert news["metadata"]["languages_with_hits"] == 18
    assert all("verification_status" in a for a in news["articles"])

    # Item 12: PR #2 15-item triage
    triage = json.loads((DATA / "proposal_triage_2026.json").read_text(encoding="utf-8"))
    assert len(triage["proposals"]) == 15
    triage_isos = {p["iso3"] for p in triage["proposals"]}
    assert {"VNM", "IND", "KOR", "KEN", "IDN"}.issubset(triage_isos)
    for p in triage["proposals"]:
        assert p["decision"] and p["triage_date"] == "2026-12-23" and p["justification_en"] and p["justification_pt"]

    # Item 14: No bare homepage URLs & all cited IDs valid & edition dates on pairs
    refs = json.loads((DATA / "references.json").read_text(encoding="utf-8"))
    ref_ids = {r["id"] for r in refs}
    by_id = {r["id"]: r for r in refs}
    bare_home_re = re.compile(r"^https?://[^/]+/?$")
    for rid in (97, 98, 99, 100, 101, 102, 103, 129, 131):
        assert not bare_home_re.match(by_id[rid]["url"]), f"Ref {rid} is still a homepage: {by_id[rid]['url']}"
    for rid in (41, 74, 63, 81, 88, 135):
        assert by_id[rid].get("edition_date"), f"Ref {rid} missing edition_date"

    pol = json.loads((DATA / "policies.json").read_text(encoding="utf-8"))
    for j in pol["jurisdictions"]:
        for rid in j.get("reference_ids", []):
            assert rid in ref_ids, f"Invalid ref {rid} in policies.json {j['iso3']}"
    us = json.loads((DATA / "us_local.json").read_text(encoding="utf-8"))
    for e in us["local_jurisdictions"]:
        for rid in e.get("reference_ids", []):
            assert rid in ref_ids, f"Invalid ref {rid} in us_local.json id={e['id']}"

    # Item 15: Counts & 2024-07-01 baseline
    counts = compute_counts()
    assert counts["total_mapped_jurisdictions"] == 63
    assert counts["sovereign_who_member_states"] == 61
    assert counts["territories_separate"] == 2
    assert counts["in_force_total"] == 60
    assert counts["references_total"] == 141
    assert pol["metadata"]["original_article_baseline"] == "2024-07-01"
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "61 Estados-Membros da OMS" in readme and "141 referências" in readme and "01/07/2024" in readme
    print("PASS [11, 12, 14, 15] Radar cleanup, 15-item PR #2 triage, specific ref URLs & valid IDs, synced README counts")


def test_13_us_pr_sync_simulation() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        tpath = Path(tmp)
        bare = tpath / "origin.git"
        work = tpath / "work"
        subprocess.run(["git", "init", "--bare", "-b", "main", str(bare)], check=True, capture_output=True)
        subprocess.run(["git", "clone", str(bare), str(work)], check=True, capture_output=True)
        subprocess.run(["git", "config", "user.name", "Test Bot"], cwd=work, check=True)
        subprocess.run(["git", "config", "user.email", "bot@example.com"], cwd=work, check=True)

        out = work / "agents" / "output"
        out.mkdir(parents=True, exist_ok=True)
        (out / "us_subnational_state.json").write_text('{"trackers":{"anrf":{"count":147}}}\n', encoding="utf-8")
        (out / "us_subnational_latest.json").write_text('{"has_tracker_changes":false,"new_localities_detected":[]}\n', encoding="utf-8")
        (out / "us_subnational_latest.md").write_text("# Week 0\n", encoding="utf-8")
        subprocess.run(["git", "add", "."], cwd=work, check=True)
        subprocess.run(["git", "commit", "-m", "init"], cwd=work, check=True, capture_output=True)
        subprocess.run(["git", "push", "-u", "origin", "main"], cwd=work, check=True, capture_output=True)

        # Week 1: no changes
        (out / "us_subnational_latest.md").write_text("# Week 1 no changes\n", encoding="utf-8")
        r1 = sync_us_subnational_outputs(work, push=True, manage_pr=False)
        assert r1["needs_review"] is False and r1["review_branch_commits_ahead"] == 0

        # Week 2: 1 new locality detected
        (out / "us_subnational_state.json").write_text('{"trackers":{"anrf":{"count":148}}}\n', encoding="utf-8")
        (out / "us_subnational_latest.json").write_text(
            json.dumps({
                "generated_at_utc": "2026-12-28T08:37:00Z",
                "has_tracker_changes": True,
                "new_localities_detected": [{"state": "California", "municipality": "Testville", "source": "ANRF"}],
                "tracker_checks": [{"id": "anrf", "changed": True, "count": 148}],
            }) + "\n",
            encoding="utf-8",
        )
        (out / "us_subnational_latest.md").write_text("# Week 2 Testville detected\n", encoding="utf-8")
        r2 = sync_us_subnational_outputs(work, push=True, manage_pr=False)
        assert r2["needs_review"] is True
        assert r2["main_committed"] is True
        assert r2["review_branch_commits_ahead"] == 1
        # Verify main preserved latest.md while keeping state.json at validated 147
        assert "Testville" in (out / "us_subnational_latest.md").read_text(encoding="utf-8")
        assert json.loads((out / "us_subnational_state.json").read_text(encoding="utf-8"))["trackers"]["anrf"]["count"] == 147
    print("PASS [13] US subnational PR sync simulation (Week 1 no-change + Week 2 new locality)")


def test_browser_bilingual_ui() -> None:
    from playwright.sync_api import sync_playwright

    web_dir = ROOT / "web"
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(web_dir))

    class QuietServer(socketserver.TCPServer):
        allow_reuse_address = True

    httpd = QuietServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()

    errors: list[str] = []
    try:
        with sync_playwright() as p:
            try:
                browser = p.chromium.launch(channel="msedge", headless=True)
            except Exception:
                browser = p.chromium.launch(headless=True)
            page = browser.new_page(viewport={"width": 1440, "height": 900})
            page.on("pageerror", lambda err: errors.append(f"PAGEERROR: {err}"))
            page.on("console", lambda msg: errors.append(f"CONSOLE_ERR: {msg.text}") if msg.type == "error" else None)

            page.goto(f"http://127.0.0.1:{port}/index.html", wait_until="domcontentloaded")
            page.wait_for_function("() => typeof state !== 'undefined' && state.policies && state.usLocal && state.newsData", timeout=15000)

            for lang in ("en", "pt"):
                page.evaluate(f"() => {{ state.lang = '{lang}'; applyLanguage(); }}")

                # Item 03: Multnomah 6 boundary dates
                m_res = page.evaluate("""() => {
                    const r = state.usLocal.local_jurisdictions.find(x => x.id === 439);
                    const dates = ['2026-12-31', '2027-01-01', '2027-06-30', '2027-07-01', '2027-12-31', '2028-01-01'];
                    return dates.map(d => ({ date: d, ...resolveUsaLocalEntryForDate(r, d) }));
                }""")
                assert m_res[0]["category"] == "enacted_not_operative", m_res[0]
                assert m_res[1]["category"] == "phased_implementation" and m_res[1]["phase_id"] == "phase1_education", m_res[1]
                assert m_res[2]["category"] == "phased_implementation" and m_res[2]["phase_id"] == "phase1_education", m_res[2]
                assert m_res[3]["category"] == "phased_implementation" and m_res[3]["phase_id"] == "phase2_complaint_inspections", m_res[3]
                assert m_res[4]["category"] == "phased_implementation" and m_res[4]["phase_id"] == "phase2_complaint_inspections", m_res[4]
                assert m_res[5]["category"] == "comprehensive_no_exemption" and m_res[5]["phase_id"] == "phase3_routine_inspections", m_res[5]

                # Item 04 & 17: Menthol + e_cigarettes_nicotine + additive_ban_in_force
                mp_res = page.evaluate("""() => {
                    document.getElementById('btn-reset-filters').click();
                    state.filters.menthol = 'banned';
                    state.filters.products = new Set(['e_cigarettes_nicotine']);
                    state.filters.productMode = 'additive_ban_in_force';
                    state.filters.strictProductMenthol = true;
                    renderSidebarAndMap();
                    const strictIsos = getFilteredJurisdictions().map(j => j.iso3).sort();
                    const noticeText = document.getElementById('map-menthol-product-notice').textContent;
                    state.filters.strictProductMenthol = false;
                    renderSidebarAndMap();
                    const looseIsos = getFilteredJurisdictions().map(j => j.iso3).sort();
                    document.getElementById('btn-reset-filters').click();
                    return { strictIsos, looseIsos, noticeText };
                }""")
                assert "AUS" not in mp_res["strictIsos"], f"[{lang}] AUS should be excluded in strict mode: {mp_res}"
                assert "AUS" in mp_res["looseIsos"], f"[{lang}] AUS should be included in loose mode: {mp_res}"
                assert ("Australia" in mp_res["noticeText"] or "Austrália" in mp_res["noticeText"]), mp_res["noticeText"]

                # Item 05: Harmonized in_force = 60 across KPI, Map, and Directory
                st_res = page.evaluate("""() => {
                    document.getElementById('btn-reset-filters').click();
                    document.getElementById('btn-reset-dir-filters').click();
                    const kpi = Number(document.getElementById('kpi-in-force').textContent);
                    state.filters.status = 'in_force';
                    state.dirStatusFilter = 'in_force';
                    const mapIsos = getFilteredJurisdictions().map(j => j.iso3);
                    const dirIsos = getDirectoryFilteredRows().map(j => j.iso3);
                    state.filters.status = 'in_force_litigation';
                    const litIsos = getFilteredJurisdictions().map(j => j.iso3);
                    document.getElementById('btn-reset-filters').click();
                    document.getElementById('btn-reset-dir-filters').click();
                    return { kpi, mapIsos, dirIsos, litIsos };
                }""")
                assert st_res["kpi"] == 60
                assert len(st_res["mapIsos"]) == 60 and len(st_res["dirIsos"]) == 60
                assert st_res["mapIsos"].count("BRA") == 1 and st_res["dirIsos"].count("BRA") == 1
                assert not any(x in st_res["mapIsos"] for x in ("HKG", "NOR", "IRN"))
                assert st_res["litIsos"] == ["BRA"]

                # Item 08: Selected vs Filtered export consistency
                exp_res = page.evaluate("""() => {
                    document.getElementById('btn-reset-dir-filters').click();
                    state.dirSelectedIsos = new Set(['BRA', 'CAN']);
                    state.dirSearch = 'BRA';
                    renderDirectory();
                    const braVis = [...state.dirVisibleIsos].sort();
                    const braSel = getExportTargetJurisdictions('selected').map(j => j.iso3).sort();
                    const braFil = getExportTargetJurisdictions('filtered').map(j => j.iso3).sort();
                    state.dirSearch = 'Brasil';
                    renderDirectory();
                    const brExactSel = getExportTargetJurisdictions('selected').map(j => j.iso3).sort();
                    const brExactFil = getExportTargetJurisdictions('filtered').map(j => j.iso3).sort();
                    state.dirSearch = 'Austrália';
                    renderDirectory();
                    const ausSel = getExportTargetJurisdictions('selected').map(j => j.iso3).sort();
                    const ausFil = getExportTargetJurisdictions('filtered').map(j => j.iso3).sort();
                    state.dirSelectedIsos.clear();
                    document.getElementById('btn-reset-dir-filters').click();
                    return { braVis, braSel, braFil, brExactSel, brExactFil, ausSel, ausFil };
                }""")
                assert exp_res["braSel"] == ["BRA", "CAN"] and exp_res["braFil"] == exp_res["braVis"] and "BRA" in exp_res["braFil"], exp_res
                assert exp_res["brExactSel"] == ["BRA", "CAN"] and exp_res["brExactFil"] == ["BRA"], exp_res
                assert exp_res["ausSel"] == ["BRA", "CAN"] and exp_res["ausFil"] == ["AUS"], exp_res

                # Item 09: Unified Map & Directory search
                for q, expected in [("855/2024", ["BRA"]), ("Nova Scotia", ["CAN"]), ("mentol", None)]:
                    s_res = page.evaluate("""(q) => {
                        document.getElementById('btn-reset-filters').click();
                        document.getElementById('btn-reset-dir-filters').click();
                        state.filters.search = q;
                        state.dirSearch = q;
                        const mapIsos = getFilteredJurisdictions().map(j => j.iso3).sort();
                        const dirIsos = getDirectoryFilteredRows().map(j => j.iso3).sort();
                        document.getElementById('btn-reset-filters').click();
                        document.getElementById('btn-reset-dir-filters').click();
                        return { mapIsos, dirIsos };
                    }""", q)
                    assert s_res["mapIsos"] == s_res["dirIsos"], f"[{lang}] Search mismatch for {q}: {s_res}"
                    if expected is not None:
                        assert s_res["mapIsos"] == expected, f"[{lang}] Unexpected result for {q}: {s_res}"

                # Item 10: Unified general last update date (no Inventory cutoff displayed)
                d_res = page.evaluate("""() => {
                    const beforeUpdated = getLastUpdatedDateIso();
                    const origGen = state.newsData.metadata.generated_at_utc;
                    state.newsData.metadata.generated_at_utc = '2026-12-30T12:00:00Z';
                    renderSiteDates();
                    const afterUpdated = getLastUpdatedDateIso();
                    const footerText = document.getElementById('site-footer-dates').textContent;
                    state.newsData.metadata.generated_at_utc = origGen;
                    renderSiteDates();
                    return { beforeUpdated, afterUpdated, footerText };
                }""")
                assert d_res["beforeUpdated"] == "2026-12-25", d_res
                assert d_res["afterUpdated"] == "2026-12-30", d_res
                assert "Inventory cutoff" not in d_res["footerText"] and "Corte do inventário" not in d_res["footerText"], d_res

                # Item 16: Reproducible exports with broad_scope ON vs OFF
                r16 = page.evaluate("""() => {
                    document.getElementById('btn-reset-dir-filters').click();
                    state.dirProducts = new Set(['cigarettes']);
                    state.dirProductMode = 'additive_ban_in_force';
                    state.dirIncludeBroadScope = true;
                    const pOn = buildExportPayload(getDirectoryFilteredRows());
                    const braOn = pOn.jurisdictions.find(j => j.iso3 === 'BRA');
                    state.dirIncludeBroadScope = false;
                    const pOff = buildExportPayload(getDirectoryFilteredRows());
                    const braOff = pOff.jurisdictions.find(j => j.iso3 === 'BRA');
                    document.getElementById('btn-reset-dir-filters').click();
                    return {
                        repOn: pOn.export_metadata.reproducibility,
                        braOnInferred: braOn ? braOn.products_inferred_broad_scope_keys : null,
                        braOffPresent: Boolean(braOff),
                    };
                }""")
                assert r16["repOn"]["dataset_version"] == "v2026.12.23"
                assert "cigarettes" in (r16["braOnInferred"] or []), r16
                assert r16["braOffPresent"] is False, r16

                # Item 17 & 18: Drawer measures + audit + Governance/WHO TRS 1066
                dr_res = page.evaluate("""() => {
                    openCountryDrawer('BRA');
                    const braTxt = document.getElementById('drawer-body').textContent;
                    openCountryDrawer('AUS');
                    const ausTxt = document.getElementById('drawer-body').textContent;
                    const ausHasPermittedCode = Boolean(document.querySelector('#drawer-body [data-code="permitted_specific"]'));
                    closeCountryDrawer();
                    switchView('framework');
                    const govTxt = document.getElementById('framework-governance-box').textContent;
                    switchView('map');
                    return { braTxt, ausTxt, ausHasPermittedCode, govTxt };
                }""")
                assert "855/2024" in dr_res["braTxt"] and "v2026.12.23" in dr_res["braTxt"] and "2026-12-23" in dr_res["braTxt"]
                assert "TGO 110" in dr_res["ausTxt"] and dr_res["ausHasPermittedCode"] is True
                assert "permitted_specific" not in dr_res["ausTxt"]
                assert "Davis et al." in dr_res["govTxt"] and "CC BY-NC-SA 3.0 IGO" in dr_res["govTxt"] and "VNM" in dr_res["govTxt"]

            browser.close()
    finally:
        httpd.shutdown()

    assert not errors, f"Browser JS errors detected: {errors}"
    print("PASS [03, 04, 05, 08, 09, 10, 16, 17, 18] Live Playwright bilingual UI tests (EN & PT) — 0 console/page errors!")


if __name__ == "__main__":
    test_01_anrf_parser()
    test_02_ohio_everywhere()
    test_06_07_canada_and_brazil()
    test_11_12_14_15_data()
    test_13_us_pr_sync_simulation()
    test_browser_bilingual_ui()
    print("\nALL 18 AUDIT VERIFICATION TESTS PASSED IN BOTH PT AND EN!")
