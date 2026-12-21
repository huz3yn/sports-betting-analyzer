"""Goal model for the sports-betting-analyzer skill.

Independent Poisson with a Dixon-Coles low-score correction. Team rates are
regressed toward the league mean, and every figure is printed for three prior
weights (k = 2, 5, 8) so the output is a range, never a single number.

Usage:
  python -I model.py "Home - Away" HGF HGA HP AGF AGA AP MU [options]

  HGF HGA HP   home team goals for, goals against, matches played
  AGF AGA AP   away team goals for, goals against, matches played
  MU           league mean goals per team per match (total goals per match / 2)

Options:
  --neutral       no home advantage (neutral venue)
  --venue-split   inputs are home-only / away-only records, so the home
                  advantage is already inside them and is not applied again
  --hs X --as X   strength multipliers on the home / away attack for teams from
                  different leagues (1.0 = same level). Without a sourced value
                  the output is not valid for cross-league matches.
  --rho X         Dixon-Coles correlation, default -0.08 (more 0-0 and 1-1)

Limits: goal totals only. No xG, no squad quality, no absences, no red cards,
no motivation. The output is one input to the decision, not the decision.
"""
import argparse
import math

MIN_SAMPLE = 10      # matches per team below which the output is "weak"
BLOWOUT_XG = 2.5     # expected goals above which the model tends to overshoot


def pois(lam, k):
    return math.exp(-lam) * lam ** k / math.factorial(k)


def rate(goals, played, mu, k):
    """Goals per match relative to league mean, regressed with prior weight k."""
    return (goals + k * mu) / (played + k) / mu


def tau(i, j, lh, la, rho):
    """Dixon-Coles adjustment for the four low scores."""
    if i == 0 and j == 0:
        return 1 - lh * la * rho
    if i == 0 and j == 1:
        return 1 + lh * rho
    if i == 1 and j == 0:
        return 1 + la * rho
    if i == 1 and j == 1:
        return 1 - rho
    return 1.0


def run(a, k):
    att_h, def_h = rate(a.hgf, a.hp, a.mu, k), rate(a.hga, a.hp, a.mu, k)
    att_a, def_a = rate(a.agf, a.ap, a.mu, k), rate(a.aga, a.ap, a.mu, k)
    home_f, away_f = (1.0, 1.0) if (a.neutral or a.venue_split) else (1.10, 0.90)
    lh = a.mu * att_h * def_a * home_f * a.hs
    la = a.mu * att_a * def_h * away_f * getattr(a, "as")
    r = dict.fromkeys(
        "H D A o15 o25 o35 u25 u35 btts h2 a2 h_ah15 a_ah15".split(), 0.0)
    for i in range(15):
        for j in range(15):
            p = pois(lh, i) * pois(la, j) * tau(i, j, lh, la, a.rho)
            if i > j:
                r["H"] += p
            elif i == j:
                r["D"] += p
            else:
                r["A"] += p
            t = i + j
            if t >= 2: r["o15"] += p
            if t >= 3: r["o25"] += p
            if t >= 4: r["o35"] += p
            if t <= 2: r["u25"] += p
            if t <= 3: r["u35"] += p
            if i and j: r["btts"] += p
            if i >= 2: r["h2"] += p
            if j >= 2: r["a2"] += p
            if i - j >= 2: r["h_ah15"] += p
            if j - i >= 2: r["a_ah15"] += p
    return lh, la, r


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("name")
    for f in ("hgf", "hga"):
        p.add_argument(f, type=float)
    p.add_argument("hp", type=int)
    for f in ("agf", "aga"):
        p.add_argument(f, type=float)
    p.add_argument("ap", type=int)
    p.add_argument("mu", type=float)
    p.add_argument("--neutral", action="store_true")
    p.add_argument("--venue-split", action="store_true")
    p.add_argument("--hs", type=float, default=1.0)
    p.add_argument("--as", type=float, default=1.0)
    p.add_argument("--rho", type=float, default=-0.08)
    a = p.parse_args()

    print(a.name)
    warn = []
    if min(a.hp, a.ap) < MIN_SAMPLE:
        warn.append(f"WEAK SAMPLE: {min(a.hp, a.ap)} matches (< {MIN_SAMPLE}). "
                    "This output cannot confirm a pick.")
    blowout = False
    for k in (2, 5, 8):
        lh, la, r = run(a, k)
        blowout = blowout or max(lh, la) > BLOWOUT_XG
        dnb_h = r["H"] / (r["H"] + r["A"])
        print(f"  k={k}: xG {lh:.2f}-{la:.2f} | 1 {r['H']:.0%} X {r['D']:.0%} 2 {r['A']:.0%}"
              f" | 1X {r['H'] + r['D']:.0%} X2 {r['D'] + r['A']:.0%}"
              f" | DNB1 {dnb_h:.0%} DNB2 {1 - dnb_h:.0%}"
              f" | O1.5 {r['o15']:.0%} O2.5 {r['o25']:.0%} O3.5 {r['o35']:.0%}"
              f" U2.5 {r['u25']:.0%} U3.5 {r['u35']:.0%} BTTS {r['btts']:.0%}"
              f" | home2+ {r['h2']:.0%} away2+ {r['a2']:.0%}"
              f" | AH1 -1.5 {r['h_ah15']:.0%} AH2 -1.5 {r['a_ah15']:.0%}")
    if blowout:
        warn.append(f"BLOWOUT: expected goals above {BLOWOUT_XG}. The model overshoots "
                    "mismatches. Do not back handicaps of -1.5 or more, or overs, on "
                    "this output alone.")
    for w in warn:
        print("  ! " + w)


if __name__ == "__main__":
    main()
