# data/outguess: what OutGuess finds in the 75 scans

Provenance for every file here (TODO stage AP, items 1 and 2a; findings §40). Reproduce with
`python -m tools.run_stage_ap extract DIR`, then `python -m tools.run_stage_ap table DIR`. The extraction runs in
Docker and writes only to DIR. Per-scan results are in
[`reference/findings/stage_ap_outguess.tsv`](../../reference/findings/stage_ap_outguess.tsv).

**Tool.** `outguess -r <scan>.jpg <out>` with no `-k`, so OutGuess uses its built-in default key. Debian's
`outguess` 1:0.4-2 in `debian:stable` 13.8
(`debian@sha256:ff3b1776d1a6a29b419a61ce259cbdfbaf39bf72f4341127efe214cf96d16dbf`), run 2026-12-22. Inputs are the
repo's own scans, `pages/page_NN/images/NN.jpg`, with their SHA-256 in the TSV.

**Signatures.** Every signed message below verifies with `gpg --verify` against Cicada's 2012 key
`6D85 4CD7 9333 22A6 01C3 286D 181F 01E5 7A35 090F` ("Cicada 3301 (845145127)",
[`cicada_3301_pubkey.asc`](cicada_3301_pubkey.asc), fetched 2026-12-22 from keyserver.ubuntu.com). Signing dates
come from the signature packets.

| File | From | What it is | Signed |
|---|---|---|---|
| `page_00.txt` | scan 00 | Signed hex block (the repo's working copy has CRLF; its LF form equals the extraction) | ✓ 2014-01-06 |
| `page_01.txt`, `page_02.txt` | scans 01, 02 | Signed hex blocks, the same layout as 00 with different hex. **New on disk 2026-12-22** | ✓ 2014-01-06 |
| `page_03.txt` | scan 03 | "Let the text guide you." and a hex-encoded JPEG. **New** | ✓ 2014-01-10 |
| `page_03_embedded.jpg` | decoded from `page_03.txt` | That JPEG: one line of runes with the digits 5 and 3 (587 × 109). **Solved in 2014** (community tier: the Scream314 wiki history, archived in Dukotah's ledger repo). It is a Vigenère cipher, p = c − k, with key WELCOME PILGRIM TO THE; the runes ᚦᛗᛞᛇᚠᛗᚩᚱ 5 ᚢᚫᛝᚱᛝ 3 ᛠᛗᛇᚠᛡ give A U O W Y F X L 5 L C S F J 3 N O N IA N, which the wiki reads as the 2014 fourth onion `avowyfgl5lkzfj3n.onion` (its X → G is the wiki's). A by-eye reading made before the wiki was found got 6 of 18 glyphs wrong, so by-eye rune readings stay unverified | (inside 03) |
| `page_04.bin` | scan 04 | 7,524 bytes, not text, with its own header (seed 38370). Unclassified: a short garbage header or a binary payload | — |
| `page_08.txt` | scan 08 | "For those who have fallen behind" (the repo copy has CRLF and equals the extraction otherwise) | — |
| `page_10.txt` … `page_13.txt` | scans 10–13 | "Create one Tor hidden service that can accept CGI file uploads", each with its own magic square. **New** | ✓ 2014-01-19 |
| `page_17.bin`, `page_21.bin`, `page_43.bin` | scans 17, 21, 43 | **Extraction artefacts.** The default-key run reproduces them byte for byte | — |
| `folly_hint.txt`, `folly_rev_hint.txt`, `wisdom_hint.txt` | the old tracker says the Cicada ISO's `/tmp` | 3,368-byte binaries; `folly_rev_hint` is the exact reverse; source unverified | — |
| `cicada_3301_pubkey.asc` | keyserver | Cicada's public key, for the signatures above | — |

**The artefact.** 65 of the 75 scans decode the same 32-bit header from their leading coefficients: seed 41408,
length 58,152. 19 of them complete the extraction and give a 58,152-byte file. 41 crash (OutGuess 0.4 raises a
floating-point exception) and 5 refuse ("datalen is too long"). Those are scans whose usable bits run out. These files
are a function of the JPEG coefficients and OutGuess's default ARC4 stream, not messages (findings §33, §40).
