#!/usr/bin/env python3
"""
Compton source: CAIN simulation vs analytic formulas, with an automatic PDF report.

Run it from the folder that contains initial_param.py and the CAIN output directory:

    python make_report.py                      # data.h5 and all parameters come from initial_param.py
    python make_report.py data.h5 report.pdf   # optional: explicit photon file / output pdf

What it does
  1. reads photons from CAIN data.h5 (same fields as spetrum_*_plot_COLL_H5.ipynb),
  2. takes every setup parameter from initial_param.py,
  3. evaluates the analytic model (flux with misalignments, dN/dtheta and N(<theta), flux through
     a displaced collimator window, bandwidth of the window) -- see flux.ipynb, Flux_analit3D.nb,
     flux_cross_num_in_theta.nb,
  4. compares analytic and simulated numbers,
  5. writes a multi-section A4 PDF in the style of displacement.pdf.

Optional extra CAIN runs with shifted laser (one run per shift) can be listed in `shift_runs`
below; they are drawn as points on top of the analytic misalignment curves.

Units: SI inside the code (m, rad, s, J, eV for energies), keV in plots; ASCII snake_case names.
"""
import os
import sys
import json
import datetime

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch
from scipy.integrate import cumulative_trapezoid

sys.path.insert(0, os.getcwd())
import initial_param as p                      # noqa: E402  (must be importable from the cwd)

# ═══════════════════════════════ configuration ═══════════════════════════════
output_dir = os.path.join(p.NAME_FOR_GENERAL_OUTPUT_DIR, p.NAME_FOR_OUTPUT_DIR)
h5_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(output_dir, "data.h5")
report_dir = os.path.join(output_dir, "analysis")
pdf_path = sys.argv[2] if len(sys.argv) > 2 else os.path.join(report_dir, "report_analytic_vs_cain.pdf")
fig_dir = os.path.join(report_dir, "report_figs")
os.makedirs(fig_dir, exist_ok=True)

# extra CAIN runs with a shifted laser: list of (shift [m], path to data.h5) for every axis.
# example:  shift_runs = {"x": [(10e-6, "OUT_x10/out/data.h5"), (20e-6, "OUT_x20/out/data.h5")], "y": [], "s": []}
shift_runs = {"x": [], "y": [], "s": []}

aperture_factors = (0.5, 1.0, 2.0)     # collimator radii scanned in the displacement section, in units of R_nom
offset_max_in_R = 3.0                  # collimator offset scanned up to this multiple of R_nom
n_offsets = 41
seed = 12345

# ═══════════════════════════════ constants (as in flux.ipynb) ═══════════════════════════════
c_light = 3e8                # [m/s]
sigma_th = 0.665e-28         # Thomson cross section [m^2]
h_planck = 2 * np.pi * 1.054e-34
e_charge = 1.60e-19
m_e_eV = 0.511e6             # electron rest energy [eV]
sigma_0 = 2.5e-29            # pi*r_e^2 [m^2]   (= 2.5e-25 cm^2 * 1e-4, the "1e-4" of the Mathematica notebook)

# ═══════════════════════════════ parameters from initial_param.py ═══════════════════════════════
beam_energy_MeV = p.beam_energy_MeV
E0_eV = beam_energy_MeV * 1e6
gamma = beam_energy_MeV / 0.511
sigma_x = p.sigma_e_x
sigma_y = p.sigma_e_y
sigma_z = p.bunch_length                       # [m]
sigma_las_x = p.sigLrx * 1e-6                  # initial_param gives micrometres
sigma_las_y = p.sigLry * 1e-6
sigma_t = p.sigt * 1e-12 * c_light             # [m]
alpha = np.deg2rad(p.angle_deg)
tan2 = np.tan(alpha / 2) ** 2
lambda_l = p.laserwl * 1e-9
omega_0 = 1239.84198 / p.laserwl               # laser photon energy [eV]
n_ph_laser = p.pulseE / (h_planck * c_light / lambda_l)
n_el = p.chargebunch / e_charge
L_nom, R_nom = p.distance_to_colimator, p.collimator_aperture
dx_nom, dy_nom = p.collimator_displasment_x, p.collimator_displasment_y
energy_spread = p.energy_spread

sx2_tot = sigma_x ** 2 + sigma_las_x ** 2 + (sigma_z ** 2 + sigma_t ** 2) * tan2     # "x-like" variance
sy2_tot = sigma_y ** 2 + sigma_las_y ** 2


# ═══════════════════════════════ analytic model ═══════════════════════════════
def flux_analytic(delta_x=0.0, delta_y=0.0, delta_s=0.0):
    """Total number of scattered photons per collision (EPAC2004 formula) with laser misalignments."""
    a_x = np.exp(-np.asarray(delta_x) ** 2 / (2 * sx2_tot))
    a_y = np.exp(-np.asarray(delta_y) ** 2 / (2 * sy2_tot))      # sigma_y used (the original notebook used sigma_x)
    a_s = np.exp(-np.asarray(delta_s) ** 2 * tan2 / (2 * sx2_tot))
    geom = 2 * np.pi * np.sqrt(sy2_tot) * np.sqrt(sx2_tot)
    return a_x * a_y * a_s * sigma_th * n_ph_laser * n_el / geom


N_geom = float(flux_analytic())                                   # nominal analytic flux

x_kin = 4 * np.cos(alpha / 2) ** 2 * E0_eV * omega_0 / m_e_eV ** 2
y_m = x_kin / (x_kin + 1)                                         # omega_max / E0
theta_0 = (m_e_eV / E0_eV) * np.sqrt(x_kin + 1)
E_edge_keV = y_m * E0_eV / 1e3


def dsigma_dy(y):
    u = y / (x_kin * (1 - y))
    return 2 * sigma_0 / x_kin * (1 / (1 - y) + 1 - y - 4 * u * (1 - u))


