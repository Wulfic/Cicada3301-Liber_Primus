"""Is the key stream a linear recurrence mod 29, allowing re-keys and slips? (TODO stage AL)

Model. The key obeys k_i = a_1·k_{i−1} + … + a_m·k_{i−m} (mod 29) with a_m ≠ 0, and the cipher is c_i = p_i + k_i.
At each step the key is the recurrence's next value with probability 1 − ε, or with probability ε a free value
(uniform over 29), which then enters the register. That one term absorbs feedback re-keys (the anti-doublet
replacement is fed back), glitches (one wrong value, the register untouched) and slips (a skipped or repeated value).

The state is the last m key values, 29^m states, with a uniform prior: the register's start is unknown. Emissions are
29·q(c_i − k_i), with q the plaintext unigram model, so the result is log LR against "c is uniform noise".

Exact inference, nothing fitted. Under that null E[LR_{i+1} / LR_i | past] = 1 for every key law, so LR is a
non-negative martingale with mean 1, and Ville's inequality gives P(LR ever reaches e^T) ≤ e^−T. A threshold checked
at every checkpoint therefore keeps the bound of a final-value rule. Under the model itself 1/LR is a martingale, so
P(LR ever falls to e^−X) ≤ e^−X if the model is exact (the controls measure how far that holds when it is not).

Modes. Subtraction c = p − k is addition with key −k, and −k obeys the same recurrence. Beaufort c = k − p is addition
on −c. So two modes cover all three: "add" scores c, "beaufort" scores −c.

Implementation. The state index is s = k_{i−1} + 29·k_{i−2} + … + 29^{m−1}·k_{i−m}. The recurrence step is a
permutation of the states (a_m ≠ 0 makes it invertible), so it is a gather. The ε step sums out the oldest value and
spreads the result over the 29 new values (the row-sum trick). Normalisation runs every `check` runes.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass
from functools import lru_cache
from itertools import product

import numpy as np

from .gematria import N

EPS = 0.03            # ≈ the re-key rate C8 implies: 0.81 × 3.45 % ≈ 2.8 %
CHECK = 8             # runes between checkpoints
FIRE = 30.0           # nats
EXCLUDE = -10.0       # nats
MAX_ORDER = 3
MODES = ("add", "beaufort")


def tap_vectors(order: int) -> list[tuple[int, ...]]:
    """Every (a_1, …, a_m) with a_m ≠ 0: 28, 812 and 23,548 vectors for m = 1, 2, 3."""
    if not 1 <= order <= MAX_ORDER:
        raise ValueError(f"order must be 1..{MAX_ORDER}, got {order}")
    return [a for a in product(range(N), repeat=order) if a[-1] != 0]


def next_key(state: Sequence[int], taps: Sequence[int]) -> int:
    """The recurrence's next value; state[j] is k_{i−1−j}."""
    if len(state) != len(taps):
        raise ValueError("state and taps differ in length")
    return sum(a * k for a, k in zip(taps, state)) % N


def keystream(taps: Sequence[int], init: Sequence[int], length: int) -> list[int]:
    """`length` values continuing the register `init` (init[j] = k_{−1−j}), no re-keys."""
    state = list(init)
    out = []
    for _ in range(length):
        k = next_key(state, taps)
        out.append(k)
        state = [k] + state[:-1]
    return out


