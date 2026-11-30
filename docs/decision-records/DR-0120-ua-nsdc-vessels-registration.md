# DR-0120 — Register the NSDC sanctions register's vessels export, after the first legal-entities import

**Category:** operations / preservation | **Status:** Approved | **Decided:** 2026-11-30 by founder/principal editor
**Origin:** issue #46. The founder asked on 2026-11-30 to register vessels next, chose to have it drafted before DR-0119's first import with its execution gated on that import, and ruled its cadence the same day | **Supersedes:** — | **Superseded by:** —
**Refines:** DR-0119 Consequence 3 ("a fault found there is fixed before vessels is proposed"): vessels is *proposed* now, but nothing in it is *executed* until that import has succeeded (Decision 1 below). DR-0119 itself is unchanged.
**Numbering:** drafted as `DR-pending-ua-nsdc-vessels-registration` and numbered DR-0120 at merge (DR-0102).
**Relates to:** DR-0067, DR-0071(a), DR-0074, DR-0093 §3, DR-0097, DR-0103, DR-0118 (file import), DR-0119 (legal entities)

> **AI provenance (§80).** Drafted 2026-11-30 by an AI assistant (Anthropic
> Claude Code agent session). The founder made two rulings, each put with
> three options and a recommendation, and chose the recommended option both
> times: draft vessels now, with its execution gated on the legal-entities
> import, and capture it monthly in the same sitting as legal entities. The
> founder approved the record as drafted on 2026-11-30 (option A of three:
> approve and merge; read first; amend). Approval authorises the
> registration and imports described, **executed on the archive server by
> the founder once the gate holds**; this record executes nothing. The
> wording, reasons and consequences are the drafter's. **Verified in this
> session:** `register.py --check` (23 candidates validate); step 0's gate
> query, as revised (no row before a synthetic import, one after, none once
> that run is marked failed while its attempt still reads `success`); in a throwaway
> database built from current `main`'s DDL, registration of both
> classes with `--only`, then `file_import.py --dry-run` and a real import of
> a **synthetic** three-row file with the recorded 16-field vessels header (1
> acquired, 0 failed, route `file-import`, 0 documentary assertions); and a
> synthetic legal-entities file offered as vessels, refused as a recorded
> failure naming the extra field (`tax_id`). **Not verified:** anything on
> the archive server or against the register; a real export; the register's
> terms of use. Automated sessions get HTTP 403 from the register.

## Context

DR-0119 (approved 2026-11-29) registers `ua-nsdc-sanctions-legal-entities`
and makes its first real import the first test of DR-0118's file-import path
on real data. It says vessels follows once any fault found there is fixed.
That import has not yet been run.

`ua-nsdc-sanctions-vessels` was verified on 2026-09-22/23 by human-assisted
browser access ([`verification-ua-nsdc-sanctions.md`](../sources/verification-ua-nsdc-sanctions.md)
§2b, §2d): export URL confirmed in DevTools, 888 records matching the
register's own count, 16 fields (legal entities' 17 minus `tax_id`). It
carries no DR-0071(b) personal data. `collector/export_checks.py` already
records its header, so `file_import.py` accepts it.

## Alternatives considered

**A. When to propose** (ruled 2026-11-30):

1. **Draft now, execution gated on the first legal-entities import**
   (chosen). The record is ready when the import succeeds; no extra founder
   round then. A fault the import exposes is fixed before this record's steps
   run.
2. Treat the legal-entities import as done. Not true, and it would skip the
   test DR-0119 set up.
3. Wait, as DR-0119 Consequence 3 reads.

**B. Capture cadence** (ruled 2026-11-30):

1. **Monthly, in the same sitting as legal entities** (chosen). One browser
   visit, two downloads, two imports; one recurring card covers both.
2. Quarterly. Fewer captures, a second schedule to remember.
3. Weekly (class default). Out of step with legal entities, and a manual
   weekly chore.

## Decision

On approval:

1. **Gate.** None of the steps below runs until DR-0119's first
   legal-entities import has succeeded (1 acquired, 0 failed) and any fault
   it exposed is fixed on `main`. If that import is refused or fails, this
   record waits; it is not executed around the fault.
2. **`ua-nsdc-sanctions-vessels` is registered** with its candidate field
   values at approval, by `register.py --commit --only
   ua-nsdc-sanctions-vessels`. Inherited from class `UA-state-investigations`
   unless overridden: `capture_format: warc` (WARC resource record),
   `default_access_tier: public`, `rights_permission: may-preserve`
   (override), grades B / "2" (override, triage only, DR-0027).