# normalisation: integral of dN/dtheta over all angles equals the geometric flux (checked below)
_th = np.concatenate([[0.0], np.geomspace(1e-9, np.pi / 2, 40000)])
_y = y_m / (1 + (_th / theta_0) ** 2)
_dydth = 2 * y_m * _th / ((1 + (_th / theta_0) ** 2) ** 2 * theta_0 ** 2)
_dn = dsigma_dy(_y) * _dydth                                        # without the geometric prefactor
pref = N_geom / np.trapezoid(_dn, _th)                              # fixes flux exactly = N_geom
pref_raw = N_geom / sigma_th                                        # Mathematica-style prefactor (no sigma)
N_theta_total_raw = pref_raw * np.trapezoid(_dn, _th)               # photons from the Mathematica formula
norm_ratio = N_theta_total_raw / N_geom                             # ~1 check of the two analytic routes

an_theta = _th
an_dn_dtheta = pref * _dn                                           # [photons/rad]
an_cum = cumulative_trapezoid(an_dn_dtheta, an_theta, initial=0.0)  # N(<theta)
an_E_keV = E0_eV * _y / 1e3
_f_omega = np.zeros_like(_th)                                       # photons per steradian
_f_omega[1:] = an_dn_dtheta[1:] / (2 * np.pi * np.sin(an_theta[1:]))
_f_omega[0] = _f_omega[1]


def an_cum_at(theta):
    return np.interp(theta, an_theta, an_cum)


def an_window(L, R, dx=0.0, dy=0.0, nr=60, nphi=90):
    """Analytic photons and bandwidth in a circular window (radius R, centre (dx, dy)) at distance L.
    Source size, emittance and energy spread are neglected (point source, monochromatic electrons)."""
    r = (np.arange(nr) + 0.5) * R / nr
    phi = (np.arange(nphi) + 0.5) * 2 * np.pi / nphi
    rr, ph_ = np.meshgrid(r, phi, indexing="ij")
    xx = dx + rr * np.cos(ph_)
    yy = dy + rr * np.sin(ph_)
    rho = np.hypot(xx, yy)
    th = np.arctan(rho / L)
    d_area = rr * (R / nr) * (2 * np.pi / nphi)
    d_omega = d_area * np.cos(th) ** 3 / L ** 2
    f = np.interp(th, an_theta, _f_omega)
    wgt = f * d_omega
    e = np.interp(th, an_theta, an_E_keV)
    n = wgt.sum()
    mean = (wgt * e).sum() / n
    std = np.sqrt((wgt * (e - mean) ** 2).sum() / n)
    return n, std / mean


# ═══════════════════════════════ simulation side ═══════════════════════════════
import h5py                                                       # noqa: E402


def load_photons(path):
    with h5py.File(path, "r") as hf:
        raw = {k: np.asarray(hf[k], dtype=float).ravel()
               for k in ["X_deviation", "Y_deviation", "Pxi", "Pyi", "Pzi", "energy_deviation", "weight0"]}
    d = dict(x=raw["X_deviation"], y=raw["Y_deviation"], px=raw["Pxi"], py=raw["Pyi"], pz=raw["Pzi"],
             E=raw["energy_deviation"] / 1e3, w=raw["weight0"])
    if d["w"].size == 1:
        d["w"] = np.full(d["x"].size, d["w"][0])
    ok = d["pz"] > 0
    d = {k: v[ok] for k, v in d.items()}
    d["tx"], d["ty"] = d["px"] / d["pz"], d["py"] / d["pz"]
    d["theta"] = np.arctan(np.hypot(d["px"], d["py"]) / d["pz"])
    return d


def wstats(e, w):
    sw = w.sum()
    if sw <= 0:
        return np.nan, np.nan, np.nan
    m = (w * e).sum() / sw
    s = np.sqrt((w * (e - m) ** 2).sum() / sw)
    return sw, m, s / m


def sim_window(d, L, R, dx=0.0, dy=0.0):
    xc = d["x"] + L * d["tx"]
    yc = d["y"] + L * d["ty"]
    sel = np.hypot(xc - dx, yc - dy) < R
    n, m, bw = wstats(d["E"][sel], d["w"][sel])
    return (n if sel.any() else 0.0), bw, sel.sum()


ph = load_photons(h5_path)
n_macro_ph = ph["E"].size
N_sim_total = ph["w"].sum()
sim_nom_n, sim_nom_bw, sim_nom_cnt = sim_window(ph, L_nom, R_nom, dx_nom, dy_nom)
an_nom_n, an_nom_bw = an_window(L_nom, R_nom, dx_nom, dy_nom)
bw_energy_floor = 2 * energy_spread                              # E ~ gamma^2 -> dE/E = 2 dgamma/gamma
an_nom_bw_tot = np.hypot(an_nom_bw, bw_energy_floor)

# ═══════════════════════════════ figures ═══════════════════════════════
plt.rcParams.update({"font.family": "serif", "font.serif": ["cmr10", "DejaVu Serif"], "mathtext.fontset": "cm",
                     "axes.formatter.use_mathtext": True, "axes.unicode_minus": False, "font.size": 11,
                     "axes.grid": True, "grid.alpha": 0.35, "figure.dpi": 100})
c_sim, c_an, c_aux = "#d62728", "#1f77b4", "#2ca02c"
figs = {}


def save(fig, name):
    path = os.path.join(fig_dir, name + ".png")
    fig.savefig(path, dpi=200, bbox_inches="tight")
    plt.close(fig)
    figs[name] = path
    return path


