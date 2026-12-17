"""Spliced body/tail severity distributions for older-victim scam losses.

Design choices, made explicit because published aggregates do not identify
a severity distribution (see docs/methodology.md):

* The body (below a splice threshold ``u``) is a truncated lognormal,
  gamma, or Weibull.  The tail (at or above ``u``) is Pareto or
  generalized Pareto (GPD).  The splice weight ``p_tail`` is the
  probability a loss reaches the tail.
* Every family is reported side by side.  Model-choice disagreement is an
  output, not a nuisance to hide behind one headline parameter.
* A Pareto index backed out of a single tail mean
  (``alpha = tail_mean / (tail_mean - u)``) is an algebraic transform of
  that mean, not an estimate with a standard error.  ``alpha_from_tail_mean``
  exists only to show that sensitivity; it must not be quoted as a fitted
  parameter.
* Real losses are bounded by victim wealth.  ``wealth_cap`` truncates
  expectations so "infinite variance" claims from an unbounded Pareto
  assumption never leak into policy numbers.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy import integrate, stats

BODY_FAMILIES = ("lognormal", "gamma", "weibull")
TAIL_FAMILIES = ("pareto", "gpd")


def _body_dist(family: str, params: dict[str, float]):
    if family == "lognormal":
        return stats.lognorm(s=params["sigma"], scale=np.exp(params["mu"]))
    if family == "gamma":
        return stats.gamma(a=params["shape"], scale=params["scale"])
    if family == "weibull":
        return stats.weibull_min(c=params["shape"], scale=params["scale"])
    raise ValueError(f"unknown body family: {family!r} (expected {BODY_FAMILIES})")


@dataclass(frozen=True)
class SplicedSeverity:
    """Body below ``threshold``, Pareto/GPD tail at or above it."""

    body_family: str
    body_params: dict[str, float]
    threshold: float
    p_tail: float
    tail_family: str = "pareto"
    tail_params: dict[str, float] | None = None  # pareto: {alpha}; gpd: {xi, beta}

    def __post_init__(self) -> None:
        if self.body_family not in BODY_FAMILIES:
            raise ValueError(f"body_family must be one of {BODY_FAMILIES}")
        if self.tail_family not in TAIL_FAMILIES:
            raise ValueError(f"tail_family must be one of {TAIL_FAMILIES}")
        if self.threshold <= 0:
            raise ValueError("threshold must be positive")
        if not 0.0 < self.p_tail < 1.0:
            raise ValueError("p_tail must lie strictly between 0 and 1")
        tp = self.tail_params or {}
        if self.tail_family == "pareto" and tp.get("alpha", 0) <= 0:
            raise ValueError("pareto tail requires alpha > 0")
        if self.tail_family == "gpd" and tp.get("beta", 0) <= 0:
            raise ValueError("gpd tail requires beta > 0")
        _body_dist(self.body_family, self.body_params)  # validates params exist
        object.__setattr__(self, "_cache", {})

    # -- tail helpers -----------------------------------------------------
    def _tail_sf(self, x: np.ndarray) -> np.ndarray:
        """Survival function of the tail component alone, for x >= u."""
        u = self.threshold
        tp = self.tail_params or {}
        if self.tail_family == "pareto":
            return (u / x) ** tp["alpha"]
        xi, beta = tp["xi"], tp["beta"]
        excess = x - u
        if abs(xi) < 1e-12:
            return np.exp(-excess / beta)
        base = 1.0 + xi * excess / beta
        return np.where(base > 0, np.maximum(base, 0.0) ** (-1.0 / xi), 0.0)

    def _tail_pdf(self, x: np.ndarray) -> np.ndarray:
        u = self.threshold
        tp = self.tail_params or {}
        if self.tail_family == "pareto":
            a = tp["alpha"]
            return a * u**a / x ** (a + 1.0)
        xi, beta = tp["xi"], tp["beta"]
        excess = x - u
        if abs(xi) < 1e-12:
            return np.exp(-excess / beta) / beta
        base = 1.0 + xi * excess / beta
        return np.where(base > 0, np.maximum(base, 0.0) ** (-1.0 / xi - 1.0) / beta, 0.0)

    def _tail_ppf(self, q: float) -> float:
        """Quantile of the tail component at conditional probability q."""
        u = self.threshold
        tp = self.tail_params or {}
        if self.tail_family == "pareto":
            return float(u * (1.0 - q) ** (-1.0 / tp["alpha"]))
        xi, beta = tp["xi"], tp["beta"]
        if abs(xi) < 1e-12:
            return float(u - beta * np.log(1.0 - q))
        return float(u + beta / xi * ((1.0 - q) ** (-xi) - 1.0))

    # -- distribution interface ------------------------------------------
    def cdf(self, x: float | np.ndarray) -> np.ndarray:
        values = np.asarray(x, dtype=float)
        body = _body_dist(self.body_family, self.body_params)
        body_cdf_u = float(body.cdf(self.threshold))
        below = (1.0 - self.p_tail) * body.cdf(np.maximum(values, 0.0)) / body_cdf_u
        above = 1.0 - self.p_tail * self._tail_sf(np.maximum(values, self.threshold))
        return np.where(values < self.threshold, below, above)

    def sf(self, x: float | np.ndarray) -> np.ndarray:
        return 1.0 - self.cdf(x)

    def pdf(self, x: float | np.ndarray) -> np.ndarray:
        values = np.asarray(x, dtype=float)
        body = _body_dist(self.body_family, self.body_params)
        body_cdf_u = float(body.cdf(self.threshold))
        below = (1.0 - self.p_tail) * body.pdf(np.maximum(values, 1e-12)) / body_cdf_u
        above = self.p_tail * self._tail_pdf(np.maximum(values, self.threshold))
        return np.where(values < self.threshold, below, above)

    def quantile(self, probability: float) -> float:
        if not 0.0 < probability < 1.0:
            raise ValueError("probability must lie strictly between 0 and 1")
        body = _body_dist(self.body_family, self.body_params)
        if probability < 1.0 - self.p_tail:
            body_cdf_u = float(body.cdf(self.threshold))
            q_body = probability / (1.0 - self.p_tail) * body_cdf_u
            return float(body.ppf(q_body))
        q_tail = (probability - (1.0 - self.p_tail)) / self.p_tail
        return self._tail_ppf(q_tail)

    def mean(self, wealth_cap: float | None = None) -> float:
        """E[X], optionally truncated at a wealth bound.

        Without a cap, a Pareto tail with alpha <= 1 (or GPD xi >= 1) has
        infinite mean and ``inf`` is returned rather than a large number
        that pretends otherwise.
        """
        if wealth_cap is not None and wealth_cap <= 0:
            raise ValueError("wealth_cap must be positive")
        key = ("mean", wealth_cap)
        if key in self._cache:
            return self._cache[key]
        upper = np.inf if wealth_cap is None else float(wealth_cap)
        # E[min(X, cap)] = integral of survival function.
        value, _ = integrate.quad(
            lambda t: float(self.sf(t)), 0.0, upper, limit=200
        )
        self._cache[key] = float(value)
        return float(value)

    def expected_shortfall(
        self, threshold: float, wealth_cap: float | None = None
    ) -> float:
        """E[X | X > threshold] (truncated at wealth_cap if given)."""
        if threshold < 0:
            raise ValueError("threshold must be non-negative")
        key = ("es", threshold, wealth_cap)
        if key in self._cache:
            return self._cache[key]
        p_exceed = float(self.sf(threshold))
        if p_exceed <= 0:
            raise ValueError("no probability mass above threshold")
        upper = np.inf if wealth_cap is None else float(wealth_cap)
        if upper <= threshold:
            raise ValueError("wealth_cap must exceed threshold")
        # E[X 1(X>t)] = t*P(X>t) + integral_t^upper P(X>s) ds
        tail_integral, _ = integrate.quad(
            lambda t: float(self.sf(t)), threshold, upper, limit=200
        )
        result = float((threshold * p_exceed + tail_integral) / p_exceed)
        self._cache[key] = result
        return result

    def dollar_share_above(
        self, threshold: float, wealth_cap: float | None = None
    ) -> float:
        """Share of total dollars in losses above ``threshold``."""
        total = self.mean(wealth_cap=wealth_cap)
        if not np.isfinite(total) or total <= 0:
            return float("nan")
        p_exceed = float(self.sf(threshold))
        es = self.expected_shortfall(threshold, wealth_cap=wealth_cap)
        return float(p_exceed * es / total)

    def summary(
        self,
        thresholds: tuple[float, ...] = (10_000.0, 50_000.0, 100_000.0),
        wealth_cap: float | None = 2_000_000.0,
    ) -> dict[str, float | str]:
        row: dict[str, float | str] = {
            "body_family": self.body_family,
            "tail_family": self.tail_family,
            "threshold": self.threshold,
            "p_tail": self.p_tail,
            "median": self.quantile(0.50),
            "p90": self.quantile(0.90),
            "p99": self.quantile(0.99),
            "mean_capped": self.mean(wealth_cap=wealth_cap),
            "wealth_cap": float(wealth_cap) if wealth_cap else float("inf"),
        }
        for t in thresholds:
            row[f"p_above_{int(t)}"] = float(self.sf(t))
            row[f"es_above_{int(t)}"] = self.expected_shortfall(
                t, wealth_cap=wealth_cap
            )
            row[f"dollar_share_above_{int(t)}"] = self.dollar_share_above(
                t, wealth_cap=wealth_cap
            )
        return row

    def logpdf(self, x: np.ndarray) -> np.ndarray:
        return np.log(np.maximum(self.pdf(x), 1e-300))


def _fit_body(family: str, values: np.ndarray) -> dict[str, float]:
    if family == "lognormal":
        logs = np.log(values)
        return {"mu": float(np.mean(logs)), "sigma": float(np.std(logs, ddof=0))}
    if family == "gamma":
        shape, _, scale = stats.gamma.fit(values, floc=0)
        return {"shape": float(shape), "scale": float(scale)}
    shape, _, scale = stats.weibull_min.fit(values, floc=0)
    return {"shape": float(shape), "scale": float(scale)}


def fit_spliced(
    losses: np.ndarray,
    threshold: float = 10_000.0,
    body_family: str = "lognormal",
    tail_family: str = "pareto",
) -> SplicedSeverity:
    """Fit a spliced model to microdata losses.

    Body parameters are fit on sub-threshold observations and tail
    parameters on exceedances; this is a transparent two-stage fit, not
    joint maximum likelihood, and is labeled as such wherever reported.
    """
    values = np.asarray(losses, dtype=float).ravel()
    values = values[np.isfinite(values)]
    if values.size < 50:
        raise ValueError("at least 50 finite observations are required")
    if np.any(values <= 0):
        raise ValueError("losses must be strictly positive")
    below = values[values < threshold]
    above = values[values >= threshold]
    if below.size < 20 or above.size < 10:
        raise ValueError(
            "need >=20 sub-threshold and >=10 tail observations to splice; "
            "choose a different threshold"
        )
    body_params = _fit_body(body_family, below)
    if tail_family == "pareto":
        alpha = float(above.size / np.sum(np.log(above / threshold)))
        tail_params = {"alpha": alpha}
    elif tail_family == "gpd":
        xi, _, beta = stats.genpareto.fit(above - threshold, floc=0)
        tail_params = {"xi": float(xi), "beta": float(beta)}
    else:
        raise ValueError(f"tail_family must be one of {TAIL_FAMILIES}")
    return SplicedSeverity(
        body_family=body_family,
        body_params=body_params,
        threshold=float(threshold),
        p_tail=float(above.size / values.size),
        tail_family=tail_family,
        tail_params=tail_params,
    )


def compare_families(
    losses: np.ndarray, threshold: float = 10_000.0
) -> list[dict[str, float | str]]:
    """Fit every body x tail combination; report AIC and tail metrics.

    The spread across rows *is* the model-choice uncertainty.  Callers
    must not collapse this to the best-AIC row alone.
    """
    values = np.asarray(losses, dtype=float).ravel()
    rows = []
    for body in BODY_FAMILIES:
        for tail in TAIL_FAMILIES:
            model = fit_spliced(values, threshold, body, tail)
            loglik = float(np.sum(model.logpdf(values)))
            k = len(model.body_params) + len(model.tail_params or {}) + 1
            row = model.summary()
            row.update(
                {
                    "log_likelihood": loglik,
                    "aic": 2 * k - 2 * loglik,
                    "n_parameters": k,
                }
            )
            rows.append(row)
    return rows


def bootstrap_quantile_intervals(
    losses: np.ndarray,
    threshold: float = 10_000.0,
    body_family: str = "lognormal",
    tail_family: str = "pareto",
    probabilities: tuple[float, ...] = (0.5, 0.9, 0.99),
    n_bootstrap: int = 200,
    seed: int = 20261217,
) -> dict[str, dict[str, float]]:
    """Nonparametric bootstrap intervals for fitted quantiles (seeded)."""
    values = np.asarray(losses, dtype=float).ravel()
    rng = np.random.default_rng(seed)
    draws: dict[float, list[float]] = {p: [] for p in probabilities}
    for _ in range(n_bootstrap):
        sample = rng.choice(values, size=values.size, replace=True)
        try:
            model = fit_spliced(sample, threshold, body_family, tail_family)
        except ValueError:
            continue
        for p in probabilities:
            draws[p].append(model.quantile(p))
    out: dict[str, dict[str, float]] = {}
    for p, vals in draws.items():
        if len(vals) < 20:
            raise RuntimeError("too few successful bootstrap fits")
        arr = np.asarray(vals)
        out[f"q{int(p * 100)}"] = {
            "low": float(np.quantile(arr, 0.025)),
            "median": float(np.quantile(arr, 0.5)),
            "high": float(np.quantile(arr, 0.975)),
            "n_successful": int(arr.size),
        }
    return out


def alpha_from_tail_mean(tail_mean: float, threshold: float) -> float:
    """Pareto alpha implied by one tail mean: alpha = m / (m - u).

    WARNING: this is an algebraic identity, not an estimate.  It carries
    no standard error and inherits all reporting bias in the tail mean.
    Provided so sensitivity to the input mean can be shown, never as a
    headline fitted parameter.
    """
    if threshold <= 0 or tail_mean <= threshold:
        raise ValueError("require tail_mean > threshold > 0")
    return float(tail_mean / (tail_mean - threshold))
