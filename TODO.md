# TODO — Liber Primus

The working plan. **Write a plan here before the first edit** (AGENTS.md): goal, approach, rejected
alternatives, what you're *not* doing, blast radius, rollback. When a stage is done, collapse it to one line
under "Done" with its commits. The full text stays in git history. Status and next research steps live in
[`MASTER_TRACKER.md`](MASTER_TRACKER.md) §1, not here.

---

## Active

### Idea backlog, 2026-11-13: what has not been tried

**Ideas only. Nothing below is declared or run.** Each stage still needs its own declaration (model, family size,
thresholds, controls) committed before its first run. Figures marked "estimate" are for ranking and get replaced by
control measurements then.

- **Goal.** An ordered list of attacks that no constraint (C1–C28, L1–L5), ledger or stage has covered, each concrete
  enough to declare.
- **Revised 2026-11-13 (same day).** The draft named its stages AA–AL, which collided with the finished stages AA–AH
  (findings §25–§32, C21–C28). They are renumbered AI–AT in the same order. The draft was also written against
  C1–C20. Where C21–C28 already cover part of a stage, that stage now says so: AK (offset labels are C22),
  AL (C23 covers in-step periods), AQ (C27 and C28 add sources) and AR (C22 and C23 shrink the moduli).
- **Approach.** Read the tracker, the findings register and the attack catalog. Re-derive one archived claim (the
  payload overlap, stage AI). Look at scans 32, 40 and 50.
- **Not done in this pass.** No LP2 statistic was computed, no code was written, nothing was fetched, nothing is committed.
- **Blast radius.** This file and one pointer line in the tracker. **Rollback:** `git restore TODO.md MASTER_TRACKER.md`.

**How Cicada has worked so far.** These are style priors from the solved material, not constraints.

1. The key is announced in the book before it is used. DIVINITY and CIRCUMFERENCE are plaintext words, and "the primes
   are sacred, the totient function is sacred" comes before AN END's φ(prime) stream. The last announcements we hold are
   "a page that hashes to" (a 512-bit digest) and "shed our own circumferences, find the divinity within".
2. A worked example comes before the real thing. The scan-32 square computes 3301 − p(F + 1) along a spiral, and its
   start cell is printed in red.
3. Outside the book, each stage from 2012 to 2014 hid the next step in an artefact (OutGuess in a JPEG, two files to
   XOR, trailing whitespace), not in harder mathematics. Tier: memory and community. The repo holds no primary source
   for this yet (stage AP).
4. The authors make mistakes (WIDSOM), so nothing may depend on perfect sync.

**What the one anomaly could be.** 86 doublets survive where 447 are expected. Five mechanisms fit L1–L4. M1 and M2 are
in [findings §7](reference/findings/lp2_logic_findings_2026-09-29.md). M3–M5 are new, and each made a prediction nobody
had checked. Stage AJ (findings §34) has since excluded M3 and confined M4 to seams that ignore layout.

| | Mechanism | Predicts | Stage |
|---|---|---|---|
| M1 | A re-key whose replacement equals the original 19 % of the time (C8) | nothing further | — |
| M2 | A hand check that is 81 % reliable | nothing further | — |
| M3 | The rule cannot see some runes. 447 / 29 = 15.4 would-be doublets per rune, so 86 survivors is 5.6 runes' worth | The survivors sit on 5 or 6 rune identities, not 29. Named instance: a script that compared Latin spellings would miss the five runes with two spellings (U/V, C/K, S/Z, NG/ING, IA/IO), which gives 77 | **Excluded by AJ** (L6, findings §34): 32 on the top six, 10 on the five |
| M4 | A perfect rule, then seams. The stream had no doublets at all, and a later step put unrelated runes side by side at 19 % of positions: inserted nulls, a second key layer that changes value there, or a transposition that keeps 81 % of neighbours | The seams are not at word ends (C1), line ends (L2) or a fixed period ≤ 32 (L3). Nulls at the needed rate would also stretch the words (stage AN) | AN (§37): word shapes have no power at ρ = 9.6 %, so open. AJ (§34): the survivors ignore word, line, page and clause position |
| M5 | The doublets are deliberate marks, such as key changes, and every accidental one was removed | The text between two marks has structure of its own | AK (§35): no stretch between survivors has its own key of period ≤ 40. Longer or slipping keys open |

**The backlog, in the order I would run it.**

| Stage | What | New sources? | Cost | Why this rank |
|---|---|---|---|---|
| AO | Scan overlay: red titles, initials, dots, cuneiform | scans on disk | 1–2 sessions | Data the master drops. Feeds AQ; sub-sections would be new unit labels for AK's test |
| AP | Provenance, missing OutGuess output, signed messages, the ledgers' own lists | network (pre-approved) | 1 session | Items 1 and 2a done (§40: payloads are artefacts; 8 signed messages recovered). Left: item 3 for messages outside the scans, item 4 the ledgers' lists |
| AQ | Named streams on the lag-1 difference, then consumed backwards, then φ(n)-type functions | no | 1 hour of compute each | Catalog row 11 at the one lag that is anomalous |
| AR | The square as a generator: Fibonacci mod M as a prime index | no | 1 hour | The only recipe printed inside LP2. Low prior |

#### AO: scan overlay

Seen on scans 32, 40 and 50 today, and absent from `data/canonical/liber_primus_master.txt`:
- Section and sub-section titles are in red and end at a red dotted mark. The first rune is a large red initial.
- The square's start cell, 3299, is red.
- Scan 40 has five black dots. Scan 50 has three, unevenly spaced.
- Scan 50 ends with two lines of cuneiform. `reference/community/images/Symbols_page34.png` reads them as 10·7·10·3
  and 50·5·1.
- Scan 32 has a hand-drawn loop between the square and section 11.

