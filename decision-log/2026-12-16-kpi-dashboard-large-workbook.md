# How to build a KPI dashboard from a 400 MB workbook (100k+ rows) plus a small workbook, shared with leadership as HTML
Date: 2026-12-16
Status: decided (option C), 2026-12-16
Confidence: medium-high

## Framing
- Problem: Current state is a browser HTML dashboard that has never been tested on the 400 MB workbook. Target is a KPI dashboard the team can load and leadership can open. Gap: no proven method for handling a 400 MB source without crashes, data leakage, or wrong numbers.
- Symptom: the builder does not know whether the dashboard works at real size.
- Probable root cause: the whole raw workbook is parsed in the browser on every use, and the "save as HTML" sharing step embeds the raw data.
- Goal and metric: KPIs match control totals from the data owner within 0.1% (tolerance to be agreed). Team load time under 30 seconds on a standard work laptop. Shared file is under 5 MB and contains no row-level data. Target date for first working version: 2027-01-15 (30 days). Review: 2027-03-16 (90 days). Allow about one week extra over the holiday period.
- Constraints: no Power BI access for the builder; team access unknown. Data is confidential, so no data goes to web search or outside services. Team owns the data and will load files. Leadership receives a single HTML file.
- Affected and approvers: builder (owns the build), data owner (owns the 400 MB file and KPI definitions), team (loads files), leadership (consumes output), IT or privacy contact (approves sharing of an HTML file containing company data).
- Cost of doing nothing: not measured. Placeholder: assume 2 to 3 people lose 1 to 2 hours a week to failed loads and rework. Verify.
- Assumptions:
  1. The 400 MB file is one main sheet with 100k+ rows and about 80 columns (reported by the user). That is about 8 million cells at minimum. The 400 MB works out to about 4 KB per row, or about 50 bytes per cell. That is plausible for text-heavy data, so the size is mostly real data, not formatting bloat. Verify the exact row count and whether formatting adds to it.
  2. KPIs can be computed from totals, counts, and ratios grouped by period or segment. No row-level drill-down is needed.
  3. The builder can run Python on a work laptop, or can use Excel Power Query. IT permits this.
  4. Leadership needs a file, not a live link. Refresh happens when the data owner sends a new extract.
  5. The data may include personal data. Unknown. Verify with the data owner.
  6. The team can accept a workflow change in which the big file is processed once and the team loads a small file.
  7. No external network calls are made from the HTML. Verify.

## Answers to open questions (2026-12-16)
Answered by the builder:
1. Is a static snapshot (PDF, slides, read-only Excel) acceptable for leadership? **No.** Leadership needs an interactive HTML file.
2. Can the builder run Python on the work laptop? **Yes.**
3. Do the builder and leadership have Power BI licences? **No.**

Effect on the options:
- E (Power BI) is ruled out: no licences.
- F (Excel-native) is ruled out as the main route: it only delivers a static snapshot, which leadership does not accept. It stays as a fallback only if the script route fails test H or reconciliation.
- Assumption 3 is confirmed for Python. Assumption 4 is refined: leadership needs an interactive file, not a static one.
- The tie between C and F is resolved in favour of C.

**Decision: C.** A Python script prunes the 400 MB workbook to the needed columns and pre-aggregates it once into a small KPI file; a small interactive HTML front-end reads only that file. Run test H first (this week) as planned.

Still open: whether IT formally approves running the script on company data, whether the data contains personal data, the KPI definitions and control totals, and whether leadership needs row-level drill-down (if yes, revisit D).

## Options and scores
Diagnostic method: theory of constraints. Work piles up at one step, the parse of the 400 MB file. Expected value was used for the Power BI access question.

Weights: impact 30%, speed 20%, cost 15%, risk 15%, reversibility 10%, evidence 10%.

| # | Option | Impact | Speed | Cost | Risk | Revers. | Evidence | Weighted |
|---|---|---|---|---|---|---|---|---|
| A | Keep current browser HTML, data embedded in the file (do nothing) | 1 | 2 | 4 | 1 | 4 | 1 | 1.95 |
| B | Browser-only HTML parsing both workbooks, optimised (web worker, no embedding). Keeping only needed columns in the browser does not cut parse work, because the whole sheet is still decompressed and parsed. | 2 | 3 | 4 | 2 | 4 | 2 | 2.70 |
| C | Script pre-aggregates the big file once to a small KPI file; small HTML front-end (recommended) | 4 | 4 | 4 | 4 | 5 | 4 | **4.10** |
| D | Convert to Parquet; DuckDB-WASM or similar in browser | 4 | 2 | 3 | 3 | 4 | 3 | 3.20 |
| E | Power BI (only if licence confirmed) | 5 | 3 | 2 | 3 | 3 | 5 | 3.65 |
| F | Excel-native: Power Query, PivotTables, KPI sheet; leadership gets PDF or slides | 3 | 4 | 5 | 3 | 5 | 4 | 3.80 |
| G | Company-approved hosted BI tool (unknown) | 4 | 2 | 3 | 2 | 3 | 3 | 2.95 |
| H | Experiment first: one-day timed test on the real file | not ranked | | | | | | pre-step to C |