3. **Cadence: monthly** (ruling B), `collection_cadence: monthly` in the
   candidate, captured in the same sitting as legal entities.
4. **Collection is by file import only** (DR-0118), each import one human act
   with the person as agent of record (DR-0093 §3).
5. **Scope:** the one export
   `https://drs.nsdc.gov.ua/registry-api/subjects/export/vessel/csv?lang=uk`,
   whole, each capture a new member of the capture series (DR-0074). Not the
   XLSX export, not aircraft (0 records), not the register's pages.
6. **Nothing crosses Gate 2** (DR-0066). The `public` tier publishes nothing
   by itself: Gate 3 needs a recorded rights review (CDR-P3-45, DR-0117).
7. **Independent of `ua-nsdc-sanctions-individuals`** and every other pending
   registration. Approving this does not authorise them.

### How to execute

On the archive server, on current `main`, with `.venv` active, as the person
`pipeline_agent` used for DR-0119, **after the gate in Decision 1 holds**.

```bash
# 0. the gate: a finished legal-entities import run, 1 acquired, 0 failed.
#    The run is checked, not the attempt: the attempt is recorded 'success'
#    before quarantine and preservation, so a later failure leaves it so.
PAGER=cat psql -d uiw -c "SELECT r.id, r.ended_at, r.items_acquired, r.items_failed
  FROM collector_run r
  JOIN acquisition_attempt a ON a.collector_run_id = r.id
  JOIN source s ON s.id = a.source_id
  WHERE s.name = 'NSDC State Register of Sanctions — legal entities'
    AND a.acquisition_route = 'file-import'
    AND r.ended_at IS NOT NULL AND r.items_acquired = 1 AND r.items_failed = 0;"
#    expect at least one row; otherwise stop here

# 1. register
python3 sources/register.py --check
python3 sources/register.py --dry-run --only ua-nsdc-sanctions-vessels
python3 sources/register.py --commit --dbname uiw \
        --agent <person agent id> --only ua-nsdc-sanctions-vessels
```

2. In the browser, on the same "Data integration" > "Loading subjects" tab as
   for legal entities, download the vessels CSV. Note the time (with time
   zone) and the count the register shows for vessels. Nothing from the
   browser session goes into the repository or the command line.

```bash
# 3. import: dry run first, then for real
python3 collector/file_import.py --source ua-nsdc-sanctions-vessels \
    --file <path to the CSV> --downloaded-at <time with zone> \
    --stated-count <count shown> --dbname uiw --agent <person agent id> \
    --archive-root ~/uiw-archive --dry-run
python3 collector/file_import.py --source ua-nsdc-sanctions-vessels \
    --file <path to the CSV> --downloaded-at <time with zone> \
    --stated-count <count shown> --dbname uiw --agent <person agent id> \
    --archive-root ~/uiw-archive

# 4. where the project stands
PAGER=cat psql -d uiw -c "SELECT count(*) FROM documentary_assertion;"
python3 release/baseline.py --check --dbname uiw
```

Expected: the dry run prints `checks pass` with records equal to the stated
count (888 on 2026-09-22); the real run 1 acquired, 0 failed, 0 documentary
assertions. A header refusal is recorded here and stops the run.

## Consequences

1. Six of the seven sanctions authorities stay fully registered; the seventh
   gains its second class. Only individuals remains, held by DR-0118 Decision
   4 until DR-0072's successor.
2. The monthly card filed after DR-0119's first import covers both classes.
3. Rights and the register's terms of use stay unverified (DR-0118 *Open
   points*).

## Open questions for the founder

None.

## Revision note, 2026-11-30 (DR-0102 Decision 7)

Revised in place: approved and revised in the same session, never merged to
`main`, and the founder ruled the change on 2026-11-30 (option A of three:
revise in place; merge then supersede; close and redraft). Reason: an
automated review of PR #207 found that step 0 checked the acquisition
attempt, which `collector/pipeline.py` records as `success` before
quarantine and preservation, so an import that failed afterwards would still
have opened the gate. Step 0 now checks the collector run instead. Replaced
text, in full:

```
# 0. the gate: DR-0119's import is recorded as a success
PAGER=cat psql -d uiw -c "SELECT a.outcome, count(*) FROM acquisition_attempt a
  JOIN source s ON s.id = a.source_id
  WHERE s.name = 'NSDC State Register of Sanctions — legal entities'
    AND a.acquisition_route = 'file-import' GROUP BY 1;"
#    expect at least one 'success'; otherwise stop here
```

and, in the AI provenance block: "step 0's gate query (empty before a
synthetic import, `success` after)".

*Executed:* not executed.