def fig_scheme():
    fig, ax = plt.subplots(figsize=(7.2, 3.0))
    ax.set_xlim(-1.2, 8.2); ax.set_ylim(-1.7, 1.7); ax.axis("off"); ax.grid(False)
    ax.add_patch(FancyArrowPatch((-1.1, 0), (7.4, 0), arrowstyle="-|>", mutation_scale=14, color="k", lw=1.2))
    ax.text(-1.1, 0.12, r"$e^-$ beam ($\gamma$)", fontsize=10)
    a = np.deg2rad(40)                       # drawn crossing angle (schematic, not to scale)
    ax.add_patch(FancyArrowPatch((-0.9 * np.cos(a) + 2.2, 1.45 * np.sin(a) * 1.35),
                                 (2.2, 0.0), arrowstyle="-|>", mutation_scale=14, color="#c05000", lw=1.6))
    ax.text(0.45, 1.05, r"laser, $\alpha$", fontsize=10, color="#c05000")
    ax.plot([2.2], [0], "o", color="k", ms=6); ax.text(2.1, -0.4, "IP", fontsize=10)
    ax.annotate("", xy=(6.3, -1.1), xytext=(2.2, -1.1), arrowprops=dict(arrowstyle="<->", lw=1))
    ax.text(3.9, -1.4, r"$L$", fontsize=11)
    ax.plot([6.3, 6.3], [-1.3, -0.5], "k", lw=3); ax.plot([6.3, 6.3], [0.5, 1.3], "k", lw=3)
    ax.text(6.0, 1.4, "collimator", fontsize=10)
    ax.annotate("", xy=(6.55, 0.5), xytext=(6.55, -0.5), arrowprops=dict(arrowstyle="<->", lw=1))
    ax.text(6.65, -0.05, r"$2R$", fontsize=11)
    ax.add_patch(FancyArrowPatch((2.2, 0), (7.9, 0.0), arrowstyle="-|>", mutation_scale=14, color="#1f77b4", lw=2.2, alpha=0.6))
    ax.text(7.0, 0.25, r"$\gamma$-rays", fontsize=10, color="#1f77b4")
    ax.text(3.1, 0.55, r"cone $\theta_0$", fontsize=10, color="#1f77b4")
    ax.annotate(r"$(\Delta x,\Delta y)$", xy=(6.3, 0.2), xytext=(4.9, 1.2), fontsize=10,
                arrowprops=dict(arrowstyle="->", lw=0.8))
    return save(fig, "scheme")


def fig_distributions():
    fig, axs = plt.subplots(2, 2, figsize=(7.2, 5.4))
    w = ph["w"]
    axs[0, 0].hist(ph["x"] * 1e6, 80, weights=w, color=c_sim, alpha=0.85)
    axs[0, 0].set_xlabel(r"$x$ at the IP, $\mu$m"); axs[0, 0].set_ylabel("photons")
    axs[0, 1].hist(ph["y"] * 1e6, 80, weights=w, color=c_sim, alpha=0.85)
    axs[0, 1].set_xlabel(r"$y$ at the IP, $\mu$m")
    axs[1, 0].hist(ph["E"], 80, weights=w, color=c_sim, alpha=0.85)
    axs[1, 0].set_xlabel("photon energy, keV"); axs[1, 0].set_ylabel("photons")
    axs[1, 1].hist(ph["theta"] * 1e3, 80, weights=w, color=c_sim, alpha=0.85)
    axs[1, 1].set_xlabel(r"$\theta$, mrad")
    for a in axs.ravel():
        a.ticklabel_format(axis="y", style="sci", scilimits=(0, 0))
    fig.tight_layout()
    return save(fig, "distributions")


def fig_misalign_analytic():
    fig, axs = plt.subplots(1, 3, figsize=(7.4, 2.7), sharey=True)
    specs = [("x", np.linspace(-3, 3, 241) * np.sqrt(sx2_tot), r"$\Delta x$, $\mu$m"),
             ("y", np.linspace(-3, 3, 241) * np.sqrt(sy2_tot), r"$\Delta y$, $\mu$m"),
             ("s", np.linspace(-3, 3, 241) * np.sqrt(sx2_tot) / np.sqrt(tan2), r"$\Delta s$, mm")]
    for ax, (kind, grid, lab) in zip(axs, specs):
        kw = {"x": "delta_x", "y": "delta_y", "s": "delta_s"}[kind]
        ax.plot(grid * (1e3 if kind == "s" else 1e6), flux_analytic(**{kw: grid}) / N_geom, color=c_an, lw=2, label="analytic")
        runs = shift_runs.get(kind, [])
        if runs:
            xs, ys = [], []
            for shift, path in runs:
                dd = load_photons(path)
                xs.append(shift * (1e3 if kind == "s" else 1e6)); ys.append(dd["w"].sum() / N_geom)
            ax.plot(xs, ys, "o", color=c_sim, label="CAIN")
        ax.axvline(0, color="k", lw=0.5); ax.set_xlabel(lab); ax.legend(frameon=False, fontsize=9)
    axs[0].set_ylabel(r"$N/N_0$")
    fig.tight_layout()
    return save(fig, "misalign_analytic")


def fig_cumulative():
    t_max = 5.0 * theta_0
    tt = np.linspace(0, t_max, 400)
    sim_c = np.array([ph["w"][ph["theta"] < t].sum() for t in tt])
    an_c = an_cum_at(tt)
    fig, axs = plt.subplots(1, 2, figsize=(7.4, 3.0), gridspec_kw=dict(width_ratios=[1.5, 1]))
    axs[0].plot(tt * 1e3, an_c, color=c_an, lw=2, label="analytic")
    axs[0].plot(tt * 1e3, sim_c, color=c_sim, lw=1.6, ls="--", label="CAIN")
    axs[0].axvline(np.arctan(R_nom / L_nom) * 1e3, color="k", lw=0.8, ls=":")
    axs[0].set_xlabel(r"$\theta$, mrad"); axs[0].set_ylabel(r"photons within $\theta$"); axs[0].legend(frameon=False)
    ratio = np.divide(sim_c, an_c, out=np.full_like(an_c, np.nan), where=an_c > 0)
    axs[1].plot(tt * 1e3, ratio, color=c_aux, lw=1.6); axs[1].axhline(1, color="k", lw=0.6)
    axs[1].set_ylim(0, 2); axs[1].set_xlabel(r"$\theta$, mrad"); axs[1].set_ylabel("CAIN / analytic")
    fig.tight_layout()
    return save(fig, "cumulative"), tt, sim_c, an_c


