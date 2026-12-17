# Quant methods: five equations that harden a signal

Quantitative funds do not have better traders; they have better filters, better sizing and better
accounting for uncertainty. These five tools are how that is built. None of them creates an edge:
they filter a signal that already has an economic hypothesis, size it, classify the regime, stress
it and update it. Applied to noise they only make the noise look sophisticated.

Every rule of this plugin still applies: frozen parameters are fitted on data that ends before the
first validation window, every configuration is a trial for the Deflated Sharpe, and the sealed
holdout is never read. The folds roll, so the training window of a later fold overlaps an earlier
validation window: fitting on it leaks too (see Frozen parameters in `SKILL.md`). A smoother, a
full-sample fit or a posterior computed with validation data is look-ahead, even when the formula
looks innocent.

---

## 1. Kalman filter — the denoised state

Local-level model (random walk plus observation noise):

```
x_t   = x_{t-1} + w_t,   w_t ~ N(0, Q)
z_t   = x_t + v_t,       v_t ~ N(0, R)

predict:  x̂_t⁻ = x̂_{t-1}          P_t⁻ = P_{t-1} + Q
update:   K_t  = P_t⁻ / (P_t⁻ + R)
          x̂_t  = x̂_t⁻ + K_t (z_t − x̂_t⁻)
          P_t  = (1 − K_t) P_t⁻
```

For a trend-following or hedge use, carry a state vector (level and slope) and the general form:

```
x̂_t⁻ = F x̂_{t-1}        P_t⁻ = F P_{t-1} Fᵀ + Q
K_t  = P_t⁻ Hᵀ (H P_t⁻ Hᵀ + R)⁻¹
x̂_t  = x̂_t⁻ + K_t (z_t − H x̂_t⁻)
P_t  = (I − K_t H) P_t⁻
```

**What it gives.** A latent price/trend with the wick and tick noise removed, and the gap between
the observed price and that state (`close / x̂_t − 1`), which is often a cleaner displacement
measure than raw price. In a local linear trend, the slope is a causal velocity.

**How to use it here.** Implement the recursion in `features.py` as a `signal` or `state` family
(`kalman_gap`, `kalman_slope`, `kalman_innovation`). Fix `Q` and `R` on data before the first validation
window (MLE or a declared prior) and hard-code them, or estimate them with an expanding window; never from the full
sample. The filter runs forward from the first bar, so a truncated history reproduces the same
prefix.

**Pitfall.** The Rauch-Tung-Striebel **smoother** uses future observations: it is look-ahead and its
output must never be a feature. A Kalman filter is causal; a Kalman smoother is not.

---

## 2. GARCH(1,1) — the next move's violence

```
σ²_{t+1} = ω + α ε²_t + β σ²_t,        ε_t = r_t − μ
```

Constraints: `ω > 0`, `α, β ≥ 0`, `α + β < 1`; unconditional variance `ω / (1 − α − β)`.

**What it gives.** A one-step-ahead volatility forecast, i.e. how violent the next bars are likely
to be before they are. Direction comes from the signal; GARCH only says how much room to give it.

