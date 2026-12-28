# Theory note: forecast error under a cap and under a price

2026-12-25. Draft, checked by hand only. Statements are for one planning step with a fixed set of plans; hourly re-planning is covered by experiments, not by these proofs.

**Setting.** X: set of plans. T(x): finish time. a(x) >= 0: energy by hour and area. c: true carbon intensity. The planner sees c + e. Emissions are a(x).c. F(B) = min { T(x) : a(x).c <= B }, the trade-off curve.

## 1. Price: the loss is at most a product of two small terms

Let J(x) = T(x) + p a(x).c, let x* minimise J, and let y minimise T(x) + p a(x).(c + e).

**Proposition 1.** 0 <= J(y) - J(x*) <= p (a(x*) - a(y)).e.
*Proof.* y is best under c + e: T(y) + p a(y).c + p a(y).e <= T(x*) + p a(x*).c + p a(x*).e. Rearrange. The left inequality is the definition of x*.

**Consequences.**
- (a) An error that is equal in all hours and areas costs nothing if both plans use the same energy. Only errors that change the *order* of hours and areas matter.
- (b) If X is finite and x* is better than every other plan by at least G > 0, the loss is exactly zero while p |(a(x*) - a(x)).e| < G for all x.
- (c) If J(x) - J(x*) >= (k/2) |a(x) - a(x*)|^2 for all x in X, then J(y) - J(x*) <= (2 p^2 / k) |e|^2. *Proof.* With r = |a(y) - a(x*)|: (k/2) r^2 <= p r |e|, so r <= 2 p |e| / k; insert in Proposition 1.

Known results: this is the standard argument for planning on a forecast with a linear objective; faster-than-first-order rates are in Hu, Kallus, Mao (2022). Not our theorem.

## 2. Cap: the margin costs finish time in proportion

The planner may only choose plans with a(x).(c + e) <= B - m. The margin m is set so that a(x).c <= B holds with, say, 90% certainty; for errors of a given shape it is proportional to the size of the error.

**Proposition 2.** Let F be convex near B and let q >= 0 be the marginal carbon price there, -q a subgradient of F at B. Any plan x the planner may choose has T(x) >= F(B) + q (m + a(x).e).
*Proof.* a(x).c <= B - m - a(x).e. F does not increase in B, so T(x) >= F(a(x).c) >= F(B - m - a(x).e) >= F(B) + q (m + a(x).e).

So the mean finish time exceeds F(B) by at least q (m - b), where b = -E[a(x).e] is the average amount by which emissions of the chosen plan are underestimated. With b small against m, the loss is first order in the size of the error.

**What this does not say.** At the emissions that a capped plan *really causes*, the first-order term cancels: T(x) + q a(x).c >= F(B) + q B only. The loss is one of finish time at the same *allowed* emissions. A capped system also emits less than allowed. Both numbers must be reported.

**Convexity.** Real trade-off curves of schedules have steps. The statement holds for the lower convex envelope of F, which a stream of many workflows approaches by mixing plans.

## 2b. A wrong price costs a product of two small terms

A shared budget works through a price that must be found online, so it is never exactly right.

**Proposition 3.** Let x minimise T + p E and y minimise T + p' E, with E(x) = a(x).c. Then 0 <= [T(y) + p E(y)] - [T(x) + p E(x)] <= (p' - p) (E(x) - E(y)).
*Proof.* y is best at p': T(y) + p' E(y) <= T(x) + p' E(x). Add (p - p') E(y) to both sides and subtract T(x) + p E(x).

If emissions react smoothly to the price, E(x) - E(y) is itself of the order of p' - p, and the loss is second order. What does *not* cancel is the total: E(y) differs from E(x) to first order, so a wrong price misses the budget to first order. This is why the price has to be corrected as emissions are observed, and why the budget must be checked separately (Part P, N1).

Both errors together (forecast error e, wrong price p'): loss <= (p' - p)(E(x) - E(y)) + p' (a(x) - a(y)).e. *Proof.* As above, with T(y) + p' a(y).(c + e) <= T(x) + p' a(x).(c + e).

## 3. One budget for n workflows

Let e_i be the error in emissions of workflow i, with standard deviation sd and correlation r between any two. The budget for the sum needs the margin z sd(sum e_i) = z sd sqrt(n (1 + (n - 1) r)). Per workflow this is

  z sd sqrt((1 + (n - 1) r) / n),

which falls from z sd (n = 1) towards z sd sqrt(r). *Proof.* Variance of a sum.

Pilot 12 shows both limits: within a group submitted at the same time the errors hardly cancel (spread 17.8% for one workflow against 14.8% for a group of 87, German), so r is high there. Over half a year the total was off by -0.9% and +3.1%.

## 4. What follows for design

| | Cap per workflow | Price from a shared budget |
|---|---|---|
| Cost of forecast error in finish time, same allowed emissions | first order | second order, plus the error in finding the price |
| Limit kept for each workflow | about 90% of cases | no: a workflow may emit more or less |
| Limit kept for the stream | yes, with emissions left unused | close to the target; can be exceeded (up to 1 to 2% in pilot 11) |

The framing is Weitzman's (1974): with uncertainty, price and quantity limits are not equivalent. New here, as far as our searches show: the statement for workflow plans with re-planning, its measured size on real grids, and a method that keeps the quantity limit for the stream while each workflow sees a price.

## To check by experiment (pilot 14)
1. Loss against error size: slopes near 1 for caps and near 2 for a price.
2. Size at the real forecast error.