Notes:
- H is a gate, not a final fix. It is run before C and is not ranked.
- Column question (about 80 columns): will a pre-aggregated extract that keeps only the columns the dashboard needs fix the load problem? Yes, if the pruning happens outside the browser, in the script (C) or in Power Query (F). The browser then never sees the 400 MB file, and load time and memory scale with the small extract. The pruning does not fix B, because the browser still has to read every column first. The extract size depends on how many of the 80 columns the KPIs use. Not known yet. Verify with the column list in test H. The schema check must also confirm the 80 column names and types on each new drop, since a renamed header can break the extract silently.
- E scores about 4.15 if licences are confirmed (speed 4, cost 4). It then ranks first.
- C and F differ by exactly 0.30. Under the rule, they are within 0.3. The choice depends on priorities. Question for the user: must leadership get an interactive HTML, or is a static snapshot acceptable? If the snapshot is acceptable, F is equally good and simpler.

Recommendation: C (pre-aggregate with script, small HTML front-end).
Fallback: F (Excel-native) if the script route is blocked by IT or the builder cannot run code.

When the answer changes:
- Power BI licence confirmed for the builder and the leadership viewers: choose E.
- IT blocks scripts: choose F.
- Leadership needs row-level drill-down: choose D, with a governed data store, not a single file.
- Leadership needs live refresh: choose E or G.
- Test H shows browser parsing is fast and light on memory: B becomes viable, but it still ranks below C (3.00). Privacy and reliability still favour C.

## Flaws and fixes
Pre-mortem: the plan failed in six months. Likely reasons:
1. The script's aggregates do not match how the business defines KPIs (definition drift), so leadership sees numbers that conflict with finance. Severity high, likelihood medium.
2. The team keeps loading the raw 400 MB file, or old versions circulate. Two versions exist. Severity high, likelihood high.
3. The script works only on the builder's laptop and nobody else can re-run it when the builder is busy. Severity medium, likelihood medium.

Other flaws found:
4. Browser load of the 400 MB file fails or runs very slowly. My estimate, not tested: with about 80 columns and 100k+ rows there are roughly 8 million cells. A 400 MB .xlsx is zipped XML and may expand to roughly 3 to 5 times its size (assumption, verify). Each cell held as a JavaScript object may take on the order of 100 bytes or more, so cell objects alone could need roughly 1 GB or more of memory before any calculation. Peak memory could exceed what a browser tab handles on a typical laptop. The extra columns make this worse, not better. Severity high, likelihood high. Fix: do not parse the raw file in the browser. Prune to needed columns and aggregate in the script (C). Run test H first to measure the real peak.
5. Sharing risk: if the HTML is saved after loading the data, the file contains the raw data. Anyone who gets the file gets the data. Severity high, likelihood high. Fix: the shared file holds aggregates only. Add an "export KPI snapshot" button that writes only totals. Suppress any group under a minimum size (assume 10 rows, verify). Share through the internal file system, not email. IT or privacy review before sharing. If personal data is involved, a qualified privacy professional should review.
6. Loading workflow: wrong file version, wrong sheet, renamed columns, numbers stored as text, dates read as text, two files with mismatched periods. KPIs can populate with wrong values and no warning. Severity high, likelihood high. Fix: schema check on load (required columns, types, date range). Show control totals and row counts on screen. Refuse to show KPIs when a check fails.
7. Measurement flaw: a join on a non-unique key can inflate totals while the KPIs still look plausible. Severity medium, likelihood medium. Fix: reconcile totals to the data owner's control totals each cycle.
8. Second-order effects: leadership may treat the numbers as final and forward the file. Other teams may copy the numbers into their own reports. Severity medium, likelihood medium. Fix: stamp the file with data date, source file names, row counts, and version. Label it "internal, confidential."
9. Execution: one builder owns the script, and the holiday period may slip dates. Severity medium, likelihood medium. Fix: write the script with a README and KPI definitions file. Name a backup runner.
10. Bias: sunk cost in the existing HTML. Overconfidence in dates. Fix: decide on C by the 30-day date, not by how much HTML is already built.

## Plan and review
Metric: KPIs within 0.1% of control totals (tolerance to agree). Team load under 30 seconds. Shared file under 5 MB with zero row-level rows.

This week:
1. Builder: confirm the row count, the sheet count, and the 80-column header list. Mark which columns the KPIs use. The extract keeps only those. Owner: builder.
2. Builder: run test H on a local copy, timing the parse and recording peak memory. Owner: builder.
3. Builder and data owner: agree KPI definitions and control totals. Confirm whether the data contains personal data. Owner: data owner, with builder.
4. Done 2026-12-16: Python runs on the work laptop; no Power BI licences. Builder still confirms with IT that running the script on this data is approved. Owner: builder.

30 days (2027-01-15): the script produces a small KPI file. KPIs reconcile to control totals. The team loads the small file in under 30 seconds. Check: reconciliation sheet signed off by the data owner.

90 days (2027-03-16): review. If the team and leadership used the file for two data cycles with no reconciliation failures, scale: make it a template. If reconciliation failed twice, change: move to D or E.

Kill criterion: stop the HTML route if a reconciliation difference above tolerance persists for two consecutive data drops, or if the data owner does not agree KPI definitions by day 30. Escalate to F (Excel-native) or to a company BI tool.

## Outcome (fill in at review)
(pending)