**Deliverable.** A tested overlay file: per scan, the red spans as rune offsets, the initials, dot centres in pixels,
numerals and drawings. A script builds it from the JPGs where it can; the rest is entered by eye. Canonical stays
untouched.

**Uses.** Exact title spans (titles are the only cribs with known boundaries); sub-section starts as new unit labels for AK's test (C29 used only the master's units);
dot and cuneiform numbers as named values for AQ; a check on M5 (do the marks line up with survivors?).

**Declaration of AO-1, the automated red census (2026-12-22, before any pixel was measured).** Stage AP's lesson
(§40: a by-eye rune reading missed 6 of 18 glyphs) puts machine measurement first.
- **Red.** A pixel is red iff R ≥ 150 and R − max(G, B) ≥ 80. The mask is pooled to 4 × 4 blocks (a block is red if
  any pixel is), and blocks are labelled 8-connected. Components of ≥ 10 blocks are kept, with their bounding box, area
  and mean colour.
- **Lines.** Dark pixels (grey < 100, not red), with row runs whose dark count is ≥ 0.5 % of the width, merged across
  gaps < 10 px, and runs ≥ 20 px tall kept. A page is **mapped** iff its detected line count equals the master's count
  of rune-bearing lines on that page. Then detected line k is master line k.
- **Check (declared expectation).** On mapped LP2 pages, the first line of each master segment (sections 7–15) holds a red
  component, because titles and initials are red. If fewer than 7 of the mapped section starts do, the detector is
  **under-sensitive** and AO-1 is recorded as void for the unit question.
- **Measurement.** On mapped LP2 pages, every line that holds red is classified as a master segment start, a paragraph
  start, or **unmarked**. Unmarked red lines are candidate sub-section titles: new unit boundaries for a later declared
  restart test (C22, C26, C29). No pass/fail claim is made here.
