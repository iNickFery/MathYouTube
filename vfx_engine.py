"""
vfx_engine.py — موتور بافت تخته سیاه مات و افکت‌های گچ/ماژیک (Pure NumPy — بدون وابستگی خارجی)
تولید سطح تخته سیاه واقعی (ذغالی مات با بافت ریز، رد ملایم تخته‌پاک‌کن و نورپردازی نرم استودیو)،
لکه‌های پودری گچ، خط ماژیک دست‌کشیده و چرخ رنگ گچی برای پس‌زمینه #121417.
"""
import math
import numpy as np


def hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    h = hex_color.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def _gaussian_blur_2d(arr: np.ndarray, sigma: float = 1.5) -> np.ndarray:
    """بلور گاوسی دو‌بعدی تفکیک‌پذیر با NumPy خالص."""
    if sigma <= 0:
        return arr
    radius = max(1, int(math.ceil(3.0 * sigma)))
    x = np.arange(-radius, radius + 1, dtype=np.float32)
    kernel = np.exp(-0.5 * (x / sigma) ** 2)
    kernel /= kernel.sum()

    padded_x = np.pad(arr, ((0, 0), (radius, radius)), mode="edge")
    temp = np.apply_along_axis(lambda row: np.convolve(row, kernel, mode="valid"), 1, padded_x)
    padded_y = np.pad(temp, ((radius, radius), (0, 0)), mode="edge")
    return np.apply_along_axis(lambda col: np.convolve(col, kernel, mode="valid"), 0, padded_y)


def create_blackboard_surface_rgb(width: int = 1920, height: int = 1080) -> np.ndarray:
    """
    تولید بافت واقعی تخته سیاه مات استودیویی (RGB uint8):
    - رنگ پایه ذغالی مات (#121417 -> RGB 18, 20, 23) در گوشه‌ها برای اتصال نامحسوس به صحنه‌های 3D
    - نور ملایم استودیویی در مرکز تخته (کمی روشن‌تر: حدود RGB 27, 30, 34)
    - رد بسیار محو و طبیعی تخته‌پاک‌کن و غبار گچ (با FFT فرکانس پایین)
    - دانه ریز مات سطح تخته (بدون شلوغی و بدون ایجاد خطا در فشرده‌سازی یوتیوب)
    """
    y, x = np.mgrid[0:height, 0:width].astype(np.float32)
    nx = (x / (width - 1)) * 2.0 - 1.0
    ny = (y / (height - 1)) * 2.0 - 1.0

    # ۱. نورپردازی ملایم و یکنواخت از بالای مرکز تخته
    r2 = (nx * 0.90) ** 2 + ((ny + 0.12) * 1.10) ** 2
    spotlight = np.exp(-r2 * 1.65)

    # ۲. ابرهای بسیار محو رد تخته‌پاک‌کن (ساخته‌شده در ابعاد کوچک و کشیده‌شده برای سرعت و نرمی بالا)
    rng = np.random.default_rng(2026)
    small_h, small_w = 108, 192
    raw_cloud = rng.standard_normal((small_h, small_w)).astype(np.float32)
    # کشیدگی افقی شبیه حرکت دست با تخته‌پاک‌کن
    spec = np.fft.rfft2(raw_cloud)
    fy = np.fft.fftfreq(small_h)[:, None]
    fx = np.fft.rfftfreq(small_w)[None, :]
    cloud_filter = np.exp(-((fx * 18.0) ** 2 + (fy * 9.0) ** 2))
    cloud_small = np.fft.irfft2(spec * cloud_filter, s=(small_h, small_w)).astype(np.float32)
    cloud_small = (cloud_small - cloud_small.mean()) / (cloud_small.std() + 1e-6)

    # درون‌یابی دوخطی سریع به ابعاد کامل
    yi = np.linspace(0, small_h - 1, height, dtype=np.float32)
    xi = np.linspace(0, small_w - 1, width, dtype=np.float32)
    y0 = np.floor(yi).astype(np.int32)
    x0 = np.floor(xi).astype(np.int32)
    y1 = np.minimum(y0 + 1, small_h - 1)
    x1 = np.minimum(x0 + 1, small_w - 1)
    wy = (yi - y0)[:, None]
    wx = (xi - x0)[None, :]
    cloud = (
        cloud_small[y0[:, None], x0[None, :]] * (1 - wy) * (1 - wx)
        + cloud_small[y0[:, None], x1[None, :]] * (1 - wy) * wx
        + cloud_small[y1[:, None], x0[None, :]] * wy * (1 - wx)
        + cloud_small[y1[:, None], x1[None, :]] * wy * wx
    )

    # محو کردن غبار در گوشه‌ها تا لبه‌ها دقیقاً هم‌رنگ #121417 بمانند
    edge_mask = np.exp(-((nx * 1.05) ** 2 + (ny * 1.05) ** 2) * 1.5)
    dust = np.clip(cloud, -2.0, 2.0) * 2.4 * edge_mask

    # ۳. دانه بسیار ریز سطح مات تخته (Micro-slate grain + ضدباندینگ)
    grain = rng.normal(0.0, 1.15, size=(height, width)).astype(np.float32) * (0.45 + 0.55 * edge_mask)

    base_r = 18.0 + spotlight * 9.0 + dust + grain
    base_g = 20.0 + spotlight * 10.5 + dust + grain
    base_b = 23.0 + spotlight * 11.5 + dust * 1.05 + grain

    rgb = np.empty((height, width, 3), dtype=np.uint8)
    rgb[:, :, 0] = np.clip(base_r, 12, 55).astype(np.uint8)
    rgb[:, :, 1] = np.clip(base_g, 14, 58).astype(np.uint8)
    rgb[:, :, 2] = np.clip(base_b, 16, 62).astype(np.uint8)
    return rgb


