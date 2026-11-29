# DR-0119 — Register the NSDC sanctions register's legal-entities export

**Category:** operations / preservation | **Status:** Approved | **Decided:** 2026-11-29 by founder/principal editor
**Origin:** issue #46; DR-0118's *Consequences of approval* name this candidate first. The founder chose on 2026-11-29 to register this one class now (not vessels or individuals) and ruled its cadence the same day | **Supersedes:** — | **Superseded by:** —
**Numbering:** drafted as `DR-pending-ua-nsdc-legal-entities-registration` and numbered DR-0119 at merge (DR-0102).
**Relates to:** DR-0067 (registration schema), DR-0071(a), DR-0074 (capture series), DR-0093 §3 (a person as agent of record), DR-0097, DR-0103 (registration classes), DR-0118 (file import)

> **AI provenance (§80).** Drafted 2026-11-29 by an AI assistant (Anthropic
> Claude Code agent session). The founder ruled two questions, each put with
> three options and a recommendation, and chose the recommended option both
> times: which classes to register now (legal entities only) and how often
> to capture (monthly). The founder approved the record as drafted on
> 2026-11-29 (option A of three: approve and merge; read first; amend).
> Approval authorises the registration and imports described, **executed on
> the archive server by the founder**; this record executes nothing. The wording, reasons and consequences are the
> drafter's. **Verified in this session:** `register.py --check` (23
> candidates validate); a rehearsal, in a throwaway database built from
> current `main`'s DDL, of steps 3 and 5 below: registration with `--only`,
> then `file_import.py --dry-run` and a real import of a **synthetic**
> three-row file with the recorded header (1 acquired, 0 failed,
> `acquisition_route` `file-import`, 0 documentary assertions), and the
> refusal of the individuals class. **Not verified:** anything on the archive
> server or against the register itself; a real export (the delimiter and
> quoting are still assumed, `collector/README.md`); the register's terms of
> use. This session cannot reach the archive server, and automated sessions
> get HTTP 403 from the register.

## Context

The NSDC State Register of Sanctions is the seventh sanctions authority; the
other six are registered and collected (DR-0093, DR-0096, DR-0098, DR-0105).
Its exports were verified by human-assisted browser access on 2026-09-22/23
([`verification-ua-nsdc-sanctions.md`](../sources/verification-ua-nsdc-sanctions.md))
and split into three candidates so DR-0071(b) applies to individuals only.

