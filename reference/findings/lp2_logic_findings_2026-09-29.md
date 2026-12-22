# LP2 — logic-only findings, 2026-09-29

No hill-climbing, no optimisers. Current numbers are reproduced by the cited tests or named runners
from canonical data (`data/canonical/`). Run the full suite with `python -m unittest discover -s tests -t . -v`.
Explicitly labelled historical-prefix results in §§12–13 describe the earlier commits, rather than the
current full-grid input.

## 0. Constraint register

One row per constraint, with the test that pins it. **This is the index. The sections below hold the evidence.**
`tests/test_docs.py` fails if a C-number in the tracker has no row here, or if a test named here does not exist.

| # | Constraint on the LP2 cipher | Observed vs declared line | Test | § |
|---|---|---|---|---|
| C1 | The anti-doublet rule ignores word boundaries | within-word 0.63 %, across 0.80 %, vs 3.45 % | `test_suppression_ignores_word_boundaries` | 2 |
| C2 | No plaintext-F passthrough; unigrams flat | ᚠ 458 vs 447 (passthrough adds ≈ 190); χ² 26.4 on 28 df | `test_no_plaintext_f_passthrough`, `test_unigrams_are_flat` | 2 |
| C3 | The survivors mark no plaintext letter | 26 letters by count (p < 10⁻⁶); NG, IA, EA by position, LLR −106 / −149 / −68 ≤ −10 | `test_every_letter_is_excluded` | 2, 15 |
| C4 | No additive cipher with a plaintext-independent key makes the deficit (named key models, straight alphabets; any alphabets for iid keys: C17) | predicted 3.20–3.60 % vs 0.66 % | `test_additive_ciphers_cannot_produce_the_deficit` | 2 |
| C5 | Only lag 1 is affected | lags 2–10: 3.38–3.69 % | `test_only_lag_one_is_depleted` | 2 |
| C6 | One system, no seam between sections | χ² 5.33 on 8 df, p = 0.72; early vs late p = 0.099 | `test_l4_survivors_are_homogeneous_and_unclustered`, `test_early_and_late_sections_do_not_differ` | 2, 7 |
| C7 | No one-shift-per-word scheme | predicted 2.39 % within words vs 0.63 % (z = −11.6) | `test_per_word_shift_is_excluded` | 2 |
| C8 | A re-key leaks exactly where the replacement equals the original | algebraic identity (p + k′ = c₋₁ ⇔ k′ = k) | `test_key_switch_mechanics` (the k′ = k + 1 case) | 7 |
| C9 | No periodic key, additive or per-position alphabets σ_{k_i} (in step) | lags 11–1000: best p = 3.4 × 10⁻⁴ vs 1.0 × 10⁻⁵ | `test_no_period_in_the_unsolved_text`, `test_sigma_periodic_keys_are_flagged_at_their_period` | 8, 17 |
| C10 | The key is not English text (letters, prime values, φ) | LLR −255 … −333 ≤ −10 | `test_no_english_running_key` | 9 |
| C11 | No ciphertext autokey, lags 2–1000 | best p = 5.6 × 10⁻⁴ vs 5.0 × 10⁻⁶ | `test_no_ciphertext_autokey` | 9 |
| C12 | No alphabet chosen by c_{i−L}, L ≤ 1000 | best p = 3.9 × 10⁻³ vs 10⁻⁵ | `test_no_ciphertext_selected_alphabet` | 10 |
| C13 | The key is not single digits, hex digits or letters (letters: straight alphabets only, §19) | LLR −214 / −19.5 / −14.3 / −122 ≤ −10 | `test_small_key_alphabets_are_excluded` | 11 |
| C14 | The re-keying is not "skip to the next key value" | LLR −21.3 ≤ −10 | `test_skip_next_is_excluded` | 14 |
| C15 | No homophonic substitution (without a stream on top) | least possible χ² 4,802 ≥ 200, vs 26.4 observed | `test_homophonic_substitution_is_excluded` | 15 |
| C16 | No tabula of independent random alphabets σ_{k_i} keyed by ≤ 153 effective classes, under any alignment or desync | P ≤ 10⁻⁴ for V_eff ≤ 168 (one tabula) / 174 (one per section); 153 / 133 with the dodging correction; ≤ 29 classes: P ≈ 10⁻¹² | `test_pooled_boundary`, `test_per_section_boundary` | 18 |
| C17 | An iid key independent of the plaintext keeps the doublet rate in [2/29 − Σb², Σb²] under any alphabets π₁, π₂, π₃: no key with Σb² ≤ 0.05925 (V_eff ≥ 16.9) makes the deficit | 86 / 12,947 needs Σb² ≥ 0.06232; P(X ≤ 86) ≤ 10⁻⁴ below 0.05925 | `test_interval_holds_under_any_labels`, `test_lp2_needs_a_key_at_least_as_uneven_as_english` | 19 |
| C18 | Under random Quagmire alphabets the key is still not English (runes, prime values, Latin letters), decimal digits or hex | worst P 1.7 × 10⁻¹¹ ≤ 10⁻⁴ over 20 rows; uniform A–Z untestable (power ≤ 2 / 20) | `test_recorded_verdicts`, `test_pooled_rows_recompute` | 19 |
| C19 | Under Quagmire with named keyword alphabets (34 LP keywords, K and K⁻¹, all 314,432 triples, any mode and offset) the key is not English (runes, prime values, Latin letters) or decimal digits; hex is out for 314,001 members; uniform A–Z for 103,864 | best member ≤ −27.9 (English, digits) vs exclude ≤ −10; no lead ≥ +10 in any family | `test_lp2_exclusions_recompute`, `test_recorded_survivors` | 20 |
| C20 | No word-deterministic cipher (cipher word = T(plaintext word): a key restarting at every word, a word codebook) and no fixed substitution of aligned n-rune blocks (Hill, polygraphic codebook) for n = 2–4 at any offset, or n = 5 in the continuous stream | repeated pairs at the flat-null level (\|z\| ≤ 1.38); words within sections 25 vs null 20.0 and English ≥ 3,433 (log-scale 5σ bound); 26 of 72 cells excluded, 46 untestable | `test_recorded_headline`, `test_lp2_counts_and_analytic_means_recompute` | 24 |
| C21 | No keyless sliding-context cipher c_i = F(p_{i−a}, …, p_{i+b}), any fixed F, with w = a + b ≤ 2 (context restarting at each section) or w ≤ 1 (continuous stream): no plaintext-selected alphabet from a 1-rune context, no plaintext autokey with arbitrary tables at lag 1 | sliding n-gram repeats at the flat-null level (\|z\| ≤ 1.26); e.g. K_4 cont 129 vs null 126.3, controls ≥ 4,013 at w = 1; 5 of 26 (mode, w) cells excluded, 21 untestable | `test_recorded_headline`, `test_every_exclusion_follows_the_declared_rule` | 25 |
| C22 | The key (or alphabet sequence σ_t) does not restart at every section, paragraph, clause, written line or page, under any alphabets, key in step | same-position agreements at the flat null (\|z\| ≤ 2.98, all below the null max); a restart adds ≥ 600 (sections) to ≥ 78,000 (lines) at the 5σ bound; 5 of 5 unit types excluded | `test_recorded_headline`, `test_lp2_agreements_and_analytic_means_recompute` | 26 |
| C23 | No periodic key with period 11–11,781 in the continuous stream (plain, progressive k + a or reflected a − k per period; straight alphabets, any of c = p ± k or Beaufort), including 1033, 1729 and 3301; no reused key stretch of ≥ 3,000 runes forwards or backwards (power ≥ 0.97) | F ≤ −10 for 1,081,691 of 1,086,630 hypotheses with L ≤ 12,500; best F 7.05 and S 19.86 vs flat-null maxima 10.15 / 20.39 (pass line 30) | `test_recorded_headline`, `test_named_periods_recompute` | 27 |
| C24 | LP2's own ciphertext is not the key at any lag 11–12,863, forwards or backwards (c = p ± f(c_i) or Beaufort, f a shift or reflection; straight alphabets), and no reused ciphertext stretch of ≥ 200 runes keys another | all 1,490,948 hypotheses at L ≤ 12,863 have F ≤ −10 (1,495,197 of 1,495,240 up to 12,900); best F 5.30 and S 23.16 vs flat-null maxima 7.18 / 23.26 (pass line 30) | `test_recorded_headline`, `test_named_lags_recompute` | 28 |
| C25 | No periodic key of period 11–4,907 selecting any alphabets (Quagmire, random tabula, any table), key in step, continuous stream; 10,030 of the 12,935 lags 11–12,945 excluded, including 1033, 1729 and 3301 | lag agreement rates at the flat level (best upper p 3.1 × 10⁻⁵ vs 7.7 × 10⁻⁷); lower tail at p_H = 0.050 ≤ e^−10 | `test_recorded_headline`, `test_lp2_agreements_and_verdicts_recompute` | 29 |
| C26 | No additive or Beaufort key restarting at every section, paragraph, clause, line or page with a constant shift per unit (c = p + k[t] + a_unit) | within-unit difference agreements at the flat null (\|z\| ≤ 1.41); a shifted restart adds ≥ 7,000 (sections) to ≥ 28,000 (lines) at the 5σ bound; 5 of 5 excluded | `test_recorded_headline`, `test_lp2_statistics_and_analytic_means_recompute` | 30 |
| C27 | The key is not the base-29 expansion of π, e, φ, √2, √3, ln 2 or √3301, nor the base-29 concatenation of the primes, the integers or φ(p), from any start < 1000, any mode and shift, per section or continuous, drift-tolerant | best real decode −56.0 (π) vs pass +30; all 270 testable cells ≤ −10; controls ≥ +194.9 | `test_recorded_headline`, `test_best_real_decode_recomputes` | 31 |
| C28 | The key is not φ(n), σ(n), Σφ(k), the prime gaps, φ(φ(n)) or n·φ(n) mod 29, raw or chained, from any start < 1000, any mode and shift, per section or continuous, drift-tolerant | best real decode −47.9 vs pass +30; all 324 testable cells ≤ −10; controls ≥ +189.7 | `test_recorded_headline`, `test_best_real_decode_recomputes` | 32 |
| C29 | No alphabet chosen by two earlier cipher runes (c_{i−a}, c_{i−b}), 1 ≤ a < b ≤ 12, or by the three runes (c_{i−1}, c_{i−2}, c_{i−3}), under any alphabets (so no c = p + f(c_{i−a}, c_{i−b}) for any table f); no key of each unit's own with period L = 1–40 (any alphabets) for sections, paragraphs, clauses, pages and the stretches between survivors, nor for lines with L = 1–17 or 19 | 0 of 307 labels fire (max z 3.29 vs 5); 285 excluded at K ≤ positive mean − 5 sd; positive controls z ≥ 9.2 | `test_recorded_verdicts`, `test_headline_k_recomputes_from_the_corpus` | 35 |
| C30 | No plaintext letter passes through to one cipher rune: c = a_i·(p − x) + y with any multiplier stream a_i ∈ 1–28 and fixed (x, y), for 28 of 29 letters x (not ᛗ) and every y, in the continuous stream; per section 99 % of testable pairs (multiplicative and affine Vigenère with a fixed part) | best Λ +3.66 vs +30; 7,093 of 7,569 excluded at ≤ −10, continuous best −110.5; negatives ≤ +3.61 | `test_recorded_verdicts`, `test_continuous_lambdas_recompute_from_the_corpus` | 36 |
| C31 | The key of no section is a linear recurrence mod 29 of order ≤ 3 (k_i = Σ a_j·k_{i−j}, a_m ≠ 0: LFSRs, Fibonacci/Lucas, tribonacci, progressive, affine generators), additive or Beaufort, from any register, with ≤ ~4 % free values (re-keys, glitches, slips) | 0 of 390,208 runs fire (highest +11.6 vs +30); 48,775 of 48,776 (taps, mode) excluded in all 8 sections; controls 719 / 720 fire, 480 / 480 negatives excluded | `test_recorded_verdicts`, `test_rows_recompute_from_the_corpus` | 38 |
| C32 | The scan-32 square's recipe as a stream, ±(3301 − p((F_n mod M) + 1)) mod 29 for M ∈ {29, 60, 256, 761, 1033, 1729, 3301}, is not the key from any phase, any mode and shift, per section or continuous, drift-tolerant (in step: C23) | best real decode −53.7 vs pass +30; 378 of 378 testable cells ≤ −10 | `test_family_is_complete_and_fails` | 43 |
| C33 | No chain cipher c_i = ±c_{i−1} ± p_i ± k_i keyed by a stage I, AG or AH stream (the primes, the solved text's values, base-29 constants, concatenated primes, integers or φ(p), totient-type functions): the difference or sum is not that stream's additive cipher, from any start < 1000, any shift, per section or continuous, drift-tolerant | best testable real decode −52.45 vs pass +30; 1,728 of 2,000 cells ≤ −10 (the rest: word sums untestable, section 10) | `test_family_1` | 44 |
| C34 | The stage I, AG and AH streams consumed backwards from a section's (or LP2's) end are not the key, on c in all four signs (p = ±c ± k) or as a chain on the difference or sum, from any start < 1000, any shift, drift-tolerant | best testable real decode −46.2 vs pass +30; 2,592 of 3,000 cells ≤ −10 (the rest: word sums untestable, section 10) | `test_family_2` | 45 |

**The leak** (how the 86 survivors are spread, §7):

| # | Finding | Observed vs line | Test |
|---|---|---|---|
| L1 | Suppressed doublets spread evenly over Δc = 1–28 (no nudge) | max \|z\| 2.58 < 3.5 | `test_l1_suppressed_doublets_spread_evenly` |
| L2 | The rule spans line and page breaks | line-break 4 / 585 vs within-line 0.66 %, p = 0.54 | `test_l2_rule_spans_line_and_page_breaks` |
| L3 | Survivors fall on no period, m = 2–32 | best p = 0.036 vs 1.6 × 10⁻⁴ | `test_l3_no_period_in_survivor_positions` |
| L4 | Survivors are homogeneous and unclustered | dispersion 1.02 | `test_l4_survivors_are_homogeneous_and_unclustered` |
| L5 | The community key-switch leaves too few doublets | λ = 27 / 45 vs 86; P ≤ 3 × 10⁻⁸ | `test_l5_key_switch_cannot_leave_86_doublets` |
| L6 | The survivors are a uniform sample of the pairs: no rune identity (no rule blind to 5–6 runes, M3), no word, line, page or clause position, no neighbour or triple signature (§34) | 16 testable statistics silent, min p = 0.011 vs 5.9 × 10⁻⁵; top-6 identity sum 32 (null median); M3 control 100 / 100 at φ ≥ 0.5 | `test_nothing_fires`, `test_counts_recompute_from_the_corpus` |

**Named key families scored and failed** (each a declared, recorded family):

| Family | Decodes | Best vs pass | Test |
|---|---|---|---|
| Primes, word sums, plaintext values (stage I) | 2,610 | −65 vs +30 nats | `test_recorded_family_is_complete_and_fails` |
| The square's numbers on the segment 10 title | 30 | 0 English | `test_segment_10_title_is_not_decoded_by_the_square` |
| The complete base-60 grid as a key in the tested alignments (stage M) | 3,132 | −13.75 excluding the short title vs +30 | `test_recorded_family_fails` |
| The complete grid under the named byte/rune readings (stage N) | 456 | 42.6 % printable vs 90 %; +4.63 vs +30 | `test_recorded_verdict` |
| Cicada's numbers and OutGuess payloads, any phase (stage R) | 43,500 | −50.8 vs +30 | `test_recorded_family_is_complete_and_fails` |
| The three OutGuess payloads as a depth, by bit phase (stage AI, §33) | 3 pairs | S1 p ≥ 0.37 vs 10⁻⁵: no byte-structured depth; related bit-wise (S2 z ≥ 20), verdict RELATED | `test_recorded_verdict` |
| Long named keys as per-position alphabets, label-free (stage S) | 200 | **void**: excludes nothing (§17) | `test_run_2_is_void` |
| The same 20 classings as random tabulae, by flatness (stage T) | 20 | 15 excluded (≤ 29 classes, P ≤ 2.4 × 10⁻¹²); 5 raw-byte keys not (P ≈ 10⁻³) | `test_named_classings` |
| Key families under random Quagmire alphabets (stage U) | 24 | 20 excluded (P ≤ 1.7 × 10⁻¹¹); 4 letters A–Z rows untestable | `test_recorded_verdicts` |
| Six key families under named keyword Quagmire alphabets (stage V) | 1,886,592 | 1,675,593 excluded; 10,332 testable survivors, best +6.51 vs lead +10 | `test_lp2_exclusions_recompute` |
| The five long byte keys as random tabulae, in step, flat negatives (stage W) | 50 | 12 excluded (continuous, section 15, two at section 11), 38 untestable; best +0.84 vs +30, worst flat negative +0.64 | `test_recorded_headline` |

## 1. State of the art (web check, September 2026)

Nobody has solved the unsolved LP2 pages. Two public 2026 analyses matter:

