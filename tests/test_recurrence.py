"""Stage AL's detector (`tools/lpcore/recurrence.py`): exactness, the martingale property, and power on planted keys.

No LP2 statistic is computed here. The runner's controls and LP2 results are pinned in tests/test_stage_al.py.
"""

from __future__ import annotations

import math
import random
import unittest
from itertools import product

import numpy as np

from tools.lpcore import detect, keys, recurrence
from tools.lpcore.corpus import load_corpus
from tools.lpcore.gematria import N
from tools.lpcore.verify import load_translation

PLAIN = [r for w in keys.solved_plaintext_words(load_corpus(), load_translation()) for r in w]
Q = detect.unigram(PLAIN)


def init_enumeration(cipher, taps, q) -> float:
    """At ε = 0 the LR is the mean over initial registers of the fixed-key product."""
    total = 0.0
    for init in product(range(N), repeat=len(taps)):
        k = recurrence.keystream(taps, init, len(cipher))
        total += math.prod(N * q[(c - x) % N] for c, x in zip(cipher, k))
    return math.log(total / N ** len(taps))


class TestFamily(unittest.TestCase):
    def test_tap_counts(self) -> None:
        self.assertEqual([len(recurrence.tap_vectors(m)) for m in (1, 2, 3)], [28, 812, 23_548])

    def test_gather_is_a_permutation(self) -> None:
        for taps in ((5,), (3, 17), (1, 0, 28)):
            src = recurrence.gather_index(taps)
            self.assertEqual(sorted(src.tolist()), list(range(N ** len(taps))))

    def test_bad_taps_refused(self) -> None:
        for taps in ((0,), (4, 0), (), (1, 2, 3, 4)):
            with self.assertRaises(ValueError):
                recurrence.gather_index(taps)


class TestExactness(unittest.TestCase):
    def test_matches_brute_force(self) -> None:
        rng = random.Random(1)
        for taps, n in (((7,), 2), ((3, 11), 1), ((1,), 2)):
            cipher = [rng.randrange(N) for _ in range(n)]
            want = recurrence.brute_log_lr(cipher, taps, Q, eps=0.03)
            got = recurrence.log_lr(cipher, taps, Q, eps=0.03)
            self.assertAlmostEqual(got, want, places=10)

    def test_eps_zero_matches_initial_state_enumeration(self) -> None:
        rng = random.Random(2)
        for taps in ((9,), (4, 21), (2, 0, 13)):
            cipher = [rng.randrange(N) for _ in range(20)]
            self.assertAlmostEqual(recurrence.log_lr(cipher, taps, Q, eps=0.0),
                                   init_enumeration(cipher, taps, Q), places=10)

    def test_checkpoint_spacing_does_not_change_the_value(self) -> None:
        rng = random.Random(3)
        cipher = [rng.randrange(N) for _ in range(53)]
        values = {recurrence.run(cipher, (5, 6, 7), Q, check=k, fire=None, exclude=None).log_lr for k in (1, 8, 53)}
        self.assertLess(max(values) - min(values), 1e-9)

    def test_beaufort_is_add_on_negated_cipher(self) -> None:
        rng = random.Random(4)
        cipher = [rng.randrange(N) for _ in range(40)]
        self.assertAlmostEqual(recurrence.log_lr(cipher, (3, 8), Q, mode="beaufort"),
                               recurrence.log_lr([(-c) % N for c in cipher], (3, 8), Q), places=10)


class TestMartingale(unittest.TestCase):
    def test_mean_increment_is_one(self) -> None:
        """Σ_c (1/29)·LR(prefix + c) / LR(prefix) = 1 exactly: the property behind the Ville bound."""
        rng = random.Random(5)
        for taps in ((11,), (2, 27), (1, 4, 9)):
            prefix = [rng.randrange(N) for _ in range(30)]
            base = recurrence.log_lr(prefix, taps, Q, eps=0.03)
            mean = sum(math.exp(recurrence.log_lr(prefix + [c], taps, Q, eps=0.03) - base) for c in range(N)) / N
            self.assertAlmostEqual(mean, 1.0, places=10)


class TestPower(unittest.TestCase):
    def plant(self, taps, mode, n=600, seed=6):
        rng = random.Random(seed)
        start = rng.randrange(len(PLAIN) - n)
        plain = PLAIN[start:start + n]
        k = recurrence.keystream(taps, [rng.randrange(N) for _ in taps], n)
        if mode == "add":
            return [(p + x) % N for p, x in zip(plain, k)]
        return [(x - p) % N for p, x in zip(plain, k)]

    def test_planted_key_fires_in_its_mode(self) -> None:
        for taps in ((13,), (6, 19), (20, 3, 17)):
            for mode in recurrence.MODES:
                self.assertEqual(recurrence.run(self.plant(taps, mode), taps, Q, mode=mode).verdict, "fire")

    def test_subtraction_is_covered_by_add(self) -> None:
        rng = random.Random(7)
        taps = (6, 19)
        k = recurrence.keystream(taps, [rng.randrange(N) for _ in taps], 600)
        cipher = [(p - x) % N for p, x in zip(PLAIN[:600], k)]
        self.assertEqual(recurrence.run(cipher, taps, Q, mode="add").verdict, "fire")

    def test_flat_noise_is_excluded(self) -> None:
        rng = np.random.default_rng(8)
        for taps in ((13,), (6, 19), (20, 3, 17)):
            res = recurrence.run(rng.integers(0, N, 2_000).tolist(), taps, Q)
            self.assertEqual(res.verdict, "excluded")

    def test_bad_input_refused(self) -> None:
        with self.assertRaises(ValueError):
            recurrence.run([], (3,), Q)
        with self.assertRaises(ValueError):
            recurrence.run([1, 2], (3,), Q, mode="sub")
        with self.assertRaises(ValueError):
            recurrence.run([1, 2], (3,), [1.0 / 30] * 30)


if __name__ == "__main__":
    unittest.main()
