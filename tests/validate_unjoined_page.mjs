// Validation harness for docs/works/unjoined.html — 2026-12-08.
//
// Why this exists: unjoined.html (Works entry 1) is the page a stranger is most likely to try, and
// it is the one Works page whose failure path has been repaired twice in two days without a harness
// that runs it. Static tests can see that a counter exists; they cannot see that the counter reaches
// the reader's screen. This harness runs the page's OWN inline script against a stub DOM and a stub
// fetch, offline, and checks what is printed when a request dies.
//
// The defect being pinned, in its last remaining shape: a drug's description is fetched one query per
// drug. A failed query left `moa`/`stage` empty, and the table prints an empty value as "—" — the same
// character it prints when Open Targets answers and records no mechanism. So "the service did not
// answer" and "the drug has no recorded mechanism" were the same glyph. They are now two facts: the
// failed rows say "could not look up", and a counted sentence above the table says how many failed.
//
// Checks:
//   1. exactly one inline script, and it evaluates.
//   2. a successful detail lookup with nothing recorded prints "—" (we keep that distinction).
//   3. a thrown detail lookup prints "could not look up" on that row and a counted warning above
//      the table, and the page's own paper counts are unaffected.
//   4. a GraphQL `errors` answer (not a network throw) is treated the same way.
//   5. no unqualified `catch {}` is left in the inline script.
//
// Run: node tests/validate_unjoined_page.mjs
import fs from "node:fs";
import path from "node:path";

const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const html = fs.readFileSync(path.join(root, "docs", "works", "unjoined.html"), "utf8");

let pass = 0, fail = 0;
const ok = (cond, label, extra = "") => {
  if (cond) { pass++; console.log("  ok   " + label); }
  else { fail++; console.log("  FAIL " + label + (extra ? "  [" + extra + "]" : "")); }
};

// --- 1. exactly one inline script ------------------------------------------------------------
const blocks = [...html.matchAll(/<script(?![^>]*\bsrc=)[^>]*>([\s\S]*?)<\/script>/g)].map(m => m[1]);
ok(blocks.length === 1, "exactly one inline script", "got " + blocks.length);
const code = blocks[0];

// --- 2. the page's own script, against a stub DOM and a controllable fetch --------------------
function makePage(detailBehaviour) {
  const els = new Map();
  const el = (id) => {
    if (!els.has(id)) {
      els.set(id, {
        id, value: "", textContent: "", innerHTML: "", style: {}, disabled: false, checked: false,
        dataset: {}, addEventListener() {}, onclick: null, onchange: null,
      });
    }
    return els.get(id);
  };
  const documentStub = {
    getElementById: (id) => el(id),
    querySelector: () => ({ value: "drugs" }),      // the drug-mode radio
    querySelectorAll: () => [],                      // the onchange wiring; not exercised here
  };
  const contacted = [];
  const fetchStub = async (u, opts = {}) => {
    contacted.push(u);
    if (u.startsWith("https://api.platform.opentargets.org")) {
      const q = JSON.parse(opts.body).query;
      if (q.includes("search(queryString")) {
        return { json: async () => ({ data: { search: { hits: [{ id: "EFO_1", name: "Peyronie disease" }] } } }) };
      }
      if (q.includes("disease(efoId:")) {
        return { json: async () => ({ data: { disease: { name: "Peyronie disease", associatedTargets: {
          rows: [
            { target: { approvedSymbol: "GENE1", id: "ENSG0001" }, score: 0.9 },
            { target: { approvedSymbol: "GENE2", id: "ENSG0002" }, score: 0.4 },
          ] } } } }) };
      }
      if (q.includes("target(ensemblId:")) {
        return { json: async () => ({ data: { target: { drugAndClinicalCandidates: { count: 1,
          rows: [{ drug: { name: "DRUG" + q.match(/ENSG000(\d)/)[1], id: "CHEMBL" + q.match(/ENSG000(\d)/)[1] } }] } } } }) };
      }
      if (q.includes("drug(chemblId:")) {
        const which = detailBehaviour(q);
        if (which === "throws") throw new Error("network down");
        if (which === "errors") return { json: async () => ({ errors: [{ message: "service error" }] }) };
        return { json: async () => ({ data: { drug: { drugType: null, maximumClinicalStage: null,
          mechanismsOfAction: { rows: [] } } } }) };
      }
      throw new Error("unexpected Open Targets query: " + q);
    }
    if (u.includes("europepmc")) return { json: async () => ({ hitCount: 0 }) };
    if (u.includes("clinicaltrials.gov")) return { json: async () => ({ totalCount: 0 }) };
    throw new Error("unexpected host: " + u);
  };

  const capture = "return { run, render, mode, detail: () => [DETAIL_FAILED, DETAIL_ASKED], " +
                  "rows: () => ROWS.map(r => ({label: r.label, moa: r.moa, stage: r.stage, " +
                  "detailFailed: !!r.detailFailed, papers: r.papers})) };";
  const api = new Function("document", "fetch", "location", code + "\n" + capture)(
    documentStub, fetchStub, { search: "" });
  api.setDisease = (v) => { el("dz").value = v; };
  api.out = () => el("out").innerHTML;
  api.status = () => el("status").textContent;
  api.contacted = contacted;
  return api;
}

