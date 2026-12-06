"""
vfx_engine.py — موتور افکت‌های بصری مینیمال و رویه‌ای (Pure NumPy — بدون هیچ وابستگی خارجی)
تولید هاله‌های نوری بسیار ظریف، خط نوری تیتراژ، موج تابشی و چرخ فاز مختلط (RGBA)
برای ترکیب کاملاً تمیز روی پس‌زمینه مشکی خالص (#000000).
"""
import math
import numpy as np


def hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    h = hex_color.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def _gaussian_blur_2d(arr: np.ndarray, sigma: float = 1.5) -> np.ndarray:
    """بلور گاوسی دو‌بعدی تفکیک‌پذیر با NumPy خالص (بدون نیاز به SciPy)."""
    if sigma <= 0:
        return arr
    radius = max(1, int(math.ceil(3.0 * sigma)))
    x = np.arange(-radius, radius + 1, dtype=np.float32)
    kernel = np.exp(-0.5 * (x / sigma) ** 2)
    kernel /= kernel.sum()

    # هم‌گشت افقی سپس عمودی
    padded_x = np.pad(arr, ((0, 0), (radius, radius)), mode="edge")
    temp = np.apply_along_axis(lambda row: np.convolve(row, kernel, mode="valid"), 1, padded_x)
    padded_y = np.pad(temp, ((radius, radius), (0, 0)), mode="edge")
    out = np.apply_along_axis(lambda col: np.convolve(col, kernel, mode="valid"), 0, padded_y)
    return out


def create_glow_orb_rgba(
    color_hex: str,
    size: int = 192,
    core_intensity: float = 0.95,
    halo_power: float = 3.6,
    max_alpha: float = 0.78,
) -> np.ndarray:
    """نقطه نوری مینیمال و تمیز با هسته روشن و هاله نرم (RGBA uint8)."""
    r_c, g_c, b_c = hex_to_rgb(color_hex)
    y, x = np.mgrid[0:size, 0:size].astype(np.float32)
    nx = (x / (size - 1)) * 2.0 - 1.0
    ny = (y / (size - 1)) * 2.0 - 1.0
    dist = np.sqrt(nx * nx + ny * ny)

    edge_fade = np.clip(1.0 - dist, 0.0, 1.0)
    halo = np.exp(-(dist ** 2) * halo_power) * (edge_fade ** 1.4)
    core = np.exp(-(dist ** 2) * 26.0) * core_intensity

    alpha = np.clip((halo * 0.70 + core * 0.96) * max_alpha, 0.0, 1.0)
    white_mix = np.clip(core * 0.65, 0.0, 0.80)

    r = r_c * (1.0 - white_mix) + 250.0 * white_mix
    g = g_c * (1.0 - white_mix) + 248.0 * white_mix
    b = b_c * (1.0 - white_mix) + 245.0 * white_mix

    rgba = np.zeros((size, size, 4), dtype=np.uint8)
    rgba[:, :, 0] = np.clip(r, 0, 255).astype(np.uint8)
    rgba[:, :, 1] = np.clip(g, 0, 255).astype(np.uint8)
    rgba[:, :, 2] = np.clip(b, 0, 255).astype(np.uint8)
    rgba[:, :, 3] = np.clip(alpha * 255.0, 0, 255).astype(np.uint8)
    return rgba


def create_soft_aura_rgba(
    color_hex: str,
    width: int = 384,
    height: int = 192,
    max_alpha: float = 0.22,
) -> np.ndarray:
    """هاله بیضوی بسیار ملایم برای عمق‌دهی پشت معادلات کلیدی."""
    r_c, g_c, b_c = hex_to_rgb(color_hex)
    y, x = np.mgrid[0:height, 0:width].astype(np.float32)
    nx = (x / (width - 1)) * 2.0 - 1.0
    ny = (y / (height - 1)) * 2.0 - 1.0
    r2 = nx * nx + ny * ny

    falloff = np.exp(-r2 * 2.9) * np.clip(1.0 - np.sqrt(r2), 0.0, 1.0)
    alpha = _gaussian_blur_2d(falloff, sigma=2.0)
    if alpha.max() > 0:
        alpha = (alpha / alpha.max()) * max_alpha

    rgba = np.zeros((height, width, 4), dtype=np.uint8)
    rgba[:, :, 0] = r_c
    rgba[:, :, 1] = g_c
    rgba[:, :, 2] = b_c
    rgba[:, :, 3] = np.clip(alpha * 255.0, 0, 255).astype(np.uint8)
    return rgba


