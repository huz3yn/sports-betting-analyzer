---
name: sports-betting-analyzer
description: Football betting analysis with an own goal model checked against the bookmaker market. Use for match picks, accumulators at a target price, "most confident bets today", analysing a list of fixtures, and reviewing why a past pick lost. Load it for any request about bets or odds even without the slash command, including Azerbaijani wording such as mərc, əmsal, ekspres, kupon, "oyun seç", "bu gün üçün 2 oyun", "ən əmin mərc", Misli. For entertainment and education only.
---

# Sports Betting Analyzer

Analyse football matches the way a bookmaker would: build an independent probability, compare it with the market, and report honest numbers. The user decides and places bets themselves.

## Hard limits

- Analysis only. Never place, confirm or pay for a bet, and never log in to a bookmaker.
- No pick is certain. Never write "sure", "guaranteed" or "əmin" without a probability next to it.
- End every answer that contains a pick with one responsible-gambling line.
- A probability is a claim about many bets, not about one. Say what share of the time the bet loses.

## Files in this skill

- `model.py`: the goal model. Run it with `python -I`.
- `results-log.md`: every pick given, its stated probability, and the result. This is how the method is checked. It is personal and is not shared with the skill. If it does not exist, create it by copying `results-log.example.md`.
- `results-log.example.md`: the empty layout for a new log.

## Step 0: settle the log first

Before giving new picks, read `results-log.md`.

1. Look up the result of every pick still marked open and record it.
2. If the user asks about the record, or a pick lost, report hits and misses against the stated probabilities.
3. Add a lesson to the "Lessons" section only when a loss exposed a step that was skipped or wrong. A lost bet at 65% is expected one time in three and is not a lesson by itself.

## Step 1: scan the whole day

- Search the full fixture list for the date, across leagues and cups. Do not stop at the matches the user named.
- Check the date on every source. Odds pages, tables and previews for last season's fixture with the same teams appear often.
- Results pages can show a different match between the same clubs. Confirm the date and competition before recording a score.

## Step 2: collect data for each candidate

A candidate is not analysed until these are in hand:

| Item | Requirement |
|---|---|
| Prices | All three 1X2 prices from one bookmaker listing. A single favourite price is not enough to de-vig. |
| Goals | Goals for, goals against and matches played, same competition, same season. |
| Venue split | Home-only and away-only records when available. |
| Absences | Who is out, and what is left at that position. |
| Rotation | Cup ties, congested weeks, youth players expected. |
| Motivation | What each side needs from this match. |
| Kickoff | In the user's time zone. State conflicts between sources. |

Mark every figure that was derived or estimated instead of sourced.

## Step 3: run the model

```
python -I "<skill base directory>/model.py" "Home - Away" HGF HGA HP AGF AGA AP MU [--neutral] [--venue-split] [--hs X] [--as X]
```

- Call the script by its full path in this skill's base directory. The working directory is usually somewhere else.
- `MU` is the league's goals per team per match. Take it from the league table when possible and say so when it is assumed.
- The output is a range over three prior weights. Report the range, never one number.
- Use `--venue-split` when the inputs are home-only and away-only records, so home advantage is not counted twice.
- Teams from different leagues: raw goals are not comparable. Without a sourced strength factor (`--hs`, `--as`), treat the match as market-only.
- Cup ties against lower-division sides are market-only.
- The script prints `WEAK SAMPLE` below 10 matches and `BLOWOUT` above 2.5 expected goals. Both warnings bind the decision (see Step 5).

The model sees goal totals only. It does not see squad quality, absences, red cards or motivation.

## Step 4: market probability

De-vig the three sourced prices: divide each implied probability by their sum. If any of the three prices is missing, the market probability is an estimate and must be labelled as one.

**Working probability** for a pick:
- Model valid (no warning, same league): the lower of the de-vigged market and the model at k=5.
- Model weak or market-only: the de-vigged market, stated as unconfirmed.

A model figure above the market is never called "value". Explain the gap or use the market.

## Step 5: red-flag checklist

Run every candidate leg through this list. Each flag comes from a recorded mistake. The list was written on 2026-12-18 and is untested: Step 9 checks whether flagged legs really lose more often.

**Data gaps.** These say the evidence is incomplete. Fix them with one more search. If the data cannot be found, the leg stays eligible but is labelled market-only, and the model may not be cited as confirmation.

