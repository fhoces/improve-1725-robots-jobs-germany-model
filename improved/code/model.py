"""Blocks 2 and 3. The search and matching model with two skills and robots, for Germany.

Equation numbers are those of the working paper (GLO Discussion Paper 308). l = low-skilled, h = high-skilled.
"""
import numpy as np
from scipy.optimize import root

UNKNOWN = ("hh", "hl", "gamma", "sh", "sl", "zh", "zl")     # the seven parameters that are solved for


def find_rate(theta, q):                  # theta * m(theta), from the matching function, Equation (17)
    return q["xi"] * theta ** (1 - q["kappa"])


def fill_rate(theta, q):                  # m(theta), Equation (17)
    return q["xi"] * theta ** (-q["kappa"])


def employment(share, theta, s, q):       # Equations (15) and (16)
    f = find_rate(theta, q)
    return share * f / (s + f)


def unemployment_rate(theta, s, q):       # Equations (13) and (14)
    return s / (s + find_rate(theta, q))


def prices(L, H, P, gamma, q):            # Equations (2) and (3)
    a, sg = q["alpha"], q["sigma"]
    c = (1 - a) * q["A"] ** (1 / (1 - a)) * (a / (q["r"] + q["delta"])) ** (a / (1 - a))
    pl = c * gamma * ((1 - gamma) * (H / (L + P)) ** sg + gamma) ** ((1 - sg) / sg)
    ph = c * (1 - gamma) * ((1 - gamma) + gamma * ((L + P) / H) ** sg) ** ((1 - sg) / sg)
    return pl, ph


def wage(p, z, theta, s, q):              # Equation (10)
    f, b, r = find_rate(theta, q), q["beta"], q["r"]
    return z + (p - z) * b * (r + s + f) / (r + s + f * b)


def job_creation(h, p, z, theta, s, q):   # Equation (12), cost of a vacancy minus its expected gain
    f, b = find_rate(theta, q), q["beta"]
    return h / fill_rate(theta, q) - (1 - b) * (p - z) / (q["r"] + s + f * b)


def seven_residuals(v, t, q):
    """The seven conditions of the calibration at the parameters v (in the order of UNKNOWN) and the targets t."""
    hh, hl, gamma, sh, sl, zh, zl = v
    L = employment(q["lambda"], t["theta_l"], sl, q)
    H = employment(1 - q["lambda"], t["theta_h"], sh, q)
    pl, ph = prices(L, H, q["P"], gamma, q)
    wl = wage(pl, zl, t["theta_l"], sl, q)
    wh = wage(ph, zh, t["theta_h"], sh, q)
    return np.array([
        zl / wl - q["x_low"],                                    # low-skill replacement ratio
        zh / wh - q["x_high"],                                   # high-skill replacement ratio
        wh / wl - t["k"],                                        # return to skill
        unemployment_rate(t["theta_l"], sl, q) - t["ul"],        # low-skill unemployment rate
        unemployment_rate(t["theta_h"], sh, q) - t["uh"],        # high-skill unemployment rate
        job_creation(hl, pl, zl, t["theta_l"], sl, q),           # free entry, low-skilled jobs
        job_creation(hh, ph, zh, t["theta_h"], sh, q)])          # free entry, high-skilled jobs


def calibrate(t, q, start):
    """Solve the seven equations from one starting point. Returns the parameters, or None when it does not get there."""
    with np.errstate(all="ignore"):
        s = root(seven_residuals, start, args=(t, q), tol=1e-13)
    if not np.all(np.isfinite(s.x)) or np.max(np.abs(seven_residuals(s.x, t, q))) > 1e-10:
        return None
    return s.x


def calibrate_by_hand(t, q):
    """The same seven conditions solved one after the other, with no solver. Used only as a check."""
    b, r = q["beta"], q["r"]
    s, G = {}, {}
    for i in "lh":
        f = find_rate(t["theta_" + i], q)
        s[i] = t["u" + i] * f / (1 - t["u" + i])
        G[i] = b * (r + s[i] + f) / (r + s[i] + f * b)
    L, H = q["lambda"] * (1 - t["ul"]), (1 - q["lambda"]) * (1 - t["uh"])
    x = {"l": q["x_low"], "h": q["x_high"]}
    m = {i: G[i] / (1 - x[i] + x[i] * G[i]) for i in "lh"}       # wage = m * price once z = x * wage
    ratio = t["k"] * m["l"] / m["h"]                             # price of high over price of low
    odds = ratio * ((L + q["P"]) / H) ** (q["sigma"] - 1)        # (1 - gamma) / gamma
    gamma = 1 / (1 + odds)
    p = dict(zip("lh", prices(L, H, q["P"], gamma, q)))
    z = {i: x[i] * m[i] * p[i] for i in "lh"}
    h = {}
    for i in "lh":
        f = find_rate(t["theta_" + i], q)
        h[i] = fill_rate(t["theta_" + i], q) * (1 - b) * (p[i] - z[i]) / (r + s[i] + f * b)
    return np.array([h["h"], h["l"], gamma, s["h"], s["l"], z["h"], z["l"]])


def entry_residuals(log_theta, v, P, q):
    hh, hl, gamma, sh, sl, zh, zl = v
    tl, th = np.exp(log_theta)
    pl, ph = prices(employment(q["lambda"], tl, sl, q), employment(1 - q["lambda"], th, sh, q), P, gamma, q)
    return np.array([job_creation(hl, pl, zl, tl, sl, q), job_creation(hh, ph, zh, th, sh, q)])


def equilibrium(v, P, q, start=(0.3, 0.3)):
    """The steady state (Definition 1) for P robots. The two entry conditions are solved; the rest follows."""
    with np.errstate(all="ignore"):
        s = root(entry_residuals, np.log(start), args=(v, P, q), tol=1e-13)
    if not np.all(np.isfinite(s.x)) or np.max(np.abs(entry_residuals(s.x, v, P, q))) > 1e-10:
        return None
    hh, hl, gamma, sh, sl, zh, zl = v
    tl, th = np.exp(s.x)
    L, H = employment(q["lambda"], tl, sl, q), employment(1 - q["lambda"], th, sh, q)
    pl, ph = prices(L, H, P, gamma, q)
    a, sg = q["alpha"], q["sigma"]
    basket = gamma * (L + P) ** sg + (1 - gamma) * H ** sg
    K = (a * q["A"] / (q["r"] + q["delta"])) ** (1 / (1 - a)) * basket ** (1 / sg)       # Equation (21)
    return {"L": L, "H": H, "theta_l": tl, "theta_h": th, "pl": pl, "ph": ph,
            "wl": wage(pl, zl, tl, sl, q), "wh": wage(ph, zh, th, sh, q),
            "ul": unemployment_rate(tl, sl, q), "uh": unemployment_rate(th, sh, q),
            "K": K, "Y": q["A"] * K ** a * basket ** ((1 - a) / sg)}                     # Equation (1)


def pair(v, share, q):
    """Employment changes in percentage points of the population, and jobs per robot, from P to P_after robots."""
    before, after = equilibrium(v, q["P"], q), equilibrium(v, q["P_after"], q)
    dl, dh = (after["L"] - before["L"]) * 100, (after["H"] - before["H"]) * 100
    return {"change_l": dl, "change_h": dh, "jobs_l": dl * 10 / share, "jobs_h": dh * 10 / share,
            "before": before, "after": after}