- **Tooling.** numpy, scipy and Pillow in the `debian:stable` container (the repo's Python has no image library). The
  container reads the scans read-only and writes JSON to a scratch directory. A host step builds the TSV.
- **Outputs.** reference/findings/stage_ao_red.tsv (one row per red component) and reference/findings/stage_ao_pages.tsv
  (one row per scan: detected lines, master lines, mapped). Runner tools/run_stage_ao.py, test tests/test_stage_ao.py.
  **Not doing:** dots, cuneiform and drawings (by eye, a later item). **Rollback:** `git revert`.

**AO-1 result: void** by its own check. Only 12 of 75 pages mapped, and none held an LP2 section start. Cause, seen on
scan 23: decorative vines in both margins make nearly every row "dark" over the full width. No LP2 statistic was involved.

**Declaration of AO-1b (2026-12-22, after AO-1's void and before any re-measurement).** It is the same as AO-1 except
for the line detector. Dark rows are counted only in the central band x ∈ [0.25·W, 0.75·W] (the text block on scans 23
and 40; the vines lie outside it), and a row is on iff ≥ 2 % of the band is dark. Gap and height rules are unchanged.
Same check (≥ 7 mapped LP2 section starts with red, else void), same measurement, same outputs (overwritten, with
AO-1's summary kept in the findings).

#### AP: primary sources

1. ~~`data/outguess/` has no README.~~ **Done 2026-12-22** (`data/outguess/README.md`, findings §40).
2. ~~Fetch the OutGuess output of the other scans~~ **Demoted by stage AI (findings §33).** The payloads are not a
   byte-oriented depth, and look like default-key extraction artefacts. More of them would add extraction runs, not
   messages. Fetch them only if item 2a fails.
2a. **Done 2026-12-22: H-raw confirmed, payloads reproduced byte for byte (findings §40).** **Reproduce the extraction.** Run `outguess -r` with no key on scans 17, 21 and 43 (and check whether those are
   the right images, see item 1). Byte-identical output proves H-raw and closes the payloads as key material. Any
   difference is the first real evidence of an embedded message. Needs an OutGuess build, or a JPEG coefficient reader
   plus OutGuess's iterator in Python, checked against a known stego file.
   **Declaration of 2a (2026-12-22, before any extraction has been run).** Tool: the `outguess` package of a Debian
   stable container (the maintained 0.4 line, which reads 0.2 data; version recorded), with the build outside the repo
   per the owner's 2026-11-14 answer. Command: `outguess -r <scan>.jpg <out>`, with no `-k`, so OutGuess uses its
   built-in default key. Inputs are copies of `pages/page_17/images/17.jpg`, `21.jpg` and `43.jpg`, with their
   SHA-256 recorded. **H-raw confirmed** iff all three outputs equal `data/outguess/page_17.bin`, `page_21.bin` and
   `page_43.bin` byte for byte. The payloads are then extraction artefacts of the repo's own scans and are closed as key
   material. **Not reproduced** iff any output differs. That is a result, not a claim of a message: it means another
   image, tool, key or version. A declared follow-up then compares image hashes with the community archive. As a
   measurement only, the same command runs on all 75 scans (output length and SHA-256 per scan). Outputs:
   reference/findings/stage_ap_outguess.tsv and data/outguess/README.md (provenance, item 1). Rollback: `git revert`.
3. (Partly done 2026-12-22: the 8 messages hidden in the scans are in `data/outguess/`, verified, §40.) Put Cicada's other signed messages in `reference/sources/` with their `gpg --verify` results, so that hints such as "its
   words are the map, their meaning is the road, and their numbers are the direction" stop being memory-tier.
4. ~~Read both ledgers' own lists.~~ **Done 2026-12-22:** [`reference/community/ledgers_2026-12-22.md`](reference/community/ledgers_2026-12-22.md). Chain form is c_i = c_{i−1} + s_i, s_i ∈ 1–28. AT is covered by Dukotah and dropped.

Network access is pre-approved by the owner (2026-11-13).

#### AQ: named streams on the lag-1 difference

Every named-key test so far decoded c itself. Catalog row 11 (an earlier cipher rune plus a stream) is open, and lag 1
is the only lag with an anomaly.

**Model.** c_i − c_{i−1} = p_i ± k_i, and the same for the sum. The "rule" then reads "the keyed value is never 0".

**Families**, each its own declaration, through `detect.log_lr` on the differenced text:
1. stage I's three streams, stage R's 25 sources, and the 22 streams of C27 and C28 (stages AG and AH tested those on
   c itself, not on the difference). `tools/run_stage_ag.py` takes any key-value list unchanged;
2. the same streams consumed backwards from each section's end;
3. further arithmetic functions of the index beyond C28's six, minus whatever AP item 4 shows the ledgers ran.

Do not include the multiplicative chain c_i = c_{i−1} + (p_i − x)·k_i: C3 excludes it.

**Declaration of family 1 (2026-12-22, before the runner exists; no differenced decode computed).**
- **Model.** c_i = ±c_{i−1} ± p_i ± k_i (mod 29), with k a named stream read from an unknown start. Then
  d_i = c_i − c_{i−1} (or s_i = c_i + c_{i−1}) is an additive cipher of p under k, and the anti-doublet rule reads
  "d_i ≠ 0", that is p_i + k_i ≢ 0. Streams scored: d, −d, s, −s, each decoded in modes sub and add, which covers
  all four sign combinations of p and k for each chain sign.
- **Not already excluded because:** C11 and C12 cover the ciphertext autokey and the alphabet chosen by c_{i−1} only
  without a flat stream on top. C24 uses LP2's own ciphertext as the key at lags ≥ 11. Stages I, AG and AH decoded c,
  not d or s.
- **Sources (25).** Stage I's 3 (primes, solved word sums, solved plaintext values; `run_stage_i.candidate_keys`),
  stage AG's 10 (`run_stage_ag.sources`) and stage AH's 12 (`run_stage_ah.sources`). Stage R's 25 byte sources are
  not in this family (an hour on 16 cores, and §33 makes the payloads extraction artefacts). They may be a later
  declared family.
- **Alignments.** Each of the 9 sections, with d over the section's own runes (its first rune dropped), and the
  continuous stream (d over LP2 concatenated, 12,955 values).
- **Decode.** `fastdetect.log_lr`, drift-tolerant, with a uniform prior over starts < min(1000, len(key)), shifts
  0–28. Family: 25 × 4 streams × 2 modes × 29 shifts × 10 alignments = 58,000 decodes, bound 58,000 · e^−30 ≈ 5.4 × 10⁻⁹.
- **Controls per source** (stage AG's design, seed 3301). Positives: the solved plaintext enciphered by the chain
  c_i = c_{i−1} + p_i + k_i from a random start < the prior's range. A would-be d_i = 0 is re-keyed with probability 0.81
  (rekey fresh and next, sizes 729 and 3,316, capped at len(key) − start divided by 1.1 for the short sources: solved word sums
  have 726 values). They are scored on d, sub, shift 0. Negatives: the same with a random key.
  A source is testable iff every positive is ≥ +30 and every negative is < +30.
- **Pass:** any decode ≥ +30, then audited. **Exclude:** a (source, alignment, stream, mode) whose 29 shifts all
  decode ≤ −10, for a testable source. **Inconclusive:** otherwise (expected for section 10).
- **Not doing:** family 2 (streams consumed backwards) and family 3 (further arithmetic functions). They get their own
  declarations. **Outputs:** reference/findings/stage_aq_candidates.tsv, reference/findings/stage_aq_controls.tsv.
  Runner tools/run_stage_aq.py, test tests/test_stage_aq.py. **Blast radius:** additive. **Rollback:** `git revert`.

**Declaration of family 2 (2026-12-22, before its runner exists; written while family 1 runs, so before any of its
results).**
- **Model.** The same 25 named streams, consumed backwards: the key starts at a section's last rune (or at LP2's last
  rune, continuous) and runs towards its first. That equals decoding the **reversed** cipher with the key forwards.
  Streams on the reversed runes: c, −c, d, −d, s, −s, each in modes sub and add, which covers all four sign
  combinations of p and k, both for c itself and for the chains. Stages I, AG and AH decoded c only forwards and in 3
  modes, so c reversed is new as well.
- **Decode, controls, thresholds.** Family 1's, unchanged. A uniform prior over starts < min(1000, len(key)),
  drift-tolerant. Controls per source as family 1, with the plaintext reversed before enciphering. Family: 25 × 6 × 2 × 29 ×
  10 = 87,000 decodes, bound 87,000 · e^−30 ≈ 8.1 × 10⁻⁹. **Pass** ≥ +30. **Excluded:** all 29 shifts ≤ −10, testable
  source.
- **Outputs.** reference/findings/stage_aq2_candidates.tsv, reference/findings/stage_aq2_controls.tsv. Runner
  tools/run_stage_aq2.py (it imports family 1's runner), test tests/test_stage_aq.py.

#### AR: the square as a generator

The square is the only recipe printed inside LP2, and it sits directly above section 11. Its 16 cells stop at F = 987
only because the square is full.

**Model.** k_n = (3301 − p((F_n mod M) + 1)) mod 29, for a short declared list of moduli M, signed and unsigned,
continuous, from any start. A few hundred decodes through `detect.log_lr`. **Overlap:** the key is periodic with the
Pisano period π(M). C23 excludes every in-step period from 11 to 11,781, so only moduli with π(M) > 11,781 are new in
step (π(M) ≤ 6M, so M > 1,963). A key that restarts per section is C22. Smaller moduli and per-section restarts
add only drift tolerance, so declare them as such or drop them.

**Declaration (2026-12-22, before the runner exists; drift tolerance only, as above).**
- **Model.** k_n = v(F_n mod M) mod 29 with v(x) = |3301 − p(x + 1)| (the square's own form, `square` variant) or
  3301 − p(x + 1) (`signed`), p(n) the n-th prime, and F_n the Fibonacci numbers from F_0 = 0. The key is cyclic with
  the Pisano period π(M). M ∈ {29, 60, 256, 761, 1033, 1729, 3301} (29, the base-60 grid, bytes, the onion cookie, the two
  magic sums, Cicada).
- **Not already excluded because:** every π(M) here is ≤ 3,300, so C23 excludes each key **in step**. C9 covers drift
  only for periods ≤ 25. This stage adds drift tolerance, nothing else.
- **Decode.** Stage R's `score_cyclic`: a uniform prior over all π(M) phases, drift-tolerant, 3 modes × 29 shifts × 10
  alignments. Family: 7 × 2 × 870 = 12,180 decodes, bound 12,180 · e^−30 ≈ 1.1 × 10⁻⁹. Controls: stage R's
  `controls` (positives ≥ +30, negatives < +30, sizes 729 and 3,316, rekey fresh and next).
- **Pass** ≥ +30. **Excluded:** a (key, alignment, mode) whose 29 shifts are all ≤ −10, for a key whose controls pass.
- **Outputs:** reference/findings/stage_ar_candidates.tsv, reference/findings/stage_ar_controls.tsv. Runner
  tools/run_stage_ar.py, test tests/test_stage_ar.py. **Blast radius:** additive. **Rollback:** `git revert`.

**Considered and dropped.**

| Idea | Why it is out |
|---|---|
| A null inserted between two equal cipher runes | It would add about 361 repeats at lag 2. C5 |
| A second layer with one shift per word | It predicts no doublets inside words and about 3.5 % across them. C1 |
| Runes written along a spiral or by columns, then read by rows | Line-end pairs would be at chance, 20 expected. L2 has 4 of 585 |
| A multiplicative chain where a doublet is one plaintext letter | C3, all 29 letters |
| A key built from shuffled decks, so the key never repeats a value | The cipher's doublet rate does not depend on equal key neighbours. C4's formula gives about 3.5 % |
| A running sum of plaintext or ciphertext as the key, or any key updated linearly from the previous rune | c_i − a·c_{i−1} is then a function of two plaintext runes, which C12 sees at lag 1. Now a test: C29 (stage AK, §35) excludes any alphabet chosen by two or three earlier cipher runes |
| The grid as an RSA signature by 7A35090F | Wrong size (findings §22, X3) |
| LP2 as base-29 or base-28 data, a file and not text | Parked. No test proposed, and the word and clause marks would be decoration |
| Section illustrations as method hints (roots, the loop, cuneiform) | Themes until AO turns them into values |
| AT: seeded hash chains, PRNGs and KDFs (catalog row 22) | Dukotah's ledger ran 2.52 × 10⁹ seeded-PRNG decodes, all 2³² Py2.7-MT seeds and 692k KDF configs ([ledger map](reference/community/ledgers_2026-12-22.md)). Reopen only with a new named seed source |

**Detector upgrade, not a hypothesis.** Emissions by position in the word (a single-rune word is A or I) would raise
the power of `detect.log_lr` per rune. Worth doing before AQ and AR.

## Owner items

- [ ] **Tokens in `.claude/mcp.vscode-reference.json`** (GitHub PAT, mem0, context7) are plaintext. They were never
  committed or pushed (full-history scan on 2026-09-29), so rotating them is optional. Consider VS Code `inputs`
  (`promptString`, `password: true`) instead of hardcoding them.

---

## Done

| Date | Stage | Result | Commits |
|---|---|---|---|
| 2026-12-22 | **AO-1 / AO-1b** red census | Declared first (`33efa7e`, `ed1c906`). AO-1 void (margin vines); AO-1b maps 37 / 75 pages, 4 / 4 mapped LP2 section starts red, below the declared 7: **void** for the unit question. Measurement: unmarked red initials and a red passage at scans 20, 70, 71 → findings §42. Left in AO: pages that do not map; dots, cuneiform, drawings | `33efa7e` `ed1c906` + this |
| 2026-12-22 | **AU** signed hex blocks of scans 01, 02 | Declared first (`50e67f3`); runner before the run (`a2d5a34`). Structure (D 254 / 250), depth with 00 (D 248–253), grid running key (min D 140), 3,480 LP2 decodes (best real −61.3): **nothing passes** → findings §41 | `50e67f3` `a2d5a34` + this |
| 2026-12-22 | **AP 2a** reproduce OutGuess | Declared first (`5fb92ed`). Debian outguess 1:0.4-2 in Docker, default key, the repo's 75 scans. Scans 17/21/43 reproduce the payloads **byte for byte** → H-raw confirmed, payloads closed. 65 scans read the artefact header (seed 41408, len 58,152). Recovered 8 signed messages (00–03, 10–13), all verified against Cicada's key; scan 03 hides a rune-line JPEG (by-eye reading unchecked). Item 1 README written → findings §40 | `5fb92ed` + this |
| 2026-12-22 | **AS** RC4 grid key, digest census | Declared first with `digests.py` (`4b2d01f`); runner before the run (`c7c1d0b`). 64 RC4 trials D 253–256; 471 objects, 3,297 digests vs the AN END hash and 4,710 vs grid windows: **no match** → findings §39 | `4b2d01f` `c7c1d0b` + this |
| 2026-12-22 | **AL** linear recurrences mod 29 | Declared with `recurrence.py` (`d10ee78`); runner before LP2 (`3ec19bc`). 24,388 tap vectors × 2 modes × 8 sections, exact forward algorithm, ε = 0.03, Ville checks every 8 runes. Controls 719 / 720, negatives 480 / 480 excluded. **Nothing fires** (highest +11.6); 48,775 / 48,776 excluded in all sections → **C31**, findings §38 | `d10ee78` `3ec19bc` + this |
| 2026-12-22 | **AN** word shapes | Declared first (`beb7c17`) with the reference spread (Emerson blocks 3.996–4.664 runes per word). S1–S4 on 31 Emerson blocks, plain and with 9.6 % nulls: **no statistic separates**, so M4-with-nulls is open. LP2 is ordinary on S1, S2 and S4; S3 (−0.015) is just outside the plain range, recorded only → findings §37 | `beb7c17` + this |
| 2026-12-22 | **AM** fixed-letter multiplier streams | Declared first (`beb7c17`); runner committed before LP2 was scored (`88c7d35`). Exact indicator log LR over 19 word-position classes (Emerson model, held-out positives), 841 (x, y) × 9 scopes. Controls valid (negatives ≤ +3.61; 11 / 261 cells untestable, x = ᛗ throughout). **No pass** (best +3.66). 7,093 excluded, 157 inconclusive; AM-2 untestable, LP2 at its null (z 0.30) → **C30**, findings §36 | `beb7c17` `88c7d35` + this |
| 2026-11-14 | **AK** label coincidences | Declared first (`59c5b56`), replacing the draft's flat null (biased +3.5 % by a shared c_{i−1}) with a simulated one; runner committed before LP2 was scored (`729d34f`). 307 labels: 66 two-rune contexts (lags ≤ 12), the three-rune context, 6 units × own period-L key (L = 1–40). Controls valid (negative max z 3.60; positive z 9.2–471). **Nothing fires** (max z 3.29). 285 excluded, line × 18 not excluded, 21 untestable or empty → **C29**, findings §35 | `59c5b56` `729d34f` + this |
| 2026-11-14 | **AJ** anatomy of the 86 survivors | Declared first (`45bc943`); runner committed before LP2 was scored (`8e31dc6`). 17 statistics against 10⁶ uniform draws of 86 pairs, family α = 10⁻³. Controls valid; T4 (word class, not blind) untestable by its planted control. **Nothing fires** (min p = 0.011). M3 excluded (power 100 / 100 at φ ≥ 0.5), survivors ignore layout, no neighbour or triple signature → **L6**, findings §34 | `45bc943` `8e31dc6` + this |
| 2026-11-13 | **AI** OutGuess payload depth | Backlog renumbered AI–AT, C21–C28 overlaps marked (`2680879`). Declared first (`9d79642`), replacing the draft's uniformity test, which an extraction artefact also fails. Runner committed before the payloads were scored (`2cfaa6d`). 248 controls valid. **RELATED**: bits agree 51.5 % (z ≥ 20) but flat by bit phase (S1 p ≥ 0.37). No byte-oriented depth, so nothing to crib; AP item 2 demoted, 2a added → findings §33 | `9d79642` `2cfaa6d` + this |
| 2026-10-12 | **AH** totient and arithmetic-function keys | Declared first (`17cba27`); runner committed before LP2 was scored (`ce81da6`). 12 keys (φ(n), σ(n), Σφ, prime gaps, φ(φ(n)), n·φ(n); raw and chain), stage AG's family, 10,440 decodes. Controls pass for all 12. **No pass** (best real −47.9). **C28:** all 324 testable cells excluded. Prediction met → findings §32 | `17cba27` `ce81da6` + this |
| 2026-10-12 | **AG** base-29 constants as the key | Declared first (`7c83e52`); digit generators and runner committed before the full run (`5e8c507`; its `--quick` had scored 120 declared decodes, disclosed). 10 sources × 3 modes × 29 shifts × 10 alignments, starts < 1000. Controls pass for all 10. **No pass** (best real −56.0). **C27:** all 270 testable cells excluded; only segment 10 (9 runes) untestable. Prediction met → findings §31 | `7c83e52` `5e8c507` + this |
| 2026-10-12 | **AF** shifted restarts | Declared first (`e2e305f`); runner committed before LP2 was scored (`adea288`). Within-unit difference agreement across units, gaps 2–300, 5 unit types; 200 nulls, 100 controls per source (additive and Beaufort, random per-unit shifts). Valid. **No pass; all 5 excluded (C26)**, prediction met → findings §30 | `e2e305f` `adea288` + this |
| 2026-10-12 | **AE** periodic keys under any alphabets | Declared first (`434060d`); runner committed before LP2 was scored (`fb202c8`, the full suite was run after that commit rather than before it: green, 244). Exact lag agreements over the continuous stream, binomial PASS and exclusion rules. Valid; controls 100 / 100 caught, 0 excluded (lowest rate 0.0520 vs p_H 0.050, disclosed). **No pass. C25:** periods 11–4,907 all excluded, 10,030 / 12,935 lags overall. Declared "exclusions for L ≲ 9,600" met in part: complete only to 4,907, because by-chance high lags leave gaps → findings §29 | `434060d` `fb202c8` + this |
| 2026-10-12 | **AD** ciphertext as its own key | Declared first (`03dad0b`); runner committed before LP2 was scored (`1b0007a`). Plaintext-law score (detect's emission, 0.312 nats per pair), 4 relations × 29 shifts, F per forward diagonal (autokey at lag L), S best segment forward and reverse. Controls: P_max 12,900, M_min 200. Valid. **No pass** (F 5.30, S 23.16 vs null 23.26). **C24:** all 1,490,948 hypotheses at L ≤ 12,863 excluded. Prediction met. Erratum on the declared family sizes of AC and AD (lag count), no bound changes → findings §28 | `03dad0b` `1b0007a` + this |
| 2026-10-12 | **AC** key reuse at any lag | Declared first (`b2f22d9`); "sumrev" (Beaufort reflection of the sum law) added before LP2 was scored and committed with the runner (`a11ec86`). Labelled per-pair score, 3 relations × 29 shifts; F per forward diagonal (periodic key, L = 11–12,945), S best segment per forward and reverse diagonal (reused stretch). Controls: P_max 12,500 (all periodic draws F > −10), M_min 3,000 (300 / 300 found; 2,500 missed 2). Valid (4 null scans, F ≤ 10.15, S ≤ 20.39). **No pass** (F 7.05, S 19.86). **C23:** plain periods 11–11,781 excluded, 1033 / 1729 / 3301 under all 87 relations; 1,081,691 / 1,086,630 hypotheses excluded. Prediction met ("M_min ≈ 2,000–2,500" was one step optimistic) → findings §27 | `b2f22d9` `a11ec86` + this |
| 2026-10-12 | **AB** key restarting at written units | Declared first (`78f7c37`); `Corpus.rune_units` and the runner committed before LP2 was scored (`a2512ca`). Label-free K_u = pairs of units agreeing at the same in-unit position, for 9 sections, 15 paragraphs, 168 clauses, 594 lines and 55 pages. 1,000 flat nulls; 200 Emerson and 200 shuffled solved-LP controls per unit, each with a fresh alphabet per in-unit position shared by all units. Valid (a 50-draw `--quick` line offset of 2.1 s.e. was checked on 400 null-only draws, 0.7 s.e.; runner unchanged). **No pass; all 5 excluded (C22)**, prediction met. Line z = 2.98, below the null maximum: recorded, not interpreted → findings §26 | `78f7c37` `a2512ca` + this |
| 2026-10-12 | **AA** keyless sliding-context ciphers | Declared first (`5364609`); runner committed unchanged before LP2 was scored (`eacdc01`). Any c_i = F(plaintext window of width w), no key, keeps the plaintext's (n + w)-window repeats as cipher n-gram repeats. K_n = separated pairs of equal sliding n-grams, n = 3–7, sec and cont: 10 cells. 1,000 flat nulls; 200 Emerson and 200 shuffled solved-LP controls per (mode, w = 0–12), each with a fresh random permutation per context. Valid (null means within 3 s.e. of analytic for n ≤ 5). **No pass; LP2 at the null in all 10 cells (\|z\| ≤ 1.26). C21:** w ≤ 2 (sec) and w ≤ 1 (cont) excluded, 21 widths untestable. Declared expectation "excluded up to w ≈ 4–7" failed: Emerson's right tail holds the log-scale bound down, although every draw clears the null up to w = 7 (observation only). Verdicts TSV added to the outputs while writing the runner (tabulation only) → findings §25 | `5364609` `eacdc01` + this |
| 2026-10-01 | **Z** word and block codebooks | Declared first (`be4a200`, red on the docs test for backticked future paths, fixed in `3015705`). K = pairs of equal units, kept exactly by any word- or block-deterministic table. 72 cells: Zw within sections and across LP2; Zb n = 2–8 at every offset, per section and continuous. 1,000 flat nulls in LP2's word lengths, plus 200 Emerson and 200 shuffled solved-LP controls per cell, with the 0.81 re-draw rule. Amended before LP2 was scored (`5298559`): μ − 5σ became 5σ on ln(K + 1), because `--quick` showed right skew. Valid (null means within 3 s.e. of the exact Markov E[K]). **No pass; LP2 at the null in every cell (\|z\| ≤ 1.38). C20:** 26 excluded (Zw ×2, n = 2–4 all offsets, n = 5 continuous ×5 and sec a = 2), 46 untestable (n ≥ 6, four n = 5 sec offsets). Prediction met → findings §24 | `be4a200` `3015705` `5298559` + this |
| 2026-10-01 | **Y** grid under long byte keys | Declared first (`edd9c53`). The 6 long byte sources on disk (3 `.bin` payloads, hint, `page_00` hex, 256-byte second-onion hex) as running keys on the grid, every cyclic phase, in step, readings R / R-rev / C / C-rev, operations ⊕, g − k, g + k, k − g: 2,865,136 trials. Statistic D = distinct bytes, with an exact null (Stirling numbers); PASS at D ≤ 120 (3.79e-17 per trial). Valid: 24 / 24 plants found at their cell (D 16–64), 0 / 18 negatives, mean D 162.002. **No pass; all 96 cells excluded**, min D 139. Erratum: the declared null minimum "131–136" is about 136–141. k − g duplicates g − k in D (bijection), disclosed → findings §23 | `edd9c53` + this |
| 2026-10-01 | **X** grid structure, key-free | Declared first (`225ff30`). Readings R (printed) and C (column-major, 32 × 8). X1: uniform on all 7 statistics (161 distinct, p 0.92). X2: within-class coincidences C_p, which no per-column σ can change, for p = 1…128 against 100,000 uniform draws and plaintext windows (EN Emerson 9,024, RUNES 2,646, HEX and B64 10,000). No structure (min p 0.0031 vs 10⁻⁵). **Excluded:** every p ≤ 102 (R) / 112–122 (C) for EN, RUNES and HEX; ≤ 22 / 28 for B64. X3: small factors in all 4 integer readings, so not an RSA modulus or prime (R readings factored before the declaration, disclosed). X4: no zlib/gzip/bz2/lzma end-of-stream (raw deflate chance 0.55 %), no signature. Post-run: sympy swapped for a stdlib sieve and Miller–Rabin (X3 rows identical) → findings §22 | `225ff30` + this |
| 2026-10-01 | **W** byte keys as random tabulae, in step | Declared first (`106c634`; that commit was red on `tests/test_docs.py` because it backticked future paths, fixed in `8af4b7e`). Stage S's 5 raw-byte classings (hint, reversed hint, page_17/21/43.bin) × 10 alignments, `alphabets.log_mean_lr`. Per cell, at the exact length: 5 positives and 5 flat negatives (additive, uniform key, keep 0.19), plus an LP2 shuffled-key null per key. Valid: worst negative +0.64. No pass (best +0.84). **Excluded:** continuous and section 15 for all 5, and section 11 for page_21 and page_43 (12 cells). 38 untestable. LP2 rows equal stage S's, as declared. In step only → findings §21 | `106c634` `8af4b7e` `c88b443` + this |
| 2026-10-01 | **C/K rendering** (user report) | Page READMEs rendered solved words with one spelling per rune: CNOW, LICE, BOOC, THINC, ASCED (also UOICE, INSTRUCTIAN, THNGS). Display only: ciphers, detectors, running-key models and keyword spellings all use rune index 5 (C = K = Q), so no result changes. `verify.render_words` takes each word from the translation after `word_matches` confirms the runes spell it, and raises otherwise; segment 2's 13 square cells (no English) stay canonical on a labelled line. Tests: rendered = English word for word, all 19 K kept. 17 page files regenerated. Rejected: a context guess for K; changing `LATIN` | `a003cfd` |
| 2026-10-01 | **V** named keyword Quagmire | Declared first (`8880e3b`); runner and an outputs-only amendment committed before the LP2 run (`7d44b09`). 34 LP keywords → 68 alphabets (K, K⁻¹, id) → 314,432 triples × 6 key families, C13's labelled LLR best over 87, exclude ≤ −10 (false exclusion ≤ e^−10 at any family size). `quagmire.keyed_alphabet` / `log_models` / `best_llr` (brute-force equal; identity reproduces C13). Gates: G1 0 / 300, G2 testable 100 % except hex 99.5 %, letters 13.3 %. **C19:** English ×3 and digits all excluded, hex 314,001, letters A–Z 103,864; best +6.51, no lead. Declared "every testable member excluded" failed (135 hex, 10,197 letters); LP2 sits inside the flat-cipher range → findings §20 | `8880e3b` `7d44b09` + this |
| 2026-10-01 | **U** Quagmire relabelling | Declared first (`4051fe2`). Gates amended before LP2 was scored (`f2ecd72`): the declared G2/G3 had power and calibration swapped, caught by `--quick`; control draws raised to 100,000. `lpcore/quagmire.py` (encoder, C17 interval, exact λ per alphabet draw, vectorised noncentral CDF tested equal to `flatness`). U1 audit: the cipher is the additive one renamed (tested rune for rune). **C17:** iid key doublet rate in [2/29 − Σb², Σb²] under any labels; the deficit needs Σb² > 0.05925. **C18:** G1 within 0.23 %, G3 0 / 20 in all 24 rows; 20 rows excluded (worst P 1.7e-11, no draw reaches λ_max), letters A–Z untestable (power ≤ 2 / 20). C13's letters exclusion now straight alphabets only. Declared Σb² 0.06233 was a rounding slip (0.06232) → findings §19 | `4051fe2` `f2ecd72` + this |
| 2026-10-01 | **T** flatness of random tabulae | Declared first (`f0c8e39`; that commit was red on `tests/test_docs.py`, since it cited files not yet written). `lpcore/flatness.py`: exact even-df χ² CDFs, the random-σ scale model, boundaries. Gates passed: A within −7.1…−1.5 %, B 0 / 200 at 1e-4 and 7 % at 0.05. **C16:** V_eff ≤ 168 pooled / 174 per section by the declared rule; 153 / 133 after a post-run anti-doublet correction (×0.939, from the additive control), which the findings quote. 15 / 20 stage S classings excluded; raw bytes open. The declared "power" rows were really calibration (0 false exclusions), relabelled. → findings §18 | `f0c8e39` + this |
| 2026-10-01 | **Contributors** policy | Owner request: wulfic is the main contributor; a merged PR makes its author a contributor. `CONTRIBUTORS.md` (PR #1 author listed, upstream credited separately), `tools/add_contributor.py` (dry-run unless `--write`; rejects invalid logins, skips maintainer and bots, one row per login), `.github/workflows/contributors.yml` (`pull_request_target` merged into main, PR code never checked out), `tests/test_contributors.py` | this |
| 2026-10-01 | **S** per-position alphabets, label-free | Declared first (`8c93b22`). DM detector `lpcore/alphabets.py` (exact mean-1 null, FFT = direct counts, in-step power, no power at 1 % desync). C9 shown to flag σ-periodic keys (P 500, 1000). The 20 classings × 10 alignments run is **VOID twice** by the declared rule. Run 1: the tiled 2,901-rune control text shared the plaintext keys' period (negatives +904…+1,104). Run 2, word-shuffled text: Liber AL negative +53.5, because random-σ control ciphers are not flat (χ² 1,141 / 355.6 vs LP2 26.4). Real nulls ≤ −489.5; LP2 decodes ≤ +0.84, identical across runs. Nothing excluded. Stopped after two failed fixes (attempt budget) → findings §17 | `8c93b22` `2c62782` `3f5b830` + this |
| 2026-10-01 | **PR #1** full grid | External PR (certified-retart) reviewed and merged: scan 68's 72 cells restored (256-byte grid), five cells per iddqd `f804b85` (checked against the upstream diff and scans 66–68; one I/l call is convention). Suite green on the PR branch; stage M/N TSVs regenerate byte-identical. Merged into local main with stage R/S | `4f326e5` `66c67a3` |
| 2026-10-01 | **R** Cicada numbers, OutGuess payloads | Declared first (`2c209dc`). 25 sources × 2 mappings (mod, rejection) × 3 modes × 29 shifts × 10 alignments = 43,500 drift-tolerant decodes, every start phase under a uniform prior (`detect.log_lr(starts=)`). None passes: best on a real section −50.8 vs +30; controls 200/200 ≥ +169.1. First run killed at the 2 h background limit, so `lpcore/fastdetect.py` (numpy, tested equal) was added and the unchanged family re-run. → findings §16 | `2c209dc` + this |
| 2026-10-01 | **Q** consolidation | Declared first (`028ef53`). Register of every C/L number with its test (findings §0). C3 now a test: all 29 letters excluded (23 + AE/EO/OE by count, NG/IA/EA by position). C15: no homophonic substitution, least χ² 4,802 ≥ 200 (enumeration also allows unused runes, which can only lower the bound). §3.2 numbers pinned; `tests/test_docs.py` checks cited tests, paths, names, links. Errata: C3 "75" → 25.2, C7 "2.6 %" → 2.39 %. → findings §15 | `028ef53` + this |
| 2026-10-01 | **P** agent skills | Now tracked: `CLAUDE.md` and the 10 enabled skills under `.claude/skills/` (tokens and local settings stay ignored). New skills `lp-expert` (+ `lore.md`), `lp-attack` (+ `attack-catalog.md`), `lp-claim-audit`; repo overrides in 7 generic skills; `CLAUDE.md` index. All 23 cited `lpcore` names resolve; suite green. No research result changed | — (no tracked files besides this row) |
| 2026-10-01 | **O** skip-next rule | Declared first (directional statistic new; L1 χ² already seen). C14: LLR −21.3 ≤ −10, skip-next excluded; robust to held-out Δp models (−20/−32). → findings §14 | `0d4d86b` + this |
| 2026-10-01 | **N** historical grid prefix | Declared first (PGP rule amended before the run). The original 184-byte prefix gave 72 byte decryptions + 384 rune readings: none passed (best 44 % printable; best log LR −4.8). Superseded by the full-grid rerun. → findings §13, `tools/run_stage_n.py`, `tests/test_grid.py` | `14afdff` + this |
| 2026-10-01 | **M** historical base-60 prefix | Declared first. Scans 66–67 supplied 184 bytes and omitted scan 68. Its 3,132 key tests gave no pass (best −5.5 on a real alignment; power check +45…+122). Superseded by the full-grid rerun. → findings §12, `tools/run_stage_m.py` | `4d66364` + this |
| 2026-10-01 | **L** key alphabets | Rules and predictions declared first. C13: no decimal-digit (−214), hex (−19.5), letter (−14.3) or English-Latin (−122) key, best of 87 mode/offsets; controls +24…+251. Bytes, 00–99, base 60 untestable this way. → findings §11 | `0c59200` + this |
| 2026-10-01 | **K** ciphertext-selected alphabets | Rule declared first. C12: off-diagonal lag-L transition χ² flat for L = 1–1000 (best p 3.9e-3 vs 1e-5); calibration conservative; controls χ² 7.6k–14k. Subsumes C11. → findings §10 | `55c78b1` + this |
| 2026-10-01 | **J** key statistics | Rules declared first. C10: no English running key from any text, in 3 mappings × 3 modes × 29 offsets (LLR −255…−333; still excluded at λ = 0.25). C11: no ciphertext autokey at lags 2–1000 (best p 5.6e-4 vs 5e-6). Title cribs closed as untestable. → findings §9, `tests/test_keyspace.py` | `b1fa1bb` + this |
| 2026-10-01 | **I** key-source riddles | Plan, thresholds and candidate list declared first. Drift-tolerant detector (`detect.py`, forward algorithm, bound e^−30). Controls pass except AN END (85 runes, 29.6 < 30: too short, recorded). C9: no periodic key (lags 11–1000). 2,610 decodes of primes / word sums / plaintext values all fail (best −65 nats on a real section). Segment 10 title not decoded by the square. → findings §8. `tools/run_stage_i.py`, `tests/test_detect.py` | `8641c50` `3720710` |
| 2026-10-01 | **H** characterise the doublet leak | Predictions L1–L5 declared here, then run. Survivors are random at a constant ≈ 19 % (no nudge, no per-line check, no period, no clustering; C6 now a test). Key-switch refuted. New exact constraint C8 → findings §7. `tools/lpcore/leak.py`, `tests/test_leak.py` | `d66cbb2` |
| 2026-10-01 | **G** organise for clarity | `.gitattributes` (LF). `reference/` split into findings/sources/community/archive; `data/` split into canonical/corpora/outguess/archive, each with a README. Duplicate `key_search_corpus.txt` removed. Tracker rewritten as resume-here; old one archived verbatim. README rewritten | `d008cb2` `fe7588b` `8b143c1` + this |
| 2026-10-01 | **F** remove other-project material | `.agent/` (mcMMO memory), Ko-fi `FUNDING.yml`, mcMMO workflows deleted (identical copies in `../mcMMO-Singleplayer`). AGENTS.md rewritten for LP | `f5ca9a1` |
| 2026-09-29 | **E** archive legacy | 107 scripts → `tools/legacy/`; outputs → `data/archive/hillclimbers/20260529/` (`MOVES.txt` lists all 301 moves for reversal) | `50889e8` |
| 2026-09-29 | **D** logic-only analysis | Constraints C1–C7, scan-32 square decoded, 2026 web check → `reference/findings/`, `reference/community/community_research.md` | `f038274` `a85c106` |
| 2026-09-29 | **C** tracker correction | Invalid claims identified (now MASTER_TRACKER §4.3) | `a85c106` |
| 2026-09-29 | **B** canonical corpus | rtkd/iddqd master vendored; `tools/lpcore` + tests; 150 page files rebuilt from it | `f038274` |
| 2026-09-29 | **A** push safety | Tokens and foreign material git-ignored. History scanned: no secret ever committed | `f5ca9a1` |

Rollback for any stage: `git revert <commit>`. Untracked archive moves are reversed with `MOVES.txt`.