def fig_differential():
    n_b = 60
    edges = np.linspace(0, 4.0 * theta_0, n_b + 1)
    sim_h, _ = np.histogram(ph["theta"], edges, weights=ph["w"])
    cen = 0.5 * (edges[1:] + edges[:-1])
    an_h = np.diff(an_cum_at(edges))
    fig, ax = plt.subplots(figsize=(5.2, 3.0))
    ax.step(edges[:-1] * 1e3, an_h / np.diff(edges) * 1e-3, where="post", color=c_an, lw=2, label="analytic")
    ax.plot(cen * 1e3, sim_h / np.diff(edges) * 1e-3, ".", color=c_sim, ms=6, label="CAIN")
    ax.set_xlabel(r"$\theta$, mrad"); ax.set_ylabel(r"$dN/d\theta$, photons/mrad"); ax.legend(frameon=False)
    ax.ticklabel_format(axis="y", style="sci", scilimits=(0, 0))
    return save(fig, "differential")


def fig_energy_angle():
    tt = np.linspace(0, 3 * theta_0, 300)
    sel = ph["theta"] < 3 * theta_0
    fig, ax = plt.subplots(figsize=(5.2, 3.2))
    ax.hist2d(ph["theta"][sel] * 1e3, ph["E"][sel], bins=[90, 90], weights=ph["w"][sel], cmap="viridis", cmin=1e-30)
    ax.plot(tt * 1e3, np.interp(tt, an_theta, an_E_keV), color="w", lw=2.2)
    ax.plot(tt * 1e3, np.interp(tt, an_theta, an_E_keV), color=c_sim, lw=1.0, ls="--", label="analytic $E(\\theta)$")
    ax.set_xlabel(r"$\theta$, mrad"); ax.set_ylabel("energy, keV"); ax.legend(frameon=False, loc="upper right")
    ax.grid(False)
    return save(fig, "energy_angle")


def scan_displacement(axis):
    rmax = offset_max_in_R * R_nom
    offs = np.linspace(-rmax, rmax, n_offsets)
    out = {}
    for f in aperture_factors:
        R = f * R_nom
        sn, sb, an_, ab = [], [], [], []
        for o in offs:
            dx, dy = (o, dy_nom) if axis == "x" else (dx_nom, o)
            n, bw, _ = sim_window(ph, L_nom, R, dx, dy)
            a_n, a_bw = an_window(L_nom, R, dx, dy, nr=40, nphi=60)
            sn.append(n); sb.append(bw); an_.append(a_n); ab.append(np.hypot(a_bw, bw_energy_floor))
        out[f] = dict(sim_n=np.array(sn), sim_bw=np.array(sb), an_n=np.array(an_), an_bw=np.array(ab))
    return offs, out


def fig_displacement(axis, offs, res):
    fig, axs = plt.subplots(1, 2, figsize=(7.4, 3.1))
    cols = plt.cm.viridis(np.linspace(0.05, 0.85, len(aperture_factors)))
    for col, f in zip(cols, aperture_factors):
        lab = f"R = {f * R_nom * 1e3:.2f} mm"
        axs[0].plot(offs * 1e3, res[f]["an_n"], color=col, lw=2, label=lab)
        axs[0].plot(offs * 1e3, res[f]["sim_n"], ".", color=col, ms=5, mfc="none")
        axs[1].plot(offs * 1e3, 100 * res[f]["an_bw"], color=col, lw=2, label=lab)
        axs[1].plot(offs * 1e3, 100 * res[f]["sim_bw"], ".", color=col, ms=5, mfc="none")
    axs[0].set_xlabel(rf"collimator displacement ${axis}$, mm"); axs[0].set_ylabel("photons in the window")
    axs[1].set_xlabel(rf"collimator displacement ${axis}$, mm"); axs[1].set_ylabel("bandwidth BW, %")
    axs[0].ticklabel_format(axis="y", style="sci", scilimits=(0, 0))
    pr = [plt.Line2D([], [], color="k", marker=".", ls="", mfc="none"), plt.Line2D([], [], color="k", ls="-")]
    hd, lb = pr, ["CAIN (points)", "analytic (lines)"]
    h0, l0 = axs[0].get_legend_handles_labels()
    fig.tight_layout()
    fig.legend(h0 + hd, l0 + lb, loc="upper center", bbox_to_anchor=(0.5, 0.0), ncol=len(h0 + hd), frameon=False, fontsize=8.5)
    return save(fig, f"displacement_{axis}")


def formula_png(tex, name, fontsize=15):
    fig = plt.figure(figsize=(0.1, 0.1))
    fig.text(0, 0, tex, fontsize=fontsize)
    path = os.path.join(fig_dir, name + ".png")
    fig.savefig(path, dpi=250, bbox_inches="tight", pad_inches=0.04, transparent=True)
    plt.close(fig)
    return path


fig_scheme()
fig_distributions()
fig_misalign_analytic()
_, tt_c, sim_c, an_c = fig_cumulative()
fig_differential()
fig_energy_angle()
offs_x, res_x = scan_displacement("x")
offs_y, res_y = scan_displacement("y")
fig_displacement("x", offs_x, res_x)
fig_displacement("y", offs_y, res_y)

f_flux = formula_png(r"$N=\frac{A_x\,A_y\,A_s\;\sigma_{th}\,N_{ph}\,N_{el}}{2\pi\,\sqrt{\sigma_y^2+\sigma_{las,y}^2}\;"
                     r"\sqrt{\sigma_x^2+\sigma_{las,x}^2+(\sigma_z^2+\sigma_t^2)\tan^2(\alpha/2)}}$", "f_flux", 15)