def create_glow_orb_rgba(
    color_hex: str,
    size: int = 192,
    core_intensity: float = 0.90,
    halo_power: float = 4.2,
    max_alpha: float = 0.72,
) -> np.ndarray:
    """نقطه ماژیک گچی با هاله پودری نرم (جایگزین مات و طبیعی برای گوی نئونی)."""
    r_c, g_c, b_c = hex_to_rgb(color_hex)
    y, x = np.mgrid[0:size, 0:size].astype(np.float32)
    nx = (x / (size - 1)) * 2.0 - 1.0
    ny = (y / (size - 1)) * 2.0 - 1.0
    dist = np.sqrt(nx * nx + ny * ny)

    rng = np.random.default_rng(int(r_c * 31 + g_c * 17 + b_c))
    powder = 0.85 + 0.30 * rng.random((size, size)).astype(np.float32)
    powder = _gaussian_blur_2d(powder, sigma=1.4)

    edge_fade = np.clip(1.0 - dist, 0.0, 1.0)
    halo = np.exp(-(dist ** 2) * halo_power) * (edge_fade ** 1.5) * powder
    core = np.exp(-(dist ** 2) * 28.0) * core_intensity

    alpha = np.clip((halo * 0.52 + core * 0.95) * max_alpha, 0.0, 1.0)
    white_mix = np.clip(core * 0.35, 0.0, 0.45)

    rgba = np.zeros((size, size, 4), dtype=np.uint8)
    rgba[:, :, 0] = np.clip(r_c * (1.0 - white_mix) + 245.0 * white_mix, 0, 255).astype(np.uint8)
    rgba[:, :, 1] = np.clip(g_c * (1.0 - white_mix) + 243.0 * white_mix, 0, 255).astype(np.uint8)
    rgba[:, :, 2] = np.clip(b_c * (1.0 - white_mix) + 238.0 * white_mix, 0, 255).astype(np.uint8)
    rgba[:, :, 3] = np.clip(alpha * 255.0, 0, 255).astype(np.uint8)
    return rgba


def create_soft_aura_rgba(
    color_hex: str,
    width: int = 384,
    height: int = 192,
    max_alpha: float = 0.16,
) -> np.ndarray:
    """پخش پودری بسیار ملایم گچ پشت فرمول‌های کلیدی روی تخته سیاه."""
    r_c, g_c, b_c = hex_to_rgb(color_hex)
    y, x = np.mgrid[0:height, 0:width].astype(np.float32)
    nx = (x / (width - 1)) * 2.0 - 1.0
    ny = (y / (height - 1)) * 2.0 - 1.0
    r2 = nx * nx + ny * ny

    rng = np.random.default_rng(404)
    grain = 0.78 + 0.44 * rng.random((height, width)).astype(np.float32)
    falloff = np.exp(-r2 * 2.8) * np.clip(1.0 - np.sqrt(r2), 0.0, 1.0) * grain
    alpha = _gaussian_blur_2d(falloff, sigma=2.2)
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
    max_alpha: float = 0.82,
) -> np.ndarray:
    """کشیدگی دست‌کشیده و بافت‌دار ماژیک/گچ افقی برای زیرعنوان تیتراژ (به‌جای فلیر سای‌فای)."""
    r_c, g_c, b_c = hex_to_rgb(color_hex)
    y, x = np.mgrid[0:height, 0:width].astype(np.float32)
    nx = (x / (width - 1)) * 2.0 - 1.0
    ny = (y / (height - 1)) * 2.0 - 1.0

    # انحنای بسیار ظریف دست‌کشیده روی خط ماژیک
    wobble = 0.06 * np.sin(nx * 5.0) + 0.03 * np.cos(nx * 11.0)
    dy = ny - wobble

    # بافت الیاف ماژیک گچی در امتداد خط
    rng = np.random.default_rng(909)
    fibers = rng.uniform(0.65, 1.0, size=(height, 1)).astype(np.float32)
    speckle = rng.uniform(0.75, 1.0, size=(height, width)).astype(np.float32)

    taper = np.clip(1.0 - (nx ** 2), 0.0, 1.0) ** 0.75
    stroke = np.exp(-((dy / 0.18) ** 2)) * taper * fibers * speckle
    stroke = _gaussian_blur_2d(stroke, sigma=1.1)
    if stroke.max() > 0:
        stroke = (stroke / stroke.max()) * max_alpha

    rgba = np.zeros((height, width, 4), dtype=np.uint8)
    rgba[:, :, 0] = r_c
    rgba[:, :, 1] = g_c
    rgba[:, :, 2] = b_c
    rgba[:, :, 3] = np.clip(stroke * 255.0, 0, 255).astype(np.uint8)
    return rgba