**How to use it here.** A `state` family (`garch_vol`, `garch_vol_ratio = σ_t / ATR_t`,
`garch_z = r_t / σ_t`). Fit `μ, ω, α, β` by maximum likelihood on **data before the first validation
window**, freeze them and filter forward. Use the forecast as an entry gate ("no trades in the top
volatility decile", or only when `garch_vol_ratio` says the stop is wide enough) or to
standardize returns before the model. Stop distance and position size come from the risk profile
(the structural level of the strategy plus the profile's buffer, or the ATR multiple) and the
backtest applies them to every strategy; a strategy cannot change the buffer, the multiple or the
target.

**Pitfall.** Parameters are unstable across folds and regimes; with a few hundred bars the MLE is
noisy. Fat tails mean the Gaussian likelihood is optimistic: use a Student-t likelihood or compare
with realized volatility. A GARCH forecast is not a directional signal, and refitting it on
validation is leakage.

---

## 3. Hidden Markov model — the regime

States `S_t ∈ {1, …, K}` with transition matrix `A = [a_ij]`:

```
a_ij = P(S_t = j | S_{t-1} = i)
```

Gaussian emissions `z_t | S_t = j ~ N(μ_j, Σ_j)`. Baum-Welch (EM) fits `A`, `μ`, `Σ` on data
before the first validation window; the **forward algorithm** gives the filtered probability of each state using only
past observations:

```
α_t(j) ∝ [ Σ_i α_{t-1}(i) a_ij ] · N(z_t; μ_j, Σ_j)
P(S_t = j | z_{1:t}) = α_t(j) / Σ_k α_t(k)
```

**What it gives.** A probability for trend, chop or panic, and the probability of switching. That
is a state variable, not a signal: it conditions how a signal is read (e.g. trade breakouts only
when `P(trend) > 0.6`, fade only in `P(chop) > 0.6`).

**How to use it here.** Fit once, freeze `A`, `μ`, `Σ`, and compute the filtered probabilities
in `features.py` as a `state` family. Use at most 2-3 states, with several hundred observations
expected in each (count the occupancy of each state on the fitting data; a state visited a few dozen
times is noise). Fix the seed and the initialization; record them in `research.md`.

**Pitfall.** Label switching: two fits (another seed, another period) may number the same regime
differently. Align states by their emission means before comparing. The Viterbi path and the smoothed probabilities use the future;
only the filtered probability is causal. Small samples produce states that are noise.

---

## 4. Monte Carlo — the distribution, not the mean

```
E[R] ≈ (1/N) Σ R_i
```

The expectation is the least interesting output. What matters is the distribution: percentiles of
net return, maximum drawdown and Sharpe, and the probability of hitting the kill switch.

**How to use it here.** The backtest already runs a random-timing baseline (200 rotations of the
same signal) and the Deflated Sharpe over the accumulated trials. Complement it with a **block
bootstrap** of the strategy's trades or daily returns: resample contiguous blocks at least as long as
the holding period, preserving autocorrelation and volatility clustering; recompute the path
statistics; report the 5th, 50th and 95th percentiles, `P(max drawdown > ladder level)` and
`P(net return <= 0)`. Include costs in every path.

**Pitfall.** I.i.d. resampling of returns destroys serial dependence and understates drawdowns. Do
not report the best path. Do not resample across the sealed holdout.

---

## 5. Bayesian inference — updating without ego

```
P(A | B) = P(B | A) · P(A) / P(B)
```

Sequential form: `posterior ∝ likelihood × prior`. For a hit rate, the conjugate Beta-Binomial is
enough:

```
p ~ Beta(a₀, b₀)                      prior
p | wins, losses ~ Beta(a₀ + w, b₀ + l)   posterior
P(edge) = P(p > p*) = 1 − CDF_Beta(a₀ + w, b₀ + l; p*)
```

`p*` is the break-even hit rate, not 0.5: with an average net win `W` and an average net loss `L`
(both positive), `p* = L / (W + L)`. With the risk profile's exits, a stop at 1 R and a target at
`k` R (reward/risk between 1.5 and 3) with a cost of `c` R per trade, `p* = (1 + c) / (1 + k)`,
25-40% before costs. Testing against 0.5 rejects edges that exist whenever the target is farther
than the stop. Timed exits and break-even make the payoff non-binary: use `W` and `L` measured before the first validation window.

**What it gives.** A probability that the edge is real that updates with every new fold or trade,
instead of a point estimate that flips with the last result. Use it to decide whether to keep
searching or to compare two hypotheses. Sizing stays fixed fractional, as the risk profile sets it.

**How to use it here.** Record the prior and the updating rule in `research.md` **before** the run;
compute the posterior from training folds and from the validation folds separately; report the
sensitivity to the prior. A posterior that includes validation data can describe, but cannot be used
to choose the strategy.

**Pitfall.** Priors are a choice: with 20 trades the posterior is mostly prior. A flat prior is not
"objective". Conditioning on the holdout or on the best of many trials is look-ahead with extra
steps.

---

## Combining them

A defensible pipeline, each piece pre-registered:

1. **Kalman** → denoised level and gap (the X axis).
2. **GARCH** → expected volatility (when the room the risk profile gives is enough).
3. **HMM** → filtered regime probability (when the signal is allowed to trade).
4. **Bayes** → probability the edge is real (whether to continue the search).
5. **Monte Carlo** → distribution of outcomes (whether the risk is acceptable).

The order matters: the signal and its economic mechanism come first; these tools only harden it.
Every parameter is fitted before the first validation window, every state is filtered (never smoothed),
every configuration is a trial, and the holdout stays sealed until the pipeline is frozen and the
user asks once.
