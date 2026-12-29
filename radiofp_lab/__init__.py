"""Exact-arithmetic toy models around DC-offset radio fingerprinting.

Source numbers (abstract only, arXiv:2612.40416): 12 same-model SDRs,
median accuracy 0.9915 from a single 2.8 ms frame using DC offset,
~1.1% of full DAC scale bias moves the offset onto another radio,
16 of 18 reimplemented RFFI classifiers collapse after the move
(11 of them never mention DC offset in their papers).
Everything else here is a self-built toy formalisation.
"""
from fractions import Fraction
import math

ACC = Fraction(9915, 10000)          # 0.9915 median accuracy
N_RADIOS = 12
FRAME_MS = Fraction(28, 10)          # 2.8 ms
BIAS = Fraction(11, 1000)            # 1.1% of full DAC scale
COLLAPSED = 16
CLASSIFIERS = 18
NEVER_MENTION = 11


def chance(n=N_RADIOS):
    return Fraction(1, n)


def error_rate(acc=ACC):
    return 1 - acc


def lift_over_chance(acc=ACC, n=N_RADIOS):
    return acc / chance(n)


def headroom_closed(acc=ACC, n=N_RADIOS):
    """Fraction of the chance->perfect gap closed by acc."""
    return (acc - chance(n)) / (1 - chance(n))


def identity_bits(n=N_RADIOS):
    return math.log2(n)


def bias_power_ratio(bias=BIAS):
    """Power of a constant bias relative to full-scale power (exact)."""
    return bias * bias


def bias_power_db(bias=BIAS):
    return 10 * math.log10(float(bias_power_ratio(bias)))


def headroom_loss_db(bias=BIAS):
    """Rescaling signal to 1-bias to avoid clipping: power loss in dB."""
    return 20 * math.log10(float(1 - bias))


def bias_in_lsb(bits, bias=BIAS):
    """Bias magnitude in DAC LSBs for a `bits`-bit converter (full scale
    taken as the whole code range)."""
    return bias * (2 ** bits)


def lsb_fraction(bits):
    return Fraction(1, 2 ** bits)


def dc_estimate_std(sigma, n_samples):
    """Std of the sample mean (DC estimate) for iid noise sigma."""
    return sigma / math.sqrt(n_samples)


def frames_to_halve_std():
    return 4  # std ~ 1/sqrt(N): halving needs 4x samples


def samples_in_frame(rate_hz, frame_ms=FRAME_MS):
    return Fraction(rate_hz) * frame_ms / 1000


def collapse_fraction():
    return Fraction(COLLAPSED, CLASSIFIERS)


def never_mention_share_of_collapsed():
    return Fraction(NEVER_MENTION, COLLAPSED)


def never_mention_share_of_all():
    return Fraction(NEVER_MENTION, CLASSIFIERS)


def survivors():
    return CLASSIFIERS - COLLAPSED


def wilson_interval(k, n, z=1.959964):
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return centre - half, centre + half


def q_function(x):
    return 0.5 * math.erfc(x / math.sqrt(2))


def pairwise_separation_sigma(acc=ACC, n=N_RADIOS):
    """Toy: error = (n-1)*Q(d/(2 sigma)) (union bound over rivals).
    Solve for d/sigma by bisection."""
    target = float(error_rate(acc)) / (n - 1)
    lo, hi = 0.0, 20.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if q_function(mid / 2) > target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def accuracy_at_separation(d_sigma, n=N_RADIOS):
    return max(0.0, 1 - (n - 1) * q_function(d_sigma / 2))


def impersonation_bias(own, target):
    """Complex bias to add: target - own (tuples of Fractions)."""
    return (target[0] - own[0], target[1] - own[1])


def max_pairwise_distance(radius):
    """Two offsets in a disk of given radius: worst-case distance."""
    return 2 * radius


def mean_pairwise_distance_disk(radius):
    """Mean distance between two uniform points in a disk: 128R/(45 pi)."""
    return 128 * float(radius) / (45 * math.pi)


def removal_dimension_loss(n_samples):
    """Removing the mean deletes 1 complex dimension out of n_samples."""
    return Fraction(1, n_samples)


def mixed_accuracy(w_dc, acc_dc=ACC, acc_rest=Fraction(1, 2)):
    """Toy classifier leaning on DC with weight w: after the offset is
    moved onto a rival, the DC part votes for the rival (toy acc_rest
    for the remaining features in a pairwise contest)."""
    return w_dc * 0 + (1 - w_dc) * acc_rest


def census_bias_power():
    rows = []
    for pct in [Fraction(1, 1000), Fraction(1, 200), BIAS,
                Fraction(1, 50), Fraction(1, 20), Fraction(1, 10)]:
        rows.append((pct, bias_power_ratio(pct), bias_power_db(pct),
                     headroom_loss_db(pct)))
    return rows


def census_radios():
    rows = []
    for n in [2, 4, 8, 12, 24, 48, 96]:
        rows.append((n, chance(n), headroom_closed(ACC, n),
                     identity_bits(n)))
    return rows


def census_dac():
    return [(b, bias_in_lsb(b), lsb_fraction(b)) for b in (8, 10, 12, 14, 16)]


def census_separation():
    return [(d, accuracy_at_separation(d)) for d in (2, 3, 4, 5, 6, 7)]