Registration was held because the collector could not fetch from behind the
register's Cloudflare challenge. DR-0118 (approved 2026-11-17) chose a file
import as the path, and it now exists: the schema change (issue #196) and
`collector/file_import.py` (issue #197). The live database has not yet taken
that schema change: DR-0118 *Executed* says it goes through
[`schema-reload.md`](../runbooks/schema-reload.md) before the first import.

## Alternatives considered

**A. Which classes now** (ruled 2026-11-29):

1. **Legal entities only** (chosen). No personal-data constraint; the best
   verified of the three. The first real import tests the file-import path on
   real data before the other two depend on it.
2. Legal entities and vessels, two records. Faster, but a fault in the path
   found on the first import would hit both.
3. All three, with individuals registered but not imported until DR-0072's
   successor. A registered source that cannot be collected for months.

**B. Capture cadence** (ruled 2026-11-29). The class default is weekly, but
every capture is a person's download:

1. **Monthly** (chosen), with a recurring card, as for
   `un-hrmmu-protection-of-civilians` (issue #82). A change made and reversed
   inside a month is missed.
2. Weekly. Easier to let slip, and a slipped week reads as a gap.
3. On each new decree. Fewest captures, but nothing in the project alerts the
   person to a decree.

## Decision

On approval:

1. **`ua-nsdc-sanctions-legal-entities` is registered** with its candidate
   field values at approval, by `register.py --commit --only
   ua-nsdc-sanctions-legal-entities`. Among them, inherited from class
   `UA-state-investigations` unless overridden: `capture_format: warc`
   (imported files are stored as WARC resource records, DR-0118 *Executed*),
   `default_access_tier: public`, `rights_permission: may-preserve`
   (override), grades B / "2" (override, triage only, DR-0027).
2. **Cadence: monthly** (ruling B), set as `collection_cadence: monthly` in
   the candidate, overriding the class's weekly.
3. **Collection is by file import only** (DR-0118): a person downloads the CSV
   from the verified export URL in a browser, then runs `file_import.py` with
   the register's stated count. Each import is one human act, with the person
   as agent of record (DR-0093 §3). `collector/run.py` is not used for this
   source.
4. **The live schema is brought up to date first**, by `schema-reload.md`,
   before the first import. Registration does not need the new column; the
   import does.
5. **Scope:** the one export
   `https://drs.nsdc.gov.ua/registry-api/subjects/export/legal/csv?lang=uk`,
   whole, each capture a new member of the capture series (DR-0074). Not the
   XLSX export, not the register's pages.
6. **Nothing crosses Gate 2** (DR-0066). No record is structured, nothing
   published. The `public` tier publishes nothing by itself: Gate 3 needs a
   recorded rights review (CDR-P3-45, DR-0117), and the rights position is
   unverified.
7. **Independent of `ua-nsdc-sanctions-vessels`, `ua-nsdc-sanctions-individuals`
   and every other pending registration.** Approving this does not authorise
   them.

### How to execute

On the archive server, on current `main`, with `.venv` active, as the person
`pipeline_agent` used for earlier registrations (DR-0093 step 1).

```bash
# 1. schema: read-only check, then the runbook if it reports drift
python3 schema/check_drift.py --dbname uiw
#    exit non-zero -> docs/runbooks/schema-reload.md steps 2 to 8

# 2. candidates still valid
python3 sources/register.py --check

# 3. register
python3 sources/register.py --dry-run --only ua-nsdc-sanctions-legal-entities
python3 sources/register.py --commit --dbname uiw \
        --agent <person agent id> --only ua-nsdc-sanctions-legal-entities
```

4. In a browser: open `https://drs.nsdc.gov.ua/`, pass the challenge, go to
   "Data integration" > "Loading subjects", download the legal-entities CSV.
   Note the time (with time zone) and the count the register shows for legal
   entities. Copy the file to the server. Nothing from the browser session
   (cookies, `cf_clearance`) goes into the repository or the command line.

```bash
# 5. import: dry run first, then for real
python3 collector/file_import.py --source ua-nsdc-sanctions-legal-entities \
    --file <path to the CSV> --downloaded-at <time with zone> \
    --stated-count <count shown> --dbname uiw --agent <person agent id> \
    --archive-root ~/uiw-archive --dry-run
python3 collector/file_import.py --source ua-nsdc-sanctions-legal-entities \
    --file <path to the CSV> --downloaded-at <time with zone> \
    --stated-count <count shown> --dbname uiw --agent <person agent id> \
    --archive-root ~/uiw-archive

# 6. where the project stands
PAGER=cat psql -d uiw -c "SELECT count(*) FROM documentary_assertion;"
PGDATABASE=uiw python3 storage/measure.py --archive-root ~/uiw-archive
python3 release/baseline.py --check --dbname uiw
```

Expected: step 5's dry run prints `checks pass` with records equal to the
stated count (9,682 on 2026-09-22; the number will have moved); the real run
1 acquired, 0 failed, 0 documentary assertions. If the dry run refuses the
header, the export's delimiter or quoting differs from what the check assumes
(`collector/README.md`): record the refusal here and stop. Nothing is written
on a refusal.

## Consequences

1. Seven of seven sanctions authorities have at least one registered class.
2. **Every capture costs a person's time**, monthly. A recurring card is filed
   once the first import succeeds; the board, not this record, tracks it.
3. The first real import is also the first real test of DR-0118's path. A
   fault found there is fixed before vessels is proposed.
4. Rights stay unverified, and whether the register's terms allow storing the
   export is still open (DR-0118 *Open points*).
5. The register can change its export URL or header; the header check fails
   closed and the refusal is recorded as a failed attempt.

## Open questions for the founder

None.

*Executed:* not executed.