f_ax = formula_png(r"$A_x=\exp\left[-\frac{\Delta x^2}{2\,(\sigma_x^2+\sigma_{las,x}^2+(\sigma_z^2+\sigma_t^2)\tan^2(\alpha/2))}\right]$", "f_ax", 13)
f_ay = formula_png(r"$A_y=\exp\left[-\frac{\Delta y^2}{2\,(\sigma_y^2+\sigma_{las,y}^2)}\right]$", "f_ay", 13)
f_as = formula_png(r"$A_s=\exp\left[-\frac{\Delta s^2\tan^2(\alpha/2)}{2\,(\sigma_x^2+\sigma_{las,x}^2+(\sigma_z^2+\sigma_t^2)\tan^2(\alpha/2))}\right]$", "f_as", 13)
f_kin = formula_png(r"$x=\frac{4\cos^2(\alpha/2)\,E_0\,\omega_0}{m^2c^4},\quad E(\theta)=\frac{E_0\,x/(x+1)}{1+\theta^2/\theta_0^2},"
                    r"\quad \theta_0=\frac{mc^2}{E_0}\sqrt{x+1}$", "f_kin", 14)
f_dn = formula_png(r"$\frac{dN}{d\theta}=P\,\frac{d\sigma}{dy}\left|\frac{dy}{d\theta}\right|,\quad "
                   r"\frac{d\sigma}{dy}=\frac{2\sigma_0}{x}\left[\frac{1}{1-y}+1-y-4u(1-u)\right],\quad u=\frac{y}{x(1-y)}$", "f_dn", 14)
f_win = formula_png(r"$N(R,L,\Delta x,\Delta y)=\iint_{|\vec r-\vec\Delta|<R}\frac{dN}{d\Omega}\,d\Omega,\qquad "
                    r"\frac{dN}{d\Omega}=\frac{1}{2\pi\sin\theta}\frac{dN}{d\theta},\quad \tan\theta=\frac{|\vec r|}{L}$", "f_win", 14)

# ═══════════════════════════════ numbers for the text ═══════════════════════════════
def drop_offset(offs, n, level=0.9):
    """smallest |offset| where the simulated N falls below `level` * N(0)."""
    n0 = n[np.argmin(np.abs(offs))]
    pos = offs >= 0
    o, v = offs[pos], n[pos] / n0
    idx = np.where(v < level)[0]
    if idx.size == 0:
        return np.nan
    i = idx[0]
    return o[i - 1] + (level - v[i - 1]) * (o[i] - o[i - 1]) / (v[i] - v[i - 1]) if i > 0 else o[0]


i1 = aperture_factors.index(1.0)
drop_x = drop_offset(offs_x, res_x[1.0]["sim_n"]); drop_y = drop_offset(offs_y, res_y[1.0]["sim_n"])
an_drop_x = drop_offset(offs_x, res_x[1.0]["an_n"])
frac_sim = sim_nom_n / N_sim_total
frac_an = an_nom_n / N_geom
r_flux = N_sim_total / N_geom
r_win = sim_nom_n / an_nom_n

summary = dict(h5=h5_path, n_macro_photons=int(n_macro_ph), N_sim_total=float(N_sim_total), N_analytic=float(N_geom),
               ratio_sim_over_analytic_total=float(r_flux),
               N_window_sim=float(sim_nom_n), N_window_analytic=float(an_nom_n), ratio_window=float(r_win),
               BW_window_sim=float(sim_nom_bw), BW_window_analytic=float(an_nom_bw), BW_window_analytic_with_spread=float(an_nom_bw_tot),
               norm_check_mathematica_over_geometric=float(norm_ratio),
               N_drop10_dx_mm_sim=float(drop_x * 1e3), N_drop10_dy_mm_sim=float(drop_y * 1e3), N_drop10_dx_mm_analytic=float(an_drop_x * 1e3),
               gamma=float(gamma), E_edge_keV=float(E_edge_keV), theta_0_mrad=float(theta_0 * 1e3))
with open(os.path.join(report_dir, "report_summary.json"), "w") as fh:
    json.dump(summary, fh, indent=2)

# ═══════════════════════════════ PDF ═══════════════════════════════
from reportlab.lib.pagesizes import A4                                      # noqa: E402
from reportlab.lib.units import mm                                          # noqa: E402
from reportlab.lib.styles import ParagraphStyle                             # noqa: E402
from reportlab.lib import colors                                            # noqa: E402
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER                       # noqa: E402
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle,  # noqa: E402
                                KeepTogether, PageBreak)
from reportlab.pdfbase import pdfmetrics                                    # noqa: E402
from reportlab.pdfbase.ttfonts import TTFont                                # noqa: E402

ttf = os.path.join(matplotlib.get_data_path(), "fonts", "ttf")
pdfmetrics.registerFont(TTFont("Serif", os.path.join(ttf, "DejaVuSerif.ttf")))
pdfmetrics.registerFont(TTFont("Serif-B", os.path.join(ttf, "DejaVuSerif-Bold.ttf")))
pdfmetrics.registerFont(TTFont("Serif-I", os.path.join(ttf, "DejaVuSerif-Italic.ttf")))
pdfmetrics.registerFont(TTFont("Serif-BI", os.path.join(ttf, "DejaVuSerif-BoldItalic.ttf")))
pdfmetrics.registerFontFamily("Serif", normal="Serif", bold="Serif-B", italic="Serif-I", boldItalic="Serif-BI")

st_body = ParagraphStyle("body", fontName="Serif", fontSize=9.6, leading=13.4, alignment=TA_JUSTIFY, spaceAfter=5)
st_h1 = ParagraphStyle("h1", fontName="Serif-B", fontSize=14, leading=18, spaceBefore=12, spaceAfter=6, keepWithNext=1)
st_h2 = ParagraphStyle("h2", fontName="Serif-B", fontSize=11, leading=14, spaceBefore=8, spaceAfter=4, keepWithNext=1)
st_cap = ParagraphStyle("cap", fontName="Serif", fontSize=8.6, leading=11, alignment=TA_JUSTIFY, spaceAfter=8, textColor=colors.HexColor("#222222"))
st_title = ParagraphStyle("title", fontName="Serif-B", fontSize=19, leading=24, alignment=TA_CENTER, spaceAfter=4)
st_sub = ParagraphStyle("sub", fontName="Serif", fontSize=10.5, leading=14, alignment=TA_CENTER, spaceAfter=10, textColor=colors.HexColor("#444444"))
st_bul = ParagraphStyle("bul", parent=st_body, leftIndent=14, bulletIndent=3, spaceAfter=3)

