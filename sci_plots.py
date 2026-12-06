"""
sci_plots.py — موتور نمودارهای علمی مینیمال (Matplotlib + NumPy)
پالت گرم و خنثی (زرد طلایی، سبز، بنفش، خاکستری گرم) با پس‌زمینه کاملاً شفاف (RGBA).
"""
import math
import os
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def render_monte_carlo_decay_plot(out_path: str = "_generated_mc_decay.png", dpi: int = 360) -> str:
    """
    شبیه‌سازی واقعی مونت‌کارلو برای ۴۰ آزمایش مستقل واپاشی ۶۴ اتم رادیواکتیو
    با طراحی مدرن، مینیمال و پالت رنگ‌های گرم و خنثی.
    """
    rng = np.random.default_rng(2026)
    n_atoms = 64
    n_trials = 40
    t_grid = np.linspace(0.0, 3.2, 420)
    lam = math.log(2.0)

    fig, ax = plt.subplots(figsize=(6.4, 4.7), dpi=dpi)
    fig.patch.set_alpha(0.0)
    ax.patch.set_alpha(0.0)

    # ۴۰ مسیر تصادفی مستقل با سبز مدرن و ظریف
    for _ in range(n_trials):
        decay_times = rng.exponential(scale=1.0 / lam, size=n_atoms)
        remaining = np.sum(decay_times[:, None] > t_grid[None, :], axis=0)
        ax.plot(t_grid, remaining, color="#4ADE80", alpha=0.13, linewidth=1.05, zorder=2)

    # میانگین نظری و نوار انحراف معیار ۱-سیگما با رنگ گرم شنی/طلایی
    p_surv = 2.0 ** (-t_grid)
    mean_n = n_atoms * p_surv
    std_n = np.sqrt(n_atoms * p_surv * (1.0 - p_surv))

    ax.fill_between(
        t_grid,
        np.clip(mean_n - std_n, 0, n_atoms),
        np.clip(mean_n + std_n, 0, n_atoms),
        color="#FACC15",
        alpha=0.13,
        zorder=3,
    )

    # منحنی دقیق نظری با زرد طلایی گرم و درخشش بسیار کنترل‌شده
    ax.plot(t_grid, mean_n, color="#F59E0B", linewidth=7.0, alpha=0.14, zorder=4)
    ax.plot(t_grid, mean_n, color="#FACC15", linewidth=2.8, alpha=0.98, zorder=5)

    # نقطه کلیدی t = 0.5T با رنگ بنفش مدرن و حاشیه سفید گرم
    t_half = 0.5
    n_true = n_atoms * (2.0 ** (-t_half))
    ax.scatter([t_half], [n_true], color="#C084FC", s=95, zorder=7, edgecolors="#FAF8F5", linewidths=1.4)
    ax.vlines(t_half, 0, n_true, color="#C084FC", linestyles=":", linewidth=1.4, alpha=0.85, zorder=6)

    ax.set_xlim(0.0, 3.25)
    ax.set_ylim(0.0, 68.0)
    ax.set_xticks([0, 0.5, 1, 2, 3])
    ax.set_xticklabels(["0", "0.5T", "1T", "2T", "3T"], color="#A8A29E", fontsize=12)
    ax.set_yticks([0, 16, 32, 48, 64])
    ax.set_yticklabels(["0", "16", "32", "48", "64"], color="#A8A29E", fontsize=12)
    ax.grid(color="#A8A29E", alpha=0.10, linestyle="--", linewidth=0.75)

    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["bottom", "left"]:
        ax.spines[spine].set_color("#57534E")
        ax.spines[spine].set_linewidth(1.3)

    ax.tick_params(colors="#A8A29E", length=4)
    plt.tight_layout(pad=0.35)
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    fig.savefig(out_path, dpi=dpi, transparent=True)
    plt.close(fig)
    return out_path