- **[Leo-Y-Zhang/LiberPrimusAnalysis](https://github.com/Leo-Y-Zhang/LiberPrimusAnalysis).**
  The 12,956 unsolved runes are "statistically flat at every order except one": 86 adjacent
  identical runes against 447 expected (0.66 % vs 3.45 %, z = −17). Its exclusion ledger, where
  every negative result has a positive control, rules out: periodic keys with or without an
  F-interrupter; 46 integer sequences in raw and chain form; autokeys; prime-value feedback;
  running keys from Cicada texts; keys shared between sections; digraphic ciphers.
  It proposes a doublet-dodging rule that is "soft" (keeps a would-be doublet about 1 time in 5).
- **[Dukotah/cicada3301](https://github.com/Dukotah/cicada3301).** Verdict "OTP-class, not
  unsolvable". Ruled out: autokey; about 200 public key texts; common KDFs and PRNGs;
  Bitcoin, the NIST Beacon, RANDOM.ORG and RAND archives (about 14.5 billion offsets).
  Still open: short-seed derived keystreams; a pad that is public but unswept.
- Background: [Uncovering Cicada — unsolved pages](https://uncovering-cicada.fandom.com/wiki/Liber_Primus_Unsolved_Pages),
  [DEF CON 31 talk](https://media.defcon.org/DEF%20CON%2031/DEF%20CON%2031%20presentations/Taiiwo%20Artorias%20Puck%20TheClockworkBird%20-%20Cracking%20Cicada%203301%20The%20Future%20of%20Collaborative%20Puzzle-Solving.pdf).

Our canonical data independently reproduces their headline numbers exactly: 12,956 unsolved
runes, and 86 doublets in 12,947 adjacent pairs.

## 2. Key-independent constraints established here

Each result needs no key and no search. Each has a named regression test.

| # | Finding | Evidence | Test |
|---|---|---|---|
| C1 | **The anti-doublet rule ignores word boundaries.** It acts on the continuous rune stream, the same way the solved-section keys run through word breaks. | within-word 63/10,060 = 0.63 %; across-word 23/2,887 = 0.80 %; both far below 3.45 % | `test_suppression_ignores_word_boundaries` |
| C2 | **LP2 does not use LP1's "plaintext F unenciphered" convention**, or its plaintext is almost free of F. | ᚠ occurs 458 times vs 447 expected (flat; χ² = 26.4 on 28 df). F-passthrough would add roughly the plaintext F-rate, about 1.5 % of 12,956 ≈ 190 extra ᚠ. | `test_no_plaintext_f_passthrough`, `test_unigrams_are_flat` |
| C3 | **The surviving doublets do not mark any single plaintext letter.** This refutes the chain-multiplicative family c = c₋₁ + (p − x)·k over Z₂₉\*. | Under x = F, OF and IF would put about 25 doublets at the end of 2-rune words; 1 is observed. 26 letters predict the wrong count; NG, IA and EA predict the wrong word positions. EA's 0.62 % frequency matching 0.66 % is a coincidence. Declared test and numbers: §15 | `test_every_letter_is_excluded`, `test_f_would_end_two_rune_words` |
| C4 | **No additive mod-29 cipher with a plaintext-independent key can produce the deficit**, whatever the key text. | Predicted rate Σ P(Δp=d)·P(Δk=−d) with LP-English as the model: English running key / long-lag autokey 3.60 %; φ(prime) 3.20 %; prime values 3.20 %; any flat key 3.45 %. Observed: 0.66 %. | `test_additive_ciphers_cannot_produce_the_deficit` |
| C5 | **Only lag 1 is affected.** Repeats at lags 2–10 are normal. | 3.38–3.69 % at every lag from 2 to 10 | `test_only_lag_one_is_depleted` |
| C6 | **One system throughout, with no seam.** Every unsolved section shows the deficit. | z from −4.1 to −8.9 per section; early (0.53 %) vs late (0.77 %) sections are not significantly different (p ≈ 0.10). All 9 sections: χ² = 5.33, df 8, p = 0.72 (§7 L4) | `test_l4_survivors_are_homogeneous_and_unclustered` |
| C7 | **Any scheme that uses one shift per word is excluded.** | A per-word shift preserves plaintext bigram differences inside words, so the within-word doublet rate would be LP-English's own: 52 / 2,175 = 2.39 %. Observed: 0.63 % (z = −11.6). | `test_per_word_shift_is_excluded` |

Reading of C1–C7: the deficit comes from a rule applied at the output of a non-periodic
additive stream. It is not a property of any key text, of word structure, or of a particular
plaintext letter. That agrees with both community analyses, now derived from the book's own
plaintext statistics.

## 3. The LP2 4×4 square (scan 32, segment 10) is fully decoded

```
3258 3222 3152 3038
3278 3299 3298 2838
3288 3294 3296 2472
4516 1206  708 1820
```

Read as a spiral out from the centre (3299 → 3298 → 3296 → 3294 → 3288 → 3278 → 3258 → …),
every cell is **|3301 − p(F+1)|**, where p(n) is the n-th prime and F runs over the distinct
Fibonacci numbers 0, 1, 2, 3, 5, 8, …, 987. The ordinals are 1, 2, 3, 4, 6, 9, 14, 22, 35, 56,
90, 145, 234, 378, 611, 988. The last two cells are the only ones where the prime exceeds 3301:
3301 + 1206 = 4507 = p(611) and 3301 + 4516 = 7817 = p(988). That explains the bottom row, which
the old tracker's "3301 − x gives primes" rule could not. Test: `test_square_on_scan_32_is_fully_explained`.

The other squares in the book are also decoded:
- LP1 scan 05: magic sum **1033**. Some cells are words, and their gematria sum is the cell
  value (SHADOWS = CABAL = 341, AETHEREAL = 366, …). Test: `test_scan05_square_parses_into_a_magic_square`.
- LP1 scan 16: magic sum **3301**, with 809 at the centre. 1033 reversed is 3301.

## 4. Other facts pinned by the tests

- Every solved section reproduces exactly from canonical runes, with two errata. **WIDSOM** is a
  typo in the book's own plaintext; it survives decryption, and a transcription swap could not
  produce it. **FOLLWING** is a typo in the upstream translation (the runes say FOLLOWING, using ᛝ).
- The DIVINITY key runs continuously through all 515 runes of WELCOME/WISDOM.
  FIRFUMFERENFE runs continuously through the 319-rune koan: no resets at quotes.
- Unsolved section sizes: 729, 1145, 1729, 9, 1894, 1021, 1524, 1589, 3316 runes.
  Curiosities, not evidence: 729 = 9³ and 1729 = 9³ + 10³ (the taxicab number); 1021 is prime;
  3316 = 4 × 829, and 829 is one of the square's primes.

## 5. Reproducing the analysis-script row (C3)

*Closed 2026-10-01.* C3 was a one-off script. It is now a declared test (§15), and every row in §2 has a test.

## 6. What is still open — suggested next logic steps

*Historical: these were the next steps on 2026-09-29. The current open list is `MASTER_TRACKER.md` §1.*


1. ~~**Characterise the leak.**~~ **Done 2026-10-01, see §7.** Nothing separates the survivors.
   The key-switch scheme is refuted. C8 states what any re-keying rule must satisfy.
2. ~~**Key-source riddles not in either community ledger.**~~ **Done 2026-10-01, see §8.** The prime family,
   word sums and plaintext values all fail under a drift-tolerant detector. Periodic keys are excluded (C9). The
   square does not decode the segment 10 title.
3. ~~**Section titles.**~~ **Closed 2026-10-01, see §9.** A crib is falsifiable only under a key model, and the
   "reads as English" model is excluded on the whole text by C10.

## 7. The doublet leak, characterised (2026-10-01, TODO stage H)

The predictions and verdict rules were written in `TODO.md` before the run. Module: `tools/lpcore/leak.py`.
Tests: `tests/test_leak.py`. Each statistic also has a positive control, a synthetic stream with the effect
built in, and the test checks that the statistic detects it.

| # | Question | Observed | Verdict |
|---|---|---|---|
| L1 | Where did the ≈ 361 suppressed doublets go? | Δc bins d = 1..28 range 404–510. The largest deviation is \|z\| = 2.58 (d = 17, *low*). Threshold 3.5 | **Spread evenly.** No "nudge" rule (c ± 1 or similar) |
| L2 | Is the rule checked only within a written line? | within a line 82 / 12,362 (0.66 %); across a line break 4 / 585 (0.68 %); across a page break 0 / 48 | **The rule spans line and page breaks.** One-sided p = 0.54 |
| L3 | Do survivors fall on a period (m = 2..32, two indexings)? | Best union-bound p = 0.036 (m = 27 along the stream). Bonferroni threshold 1.6 × 10⁻⁴ | **No period** |
| L4 | Are survivors clustered or section-dependent? | Across sections χ² = 5.33, df 8, p = 0.72 (C6, now a test). Index of dispersion in 500-pair windows = 1.02 | **Homogeneous and unclustered** |
| L5 | The community key-switch ([`Algorithm.png`](../community/images/Algorithm.png)) on 2,901 runes of LP1 plaintext | DIVINITY / CIRCUMFERENCES: idealised 6 / 2,900 (0.21 %), the picture's literal code 10 / 2,898 (0.35 %, not the 0.69 % it claims). Scaled to 12,947 pairs: λ = 27 and 45; P(X ≥ 86) = 9 × 10⁻²⁰ and 3 × 10⁻⁸ | **Refuted** as declared (threshold 10⁻⁶) |

The second declared key pair, φ(prime) / prime values, turned out to be degenerate: φ(p) = p − 1, so key 2 is
always key 1 + 1 and no switched rune can repeat (0 survivors). This does not change the verdict. It is a
special case of C8 below.

**C8 (exact, no key needed): a re-keying rule leaks exactly where the replacement key equals the original.**
Suppose a would-be doublet p + k = c₋₁ is re-encrypted with a replacement key value k′. Then p + k′ = c₋₁
holds if and only if k′ ≡ k. So any "on a would-be doublet, use another key value" mechanism (a second key,
skipping to the next key value, a re-draw) keeps 19 % of would-be doublets only if its replacement value
equals the original at ≈ 19 % of those positions. For independent keys the figure is 1 / 29 ≈ 3.4 %.
For a "skip to the next key value" rule, 19 % is the key stream's own lag-1 repeat rate.

**Reading.** The survivors look like independent random events at one constant rate. That rate holds across
lines, pages, sections and phases, and the missing doublets are spread evenly over every other difference.
This fits a re-keying rule (L1) whose replacement agrees with the original about 19 % of the time (C8).
It also fits a check applied by hand with ≈ 81 % reliability. These data cannot tell the two apart.
Any proposed mechanism must reproduce L1–L4 and the 19 % figure from its own definition, without fitting.

## 8. Key-source riddles with a drift-tolerant detector (2026-10-01, TODO stage I)

Predictions, thresholds and the candidate list were written in `TODO.md` before the run. Module:
`tools/lpcore/detect.py`. Candidates: `tools/lpcore/keys.py`. Run: `python -m tools.run_stage_i`, which writes
every decode to [`stage_i_candidates.tsv`](stage_i_candidates.tsv). Tests: `tests/test_detect.py`.

**The detector.** C8 says a would-be doublet is re-keyed. If that consumes key values, the key drifts out of step
with the cipher about every 36 runes, and a fixed-sync decode of the right key looks like noise. `detect.log_lr`
sums over every drift path with the forward algorithm. At each rune the key index moves +1, +2 (a skipped value)
or 0 (a stall or interrupter), with ρ = 0.02 each for the last two. The emission ratio against uniform noise is
r = 0.9 · 29 · q(p) + 0.1, where q is the unigram of the solved plaintext. Under a uniform null E[r] = 1, so
E[LR] = 1 and **P(log LR ≥ 30) ≤ e^−30 ≈ 10^−13 per hypothesis, with no calibration**. Unigram emissions are
blind to plaintext order, so a transposition before encryption would not hide the key.

| Control (declared) | Observed | |
|---|---|---|
| Seg 1, DIVINITY (515 runes; q built without seg 1) | **+142** nats; fixed sync −104 (F interrupters desync it) | pass |
| Seg 5, FIRFUMFERENFE (319 runes) | +119 | pass |
| Seg 16, φ(prime) (AN END, 85 runes) | **29.6 < 30** | **failed by length.** The detector needs ≳ 100 runes in step; every LP2 section except seg 10 has ≥ 729 |
| Synthetic: solved plaintext under φ(prime), skip-next anti-doublet rule, 19 % leak | +892; fixed sync negative; 0.52 % doublets (LP2: 0.66 %) | pass |
| Wrong key (DIVINITY on seg 5); 180 random keys on LP2 sections | all < 30 (random keys ≈ −0.13 nats per rune) | pass |

**C9 (key-independent): no periodic key.** Repeat rates at lags 11–1000 inside sections are all normal. The best
is lag 717 (304 / 7,211, p = 3.4 × 10⁻⁴); the declared Bonferroni threshold was 1.0 × 10⁻⁵. Power, measured on
synthetic text of LP2's size: under a re-key rule that keeps the key in step, every period from 16 to 1000 is
detected (p ≤ 10⁻²⁰). Under a drifting skip-next rule only periods ≤ 25 are. With C5 (lags 2–10), this excludes
every periodic key of period ≤ 1000 under an in-step rule, and of period ≤ 25 under a drifting one. That includes
the scan-32 square's 16 values and Fibonacci or Lucas numbers mod 29 (Pisano period 14).

**The candidate family: 2,610 decodes, none passes.** Each key ran in 3 modes (sub, add, beaufort) × 29 constant
shifts × 10 alignments (each of 9 sections from its first rune, and continuous through LP2). The family's
false-positive bound is 2,610 · e^−30 ≈ 2 × 10⁻¹⁰.

| Key | Definition | Covers | Best log LR on a real section | Median |
|---|---|---|---|---|
| K-A | primes p(n), 25,912 terms | p ± c, φ(p) (AN END's stream continued), 3301 − p(n) | −69.5 | −194 |
| K-C | gematria sum of each solved-plaintext word, book order (726 terms) | "their numbers are the direction" | −65.5 | −97 |
| K-D | prime value of each solved-plaintext rune (2,901 terms) | the solved text as a running key | −77.4 | −215 |

The only scores above 0 come from segment 10, whose 9 runes carry no power (the best is +4.1). A right key would
score hundreds of nats on any LP2 section. K-C covers only the first 726 runes of each alignment.

**The segment 10 title is not the square's key at work.** Its 9 runes (F-U-L-M A-EA-Y-OE-A) were decoded with the
square's own numbers, read outward and inward along the spiral, in 3 modes: the cell values, p(F+1), p(F+1) − 1,
the ordinals F+1, and F itself. That is 30 decodes, and none gives two English words. The check accepts WISE WORDS
enciphered the same way. Chance rate, measured first: 0 of 20,000 random keys pass.

**Reading.** Prime-based streams, with or without drift and in every mode and shift, are not the LP2 key. Nor are
the solved text's word sums or rune values. Periodic keys are gone. What is left are long, aperiodic keys from
a source nobody has named, or a non-additive cipher.

## 9. What the key's own statistics must be (2026-10-01, TODO stage J)

Rules declared in `TODO.md` before the run. Functions: `stats.running_key_distribution`, `stats.unigram_llr`,
`stats.lag_combination_chi2`. Tests: `tests/test_keyspace.py`. Neither result needs a key.

**C10: the key is not English text, from any source.** Let c = p + k (sub), p − k (add) or k − p (beaufort), with p
and k both English. Then c's rune distribution is the convolution or correlation r of two English unigrams, and r
is not flat. Before looking at LP2 the prediction was IoC(r) = 1.054 for key letters used as values, and 1.042
for key letters mapped to their prime values or φ of those, mod 29. That is a χ² excess of about 550–700 on
12,956 runes, against the observed χ² of 26.4 on 28 df (C2). The test is LLR = Σ_c O_c · log(29 r_c), taking the
most favourable of the 29 constant key offsets. The hypothesis is excluded at LLR ≤ −10.

| Key letters as | λ = 1 (English key) | λ = 0.5 | λ = 0.25 (only a quarter English-like) |
|---|---|---|---|
| letters (values 0–28) | −333 / −287 / −287 | −75 / −68 / −68 | −15.7 / −14.4 / −14.4 |
| prime values mod 29 | −255 / −273 / −268 | −121 / −124 / −121 | −83 / −80 / −79 |
| φ(prime values) mod 29 | −255 / −273 / −268 | −121 / −124 / −121 | −83 / −80 / −79 |

Columns give sub / add / beaufort. The key distribution in each column is λ·English + (1 − λ)·uniform. **All
27 are excluded.** Positive controls: on 2,901 runes, the solved text enciphered with itself as a running key
scores +70 (+74 with prime values); a random key scores −62. A true English running key would score about +300
on LP2. Prime values mod 29 are not a permutation (31 ≡ 2, and so on), so a key made of prime values is uneven
*whatever the text*; that is why those rows stay negative even at λ = 0.25.

Consequences:
- No running key from any English text, public or not, in these three mappings. This covers Dukotah's
  "public but unswept pad" item whenever the pad is English text.
- No plaintext autokey at any lag, since its key is the plaintext itself.
- The key stream's values mod 29 must be close to flat: random-like numbers, not text.

**C11: no autokey on the ciphertext, at any lag 2–1000.** Under c_i = p_i ± c_{i−L}, the lag-L difference or sum
of the ciphertext *is* the plaintext, so its histogram would be English. Across 1,998 tests (lags 2–1000 ×
difference and sum), none is flagged. The best is lag 880, difference, χ² = 58.9 on 28 df, p = 5.6 × 10⁻⁴,
against the declared threshold of 5.0 × 10⁻⁶. Positive controls (an autokey at L = 7 and L = 500, both signs)
give χ² ≈ 7,000–10,000. The Leo-Y-Zhang ledger covered lags 1–60; L1 already covers the lag-1 difference.

**Title cribs are closed as untestable.** Against a key with no model, any crib yields *some* key fragment, so a
crib alone cannot fail. The only declared model for a fragment was "it reads as English", and C10 tests that on
all 12,956 runes at once, with far more power than a 10-rune title. A crib becomes testable again only together
with a concrete key-source hypothesis, and then `detect.log_lr` scores the whole section anyway.

## 10. No ciphertext rune chooses the alphabet (2026-10-01, TODO stage K)

Rule declared in `TODO.md` before the run. Function: `stats.transition_chi2`. Tests: `tests/test_keyspace.py`.

**C12.** Suppose an earlier cipher rune picks the alphabet: c_i = σ_{c_{i−L}}(p_i) for any 29 secret permutations.
This family includes keyed autokeys with a secret table, c_i = p_i + f(c_{i−1}), and affine chains. Then row x of
the lag-L transition table is a permutation of the plaintext distribution, with IoC ≈ 1.79 whatever σ is. The
test is Pearson χ² over the off-diagonal cells (the diagonal is where the doublet rule acts), against
E_xy = R_x · f_y / (1 − f_x), with df = 783 and the p-value from Wilson–Hilferty.

| | Observed |
|---|---|
| LP2, lags 1–1000 | **0 flagged.** The best is lag 142, p = 3.9 × 10⁻³, against the declared threshold of 10⁻⁵. At lag 1 off the diagonal: χ² = 785.5 on 783 df |
| Calibration: random streams of LP2's section sizes | 0.1–0.2 % of lags at p < 0.01 (nominal 1 %): the test is slightly conservative. None flagged |
| Positive control: random σ tables, solved plaintext, LP2-sized | χ² = 14,445 (L = 1) and 7,592 (L = 500) |

C12 subsumes C11 and covers the lag-1 sum, which L1 and C11 did not test.

**Not covered:** the same construction with a flat stream key added on top, c_i = σ_{c_{i−L}}(p_i + k_i), whose rows
are flat. Also not covered: alphabets chosen by *plaintext* runes, and contexts of two or more runes. A
two-rune context gives 841 rows of about 15 entries each, too sparse for χ².

**Where this leaves the cipher (C1–C12).** On top of whatever does the anti-doublet re-keying, there is a key
stream whose values are near-flat mod 29. It is not periodic, not English text, not derived from the primes or
the solved text, and not a function of the ciphertext alone. That is the "OTP-class" verdict of both community
ledgers, now with each piece tested on canonical data. Only a named key source can go further, and
`detect.log_lr` is the tool for testing one.

## 11. What values the key can take (2026-10-01, TODO stage L)

Rules declared in `TODO.md` before the run. Functions: `stats.cipher_distribution`, `stats.values_distribution`.
Tests: `tests/test_keyspace.py`.

**C13.** C10 generalised from "English text" to any small key alphabet. If the key's values come from a small set,
the cipher distribution r = q ⊛ k is uneven in every mode and offset, and no amount of drift or skipping changes
that. The statistic is C10's, the best LLR over 3 modes × 29 offsets; offsets also cover A = 0 against A = 1 and
digit + constant. The expected LLR if true was computed from the model before the run.

| Key values | Expected if true | LP2 (best of 87) | Control | Verdict |
|---|---|---|---|---|
| decimal digits 0–9 | +240 | **−214.3** | +251 | excluded |
| hex digits 0–15 | +41 | **−19.5** | +45 | excluded |
| letters A–Z, uniform | +25 | **−14.3** | +24 | excluded |
| English text as Latin letters A–Z | — | **−121.7** | +141 (Emerson) | excluded |
| base-60 digits, two-digit groups 00–99, bytes, 000–999 | +3 … 0 | — | — | **untestable this way** (no power) |

Consequences: the key is not a stream of single decimal digits. That covers π, e, the 2012 P.S. number, RAND
digits, and any number written out in decimal, read one digit per rune, in any mode and offset. It is not single
hex digits (a SHA hash, OutGuess hex), and not letters, whether uniform or English in Latin spelling. Wider
alphabets (bytes, digit pairs, base 60) leave too little trace in the marginal. Those need a named source and
`detect.log_lr`.

## 12. The complete base-60 grid as a key (2026-10-01, TODO stage M, corrected)

The original plan and thresholds were declared in `TODO.md`; the correction plan restores the complete input
without adding a cipher family. Parser: `keys.grid_bytes` and siblings. Run: `python -m tools.run_stage_m`,
rows in [`stage_m_candidates.tsv`](stage_m_candidates.tsv). Tests: `tests/test_detect.py` (`TestStageMGrid`)
and `tests/test_grid_extraction.py`.

**Input correction.** The original extractor selected only scans 66 and 67, yielding a 184-byte prefix and
omitting the final 72 cells on scan 68. The complete grid spans **LP2 pages 49–51 / scans 66–68**, with
80 + 104 + 72 = **256 cells**. Five numeric cells now follow the prior community corrections credited to Inky
in [iddqd commit f804b85, 2021-05-09](https://github.com/cicada-solvers/iddqd/commit/f804b85e9e6fe6287c7cab054335af07ed420728).
The 2019 punctuation and all rune text are preserved. Some `I`/`l` strokes are ambiguous; the cell choices follow
that documented community convention. See [canonical provenance](../../data/canonical/PROVENANCE.md) for the
exact overlay, attribution and source checksums.

**Tested byte interpretation.** Tokens use base 60 (0-9 A-Z a-x), interpreted as `60*a+b`. The first character
is never above 4, and for 4 the second is at most F, so the values lie in 0–255. This convention yields a
256-byte payload starting cb e7 a7 ba, with 161 distinct values and entropy 7.16965 bits per byte.
Its SHA-256 is `3b9b07d9a26e6d55c432d94d2661fdff3c2b348daed06821f2bdb23184a4b290`.
The first grid cell follows rune 2,474 of section 15's 3,316; these offsets do not change.
`test_all_three_pages_and_current_payload` pins the counts, checksum and byte properties. The byte reading is
a tested convention, not an authenticated statement of Cicada's intent.

**Full-grid key tests: none passes.** The three readings, all mod 29, are bytes (256 values), 5-bit groups
MSB first (409, with the final three bits dropped), and single base-60 digits (512). Each runs in 3 modes ×
29 shifts × 12 alignments: the 9 section starts, LP2 continuous, the runes right after the grid, and the runes
ending where the grid begins. That is 3,132 decodes under the original pass threshold of +30 nats. The detector's
uniform-null false-positive bound for this family is 3,132 × e⁻³⁰ ≈ 3 × 10⁻¹⁰.

| Key | Power control | Best excluding section 10 |
|---|---|---|
| bytes | +88.33 | −13.75 (section 8, Beaufort, shift 9) |
| 5-bit groups | +134.55 | −28.20 (section 7, Beaufort, shift 9) |
| base-60 digits | +167.15 | −47.26 (section 13, add, shift 13) |

Power controls use the exact construction in `test_power_check`: solved plaintext beginning at rune 700,
`n=int(len(key)/1.1)`, skip-next encryption with `keep=0.19` and seed 700. Each exceeds the declared threshold.
The best score anywhere is +4.83 on the 9-rune section 10, whose short title gives little power.

**Historical prefix results.** The original 184-byte / 294-group / 368-digit run also tested 3,132 candidates.
Its best score excluding section 10 was −5.5 (bytes, section 15), and its power checks were +45…+122.
Those results applied only to the older-transcription prefix; they did not test the complete grid. The current
TSV and assertions are regenerated for the complete, updated payload. The historical construction is
`tools/run_stage_m.py` at the pre-correction baseline `a7ab786`.

**Scope.** These results concern the named readings, modes, shifts, alignments and drift detector. They do not
exclude other offsets, transformations, plaintext models or uses of the grid as a key. This stage does not
attempt to decipher the grid itself.

## 13. The complete grid under named LP-native keys (2026-10-01, TODO stage N, corrected)

The original thresholds remain unchanged. Run: `python -m tools.run_stage_n`, rows in
[`stage_n_results.tsv`](stage_n_results.tsv). Tests: `tests/test_grid.py` and `tests/test_grid_extraction.py`.
The input is the complete 256-byte payload documented in §12.

**Byte readings: 72 decryptions, none passes.** Operations are XOR, b − k and b + k mod 256, with the grid read
forward and reversed. Keys are the AN END hash (64 bytes, canonical scan 73) and its reverse; φ(prime) mod 256
and primes mod 256; DIVINITY, FIRFUMFERENFE and CIRCUMFERENCE as ASCII in upper and lower case; "3301";
and the scan-32 square cells mod 256. The hash, ASCII and square keys repeat. The prime streams now continue
through all 256 positions: the original fixed 200-prime list would have wrapped prematurely on the full grid.
A regression checks the actual prime contents, not just their lengths.

A pass needs ≥ 90 % printable ASCII or a recognized file signature. The best output is **42.6 % printable**,
and no output matches a signature. All 36 named key/operation combinations recover their planted 256-byte
ASCII text exactly in `test_positive_controls_bytes`.

**Rune readings: 384 decodes, none passes.** The grid is read as bytes mod 29 and base-60 digits mod 29, each
forward and reversed. Keys are a constant (3 modes × 29 shifts, covering Caesar and atbash variants), φ(prime),
DIVINITY and FIRFUMFERENFE. The best log LR is **+4.63**, below the pass mark of +30. A 256-rune planted
plaintext under the right φ key scores +106.28 in `test_positive_control_runes`.

**Signature calibration.** The OpenPGP header-and-length check does not validate packet contents. In the
deterministic calibration in `test_pgp_header_check` (seed 1), it passes **4 of 20,000 random 256-byte blocks**,
an empirical rate of 0.020 %, or about 0.014 expected hits over 72 readings. No grid reading passes that check.

**Historical prefix results.** The original 184-byte run gave 44.0 % best printable output and −4.8 best rune
log LR; no candidate passed. Its separate 184-byte OpenPGP calibration gave 33 / 20,000 hits (0.165 %).
These describe the old prefix and must not be treated as full-grid results. The historical construction is
`tools/run_stage_n.py` and `tests/test_grid.py` at the pre-correction baseline `a7ab786`.

**Scope.** No candidate in this finite set of byte/rune readings passes the declared criteria. This does not
exclude other keys, key offsets, transformations, ciphers, plaintext distributions or layers, and it yields
neither a plaintext nor a proof of the grid's intended purpose.

## 14. The re-keying is not "skip to the next key value" (2026-10-01, TODO stage O)

Rule declared in `TODO.md` before the run. Function: `leak.skip_next_llr`. Tests: `tests/test_leak.py` (`TestC14SkipNext`).

**Argument.** By C8, a skip-next rule keeps a would-be doublet only when k_{j+1} = k_j. A 19 % survival rate then
means the key repeats adjacent values about 19 % of the time. At those ordinary positions Δc = Δp, so the Δc
histogram over bins 1–28 becomes P1(e) ∝ 0.19 · P(Δp = e) + 0.81/28 · (1 − P(Δp = e)). That carries the shape
of English bigram differences. The flat alternative is that the replacement is independent of the next key
value. Power, computed before the plan: expected χ² excess +47, directional LLR about ±23.

**C14 result: LLR(H1 : flat) = −21.3**, against the declared exclusion line of −10. *Not blind on the data:* L1's
undirected χ² (41.2 on 27 df) had been seen, but not this directional statistic.

| Check | LLR |
|---|---|
| LP2, Δp model from all solved plaintext | **−21.3** |
| LP2, Δp model from disjoint halves of the solved text | −31.7 / −20.0 |
| Control: skip-next, key repeating 19 %, LP2-sized (in-sample model) | +34.8 / +39.7 / +34.0 |
| Control: same, out-of-sample model | +11.0 / +7.2 / +10.6 / +29.0 (weaker, never negative) |
| Control: fresh re-key, flat key | −13.1 / −28.0 / −31.6 |

A by-product: a skip-next rule with a 19 %-repeating key reproduces LP2's doublet rate *by itself*
(0.70–0.76 %, with no "keep" probability). That makes it an attractive mechanism, but the Δc histogram rules
it out.

**Consequence.** If the deficit comes from re-keying, the replacement value is independent of the next key value:
a fresh draw, a second key, or a value from some other source. The other reading still stands: a check applied by
hand that misses about 1 doublet in 5.

## 15. Consolidation: C3 as a test, homophonic substitution, and two errata (2026-10-01, TODO stage Q)

Rules declared in `TODO.md` before the run. Functions: `leak.doublet_classes`, `leak.marker_letter_llr`,
`leak.poisson_cdf`, `stats.homophonic_min_chi2`. Tests: `tests/test_leak.py` (`TestC3MarkerLetter`) and
`tests/test_stats.py` (`TestHomophonic`, and the fingerprint numbers of tracker §3.2 that had no test before).

**C3, re-derived** (not blind: the 2026-09 one-off result had been seen). Under M_x, c_i = c_{i−1} + (p_i − x)·k_i
with k_i ≠ 0, a doublet sits exactly where p_i = x, with no leak. So the 86 doublets would be x's count, at x's
places in words. Rules: x is excluded if the count is off (two-sided Poisson p < 10⁻⁶, rate from the 2,901 solved
plaintext runes) or if the doublets' word positions (initial 23, medial 44, final 19, sole 0) are not x's
(LLR ≤ −10, with P(x | class) shrunk toward f_x by 10 pseudo-counts).

| Letters | Rule that excludes them | Value |
|---|---|---|
| AE, EO, OE | count | never in the plaintext, so M_x predicts 0 doublets |
| 23 others | count | p ≤ 1.5 × 10⁻¹⁰ (B, the closest) |
| NG (λ = 138), IA (71), EA (80) | position | LLR −106.4, −149.4, −67.7 |

Power: on the solved text enciphered under M_x itself, NG, IA and EA each score ≥ +10. On 86 random positions of
the same text they score ≤ −10. **C3 holds for all 29 letters.**

**C15: no homophonic substitution.** A homophonic cipher gives each plaintext letter its own set of cipher runes.
The solved plaintext uses 26 letters, so only 3 of the 29 runes are spare. The least χ² of the expected counts
against flat, over every way to hand out the spares (all 3,654, including leaving runes unused), is **4,802**. The
best case gives E three runes and O two. Rare letters decide it: J (3 of 2,901) and X (5) would each own a rune
that LP2 uses about 447 times. With letter rates padded by +1 it is still about 4,710. LP2's observed χ² is 26.4. The
declared line was 200. This covers homophonic substitution alone; with a flat stream added on top, the stream
decides (catalog row 3).

**Errata, both in §2 and both corrected there.** Neither changes a verdict.
- C3 said x = F predicts "about 75" doublets at the end of 2-rune words. That does not reproduce: LP2's 448 two-rune
  words × 10 / 178 (the share of solved 2-rune words that end in F) gives **25.2**. Observed: 1.
- C7 said a per-word shift leaves "2.6 %" doublets inside words. The solved plaintext gives **52 / 2,175 = 2.39 %**.
  Against LP2's 63 / 10,060 that is z = −11.6.

## 16. Cicada's own numbers and OutGuess payloads are not the key, from any phase (2026-10-01, TODO stage R)

Declared in `TODO.md` and committed (`2c209dc`) before any LP2 decode. Run: `python -m tools.run_stage_r` (about
1 hour on 16 cores), rows in [`stage_r_candidates.tsv`](stage_r_candidates.tsv), controls in
[`stage_r_controls.tsv`](stage_r_controls.tsv). Tests: `tests/test_detect.py` (`TestStageRCicadaNumbers`, and
`test_fast_detector_equals_the_reference`).

**What is new.** Each source is read **cyclically from an unknown phase**, and the phase is not searched.
`detect.log_lr(starts=…)` puts a uniform prior on every start, so one decode is the mean LR over all phases. It
keeps the e^−30 bound per decode and costs at most log 58,152 ≈ 11 nats of power. This covers short sources used
as a repeating key under drift (C9 reaches only periods ≤ 25 there) and long payloads read from any offset. The
ledger ran OutGuess payloads in fixed sync only. `tools/lpcore/fastdetect.py` is a numpy version of the same
forward pass, about 5× faster, and is tested equal to `detect.log_lr`.

**Family.** 25 sources × 2 mappings (`mod` = v mod 29; `reject` = drop v ≥ 29·⌊V/29⌋ first, as a careful pad
generator would) × 3 modes × 29 shifts × 10 alignments (9 sections, LP2 continuous) = **43,500 decodes**, with a
false-positive bound of 4.1 × 10⁻⁹.

| Source | Values | Provenance (tier) |
|---|---|---|
| 2012 P.S. number, digit pairs (2 phases) and triples (3 phases) | 131 digits → 43–65 | `community_research.md` §2b (community) |
| The same with a trailing `1` (132 digits) | 43–66 | archived tracker §9.5; unresolved, so both ran |
| 2014 RSA modulus n, pairs and triples | 130 digits → 42–65 | `people_2014.md`, OutGuess of 1033.jpg (community) |
| Onion cookies 167 and 761 | 32 bytes each | `community_research.md` §2c (community) |
| AN END hash | 64 bytes | `keys.an_end_hash` (canonical) |
| `page_00.txt` signed hex | 991 bytes | `data/outguess/` |
| 2014 second-onion hex ("Patience is a virtue") | 256 bytes | `people_2014.md` (community) |
| Wisdom/folly hint, forward and reversed | 3,368 bytes | `data/outguess/`; `wisdom_hint` = `folly_hint`, and `folly_rev_hint` is its exact reverse |
| `page_17.bin`, `page_21.bin`, `page_43.bin` | 58,152 bytes each | `data/outguess/` |

Some 132-digit variants equal their 131-digit ones, because the extra digit never enters a group. They were run
anyway as declared, which only makes the bound more conservative.

**Result: nothing passes.**

| Check | Value |
|---|---|
| Positive controls (solved text enciphered by each key, keep 0.19, fresh and next re-key, 729 and 3,316 runes) | 200 of 200 ≥ 30; least **+169.1** |
| Negative controls (same ciphertext, random key of the same length) | 200 of 200 < 30; greatest −60.9 |
| Best decode on a real section | **−50.8** (`page_17.bin` mod, section 7, beaufort, shift 18) |
| Best decode on LP2 continuous | −1,479.7 |
| Best decode overall | +2.4, on the 9-rune section 10 (no power) |

Every source's best on a real section lies between −50.8 and −77.2.

**Reading.** None of the payloads on disk, and none of Cicada's published numbers in pair, triple or byte form,
is an additive LP2 key. That holds under any mode, shift or start phase, with drift, and per section or
continuous. This closes tracker §1 item 1 for the material in the repo. Not covered: other mappings of these
numbers (base conversion, factors, hashes), OutGuess output from scans the repo does not hold (community
`lp_outguessed/`), and any non-additive use (the label-free detector in tracker §1).

## 17. Per-position alphabets c = σ_{k_i}(p): the label-free test is void (2026-10-01, TODO stage S)

Declared in `TODO.md` and committed (`8c93b22`) before any LP2 decode. Detector: `tools/lpcore/alphabets.py`. Run:
`python -m tools.run_stage_s` (about 10 minutes on 8 workers), rows in [`stage_s_candidates.tsv`](stage_s_candidates.tsv)
and [`stage_s_controls.tsv`](stage_s_controls.tsv). Tests: `tests/test_alphabets.py`.

**The question.** Suppose each key value v picks its own secret alphabet σ_v, so c_i = σ_{k_i}(p_i). That covers
mixed-alphabet tabulae, a running key with a secret tabula, and the additive case. The labelled detector cannot see
it, because it scores plaintext letters. Inside one key class, though, the cipher repeats as often as the plaintext
does (Σq² = 0.0622 instead of 1/29), whatever σ_v is.

**The detector works.** Per key phase, the score is a Dirichlet-multinomial likelihood ratio against a uniform
cipher, with α = 1.165 matched to the plaintext's coincidence rate (`alphabets.dm_alpha`). Its mean over every
phase keeps the e^−30 bound. Tests pin four properties:
- an exact mean LR of 1 under a uniform cipher (`test_mean_lr_under_a_uniform_cipher_is_one`);
- FFT counts equal to direct counts (`test_fft_counts_equal_direct_counts`);
- power in step at 729 runes, finding the true phase (`test_mod_29_classes_at_729_runes`);
- no power at 1 % desync (`test_one_percent_desync_kills_the_signal`).

**What holds (C9, extended).** A σ key of period P that stays in step gives positions i and i + P the same alphabet.
So the lag-P repeat rate is Σq² whatever σ is, and C9's scan sees it. A synthetic check at periods 500 and 1000 is
flagged below the Bonferroni line (`test_sigma_periodic_keys_are_flagged_at_their_period`). With C9 on LP2, that
excludes **every per-position-alphabet cipher whose key has period ≤ 1000 and stays in step**. That covers the
short named sources (the cookies, the AN END hash, the 256-byte grid, `page_00`, the second onion, the P.S. and RSA
digit groups, the solved text's word sums) under any σ.

**What does not hold: the run on the long named keys is void.** The family was 20 key classings × 10 alignments: the
primes mod 29, the solved plaintext, the hint, the three `.bin` payloads and four English corpora as letter classes.
It ran twice, and both runs are void by the rule declared first (a negative control at or above 30 voids the run).
| Run | Void because | Real-data nulls (shuffled key on LP2) | LP2 decodes |
|---|---|---|---|
| 1 | 4 negative controls at +904 … +1,104. The control text (the 2,901-rune plaintext, tiled) and the plaintext keys share period 2,901, so the control cipher repeats at that lag 96.8 % of the time. LP2 at lag 2,901: 328 / 10,055 | all ≤ −489.5 | best +0.84 |
| 2 | 1 negative control at +53.5 (Liber AL letters, 12,956 runes) | all ≤ −489.5 | identical to run 1, byte for byte |

**Diagnosis of run 2.** A cipher made with random σ_v over a few dozen key classes is **not flat**. The control
ciphers have χ² = 1,141 (Liber AL letters) and 355.6 (`page_17.bin` mod 29) on 28 df, where LP2 has 26.4 (C2). A DM
score against a uniform cipher rewards any lumping of an uneven cipher, so the synthetic "negative" controls were
never nulls. On the real, flat ciphertext the null behaves: every shuffled key scores ≤ −489.5. No LP2 decode reached
30 (best +0.84). Under the declared rules, though, the run **excludes nothing**. The decodes were seen before the
controls were fixed, so they can't be promoted to a result now.

**What this suggests (not yet a result).** The same uneven marginal that broke the controls is a key-independent
handle. Random σ_v over V roughly equal classes gives an expected χ² excess of about n·(29·Σq² − 1)/V ≈ 10,400 / V
at LP2's length. For LP2's χ² of 26.4 that needs hundreds of effective classes, unless the σ_v are structured so that
their mixture is flat (additive and Quagmire alphabets are, under a flat key). That is a constraint, written as a
prediction. It needs its own declared stage before it can enter the register.

## 18. A random tabula needs well over a hundred key classes (2026-10-01, TODO stage T)

Declared in `TODO.md` and committed (`f0c8e39`) before the per-section LP2 statistic was computed. Library:
`tools/lpcore/flatness.py`. Run: `python -m tools.run_stage_t` (under a minute), rows in
[`stage_t_results.tsv`](stage_t_results.tsv). Tests: `tests/test_flatness.py`.

**The question.** §17 left open the per-position-alphabet cipher c_i = σ_{k_i}(p_i) for long keys and any key out of
step. This stage drops the key's order entirely. If key value v occurs with weight w_v, the cipher marginal is the
mixture P(c) = Σ_v w_v q(σ_v⁻¹(c)). When the σ_v are **independent uniformly random permutations** (a secret tabula
with unstructured rows), its expected noncentrality against flat is

  λ̄ = n·(29·Σq² − 1)·Σw² = 10,427 / V_eff at LP2's length (Σq² = 0.0622, V_eff = 1/Σw²).

By permutation symmetry the deviation is isotropic in the 28-dim sum-zero space, so the observed χ² is about
(1 + λ̄/28)·χ²₂₈. The CDF for even df is exact (`flatness.chi2_cdf_small`), so no scipy is needed. Desync, drift and
any re-key rule that redraws from the same weights leave the marginal unchanged, so **the bound holds under every
alignment**.

**Validity gates (synthetic, run before the LP2 per-section value).** Ciphers were made from the solved plaintext's
words in random order, 12,956 runes, iid uniform keys, `alphabets.encrypt_alphabets` with keep 0.19, 200 per V.

| Gate | Declared | Observed |
|---|---|---|
| A, V = 29 | mean χ² within 15 % of 387.6 | 360.1 (−7.1 %) |
| A, V = 256 | within 15 % of 68.7 | 67.7 (−1.5 %) |
| A, V = 1024 | within 15 % of 38.2 | 36.1 (−5.4 %) |
| B, V = 1024 | P ≤ 10⁻⁴ for 0 / 200; P ≤ 0.05 for ≤ 10 % | 0 / 200; 7.0 % |

Both gates pass, so the run is valid. The exact random-σ mixtures also match λ̄ within 5 % at V = 29 and 256
(`test_mean_noncentrality_matches_exact_mixtures`).

**Result.** LP2: pooled χ² 26.36 on 28 df (P under flat 0.45). The per-section sum over segments 7–9 and 11–15 is
194.14 on 224 df (P 0.074). With a model excluded at P ≤ 10⁻⁴:

| Statistic | Model | Excluded (declared rule) | With dodging correction |
|---|---|---|---|
| Pooled χ² | one random tabula for all of LP2 | V_eff ≤ 168 | V_eff ≤ 153 |
| Σ per-section χ² | a fresh random tabula per section | V_eff ≤ 174 | V_eff ≤ 133 |

Data fact, independent of any model: the true marginal's noncentrality is λ ≤ 42.52 (P ≤ 10⁻⁴). Any proposed σ
family can be checked against that number directly.

**The dodging correction (added after the run, not part of the declared rule).** The anti-doublet rule makes rune
counts more even than multinomial. The additive structural control (uniform key, keep 0.19) averages χ² 26.29, not
28, a factor of 0.939. Gate A's means sit −1.5 % to −7.1 % low for the same reason. The per-section rows show the
effect most clearly: at the true V, 14–20 % of synthetic ciphers reach P ≤ 0.05 (V = 29, 87, 1024), not 5 %. That
null over-states χ², which biases towards false exclusion. Dividing the observed statistics by 0.939 removes the bias
and gives the right-hand column. **The constraint is quoted at the conservative 153 (pooled) and 133 (per section).**
The runner computes the factor from its own control.

**Named key classings (stage S family, pooled rule on their empirical weights).** 15 of 20 are excluded as random
tabulae: primes mod 29 (V_eff 28.0, P 1.6 × 10⁻¹²), the solved plaintext's runes (16.1) and their prime values mod 29
(13.7), the hint and the three `.bin` payloads mod 29 or by rejection (28.8–29.0), and the four corpora as letters
(14.4–16.2). Not excluded: the hint and the three payloads as raw bytes (V_eff 236.5 and 254.8–254.9, P 8.7 × 10⁻⁴ and
1.3 × 10⁻³).

**Calibration at other V (reported; the TODO declared it as "power", a mislabel).** Synthetic ciphers at V = 29 and
at half each boundary (V = 84 pooled, 87 per section) were scored against their own true V. **None was falsely
excluded** (0 / 200 in every row, also per section at V = 1024). Power needs no separate control: a flat cipher such as
the additive control (mean χ² 26.3) sits where LP2 does, so it excludes the same range.

**What this does not cover.** A **Latin-square tabula**, whose column under each plaintext letter is itself a
permutation (Vigenère, Quagmire I–IV, affine with flat shifts), gives an exactly flat mixture under a near-flat key.
The additive control shows this (χ² 26.3), and `test_additive_tabula_is_invisible` pins it. Such tabulae are
additive-like and fall to C4, C9, C10 and C13 only where those apply. Any other structured σ family must keep its
mixture within λ ≤ 42.5. Keys with more than ~150 effective classes (raw bytes, digit pairs, base 60) remain open
for random tabulae too. The bound assumes LP2's plaintext is about as uneven as LP1's (Σq² ≈ 0.062). Since λ̄ scales
with 29·Σq² − 1, a plaintext half as uneven would halve every boundary.

**Reading.** If LP2 uses a secret tabula of mixed alphabets, either its rows form (near) a Latin square, which makes it
a Quagmire-type stream cipher with a near-flat key, or the key selecting the rows has well over a hundred
effectively equiprobable values. A classic 26- or 29-row random tabula is out, under any key and any alignment.

## 19. Latin-square (Quagmire) tabulae: what survives re-labelling (2026-10-01, TODO stage U)

Declared in `TODO.md` and committed (`4051fe2`) before any LP2 statistic was scored. The gates were amended
(`f2ecd72`) after a `--quick` run, which never scores LP2, showed that the declared G2 and G3 had swapped roles.
Library: `tools/lpcore/quagmire.py`. Run: `python -m tools.run_stage_u` (about 25 minutes), rows in
[`stage_u_results.tsv`](stage_u_results.tsv). Tests: `tests/test_quagmire.py`.

**The question.** C16 leaves the Latin-square tabulae open: Quagmire I–IV, keyed mixed alphabets, Vigenère on a mixed
alphabet. All of them are c_i = π₂(π₁(p_i) + κ_i), where κ_i = π₃(k_i) is the key value after its own relabelling. Mode
and constant offset fold into π₁ and π₃. For a fixed key stream this is **exactly the additive cipher on π₁(p), with
its output renamed by π₂** (`test_equality_statistics_cannot_see_the_alphabets` checks this rune for rune). Under a
flat iid key the cipher is uniform iid whatever π is, so no key-free statistic can see the alphabets. What can be
asked is which constraints on the *key* survive.

**U1. Audit.** A statistic built only from equality patterns of c (doublets, lag repeats, χ² against flat, transition
tables up to relabelling) is unchanged by π₂. A plaintext model that uses only the multiset of q is unchanged by π₁.

| Holds for every π₁, π₂, π₃ | Label-dependent: narrowed or re-derived here |
|---|---|
| C1, C2, C3, C5, C6, C7 (a per-word shift still preserves plaintext doublets), C8 (algebra in π₁(p) + κ space), C9 (lag-P repeats are Σq² for any σ), C11 and C12 (a Quagmire autokey is a σ_{c_{i−L}}), C15, L2–L5. C16 holds for its own family, which does not contain Latin squares | **C4** (its Δ argument uses the labels) → C17. **C10, C13** (the convolution uses the labels) → C18. **C14** and L1's "no nudge" reading use Δc, so they are open under relabelling |

**C17: no iid key makes the deficit by itself, under any labels.** For an iid key κ ~ b, independent of the plaintext,
P(κ_{i+1} − κ_i = e) = (1/29)·Σ_f |b̂(f)|²·ω^{fe}. With |b̂(0)| = 1 and Parseval Σ_{f≠0}|b̂(f)|² = 29Σb² − 1, that
probability lies in [2/29 − Σb², Σb²] for every e. The doublet rate is that probability averaged over the plaintext's
differences, so **it lies in the same interval for any π₁, π₂, π₃ and any plaintext language**. Tests: the interval
holds exactly for 1,000 random (b, π), including point masses (`test_interval_holds_under_any_labels`), and a
synthetic cipher matches the exact rate (`test_synthetic_rate_matches_the_exact_rate`).
LP2's 86 / 12,947 = 0.664 % needs Σb² ≥ 0.06232 as a point value. (The declaration printed 0.06233, a rounding slip.)
As a test, P(X ≤ 86 | rate = 2/29 − Σb²) ≤ 1e-4 excludes every key with **Σb² ≤ 0.05925**, i.e. V_eff ≥ 16.9.
That covers flat keys, letters A–Z (0.0385), base 60, digit pairs and bytes. English runes (0.0622), hex (0.0625) and
decimal digits (0.1) are uneven enough to pass this test, and C18 excludes them instead
(`test_lp2_needs_a_key_at_least_as_uneven_as_english`). C4's named-model rates (3.20–3.60 %) still stand for
identity labels. C17 is the label-free version, for iid keys. A key with dependent consecutive values needs a
Δκ distribution with Σ_{f≠0}|K̂(f)| ≥ 0.81 and is not covered.

**C18: under random alphabets, the key is still not English, not decimal digits and not hex.** If π₁ is uniformly random,
then E|â(f)|² = (29Σq² − 1)/28 at every f ≠ 0, because f·π is again uniform. So E[λ] = n·(29Σq² − 1)(29Σb² − 1)/28
for **any** key distribution b. Each alphabet draw's λ is exact (r = π₁q ⊛ π₃b), and
P = mean over draws of P(χ²_df(λ) ≤ observed).

| Gate (synthetic, before LP2) | Declared (as amended) | Observed |
|---|---|---|
| G1 mean λ vs formula, variant I | within 3 % | within 0.23 % (all six families) |
| G2 power: flat-key ciphers excluded | ≥ 18 / 20 → testable | 20 / 20 for 20 rows; letters A–Z 0–2 / 20 → **untestable** |
| G3 calibration: own-family ciphers excluded | 0 / 20, else void | 0 / 20 in all 24 rows |
| Dodging factor (200 flat-key ciphers) | — | 0.9450 pooled, 0.9455 per section |

LP2 (pooled χ² 26.36, Σ per-section 194.14). Variant I has π₃ independent of π₁; variant T has π₃ = π₁. P is shown
raw / corrected, and the largest of the four columns is quoted:

| Key family | Σb² | E[λ] | Smallest λ drawn (I pooled) | Worst P | Verdict |
|---|---|---|---|---|---|
| English as runes (also covers English letters) | 0.0622 | 300 | 77.1 | ≤ 3.0 × 10⁻¹³ | **excluded** (4 / 4) |
| English as prime values mod 29 (and φ, a shift) | 0.0730 | 416 | 100.3 | ≤ 2.6 × 10⁻¹⁶ | **excluded** (4 / 4) |
| English as Latin letters A–Z | 0.0676 | 357 | 79.6 | ≤ 1.5 × 10⁻¹³ | **excluded** (4 / 4) |
| decimal digits | 0.1000 | 708 | 203.2 | ≤ 1.3 × 10⁻²³ | **excluded** (4 / 4) |
| hex digits | 0.0625 | 303 | 76.7 | ≤ 1.7 × 10⁻¹¹ | **excluded** (4 / 4) |
| uniform letters A–Z | 0.0385 | 43 | 12.9 | 3.8 × 10⁻⁴ … 4.2 × 10⁻³ | **untestable** (power ≤ 2 / 20) |

In the 20 excluded rows, not one of the 100,000 alphabet draws had λ at or below LP2's λ_max (42.52 pooled, 56.94
per section). Pinned by `test_recorded_verdicts` and `test_pooled_rows_recompute`.

**What changed.** C10 and the digit and hex parts of C13 survive Quagmire relabelling under random alphabets. **C13's
letters exclusion does not**: with mixed alphabets, a uniform A–Z key gives E[λ] ≈ 43, right at LP2's limit, so it is
untestable this way. It stays excluded only for straight (identity-labelled) alphabets.

**What this does not cover.** Adversarially chosen alphabets: the minimum of λ over all 29!² pairs is open, and the
smallest λ drawn is reported instead. Keyword-mixed alphabets from named keywords (a finite family, and the natural
next test). Keys with dependent consecutive values (C17). C14 and L1 under relabelling.

**Reading.** If LP2 is a Quagmire-type cipher, its key is near-flat (V_eff ≳ 17 by C17, and in practice not English
text, digits or hex by C18), and its alphabets are invisible to every key-free statistic. Mixed alphabets add no
handle a flat-key additive cipher lacks. Going further needs a named key source together with named alphabets.

## 20. Quagmire with named keyword alphabets, scored with labels (2026-10-01, TODO stage V)

Declared in `TODO.md` and committed (`8880e3b`) before any LP2 statistic was computed. The runner and an
outputs-only amendment were committed (`7d44b09`) before the LP2 run; only `--quick`, which never scores LP2, had run.
Library: `quagmire.keyed_alphabet`, `quagmire.log_models`, `quagmire.best_llr`. Run: `python -m tools.run_stage_v`
(about 10 seconds), rows in [`stage_v_results.tsv`](stage_v_results.tsv). Tests: `tests/test_keyword_alphabets.py`.

**The question.** §19 treated the alphabets as random. Real Quagmire ciphers use keyword alphabets, a small and
nameable set. Once all three alphabets of c = π₂(s·π₁(p) + t·π₃(k) + a) are named, π₂ is known, so the labels come back.
C13's own statistic then applies to each member exactly: the best labelled unigram LLR against flat over 3 modes ×
29 offsets, with model r = π₂(π₁q ⊛ π₃b). It is stronger than the label-free χ² of §19, because on flat data
E[LLR] ≈ −λ/2 with sd ≈ √λ.

**The family.** There are 34 declared keywords. The solved keys DIVINITY and FIRFUMFERENFE, plus CIRCUMFERENCE. The ten
solved section titles. Every distinct word of the PARABLE. LIBER PRIMUS, PRIMUS, CICADA, PRIMES and TOTIENT. Each keyword
gives a keyed alphabet K (its distinct runes, then the rest in Gematria order) and its inverse K⁻¹. With the identity
and duplicates collapsed, that is 68 alphabets, so **68³ = 314,432 members** (π₁, π₂, π₃) per key family, which
contains Quagmire I–IV. The key families are §19's six, iid. A member is excluded if its best LLR ≤ −10. The vectorised
LLR equals a brute-force `stats.unigram_llr` on non-identity members (`test_best_llr_equals_brute_force`). The
identity member reproduces C13: −214.35 (digits), −19.48 (hex), −14.27 (letters), −121.67 (English Latin)
(`test_identity_member_reproduces_c13`).

**Error bound.** For the true member at its true mode and offset, P(LLR ≤ −10) ≤ e^−10 (Markov on the reverse
likelihood ratio). The best over 87 can only be higher, and at most one member is true. So the chance of excluding the
true cipher is ≤ e^−10 ≈ 4.5 × 10⁻⁵, **whatever the family size**.

| Gate (synthetic, word-shuffled solved plaintext, 12,956 runes, keep 0.19) | Declared | Observed |
|---|---|---|
| G1 calibration: 50 own-member ciphers per family (random member, mode, offset) | none excluded, else void | 0 / 300; worst +4.83 (letters A–Z), others ≥ +36.97 |
| G2 power: member testable if excluded on ≥ 18 / 20 flat-key ciphers | — | 100 % (English ×3, digits), 312,810 (hex), 41,792 = 13.3 % (letters A–Z) |

**Result (C19).** LP2, pooled counts of segments 7–15:

| Key family | Excluded (of 314,432) | Not excluded: testable / untestable | Best member |
|---|---|---|---|
| English as runes | **all** | 0 / 0 | −27.88 |
| English as prime values mod 29 | **all** | 0 / 0 | −39.25 |
| English as Latin letters A–Z | **all** | 0 / 0 | −32.65 |
| decimal digits | **all** | 0 / 0 | −51.04 |
| hex digits | 314,001 | 135 / 296 | −1.18 |
| uniform letters A–Z | 103,864 (33.0 %) | 10,197 / 200,371 | +6.51 |

No member in any family reaches the +10 lead line. Pinned by `test_lp2_exclusions_recompute`, `test_gates_passed` and
`test_recorded_survivors`. The 10,332 testable survivors are listed in the TSV.

**A declared expectation that failed.** The plan expected every testable member to be excluded. That was naive.
"Testable" means excluded on ≥ 18 / 20 flat ciphers, not on all of them, and the members' scores are strongly
correlated, so a single dataset can spare many at once. A descriptive comparison (run after the result, not part of
any verdict) puts LP2 inside the range of the 20 flat-key ciphers. Hex: LP2 excludes 99.86 % of members, and 9 / 20
flat ciphers exclude at least as many. Letters A–Z: 33.0 %, against a flat range of 22.9–93.8 % (median 43.6 %),
with 15 / 20 at or above. LP2 behaves like a flat cipher here. Its survivors are what any flat cipher leaves,
not members that fit.

**Reading.** Under every Quagmire built from the declared LP keywords (any combination of K, K⁻¹ and the straight
alphabet in the three roles, any mode and offset), the key is not English text in any of three forms and not
decimal digits. Hex is excluded for all but 431 members. That extends C10 and C13 from random alphabets (C18) to the
named ones exactly, member by member. For uniform A–Z keys, a third of the keyword Quagmires are excluded. Most of
the rest cannot be tested from 12,956 runes, because a 26-value key leaves λ ≈ 43 in the marginal, near LP2's own
limit. That is an information limit of the unigram marginal, which is the only key-free handle an iid key leaves.

**What this does not cover.** Other keywords and other keyed-alphabet constructions: continuing after the keyword's
last letter, columnar mixing, 26-letter Latin alphabets. Per-section alphabets. Keys with dependent values, and
named key streams in step (`detect.log_lr` with a named key and named alphabets). Near-flat keys (V_eff ≳ 30), which
are invisible to any marginal statistic under any alphabets.

## 21. The long byte keys as random tabulae, in step (2026-10-01, TODO stage W)

Declared in `TODO.md` and committed (`106c634`, citation fix `8af4b7e`) before the runner existed; the
runner was committed (`c88b443`) before the full run. Run:
`python -m tools.run_stage_w` (34 minutes on 8 workers), rows in [`stage_w_candidates.tsv`](stage_w_candidates.tsv)
and [`stage_w_controls.tsv`](stage_w_controls.tsv). Tests: `tests/test_stage_w.py`.

**The question.** C16 leaves random tabulae open when the key has more than ~150 effective classes. On disk, the
named sources of that kind longer than C9's 1,000-lag reach are five raw byte streams (256 classes): the hint (3,368 B),
the hint reversed, and the three OutGuess payloads `page_17.bin`, `page_21.bin`, `page_43.bin` (58,152 B each).
`folly_hint.txt` is byte-identical to the hint and `folly_rev_hint.txt` is its reverse; `page_00` (991 bytes), `page_08`
(150) and the grid (256) are within C9 in step. Model: c_i = σ_{k_{t+i}}(p_i), an independent random σ_v per byte
value, any start phase t, re-keying by a fresh draw that keeps the key in step.

**Why stage S didn't settle it.** Stage S scored this exact subfamily with the same detector, but its run is void
(§17), because the uneven random-σ ciphers it used as negatives were never nulls. Its LP2 numbers were already
seen, so the declaration fixed them in advance. All 50 reproduce exactly (`test_lp2_decodes_equal_stage_s`). What
decides the verdict is the new control set, run at each alignment's exact length: 5 positives (random σ per byte
value, in step, keep 0.19) and 5 **flat negatives** (an additive cipher under a uniform random key, keep 0.19, scored
against the named key) per cell, plus a shuffled-key null on LP2 for each key.

**Result.** Not void: the worst flat negative scores +0.64 and every LP2 null is ≤ −876.6. No decode passes (best +0.84).

| Alignment | Runes | Positives (all 5 keys) | Worst flat negative | LP2 decodes | Verdict |
|---|---|---|---|---|---|
| 7–15 continuous | 12,956 | +1,634.3 … +1,775.3 | −875.3 | −938.9 … −894.0 | **excluded, all 5** |
| 15 | 3,316 | +125.8 … +174.7 | −61.7 | −85.4 … −72.7 | **excluded, all 5** |
| 11 | 1,894 | +21.3 … +65.5 | −14.5 | −25.1 … −17.3 | **excluded** for `page_21.bin`, `page_43.bin`; untestable for the other three (a positive at 21.3–29.1) |
| 9, 13, 14 | 1,524–1,729 | +14.1 … +55.3 | −3.96 | −21.0 … −4.9 | untestable |
| 7, 8, 12 | 729–1,145 | −4.8 … +25.9 | +0.64 | −6.4 … +0.84 | untestable |
| 10 | 9 | ≈ 0 | +0.01 | ≈ 0 | untestable |

Pinned by `test_recorded_headline` and `test_verdicts_follow_the_declared_rules`. The rule function is checked on
synthetic rows by `test_rules_on_synthetic_rows`.

**Reading.** If LP2 used a secret tabula of 256 random alphabets selected by the hint's or a payload's bytes, with the
key in step and one start phase for the whole of LP2, the in-step coincidence structure would score above +1,600. LP2
scores about −900, the same as a flat cipher. The same holds for section 15 on its own, from any phase. With C16, this
closes the random-tabula question for every named key source on disk, **in step**.

**What this does not cover.** Desync: 1 % desync removes this detector's power (`test_one_percent_desync_kills_the_signal`),
so a key that slips, or a re-key rule that consumes key values, is not excluded here (C14 excludes only skip-next).
Sections 7–10 and 12–14 (and 11 for three keys) on their own phases are untestable at their lengths. Byte keys that are
not on disk, other mappings of these bytes (the mod-29 and rejection mappings are C16), and structured, non-random
tabulae (Latin-square: C17–C19) are also not covered.

## 22. What the grid's 256 bytes allow, for every key at once (2026-10-01, TODO stage X)

Declared in `TODO.md` and committed (`225ff30`) before the runner existed. Run: `python -m tools.run_stage_x`
(2 minutes), rows in [`stage_x_periodic.tsv`](stage_x_periodic.tsv) and [`stage_x_other.tsv`](stage_x_other.tsv).
Tests: `tests/test_stage_x.py`.

**The question.** §12–§13 tried named keys on the grid. This stage asks which whole cipher families the bytes rule
out by themselves, as C16 did for LP2. Two readings: R, the printed order (`keys.grid_bytes`), and C, column-major over
the 32 × 8 grid (scans 66/67/68 hold 10/13/9 rows of 8 cells).

**X1: the bytes look uniform.** All seven statistics fall inside the iid-uniform range (100,000 draws; non-uniform
needed a two-sided p < 0.0014): 161 distinct values (null mean 162.0, p 0.92), χ² 254.0 over 256 bins (p 1),
1,017 ones in 2,048 bits (p 0.78), nibble χ² 14.6 and 18.8 (p 0.96, 0.45), and adjacent equal bytes 0 in R and 3 in C
(p 0.74, 0.16).

**X2: no periodic byte substitution of a structured plaintext.** Model: c_i = σ_{i mod p}(m_i), with any byte bijections
σ. That covers repeating-key XOR, b ± k mod 256 under every key of length p, any per-column substitution, and, at p = 1,
any monoalphabetic substitution combined with any transposition. σ preserves the coincident pairs within each residue
class mod p (`test_coincidences_ignore_any_per_column_bijection`), so plaintext windows serve as controls for all keys at
once. Excluded means the grid's count is below the 0.1 % quantile of the class's controls.

| Plaintext class (controls) | R: every p excluded up to | C: every p excluded up to | Cells excluded (of 128 per reading) |
|---|---|---|---|
| EN: English ASCII (9,024 Emerson windows) | 102 | 112 | R 121, C 120 |
| RUNES: LP rune indices 0–28 (2,646 windows of the solved plaintext) | 102 | 118 | R 123, C 124 |
| HEX: lowercase hex text (10,000 random) | 102 | 122 | R 123, C 124 |
| B64: base64 text (10,000 random) | 22 | 28 | R 39, C 39 |

For scale: at p = 64 the grid has 1 coincident pair in R and 0 in C, against a uniform mean of 1.5. The 0.1 % control
quantile is 8 (R) and 5 (C) for EN, and 11 for HEX. No cell shows excess structure: the smallest upper-tail p over the
256 (reading, period) cells is 0.0031, against a pass mark below 10⁻⁵. Pinned by `test_stage_x_tsv_matches_the_grid`,
`test_stage_x_no_periodic_structure` and `test_stage_x_exclusion_ranges`.

**X3: not an RSA-2048 modulus and not a prime.** Read as a 2,048-bit integer, every reading has a small factor.
R big-endian is even (2, 3, 7, 13, 29, 179), R little-endian has 2,047 bits (3, 7, 11), C big-endian is even (2, 3, 7, 19),
and C little-endian has 2,047 bits (3, 7, 13, 61, …). None is prime. The two R readings were factored before the
declaration and disclosed there. Cicada's key 7A35090F is RSA-4096, so the grid cannot be a raw signature by it either.
Pinned by `test_stage_x_grid_is_not_an_rsa_modulus`.

**X4: not a compressed stream or a known file.** None of zlib raw deflate, zlib, gzip, bz2 or lzma reaches end-of-stream
on R, C or their reversals (20 decodes). The chance rates on uniform blocks are 0.55 % for raw deflate and 0 for the
others. Stage N's signature list matches none of the four unkeyed readings. Pinned by `test_stage_x_uniform_and_no_stream`.

**Not evidence.** No byte repeats within any of the 32 printed rows (C at p = 32: 0 pairs against a mean of 3.5, P ≈ 0.03).
The declared rules were one-sided, and among 256 cells a 3 % lower tail is expected.

**Reading.** The grid is consistent with 256 uniform random bytes. Every simple way of hiding text in it fails:
substitution or transposition of English, rune indices or hex, and a repeating key of any period up to 102. It is not a
modulus, prime, compressed stream or known file header. What remains: the output of a modern cipher (needs a key), a
hash or random data, an RSA ciphertext under an unknown modulus, a key with period above ~100 or aperiodic (OTP), or a
plaintext that is itself near-uniform, such as compressed data under a key or base64 at periods above 22. This is the
grid-side counterpart of LP2's "OTP-class" verdict.

**What this does not cover.** Other 2-D readings (diagonals, spirals, boustrophedon), aperiodic or running byte keys,
and periods above 128. Plaintext classes other than the four (decimal and base-60 text fall between HEX and B64, so
short periods are covered).

## 23. The grid under every long byte source on disk, at every offset (2026-10-01, TODO stage Y)

Declared in `TODO.md` and committed (`edd9c53`) before the runner existed. Run: `python -m tools.run_stage_y`
(2 minutes), rows in [`stage_y_results.tsv`](stage_y_results.tsv) and [`stage_y_controls.tsv`](stage_y_controls.tsv).
Tests: `tests/test_stage_y.py`.

**The question.** §22 left aperiodic and running byte keys open for the grid. Stage N tried only repeating keys of
≤ 64 bytes and prime streams, and stages R and W ran the long byte sources against LP2, not against the grid. Here each
long byte source on disk is a running key on the grid, in step, from every cyclic phase.

**Design.** Six sources: `page_17.bin`, `page_21.bin` and `page_43.bin` (58,152 bytes each), the wisdom/folly hint
(3,368), the `page_00` hex (991) and the 2014 second-onion hex (256 bytes, the grid's exact length). Four readings (R,
R reversed, C, C reversed, as in §22) and four operations, m = g ⊕ k, g − k, g + k and k − g mod 256. In total that is
179,071 phases × 16 = **2,865,136 trials**. The statistic is D, the number of distinct byte values in m. Every
structured plaintext has low D: English ASCII 27–36 in the controls, rune indices ≤ 29, hex 16, base64 about 63. For a fixed
key, an unrelated grid makes m uniform, so the null is exact: P(D ≤ d) = C(256, d) · S(256, d) · d! / 256²⁵⁶
(`test_null_cdf_is_exact`). **PASS** means D ≤ 120: 3.79 × 10⁻¹⁷ per trial, 1.1 × 10⁻¹⁰ over the family.

**Controls: the run is valid.** For each source, one planted window per class (EN, RUNES, HEX, B64) at a seeded phase,
reading and operation was recovered at its planted cell: 24 of 24, with D from 16 to 64. Three uniform random grids
through the full search gave no pass (minimum D 136), and their mean D was 162.002 against the declared 162.0 ± 0.5.
Pinned by `test_stage_y_run_was_valid`.

**Result: nothing passes, and every cell is excluded.** All 96 (source, reading, operation) cells are excluded for every
plaintext class with D ≤ 120. The lowest D over all trials is **139** (`page_43.bin`, R, at phase 43,059 under g ⊕ k and
10,759 under g − k). The per-cell minima run from 139 to 150, and the expected number of null trials at or below each
cell's minimum runs from 0.02 to 10.5, which is the null's own spread. No cell sits in the lower tail. The 256-byte
second-onion hex, the one source of matching length, gives minima of 146–150. Pinned by
`test_stage_y_tsv_matches_the_grid` (recomputes every row for `page_43.bin`, `page_00` and the onion hex) and
`test_stage_y_nothing_passes`.

**Erratum in the declaration.** The declared null expectation, "the per-source minimum of D about 131–136", was an
arithmetic slip. The exact 1-in-N quantile is about 140–141 for one 58,152-phase cell and about 136–137 for the whole
family. The negatives (136–145) and the real grid (139–150) both match the corrected figure. The rule (D ≤ 120) did not
depend on it.

**Redundancy, disclosed.** k − g = −(g − k) mod 256 is a byte bijection, so those two operations always give the same D
(`test_search_finds_a_plant_and_only_at_its_phase`). The effective family is 12 of the 16 combinations. Counting all 16
leaves the family-wise bound conservative.

**Reading.** None of the long byte sources on disk is a running key that turns the grid into text, rune indices, hex,
decimal or base64, by XOR, addition, subtraction or Beaufort, from any phase, in row or column order, forwards or
backwards. The long byte material on disk is now excluded on both sides: as a key for LP2 (§16, §21) and as a running
key for the grid. The short sources are covered for the grid only through §22's periodic result, so a base64 plaintext
under one of the 32-byte onion cookies (period 32 > 22, and not in stage N) is still open.

**What this does not cover.** A key that slips (desync), sources not on disk (OutGuess output of scans the repo does not
hold), other 2-D readings, and high-entropy plaintexts that D cannot see: compressed or encrypted data under a running
key. File signatures were deliberately left out. Stage N's PGP header check passes 0.02 % of random blocks, which would
be about 570 false hits here.

## 24. Word and block codebooks: equal plaintext units would repeat (2026-10-01, TODO stage Z)

Declared in `TODO.md` (`be4a200`, with its paths unquoted in `3015705`) before the runner existed. The positive bound was
amended before LP2 was scored, and the runner and tests were committed with that amendment (`5298559`). Run:
`python -m tools.run_stage_z` (about 15 minutes). Rows are in [`stage_z_results.tsv`](stage_z_results.tsv) and
[`stage_z_controls.tsv`](stage_z_controls.tsv). Tests: `tests/test_stage_z.py`.

**The question.** Every earlier stage tested a key stream, a tabula keyed per position, or ciphertext feedback. A cipher
whose output for a local plaintext unit depends only on that unit is none of these, and C1–C19 do not cover it:
- A key that restarts at every word is not periodic in the global position, so C9 misses it.
- A fixed block table is not a stream, so C4, C10 and C13 do not apply.
- C15 is the n = 1 case only.

Any such cipher sends equal units to equal cipher units, so it keeps the plaintext's **repeat count** K (pairs of equal
units) whatever its table is. That gives one key-free test for every table at once.

**Design.** 72 cells:
- **Zw (word-deterministic):** cipher word = T(plaintext word), for any injective T. This covers a key restarting at
  each word, word-length keys, per-word transposition plus substitution, and word codebooks. K counts pairs of equal
  words of ≥ 2 runes, within each section (Zw-sec) and across LP2 (Zw-all). LP2 has 2,896 rune words.
- **Zb (block-deterministic, ECB):** aligned n-rune blocks pass through a fixed bijection of Z₂₉ⁿ. This covers Hill
  ciphers and polygraphic codebooks for n = 2–8. Mode "sec" aligns blocks at offset a from each section start and counts
  pairs within each section. Mode "cont" reads segments 7–15 as one stream at offset a. Every offset a = 0…n − 1 is a
  cell.

The anti-doublet rule follows every cipher: a would-be doublet is re-drawn with probability 0.81.

**Null and controls.**
- **Null:** 1,000 flat draws in LP2's exact section and word lengths, under the same rule.
- **Positive controls:** per cell, 200 draws from each of two sources. (E) is contiguous Emerson windows and (L) is
  the solved LP words in random order. Each is cut to LP2's section sizes, enciphered with a fresh random injective
  table at the cell's unit and alignment, then given the rule.
- **Test cell:** a cell is testable if, for both sources, every draw and the bound exp(m − 5s) − 1 on ln(K + 1) exceed
  the null's maximum.
- **Exclusion:** a cell is excluded if LP2's K is below both bounds.
- **PASS:** K above the null maximum and z ≥ 6 against the null.

**The amendment, disclosed.** The declared bound was μ − 5σ. The `--quick` run, which scores no LP2 runes, showed that
the positive counts are right-skewed: a few Emerson windows give several times the median. That skew drove the normal
bound negative where every draw sat far above the null (Zw-sec, E: −280). The log-scale bound replaced it before LP2 was
scored. Nothing else changed.

**Validity: the run is valid.** For all 18 Zb cells with n ≤ 4, the null mean lies within 3 s.e. of the analytic
E[K] = Σ C(B, 2) · P(two windows equal). The rule makes the rune stream a symmetric Markov chain with
P(c_i = c_{i−1}) = (0.19 + 0.81/29)/29, so that probability is exact (`test_p_equal_is_uniform_without_the_rule_and_sums_like_a_chain`).
The Zw cells agree as well (19.98 vs 19.93, and 132.47 vs 132.94). Any injective table preserves K exactly when the rule
is off (`test_tables_preserve_K_exactly_without_the_rule`).

**Result: nothing passes. LP2 repeats at the flat-null level in all 72 cells (|z| ≤ 1.38).**

| Cell | K_LP2 | Null mean (max) | Positives E / L, mean | Lower bound E / L | Verdict |
|---|---|---|---|---|---|
| Zw-sec | 25 | 19.98 (35) | 7,861 / 8,730 | 3,433 / 5,515 | excluded |
| Zw-all | 123 | 132.47 (176) | 49,655 / 61,084 | 20,522 / 45,223 | excluded |
| Zb n = 2, sec, a = 0 | 3,782 | 3,837 (4,058) | 18,637 / 18,978 | 15,375 / 17,090 | excluded |
| Zb n = 3, sec, a = 0 | 71 | 60.09 (86) | 1,362 / 1,652 | 541 / 1,265 | excluded |
| Zb n = 4, sec, a = 0 | 0 | 1.21 (7) | 230 / 295 | 25.3 / 190 | excluded |
| Zb n = 5, cont, a = 0 | 1 | 0.20 (3) | 382 / 646 | 5.33 / 408 | excluded |
| Zb n = 6, cont, a = 0 | 0 | 0.008 (1) | 224 / 243 | −0.59 / 123 | untestable |

The other offsets match these rows (TSV). By block length:
- **n = 2, 3, 4:** excluded at every offset in both modes (4, 6 and 8 cells).
- **n = 5:** excluded in the continuous stream at all five offsets, and in "sec" mode at offset 2 only. The other four
  sec offsets are untestable: Emerson's bound falls below the null maximum.
- **n = 6, 7, 8:** untestable.

The bound is conservative at n = 6. Every Emerson draw there has K ≥ 22 against a null maximum of 1, but skewed
draws give a log-scale sd that pushes exp(m − 5s) − 1 below zero. The verdict follows the declared rule.

**Reading.** In LP2, equal plaintext words do not become equal cipher words, and equal aligned blocks of 2–4 runes do not
become equal cipher blocks. This holds at any alignment, whether the blocks restart at each section or run on through
LP2. Therefore:
- **Excluded:** a key that restarts at every word, every word codebook, the digraphic ciphers the ledger excluded, and
  Hill ciphers of size 2–4 (5 in the continuous stream).
- **Prediction met:** LP2 is OTP-class, and every testable cell is excluded.
- **The key changes along the text:** whatever enciphers LP2 depends on position, not only on the local plaintext.

**What this does not cover.**
- A codebook with homophones, where several cipher strings are chosen at random for one unit.
- Blocks that restart at lines, pages or paragraphs.
- A word- or block-deterministic layer under a stream key: that is the additive family, and C4–C19 constrain its sum.
- Blocks of 6 or more runes.
- Word boundaries that differ between plaintext and ciphertext. The test assumes LP2's word divisions are the
  plaintext's, as they are in every solved section.

## 25. Keyless sliding-context ciphers: equal plaintext windows would repeat (2026-10-12, TODO stage AA)

Declared in `TODO.md` (`5364609`) before the runner existed. The runner was committed unchanged before LP2 was scored
(`eacdc01`). Run: `python -m tools.run_stage_aa` (about 15 minutes). Rows are in [`stage_aa_results.tsv`](stage_aa_results.tsv),
[`stage_aa_verdicts.tsv`](stage_aa_verdicts.tsv) and [`stage_aa_controls.tsv`](stage_aa_controls.tsv). The verdicts TSV
was added to the declared outputs while the runner was written; it only tabulates the declared rule. Tests:
`tests/test_stage_aa.py`.

**The question.** Stage Z (§24) tested ciphers that act on aligned blocks or whole words. This stage tests ciphers that
act at *every* position from a short plaintext window: c_i = F(p_{i−a}, …, p_{i+b}), with context width w = a + b, F any
fixed table, and no key, no position dependence and no ciphertext feedback. Examples:
- an alphabet chosen by the previous plaintext rune or a 2-rune context (attack catalog row 12, open until now);
- plaintext autokey with arbitrary tables at any lag up to w (C10 and C11 cover additive autokey only, and C18
  covers Quagmire autokey only under random alphabets);
- any sliding polygraphic transform.

C16 covers such tables only when they are random. Any such cipher sends equal plaintext windows of n + w runes to
equal cipher n-grams wherever they occur, so it keeps the plaintext's repeat count whatever F is
(`test_equal_plaintext_windows_give_equal_cipher_ngrams`).

**Design.**
- **Statistic:** K_n is the number of pairs (i, j) with j − i ≥ n of equal cipher n-grams over all sliding windows,
  for n = 3…7. Mode "sec" counts pairs within each section, and the context restarts at each section start. Mode
  "cont" reads segments 7–15 as one stream. That makes 10 statistic cells, each scored once.
- **Null:** 1,000 flat draws in LP2's section sizes, with stage Z's anti-doublet rule.
- **Positive controls:** for each (mode, w = 0…12), 200 draws from each of stage Z's two sources, (E) contiguous
  Emerson and (L) solved-LP words in random order. Each draw is enciphered with a fresh random permutation for every
  distinct w-rune context, then given the rule.
- **Verdict:** a (n, mode, w) cell excludes w if both sources' log-scale bound exp(m − 5s) − 1 and every draw exceed
  the null maximum, and LP2 is below both bounds. A width is excluded if any n excludes it.

**Validity: the run is valid.** For n ≤ 5 every null mean lies within 3 s.e. of the analytic
E[K_n] = (separated pairs) × p_equal(n). For example, K_3 cont is 3,589.97 against 3,590.75, and K_4 cont is 126.33
against 126.49.

**Result: nothing passes. LP2 repeats at the flat-null level in all 10 statistic cells (|z| ≤ 1.26).**

| n | K_LP2 sec (null mean, max) | K_LP2 cont (null mean, max) |
|---|---|---|
| 3 | 533 (539.29, 612) | 3,580 (3,589.97, 3,776) |
| 4 | 24 (18.86, 35) | 129 (126.33, 164) |
| 5 | 2 (0.74, 5) | 6 (4.55, 13) |
| 6 | 0 (0.03, 2) | 1 (0.15, 3) |
| 7 | 0 (0.00, 0) | 0 (0.005, 1) |

| Mode | Excluded widths | Untestable widths |
|---|---|---|
| sec | w = 0, 1 (by every n), 2 (by n = 7) | 3–12 |
| cont | w = 0 (by every n), 1 (by n = 4, 5, 6) | 2–12 |

**A declared expectation failed.** The plan expected exclusions "up to about w = 4–7". The declared bound reaches
w = 2 (sec) and w = 1 (cont). The cause is Emerson's right tail. A few contiguous windows hold repeated passages and
give up to 20 times the median count. That widens the log-scale sd, so the 5σ bound falls to the null level. For
example, at cont w = 2 and n = 5, Emerson's bound is 4.62 against a null maximum of 13, yet its smallest draw is 543.

**Observation, not a verdict.** Every one of the 400 positive draws clears both LP2's count and the null maximum at
some n for every w ≤ 7, in both modes. The smallest draws at w = 7 are 6 and 10 (sec, n = 5, bar 5), and 16 and 63
(cont, n = 5, bar 13). No draw clears it at w ≥ 8. A bound built from the lower tail would therefore reach about
w = 5–7, but it would be a new declared rule with its own false-exclusion bound, and it was not run here.

**Reading.**
- **C21:** LP2 is not a keyless cipher in which each cipher rune depends only on a window of at most 3 consecutive
  plaintext runes around it (w ≤ 2, with the context restarting at sections), or at most 2 in the continuous stream
  (w ≤ 1).
- That closes catalog row 12 for a one-rune plaintext context (two runes per section), and plaintext autokey with
  arbitrary tables at lag 1 (lag 2 per section).
- Together with C20, the cipher's output is not a fixed function of local plaintext, whether aligned or sliding. Some
  state that changes along the text (a key) is needed at every position, as the OTP-class verdict says.

**What this does not cover.**
- Contexts of 3 or more runes (2 or more in the continuous stream). This is untestable by the declared bound, though
  the observation above suggests a lower-tail bound would reach further.
- Any key on top of the context cipher. That is the open space.
- Contexts that mix plaintext and ciphertext. Pure ciphertext selection is C12.
- Tables that also depend on position.
- Homophonic (random) choices.

## 26. No key restarts at a section, paragraph, clause, line or page (2026-10-12, TODO stage AB)

Declared in `TODO.md` (`78f7c37`) before any code existed. The unit map (`Corpus.rune_units`) and the runner were committed
before LP2 was scored (`a2512ca`). Run: `python -m tools.run_stage_ab` (about 15 seconds). Rows are in
[`stage_ab_results.tsv`](stage_ab_results.tsv) and [`stage_ab_controls.tsv`](stage_ab_controls.tsv). Tests:
`tests/test_stage_ab.py`, and `test_rune_units_reproduce_the_runes_and_word_fields` for the unit map.

**The question.** Does the key, or the alphabet σ_t, start again at the first rune of every section, paragraph, clause,
written line or page? This is the hand scheme of one pad sheet reused for every page or line. It also covers "keys shared
between sections", which tracker §4.1 had only from the community ledger. C9 cannot see it, because unit lengths vary
(lines 22–26 runes, pages 263–277). C20 covers restarts at every word only.

Under such a key, two units agree at in-unit position t exactly when their plaintexts do, whatever the alphabets are.
The test is therefore label-free: additive, Quagmire and any tabula alike.

**Design.**
- **Statistic:** K_u = Σ_t Σ_v C(m_{t,v}, 2), the pairs of units of type u that carry the same rune at the same in-unit
  position.
- **Units,** read at rune level because rune words wrap across lines and pages: 9 sections, 15 paragraphs, 168 clauses,
  594 lines and 55 pages.
- **Null:** 1,000 flat draws with stage Z's anti-doublet rule. Analytic mean Σ_t C(m_t, 2)/29.
- **Positive controls:** 200 Emerson and 200 shuffled solved-LP streams per unit type, each enciphered with a fresh
  random alphabet per in-unit position, shared by every unit, then given the rule.
- **Rule:** stage Z's log-scale 5σ bound.

**Validity: the run is valid.** Every null mean lies within 3 s.e. of the analytic mean. For example, lines give
125,456.66 against 125,467.66 (s.e. 11.1). A 50-draw `--quick` run had shown lines 2.1 s.e. off. A 400-draw check of the
null alone, without LP2, gave 0.7 s.e. with the rule, so it was chance. The runner was not changed.

**Result: nothing passes. All five unit types are excluded (prediction met).**

| Unit | Units | K_LP2 | Null mean ± sd (max) | Positives E / L, mean (min) | Lower bound E / L | z |
|---|---|---|---|---|---|---|
| section | 9 | 1,125 | 1,145.5 ± 33.9 (1,278) | 2,013 / 2,016 (1,874 / 1,889) | 1,755 / 1,804 | −0.60 |
| paragraph | 15 | 1,484 | 1,525.3 ± 38.3 (1,642) | 2,676 / 2,691 (2,482 / 2,522) | 2,365 / 2,435 | −1.08 |
| clause | 168 | 20,028 | 19,873.7 ± 140.7 (20,430) | 34,903 / 35,036 (33,892 / 34,233) | 32,271 / 33,743 | 1.10 |
| line | 594 | 126,508 | 125,456.7 ± 352.5 (126,575) | 220,263 / 221,020 (214,699 / 217,972) | 203,912 / 216,067 | 2.98 |
| page | 55 | 10,751 | 10,726.0 ± 100.5 (11,028) | 18,830 / 18,920 (18,249 / 18,509) | 17,307 / 18,159 | 0.25 |

**The line cell, disclosed.** LP2's line count is the largest deviation: z = 2.98, one-sided normal p ≈ 0.0014, or about
0.007 over the 5 cells. It is below the null's own maximum of 1,000 draws and far below the PASS line. The excess is
about 1,050 agreements, roughly 1 % of what a line-restart key adds (≈ 95,000). So it is not a restarting key. It is
recorded and not interpreted. Any reading of it, such as localising it by page or by gap between lines, would need its
own declared test.

**Reading.**
- **C22:** the key, or the alphabet sequence, does not restart at sections, paragraphs, clauses, written lines or pages.
  This holds under any alphabets, with the key in step.
- Together with C20 (words) and C9 (global periods), no written unit of the book resets the key.
- The ledger's "keys shared between sections" is now test-backed, for straight and mixed alphabets alike.

**What this does not cover.**
- A restart with a per-unit shift (c = σ_t(p) + a_unit). That breaks agreement but keeps the shape of the differences.
- Restarts counted from a unit's end.
- Restarts every k-th unit only.
- A drifting key (C14 already excludes the one drifting rule proposed so far).
- Key reuse at a free offset, and periods over 1,000 (open, findings §8 covers lags ≤ 1000).

## 27. No reused key at any lag: periods 11–11,781, including 1033, 1729 and 3301 (2026-10-12, TODO stage AC)

Declared in `TODO.md` (`b2f22d9`) before the runner existed. One relation, "sumrev", was added before LP2 was scored,
and the runner was committed with it (`a11ec86`). Run: `python -m tools.run_stage_ac` (about 20 minutes on 4 cores).
Rows are in [`stage_ac_lags.tsv`](stage_ac_lags.tsv) (one per lag), [`stage_ac_top.tsv`](stage_ac_top.tsv) (the 20 best
cells per statistic) and [`stage_ac_controls.tsv`](stage_ac_controls.tsv). Tests: `tests/test_stage_ac.py`.

**The question.** C9 scans lags 11–1000 within sections only. That left three things open:
- a periodic key with a longer period, such as 1033, 1729 or 3301 (`lore.md` had listed 3301 / 1033 as excluded, wrongly);
- a key used continuously across section boundaries at a long lag;
- one stretch of key used twice anywhere in LP2, forwards or backwards: a two-time pad inside the book.

If positions i < j share a key value up to a relation, the cipher pair carries the plaintext pair's law:
- **diff:** k_j = k_i + a, so c_j − c_i = p_j − p_i + a.
- **sum:** k_j = a − k_i, so c_j + c_i = p_j + p_i + a.
- **sumrev:** the same under Beaufort, which reflects the sum law. This was the amendment.

**Design.** LP2 is read as one 12,956-rune stream. The score is s = ln(29 r(x)) per pair, with r the law under the
LP-English unigram, so E[e^s] = 1 under a flat cipher.
- **F(L, rel, a)** sums s over the whole diagonal j = i + L: a periodic key, for L = 11…12,945 (12,935 lags, 1,125,345 hypotheses; the declaration's 1,126,215 miscounted the lags, erratum noted in stage AD).
- **S** is the best contiguous segment on every forward diagonal and every reverse anti-diagonal i + j = σ: one reused
  stretch, read either way.
- **PASS** iff F ≥ 30 or S ≥ 30. **Excluded** iff F ≤ −10, on lags the controls trust.

**Validity: the run is valid.** Four flat null streams with the anti-doublet rule, scanned in full, give max F 6.91–10.15
and max S 18.33–20.39. That is the ln(number of tests) level the Ville bound predicts.

**Controls.** Ten draws per source and relation at each period, and 25 per cell for reused stretches.

| Period P | min F | draws ≥ 30 | | Reused stretch M | min S | draws ≥ 30 |
|---|---|---|---|---|---|---|
| 1033 | 198.2 | 60 / 60 | | 500 | 4.2 | 0 / 300 |
| 3301 | 161.6 | 60 / 60 | | 1000 | 9.4 | 71 / 300 |
| 7000 | 72.7 | 60 / 60 | | 1500 | 14.2 | 240 / 300 |
| 10000 | 33.9 | 60 / 60 | | 2000 | 18.4 | 281 / 300 |
| 11500 | 14.3 | 41 / 60 | | 2500 | 22.5 | 298 / 300 |
| 12500 | −0.5 | 0 / 60 | | 3000 | 34.2 | 300 / 300 |

So **P_max = 12,500**: every periodic draw up to there scores F > −10, and the exclusion rule is trusted on every lag up
to it. **M_min = 3,000**: every reuse draw of 3,000 runes clears 30, in both directions and all relations.

**Result: nothing passes.** LP2's best F is 7.05, at lag 12,800 over just 156 pairs. Its best S is 19.86 forward and
18.23 reverse. All three sit inside the nulls' range.

**Exclusions.**
- 1,081,691 of the 1,086,630 hypotheses with L ≤ 12,500 score F ≤ −10.
- **Plain periodic keys (diff, a = 0) are excluded for every period from 11 to 11,781.** Above that, 78 of the 719
  periods up to 12,500 stay open, because they have too few pairs.
- **The named periods are excluded under every relation and shift:** 1033 (F ≤ −238), 1729 (≤ −219) and 3301 (≤ −193).

**Reading.**
- **C23:** the key is not periodic at any period from 11 to 11,781 in the continuous stream. This includes keys that
  shift or reflect by a constant each period (progressive or alternating), under all three conventions.
- No stretch of ≥ 3,000 runes is reused, forwards or backwards, at power ≥ 0.97 per cell (300 of 300 draws found). That
  is weaker than a 5σ bound and stated as such. Shorter stretches are not covered: half of the 1,000-rune reuses go unseen.
- C9 extends from period 1000 to 11,781, now across section boundaries too. The 3301 / 1033 motif is closed as a period.

**What this does not cover.**
- Mixed alphabets (Quagmire or tabulae). The scores use labels, and a label-free version needs coincidences, a weaker test.
- A drifting key.
- Reused stretches shorter than ~3,000 runes.
- A key stretch shared with text outside LP2.
- Periods above 11,781.

## 28. LP2's own ciphertext is not the key, at any lag, forwards or backwards (2026-10-12, TODO stage AD)

Declared in `TODO.md` (`03dad0b`) before the runner existed. The runner was committed before LP2 was scored (`1b0007a`).
Run: `python -m tools.run_stage_ad` (about 25 minutes on 4 cores). Rows are in [`stage_ad_lags.tsv`](stage_ad_lags.tsv),
[`stage_ad_top.tsv`](stage_ad_top.tsv) and [`stage_ad_controls.tsv`](stage_ad_controls.tsv). Tests:
`tests/test_stage_ad.py`.

**The question.** C11 (ciphertext autokey) and C12 (alphabet chosen by c_{i−L}) stop at lag 1000, read forwards. This
stage asks whether any rune of LP2 is another rune's plaintext under a third rune of LP2's own ciphertext as the key:
- at any lag (the previous section's ciphertext as the next one's pad);
- read backwards;
- for a single reused stretch.

The four relations (diff, diffrev, sum, sumrev) with 29 shifts cover c = p ± f(c_i) and Beaufort. They also cover the
later rune keying the earlier one. Each pair is scored by `detect.emission_ratios` of the implied plaintext, so
E[e^s] = 1 under a flat cipher. That carries 0.312 nats per pair, 12 times stage AC's.

**Design.** Stage AC's, with the plaintext law in place of the difference law. F covers the whole forward diagonal,
an autokey at lag L = 11…12,945 (12,935 lags × 116 = 1,500,460 hypotheses). S is the best segment on every forward and
reverse diagonal.

**Validity: the run is valid.** Four full null scans give max F 5.32–7.18 and max S 20.89–23.26.

**Controls.**
- **Whole-stream autokey:** every draw scores F ≥ 40.7 up to L = 12,800, and ≥ 12.1 at 12,900. So P_max = 12,900.
- **Reused ciphertext stretches:** all 400 draws are found at 200 runes (minimum S 49.5), and 366 of 400 at 100 runes.
  So M_min = 200.

**Result: nothing passes.** LP2's best F is 5.30, at lag 12,942 over 14 pairs. Its best S is 22.49 forward and 23.16
reverse. The reverse value sits just under the null maximum of 23.26: noise.

**Exclusions.**
- **Every hypothesis at every lag from 11 to 12,863 has F ≤ −10:** all 116 relation-shift pairs, 1,495,197 of the
  1,495,240 with L ≤ 12,900. The 43 open cells all lie at L ≥ 12,864, with fewer than 93 pairs.
- At the named lags the best F is −4,558 (1033), −4,281 (1729) and −3,683 (3301).

**Reading.**
- **C24:** no rune of LP2 is enciphered with LP2's own ciphertext as the key, at any lag 11–12,863, in either reading
  direction. This holds under the shift and reflection relations and the three conventions.
- No reused ciphertext stretch of ≥ 200 runes serves as a key (power: 400 / 400 draws found).
- C11 and C12 extend from lag 1000 to the whole stream, for straight alphabets.

**What this does not cover.**
- Mixed alphabets past lag 1000. C12 is label-free only up to 1000.
- An autokey through a nonlinear map of c_i, or one keyed by two earlier runes.
- Reused stretches shorter than ~200 runes. A 100-rune stretch is found 92 % of the time.

## 29. Periodic keys under any alphabets: no period from 11 to 4,907 (2026-10-12, TODO stage AE)

Declared in `TODO.md` (`434060d`) before the runner existed. The runner was committed before LP2 was scored (`fb202c8`).
Run: `python -m tools.run_stage_ae` (about a minute). Rows are in [`stage_ae_lags.tsv`](stage_ae_lags.tsv) and
[`stage_ae_controls.tsv`](stage_ae_controls.tsv). Tests: `tests/test_stage_ae.py`.

**The question.** This is the label-free twin of C23. C23 holds for straight alphabets, and C9 is label-free but
stops at lag 1000 within sections.

A periodic key that picks *any* alphabet, c_i = σ_{k_i}(p_i) with k_{i+L} = k_i, gives c_i = c_{i+L} exactly when
p_i = p_{i+L}. That covers Quagmire, a random tabula and any table. Two runes one period apart then agree at the
plaintext's rate (Σq² ≈ 0.062) instead of 1/29.

**Design.**
- **Statistic:** k(L) = #{t : c_t = c_{t+L}} on the continuous stream, for every L = 11…12,945. The counts are exact (FFT,
  checked against direct counts by `test_lag_agreements_match_direct_counts`).
- **PASS:** the binomial upper tail under LP2's own Σf² is ≤ 0.01 / 12,935.
- **Excluded:** the binomial lower tail at p_H = 0.050 is ≤ e^−10.

**Validity: the run is valid.**
- **Nulls:** 20 flat streams with the rule give no PASS (smallest p 2.8 × 10⁻⁶ against 7.7 × 10⁻⁷).
- **Controls:** periodic random tabulae at P = 1033, 1729, 3301, 6000 and 9000 (10 draws from each source). All 100 PASS
  and none is excluded. Their lowest agreement rate is 0.0520, 0.002 above p_H. That margin is thin and is disclosed:
  a plaintext less repetitive than any control would weaken the exclusions at the longest lags first.

**Result: nothing passes.** LP2's agreement rate p₀ is 0.03455. The most extreme lag is 6002, with upper p 3.1 × 10⁻⁵,
which is normal for 12,935 lags.

**Exclusions.**

| Lags | Excluded |
|---|---|
| 11–4,907 | 4,897 / 4,897 (all) |
| 4,908–6,000 | 1,087 / 1,093 |
| 6,001–8,000 | 1,938 / 2,000 |
| 8,001–10,000 | 1,570 / 2,000 |
| 10,001–12,945 | 538 / 2,945 |

In all, 10,030 of 12,935 lags are excluded. The named periods are excluded with large margins: 1033 (lower p 8 × 10⁻¹⁵),
1729 (1 × 10⁻¹²) and 3301 (6 × 10⁻¹⁵).

**Reading.**
- **C25:** no periodic key of any period from 11 to 4,907 selects the alphabets, whatever the alphabets are (Quagmire,
  random tabula, any table), with the key in step in the continuous stream. Most periods up to 10,000 are excluded too.
  This includes 1033, 1729 and 3301.
- C9's label-free reach grows from 1000 to 4,907 and now crosses section boundaries.
- Together with C23 (straight alphabets, to 11,781), the periodic family is closed for every practical period.

**What this does not cover.**
- A drifting key.
- Reused stretches under mixed alphabets (a windowed coincidence scan).
- Periods with too few pairs. The open lags above 4,907 are listed in the TSV.

## 30. No key restarts per unit with a per-unit shift (2026-10-12, TODO stage AF)

Declared in `TODO.md` (`e2e305f`) before the runner existed. The runner was committed before LP2 was scored (`adea288`).
Run: `python -m tools.run_stage_af` (about 5 minutes). Rows are in [`stage_af_results.tsv`](stage_af_results.tsv) and
[`stage_af_controls.tsv`](stage_af_controls.tsv). Tests: `tests/test_stage_af.py`.

**The question.** C22 left one restart open: the same key at every section, paragraph, clause, line or page, plus a
constant per unit (key + page number, say). Per unit U that is c_U[t] = p_U[t] + k[t] + a_U, or the Beaufort form.

The shift breaks C22's same-position agreement, but a within-unit difference cancels it:
δ_U(t, t′) = c_U[t′] − c_U[t] = ±(p_U[t′] − p_U[t]) + k[t′] − k[t]. So two units agree on δ(t, t′) exactly when their
plaintext differences agree, whatever k and the shifts are (`test_shifted_restart_keeps_the_statistic_exactly`).

**Design.** S_u counts pairs of units that agree on δ(t, t′), summed over all position pairs with gap 2–300. Gap 1 is
left out because the doublet rule bends it. Stage AB's units and rune map are reused. 200 flat nulls; 100 controls per
source, half additive and half Beaufort, each with a random key and random per-unit shifts. Stage AB's rule decides.

**Validity: the run is valid.** Every null mean lies within 3 s.e. of the analytic Σ C(m_{t,t′}, 2)/29. The 20-draw
`--quick` clause offset of 1.4 s.e. was checked first on 150 null-only draws (0.45 s.e.). The runner was not changed.

**Result: nothing passes. All five unit types are excluded (prediction met).**

| Unit | S_LP2 | Null mean ± sd (max) | Positive min E / L | Lower bound E / L | z |
|---|---|---|---|---|---|
| section | 298,131 | 298,359 ± 514 (299,968) | 309,918 / 310,733 | 305,750 / 308,078 | −0.44 |
| paragraph | 335,050 | 335,832 ± 553 (337,519) | 348,473 / 350,681 | 344,167 / 348,415 | −1.41 |
| clause | 701,921 | 701,311 ± 772 (703,175) | 729,493 / 734,676 | 720,561 / 730,636 | 0.79 |
| line | 1,143,081 | 1,142,444 ± 1,037 (1,145,608) | 1,187,243 / 1,200,761 | 1,170,555 / 1,194,801 | 0.61 |
| page | 1,207,810 | 1,208,036 ± 1,156 (1,211,033) | 1,256,661 / 1,264,526 | 1,242,113 / 1,258,596 | −0.20 |

The line cell sits at z = 0.61 here. C22's line deviation (z = 2.98) was 1 % of a restart's effect. The same 1 % would
add about 300 to S_line, well inside the noise, so this stage neither confirms nor explains that deviation.

**Reading.**
- **C26:** no additive or Beaufort key restarts at each section, paragraph, clause, line or page, even with a constant
  shift per unit.
- With C22, the restart family is closed for straight alphabets with any per-unit constant, and for any alphabets
  without one.

**What this does not cover.**
- Mixed alphabets with a per-unit shift of the key index.
- Shifts that change within a unit.
- Gaps over 300 (only the long units have them).

## 31. Constants and number streams in base 29 are not the key (2026-10-12, TODO stage AG)

Declared in `TODO.md` (`7c83e52`) before the runner existed. The runner and the digit generators were committed before
the full run (`5e8c507`). Run: `python -m tools.run_stage_ag` (about 25 minutes on 4 cores). Rows are in
[`stage_ag_candidates.tsv`](stage_ag_candidates.tsv) and [`stage_ag_controls.tsv`](stage_ag_controls.tsv). Tests:
`tests/test_stage_ag.py`.

**Disclosed:** the `--quick` mode, like stage R's, scored 120 of the 8,700 declared decodes (sections 7 and 10, shifts
0–1) before the runner was committed. Nothing in the family or the rule changed afterwards.

**The question.** This tests one named-generator family (catalog row 22). Base-29 digits are key values 0–28 with no
mapping, near-flat and aperiodic, so they meet every key constraint C9–C25. The family has ten sources, each computed
exactly with integer arithmetic:
- seven constants with the integer part first: π, e, φ, √2, √3, ln 2 and √3301;
- three concatenations of base-29 digits: the primes (Copeland–Erdős), 1, 2, 3, … (Champernowne), and φ(p) = p − 1.

The digits are verified in tests. π and e match their known expansions to 60 decimal places, the other constants agree
with floats, and the digits are stable when the precision is raised (`test_pi_and_e_match_their_known_expansions`,
`test_digits_are_stable_under_more_precision`).

**Design.** Stage R's decode: drift-tolerant `detect.log_lr` via `fastdetect`, with a uniform prior over the start offset
s ∈ [0, 1000). It covers 3 modes, 29 shifts, and 10 alignments (each section from its own start, plus the continuous
stream), for 8,700 decodes. **PASS** iff ≥ 30. A (source, alignment, mode) is **excluded** iff all 29 shifts are
≤ −10 and the source's controls pass.

**Controls.** Each source's own encryption of solved plaintext, from a random start below 1,000, at 729 and 3,316 runes,
re-keying fresh and next, scores ≥ 194.9. Random keys score ≤ −68.2. All 10 sources are testable.

**Result: nothing passes.** The best decode on a real section is −56.0 (π, section 7, add, shift 13). Per source, the
best real decode runs from −56.0 to −81.2. The continuous stream's best is −1,496.3. The only cells left unexcluded are
segment 10's 30 (9 runes, best +0.67), which no detector can test.

**Reading.**
- **C27:** no base-29 expansion of π, e, φ, √2, √3, ln 2 or √3301, and no base-29 concatenation of the primes, the
  integers or φ(p), is the key. This holds read from any start below 1,000, in any mode and shift, per section or
  continuous, drift-tolerant. 270 of 270 testable cells are excluded.

**What this does not cover.**
- Other bases, other constants, digits read backwards.
- Starts past 1,000: a later start is a different hypothesis with a different prior.

## 32. "The totient function is sacred": φ(n) and its relatives are not the key (2026-10-12, TODO stage AH)

Declared in `TODO.md` (`17cba27`) before the runner existed. The runner was committed before LP2 was scored (`ce81da6`;
its `--quick` runs the controls only). Run: `python -m tools.run_stage_ah` (about 30 minutes on 4 cores). Rows are in
[`stage_ah_candidates.tsv`](stage_ah_candidates.tsv) and [`stage_ah_controls.tsv`](stage_ah_controls.tsv). Tests:
`tests/test_stage_ah.py`.

**The question.** LP1 says THE PRIMES ARE SACRED / THE TOTIENT FUNCTION IS SACRED. AN END's key is φ over the primes,
and stage I excluded that stream. The totient of every integer was never tested on canonical data. The archived
tracker's "φ(n) for all integers: 0 hits" is fixed-sync, on misaligned pages, and not evidence.

**Design.** Six sequences over n = 1, 2, 3, … mod 29, each raw and as a running sum (chain), so 12 keys:
- φ(n);
- σ(n);
- Σ φ(k);
- the prime gaps;
- φ(φ(n));
- n · φ(n).

The sieves are checked against the direct definitions (`test_totient_and_derived_sequences_match_definitions`). The rest
is stage AG's design: starts < 1000 under a uniform prior, drift-tolerant, 3 modes × 29 shifts × 10 alignments, so
10,440 decodes.

**Controls.** Each source's own encryption scores ≥ 189.7, random keys ≤ −67.3. All 12 are testable, including the raw
prime gaps, which put 18.6 % of their values on one residue.

**Result: nothing passes.** The best real decode is −47.9 (φ(φ(n)) chain, section 7). Each source's best real decode lies
between −47.9 and −67.0, and the continuous stream's best is −1,449.5. Only segment 10's 36 cells (9 runes) are left
unexcluded.

**Reading.**
- **C28:** the key is not φ(n), σ(n), Σφ(k), the prime gaps, φ(φ(n)) or n·φ(n) mod 29, raw or chained, read from any start
  below 1,000, in any mode and shift, per section or continuous, drift-tolerant. 324 of 324 testable cells are
  excluded.
- With stage I (primes, φ(p), p ± c), the "sacred" number-theory streams are exhausted as running keys mod 29.

**What this does not cover.**
- Other arithmetic functions, other indexings (n from another origin past 1,000, or n over the primes beyond φ(p)), and
  maps other than mod 29.

## 33. The OutGuess payloads are related, but not a byte-structured depth (2026-11-13, TODO stage AI)

Declared in `TODO.md` (`9d79642`) before any XOR statistic was computed. The runner was committed before the payloads
were scored (`2cfaa6d`; its `--quick` runs the controls only). Run: `python -m tools.run_stage_ai` (seconds). Rows are
in [`stage_ai_pairs.tsv`](stage_ai_pairs.tsv) and [`stage_ai_controls.tsv`](stage_ai_controls.tsv). Tests:
`tests/test_stage_ai.py`.

**The fact.** `page_17.bin`, `page_21.bin` and `page_43.bin` are 58,152 bytes each and agree byte for byte outside
one span per pair: 17↔21 and 17↔43 differ only in [1,417, 56,199), and 21↔43 only in [2,004, 55,924). Stages R, W and Y
treated them as three unrelated keys.

**The question.** Is this one keystream on three messages that share a head and a tail (H-stream, a depth), or an
extraction artefact (H-raw)? H-raw is a concrete mechanism. All 75 scans are 2400 × 3600 baseline JPEGs, so a
default-key `outguess -r` picks the same coefficient positions in each, and the ARC4 stream it applies cancels in the
XOR. Both readings make P_a ⊕ P_b non-uniform. They differ in bit phase. Under H-raw the 8 bits of a byte come from
coefficients that know nothing of byte boundaries, so every bit position agrees at the same rate. Byte-oriented
messages in depth (text, hex, base64, fixed fields) agree at rates that depend on the bit position.

**Design.** Per pair, on the differing span: S1, bit phase (8 × 2 homogeneity χ², 7 df); S2, zero bits against
Binomial(8n, ½); S3, byte values against uniform (χ², 255 df). Each test fires at p ≤ 10⁻⁵. DEPTH if S1 fires for any
pair, RELATED if only S2 or S3 fire, INDEPENDENT if nothing fires.

**Controls**, at both span lengths: 248 rows, all classed as declared. 200 pairs of independent random bytes fire
nothing. English (two pairs), hex and base64 under a shared pad are DEPTH, with S1 at p below double precision. 40
simulated H-raw pairs are RELATED, with S1 p ≥ 0.086.

**Result: RELATED.**

| Pair | n | S1 χ² (p) | S2 z | S3 χ² (p) | Zero bytes (uniform ≈ 214) | Longest zero run | Zero rate, bits 7…0 |
|---|---|---|---|---|---|---|---|
| 17 × 21 | 54,782 | 7.61 (0.37) | 20.0 | 1,784 (10⁻²¹⁰) | 737 | 48 | 0.510–0.517 |
| 17 × 43 | 54,782 | 5.41 (0.61) | 24.6 | 3,837 (< 10⁻³⁰⁰) | 1,060 | 48 | 0.516–0.521 |
| 21 × 43 | 53,920 | 6.00 (0.54) | 20.2 | 1,760 (10⁻²⁰⁶) | 738 | 34 | 0.512–0.518 |

**Reading.**
- The middles are not independent. Bits agree about 51.5 % of the time against 50 %, and zero bytes come in runs of
  up to 48. Something is shared at the same offsets throughout the files.
- The agreement is flat across the eight bit positions. **The three payloads are not a depth of byte-oriented
  messages** (ASCII or UTF-8 text, hex, base64, or anything with byte fields). There is nothing to crib.
- That is the H-raw signature: same-size images read at the same key-chosen positions, agreeing where the pictures
  agree. A plaintext with no byte phase (a 1-bit bitmap, say) would also fit, so this is not proof of H-raw. Proof is
  to reproduce the files with `outguess -r` on the scans, which is now an item of TODO stage AP.
- If the files are default-key extraction output, every payload from a scan of this size carries the same artefact.
  Fetching more of them (community `lp_outguessed/`) then adds no messages, only more extraction runs.

**What this does not cover.** Messages in depth with no byte phase. A different key per file (that is not a depth at
all). Whether these files came from scans 17, 21 and 43, or from LP pages with those numbers. `data/outguess/` has no
provenance record (TODO stage AP, item 1).

## 34. The survivors are a uniform sample of the pairs (2026-11-14, TODO stage AJ)

Declared in `TODO.md` (`45bc943`) before any survivor statistic was computed. The runner was committed before LP2
was scored (`8e31dc6`; its `--quick` runs the controls only). Run: `python -m tools.run_stage_aj` (about a minute).
Rows are in [`stage_aj_tests.tsv`](stage_aj_tests.tsv) and [`stage_aj_controls.tsv`](stage_aj_controls.tsv). Tests:
`tests/test_stage_aj.py`.

**The question.** Stage H (§7) asked where and when the 86 survivors fall. AJ asks what they are: which runes are
doubled, where in the word, line, page and clause they sit, and what their neighbours look like. Two mechanisms make
predictions here. M3: the rule cannot see some runes (447 / 29 = 15.4 would-be doublets per rune, so 86 survivors is
5.6 runes' worth). The named instance is a check that compared Latin spellings and missed the five two-spelling
runes ᚢ ᚳ ᛋ ᛝ ᛡ, which predicts about 77 survivors on those five. M4: a perfect rule followed by seams, which would
show at whatever layout feature makes the seams.

**Design.** Null (M1 and M2): with a flat key every pair is equally likely to be a would-be doublet, so the survivors
are a uniform sample of the 12,947 pairs. Seventeen statistics of the survivors, each with its tail from 10⁶ seeded
draws of 86 distinct pairs: T1 doubled rune (χ², 29 cells); T2 the sum of the six largest identity counts (M3); T3 the
count on ᚢ ᚳ ᛋ ᛝ ᛡ; T4–T7 word class, word length and index in the word from each end; T8–T9 column in the written
line from each end; T10 line on the page; T11–T12 index in the clause from each end; T13–T14 the runes before and
after; T15–T16 Δ in and Δ out (Δ = 0 is a triple); T17 page. Family α = 10⁻³, so a test fires at p ≤ 5.9 × 10⁻⁵.

**Not blind.** §15 had published the word classes (23 / 44 / 19 / 0), C1 the within- and across-word rates, and L2
the line-break count. T4 was kept at the owner's request and reproduces the §15 counts exactly, which also checks the
layout code.

**Controls**, all run before LP2 was scored:

| Control | Requirement | Fires (of 100) |
|---|---|---|
| Null draws, all 17 tests | ≤ 1 in 1,700 | 0 |
| Pure M3 on a random 6-rune set (T2) | ≥ 80 | 100 |
| Pure M3 on ᚢ ᚳ ᛋ ᛝ ᛡ (T3) | ≥ 80 | 100 |
| M3 mixture, φ = 0.5 of survivors on 6 runes (T1, T2) | reported | 100, 100 |
| M3 mixture, φ = 0.25 (T1, T2) | reported | 4, 3 |
| Planted cell (pair share + 0.25), 15 χ² tests | ≥ 80, else untestable | 90–100 for 14; **T4: 1** |

**T4 is untestable**, by the declared rule. Its `sole` cell expects only 0.55 survivors, so the null's Pearson tail
is set by draws with several single-rune-word doublets: six of them alone score (6 − 0.55)² / 0.55 = 54. A planted
excess of 21 initial survivors (40 against 18.6) scores only about 32, below that tail, so 1 of 100 planted draws
fires. The statistic was not changed after the controls were seen.

**Result: nothing fires.**

| Test | Observed | p |
|---|---|---|
| T1 doubled rune | counts 0–7, χ² 26.6 | 0.53 |
| T2 top-6 sum | 32 (the null median is 32) | 0.62 |
| T3 on ᚢ ᚳ ᛋ ᛝ ᛡ | 10 (null 14.9; named M3 predicts ≈ 77) | 0.95 |
| T4 word class (untestable) | 23 / 44 / 19 / 0 vs 18.6 / 48.1 / 18.7 / 0.55 | 0.54 |
| T5–T7 word length, index from start, from end | χ² 3.5, 6.5, 2.8 | 0.83, 0.37, 0.83 |
| T8–T9 column in line, from start, from end | χ² 11.1, 21.3 | 0.27, **0.011** |
| T10 line on page | χ² 8.0 | 0.53 |
| T11–T12 index in clause, from start, from end | χ² 6.1, 5.0 | 0.73, 0.83 |
| T13–T14 rune before, rune after | χ² 23.8, 32.4 | 0.68, 0.24 |
| T15–T16 Δ in, Δ out | χ² 27.7, 28.9; no triples (0 vs 0.57) | 0.47, 0.40 |
| T17 page | χ² 58.5 on 55 scans | 0.29 |

The smallest p, T9 at 0.011, is what 16 tests produce by chance and is not read.

**Reading.**
- **M3 is excluded.** No rune is favoured: the six most-doubled runes hold 32 survivors, the null's own level, and
  the five two-spelling runes hold 10, below the null's 14.9. A rule that cannot see 5 or 6 runes is out, and so is
  any mixture with at least half the survivors on such runes (power 100 / 100). Below φ ≈ 0.25 this test has no power.
- **The survivors ignore layout.** Word length and position, column in the line, line on the page, place in the
  clause and the page itself all match a uniform sample. With L2–L4 this leaves M4 only seams that ignore word,
  line, page and clause position, such as nulls or a second layer at random places. Stage AN's word-shape test is
  the next check on nulls.
- **No local signature.** The runes and differences around a survivor look like those around any pair, and there
  are no triples. A rule that also changes the next rune (a skip that consumes key, say) would shift Δ out, and does
  not.
- Together with L1–L4, every observable of the 86 survivors measured so far matches a uniform 0.66 % sample of the
  pairs. That is what M1 (a re-key whose replacement equals the original ≈ 19 % of the time) and M2 (a hand check
  that is ≈ 81 % reliable) predict, and these data cannot separate the two. **L6** records it.

**What this does not cover.** M3 at small mixtures (φ < 0.5), any word-class effect (T4 untestable; C1 covers within
vs across words), and seams that ignore layout. M5 (doublets as deliberate marks) is untouched: it predicts structure
in the text between survivors, which is stage AK's unit-membership label.

## 35. No two- or three-rune context and no per-unit key picks the alphabet (2026-11-14, TODO stage AK)

Declared in `TODO.md` (`59c5b56`) before any K was computed on LP2. The runner was committed before LP2 was scored
(`729d34f`; its `--quick` runs the controls only). Run: `python -m tools.run_stage_ak` (several minutes). Rows are in
[`stage_ak_labels.tsv`](stage_ak_labels.tsv), and the negative control's z per draw and label in
[`stage_ak_negative.tsv`](stage_ak_negative.tsv). Tests: `tests/test_stage_ak.py`.

**The question.** If the alphabet at position i is any function of a label u(i), every class of equal labels is a
monoalphabetic sample of the plaintext. Equal runes inside a class then pair up about 1.79 times as often as in a flat
stream, whatever the alphabets are. C12 (§10) tested this for one earlier cipher rune and left two-rune contexts
open as too sparse for χ². Pair counts are not sparse. C22 and C26 tested a key *shared* by every unit; a key of each
unit's own was open.

**Labels** (307): the context (c_{i−a}, c_{i−b}) for 1 ≤ a < b ≤ 12 (66), the context (c_{i−1}, c_{i−2}, c_{i−3}), and
unit × (i mod L) for L = 1–40 and six units: section, paragraph, clause, written line, page, and the stretch between
two survivors (M5). The unit labels model each unit having its own period-L key. L = 1 is one alphabet per unit.

**Statistic and null.** K = the number of position pairs with the same label and the same rune. A flat null is
biased here: two positions with the same c_{i−1} both avoid that rune under the doublet rule, which adds about 3.5 % to
K. The null is therefore simulated. 1,000 streams of iid runes from LP2's unigram are passed through stage Z's
anti-doublet rule (keep 0.19) at LP2's segment sizes, and each label gets its own mean, sd and maximum. A label fires at
z ≥ 5 above every null value. It is excluded if its positive control (Emerson under the label's own model, 20 draws)
fires in at least 18 of 20 and LP2's K is at least 5 positive sds below the positive mean.

**Controls.** The negative (Emerson under an iid flat key, 20 draws × 307 labels) never fires; its largest z is 3.60.
Positive mean z runs from 9.2 (the three-rune context) to 48.8 for contexts, and from 19.5 to 470.7 for units other
than lines. Lines are short (594 of them), so per-line keys are testable only up to L = 19. L = 20–25 fail their control
(untestable), and for L = 26–40 no two runes of a line share a class (no pairs).

**Result: nothing fires.**

| Family | Labels | Excluded | LP2 z range | Positive mean z |
|---|---|---|---|---|
| Two-rune contexts, lags ≤ 12 | 66 | 66 | −2.06 to 2.10 | 41.1 to 48.8 |
| Three-rune context (1, 2, 3) | 1 | 1 | −0.01 (K 127 vs 127.2) | 9.2 |
| Section × L | 40 | 40 | −2.02 to 3.29 | ≥ 79.9 |
| Paragraph × L | 40 | 40 | −1.65 to 2.29 | ≥ 69.9 |
| Clause × L | 40 | 40 | −2.01 to 1.70 | ≥ 19.5 |
| Page × L | 40 | 40 | −2.29 to 1.36 | ≥ 27.3 |
| Survivor stretch × L | 40 | 40 | −2.48 to 0.98 | ≥ 27.4 |
| Line × L | 40 | 18 (L = 1–17, 19) | −1.77 to 1.39 | −0.1 to 46.9 |

The largest z, 3.29 for section × (i mod 30), is the size of maximum that the 292 labels with a z produce by chance. For
the main context, (c_{i−1}, c_{i−2}): K = 3,569 against a null of 3,600.5 ± 64.5 and a positive mean of 6,751.6.
Line × (i mod 18) is the one testable label left open: its K of 86 sits 0.7 above its exclusion line (148.8 − 5 × 12.71).

**Reading.**
- **No two earlier cipher runes choose the alphabet,** at any pair of lags up to 12, and neither do the last three.
  This covers c_i = p_i + f(c_{i−a}, c_{i−b}) for any secret table f, a Fibonacci-lag autokey, and any running sum
  of ciphertext. It also turns the "considered and dropped" argument against keys updated linearly from the previous
  rune into a test. It closes the two-rune half of catalog row 12. The plaintext half is C21's.
- **No unit has its own short key.** No section, paragraph, clause, page or survivor stretch has a key of its own with
  period ≤ 40 (including one alphabet per unit), and no line has one with period ≤ 17 or 19. M5 (the doublets as key
  changes) loses its simplest form: the text between two survivors is not enciphered with a short key of its own.
- Together with C12, C22, C25 and C26: whatever chooses each rune's alphabet does not depend on the last one to three
  cipher runes, on the unit, or on a short period inside the unit. That fits a long non-repeating stream once more.

**What this does not cover.** A flat stream key on top of any of these models: the classes are then flat, and this test
cannot see them (catalog row 3). Contexts of four or more runes, or lags above 12. Per-unit keys with period above 40
(above 19 for lines). Offsets counted from the end of a unit. A per-unit key that re-keys by consuming key values: such
a key slips against i mod L, which smears the classes.

## 36. No cipher rune is tied to one plaintext letter (2026-12-22, TODO stage AM)

Declared in `TODO.md` (`beb7c17`) before any rune-identity statistic of LP2 by word position was computed. The runner
was committed before LP2 was scored (`88c7d35`; its `--quick` runs the controls only). Run: `python -m tools.run_stage_am`
(about a minute). Rows are in [`stage_am_results.tsv`](stage_am_results.tsv), and the controls per letter and scope in
[`stage_am_controls.tsv`](stage_am_controls.tsv). Tests: `tests/test_stage_am.py`.

**The question.** In c_i = a_i·(p_i − x) + y (mod 29), with a_i ∈ 1–28 any stream, rune y appears exactly where
plaintext x does, whatever the multipliers are. That covers the multiplicative Vigenère (x = y = 0) and the affine
Vigenère with a fixed additive part. A would-be doublet can be re-keyed by redrawing a_i everywhere except at p = x. C2
had tested only x = y = ᚠ, and only by count.

**Statistic.** 19 word-position classes: the single-rune word, then the first, interior and last rune of words of length
2–6 and ≥ 7. Each letter's class profile P_x comes from all of Emerson in runes (smoothed, 20 pseudo-counts). Λ(x, y) is
the exact log LR of the indicator "c_i = y" under that profile against iid 1/29. It is the only part a multiplier stream
cannot hide, and it has mean-1 increments under a flat key, so P(Λ ≥ 30) ≤ e^−30. The family is 841 (x, y) × 9 scopes
(the continuous stream and sections 7, 8, 9, 11–15) = 7,569. AM-2 is the omnibus G-test of the 29 × 19 table against
independence, scored against 1,000 simulated null streams on LP2's own layout.

**Controls.** Positives use plaintext held out from the model: the LP solved text and Liber AL vel Legis in runes, 20
draws per (x, scope), each with a random y. Negatives are Emerson under a flat key and the anti-doublet rule, 20 per cell.
- The negatives never come near the pass line. Their maximum is +3.61 over 5,220 draws.
- 11 of 261 cells are untestable because a positive fell to −10 or below. ᛗ (M, x = 19) is untestable in every scope:
  its class profile in Emerson does not carry over to the held-out texts. ᚣ (Y) is untestable in sections 8 and 12.
- The lowest positive in a testable cell is −8.26.
- AM-2's positives fire only 15 / 20 against the declared 18, so AM-2 is **untestable**. Its null is G = 479.8 ± 31.8.

**Result: nothing passes.** The best Λ anywhere is +3.66 (x = ᛚ, y = ᛡ, section 7), against a pass line of +30.

| Scope | Excluded | Inconclusive | Untestable |
|---|---|---|---|
| Continuous, 12,956 runes | 812 | 0 | 29 (x = ᛗ) |
| Section 15 | 812 | 0 | 29 |
| Sections 9, 11, 13, 14 | 806–810 | 2–6 | 29 |
| Sections 7, 8, 12 | 736–753 | 30–76 | 29–58 |
| **All** | **7,093** | **157** | **319** |

In the continuous stream the best Λ is −110.5. AM-2 is untestable, but LP2 sits at its null: G = 489.25, z = 0.30.

**Reading.**
- **No plaintext letter passes through to one cipher rune** in LP2 as a whole, for 28 of 29 letters and every y.
  The multiplicative and affine Vigenère with any multiplier stream are out, as is any key that leaves one letter
  fixed. Per section the same holds for 99 % of the testable pairs. The inconclusive ones are in the short sections and
  are mostly ᛚ and ᚻ, whose class profiles are close to flat.
- The rune × word-class table is at the null (z = 0.30). That is a measurement, not an exclusion, because AM-2 failed
  its own power rule. As a description: LP2's cipher runes do not depend on word position.

**What this does not cover.** x = ᛗ in any scope. A fixed letter whose image y changes inside a section. Multiplier
streams that can be 0. Plaintext word breaks that differ from LP2's (stage AN, §37).

## 37. Word shapes cannot see M4's nulls (2026-12-22, TODO stage AN)

Declared in `TODO.md` (`beb7c17`). LP2's mean word length (4.47) was already pinned there, and no other LP2 word-length
statistic had been computed. Run: `python -m tools.run_stage_an` (seconds). Rows are in
[`stage_an_shapes.tsv`](stage_an_shapes.tsv). Tests: `tests/test_stage_an.py`.

**The question.** M4 needs ρ = 9.6 % of LP2's runes to be nulls, which leaves 4.04 real runes per word against LP2's 4.47.
Can word shapes tell that apart from no nulls?

**Statistics.** S1 mean runes per word, S2 share of single-rune words, S3 lag-1 autocorrelation of word lengths, S4
lag-2 cipher repeat rate. The reference is the 31 Emerson blocks of 12,956 runes, plain and with nulls. A statistic
separates only if the two ranges are disjoint.

| | Plain range | With nulls | LP2 | Verdict |
|---|---|---|---|---|
| S1 mean word length | 3.996–4.664 | 4.415–5.181 | 4.474 | no power; ordinary |
| S2 single-rune words | 2.30–4.24 % | 2.04–4.02 % | 2.87 % | no power; ordinary |
| S3 length autocorrelation | −0.173 to −0.033 | −0.172 to −0.039 | −0.015 | no power; outside |
| S4 lag-2 repeats | 3.29–3.91 % | 3.14–3.51 % | 3.41 % | no power; ordinary |

**Reading.**
- **No word-shape statistic can see nulls at 9.6 %.** Style varies between blocks of one author by more than the nulls
  shift the statistics. M4 with nulls stays open, and LP2's word lengths are ordinary for English in runes.
- S3 is the one value outside the plain range. English alternates short and long words, and LP2 alternates them
  less. The margin is 0.018, about one standard error (1/√2,896 = 0.019), and this was not a declared test. Nulls do
  not explain it either, because they leave S3 negative. It is recorded, not interpreted. A declared follow-up would need
  a model that predicts it.

## 38. The key is not a linear recurrence mod 29 of order ≤ 3, even with re-keys and slips (2026-12-22, TODO stage AL)

Declared in `TODO.md` (`d10ee78`, with the detector `tools/lpcore/recurrence.py`) before any LP2 statistic. The runner
was committed before LP2 was scored (`3ec19bc`; its `--quick` runs the controls only). Run: `python -m tools.run_stage_al`
(about 75 minutes on 8 workers). Rows are in [`stage_al_results.tsv`](stage_al_results.tsv), one per tap vector and mode,
and the controls in [`stage_al_controls.tsv`](stage_al_controls.tsv). Tests: `tests/test_recurrence.py`,
`tests/test_stage_al.py`.

**The question.** Does LP2's key obey k_i = a_1·k_{i−1} + a_2·k_{i−2} + a_3·k_{i−3} (mod 29) for some taps? That covers
LFSRs mod 29, Fibonacci and Lucas keys (1, 1), tribonacci (1, 1, 1), progressive keys, polynomial keys of degree ≤ 2,
and affine generators k_i = a·k_{i−1} + b, from any start. C9 and C23 exclude periods up to 11,781 in step only. Order-3
registers reach 12,194 and 24,388 (4,752 tap vectors), and any re-key or slip makes every order aperiodic.

**Detector.** An exact forward algorithm over the last m key values (29^m states, uniform prior at each section start).
At each rune the key is the recurrence's next value with probability 0.97. With probability ε = 0.03 it is a free value,
which enters the register and so absorbs feedback re-keys, glitches and slips. Emissions are 29·q(c − k). Under uniform
noise the LR is a mean-1 martingale, which `test_mean_increment_is_one` checks exactly. So checking it every 8 runes
keeps the e^−30 bound (Ville). The detector matches brute-force enumeration to 10 decimals. Each run fires at +30, is
excluded at −10, and is otherwise open. Family: 24,388 tap vectors × 2 modes (add, and Beaufort as add on −c;
subtraction is add with key −k) × 8 sections = 390,208 runs, bound 3.7 × 10⁻⁸.

**Controls** (Emerson plaintext, LP2's section lengths, 10 taps per order):
- Positives cover a feedback re-key, a glitch with 1 % slips, and feedback with slips. 719 of 720 fire, and none is
  excluded. The lowest dip before firing is −7.6, and positives fire within 888 runes.
- Negatives use a flat key with the anti-doublet rule. All 480 are excluded, none fires, and the highest is +5.6.
- Every (order, section) cell is testable.

**Result: nothing fires.** The highest checkpoint value of any run is +11.6, at order 3.

| Order | Tap vectors | (taps, mode) excluded in all 8 sections | Highest checkpoint |
|---|---|---|---|
| 1 | 28 | 56 of 56 | +4.8 |
| 2 | 812 | 1,624 of 1,624 | +8.0 |
| 3 | 23,548 | 47,095 of 47,096 | +11.6 |

The one exception is (15, 22, 23) in add mode. It is excluded in 7 sections and open in section 7: it reached the end of
section 7's 729 runes without crossing −10.

**Reading.**
- **No section's key is a linear recurrence mod 29 of order ≤ 3,** in either sign convention, from any register, with
  up to about 4 % free values. This closes the community's LFSR lead (`community_research.md` §7a) up to order 3, along
  with Fibonacci-, Lucas- and tribonacci-type keys and affine generators. It also closes the order-3 periods 12,194 and
  24,388, which lie beyond C23.
- The archived 2026-03 "LFSR(2)/(3), 0 candidates" runs used misaligned pages and fixed sync. This replaces them.
- **Prior community coverage** ([ledger map](../community/ledgers_2026-12-22.md)): Dukotah ran every Fibonacci-mod-29
  seed and Leo ran Fibonacci and Lucas keys, both in fixed sync. This stage generalises that to every tap vector of
  order ≤ 3, with drift tolerance.

**What this does not cover.** Order 4 or more. Recurrences mod M ≠ 29 reduced mod 29 (stage AR's family). Binary LFSRs
mapped to runes. Nonlinear recurrences. A recurrence plus a second independent stream. Disruption well above 4 % of
runes.

## 39. The grid is not an RC4 key for the payloads' shared parts, and nothing on disk hashes to the AN END hash (2026-12-22, TODO stage AS)

Declared in `TODO.md` (`4b2d01f`, with `tools/lpcore/digests.py`) before any RC4 output or digest was compared. The
runner was committed before the run (`c7c1d0b`). Run: `python -m tools.run_stage_as` (about 20 minutes on 6 workers).
Rows are in [`stage_as_rc4.tsv`](stage_as_rc4.tsv) and [`stage_as_census.tsv`](stage_as_census.tsv). Tests:
`tests/test_digests.py`, `tests/test_stage_as.py`.

**Implementations.** Keccak-512 and Whirlpool are written in pure Python, because hashlib lacks them. The Keccak sponge
with SHA-3 padding equals hashlib's sha3_512 on six inputs. Whirlpool matches the ISO vectors for "" and "abc", and its
table form equals a byte-level reference. RC4 matches the three published vectors. All plants were found.

**Results.**
- **AS-1, RC4.** The grid's 256 bytes in 4 readings, with 8 drop counts, XORed onto the payloads' shared head
  (1,417 bytes) and tail (1,953 bytes). All 64 trials give 253–256 distinct bytes, which is uniform. Nothing passes
  (D ≤ 120).
- **AS-2, digests.** 471 objects (every tracked file under data/ and pages/, the grid in 12 forms, the payloads' parts,
  the solved English in 3 serialisations per section, LP2 as runes and as Latin), under 7 512-bit functions. That is
  3,297 digests, and none equals the AN END hash or its reversal.
- **AS-3, grid windows.** The same objects under 10 functions give 4,710 digests. None appears in any window of the
  grid in any reading.

**Prior community coverage.** Leo's `hash_hunt.py` (2026-09) hashed 692,438 archive-derived candidates under SHA-512
with no match ([ledger map](../community/ledgers_2026-12-22.md)). AS-2 adds the other six functions over this repo's
own objects.

**Reading.** Exact tests, so no false positives. The grid does not key RC4 over the payloads' shared parts. Stage AP
(§40) shows those parts are an extraction artefact anyway. The AN END hash is not the digest of anything on disk under
the common 512-bit functions. Its page is still unknown.

## 40. The OutGuess payloads are default-key artefacts; eight signed messages recovered (2026-12-22, TODO stage AP item 2a)

Declared in `TODO.md` (`5fb92ed`) before any extraction. Tool, version, image digest and per-file provenance are in
[`data/outguess/README.md`](../../data/outguess/README.md). Per-scan rows are in
[`stage_ap_outguess.tsv`](stage_ap_outguess.tsv). Runner: `tools/run_stage_ap.py` (extraction in Docker, outside the
repo). Tests: `tests/test_stage_ap.py`.

**Result: H-raw confirmed.** `outguess -r` with OutGuess's default key, on the repo's own scans 17, 21 and 43, gives
`page_17.bin`, `page_21.bin` and `page_43.bin` byte for byte. All three decode the header seed 41408, length 58,152.
65 of the 75 scans decode that same header from their leading coefficients. 19 complete the extraction, 41 crash and
5 run out of bits. The three payloads are therefore a function of the JPEGs and OutGuess's default ARC4 stream. They
are closed as key material. That covers stage R's three payload sources, stage W's tabulae, stage Y's running keys and
§33's depth question.

**Measurement: what OutGuess does find.** Eight PGP-signed messages, each verified against Cicada's 2012 key
(fingerprint `6D85 4CD7 9333 22A6 01C3 286D 181F 01E5 7A35 090F`):
- scans 00–02, three signed hex blocks dated 2014-01-06;
- scan 03, "Let the text guide you." with a hex-encoded JPEG of one rune line containing the digits 5 and 3, dated
  2014-01-10;
- scans 10–13, the Tor hidden-service instruction, each with its own magic square, dated 2014-01-19.

Scan 08 holds the unsigned "For those who have fallen behind" note. Scan 04 gives 7,524 non-text bytes under its own
header (seed 38370) and is unclassified. The repo had only scans 00 and 08 before. The hex blocks of scans 01 and 02,
the rune image of scan 03 and the four squares are new on disk.

**Prior community coverage.** This replicates both 2026 ledgers ([ledger map](../community/ledgers_2026-12-22.md)).
Leo ran outguess 0.2 on all 75 images on 2026-09-07, with no key and with 96 keys, and recovered the same messages and
the 58,152-byte garbage. Dukotah built OutGuess 0.4 from source and recovered the known payloads. What is new here is
byte identity with this repo's own payload files, which closes stage AI's question, and the signature verification.

**Reading.** Stage AI's H-raw is now a fact. The rune image from scan 03 is not LP2 material. It is the 2014 pointer to
the fourth onion: a Vigenère cipher with key WELCOME PILGRIM TO THE, solved by the community in 2014. A by-eye reading
made here before that was found got 6 of its 18 glyphs wrong. So no rune text read by eye from an image is evidence
in this repo unless a decryption or a second reading confirms it. That matters for stage AO.

## 41. The signed hex blocks of scans 01 and 02 are not a key, a depth or a container (2026-12-22, TODO stage AU)

Declared in `TODO.md` (`50e67f3`) before the blocks were decoded. The runner was committed before the run (`a2d5a34`).
Run: `python -m tools.run_stage_au` (minutes). Rows are in [`stage_au_results.tsv`](stage_au_results.tsv) and
[`stage_au_lp2.tsv`](stage_au_lp2.tsv). Tests: `tests/test_stage_au.py`.

**Sources.** Stage AP (§40) put two new primary sources on disk: the PGP-signed hex blocks hidden in scans 01 and 02,
each 991 bytes like scan 00's.

**Results: nothing passes.**
- **AU-1, structure.** D = 254 and 250 distinct bytes. No signature, and no decompressor gets past the first bytes.
- **AU-2, depth.** XOR and both differences of each pair among the blocks of 00, 01 and 02: D = 248–253 over 991 bytes,
  the uniform level. Text, hex or base64 in depth would give ≤ 100.
- **AU-3, the grid.** Each block as a cyclic running key on the grid, every phase, in 4 readings and 4 operations. The
  lowest D is 140, at stage Y's null level, against a pass line of 120.
- **AU-4, LP2.** 3,480 drift-tolerant decodes with a prior over every phase. The best is +0.66, on section 10's 9 runes,
  and −61.3 on any real section. 108 of 120 cells are excluded. The other 12 are section 10. The controls pass
  (positives ≥ +189.4, negatives ≤ −60.6).

**Reading.** The three blocks are uniform bytes, independent of each other (no shared keystream), and unrelated to the
grid or LP2 under any declared reading. Whatever they encrypt was for the 2014 puzzle. Dukotah's ledger reaches the same
place for the 2014 onion hex generally ([ledger map](../community/ledgers_2026-12-22.md)).

## 42. The red census of the scans: void for the unit question, with red passages the master does not mark (2026-12-22, TODO stage AO)

Declared in `TODO.md`: AO-1 in `33efa7e` and AO-1b in `ed1c906`, each before its measurement. Runner
`tools/run_stage_ao.py` (numpy, scipy and Pillow in a Debian container; the repo's Python has no image library). Rows
are in [`stage_ao_red.tsv`](stage_ao_red.tsv) (one per red component) and [`stage_ao_pages.tsv`](stage_ao_pages.tsv).
Tests: `tests/test_stage_ao.py`.

**Method.** A red pixel has R ≥ 150 and R − max(G, B) ≥ 80. Components are taken on 4 × 4 blocks. Text lines come from
dark-row runs. A page is mapped to the master when its detected line count equals the master's rune-line count.

**AO-1: void.** Decorative vines in the margins made nearly every row dark, so only 12 of 75 pages mapped, and none
holds an LP2 section start. **AO-1b** counts dark rows only in the central band (x from 25 % to 75 % of the width) and
maps 37 of 75 pages. The declared check needed at least 7 mapped LP2 section starts with red. Only 4 section starts
fall on mapped pages, all 4 red. So **AO-1b is also void** for the unit question, by its own rule. Pages with drawings,
dots or the grid still mis-count their lines.

**Measurement (not a test).** Of 371 red components, 44 sit on master segment-start lines and 18 on paragraph starts.
Six red lines on mapped LP2 pages start nothing in the master:
- scan 20, lines 2 and 8 of section 8: two large red initials (about 150 × 500 px);
- scan 70, lines 5–7 of section 15: a passage of red runes. It starts after a ⁘ mark at the end of line 6 and ends at
  the red dotted end-mark, and is checked by eye as present, not read;
- scan 71, line 2 of section 15: a large red initial.

**Reading.** The master's `&` and `$` marks do not record every red initial or red passage in LP2. These six lines are
candidate unit boundaries for a later declared restart test (C22, C26, C29 used only the master's units). With so few
units such a test would be weak. Fixing the pages that do not map (drawings, dots) is a better next step for AO than
any reading by eye, given §40's lesson.

## 43. The square's Fibonacci-prime recipe, run as a generator, is not the key even under drift (2026-12-22, TODO stage AR)

Declared in `TODO.md` (`b86218d`) before the runner existed (`6fa4a4a`). Run: `python -m tools.run_stage_ar` (minutes).
Rows are in [`stage_ar_candidates.tsv`](stage_ar_candidates.tsv) and [`stage_ar_controls.tsv`](stage_ar_controls.tsv).
Tests: `tests/test_stage_ar.py`.

**Model.** The scan-32 square is the only recipe printed inside LP2: |3301 − p(F + 1)| over the Fibonacci numbers. The
runner's formula reproduces all 16 cells. As a stream, k_n = v(F_n mod M) mod 29, with v = |3301 − p(x + 1)| or
3301 − p(x + 1), and M ∈ {29, 60, 256, 761, 1033, 1729, 3301}. The Pisano periods are 14–2,068, so C23 already excludes
every key in step. This stage adds only drift tolerance: stage R's decode with a uniform prior over every phase, in 3
modes × 29 shifts × 10 alignments, for 12,180 decodes.

**Result: nothing passes.** The best decode is +3.06, on section 10's 9 runes. The best on a real section is −53.7.
378 of 420 cells are excluded, and the other 42 are all section 10. The controls pass (positives ≥ +188.7, negatives
≤ −59.3).

**Reading.** The square's own recipe, read as a key generator mod any of seven Cicada moduli, is not LP2's key under
drift either. With C23 in step, the recipe is closed for these moduli. Other moduli, and generators that index the
primes differently, are not covered.

## 44. Named streams on the lag-1 difference and sum are not the key (2026-12-22, TODO stage AQ family 1)

Declared in `TODO.md` (`97bd3f3`) before the runner existed (`db78a85`). Run: `python -m tools.run_stage_aq` (about 2
hours on 12 workers). Rows are in [`stage_aq_candidates.tsv`](stage_aq_candidates.tsv) and
[`stage_aq_controls.tsv`](stage_aq_controls.tsv). Tests: `tests/test_stage_aq.py`.

**Model.** c_i = ±c_{i−1} ± p_i ± k_i, a chain cipher with a named stream. The difference d = c_i − c_{i−1} (or the sum
s = c_i + c_{i−1}) is then an additive cipher of p, and the anti-doublet rule reads "d ≠ 0". The 25 sources are stage I's
3, AG's 10 and AH's 12. Streams d, −d, s and −s, each decoded in modes sub and add, cover every sign. Decoding is
drift-tolerant, with a uniform prior over starts < min(1000, len(key)), 29 shifts and 10 alignments: 58,000 decodes.

**Controls.** The chain enciphers the solved text with a re-key at d = 0. Every testable source has positives ≥ +173.8,
and all negatives are ≤ −2.4. Solved word sums (726 values) is **untestable**: its key is too short for its random
starts.

**Result: nothing passes.** The best decode anywhere is +2.40, from the untestable word-sums source. The best testable
decode on a real section is −52.45. 1,728 of 2,000 cells are excluded. The other 272 are word sums' 80 cells and
section 10's 192.

**Reading.** No named stream of stages I, AG or AH keys LP2 as a chain cipher on the difference or the sum, in any
sign, under drift.

**Prior community coverage** ([ledger map](../community/ledgers_2026-12-22.md)). Leo ran his sequence list on Δc mod 29
and on the mod-28 chain increments, in fixed sync, from offsets 0–199. Dukotah ran Δ ≠ 0 "collision-inversion"
decodes. This stage adds drift tolerance, starts < 1000, the base-29 constants and arithmetic functions, and the sum s.
Leo's mod-28 increment model (s_i ∈ 1–28 under 14 bijections) is not covered here.

## 45. The same streams consumed backwards are not the key either (2026-12-22, TODO stage AQ family 2)

Declared in `TODO.md` (`e26be0b`) before its runner existed (`50bde8e`) and before any family-1 result. Run:
`python -m tools.run_stage_aq2` (about 2 hours on 14 workers). Rows are in
[`stage_aq2_candidates.tsv`](stage_aq2_candidates.tsv) and [`stage_aq2_controls.tsv`](stage_aq2_controls.tsv). Tests:
`tests/test_stage_aq.py`.

**Model.** The key starts at a section's last rune (or LP2's) and runs backwards. That equals decoding the reversed
runes forwards. Streams c, −c, d, −d, s, −s, each in modes sub and add, cover the plain additive cipher and the chain in
every sign. Stages I, AG and AH decoded c only forwards, and only in 3 of the 4 signs. The family is 25 sources × 6 × 2 ×
29 × 10 = 87,000 drift-tolerant decodes.

**Controls.** Plain and chain positives are built on the reversed plaintext and reversed back. Testable sources score
≥ +162.8, and all negatives are ≤ −3.5. Solved word sums is untestable, as in family 1.

**Result: nothing passes.** The best decode is +2.07, on section 10's 9 runes. The best testable decode on a real
section is −46.2. 2,592 of 3,000 cells are excluded, and the other 408 are word sums' 120 and section 10's 288.

**Reading.** None of the 24 testable named streams keys LP2 read backwards, either as a plain additive or Beaufort
cipher (in all four signs) or as a chain. With §44, stages I, AG and AH's sources are closed forwards and backwards,
on c, on the difference and on the sum.
