"""
vfx_engine.py — موتور کمکی برای چرخ فاز مختلط با رنگ‌های ماژیکی شفاف (Pure NumPy)
پس‌زمینه بیرون حلقه کاملاً شفاف (alpha=0) است تا مشکی خالص #000000 بدون کوچک‌ترین تغییر بماند.
"""
import math
import numpy as np


def create_complex_phase_wheel_rgba(size: int = 420) -> np.ndarray:
    """چرخ فاز مختلط با رنگ‌های ماژیکی زنده و لبه تمیز (بدون مه نئونی) روی پس‌زمینه کاملاً مشکی."""
    y, x = np.mgrid[0:size, 0:size].astype(np.float32)
    nx = (x / (size - 1)) * 2.0 - 1.0
    ny = -((y / (size - 1)) * 2.0 - 1.0)
    r = np.sqrt(nx * nx + ny * ny)
    theta = np.arctan2(ny, nx)
    hue = (theta / (2.0 * math.pi)) % 1.0

    # رنگ‌های ماژیکی زنده و خوانا
    h6 = hue * 6.0
    sector = np.floor(h6).astype(np.int32) % 6
    f = h6 - np.floor(h6)
    s = 0.72
    v = 1.0
    p = v * (1.0 - s)
    q = v * (1.0 - s * f)
    t = v * (1.0 - s * (1.0 - f))

    r_ch = np.select([sector == 0, sector == 1, sector == 2, sector == 3, sector == 4, sector == 5], [v, q, p, p, t, v])
    g_ch = np.select([sector == 0, sector == 1, sector == 2, sector == 3, sector == 4, sector == 5], [t, v, v, q, p, p])
    b_ch = np.select([sector == 0, sector == 1, sector == 2, sector == 3, sector == 4, sector == 5], [p, p, t, v, v, q])

    # حلقه تمیز ماژیکی با لبه ضدپله‌ای نرم و کاملاً صفر بیرون حلقه
    ring_dist = np.abs(r - 0.74)
    alpha = np.clip(1.0 - (ring_dist - 0.022) / 0.018, 0.0, 1.0)
    alpha = np.where(alpha < 0.02, 0.0, alpha)

    rgba = np.zeros((size, size, 4), dtype=np.uint8)
    rgba[:, :, 0] = np.clip(r_ch * 255.0, 0, 255).astype(np.uint8)
    rgba[:, :, 1] = np.clip(g_ch * 255.0, 0, 255).astype(np.uint8)
    rgba[:, :, 2] = np.clip(b_ch * 255.0, 0, 255).astype(np.uint8)
    rgba[:, :, 3] = np.clip(alpha * 245.0, 0, 255).astype(np.uint8)
    return rgba
