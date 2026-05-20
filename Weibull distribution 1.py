# ======================================================
# Weibull Wind Speed Distribution
# ======================================================

# ----- Libraries -----
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import weibull_min
from scipy.optimize import minimize
from scipy.special import gamma

# ======================================================
# 1) Input Data
# ======================================================

p_env_pct = np.array([
    0.92, 5.08, 9.24, 14.21, 21.09, 19.39, 14.04,
    9.03, 4.86, 1.54, 0.53, 0.07, 0.00, 0.00
])

p_sgre_pct = np.array([
    0.41, 3.28, 15.93, 18.89, 17.89, 16.00, 12.58,
    7.70, 3.67, 1.67, 0.89, 0.64, 0.37, 0.08
])

p_env  = p_env_pct  / 100
p_sgre = p_sgre_pct / 100

# Normalization
p_env  /= p_env.sum()
p_sgre /= p_sgre.sum()

# ======================================================
# 2) Bin definition
# ======================================================

breaks = np.arange(0, 15)
lower  = breaks[:-1]
upper  = breaks[1:]
mids   = lower + 0.5
bin_width = 1.0

# ======================================================
# 3) Empirical Mean
# ======================================================

emp_mean_env  = np.sum(mids * p_env)
emp_mean_sgre = np.sum(mids * p_sgre)

print(f"Empirical mean (Envision): {emp_mean_env:.6f} m/s")
print(f"Empirical mean (SGRE):     {emp_mean_sgre:.6f} m/s\n")

# ======================================================
# 4) Grouped Weibull Maximum Likelihood Fit
# ======================================================

def fit_weibull_grouped(lower, upper, p_obs):

    p_obs = p_obs / p_obs.sum()

    mids = lower + 0.5
    mu = np.sum(mids * p_obs)
    sd = np.sqrt(np.sum(p_obs * (mids - mu) ** 2))

    k0 = (sd / mu) ** (-1.086)
    A0 = mu / gamma(1 + 1 / k0)

    def nll(par):
        k, A = par
        if k <= 0 or A <= 0:
            return np.inf

        p_bin = (
            weibull_min.cdf(upper, c=k, scale=A)
            - weibull_min.cdf(lower, c=k, scale=A)
        )

        if np.any(p_bin <= 0):
            return np.inf

        return -np.sum(p_obs * np.log(p_bin))

    res = minimize(
        nll,
        x0=[k0, A0],
        bounds=[(1e-6, None), (1e-6, None)],
        method="L-BFGS-B"
    )

    return res.x[0], res.x[1]

k_env,  A_env  = fit_weibull_grouped(lower, upper, p_env)
k_sgre, A_sgre = fit_weibull_grouped(lower, upper, p_sgre)

print(f"Weibull fit (Envision): k = {k_env:.6f}  A = {A_env:.6f}")
print(f"Weibull fit (SGRE):     k = {k_sgre:.6f}  A = {A_sgre:.6f}\n")

mean_env_model  = A_env  * gamma(1 + 1 / k_env)
mean_sgre_model = A_sgre * gamma(1 + 1 / k_sgre)

print(f"Weibull mean (Envision): {mean_env_model:.6f} m/s")
print(f"Weibull mean (SGRE):     {mean_sgre_model:.6f} m/s\n")

# ======================================================
# 5) Weibull PDFs
# ======================================================

x_max = 14
x = np.linspace(0, x_max, 400)

# PDFs
pdf_env  = weibull_min.pdf(x, c=k_env,  scale=A_env)
pdf_sgre = weibull_min.pdf(x, c=k_sgre, scale=A_sgre)

# Expected overlay Weibull
pdf_overlay = weibull_min.pdf(x, c=1.98, scale=5.79)

# Scale PDFs to histogram bars (THIS IS THE KEY FIX)
scale = bin_width * 100

pdf_env_plot     = pdf_env     * scale
pdf_sgre_plot    = pdf_sgre    * scale
pdf_overlay_plot = pdf_overlay * scale

# ======================================================
# 6) Plot
# ======================================================

fig, ax = plt.subplots(figsize=(12, 6.5), facecolor="#F7F5EF")
ax.set_facecolor("#FCFBF7")

# Colors
col_env = "#1F77B4"
col_sgre = "#C44E52"
col_exp = "#2CA02C"
grid_col = "#DDD8CC"

# Bars (probability per bin %)
bar_width = 0.38
ax.bar(
    mids - bar_width / 2,
    p_env * 100,
    width=bar_width,
    alpha=0.72,
    color=col_env,
    edgecolor="white",
    linewidth=0.8,
    label="Envision bins",
)
ax.bar(
    mids + bar_width / 2,
    p_sgre * 100,
    width=bar_width,
    alpha=0.72,
    color=col_sgre,
    edgecolor="white",
    linewidth=0.8,
    label="SGRE bins",
)

# Weibull curves
ax.plot(x, pdf_env_plot, color=col_env, lw=2.8, label="Envision Weibull")
ax.plot(x, pdf_sgre_plot, color=col_sgre, lw=2.8, label="SGRE Weibull")
ax.plot(x, pdf_overlay_plot, color=col_exp, lw=2.4, ls="dashdot",
        label="Expected (k=1.98, A=5.79)")

ax.set_xlim(0, x_max)
ax.set_xticks(range(0, x_max + 1))
ax.set_xlabel("Wind speed (m/s)", fontsize=11, labelpad=10)
ax.set_ylabel("Frequency (%)", fontsize=11, labelpad=10)
ax.set_title(
    "Weibull Wind Speed Distribution Comparison",
    fontsize=16,
    fontweight="bold",
    pad=14,
)
ax.text(
    0,
    1.02,
    "ENVISION and SGRE empirical bins with fitted Weibull curves",
    transform=ax.transAxes,
    fontsize=10,
    color="#55524A",
)

label_txt = (
    f"Envision: k={k_env:.2f}, A={A_env:.2f}, Mean={mean_env_model:.2f} m/s\n"
    f"SGRE:     k={k_sgre:.2f}, A={A_sgre:.2f}, Mean={mean_sgre_model:.2f} m/s"
)

ax.text(
    x_max - 0.2, ax.get_ylim()[1] * 0.97,
    label_txt, ha="right", va="top",
    fontsize=10,
    linespacing=1.5,
    bbox=dict(
        boxstyle="round,pad=0.45",
        facecolor="white",
        edgecolor="#C9C2B4",
        alpha=0.95,
    )
)

ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.12),
          ncol=3, frameon=False, fontsize=10)

ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.spines["left"].set_color("#AFA89A")
ax.spines["bottom"].set_color("#AFA89A")
ax.tick_params(colors="#4D4A44")
ax.yaxis.grid(True, color=grid_col, linewidth=0.8)
ax.xaxis.grid(False)
ax.set_axisbelow(True)

plt.tight_layout()
plt.savefig(
    "weibull_comparison.png",
    dpi=300,
    bbox_inches="tight"
)
plt.show()
print("Plot saved as weibull_comparison.png")