def create_radiation_ring_rgba(color_hex: str, size: int = 160) -> np.ndarray:
    """حلقه گچی نرم برای نمایش واپاشی هسته‌های اتمی روی تخته سیاه."""
    r_c, g_c, b_c = hex_to_rgb(color_hex)
    y, x = np.mgrid[0:size, 0:size].astype(np.float32)
    nx = (x / (size - 1)) * 2.0 - 1.0
    ny = (y / (size - 1)) * 2.0 - 1.0
    r = np.sqrt(nx * nx + ny * ny)

    rng = np.random.default_rng(77)
    dust = 0.75 + 0.45 * rng.random((size, size)).astype(np.float32)
    ring = np.exp(-((r - 0.72) ** 2) / (2.0 * 0.048 ** 2)) * dust
    ring = _gaussian_blur_2d(ring, sigma=1.1)
    if ring.max() > 0:
        ring = ring / ring.max()

    rgba = np.zeros((size, size, 4), dtype=np.uint8)
    rgba[:, :, 0] = r_c
    rgba[:, :, 1] = g_c
    rgba[:, :, 2] = b_c
    rgba[:, :, 3] = np.clip(ring * 185.0, 0, 255).astype(np.uint8)
    return rgba


def create_complex_phase_wheel_rgba(size: int = 420) -> np.ndarray:
    """چرخ فاز مختلط با رنگ‌های گچی مات و پاستلی برای نمایش چرخش 2^i روی تخته سیاه."""
    y, x = np.mgrid[0:size, 0:size].astype(np.float32)
    nx = (x / (size - 1)) * 2.0 - 1.0
    ny = -((y / (size - 1)) * 2.0 - 1.0)
    r = np.sqrt(nx * nx + ny * ny)
    theta = np.arctan2(ny, nx)
    hue = (theta / (2.0 * math.pi)) % 1.0

    # اشباع ملایم گچی (Pastel Chalk)
    h6 = hue * 6.0
    sector = np.floor(h6).astype(np.int32) % 6
    f = h6 - np.floor(h6)
    s = 0.56
    v = 0.94
    p = v * (1.0 - s)
    q = v * (1.0 - s * f)
    t = v * (1.0 - s * (1.0 - f))

    r_ch = np.select([sector == 0, sector == 1, sector == 2, sector == 3, sector == 4, sector == 5], [v, q, p, p, t, v])
    g_ch = np.select([sector == 0, sector == 1, sector == 2, sector == 3, sector == 4, sector == 5], [t, v, v, q, p, p])
    b_ch = np.select([sector == 0, sector == 1, sector == 2, sector == 3, sector == 4, sector == 5], [p, p, t, v, v, q])

    rng = np.random.default_rng(314)
    chalk_grain = 0.80 + 0.35 * rng.random((size, size)).astype(np.float32)
    ring = np.exp(-((r - 0.74) ** 2) / (2.0 * 0.036 ** 2)) * chalk_grain
    halo = np.exp(-((r - 0.74) ** 2) / (2.0 * 0.10 ** 2)) * 0.16
    alpha = np.clip(ring + halo, 0.0, 1.0) * np.clip(1.0 - np.maximum(r - 0.92, 0.0) / 0.08, 0.0, 1.0)
    alpha = _gaussian_blur_2d(alpha, sigma=1.1)

    rgba = np.zeros((size, size, 4), dtype=np.uint8)
    rgba[:, :, 0] = np.clip(r_ch * 255.0, 0, 255).astype(np.uint8)
    rgba[:, :, 1] = np.clip(g_ch * 255.0, 0, 255).astype(np.uint8)
    rgba[:, :, 2] = np.clip(b_ch * 255.0, 0, 255).astype(np.uint8)
    rgba[:, :, 3] = np.clip(alpha * 205.0, 0, 255).astype(np.uint8)
    return rgba