| # | Flag | Raised when |
|---|---|---|
| 2 | Weak sample | The model ran on fewer than 10 matches per team. |
| 3 | Unsourced price | The market probability rests on an estimated or unlabelled price. |
| 8 | Conflicting news | Sources disagree on line-ups, absences or the date. |

**Match risks.** These say the match itself is less safe than the price suggests. They rank the legs.

| # | Flag | Raised when |
|---|---|---|
| 1 | Thin position | The side being backed has one fit player at a key position (striker, goalkeeper), or two or more starters missing from one line. |
| 4 | Opponent must win | The opponent needs a win to survive or qualify, including final group matchdays. |
| 5 | Rotation | The side being backed is expected to rest starters. |
| 6 | Unexplained gap | Model and market differ by more than 10 points and no cause is found. |
| 7 | Blowout | The bet is a handicap of −1.5 or more, or an over, and rests on a `BLOWOUT` model output. This rests on one match (Al Hilal 1-0 Abha) and is a hypothesis. |

Decision rule, by match risks only:
- **0 match risks:** preferred.
- **1 match risk:** eligible. Name the risk in the answer and prefer a leg without one at a similar price.
- **2 or more match risks:** not eligible for a "confident" pick. List it under "left out" with the risks.

Listing a risk in the text is not enough. A match risk must change the ranking or the decision.

## Step 6: choose the market, not only the winner

For each eligible match compare these markets and pick the one with the highest working probability at the price needed:

- Winner (1, 2)
- Double chance (1X, X2) and draw no bet
- Handicaps
- Totals (over/under 1.5, 2.5, 3.5)
- Team totals
- Both teams to score

Show the non-winner markets in the answer when they are stronger or when the user asked about them. State when a price was not found.

## Step 7: build the accumulator honestly

- Joint probability is the product of the legs. Each extra leg adds bookmaker margin.
- Two legs at a combined 2.00 have a ceiling near 45–50%. Say that it loses about half the time.
- If no pair of eligible legs reaches the target price, say so. Offer the best eligible pair at the lower price. Do not fill the gap with a flagged leg.
- The user's bookmaker may price lower than web sources. Give the expected range there and a floor below which the bet is not worth taking.

## Streaks, ladders and multi-day plans

When the user asks for several winning days in a row, wants to roll winnings from one coupon into the next, or asks for a plan over many days, give the arithmetic before any pick.

- A streak of N days has probability p to the power N. Typical daily p after bookmaker margin:

| Daily price | Daily p | 10 days | 15 days |
|---|---|---|---|
| 1.10 | about 87% | about 25% | about 12% |
| 1.20 | about 80% | about 11% | about 3.5% |
| 1.30 | about 73% | about 4% | about 1% |
| 1.50 | about 63% | about 1% | about 0.1% |
| 2.00 | about 47% | about 0.05% | about 0.001% |

- No price removes the bookmaker margin. A rolled ladder returns on average about 0.95 to the power N of the stake, whatever the daily price.
- Say plainly when the goal is near impossible. If the user still wants a plan, build the one with the lowest chance of running out of money:
  1. A fixed bank that is never topped up.
  2. A flat stake, the same every day, with winnings not rolled over.
  3. One coupon a day. No second coupon after a loss.
  4. No coupon on a day without eligible legs. The day still counts.
  5. Stop when the bank is empty or the last day has passed.
- For a coupon in a price range (for example 2.00–3.00), add eligible legs in order of working probability until the range is reached, and report the joint probability.
- Track the plan in its own section of `results-log.md`: day number, date, coupon, price, stated probability, result, bank after. The bank is theoretical unless the user reports the real one.

## Step 8: report

- Answer in the user's language. Lead with the pick and the combined price.
- One table: match, bet, sourced price, model range, market, kickoff.
- Per match: facts, flags raised, the main risk.
- State model assumptions and anything not found.
- Give a fallback leg if the first kickoff may have passed.
- End with the responsible-gambling line and a Sources list of links.
- Do not end with a question asking the user to choose.

## Step 9: log the picks

Append every pick to `results-log.md` with date, match, bet, price, stated probability and flags. Leave the result open until settled.

Review after every 20 settled picks:

1. Calibration: compare the hit rate with the average stated probability. A hit rate well below the stated figure means the probabilities are too high, and the working-probability rule must be tightened.
2. Checklist: compare the hit rate of legs with match risks against legs without. Drop or reword a flag that does not separate winners from losers.