from PIL import Image as PILImage                                           # noqa: E402

page_w = A4[0] - 40 * mm
fig_counter = [0]


def img(path, width_frac=1.0, dpi_scale=None):
    w, hgt = PILImage.open(path).size
    wd = page_w * width_frac if dpi_scale is None else w / dpi_scale * 25.4 * mm / 25.4
    return Image(path, width=wd, height=wd * hgt / w)


def formula(path, scale_mm_per_100px=None):
    w, hgt = PILImage.open(path).size
    wd = min(page_w, w / 250 * 25.4 * mm * 1.05)       # 250 dpi rendering -> physical size, slightly enlarged
    im = Image(path, width=wd, height=wd * hgt / w)
    im.hAlign = "CENTER"
    return im


def figure(key, caption, width_frac=1.0):
    fig_counter[0] += 1
    im = img(figs[key], width_frac)
    im.hAlign = "CENTER"
    return KeepTogether([im, Paragraph(f"<b>Figure {fig_counter[0]}.</b> {caption}", st_cap)])


def table(rows, col_widths, header=True):
    t = Table(rows, colWidths=col_widths, hAlign="CENTER")
    style = [("FONT", (0, 0), (-1, -1), "Serif", 8.8), ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
             ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("TOPPADDING", (0, 0), (-1, -1), 2.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5)]
    if header:
        style += [("FONT", (0, 0), (-1, 0), "Serif-B", 8.8), ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e6e6e6"))]
    t.setStyle(TableStyle(style))
    return t


def sci(v, d=3):
    return f"{v:.{d}e}"


def page_number(canvas, doc):
    canvas.setFont("Serif", 8.5)
    canvas.drawCentredString(A4[0] / 2, 12 * mm, str(doc.page))


S = []
S.append(Paragraph("Analytic estimate vs CAIN simulation", st_title))
S.append(Paragraph(f"Compton source, E<sub>e</sub> = {beam_energy_MeV:g} MeV, collimator R = {R_nom * 1e3:g} mm at L = {L_nom:g} m &nbsp;·&nbsp; "
                   f"{datetime.date.today().isoformat()}", st_sub))

# 1 ── introduction
S.append(Paragraph("1&nbsp;&nbsp;Introduction", st_h1))
S.append(Paragraph(
    "This report compares the photon yield and the spectrum of an inverse Compton source obtained from the CAIN Monte-Carlo "
    "simulation with the analytic formulas used for fast estimates. The geometry is shown in Fig. 1: an electron bunch collides with a "
    "laser pulse at the interaction point (IP) under the angle &alpha;; the scattered &gamma;-rays are collimated by a circular window of "
    "radius <i>R</i> placed at the distance <i>L</i> from the IP. The following items are compared:", st_body))
for t in ["the total number of scattered photons per collision, including the dependence on the transverse (<i>&Delta;x</i>, <i>&Delta;y</i>) and "
          "longitudinal (<i>&Delta;s</i>) laser misalignment;",
          "the angular distribution of the photons, <i>dN/d&theta;</i> and the number of photons inside the cone <i>N(&lt;&theta;)</i>;",
          "the number of photons and the bandwidth inside the collimator window, including a transverse displacement of the collimator "
          "(<i>&Delta;x</i> and <i>&Delta;y</i> scans) for several apertures."]:
    S.append(Paragraph(t, st_bul, bulletText="•"))
S.append(figure("scheme", "Scheme of the collision and of the collimation (not to scale).", 0.8))

# 2 ── analytic
S.append(Paragraph("2&nbsp;&nbsp;Analytical description", st_h1))
S.append(Paragraph("2.1&nbsp;&nbsp;Total flux with misalignments", st_h2))
S.append(Paragraph("The number of scattered photons per bunch crossing (flux.ipynb, EPAC 2004 formula):", st_body))
S.append(formula(f_flux))
S.append(Paragraph("where <i>N<sub>ph</sub></i> and <i>N<sub>el</sub></i> are the numbers of laser photons and electrons, &sigma;<sub>th</sub> is the "
                   "Thomson cross section and &sigma;<sub>t</sub> = c&middot;&tau;<sub>las</sub>. The laser offsets "
                   "reduce the flux by the factors", st_body))
S.append(formula(f_ax)); S.append(formula(f_ay)); S.append(formula(f_as))
S.append(Paragraph("The original notebook uses &sigma;<sub>x</sub> in <i>A<sub>y</sub></i>; here &sigma;<sub>y</sub> is used (identical for round beams).", st_body))
S.append(Paragraph("2.2&nbsp;&nbsp;Angular distribution", st_h2))
S.append(Paragraph("The kinematics of the scattering and the angular distribution (flux_cross_num_in_theta.nb):", st_body))
S.append(formula(f_kin)); S.append(formula(f_dn))
S.append(Paragraph(
    f"The prefactor <i>P</i> is the same geometric factor as above. The Mathematica notebook uses &sigma;<sub>0</sub> = 2.5·10<super>-25</super> cm² together with "
    f"an explicit factor 10<super>-4</super>, i.e. &sigma;<sub>0</sub> = &pi;r<sub>e</sub>² = 2.5·10<super>-29</super> m²; this is what is used here. "
    f"Integrating <i>dN/d&theta;</i> over all angles reproduces the flux of Sec. 2.1 within {abs(norm_ratio - 1) * 100:.2f}%. "
    f"The on-axis edge is E<sub>max</sub> = {E_edge_keV:.2f} keV and the characteristic angle is &theta;<sub>0</sub> = {theta_0 * 1e3:.3f} mrad "
    f"(1/&gamma; = {1e3 / gamma:.3f} mrad).", st_body))
S.append(Paragraph("2.3&nbsp;&nbsp;Collimator window", st_h2))
S.append(Paragraph("The axisymmetric distribution is integrated over a circle of radius <i>R</i> whose centre is displaced from the beam axis:", st_body))
S.append(formula(f_win))
S.append(Paragraph(
    "The same integral weighted with <i>E(&theta;)</i> gives the mean energy and the r.m.s. spread, i.e. the bandwidth "
    "BW = &sigma;<sub>E</sub>/&lt;E&gt;. The analytic model describes a point-like source and monochromatic electrons, so "
    "the electron energy spread is added in quadrature as 2&delta;&gamma;/&gamma; (E &prop; &gamma;²). "
    "The electron emittance (angular divergence of the beam) and the finite source size are <b>not</b> in the model; "
    "they are included in CAIN and are the main origin of residual differences.", st_body))

# 3 ── simulation
S.append(Paragraph("3&nbsp;&nbsp;Numerical simulation", st_h1))
S.append(Paragraph(f"The photons were generated with CAIN (linear regime, NPH = {p.NPH}). The simulation uses {int(p.n_macro):d} macro-particles; "
                   f"the file <font face='Courier'>{os.path.basename(os.path.dirname(os.path.dirname(h5_path))) or h5_path}</font> "
                   f"contains {n_macro_ph} macro-photons representing N<sub>total</sub> = {N_sim_total:.4e} photons. "
                   f"All parameters below are read from <font face='Courier'>initial_param.py</font>.", st_body))
tw = [58 * mm, 36 * mm, 70 * mm]
rows_e = [["Electron beam parameter", "Value", "Comment"],
          ["Energy", f"{beam_energy_MeV:g} MeV", f"γ = {gamma:.1f}"],
          ["Bunch charge", f"{p.chargebunch * 1e12:g} pC", f"N_el = {n_el:.3e}"],
          ["Energy spread", f"{energy_spread * 100:.3g} %", "relative, r.m.s."],
          ["Normalised emittance (x / y)", f"{p.norm_emit_x * 1e6:g} / {p.norm_emit_y * 1e6:g} mm mrad", ""],
          ["Beam size at IP σx / σy", f"{p.sigma_e_x * 1e6:g} / {p.sigma_e_y * 1e6:g} µm", ""],
          ["Bunch length σz", f"{p.bunch_length * 1e6:g} µm", f"{p.bunch_length / c_light * 1e12:.3g} ps"]]
S.append(table(rows_e, tw))
S.append(Spacer(1, 6))
rows_l = [["Laser / geometry parameter", "Value", "Comment"],
          ["Wavelength", f"{p.laserwl:g} nm", f"ħω₀ = {omega_0:.4f} eV"],
          ["Pulse energy", f"{p.pulseE:g} J", f"N_ph = {n_ph_laser:.3e}"],
          ["Spot size σ_las (x / y)", f"{p.sigLrx:g} / {p.sigLry:g} µm", ""],
          ["Pulse length σ_t", f"{p.sigt:g} ps", f"c·σ_t = {sigma_t * 1e6:.0f} µm"],
          ["Collision angle α", f"{p.angle_deg:g}°", ""],
          ["Collimator: R / L", f"{R_nom * 1e3:g} mm / {L_nom:g} m", f"acceptance {np.arctan(R_nom / L_nom) * 1e3:.2f} mrad"],
          ["Collimator offset (x / y)", f"{dx_nom * 1e3:g} / {dy_nom * 1e3:g} mm", ""]]
S.append(table(rows_l, tw))
S.append(Spacer(1, 8))
S.append(figure("distributions", "Distributions of the scattered photons in the CAIN output: transverse position at the IP, energy and polar angle.", 0.9))

# 4 ── total flux
S.append(Paragraph("4&nbsp;&nbsp;Total flux and laser misalignment", st_h1))
S.append(Paragraph(
    f"For the nominal setup the analytic flux is N<sub>an</sub> = {N_geom:.4e} photons per collision; CAIN gives N<sub>CAIN</sub> = {N_sim_total:.4e}, "
    f"i.e. N<sub>CAIN</sub>/N<sub>an</sub> = <b>{r_flux:.3f}</b>.", st_body))
n_runs = sum(len(v) for v in shift_runs.values())
S.append(Paragraph(
    "Fig. 3 shows the analytic dependence of the flux on the offsets of the laser along x, y and along the beam axis s. The curves are "
    "Gaussian with the widths given by the quadratic sum of the beam sizes (and, for <i>&Delta;s</i>, divided by tan(&alpha;/2)). " +
    (f"The points are separate CAIN runs with shifted laser ({n_runs} runs)." if n_runs else
     "No shifted CAIN runs were supplied (<font face='Courier'>shift_runs</font> is empty), so only the analytic curves are drawn; "
     "add runs to the <font face='Courier'>shift_runs</font> dictionary to overlay them."), st_body))
S.append(figure("misalign_analytic", "Relative flux N/N<sub>0</sub> versus laser offset along x, y and s (analytic).", 1.0))

# 5 ── angular distribution
S.append(Paragraph("5&nbsp;&nbsp;Angular distribution of the photons", st_h1))
th_acc = np.arctan(R_nom / L_nom)
S.append(Paragraph(
    f"Fig. 4 compares the cumulative number of photons N(&lt;&theta;) with the analytic curve; the dotted line marks the collimator acceptance "
    f"({th_acc * 1e3:.2f} mrad). Inside the acceptance CAIN gives {sim_c[np.searchsorted(tt_c, th_acc)] if th_acc < tt_c[-1] else float('nan'):.3e} photons, the analytic model "
    f"{float(an_cum_at(th_acc)):.3e}. The differential distribution and the energy–angle correlation are shown in Figs. 5 and 6.", st_body))
S.append(figure("cumulative", "Number of photons within the polar angle &theta; (left) and the ratio CAIN/analytic (right).", 1.0))
S.append(figure("differential", "Differential angular distribution dN/d&theta;: analytic (line) and CAIN (points).", 0.7))
S.append(figure("energy_angle", "Energy–angle map of the CAIN photons with the analytic E(&theta;) (dashed).", 0.7))

# 6 ── collimator displacement
S.append(Paragraph("6&nbsp;&nbsp;Transverse displacement of the collimator", st_h1))
S.append(Paragraph(
    f"The collimator window is moved in x (Fig. 7) and in y (Fig. 8) while the electron-laser collision is unchanged. The number of photons that pass "
    f"and their bandwidth are computed from CAIN by straight-line propagation of every photon to the plane at <i>L</i> = {L_nom:g} m, and analytically by the "
    f"window integral of Sec. 2.3. For the nominal aperture (R = {R_nom * 1e3:g} mm) the number of photons falls to 90% of its value at a displacement of "
    f"{drop_x * 1e3:.2f} mm (x) and {drop_y * 1e3:.2f} mm (y) in CAIN; the analytic model gives {an_drop_x * 1e3:.2f} mm. "
    f"At zero offset the window contains {sim_nom_n:.4e} photons in CAIN ({frac_sim * 100:.1f}% of the total) and {an_nom_n:.4e} analytically ({frac_an * 100:.1f}%); "
    f"the bandwidth is {sim_nom_bw * 100:.2f}% in CAIN and {an_nom_bw_tot * 100:.2f}% analytically.", st_body))
S.append(figure("displacement_x", "Photons in the window (left) and bandwidth (right) versus the collimator displacement in x for three apertures: "
                "analytic (lines) and CAIN (open points).", 1.0))
S.append(figure("displacement_y", "The same as Fig. 7 for the displacement in y.", 1.0))

# 7 ── comparison table + conclusion
S.append(Paragraph("7&nbsp;&nbsp;Summary table and conclusion", st_h1))
rows_s = [["Quantity", "CAIN", "Analytic", "CAIN / analytic"],
          ["Total flux, photons", sci(N_sim_total), sci(N_geom), f"{r_flux:.3f}"],
          [f"Photons in window (R={R_nom * 1e3:g} mm)", sci(sim_nom_n), sci(an_nom_n), f"{r_win:.3f}"],
          ["Window fraction of the total, %", f"{frac_sim * 100:.2f}", f"{frac_an * 100:.2f}", f"{frac_sim / frac_an:.3f}"],
          ["Bandwidth in window, %", f"{sim_nom_bw * 100:.2f}", f"{an_nom_bw_tot * 100:.2f}", f"{sim_nom_bw / an_nom_bw_tot:.3f}"],
          ["Photons within θ_0", sci(ph['w'][ph['theta'] < theta_0].sum()), sci(float(an_cum_at(theta_0))),
           f"{ph['w'][ph['theta'] < theta_0].sum() / float(an_cum_at(theta_0)):.3f}"]]
S.append(table(rows_s, [64 * mm, 34 * mm, 34 * mm, 32 * mm]))
S.append(Spacer(1, 8))
S.append(Paragraph("Conclusion", st_h2))
def verdict(r, tol=0.05):
    return "agrees within %d%%" % round(tol * 100) if abs(r - 1) < tol else ("is %.0f%% %s" % (abs(r - 1) * 100, "higher" if r > 1 else "lower"))


concl = [f"The total flux obtained in CAIN is {r_flux:.3f} of the analytic value (the simulation {verdict(r_flux)}). "
         f"Differences can come from the finite emittance, energy spread and bunch-laser overlap, which the formula "
         f"treats in a simplified way, and from the statistics of the simulation ({n_macro_ph} macro-photons).",
         f"Fraction of the photons inside the nominal collimator (theta &lt; {th_acc * 1e3:.2f} mrad): {frac_sim * 100:.1f}% in CAIN versus "
         f"{frac_an * 100:.1f}% analytically; the CAIN/analytic ratio of the cumulative number at &theta;<sub>0</sub> = {theta_0 * 1e3:.2f} mrad is "
         f"{ph['w'][ph['theta'] < theta_0].sum() / float(an_cum_at(theta_0)):.3f}.",
         f"A collimator shift of about {drop_x * 1e3:.2f} mm in x and {drop_y * 1e3:.2f} mm in y reduces the transmitted flux by 10% "
         f"(R = {R_nom * 1e3:g} mm, L = {L_nom:g} m).",
         "Laser misalignments reduce the flux with Gaussian dependences; the transverse tolerances are of the order of the beam size "
         f"(σ<sub>x</sub>,tot = {np.sqrt(sx2_tot) * 1e6:.1f} µm, σ<sub>y</sub>,tot = {np.sqrt(sy2_tot) * 1e6:.1f} µm), the longitudinal one is larger by 1/tan(α/2) "
         f"(σ<sub>s</sub> ≈ {np.sqrt(sx2_tot) / np.sqrt(tan2) * 1e3:.2f} mm).",
         f"Bandwidth in the nominal window: {sim_nom_bw * 100:.2f}% (CAIN) versus {an_nom_bw_tot * 100:.2f}% (analytic, with the energy-spread term). "
         "The emittance and the source size enter only in CAIN."]
for t in concl:
    S.append(Paragraph(t, st_bul, bulletText="•"))

doc = SimpleDocTemplate(pdf_path, pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm, topMargin=18 * mm, bottomMargin=20 * mm,
                        title="Analytic estimate vs CAIN simulation", author="")
doc.build(S, onFirstPage=page_number, onLaterPages=page_number)
print("report written:", pdf_path)
print(json.dumps(summary, indent=2))