// --- 2a. a successful lookup that records nothing still prints a dash ------------------------
{
  const api = makePage(() => "empty");
  api.setDisease("Peyronie's disease");
  let evaluated = false;
  try { await api.run(); evaluated = true; } catch (e) { console.log("  FAIL run() threw: " + e.message); fail++; }
  ok(evaluated, "the page's inline script runs end to end against the stub (drug mode)");
  const htmlOut = api.out();
  ok(api.rows().length === 2, "both drugs reached the table", "got " + JSON.stringify(api.rows()));
  ok(!api.rows().some(r => r.detailFailed), "an answered lookup is not marked as a failure");
  ok(htmlOut.includes("—"), "a drug the service answered about, with nothing recorded, still prints a dash");
  ok(!htmlOut.includes("could not look up"), "and it is NOT printed as a lookup that failed");
  ok(!htmlOut.includes("could not be fetched"), "no failure warning when nothing failed");
  ok(api.detail()[0] === 0, "the failure counter is zero", "got " + api.detail()[0]);
}

// --- 2b. a thrown lookup names itself on the row and above the table ------------------------
{
  const api = makePage(() => "throws");
  api.setDisease("Peyronie's disease");
  try { await api.run(); } catch (e) { console.log("  FAIL run() threw: " + e.message); fail++; }
  const htmlOut = api.out();
  ok(api.rows().length === 2, "a failed description does not delete the drug from the list");
  ok(api.rows().every(r => r.detailFailed), "every failed row is marked as failed");
  ok(htmlOut.includes("could not look up"), "the row says the description could not be looked up");
  ok(htmlOut.includes("2 of 2 drug descriptions could not be fetched"),
     "the warning counts the failures", htmlOut.slice(0, 300));
  ok(htmlOut.includes("not a finding about the drug"),
     "the warning says in words that this is not a fact about the drug");
  // the paper counts are a different request and must survive the failure
  ok(api.rows().every(r => r.papers === 0), "the paper counts are still measured and reported");
}

// --- 2c. a GraphQL `errors` answer is a failure too, not an empty record --------------------
{
  const api = makePage(() => "errors");
  api.setDisease("Peyronie's disease");
  try { await api.run(); } catch (e) { console.log("  FAIL run() threw: " + e.message); fail++; }
  ok(api.rows().every(r => r.detailFailed), "a GraphQL error is counted as a failed description");
  ok(api.out().includes("could not look up"), "and the row says so rather than printing a dash");
}

// --- 3. no unqualified swallow left in the inline script ------------------------------------
ok(!/\}\s*catch\s*\{\s*\}/.test(code), "no bare catch {} discards a failure on the page");

console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