@lru_cache(maxsize=None)
def _states(order: int) -> np.ndarray:
    s = np.arange(N ** order, dtype=np.int64)
    return np.stack([(s // N ** j) % N for j in range(order)])     # row j = k_{i−1−j}


def gather_index(taps: Sequence[int]) -> np.ndarray:
    """src such that alpha[src][s'] is the mass of the state whose recurrence step lands on s'."""
    taps = tuple(int(a) % N for a in taps)
    m = len(taps)
    if not 1 <= m <= MAX_ORDER or taps[-1] == 0:
        raise ValueError(f"taps must have length 1..{MAX_ORDER} and a nonzero last tap, got {taps}")
    digits = _states(m)
    s = np.arange(N ** m, dtype=np.int64)
    nxt = (np.asarray(taps, dtype=np.int64) @ digits) % N
    dest = nxt + N * (s % N ** (m - 1))
    src = np.empty_like(s)
    src[dest] = s
    return src


def emission_table(q: Sequence[float]) -> np.ndarray:
    """table[c, k] = 29·q((c − k) mod 29)."""
    q = np.asarray(q, dtype=float)
    if q.shape != (N,) or abs(q.sum() - 1.0) > 1e-9 or (q <= 0).any():
        raise ValueError("q must be a positive distribution over the 29 runes")
    c = np.arange(N)[:, None]
    k = np.arange(N)[None, :]
    return N * q[(c - k) % N]


@dataclass(frozen=True)
class Result:
    verdict: str      # "fire", "excluded" or "open" (the section ended between the thresholds)
    log_lr: float     # at the stopping checkpoint, or at the end
    used: int         # runes consumed
    low: float        # lowest checkpoint value before the stop
    high: float       # highest checkpoint value before the stop


def run(cipher: Sequence[int], taps: Sequence[int], q: Sequence[float], *, mode: str = "add", eps: float = EPS,
        check: int = CHECK, fire: float | None = FIRE, exclude: float | None = EXCLUDE) -> Result:
    """Forward algorithm with checkpoints every `check` runes and at the end.

    It stops at the first checkpoint with log LR ≥ `fire` or ≤ `exclude`. Pass None for both to score the whole
    cipher. `cipher` is the raw ciphertext; mode "beaufort" negates it here.
    """
    if mode not in MODES:
        raise ValueError(f"unknown mode {mode!r}; expected one of {MODES}")
    if not 0.0 <= eps <= 1.0:
        raise ValueError("eps must be in [0, 1]")
    if check < 1:
        raise ValueError("check must be ≥ 1")
    if not len(cipher):
        raise ValueError("run: empty cipher")
    c = np.asarray(cipher, dtype=np.int64) % N
    if mode == "beaufort":
        c = (-c) % N
    src = gather_index(taps)
    size = len(src)
    rows = size // N
    table = emission_table(q)
    alpha = np.full(size, 1.0 / size)
    total, low, high = 0.0, math.inf, -math.inf
    n = len(c)
    for i in range(n):
        spread = alpha.reshape(N, rows).sum(axis=0) * (eps / N)
        alpha = alpha[src] * (1.0 - eps)
        alpha = (alpha.reshape(rows, N) + spread[:, None]) * table[c[i]][None, :]
        alpha = alpha.ravel()
        if (i + 1) % check == 0 or i + 1 == n:
            norm = float(alpha.sum())
            if not norm > 0.0:
                raise ArithmeticError(f"forward mass vanished at position {i}")
            total += math.log(norm)
            alpha /= norm
            if fire is not None and total >= fire:
                return Result("fire", total, i + 1, low, high)
            if exclude is not None and total <= exclude:
                return Result("excluded", total, i + 1, low, high)
            low, high = min(low, total), max(high, total)
    return Result("open", total, n, low, high)


def log_lr(cipher: Sequence[int], taps: Sequence[int], q: Sequence[float], *, mode: str = "add",
           eps: float = EPS) -> float:
    """log LR of the whole cipher, no stopping."""
    return run(cipher, taps, q, mode=mode, eps=eps, fire=None, exclude=None).log_lr


def brute_log_lr(cipher: Sequence[int], taps: Sequence[int], q: Sequence[float], *, eps: float = EPS) -> float:
    """Reference: the same LR by enumerating every initial state and every key sequence (tiny inputs only)."""
    m = len(taps)
    n = len(cipher)
    if N ** (m + n) > 2_000_000:
        raise ValueError("brute_log_lr: input too large to enumerate")
    total = 0.0
    for init in product(range(N), repeat=m):
        for ks in product(range(N), repeat=n):
            state = list(init)
            w = 1.0 / N ** m
            for ci, k in zip(cipher, ks):
                prior = (1.0 - eps) * (k == next_key(state, taps)) + eps / N
                w *= prior * N * q[(ci - k) % N]
                state = [k] + state[:-1]
            total += w
    return math.log(total)