def create_anamorphic_flare_rgba(
    color_hex: str,
    width: int = 768,
    height: int = 96,
    max_alpha: float = 0.66,
) -> np.ndarray:
    """خط نوری افقی مدرن و ظریف برای تیتراژ سینمایی."""
    r_c, g_c, b_c = hex_to_rgb(color_hex)
    y, x = np.mgrid[0:height, 0:width].astype(np.float32)
    nx = (x / (width - 1)) * 2.0 - 1.0
    ny = (y / (height - 1)) * 2.0 - 1.0

    streak = np.exp(-(ny ** 2) * 52.0) * np.exp(-(nx ** 2) * 4.4)
    core = np.exp(-(ny ** 2) * 140.0) * np.exp(-(nx ** 2) * 18.0)
    alpha = np.clip((streak * 0.72 + core * 0.92) * max_alpha, 0.0, 1.0)
    white_mix = np.clip(core * 0.78, 0.0, 0.88)

    rgba = np.zeros((height, width, 4), dtype=np.uint8)
    rgba[:, :, 0] = np.clip(r_c * (1.0 - white_mix) + 250.0 * white_mix, 0, 255).astype(np.uint8)
    rgba[:, :, 1] = np.clip(g_c * (1.0 - white_mix) + 248.0 * white_mix, 0, 255).astype(np.uint8)
    rgba[:, :, 2] = np.clip(b_c * (1.0 - white_mix) + 245.0 * white_mix, 0, 255).astype(np.uint8)
    rgba[:, :, 3] = np.clip(alpha * 255.0, 0, 255).astype(np.uint8)
    return rgba


def create_radiation_ring_rgba(color_hex: str, size: int = 160) -> np.ndarray:
    """موج ظریف تابشی برای لحظه واپاشی هسته‌های رادیواکتیو."""
    r_c, g_c, b_c = hex_to_rgb(color_hex)
    y, x = np.mgrid[0:size, 0:size].astype(np.float32)
    nx = (x / (size - 1)) * 2.0 - 1.0
    ny = (y / (size - 1)) * 2.0 - 1.0
    r = np.sqrt(nx * nx + ny * ny)

    ring = np.exp(-((r - 0.72) ** 2) / (2.0 * 0.045 ** 2))
    ring = _gaussian_blur_2d(ring, sigma=1.1)
    if ring.max() > 0:
        ring = ring / ring.max()

    rgba = np.zeros((size, size, 4), dtype=np.uint8)
    rgba[:, :, 0] = r_c
    rgba[:, :, 1] = g_c
    rgba[:, :, 2] = b_c
    rgba[:, :, 3] = np.clip(ring * 195.0, 0, 255).astype(np.uint8)
    return rgba


def create_complex_phase_wheel_rgba(size: int = 420) -> np.ndarray:
    """چرخ فاز مختلط ظریف و مدرن برای نمایش بصری چرخش 2^i."""
    y, x = np.mgrid[0:size, 0:size].astype(np.float32)
    nx = (x / (size - 1)) * 2.0 - 1.0
    ny = -((y / (size - 1)) * 2.0 - 1.0)
    r = np.sqrt(nx * nx + ny * ny)
    theta = np.arctan2(ny, nx)
    hue = (theta / (2.0 * math.pi)) % 1.0

    h6 = hue * 6.0
    sector = np.floor(h6).astype(np.int32) % 6
    f = h6 - np.floor(h6)
    s = 0.72
    p = 1.0 - s
    q = 1.0 - s * f
    t = 1.0 - s * (1.0 - f)

    r_ch = np.select([sector == 0, sector == 1, sector == 2, sector == 3, sector == 4, sector == 5], [1.0, q, p, p, t, 1.0])
    g_ch = np.select([sector == 0, sector == 1, sector == 2, sector == 3, sector == 4, sector == 5], [t, 1.0, 1.0, q, p, p])
    b_ch = np.select([sector == 0, sector == 1, sector == 2, sector == 3, sector == 4, sector == 5], [p, p, t, 1.0, 1.0, q])

    ring = np.exp(-((r - 0.74) ** 2) / (2.0 * 0.032 ** 2))
    halo = np.exp(-((r - 0.74) ** 2) / (2.0 * 0.11 ** 2)) * 0.20
    alpha = np.clip(ring + halo, 0.0, 1.0) * np.clip(1.0 - np.maximum(r - 0.92, 0.0) / 0.08, 0.0, 1.0)
    alpha = _gaussian_blur_2d(alpha, sigma=1.1)

    rgba = np.zeros((size, size, 4), dtype=np.uint8)
    rgba[:, :, 0] = np.clip(r_ch * 255.0, 0, 255).astype(np.uint8)
    rgba[:, :, 1] = np.clip(g_ch * 255.0, 0, 255).astype(np.uint8)
    rgba[:, :, 2] = np.clip(b_ch * 255.0, 0, 255).astype(np.uint8)
    rgba[:, :, 3] = np.clip(alpha * 205.0, 0, 255).astype(np.uint8)
    return rgba
