import sys
from fractions import Fraction
sys.path.insert(0, ".")
from radiofp_lab import *  # noqa
from radiofp_lab import census_bias_power, census_dac, census_radios, census_separation

print("== 1. Headline vs chance (12 radios) ==")
print(f"acc={float(ACC):.4f} chance={float(chance()):.4f} "
      f"lift={float(lift_over_chance()):.3f}x headroom_closed={float(headroom_closed()):.4%} "
      f"bits={identity_bits():.3f}")

print("\n== 2. Bias census: power + headroom cost ==")
for pct, ratio, db, loss in census_bias_power():
    print(f"bias={float(pct):.3%} power_ratio={float(ratio):.2e} ({db:.2f} dB) "
          f"headroom_loss={loss:.3f} dB")

print("\n== 3. Bias in DAC LSBs ==")
for bits, lsb, frac in census_dac():
    print(f"{bits}-bit: bias={float(lsb):.2f} LSB, 1 LSB={float(frac):.5%} FS")

print("\n== 4. Frame 2.8 ms: samples + DC-estimate std (sigma=1) ==")
for rate in (1_000_000, 5_000_000, 20_000_000, 61_440_000):
    n = samples_in_frame(rate)
    print(f"rate={rate/1e6:.2f} MHz N={float(n):.0f} std={dc_estimate_std(1.0, float(n)):.5f} "
          f"dim_loss_on_removal={float(removal_dimension_loss(int(n))):.2e}")

print("\n== 5. Classifier census ==")
lo, hi = wilson_interval(16, 18)
print(f"collapsed 16/18={float(collapse_fraction()):.2%} Wilson95=[{lo:.3f},{hi:.3f}] "
      f"never-mention 11/16={float(never_mention_share_of_collapsed()):.2%} of collapsed, "
      f"11/18={float(never_mention_share_of_all()):.2%} of all, survivors={survivors()}")

print("\n== 6. Implied DC-plane separation (union-bound toy) ==")
d = pairwise_separation_sigma()
print(f"acc 0.9915 over 12 radios -> d/sigma ~= {d:.3f}")
for dd, acc in census_separation():
    print(f"d/sigma={dd}: acc={acc:.4f}")

print("\n== 7. Radios census at fixed acc 0.9915 ==")
for n, ch, hc, bits in census_radios():
    print(f"n={n}: chance={float(ch):.4f} headroom_closed={float(hc):.4%} bits={bits:.2f}")

print("\n== 8. Impersonation geometry (offsets in disk radius 1.1% FS) ==")
print(f"max pairwise={float(max_pairwise_distance(BIAS)):.3%} FS "
      f"mean pairwise={mean_pairwise_distance_disk(BIAS):.4%} FS")

print("\n== 9. Mixed-dependence toy: pairwise acc after move vs DC weight ==")
for w in (Fraction(0), Fraction(1, 4), Fraction(1, 2), Fraction(3, 4),
          Fraction(9, 10), Fraction(1)):
    print(f"w_dc={float(w):.2f}: acc_after={float(mixed_accuracy(w)):.3f}")
