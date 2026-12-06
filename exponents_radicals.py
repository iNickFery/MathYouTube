import math
import os
import numpy as np
from manim import *

from vfx_engine import create_complex_phase_wheel_rgba
from sfx_engine import (
    get_chalk_write,
    get_chord_swell,
    get_discovery_chime,
    get_geiger_burst,
    get_piano_note,
    get_soft_thud,
    get_soft_tick,
    get_velvet_whoosh,
)

# ==============================================================================
# پالت ماژیک سفید و رنگی زنده روی پس‌زمینه کاملاً مشکی (#000000)
# (Pure Black #000000 + Authentic White & Colored Liquid-Chalk Marker Aesthetic)
# ==============================================================================
BG_COLOR = "#000000"    # مشکی کاملاً خالص (RGB 0, 0, 0)
C_SURFACE = "#0D0D0F"   # بسیار تیره (فقط برای کلیدهای سیاه پیانو)
C_HAIR = "#3A3A40"      # خطوط راهنمای ظریف
C_TEXT = "#FFFFFF"      # ماژیک سفید خالص (رنگ اصلی نوشتن)
C_MUTED = "#C7C7CC"     # ماژیک خاکستری روشن (توضیحات و محورهای فرعی)
C_DIM = "#6E6E73"       # ماژیک خاکستری کمرنگ (خط محور پایه و اتم‌های واپاشیده)

C_YELLOW = "#FFE14D"    # ماژیک زرد زنده
C_AMBER = "#FFA047"     # ماژیک نارنجی گرم
C_RED = "#FF5E6C"       # ماژیک قرمز مرجانی زنده
C_GREEN = "#4FF084"     # ماژیک سبز زنده
C_PURPLE = "#C98DFF"    # ماژیک بنفش زنده
C_BLUE = "#5CC8FF"      # ماژیک آبی آسمانی (استفاده محدود برای کنتراست)

PERSIAN_FONT = "Vazirmatn"
FIRAMATH_DIR = "/usr/local/share/fonts/firamath/"
FIRAMATH_FILE = "FiraMath-Regular.otf"
NGACO_SEARCH_DIRS = [
    "/usr/local/share/fonts/ngaco/",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts"),
]


def _find_ngaco_font() -> tuple[str, str] | tuple[None, None]:
    """جستجوی خودکار فایل فونت Ngaco (.ttf یا .otf) در مسیر سیستم یا پوشه fonts/ مخزن."""
    for d in NGACO_SEARCH_DIRS:
        if not os.path.isdir(d):
            continue
        candidates = sorted(
            f for f in os.listdir(d)
            if f.lower().endswith((".ttf", ".otf")) and not f.startswith(".")
        )
        if not candidates:
            continue
        # اولویت با فایلی که نامش شامل ngaco باشد
        preferred = [f for f in candidates if "ngaco" in f.lower()]
        chosen = preferred[0] if preferred else candidates[0]
        dir_with_slash = d if d.endswith("/") else d + "/"
        return dir_with_slash, chosen
    return None, None


def _inspect_ngaco_capabilities(font_path: str) -> tuple[bool, bool, bool, float]:
    """
    بررسی دقیق جدول حروف (cmap) و مقیاس ارتفاع فونت Ngaco برای جلوگیری از مربع‌های خالی
    و جلوگیری از روی هم افتادن صورت و مخرج در کسرها.
    خروجی: (has_digits, has_upper, has_lower, recommended_scale)
    """
    has_digits, has_upper, has_lower, scale = True, True, True, 0.84
    try:
        from fontTools.ttLib import TTFont

        tt = TTFont(font_path, lazy=True)
        cmap = tt.getBestCmap() or {}
        has_digits = all(ord(c) in cmap for c in "0123456789")
        has_upper = all(ord(c) in cmap for c in "AVTNHz")
        has_lower = all(ord(c) in cmap for c in "abmnxykpqstiz")

        # تنظیم خودکار مقیاس بر اساس نسبت ارتفاع واقعی حروف به UPM فونت
        upm = float(tt["head"].unitsPerEm) if "head" in tt else 1000.0
        os2 = tt["OS/2"] if "OS/2" in tt else None
        cap_h = float(getattr(os2, "sCapHeight", 0) or 0)
        if cap_h > 0 and upm > 0:
            ratio = cap_h / upm
            # ارتفاع استاندارد Fira Math حدود 0.69 است؛ مقیاس را برای خوانایی در کسرها متعادل می‌کنیم
            scale = max(0.74, min(0.94, round(0.60 / ratio, 2)))
        tt.close()
    except Exception:
        pass
    return has_digits, has_upper, has_lower, scale


def build_modern_tex_template() -> TexTemplate:
    """
    قالب XeLaTeX با ترکیب:
    - Ngaco (از ffonts.net): برای اعداد انگلیسی و حروف لاتین (متغیرها و واحدها)
    - Fira Math: برای علائم ریاضی (رادیکال، خط کسری، فلش، پرانتز)
    """
    has_fira = os.path.isfile(os.path.join(FIRAMATH_DIR, FIRAMATH_FILE))
    ngaco_dir, ngaco_file = _find_ngaco_font()

    if has_fira and ngaco_dir and ngaco_file:
        full_path = os.path.join(ngaco_dir, ngaco_file)
        has_digits, has_upper, has_lower, ngaco_scale = _inspect_ngaco_capabilities(full_path)

        up_ranges = []
        if has_digits:
            up_ranges.append("num")
        if has_lower:
            up_ranges.append("latin")
        if has_upper:
            up_ranges.append("Latin")

        it_ranges = []
        if has_lower:
            it_ranges.append("latin")
        if has_upper:
            it_ranges.append("Latin")

        lines = [
            "\\usepackage{amsmath}",
            "\\usepackage{fontspec}",
            "\\usepackage{unicode-math}",
            f"\\setmainfont{{{ngaco_file}}}[Path={ngaco_dir}, Scale={ngaco_scale}]",
            f"\\setsansfont{{{ngaco_file}}}[Path={ngaco_dir}, Scale={ngaco_scale}]",
            f"\\setmathfont{{{FIRAMATH_FILE}}}[Path={FIRAMATH_DIR}]",
        ]
        if up_ranges:
            joined_up = ",".join(up_ranges)
            lines.append(
                f"\\setmathfont{{{ngaco_file}}}[Path={ngaco_dir}, Scale={ngaco_scale}, range=up/{{{joined_up}}}]"
            )
        if it_ranges:
            joined_it = ",".join(it_ranges)
            lines.append(
                f"\\setmathfont{{{ngaco_file}}}[Path={ngaco_dir}, Scale={ngaco_scale}, range=it/{{{joined_it}}}]"
            )

        return TexTemplate(
            tex_compiler="xelatex",
            output_format=".xdv",
            preamble="\n".join(lines) + "\n",
        )

    if has_fira:
        preamble = (
            "\\usepackage{amsmath}\n"
            "\\usepackage{fontspec}\n"
            "\\usepackage{unicode-math}\n"
            "\\setmainfont{IBM Plex Sans}\n"
            "\\setsansfont{IBM Plex Sans}\n"
            f"\\setmathfont{{{FIRAMATH_FILE}}}[Path={FIRAMATH_DIR}]\n"
        )
        return TexTemplate(
            tex_compiler="xelatex",
            output_format=".xdv",
            preamble=preamble,
        )

    return TexTemplate()


MODERN_TEX_TEMPLATE = build_modern_tex_template()
config.tex_template = MODERN_TEX_TEMPLATE


def fa_text(
    content: str,
    size: int = 30,
    color=C_TEXT,
    weight: str = "NORMAL",
    max_width: float = 12.2,
) -> Text:
    """
    متن فارسی با فونت وزیرمتن (Vazirmatn) + مرتب‌سازی خودکار حروف از راست به چپ
    تا انیمیشن Write دقیقاً از راست به چپ روی صفحه مشکی بنویسد.
    """
    txt = Text(content, font=PERSIAN_FONT, font_size=size, color=color, weight=weight)
    if txt.width > max_width:
        txt.scale_to_fit_width(max_width)
    if len(txt.submobjects) > 1:
        txt.submobjects.sort(key=lambda m: -m.get_center()[0])
    return txt


def marker_line(
    start,
    end,
    color=C_TEXT,
    stroke_width: float = 3.6,
    wobble: float = 0.022,
    seed: int = 7,
    stroke_opacity: float = 1.0,
) -> VMobject:
    """خط دست‌کشیده با ماژیک (انحنای بسیار ظریف و طبیعی دست، بدون حس خط‌کش دیجیتال)."""
    p0 = np.array(start, dtype=np.float64)
    p1 = np.array(end, dtype=np.float64)
    vec = p1 - p0
    length = float(np.linalg.norm(vec))
    if length < 1e-4:
        return Line(p0, p1, stroke_color=color, stroke_width=stroke_width, stroke_opacity=stroke_opacity)
    normal = np.array([-vec[1], vec[0], 0.0]) / length
    rng = np.random.default_rng(seed)
    n_pts = 9
    pts = []
    for k in range(n_pts):
        u = k / (n_pts - 1)
        # در ابتدا و انتها دقیقاً روی نقاط شروع و پایان می‌نشیند و در میانه لرزش لطیف دست دارد
        amp = wobble * math.sin(math.pi * u) * (0.65 * math.sin(2.0 * math.pi * u + seed) + 0.35 * float(rng.uniform(-1.0, 1.0)))
        pts.append(p0 + u * vec + amp * normal)
    mob = VMobject(stroke_color=color, stroke_width=stroke_width, stroke_opacity=stroke_opacity)
    mob.set_points_smoothly(pts)
    return mob


def make_chapter_whisper(title_fa: str, accent_color=C_YELLOW) -> VGroup:
    """عنوان مینیمال فصل در گوشه بالا-راست با خط کوچک ماژیکی"""
    txt = fa_text(title_fa, size=21, color=C_MUTED, max_width=8.5)
    dot = Dot(radius=0.065, color=accent_color)
    grp = VGroup(txt, dot).arrange(RIGHT, buff=0.18)
    grp.to_corner(UR, buff=0.45)
    return grp


def make_example_tag(label_fa: str, accent_color=C_YELLOW) -> VGroup:
    """برچسب ماژیکی دست‌کشیده برای مثال‌ها (مثال اول / مثال دوم)"""
    txt = fa_text(label_fa, size=21, color=accent_color, max_width=4.0)
    bar = marker_line(LEFT * 0.24, RIGHT * 0.24, color=accent_color, stroke_width=3.2, wobble=0.014, seed=19)
    return VGroup(txt, bar).arrange(RIGHT, buff=0.18)


def make_corner_brackets(width: float, height: float, color=C_HAIR, arm: float = 0.38, sw: float = 2.4) -> VGroup:
    """چهار گوشه‌گیر دست‌کشیده با ماژیک"""
    hw, hh = width / 2.0, height / 2.0
    corners = VGroup()
    for idx, (sx, sy) in enumerate([(-1, -1), (-1, 1), (1, -1), (1, 1)]):
        c = np.array([sx * hw, sy * hh, 0.0])
        p1 = c + np.array([-sx * arm, 0.0, 0.0])
        p2 = c + np.array([0.0, -sy * arm, 0.0])
        corners.add(marker_line(p1, c, color=color, stroke_width=sw, wobble=0.012, seed=30 + idx))
        corners.add(marker_line(c, p2, color=color, stroke_width=sw, wobble=0.012, seed=40 + idx))
    return corners


def make_glow_orb(color_hex: str, diameter: float = 0.34, max_alpha: float = 1.0) -> VGroup:
    """نقطه ماژیک رنگی پررنگ و تمیز (بدون مه نئونی)."""
    r = diameter * 0.34
    ring = Circle(radius=r * 1.45, stroke_color=color_hex, stroke_width=2.6, stroke_opacity=0.85 * max_alpha, fill_opacity=0)
    dot = Dot(radius=r * 0.85, color=color_hex, fill_opacity=max_alpha, stroke_width=0)
    core = Dot(radius=r * 0.35, color=C_TEXT, fill_opacity=max_alpha, stroke_width=0)
    return VGroup(ring, dot, core)


def make_soft_aura(color_hex: str, width: float = 6.0, height: float = 2.4, max_alpha: float = 0.85) -> VMobject:
    """
    حلقه دست‌کشیده با ماژیک دور فرمول‌های کلیدی (جایگزین واقعی برای مه نئونی):
    مثل زمانی که مدرس با ماژیک رنگی یک دور آزاد و کمی نامتقارن دور نکته مهم می‌کشد!
    """
    rx, ry = width * 0.44, height * 0.44
    angles = np.linspace(0.18, 2.0 * math.pi + 0.34, 28)
    pts = []
    for k, th in enumerate(angles):
        u = k / (len(angles) - 1)
        # کمی تغییر شعاع طبیعی مثل حرکت واقعی دست با ماژیک
        dr = 1.0 + 0.035 * math.sin(2.0 * th + 0.5) + 0.022 * math.cos(3.0 * th)
        spiral = 1.0 + 0.03 * (u - 0.5)
        pts.append(np.array([rx * dr * spiral * math.cos(th), ry * dr * spiral * math.sin(th), 0.0]))
    loop = VMobject(stroke_color=color_hex, stroke_width=3.6, stroke_opacity=min(0.92, max_alpha * 3.5))
    loop.set_points_smoothly(pts)
    loop.set_z_index(-2)
    return loop


def make_anamorphic_flare(color_hex: str, width: float = 8.4, height: float = 0.45) -> VGroup:
    """دو خط ماژیک دست‌کشیده و پررنگ زیر تیتراژ (۱۰۰٪ برداری، تیز در 8K و روی مشکی خالص)."""
    hw = width * 0.5
    s1 = marker_line(LEFT * hw, RIGHT * hw, color=color_hex, stroke_width=5.4, wobble=0.045, seed=101)
    s2 = marker_line(LEFT * (hw * 0.72) + DOWN * 0.14, RIGHT * (hw * 0.76) + DOWN * 0.12, color=color_hex, stroke_width=3.0, wobble=0.035, seed=202, stroke_opacity=0.82)
    return VGroup(s1, s2)


class StudioScene(MovingCameraScene):
    """کلاس پایه دو‌بعدی روی پس‌زمینه کاملاً مشکی (#000000) با استایل ماژیک و موتور صوتی"""

    def setup(self):
        config.tex_template = MODERN_TEX_TEMPLATE
        super().setup()
        self.camera.background_color = BG_COLOR
        self.camera.frame.save_state()

    def sfx(self, wav_path: str, offset: float = 0.0):
        if os.environ.get("ENABLE_SFX", "1") != "0":
            self.add_sound(wav_path, time_offset=offset)

    def clear_foreground(self, keep=None, run_time=0.8):
        keep_set = set(keep) if keep else set()
        targets = [m for m in list(self.mobjects) if m not in keep_set]
        if targets:
            self.play(*[FadeOut(m, shift=DOWN * 0.14) for m in targets], run_time=run_time)

    def show_two_examples(
        self,
        law_tex: str,
        law_color: str,
        ex1_parts: list[str],
        ex1_colors: dict[int, str],
        ex2_parts: list[str],
        ex2_colors: dict[int, str],
        keep=None,
        ex1_note: str = "",
        ex2_note: str = "",
    ):
        """
        چیدمان کاملاً پویا و ضدتداخل برای نمایش ۲ مثال (حتی با کسرهای بلند و تودرتو):
        تمام فواصل عمودی و افقی بر اساس ابعاد واقعی (Bounding Box) هر عبارت محاسبه می‌شوند
        تا هیچ کسر، خط جداکننده، برچسب یا توضیحی هرگز روی هم نیفتند.
        """
        # ۱. قانون در بالا با محدودیت عرض و ارتفاع
        law_mob = MathTex(law_tex, color=law_color).scale(1.10)
        if law_mob.width > 10.6:
            law_mob.scale_to_fit_width(10.6)
        if law_mob.height > 1.12:
            law_mob.scale_to_fit_height(1.12)
        law_mob.to_edge(UP, buff=0.92)
        hair = marker_line(LEFT * 4.8, RIGHT * 4.8, color=C_HAIR, stroke_width=2.6, wobble=0.02, seed=55).next_to(law_mob, DOWN, buff=0.22)

        # ۲. ساخت و هم‌اندازه‌سازی مثال اول و مثال دوم با محافظ ارتفاع کسر
        tag1 = make_example_tag("مثال اول", C_YELLOW)
        eq1 = MathTex(*ex1_parts, color=C_TEXT).scale(1.04)
        for idx, col in ex1_colors.items():
            eq1[idx].set_color(col)
        if eq1.width > 8.2:
            eq1.scale_to_fit_width(8.2)
        if eq1.height > 1.24:
            eq1.scale_to_fit_height(1.24)
        eq1.move_to(LEFT * 1.0)
        tag1.move_to(RIGHT * 4.95)
        tag1.set_y(eq1.get_y())

        note1 = None
        if ex1_note:
            note1 = fa_text(ex1_note, size=19, color=C_MUTED, max_width=10.8)
            note1.next_to(eq1, DOWN, buff=0.24)
            note1.set_x(0.0)
            block1 = VGroup(eq1, tag1, note1)
        else:
            block1 = VGroup(eq1, tag1)

        sep = marker_line(LEFT * 4.6, RIGHT * 4.6, color=C_HAIR, stroke_width=2.0, wobble=0.018, seed=66, stroke_opacity=0.75)
        sep.next_to(block1, DOWN, buff=0.28)
        sep.set_x(0.0)

        tag2 = make_example_tag("مثال دوم", C_GREEN)
        eq2 = MathTex(*ex2_parts, color=C_TEXT).scale(1.04)
        for idx, col in ex2_colors.items():
            eq2[idx].set_color(col)
        if eq2.width > 8.2:
            eq2.scale_to_fit_width(8.2)
        if eq2.height > 1.24:
            eq2.scale_to_fit_height(1.24)
        eq2.next_to(sep, DOWN, buff=0.30)
        eq2.set_x(-1.0)
        tag2.move_to(RIGHT * 4.95)
        tag2.set_y(eq2.get_y())

        note2 = None
        if ex2_note:
            note2 = fa_text(ex2_note, size=19, color=C_MUTED, max_width=10.8)
            note2.next_to(eq2, DOWN, buff=0.24)
            note2.set_x(0.0)
            block2 = VGroup(eq2, tag2, note2)
        else:
            block2 = VGroup(eq2, tag2)

        # ۳. جای‌گذاری خودکار کل بلوک مثال‌ها دقیقاً در فضای امن زیر خط قانون (تضمین صفر تداخل!)
        content_stack = VGroup(block1, sep, block2)
        top_limit = hair.get_bottom()[1] - 0.24
        bottom_limit = -3.62
        avail_h = max(top_limit - bottom_limit, 2.5)
        if content_stack.height > avail_h:
            content_stack.scale(avail_h / content_stack.height)
        content_stack.set_y((top_limit + bottom_limit) / 2.0)

        # ۴. اجرای انیمیشن‌ها با همان ریتم تمیز
        self.sfx(get_soft_tick(560))
        self.play(Write(law_mob), Create(hair), run_time=1.1)
        self.wait(1.0)

        self.sfx(get_chalk_write(0.75, seed=11))
        self.play(Write(tag1), Write(eq1[0]), run_time=1.05)
        self.wait(1.1)
        for i in range(1, len(ex1_parts)):
            if i == len(ex1_parts) - 1:
                self.sfx(get_discovery_chime("warm"), offset=0.1)
            else:
                self.sfx(get_soft_tick(580 + 35 * i))
            self.play(Write(eq1[i]), run_time=1.05)
            self.wait(1.15)

        if note1 is not None:
            self.play(Write(note1), run_time=0.9)
        self.wait(2.0)

        self.sfx(get_chalk_write(0.75, seed=23))
        self.play(Create(sep), Write(tag2), Write(eq2[0]), run_time=1.1)
        self.wait(1.1)
        for i in range(1, len(ex2_parts)):
            if i == len(ex2_parts) - 1:
                self.sfx(get_discovery_chime("bright"), offset=0.1)
            else:
                self.sfx(get_soft_tick(560 + 35 * i))
            self.play(Write(eq2[i]), run_time=1.05)
            self.wait(1.15)

        if note2 is not None:
            self.play(Write(note2), run_time=0.9)
        self.wait(2.8)

        self.clear_foreground(keep=keep, run_time=0.8)


class Studio3DScene(ThreeDScene):
    """کلاس پایه سه‌بعدی واقعی با دوربین چرخان، پس‌زمینه مشکی خالص و موتور صوتی"""

    def setup(self):
        config.tex_template = MODERN_TEX_TEMPLATE
        super().setup()
        self.camera.background_color = BG_COLOR
        self.set_camera_orientation(phi=0 * DEGREES, theta=-90 * DEGREES)

    def sfx(self, wav_path: str, offset: float = 0.0):
        if os.environ.get("ENABLE_SFX", "1") != "0":
            self.add_sound(wav_path, time_offset=offset)

    def clear_all_3d(self, fixed_list=None, run_time=0.85):
        if self.mobjects:
            self.play(*[FadeOut(m) for m in list(self.mobjects)], run_time=run_time)
        if fixed_list:
            for fm in fixed_list:
                self.remove_fixed_in_frame_mobjects(fm)


# ==============================================================================
# فصل ۱: سکوت، ریتم و فروپاشی تعریف قدیمی
# ==============================================================================
class Scene01TheParadox(StudioScene):
    def construct(self):
        eq_simple = MathTex(r"2^3", r"=", r"2 \times 2 \times 2", r"=", r"8").scale(1.6)
        eq_simple[0].set_color(C_YELLOW)
        eq_simple[1].set_color(C_DIM)
        eq_simple[2].set_color(C_TEXT)
        eq_simple[3].set_color(C_DIM)
        eq_simple[4].set_color(C_AMBER)

        self.sfx(get_chalk_write(0.85, seed=7))
        self.play(Write(eq_simple[0]), run_time=1.3)
        self.wait(1.6)
        self.play(Write(eq_simple[1:]), run_time=1.8)
        self.wait(3.0)

        self.play(eq_simple.animate.scale(0.68).to_edge(UP, buff=0.75), run_time=1.1)

        spine = Line(LEFT * 4.8, RIGHT * 4.8, stroke_color=C_HAIR, stroke_width=1.5).shift(DOWN * 0.25)
        self.play(Create(spine), run_time=0.9)

        xs = [-4.2, -1.4, 1.4, 4.2]
        vals = ["1", "2", "4", "8"]
        cols = [C_MUTED, C_TEXT, C_YELLOW, C_AMBER]

        dots = Group()
        lbls = VGroup()
        arcs = VGroup()
        mul_lbls = VGroup()

        for i, (x, v, col) in enumerate(zip(xs, vals, cols)):
            pos = np.array([x, -0.25, 0.0])
            orb = make_glow_orb(col, diameter=0.50 if i > 0 else 0.34, max_alpha=0.72).move_to(pos)
            d = Dot(pos, radius=0.075, color=col)
            lbl = MathTex(v, color=col).scale(1.1).move_to(pos + DOWN * 0.55)
            dots.add(Group(orb, d))
            lbls.add(lbl)
            if i > 0:
                a = CurvedArrow(
                    np.array([xs[i - 1], -0.10, 0.0]),
                    np.array([x, -0.10, 0.0]),
                    angle=-0.55,
                    color=col,
                    stroke_width=2.0,
                    tip_length=0.16,
                )
                ml = MathTex(r"\times 2", color=col).scale(0.82).next_to(a, UP, buff=0.12)
                arcs.add(a)
                mul_lbls.add(ml)

        self.play(FadeIn(dots[0]), Write(lbls[0]), run_time=0.9)
        for i, p_hz in enumerate([480, 580, 700]):
            self.sfx(get_soft_tick(p_hz), offset=0.12)
            self.play(Create(arcs[i]), Write(mul_lbls[i]), FadeIn(dots[i + 1]), Write(lbls[i + 1]), run_time=1.15)
        self.wait(2.8)

        old_def = fa_text("تکرار ضرب یک عدد در خودش", size=28, color=C_MUTED).to_edge(DOWN, buff=0.85)
        self.play(Write(old_def), run_time=1.2)
        self.wait(3.2)

        self.play(
            FadeOut(Group(eq_simple, spine, dots, lbls, arcs, mul_lbls), shift=UP * 0.2),
            old_def.animate.to_edge(UP, buff=0.85).set_color(C_TEXT),
            run_time=1.2,
        )

        mysteries_spec = [
            (r"2^0", "صفر بار؟", C_GREEN, -4.5),
            (r"2^{-3}", "منفی سه بار؟", C_RED, -1.5),
            (r"2^{\frac{1}{2}}", "نصف بار؟", C_YELLOW, 1.5),
            (r"2^{\sqrt{2}}", "عددی گنگ؟", C_PURPLE, 4.5),
        ]
        m_items = VGroup()
        for tex_s, fa_s, col, x in mysteries_spec:
            f_mob = MathTex(tex_s, color=col).scale(1.42)
            if f_mob.height > 1.25:
                f_mob.scale_to_fit_height(1.25)
            f_mob.move_to([x, 0.36, 0])
            hair = marker_line([x - 0.62, -0.62, 0], [x + 0.62, -0.62, 0], color=col, stroke_width=3.0, wobble=0.018, seed=10 + int(x + 10), stroke_opacity=0.90)
            w_mob = fa_text(fa_s, size=22, color=C_MUTED).move_to([x, -1.06, 0])
            m_items.add(VGroup(f_mob, hair, w_mob))

        for i, item in enumerate(m_items):
            self.sfx(get_soft_tick([540, 490, 580, 660][i]), offset=0.05)
            dim_anims = [m_items[j].animate.set_opacity(0.28) for j in range(i)]
            self.play(*dim_anims, FadeIn(item, shift=UP * 0.2), run_time=1.15)
            self.wait(2.2)

        self.play(*[m.animate.set_opacity(1.0) for m in m_items], run_time=0.9)
        self.wait(1.8)

        slash = marker_line(
            old_def.get_left() + LEFT * 0.35 + DOWN * 0.06,
            old_def.get_right() + RIGHT * 0.35 + UP * 0.06,
            color=C_RED,
            stroke_width=5.2,
            wobble=0.04,
            seed=77,
        )
        self.sfx(get_soft_thud())
        self.play(Create(slash), run_time=0.9)
        self.wait(2.2)

        self.sfx(get_chord_swell("mystery_am", 2.4))
        purple_aura = make_soft_aura(C_PURPLE, width=6.4, height=3.0, max_alpha=0.26).move_to(ORIGIN + UP * 0.2)
        target_mystery = m_items[3][0]
        self.play(
            FadeOut(old_def),
            FadeOut(slash),
            FadeOut(m_items[0]),
            FadeOut(m_items[1]),
            FadeOut(m_items[2]),
            FadeOut(m_items[3][1]),
            FadeOut(m_items[3][2]),
            target_mystery.animate.move_to(ORIGIN + UP * 0.2).scale(1.42),
            Create(purple_aura),
            run_time=1.4,
        )
        self.wait(3.0)

        self.play(FadeOut(target_mystery, scale=0.88), FadeOut(purple_aura), run_time=0.9)

        ep_title = fa_text("معنای واقعی توان و رادیکال", size=54, color=C_TEXT, weight="BOLD").shift(UP * 0.8)
        ep_sub = fa_text("از کش آمدنِ فضا و موسیقی تا تمام قوانین رادیکال", size=27, color=C_MUTED).next_to(ep_title, DOWN, buff=0.42)
        flare = make_anamorphic_flare(C_YELLOW, width=8.8, height=0.58).next_to(ep_sub, DOWN, buff=0.25)
        tagline = fa_text("شهود کامل به‌همراه مثال‌های کاربردی", size=24, color=C_YELLOW).next_to(flare, DOWN, buff=0.25)

        self.sfx(get_chord_swell("warm_d", 3.0))
        self.play(Write(ep_title), run_time=1.5)
        self.play(Write(ep_sub), Create(flare), run_time=1.3)
        self.play(Write(tagline), run_time=1.1)
        self.wait(4.2)

        self.clear_foreground(run_time=0.9)


# ==============================================================================
# فصل ۲: کش آمدن فضا، قانون ضرب (۲ مثال) و قانون تقسیم توان‌ها (۲ مثال)
# ==============================================================================
class Scene02ProductQuotientLaws(StudioScene):
    def construct(self):
        whisper = make_chapter_whisper("ضرب و تقسیم توان‌های هم‌پایه", C_YELLOW)
        self.play(FadeIn(whisper, shift=DOWN * 0.12), run_time=0.8)

        # --- بخش ۱: خط‌کش کش‌سان واقعی ---
        ref_line = NumberLine(
            x_range=[0, 9, 1],
            length=11.4,
            color=C_DIM,
            include_numbers=True,
            font_size=25,
            include_tip=True,
            decimal_number_config={"color": C_MUTED, "num_decimal_places": 0},
        ).shift(DOWN * 0.85)
        self.play(Create(ref_line), run_time=1.4)
        self.wait(1.4)

        scale_t = ValueTracker(1.0)
        tip_orb = make_glow_orb(C_YELLOW, diameter=0.46, max_alpha=0.80)
        tip_orb.add_updater(lambda m: m.move_to(ref_line.n2p(scale_t.get_value()) + UP * 0.55))

        def get_elastic_space():
            s = scale_t.get_value()
            p0 = ref_line.n2p(0) + UP * 0.55
            p1 = ref_line.n2p(s) + UP * 0.55
            bar = Line(p0, p1, stroke_color=C_YELLOW, stroke_width=6.2)
            ticks = VGroup()
            for k in range(0, 9):
                pk = ref_line.n2p(s * (k / 8.0)) + UP * 0.55
                h = 0.22 if k % 4 == 0 else (0.14 if k % 2 == 0 else 0.08)
                col = C_TEXT if k % 4 == 0 else C_YELLOW
                ticks.add(Line(pk + DOWN * h, pk + UP * h, stroke_color=col, stroke_width=2.4, stroke_opacity=0.92))
            drop = DashedLine(p1, ref_line.n2p(s), color=C_MUTED, stroke_width=1.8)
            return VGroup(bar, ticks, drop)

        elastic_space = always_redraw(get_elastic_space)

        step_tex = MathTex(r"2^0", r"=", r"1.00", color=C_TEXT).scale(1.35).shift(UP * 1.45)
        step_tex[0].set_color(C_GREEN)
        step_tex[1].set_color(C_DIM)
        live_num = DecimalNumber(1.00, num_decimal_places=2, color=C_YELLOW, font_size=48).move_to(step_tex[2])
        live_num.add_updater(lambda d: d.set_value(scale_t.get_value()))
        exp_sym, eq_sym = step_tex[0], step_tex[1]

        self.play(FadeIn(elastic_space), FadeIn(tip_orb), Write(exp_sym), Write(eq_sym), FadeIn(live_num), run_time=1.2)
        self.wait(2.2)

        for target_v, tex_s, col, rt, pause in [
            (2.0, r"2^1", C_TEXT, 2.0, 2.0),
            (4.0, r"2^2", C_YELLOW, 2.0, 2.0),
            (8.0, r"2^3", C_AMBER, 2.2, 2.6),
        ]:
            self.sfx(get_velvet_whoosh(1.3, bright=False))
            new_e = MathTex(tex_s, color=col).scale(1.35).move_to(exp_sym)
            self.play(scale_t.animate.set_value(target_v), Transform(exp_sym, new_e), run_time=rt, rate_func=smooth)
            self.wait(pause)

        live_num.clear_updaters()
        tip_orb.clear_updaters()
        self.clear_foreground(keep=[whisper], run_time=0.85)

        # --- بخش ۲: رقص نمادها a^m · a^n -> a^{m+n} ---
        a_left = MathTex("a", color=C_TEXT).scale(1.9).move_to(LEFT * 1.55)
        m_exp = MathTex("m", color=C_BLUE).scale(1.2).move_to(a_left.get_corner(UR) + RIGHT * 0.28 + UP * 0.18)
        dot_op = MathTex(r"\cdot", color=C_MUTED).scale(1.8).move_to(ORIGIN)
        a_right = MathTex("a", color=C_TEXT).scale(1.9).move_to(RIGHT * 1.15)
        n_exp = MathTex("n", color=C_GREEN).scale(1.2).move_to(a_right.get_corner(UR) + RIGHT * 0.28 + UP * 0.18)

        self.play(Write(a_left), Write(m_exp), Write(dot_op), Write(a_right), Write(n_exp), run_time=1.4)
        self.wait(1.8)

        a_center = MathTex("a", color=C_TEXT).scale(1.9).move_to(LEFT * 0.55)
        m_target = a_center.get_corner(UR) + RIGHT * 0.35 + UP * 0.20
        plus_sym = MathTex("+", color=C_YELLOW).scale(1.05).move_to(m_target + RIGHT * 0.52)
        n_target = plus_sym.get_center() + RIGHT * 0.50

        self.sfx(get_velvet_whoosh(1.1, bright=True))
        self.sfx(get_discovery_chime("warm"), offset=0.85)
        self.play(
            FadeOut(dot_op, scale=0.5),
            a_left.animate.move_to(a_center.get_center()),
            a_right.animate.move_to(a_center.get_center()).set_opacity(0.0),
            m_exp.animate.move_to(m_target),
            n_exp.animate.move_to(n_target),
            FadeIn(plus_sym, scale=0.6),
            run_time=1.6,
            rate_func=smooth,
        )
        self.remove(a_right)
        self.wait(2.2)
        self.clear_foreground(keep=[whisper], run_time=0.8)

        # --- ۲ مثال برای قانون ضرب توان‌های هم‌پایه ---
        self.show_two_examples(
            law_tex=r"a^m \cdot a^n = a^{m+n}",
            law_color=C_YELLOW,
            ex1_parts=[r"2^2 \cdot 2^3", r"= 2^{2+3}", r"= 2^5 = 32"],
            ex1_colors={0: C_TEXT, 1: C_BLUE, 2: C_YELLOW},
            ex2_parts=[r"x^4 \cdot x^{-1} \cdot x^3", r"= x^{4 - 1 + 3}", r"= x^6"],
            ex2_colors={0: C_TEXT, 1: C_GREEN, 2: C_YELLOW},
            keep=[whisper],
            ex1_note="دو گام کشش، سپس سه گام کشش = پنج گام",
            ex2_note="برای پایه‌های جبری و توان‌های علامت‌دار هم دقیقاً یکسان است",
        )

        # --- بخش ۳: قانون تقسیم توان‌های هم‌پایه + ۲ مثال ---
        q_intro = MathTex(r"\frac{a^m}{a^n}", r"=", r"a^{m - n}").scale(1.55).shift(UP * 0.35)
        q_intro[0].set_color(C_TEXT)
        q_intro[1].set_color(C_DIM)
        q_intro[2].set_color(C_GREEN)
        q_sub = fa_text("تقسیم یعنی بازگشت به عقب در دنیای توان‌ها", size=24, color=C_MUTED).next_to(q_intro, DOWN, buff=0.5)

        self.sfx(get_chord_swell("golden_g", 2.4))
        self.play(Write(q_intro), FadeIn(q_sub, shift=UP * 0.14), run_time=1.5)
        self.wait(2.8)
        self.clear_foreground(keep=[whisper], run_time=0.8)

        self.show_two_examples(
            law_tex=r"\frac{a^m}{a^n} = a^{m-n}",
            law_color=C_GREEN,
            ex1_parts=[r"\frac{5^7}{5^4}", r"= 5^{7-4}", r"= 5^3 = 125"],
            ex1_colors={0: C_TEXT, 1: C_GREEN, 2: C_YELLOW},
            ex2_parts=[r"\frac{3^2}{3^5}", r"= 3^{2-5}", r"= 3^{-3} = \frac{1}{27}"],
            ex2_colors={0: C_TEXT, 1: C_RED, 2: C_RED},
            keep=[whisper],
            ex1_note="چهار عامل از هفت عامل خط می‌خورد",
            ex2_note="وقتی توان مخرج بزرگ‌تر باشد، به دنیای توان‌های منفی می‌رسیم!",
        )

        # قانون مادر خالص در پایان فصل ۲
        mother_law = MathTex(r"a^{x + y}", r"=", r"a^x \cdot a^y", color=C_TEXT).scale(1.85).shift(UP * 0.25)
        mother_law[0].set_color(C_YELLOW)
        mother_law[1].set_color(C_DIM)
        underline = marker_line(LEFT * 3.8, RIGHT * 3.8, color=C_YELLOW, stroke_width=4.6, wobble=0.035, seed=88).next_to(mother_law, DOWN, buff=0.35)
        gold_aura = make_soft_aura(C_AMBER, width=8.2, height=2.6, max_alpha=0.22).move_to(mother_law)
        sub_whisper = fa_text("قانون مادر تمام توان‌ها و رادیکال‌ها", size=24, color=C_MUTED).next_to(underline, DOWN, buff=0.3)

        self.sfx(get_chord_swell("warm_d", 2.8))
        self.play(Write(mother_law), Create(gold_aura), run_time=1.5)
        self.play(Create(underline), Write(sub_whisper), run_time=1.1)
        self.wait(3.8)
        self.clear_foreground(run_time=0.9)


# ==============================================================================
# فصل ۳: توان صفر (۲ مثال) + شیرجه میکروسکوپی فراکتالی توان منفی (۲ مثال)
# ==============================================================================
class Scene03ZeroNegativeFractal(StudioScene):
    def construct(self):
        whisper = make_chapter_whisper("توان صفر و توان منفی", C_RED)
        self.play(FadeIn(whisper, shift=DOWN * 0.12), run_time=0.8)

        # --- بخش ۱: کشف 2^0 = 1 ---
        exps = [r"2^3", r"2^2", r"2^1", r"2^0"]
        vals = ["8", "4", "2", "1"]
        xs = [-3.9, -1.3, 1.3, 3.9]

        e_mobs = VGroup()
        v_mobs = VGroup()
        for i, (es, vs, x) in enumerate(zip(exps, vals, xs)):
            col = C_YELLOW if i < 3 else C_GREEN
            e_mobs.add(MathTex(es, color=col).scale(1.3).move_to([x, 1.15, 0]))
            v_mobs.add(MathTex(vs, color=C_TEXT if i < 3 else C_GREEN).scale(1.18).move_to([x, 0.15, 0]))

        self.play(
            LaggedStart(*[FadeIn(e_mobs[i], shift=DOWN * 0.15) for i in range(3)], lag_ratio=0.25),
            LaggedStart(*[FadeIn(v_mobs[i], shift=UP * 0.15) for i in range(3)], lag_ratio=0.25),
            run_time=1.6,
        )
        self.wait(1.8)

        div_arcs = VGroup()
        div_lbls = VGroup()
        for i in range(3):
            a = CurvedArrow(
                e_mobs[i].get_top() + UP * 0.14,
                e_mobs[i + 1].get_top() + UP * 0.14,
                angle=-0.75,
                color=C_MUTED,
                stroke_width=1.8,
                tip_length=0.15,
            )
            l = MathTex(r"\div 2", color=C_MUTED).scale(0.76).next_to(a, UP, buff=0.08)
            div_arcs.add(a)
            div_lbls.add(l)

        self.sfx(get_soft_tick(660))
        self.play(Create(div_arcs[0]), FadeIn(div_lbls[0]), run_time=0.8)
        self.sfx(get_soft_tick(580))
        self.play(Create(div_arcs[1]), FadeIn(div_lbls[1]), run_time=0.8)
        self.wait(1.4)

        green_aura = make_soft_aura(C_GREEN, width=2.4, height=2.2, max_alpha=0.24).move_to([3.9, 0.65, 0])
        self.play(Create(div_arcs[2]), FadeIn(div_lbls[2]), run_time=0.85)
        self.sfx(get_discovery_chime("bright"))
        self.play(Write(e_mobs[3]), Write(v_mobs[3]), Create(green_aura), run_time=1.15)
        self.wait(2.4)

        proof_zero = MathTex(
            r"a^x \cdot a^0 = a^{x+0} = a^x \quad \Longrightarrow \quad",
            r"a^0 = 1",
            color=C_TEXT,
        ).scale(1.0).shift(DOWN * 1.45)
        proof_zero[1].set_color(C_GREEN)
        self.play(Write(proof_zero), run_time=1.8)
        self.wait(2.8)
        self.clear_foreground(keep=[whisper], run_time=0.8)

        # --- ۲ مثال برای قانون توان صفر (شامل تله معروف پرانتز و منفی!) ---
        self.show_two_examples(
            law_tex=r"a^0 = 1 \quad (a \neq 0)",
            law_color=C_GREEN,
            ex1_parts=[r"(-7)^0 = 1", r"\quad , \quad", r"-7^0 = -(7^0) = -1"],
            ex1_colors={0: C_GREEN, 1: C_DIM, 2: C_RED},
            ex2_parts=[r"(3x^2 + 5)^0", r"= 1"],
            ex2_colors={0: C_TEXT, 1: C_YELLOW},
            keep=[whisper],
            ex1_note="دقت به پرانتز: در دومی توان صفر فقط روی عدد ۷ اثر دارد، نه علامت منفی!",
            ex2_note="هر عبارت ناصفری به توان صفر، بدون محاسبه داخل پرانتز برابر ۱ است",
        )

        # --- بخش ۲: شیرجه میکروسکوپی فراکتالی به سمت دیوار قرمز صفر ---
        self.play(FadeOut(whisper), run_time=0.5)

        nl = NumberLine(
            x_range=[-0.8, 4.6, 1],
            length=12.4,
            color=C_DIM,
            include_numbers=False,
            include_tip=True,
        ).shift(DOWN * 0.35)

        p_zero = nl.n2p(0)
        zero_wall = Line(p_zero + DOWN * 1.8, p_zero + UP * 2.2, stroke_color=C_RED, stroke_width=2.6)
        zero_lbl = MathTex("0", color=C_RED).scale(0.85).next_to(p_zero, DOWN, buff=0.32)
        neg_hatches = VGroup(*[
            Line(nl.n2p(-k * 0.12) + DOWN * 0.28, nl.n2p(-k * 0.12) + UP * 0.28 + RIGHT * 0.14, stroke_color=C_RED, stroke_width=1.2, stroke_opacity=0.25)
            for k in range(1, 7)
        ])
        neg_word = fa_text("اعداد منفی", size=19, color=C_RED).move_to(nl.n2p(-0.42) + UP * 0.95)

        fractal_specs = [
            (4.0, "4", r"2^2", C_AMBER, 0.28, 0.72),
            (2.0, "2", r"2^1", C_YELLOW, 0.26, 0.68),
            (1.0, "1", r"2^0", C_GREEN, 0.24, 0.62),
            (0.5, r"\frac{1}{2}", r"2^{-1}", C_RED, 0.18, 0.44),
            (0.25, r"\frac{1}{4}", r"2^{-2}", C_RED, 0.13, 0.30),
            (0.125, r"\frac{1}{8}", r"2^{-3}", C_RED, 0.09, 0.19),
            (0.0625, r"\frac{1}{16}", r"2^{-4}", C_RED, 0.06, 0.12),
            (0.03125, r"\frac{1}{32}", r"2^{-5}", C_RED, 0.04, 0.075),
        ]

        ticks_grp, val_tags, exp_tags = VGroup(), VGroup(), VGroup()
        for x_val, v_tex, e_tex, col, h_tick, sc in fractal_specs:
            pt = nl.n2p(x_val)
            tk = Line(pt + DOWN * h_tick, pt + UP * h_tick, stroke_color=col, stroke_width=max(1.0, 2.2 * sc))
            vt = MathTex(v_tex, color=C_MUTED).scale(sc).next_to(tk, DOWN, buff=0.14 * sc + 0.03)
            et = MathTex(e_tex, color=col).scale(sc * 1.12).next_to(tk, UP, buff=0.14 * sc + 0.03)
            ticks_grp.add(tk)
            val_tags.add(vt)
            exp_tags.add(et)

        self.play(
            Create(nl),
            Create(zero_wall),
            Write(zero_lbl),
            FadeIn(neg_hatches),
            FadeIn(neg_word),
            FadeIn(ticks_grp[:4]),
            FadeIn(val_tags[:4]),
            FadeIn(exp_tags[:3]),
            run_time=1.5,
        )

        shrink_t = ValueTracker(4.0)

        def get_fractal_beam():
            v = shrink_t.get_value()
            p0 = nl.n2p(0)
            pv = nl.n2p(v)
            col = C_YELLOW if v > 1.05 else (C_GREEN if v > 0.8 else C_RED)
            sw = max(1.2, min(5.0, 5.0 * (v / 2.0) ** 0.35))
            return VGroup(Line(p0, pv, stroke_color=col, stroke_width=sw), Dot(pv, radius=max(0.012, min(0.08, 0.075 * (v ** 0.42))), color=C_TEXT))

        beam_vis = always_redraw(get_fractal_beam)
        self.play(FadeIn(beam_vis), run_time=0.7)

        self.play(shrink_t.animate.set_value(2.0), run_time=1.3, rate_func=smooth)
        self.play(shrink_t.animate.set_value(1.0), run_time=1.3, rate_func=smooth)
        self.play(shrink_t.animate.set_value(0.5), FadeIn(exp_tags[3]), run_time=1.4, rate_func=smooth)

        # ۳ شیرجه فراکتالی پیاپی
        self.sfx(get_velvet_whoosh(1.4, bright=False))
        self.play(
            self.camera.frame.animate.scale(0.45).move_to(nl.n2p(0.32) + UP * 0.05),
            FadeIn(ticks_grp[4]),
            FadeIn(val_tags[4]),
            FadeIn(ticks_grp[5]),
            FadeIn(val_tags[5]),
            run_time=1.8,
            rate_func=smooth,
        )
        self.sfx(get_soft_tick(440), offset=0.15)
        self.play(shrink_t.animate.set_value(0.25), FadeIn(exp_tags[4]), run_time=1.3, rate_func=smooth)

        self.sfx(get_velvet_whoosh(1.4, bright=False))
        self.play(
            self.camera.frame.animate.scale(0.52).move_to(nl.n2p(0.14) + UP * 0.02),
            FadeIn(ticks_grp[6]),
            FadeIn(val_tags[6]),
            run_time=1.8,
            rate_func=smooth,
        )
        self.sfx(get_soft_tick(390), offset=0.15)
        self.play(shrink_t.animate.set_value(0.125), FadeIn(exp_tags[5]), run_time=1.3, rate_func=smooth)

        self.sfx(get_velvet_whoosh(1.4, bright=False))
        self.play(
            self.camera.frame.animate.scale(0.52).move_to(nl.n2p(0.055) + UP * 0.01),
            FadeIn(ticks_grp[7]),
            FadeIn(val_tags[7]),
            run_time=1.8,
            rate_func=smooth,
        )
        self.sfx(get_soft_tick(350), offset=0.15)
        self.play(shrink_t.animate.set_value(0.0625), FadeIn(exp_tags[6]), run_time=1.2, rate_func=smooth)
        self.sfx(get_soft_tick(320), offset=0.15)
        self.play(shrink_t.animate.set_value(0.03125), FadeIn(exp_tags[7]), run_time=1.3, rate_func=smooth)
        self.wait(2.2)

        self.sfx(get_velvet_whoosh(1.4, bright=True))
        self.play(Restore(self.camera.frame), run_time=1.8, rate_func=smooth)
        self.clear_foreground(run_time=0.8)

        # --- ۲ مثال برای قانون توان منفی (عددی + معکوس کردن کسر!) ---
        self.play(FadeIn(whisper), run_time=0.5)
        self.show_two_examples(
            law_tex=r"a^{-n} = \frac{1}{a^n} \quad , \quad \left(\frac{a}{b}\right)^{-n} = \left(\frac{b}{a}\right)^n",
            law_color=C_RED,
            ex1_parts=[r"3^{-2}", r"= \frac{1}{3^2}", r"= \frac{1}{9}"],
            ex1_colors={0: C_RED, 1: C_TEXT, 2: C_YELLOW},
            ex2_parts=[r"\left(\frac{2}{5}\right)^{-3}", r"= \left(\frac{5}{2}\right)^3", r"= \frac{125}{8}"],
            ex2_colors={0: C_RED, 1: C_GREEN, 2: C_YELLOW},
            keep=[whisper],
            ex1_note="توان منفی عدد را معکوس می‌کند، هرگز منفی نمی‌کند",
            ex2_note="در کسرها، توان منفی جای صورت و مخرج را عوض می‌کند",
        )
        self.clear_foreground(run_time=0.8)


# ==============================================================================
# فصل ۴: قانون توانِ توان (۲ مثال) و پخش توان روی ضرب و تقسیم (۲ مثال)
# ==============================================================================
class Scene04PowerOfPowerAndDist(StudioScene):
    def construct(self):
        whisper = make_chapter_whisper("توانِ توان و پخش توان", C_PURPLE)
        self.play(FadeIn(whisper, shift=DOWN * 0.12), run_time=0.8)

        # --- بخش ۱: شهود بصری (2^3)^2 بدون جعبه (بسته‌های خط‌چین مویی) ---
        expr = MathTex(r"\left(", r"2^3", r"\right)", r"^2").scale(1.5).shift(UP * 1.95)
        expr[1].set_color(C_YELLOW)
        expr[3].set_color(C_PURPLE)
        self.sfx(get_soft_tick(560))
        self.play(Write(expr), run_time=1.2)
        self.wait(1.0)

        def make_bundle():
            items = MathTex(r"2 \cdot 2 \cdot 2", color=C_YELLOW).scale(1.15)
            br = Brace(items, DOWN, color=C_PURPLE, stroke_width=1.4)
            return VGroup(items, br)

        b1 = make_bundle().move_to(ORIGIN)
        self.play(FadeIn(b1, shift=UP * 0.15), run_time=1.0)
        self.wait(0.8)

        b1_l = make_bundle().move_to(LEFT * 2.2)
        dot_m = MathTex(r"\cdot", color=C_MUTED).scale(1.6).move_to(ORIGIN)
        b2_r = make_bundle().move_to(RIGHT * 2.2)

        self.sfx(get_velvet_whoosh(1.1, bright=True))
        self.play(Transform(b1, b1_l), FadeIn(dot_m), FadeIn(b2_r, shift=RIGHT * 0.4), run_time=1.2)
        self.wait(1.2)

        res_line = MathTex(r"= 2^{3 \times 2}", r"= 2^6 = 64").scale(1.25).shift(DOWN * 1.55)
        res_line[0].set_color(C_PURPLE)
        res_line[1].set_color(C_YELLOW)
        self.sfx(get_discovery_chime("warm"))
        self.play(Write(res_line), run_time=1.3)
        self.wait(2.2)
        self.clear_foreground(keep=[whisper], run_time=0.8)

        # --- ۲ مثال برای قانون توانِ توان + هشدار ظریف (2^3)^2 در برابر 2^(3^2)! ---
        self.show_two_examples(
            law_tex=r"(a^m)^n = a^{m \cdot n}",
            law_color=C_PURPLE,
            ex1_parts=[r"(2^3)^2 = 2^6 = 64", r"\quad \neq \quad", r"2^{(3^2)} = 2^9 = 512"],
            ex1_colors={0: C_GREEN, 1: C_RED, 2: C_YELLOW},
            ex2_parts=[r"(x^{-2})^3", r"= x^{(-2) \cdot 3}", r"= x^{-6} = \frac{1}{x^6}"],
            ex2_colors={0: C_TEXT, 1: C_PURPLE, 2: C_RED},
            keep=[whisper],
            ex1_note="هشدار پرانتز: بدون پرانتز، توان‌ها از بالا به پایین حساب می‌شوند!",
            ex2_note="قانون ضرب توان‌ها برای توان‌های منفی هم دقیقاً برقرار است",
        )

        # --- بخش ۲: پخش توان روی ضرب و تقسیم (و تله بزرگ جمع!) ---
        d_left = MathTex(r"(a \cdot b)^n = a^n \cdot b^n", color=C_YELLOW).scale(1.15)
        d_right = MathTex(r"\left(\frac{a}{b}\right)^n = \frac{a^n}{b^n}", color=C_GREEN).scale(1.15)
        VGroup(d_left, d_right).arrange(RIGHT, buff=1.5).shift(UP * 0.9)

        trap_line = MathTex(r"(a + b)^2", r"\neq", r"a^2 + b^2").scale(1.25).shift(DOWN * 0.85)
        trap_line[0].set_color(C_TEXT)
        trap_line[1].set_color(C_RED)
        trap_line[2].set_color(C_RED)
        trap_note = fa_text("توان فقط روی ضرب و تقسیم پخش می‌شود، هرگز روی جمع و تفریق!", size=22, color=C_RED).next_to(trap_line, DOWN, buff=0.35)

        self.sfx(get_soft_tick(580))
        self.play(Write(d_left), Write(d_right), run_time=1.5)
        self.wait(1.6)
        self.sfx(get_soft_thud())
        self.play(Write(trap_line), FadeIn(trap_note, shift=UP * 0.12), run_time=1.3)
        self.wait(2.8)
        self.clear_foreground(keep=[whisper], run_time=0.8)

        # --- ۲ مثال برای پخش توان روی ضرب و تقسیم ---
        self.show_two_examples(
            law_tex=r"(a \cdot b)^n = a^n b^n \quad , \quad \left(\frac{a}{b}\right)^n = \frac{a^n}{b^n}",
            law_color=C_YELLOW,
            ex1_parts=[r"(2 \cdot 3)^3", r"= 2^3 \cdot 3^3", r"= 8 \cdot 27 = 216"],
            ex1_colors={0: C_TEXT, 1: C_YELLOW, 2: C_GREEN},
            ex2_parts=[r"\left(\frac{2x^2}{y}\right)^3", r"= \frac{2^3 \cdot (x^2)^3}{y^3}", r"= \frac{8x^6}{y^3}"],
            ex2_colors={0: C_TEXT, 1: C_PURPLE, 2: C_YELLOW},
            keep=[whisper],
            ex1_note="توان روی تک‌تک عامل‌های ضرب پخش می‌شود",
            ex2_note="ترکیب پخش توان و قانون توانِ توان روی یک کسر جبری",
        )
        self.clear_foreground(run_time=0.8)


# ==============================================================================
# فصل ۵: نیم‌گام‌ها، موسیقی پیانو (2^{1/12})، پرواز فرجه رادیکال + ۲ مثال
# ==============================================================================
class Scene05MusicAndRadicalBirth(StudioScene):
    def construct(self):
        whisper = make_chapter_whisper("پیدایش رادیکال و موسیقی توان‌های کسری", C_GREEN)
        self.play(FadeIn(whisper, shift=DOWN * 0.12), run_time=0.8)

        # --- بخش ۱: نیم‌گام ضربی ۱ -> ۳ -> ۹ ---
        nl = NumberLine(
            x_range=[0, 10, 1],
            length=11.4,
            color=C_DIM,
            include_numbers=True,
            font_size=24,
            include_tip=True,
            decimal_number_config={"color": C_MUTED, "num_decimal_places": 0},
        ).shift(DOWN * 0.65)
        self.play(Create(nl), run_time=1.1)

        time_t = ValueTracker(0.0)
        slider_bg = Line(LEFT * 2.8, RIGHT * 2.8, stroke_color=C_HAIR, stroke_width=3.5).shift(UP * 1.9)
        st0 = MathTex("t = 0", color=C_MUTED).scale(0.75).next_to(slider_bg, LEFT, buff=0.25)
        st1 = MathTex("t = 1", color=C_YELLOW).scale(0.75).next_to(slider_bg, RIGHT, buff=0.25)

        bar_orb = make_glow_orb(C_GREEN, diameter=0.46, max_alpha=0.80)
        bar_orb.add_updater(lambda m: m.move_to(nl.n2p(9.0 ** time_t.get_value()) + UP * 0.42))

        knob_vis = always_redraw(lambda: VGroup(
            Line(slider_bg.get_start(), slider_bg.point_from_proportion(time_t.get_value()), stroke_color=C_GREEN, stroke_width=4),
            Dot(slider_bg.point_from_proportion(time_t.get_value()), color=C_TEXT, radius=0.085),
        ))
        bar_vis = always_redraw(lambda: VGroup(
            Line(nl.n2p(0) + UP * 0.42, nl.n2p(9.0 ** time_t.get_value()) + UP * 0.42, stroke_color=C_GREEN, stroke_width=5),
            DashedLine(nl.n2p(9.0 ** time_t.get_value()) + UP * 0.42, nl.n2p(9.0 ** time_t.get_value()), color=C_MUTED, stroke_width=1.4),
        ))

        val_dec = DecimalNumber(1.00, num_decimal_places=2, color=C_YELLOW, font_size=40).shift(UP * 0.95 + RIGHT * 1.1)
        val_dec.add_updater(lambda d: d.set_value(9.0 ** time_t.get_value()))
        t_dec = DecimalNumber(0.00, num_decimal_places=2, color=C_GREEN, font_size=34).shift(UP * 0.95 + LEFT * 1.5)
        t_dec.add_updater(lambda d: d.set_value(time_t.get_value()))
        t_lbl = MathTex("t =", color=C_MUTED).scale(0.9).next_to(t_dec, LEFT, buff=0.14)
        v_lbl = MathTex("9^t =", color=C_MUTED).scale(0.95).next_to(val_dec, LEFT, buff=0.14)

        self.play(
            Create(slider_bg), Write(st0), Write(st1),
            FadeIn(knob_vis), FadeIn(bar_vis), FadeIn(bar_orb),
            FadeIn(t_lbl), FadeIn(t_dec), FadeIn(v_lbl), FadeIn(val_dec),
            run_time=1.2,
        )
        self.play(time_t.animate.set_value(1.0), run_time=2.4, rate_func=smooth)
        self.wait(1.2)
        self.play(time_t.animate.set_value(0.5), run_time=2.0, rate_func=smooth)

        wrong_dot = Dot(nl.n2p(5), color=C_RED, radius=0.085)
        wrong_x = Cross(wrong_dot, stroke_color=C_RED, stroke_width=2.6).scale(1.6)
        mid_dot = Dot(nl.n2p(3), color=C_GREEN, radius=0.105)
        proof_half = MathTex(
            r"9^{\frac{1}{2}} \cdot 9^{\frac{1}{2}} = 9^1 \implies",
            r"9^{\frac{1}{2}} = \sqrt{9} = 3",
            color=C_TEXT,
        ).scale(0.90).to_edge(DOWN, buff=0.32)
        proof_half[1].set_color(C_YELLOW)

        self.sfx(get_soft_thud())
        self.play(FadeIn(wrong_dot), Create(wrong_x), run_time=0.9)
        self.wait(1.4)
        self.sfx(get_discovery_chime("bright"))
        self.play(FadeIn(mid_dot), Flash(mid_dot, color=C_GREEN), run_time=0.95)
        self.play(Write(proof_half), run_time=1.6)
        self.wait(2.4)

        val_dec.clear_updaters()
        t_dec.clear_updaters()
        bar_orb.clear_updaters()
        self.clear_foreground(keep=[whisper], run_time=0.85)

        # --- بخش ۲: پیانوی ۱ اکتاو + موج صوتی زنده + نت‌های واقعی Felt Piano (440 * 2^{k/12} Hz) ---
        white_w, white_h = 0.92, 2.25
        black_w, black_h = 0.56, 1.38
        piano_y = 0.95
        start_x = -3.5 * white_w

        white_keys = VGroup(*[
            RoundedRectangle(
                width=white_w - 0.06, height=white_h, corner_radius=0.07,
                stroke_color=C_DIM, stroke_width=1.4, fill_color=C_TEXT, fill_opacity=0.09,
            ).move_to([start_x + w_idx * white_w, piano_y, 0])
            for w_idx in range(8)
        ])
        black_keys = VGroup(*[
            RoundedRectangle(
                width=black_w, height=black_h, corner_radius=0.06,
                stroke_color=C_HAIR, stroke_width=1.3, fill_color=C_SURFACE, fill_opacity=0.98,
            ).move_to([start_x + bp * white_w, piano_y + (white_h - black_h) / 2.0, 0])
            for bp in [0.5, 2.5, 3.5, 5.5, 6.5]
        ])

        semitone_to_key = [
            (white_keys[0], False), (black_keys[0], True), (white_keys[1], False), (white_keys[2], False),
            (black_keys[1], True), (white_keys[3], False), (black_keys[2], True), (white_keys[4], False),
            (white_keys[5], False), (black_keys[3], True), (white_keys[6], False), (black_keys[4], True),
            (white_keys[7], False),
        ]

        a4_tag = MathTex("A_4", color=C_MUTED).scale(0.65).next_to(white_keys[0], UP, buff=0.14)
        a5_tag = MathTex("A_5", color=C_YELLOW).scale(0.65).next_to(white_keys[7], UP, buff=0.14)
        piano_grp = VGroup(white_keys, black_keys, a4_tag, a5_tag)

        semi_t = ValueTracker(0.0)
        wave_y = -1.35

        def get_sound_wave():
            freq_ratio = 2.0 ** (semi_t.get_value() / 12.0)
            wave = ParametricFunction(
                lambda x: np.array([
                    x,
                    wave_y + 0.50 * (0.5 * (1.0 + math.cos(math.pi * x / 5.4))) * math.sin(2.0 * math.pi * 0.42 * freq_ratio * x),
                    0.0,
                ]),
                t_range=[-5.4, 5.4, 0.04],
                color=C_YELLOW,
                stroke_width=4.4,
            )
            return wave

        live_wave = always_redraw(get_sound_wave)
        freq_dec = DecimalNumber(440.0, num_decimal_places=1, color=C_YELLOW, font_size=36)
        freq_dec.add_updater(lambda d: d.set_value(440.0 * (2.0 ** (semi_t.get_value() / 12.0))))
        hz_lbl = MathTex(r"\text{Hz}", color=C_MUTED).scale(0.85)
        freq_readout = VGroup(freq_dec, hz_lbl).arrange(RIGHT, buff=0.14).move_to(DOWN * 2.75 + LEFT * 3.35)
        exp_music_lbl = MathTex(r"440 \cdot 2^{\frac{0}{12}}", color=C_TEXT).scale(0.92).move_to(DOWN * 2.75 + RIGHT * 2.05)

        self.play(FadeIn(piano_grp, shift=DOWN * 0.15), FadeIn(live_wave), FadeIn(freq_readout), Write(exp_music_lbl), run_time=1.4)

        self.sfx(get_piano_note(0, duration=1.35, volume=0.25))
        self.play(white_keys[0].animate.set_fill(C_YELLOW, opacity=0.45).set_stroke(C_YELLOW, width=2.2), run_time=0.7)
        self.wait(1.3)

        self.sfx(get_piano_note(12, duration=1.55, volume=0.25), offset=0.15)
        self.play(
            white_keys[0].animate.set_fill(C_TEXT, opacity=0.09).set_stroke(C_DIM, width=1.4),
            white_keys[7].animate.set_fill(C_YELLOW, opacity=0.48).set_stroke(C_YELLOW, width=2.2),
            semi_t.animate.set_value(12.0),
            Transform(exp_music_lbl, MathTex(r"440 \cdot 2^{\frac{12}{12}} = 440 \cdot 2^1", color=C_YELLOW).scale(0.92).move_to(exp_music_lbl)),
            run_time=2.0,
            rate_func=smooth,
        )
        self.wait(2.0)

        self.play(
            white_keys[7].animate.set_fill(C_TEXT, opacity=0.09).set_stroke(C_DIM, width=1.4),
            semi_t.animate.set_value(0.0),
            Transform(exp_music_lbl, MathTex(r"\times \, 2^{\frac{1}{12}} = \sqrt[12]{2} \approx 1.0595", color=C_GREEN).scale(0.95).move_to(exp_music_lbl)),
            run_time=1.1,
        )
        self.wait(1.0)

        prev_key, prev_is_black = None, False
        for k_step in range(13):
            self.sfx(get_piano_note(k_step, duration=0.78 if k_step < 12 else 1.45, volume=0.24))
            key_mob, is_blk = semitone_to_key[k_step]
            anims = [
                semi_t.animate.set_value(float(k_step)),
                key_mob.animate.set_fill(C_GREEN if k_step < 12 else C_YELLOW, opacity=0.72 if is_blk else 0.48),
            ]
            if prev_key is not None:
                anims.append(prev_key.animate.set_fill(C_SURFACE if prev_is_black else C_TEXT, opacity=0.98 if prev_is_black else 0.09))
            self.play(*anims, run_time=0.42, rate_func=linear)
            prev_key, prev_is_black = key_mob, is_blk

        self.wait(2.6)
        freq_dec.clear_updaters()
        self.clear_foreground(keep=[whisper], run_time=0.85)

        # --- بخش ۳: پرواز قوسی مخرج n از زیر کسر به روی فرجه رادیکال ---
        base_a = MathTex("a", color=C_TEXT).scale(2.4).move_to(LEFT * 0.4 + DOWN * 0.25)
        m_num = MathTex("m", color=C_YELLOW).scale(1.3).move_to([0.65, 0.92, 0])
        frac_bar = Line([0.28, 0.48, 0], [1.02, 0.48, 0], stroke_color=C_MUTED, stroke_width=2.6)
        n_den = MathTex("n", color=C_GREEN).scale(1.3).move_to([0.65, 0.04, 0])

        self.play(Write(base_a), Write(m_num), Create(frac_bar), Write(n_den), run_time=1.4)
        self.wait(1.6)

        rad_shell = MathTex(r"\sqrt{\phantom{a^m}}", color=C_MUTED).scale(2.35).move_to(RIGHT * 0.05 + DOWN * 0.05)
        a_final_pos = rad_shell.get_center() + RIGHT * 0.18 + DOWN * 0.22
        m_final_pos = a_final_pos + RIGHT * 0.85 + UP * 0.62
        n_final_pos = rad_shell.get_corner(UL) + RIGHT * 0.34 + DOWN * 0.38

        self.sfx(get_velvet_whoosh(1.3, bright=True))
        self.sfx(get_discovery_chime("warm"), offset=1.1)
        self.play(
            FadeOut(frac_bar, scale=0.4),
            base_a.animate.move_to(a_final_pos),
            m_num.animate.move_to(m_final_pos).scale(0.95),
            n_den.animate(path_arc=1.1).move_to(n_final_pos).scale(0.88),
            Create(rad_shell),
            run_time=2.1,
            rate_func=smooth,
        )
        self.wait(2.0)

        final_identity = MathTex(r"a^{\frac{m}{n}}", r"=", r"\sqrt[n]{a^m}", r"=", r"\left(\sqrt[n]{a}\right)^m").scale(1.35).shift(UP * 0.15)
        final_identity[0].set_color(C_YELLOW)
        final_identity[1].set_color(C_DIM)
        final_identity[2].set_color(C_GREEN)
        final_identity[3].set_color(C_DIM)
        final_identity[4].set_color(C_TEXT)
        self.play(ReplacementTransform(VGroup(base_a, m_num, n_den, rad_shell), final_identity), run_time=1.2)
        self.wait(2.4)
        self.clear_foreground(keep=[whisper], run_time=0.8)

        # --- ۲ مثال برای قانون توان کسری و پل به رادیکال ---
        self.show_two_examples(
            law_tex=r"a^{\frac{m}{n}} = \sqrt[n]{a^m} = \left(\sqrt[n]{a}\right)^m",
            law_color=C_GREEN,
            ex1_parts=[r"8^{\frac{2}{3}}", r"= \left(\sqrt[3]{8}\right)^2", r"= 2^2 = 4"],
            ex1_colors={0: C_TEXT, 1: C_GREEN, 2: C_YELLOW},
            ex2_parts=[r"16^{-\frac{3}{4}}", r"= \frac{1}{\left(\sqrt[4]{16}\right)^3}", r"= \frac{1}{2^3} = \frac{1}{8}"],
            ex2_colors={0: C_RED, 1: C_PURPLE, 2: C_YELLOW},
            keep=[whisper],
            ex1_note="ترفند طلایی: اول ریشه را بگیرید تا عدد کوچک شود، بعد به توان برسانید",
            ex2_note="ترکیب توان منفی و توان کسری با دو قدم کاملاً ساده",
        )
        self.clear_foreground(run_time=0.8)


# ==============================================================================
# فصل ۶ (تخصصی رادیکال‌ها ۱): ضرب و ساده‌سازی، تقسیم و رادیکال‌های تودرتو (۶ مثال!)
# ==============================================================================
class Scene06RadicalLawsDeepDive(StudioScene):
    def construct(self):
        whisper = make_chapter_whisper("قوانین بنیادین رادیکال‌ها", C_GREEN)
        self.play(FadeIn(whisper, shift=DOWN * 0.12), run_time=0.8)

        # افتتاحیه اختصاصی بخش رادیکال‌ها
        rad_hero = MathTex(r"\sqrt[n]{a}", color=C_GREEN).scale(2.3).shift(UP * 0.45)
        rad_aura = make_soft_aura(C_GREEN, width=5.6, height=2.6, max_alpha=0.22).move_to(rad_hero)
        rad_sub = fa_text("تمام قوانین رادیکال با یک ترفند: تبدیل به توان کسری", size=25, color=C_MUTED).next_to(rad_hero, DOWN, buff=0.55)

        self.sfx(get_chord_swell("warm_d", 2.5))
        self.play(Write(rad_hero), Create(rad_aura), Write(rad_sub), run_time=1.6)
        self.wait(2.8)
        self.clear_foreground(keep=[whisper], run_time=0.8)

        # --- قانون ۱ رادیکال: ضرب رادیکال‌ها و ساده‌سازی (اثبات کوتاه + ۲ مثال) ---
        proof_p = MathTex(
            r"\sqrt[n]{a \cdot b}", r"=", r"(a \cdot b)^{\frac{1}{n}}", r"=", r"a^{\frac{1}{n}} \cdot b^{\frac{1}{n}}", r"=", r"\sqrt[n]{a} \cdot \sqrt[n]{b}"
        ).scale(1.02)
        if proof_p.width > 11.8:
            proof_p.scale_to_fit_width(11.8)
        proof_p.shift(UP * 0.2)
        proof_p[0].set_color(C_GREEN)
        proof_p[2].set_color(C_YELLOW)
        proof_p[4].set_color(C_YELLOW)
        proof_p[6].set_color(C_TEXT)
        self.sfx(get_soft_tick(560))
        self.play(Write(proof_p), run_time=2.2)
        self.wait(2.2)
        self.clear_foreground(keep=[whisper], run_time=0.75)

        self.show_two_examples(
            law_tex=r"\sqrt[n]{a \cdot b} = \sqrt[n]{a} \cdot \sqrt[n]{b}",
            law_color=C_GREEN,
            ex1_parts=[r"\sqrt{72}", r"= \sqrt{36 \cdot 2}", r"= \sqrt{36} \cdot \sqrt{2}", r"= 6\sqrt{2}"],
            ex1_colors={0: C_TEXT, 1: C_BLUE, 2: C_GREEN, 3: C_YELLOW},
            ex2_parts=[r"\sqrt[3]{54}", r"= \sqrt[3]{27 \cdot 2}", r"= \sqrt[3]{27} \cdot \sqrt[3]{2}", r"= 3\sqrt[3]{2}"],
            ex2_colors={0: C_TEXT, 1: C_PURPLE, 2: C_GREEN, 3: C_YELLOW},
            keep=[whisper],
            ex1_note="ساده‌سازی رادیکال: بزرگ‌ترین مربع کامل (۳۶) را از زیر رادیکال بیرون می‌کشیم",
            ex2_note="در فرجه سوم، بزرگ‌ترین مکعب کامل (۲۷) را جدا می‌کنیم",
        )

        # --- قانون ۲ رادیکال: تقسیم رادیکال‌ها (اثبات کوتاه + ۲ مثال) ---
        proof_q = MathTex(
            r"\sqrt[n]{\frac{a}{b}}", r"=", r"\left(\frac{a}{b}\right)^{\frac{1}{n}}", r"=", r"\frac{a^{1/n}}{b^{1/n}}", r"=", r"\frac{\sqrt[n]{a}}{\sqrt[n]{b}}"
        ).scale(1.02)
        if proof_q.width > 11.8:
            proof_q.scale_to_fit_width(11.8)
        proof_q.shift(UP * 0.2)
        proof_q[0].set_color(C_GREEN)
        proof_q[2].set_color(C_YELLOW)
        proof_q[4].set_color(C_YELLOW)
        proof_q[6].set_color(C_TEXT)
        self.sfx(get_soft_tick(580))
        self.play(Write(proof_q), run_time=2.2)
        self.wait(2.0)
        self.clear_foreground(keep=[whisper], run_time=0.75)

        self.show_two_examples(
            law_tex=r"\sqrt[n]{\frac{a}{b}} = \frac{\sqrt[n]{a}}{\sqrt[n]{b}} \quad (b \neq 0)",
            law_color=C_YELLOW,
            ex1_parts=[r"\sqrt{\frac{49}{16}}", r"= \frac{\sqrt{49}}{\sqrt{16}}", r"= \frac{7}{4}"],
            ex1_colors={0: C_TEXT, 1: C_GREEN, 2: C_YELLOW},
            ex2_parts=[r"\frac{\sqrt{50}}{\sqrt{2}}", r"= \sqrt{\frac{50}{2}}", r"= \sqrt{25} = 5"],
            ex2_colors={0: C_TEXT, 1: C_BLUE, 2: C_YELLOW},
            keep=[whisper],
            ex1_note="رادیکال کسر = کسرِ رادیکال‌ها",
            ex2_note="در جهت برعکس: ادغام دو رادیکال هم‌فرجه محاسبه را فوری ساده می‌کند!",
        )

        # --- قانون ۳ رادیکال: رادیکال‌های تودرتو (اثبات کوتاه + ۲ مثال) ---
        proof_n = MathTex(
            r"\sqrt[m]{\sqrt[n]{a}}", r"=", r"\left(a^{\frac{1}{n}}\right)^{\frac{1}{m}}", r"=", r"a^{\frac{1}{m \cdot n}}", r"=", r"\sqrt[m \cdot n]{a}"
        ).scale(1.04)
        if proof_n.width > 11.8:
            proof_n.scale_to_fit_width(11.8)
        proof_n.shift(UP * 0.2)
        proof_n[0].set_color(C_PURPLE)
        proof_n[2].set_color(C_TEXT)
        proof_n[4].set_color(C_YELLOW)
        proof_n[6].set_color(C_GREEN)
        self.sfx(get_soft_tick(620))
        self.play(Write(proof_n), run_time=2.2)
        self.wait(2.2)
        self.clear_foreground(keep=[whisper], run_time=0.75)

        self.show_two_examples(
            law_tex=r"\sqrt[m]{\sqrt[n]{a}} = \sqrt[m \cdot n]{a}",
            law_color=C_PURPLE,
            ex1_parts=[r"\sqrt{\sqrt[3]{64}}", r"= \sqrt[2 \cdot 3]{64}", r"= \sqrt[6]{64} = 2"],
            ex1_colors={0: C_PURPLE, 1: C_YELLOW, 2: C_GREEN},
            ex2_parts=[r"\sqrt[3]{\sqrt[4]{x^{12}}}", r"= \sqrt[12]{x^{12}}", r"= |x|"],
            ex2_colors={0: C_PURPLE, 1: C_TEXT, 2: C_YELLOW},
            keep=[whisper],
            ex1_note="فرجه‌ها در هم ضرب می‌شوند (چون توان‌های کسری در هم ضرب می‌شوند)",
            ex2_note="چرا در پاسخ دوم قدرمطلق ظاهر شد؟ در فصل بعد رازش را می‌بینیم!",
        )
        self.clear_foreground(run_time=0.8)


# ==============================================================================
# فصل ۷ (تخصصی رادیکال‌ها ۲): قدرمطلق، جمع/تفریق، گویا کردن مخرج و فرجه‌های متفاوت (۸ مثال!)
# ==============================================================================
class Scene07RadicalMasteryAndTraps(StudioScene):
    def construct(self):
        whisper = make_chapter_whisper("تسلط کامل بر رادیکال‌ها و تله‌های رایج", C_AMBER)
        self.play(FadeIn(whisper, shift=DOWN * 0.12), run_time=0.8)

        # --- بخش ۱: راز فرجه زوج و فرد (قدرمطلق!) + ۲ مثال ---
        even_odd = VGroup(
            MathTex(r"\sqrt[2k]{a^{2k}} = |a|", color=C_YELLOW).scale(1.25),
            MathTex(r"\sqrt[2k+1]{a^{2k+1}} = a", color=C_GREEN).scale(1.25),
        ).arrange(RIGHT, buff=1.8).shift(UP * 0.55)

        trap_sq = MathTex(r"\sqrt{(-5)^2}", r"=", r"\sqrt{25}", r"=", r"5", r"\neq", r"-5").scale(1.18).shift(DOWN * 0.95)
        trap_sq[4].set_color(C_GREEN)
        trap_sq[5].set_color(C_RED)
        trap_sq[6].set_color(C_RED)
        x_mark = Cross(trap_sq[6], stroke_color=C_RED, stroke_width=2.6)

        self.sfx(get_soft_tick(540))
        self.play(Write(even_odd), run_time=1.5)
        self.wait(1.6)
        self.play(Write(trap_sq[:5]), run_time=1.5)
        self.sfx(get_soft_thud())
        self.play(Write(trap_sq[5:]), Create(x_mark), run_time=1.0)
        self.wait(2.4)
        self.clear_foreground(keep=[whisper], run_time=0.8)

        self.show_two_examples(
            law_tex=r"\sqrt[2k]{a^{2k}} = |a| \quad , \quad \sqrt[2k+1]{a^{2k+1}} = a",
            law_color=C_YELLOW,
            ex1_parts=[r"\sqrt{(-4)^2}", r"= |-4|", r"= 4"],
            ex1_colors={0: C_TEXT, 1: C_YELLOW, 2: C_GREEN},
            ex2_parts=[r"\sqrt[3]{(-8)}", r"= \sqrt[3]{(-2)^3}", r"= -2"],
            ex2_colors={0: C_TEXT, 1: C_PURPLE, 2: C_RED},
            keep=[whisper],
            ex1_note="فرجه زوج همیشه خروجی نامنفی می‌دهد (قدرمطلق)",
            ex2_note="فرجه فرد علامت منفی را بدون مشکل حفظ می‌کند",
        )

        # --- بخش ۲: تله بزرگ جمع زیر رادیکال + جمع و تفریق رادیکال‌های متشابه (۲ مثال) ---
        sum_trap = MathTex(r"\sqrt{9 + 16} = \sqrt{25} = 5", r"\quad \neq \quad", r"\sqrt{9} + \sqrt{16} = 3 + 4 = 7").scale(1.02).shift(UP * 0.25)
        sum_trap[0].set_color(C_GREEN)
        sum_trap[1].set_color(C_RED)
        sum_trap[2].set_color(C_RED)
        sum_sub = fa_text("رادیکال هرگز روی جمع و تفریق پخش نمی‌شود!", size=24, color=C_RED).next_to(sum_trap, DOWN, buff=0.55)

        self.sfx(get_soft_thud())
        self.play(Write(sum_trap), FadeIn(sum_sub, shift=UP * 0.12), run_time=1.8)
        self.wait(2.8)
        self.clear_foreground(keep=[whisper], run_time=0.8)

        self.show_two_examples(
            law_tex=r"p\sqrt[n]{a} \pm q\sqrt[n]{a} = (p \pm q)\sqrt[n]{a}",
            law_color=C_GREEN,
            ex1_parts=[r"3\sqrt{2} + 5\sqrt{2}", r"= (3 + 5)\sqrt{2}", r"= 8\sqrt{2}"],
            ex1_colors={0: C_TEXT, 1: C_GREEN, 2: C_YELLOW},
            ex2_parts=[r"\sqrt{50} - \sqrt{18}", r"= 5\sqrt{2} - 3\sqrt{2}", r"= 2\sqrt{2}"],
            ex2_colors={0: C_TEXT, 1: C_BLUE, 2: C_YELLOW},
            keep=[whisper],
            ex1_note="فقط رادیکال‌های هم‌فرجه و هم‌زیررادیکال با هم جمع می‌شوند",
            ex2_note="اول هر رادیکال را ساده کنید تا بخش مشترک آن‌ها آشکار شود!",
        )

        # --- بخش ۳: گویا کردن مخرج (تک‌جمله‌ای + مزدوج) با ۲ مثال ---
        rat_intro = fa_text("گویا کردن مخرج: ضرب در یکِ مبدل برای حذف رادیکال از مخرج", size=24, color=C_MUTED).shift(UP * 0.8)
        conj_hint = MathTex(r"(\sqrt{a} - b)(\sqrt{a} + b)", r"=", r"a - b^2").scale(1.25).shift(DOWN * 0.35)
        conj_hint[0].set_color(C_TEXT)
        conj_hint[1].set_color(C_DIM)
        conj_hint[2].set_color(C_YELLOW)
        self.sfx(get_soft_tick(600))
        self.play(FadeIn(rat_intro), Write(conj_hint), run_time=1.5)
        self.wait(2.5)
        self.clear_foreground(keep=[whisper], run_time=0.8)

        self.show_two_examples(
            law_tex=r"\frac{1}{\sqrt{a}} \cdot \frac{\sqrt{a}}{\sqrt{a}} = \frac{\sqrt{a}}{a} \quad , \quad (\sqrt{a}-b)(\sqrt{a}+b) = a - b^2",
            law_color=C_AMBER,
            ex1_parts=[r"\frac{6}{\sqrt{3}}", r"= \frac{6}{\sqrt{3}} \cdot \frac{\sqrt{3}}{\sqrt{3}}", r"= \frac{6\sqrt{3}}{3}", r"= 2\sqrt{3}"],
            ex1_colors={0: C_TEXT, 1: C_GREEN, 2: C_MUTED, 3: C_YELLOW},
            ex2_parts=[r"\frac{4}{\sqrt{5} - 1}", r"= \frac{4(\sqrt{5}+1)}{(\sqrt{5}-1)(\sqrt{5}+1)}", r"= \frac{4(\sqrt{5}+1)}{5 - 1}", r"= \sqrt{5} + 1"],
            ex2_colors={0: C_TEXT, 1: C_PURPLE, 2: C_MUTED, 3: C_YELLOW},
            keep=[whisper],
            ex1_note="مخرج تک‌جمله‌ای: صورت و مخرج را در خود رادیکال ضرب می‌کنیم",
            ex2_note="مخرج دوجمله‌ای: از مزدوج و اتحاد مزدوج برای حذف کامل رادیکال استفاده می‌کنیم",
        )

        # --- بخش ۴: ضرب رادیکال‌ها با فرجه متفاوت (قدرت نهایی توان کسری!) + ۲ مثال ---
        self.show_two_examples(
            law_tex=r"\sqrt[m]{a} \cdot \sqrt[n]{a} = a^{\frac{1}{m} + \frac{1}{n}}",
            law_color=C_PURPLE,
            ex1_parts=[r"\sqrt{2} \cdot \sqrt[3]{2}", r"= 2^{\frac{1}{2}} \cdot 2^{\frac{1}{3}}", r"= 2^{\frac{5}{6}}", r"= \sqrt[6]{32}"],
            ex1_colors={0: C_TEXT, 1: C_BLUE, 2: C_YELLOW, 3: C_GREEN},
            ex2_parts=[r"\sqrt{3} \cdot \sqrt[4]{3}", r"= 3^{\frac{1}{2}} \cdot 3^{\frac{1}{4}}", r"= 3^{\frac{3}{4}}", r"= \sqrt[4]{27}"],
            ex2_colors={0: C_TEXT, 1: C_PURPLE, 2: C_YELLOW, 3: C_GREEN},
            keep=[whisper],
            ex1_note="وقتی فرجه‌ها متفاوت‌اند، تبدیل به توان کسری مسئله را در یک خط حل می‌کند",
            ex2_note="جمع کسرها در توان، هم‌فرجه کردن رادیکال‌ها را خودکار انجام می‌دهد",
        )
        self.clear_foreground(run_time=0.8)


# ==============================================================================
# فصل ۸: هندسه دو‌بعدی و سه‌بعدی واقعی رادیکال‌ها (مربع + مثلث فیثاغورس + مکعب 3D)
# ==============================================================================
class Scene08Geometry3D(Studio3DScene):
    def construct(self):
        whisper = make_chapter_whisper("هندسه رادیکال‌ها در دو و سه بُعد", C_PURPLE)
        self.add_fixed_in_frame_mobjects(whisper)
        self.play(FadeIn(whisper, shift=DOWN * 0.12), run_time=0.8)

        # --- بخش ۱: مربع زنده دو‌بعدی (مساحت <-> جذر) ---
        area_t = ValueTracker(4.0)
        live_sq = always_redraw(lambda: Square(
            side_length=math.sqrt(area_t.get_value()) * 0.88,
            stroke_color=C_YELLOW, stroke_width=2.5, fill_color=C_YELLOW, fill_opacity=0.09,
        ).move_to(LEFT * 2.4 + DOWN * 0.1))

        a_lbl = fa_text("مساحت", size=22, color=C_MUTED).move_to(RIGHT * 2.8 + UP * 1.45)
        a_dec = DecimalNumber(4.00, num_decimal_places=2, color=C_YELLOW, font_size=48).next_to(a_lbl, DOWN, buff=0.2)
        a_dec.add_updater(lambda d: d.set_value(area_t.get_value()))

        s_lbl = fa_text("طول ضلع (جذر)", size=22, color=C_MUTED).move_to(RIGHT * 2.8 + DOWN * 0.35)
        s_dec = DecimalNumber(2.00, num_decimal_places=2, color=C_GREEN, font_size=48).next_to(s_lbl, DOWN, buff=0.2)
        s_dec.add_updater(lambda d: d.set_value(math.sqrt(area_t.get_value())))

        sq_eq = MathTex(r"A = s^2 \iff s = \sqrt{A}", color=C_TEXT).scale(0.95).to_edge(DOWN, buff=0.5)
        hud_2d = [a_lbl, a_dec, s_lbl, s_dec, sq_eq]
        self.add_fixed_in_frame_mobjects(*hud_2d)

        self.play(FadeIn(live_sq), *[FadeIn(h) for h in hud_2d], run_time=1.4)
        self.wait(1.8)

        for target_a, pause in [(9.0, 1.8), (2.0, 2.5)]:
            self.sfx(get_velvet_whoosh(1.2, bright=False))
            self.play(area_t.animate.set_value(target_a), run_time=2.1, rate_func=smooth)
            self.wait(pause)

        a_dec.clear_updaters()
        s_dec.clear_updaters()
        self.play(FadeOut(live_sq), *[FadeOut(h) for h in hud_2d], run_time=0.85)
        for h in hud_2d:
            self.remove_fixed_in_frame_mobjects(h)

        # --- بخش ۲: تصویر هندسی چرا sqrt(3^2 + 4^2) = 5 نه 3 + 4 = 7 ---
        pA = LEFT * 2.4 + DOWN * 1.15
        pB = RIGHT * 1.6 + DOWN * 1.15
        pC = RIGHT * 1.6 + UP * 1.85
        leg_4 = Line(pA, pB, stroke_color=C_TEXT, stroke_width=3.0)
        leg_3 = Line(pB, pC, stroke_color=C_TEXT, stroke_width=3.0)
        hyp_5 = Line(pA, pC, stroke_color=C_YELLOW, stroke_width=3.6)

        l4 = MathTex("4", color=C_MUTED).next_to(leg_4, DOWN, buff=0.2)
        l3 = MathTex("3", color=C_MUTED).next_to(leg_3, RIGHT, buff=0.2)
        l5 = MathTex(r"\sqrt{3^2 + 4^2} = 5", color=C_YELLOW).scale(0.95).move_to(LEFT * 1.65 + UP * 0.85)
        geo_note = fa_text("وتر همیشه کوتاه‌تر از مجموع دو ضلع (۳ + ۴ = ۷) است!", size=23, color=C_MUTED).to_edge(DOWN, buff=0.5)
        geo_hud = [geo_note]
        self.add_fixed_in_frame_mobjects(*geo_hud)

        self.sfx(get_soft_tick(560))
        self.play(Create(leg_4), Create(leg_3), Write(l4), Write(l3), run_time=1.3)
        self.sfx(get_discovery_chime("warm"))
        self.play(Create(hyp_5), Write(l5), FadeIn(geo_note, shift=UP * 0.12), run_time=1.4)
        self.wait(2.8)

        self.play(FadeOut(VGroup(leg_4, leg_3, hyp_5, l4, l3, l5)), FadeOut(geo_note), run_time=0.85)
        self.remove_fixed_in_frame_mobjects(geo_note)

        # --- بخش ۳: مکعب سه‌بعدی واقعی و چرخان (حجم <-> ریشه سوم) ---
        self.sfx(get_velvet_whoosh(1.4, bright=True))
        self.sfx(get_chord_swell("mystery_am", 2.4), offset=0.5)
        self.move_camera(phi=64 * DEGREES, theta=-42 * DEGREES, run_time=1.7)

        vol_t = ValueTracker(8.0)
        cube_3d = Cube(
            side_length=1.7, fill_color=C_PURPLE, fill_opacity=0.20,
            stroke_color=C_YELLOW, stroke_width=2.0,
        ).move_to(LEFT * 1.4 + DOWN * 0.1)

        v_lbl = fa_text("حجم مکعب", size=22, color=C_MUTED).to_edge(RIGHT, buff=1.15).shift(UP * 1.4)
        v_dec = DecimalNumber(8.00, num_decimal_places=2, color=C_YELLOW, font_size=48).next_to(v_lbl, DOWN, buff=0.2)
        v_dec.add_updater(lambda d: d.set_value(vol_t.get_value()))

        e_lbl = fa_text("طول یال (ریشه سوم)", size=22, color=C_MUTED).to_edge(RIGHT, buff=0.85).shift(DOWN * 0.35)
        e_dec = DecimalNumber(2.00, num_decimal_places=2, color=C_PURPLE, font_size=48).next_to(e_lbl, DOWN, buff=0.2)
        e_dec.add_updater(lambda d: d.set_value(vol_t.get_value() ** (1.0 / 3.0)))

        cube_eq = MathTex(r"V = s^3 \iff s = \sqrt[3]{V}", color=C_TEXT).scale(0.95).to_edge(DOWN, buff=0.5)
        hud_3d = [v_lbl, v_dec, e_lbl, e_dec, cube_eq]
        self.add_fixed_in_frame_mobjects(*hud_3d)

        self.play(Create(cube_3d), *[FadeIn(h) for h in hud_3d], run_time=1.7)
        self.begin_ambient_camera_rotation(rate=0.28)
        self.wait(2.0)

        self.play(cube_3d.animate.scale(3.0 / 2.0), vol_t.animate.set_value(27.0), run_time=2.3, rate_func=smooth)
        self.wait(2.2)
        self.play(cube_3d.animate.scale((2.0 ** (1.0 / 3.0)) / 3.0), vol_t.animate.set_value(2.0), run_time=2.3, rate_func=smooth)
        self.wait(2.8)

        self.stop_ambient_camera_rotation()
        v_dec.clear_updaters()
        e_dec.clear_updaters()
        self.clear_all_3d(fixed_list=[whisper, *hud_3d], run_time=0.9)


# ==============================================================================
# فصل ۹: چرخش ۹۰ درجه محور فضا، حل 2^{\sqrt{2}} و فیزیک هسته‌ای (گایگر + مونت‌کارلو)
# ==============================================================================
class Scene09CurveAndQuantum(StudioScene):
    def construct(self):
        whisper = make_chapter_whisper("منحنی پیوسته و فیزیک هسته‌ای", C_PURPLE)
        self.play(FadeIn(whisper, shift=DOWN * 0.12), run_time=0.8)

        # --- بخش ۱: چرخش ۹۰ درجه محور فضا برای تولد دستگاه مختصات ---
        axes = Axes(
            x_range=[-3.2, 3.6, 1],
            y_range=[0, 9.5, 1],
            x_length=9.6,
            y_length=5.6,
            axis_config={
                "color": C_DIM, "include_numbers": True, "font_size": 22,
                "decimal_number_config": {"color": C_MUTED, "num_decimal_places": 0},
            },
            tips=True,
        ).shift(DOWN * 0.35 + LEFT * 0.45)

        origin_pt = axes.c2p(0, 0)
        y_len = 5.6

        horiz_x = Line(LEFT * 4.8, RIGHT * 4.8, stroke_color=C_TEXT, stroke_width=2.2).shift(UP * 1.1)
        hx_lbl = MathTex("x", color=C_TEXT).scale(0.9).next_to(horiz_x, RIGHT, buff=0.2)
        horiz_y = Line(origin_pt, origin_pt + RIGHT * y_len, stroke_color=C_YELLOW, stroke_width=2.6)
        hy_lbl = MathTex("2^x", color=C_YELLOW).scale(0.9).next_to(horiz_y, RIGHT, buff=0.2)
        hy_dots = VGroup(*[Dot([origin_pt[0] + (yv / 9.5) * y_len, origin_pt[1], 0], radius=0.06, color=C_YELLOW) for yv in [1, 2, 4, 8]])
        horiz_y_grp = VGroup(horiz_y, hy_dots)

        self.play(Create(horiz_x), Write(hx_lbl), Create(horiz_y_grp), Write(hy_lbl), run_time=1.5)
        self.wait(1.6)

        self.sfx(get_velvet_whoosh(1.8, bright=True))
        self.play(
            FadeOut(hx_lbl), FadeOut(hy_lbl),
            horiz_x.animate.move_to(axes.x_axis.get_center()),
            Rotate(horiz_y_grp, angle=PI / 2.0, about_point=origin_pt),
            run_time=2.0,
            rate_func=smooth,
        )

        x_lbl = MathTex("x", color=C_MUTED).next_to(axes.x_axis.get_end(), RIGHT, buff=0.15)
        y_lbl = MathTex("y = 2^x", color=C_YELLOW).next_to(axes.y_axis.get_end(), UP, buff=0.15)
        self.play(FadeIn(axes), Write(x_lbl), Write(y_lbl), FadeOut(horiz_x), FadeOut(horiz_y_grp), run_time=1.2)

        int_dots = VGroup(*[Dot(axes.c2p(x, 2 ** x), color=C_TEXT, radius=0.08) for x in [-3, -2, -1, 0, 1, 2, 3]])
        half_dots = VGroup(*[Dot(axes.c2p(x, 2 ** x), color=C_GREEN, radius=0.07) for x in [-2.5, -1.5, -0.5, 0.5, 1.5, 2.5]])
        fine_dots = VGroup(*[Dot(axes.c2p(k / 8.0, 2 ** (k / 8.0)), color=C_BLUE, radius=0.042) for k in range(-23, 25) if k % 4 != 0])

        self.play(LaggedStart(*[FadeIn(d, scale=1.25) for d in int_dots], lag_ratio=0.12), run_time=1.5)
        self.sfx(get_soft_tick(600))
        self.play(LaggedStart(*[FadeIn(d, scale=1.25) for d in half_dots], lag_ratio=0.12), run_time=1.4)
        self.play(LaggedStart(*[FadeIn(d, scale=1.1) for d in fine_dots], lag_ratio=0.02), run_time=1.6)

        curve = axes.plot(lambda x: 2 ** x, x_range=[-3.1, 3.22], color=C_YELLOW, stroke_width=4.8)
        self.sfx(get_chord_swell("golden_g", 2.4))
        self.play(Create(curve), FadeOut(fine_dots), FadeOut(half_dots), FadeOut(int_dots), run_time=2.1)

        # زوم دوربین روی x = sqrt(2) و حل معمای اول ویدیو
        x_tracker = ValueTracker(1.4)
        tracer_orb = make_glow_orb(C_YELLOW, diameter=0.46, max_alpha=0.84)
        tracer_orb.add_updater(lambda m: m.move_to(axes.c2p(x_tracker.get_value(), 2 ** x_tracker.get_value())))
        hairs = always_redraw(lambda: VGroup(
            DashedLine(axes.c2p(x_tracker.get_value(), 2 ** x_tracker.get_value()), axes.c2p(x_tracker.get_value(), 0), color=C_MUTED, stroke_width=1.3),
            DashedLine(axes.c2p(x_tracker.get_value(), 2 ** x_tracker.get_value()), axes.c2p(0, 2 ** x_tracker.get_value()), color=C_MUTED, stroke_width=1.3),
        ))
        self.play(FadeIn(hairs), FadeIn(tracer_orb), run_time=0.9)

        target_pt = axes.c2p(math.sqrt(2), 2 ** math.sqrt(2))
        self.sfx(get_velvet_whoosh(1.6, bright=False))
        self.play(
            FadeOut(whisper),
            self.camera.frame.animate.scale(0.40).move_to(target_pt + RIGHT * 0.42),
            run_time=2.0,
            rate_func=smooth,
        )

        approx_lbl = MathTex(r"2^{1.4} \approx 2.639", color=C_TEXT).scale(0.60).next_to(target_pt, RIGHT, buff=0.35)
        self.play(Write(approx_lbl), run_time=0.9)
        for xv, tex_s, col in [
            (1.41, r"2^{1.41} \approx 2.657", C_YELLOW),
            (1.414, r"2^{1.414} \approx 2.6647", C_GREEN),
            (math.sqrt(2), r"2^{\sqrt{2}} \approx 2.6651\dots", C_PURPLE),
        ]:
            self.play(
                x_tracker.animate.set_value(xv),
                Transform(approx_lbl, MathTex(tex_s, color=col).scale(0.60).next_to(target_pt, RIGHT, buff=0.35)),
                run_time=1.4,
            )
            self.wait(1.3)

        self.sfx(get_discovery_chime("purple"))
        self.play(Flash(target_pt, color=C_PURPLE, flash_radius=0.34), run_time=1.0)
        self.wait(2.2)

        tracer_orb.clear_updaters()
        self.play(Restore(self.camera.frame), run_time=1.6)
        self.clear_foreground(run_time=0.85)

        # --- بخش ۲: فیزیک هسته‌ای (۶۴ هسته + گایگر + ۳۰ مسیر مونت‌کارلو + 70.7% در برابر 75%) ---
        self.play(FadeIn(whisper), run_time=0.5)

        chamber_center = LEFT * 3.65 + DOWN * 0.2
        brackets = make_corner_brackets(4.5, 4.5, color=C_HAIR, arm=0.4, sw=1.6).move_to(chamber_center)
        chamber_lbl = fa_text("۶۴ هسته رادیواکتیو", size=21, color=C_MUTED).next_to(brackets, UP, buff=0.22)

        atoms = VGroup()
        atom_glows = VGroup()
        for r in range(8):
            for c in range(8):
                px = chamber_center[0] - 1.75 + c * 0.5
                py = chamber_center[1] + 1.75 - r * 0.5
                atoms.add(Dot([px, py, 0], radius=0.085, color=C_GREEN))
                atom_glows.add(
                    Circle(radius=0.135, stroke_color=C_GREEN, stroke_width=1.4, stroke_opacity=0.55, fill_opacity=0).move_to([px, py, 0]).set_z_index(-1)
                )

        decay_order = list(np.random.default_rng(2026).permutation(64))

        q_axes = Axes(
            x_range=[0, 3.3, 1], y_range=[0, 68, 16], x_length=5.8, y_length=4.5,
            axis_config={"color": C_DIM, "include_numbers": True, "font_size": 20, "decimal_number_config": {"color": C_MUTED, "num_decimal_places": 0}},
            tips=True,
        ).shift(RIGHT * 2.75 + DOWN * 0.32)
        qx_lbl = MathTex(r"t / T", color=C_MUTED).scale(0.80).next_to(q_axes.x_axis.get_end(), DOWN, buff=0.18)
        qy_lbl = MathTex("N(t)", color=C_MUTED).scale(0.78).next_to(q_axes.y_axis.get_end(), LEFT, buff=0.16)
        law_tex = MathTex(r"N(t) = N_0 \cdot 2^{-\frac{t}{T}}", color=C_YELLOW).scale(0.96).next_to(q_axes, UP, buff=0.26)

        self.play(
            Create(brackets), FadeIn(chamber_lbl),
            LaggedStart(*[FadeIn(a, scale=0.6) for a in atoms], lag_ratio=0.01),
            FadeIn(atom_glows), Create(q_axes), Write(qx_lbl), Write(qy_lbl), Write(law_tex),
            run_time=2.2,
        )
        self.wait(1.6)

        decayed_count = 0

        def decay_batch(target_rem):
            nonlocal decayed_count
            target_dec = 64 - target_rem
            batch = decay_order[decayed_count:target_dec]
            decayed_count = target_dec
            anims, rings = [], []
            for k, idx in enumerate(batch):
                anims.append(atoms[idx].animate.set_color(C_DIM).scale(0.58))
                anims.append(FadeOut(atom_glows[idx]))
                if k < 5:
                    rings.append(Circle(radius=0.09, stroke_color=C_YELLOW, stroke_width=2.0, stroke_opacity=0.80).move_to(atoms[idx].get_center()))
            return anims, rings

        pt0 = Dot(q_axes.c2p(0, 64), color=C_GREEN, radius=0.08)
        self.play(FadeIn(pt0), run_time=0.6)

        geiger_counts = {1: 14, 2: 8, 3: 5}
        lbl_step = None
        for step_t, rem, tex_s in [
            (1, 32, r"t=1T \implies 64 \cdot 2^{-1} = 32"),
            (2, 16, r"t=2T \implies 64 \cdot 2^{-2} = 16"),
            (3, 8, r"t=3T \implies 64 \cdot 2^{-3} = 8"),
        ]:
            self.sfx(get_geiger_burst(geiger_counts[step_t], duration=1.8, seed=100 * step_t))
            seg = q_axes.plot(lambda t: 64 * (2 ** (-t)), x_range=[step_t - 1, step_t], color=C_YELLOW, stroke_width=3.2)
            pt = Dot(q_axes.c2p(step_t, rem), color=C_YELLOW, radius=0.08)
            new_lbl = MathTex(tex_s, color=C_TEXT).scale(0.86).to_edge(DOWN, buff=0.38)
            d_anims, s_rings = decay_batch(rem)
            for sr in s_rings:
                self.add(sr)
            r_anims = [FadeOut(sr, scale=3.8) for sr in s_rings]
            if lbl_step is None:
                lbl_step = new_lbl
                self.play(*d_anims, *r_anims, Create(seg), FadeIn(pt), Write(lbl_step), run_time=2.0)
            else:
                self.play(*d_anims, *r_anims, Create(seg), FadeIn(pt), Transform(lbl_step, new_lbl), run_time=2.0)
            for sr in s_rings:
                self.remove(sr)
            self.wait(1.6)

        # ۳۰ مسیر برداری مونت‌کارلو + باند ۱-سیگما
        mc_rng = np.random.default_rng(77)
        t_grid = np.linspace(0.0, 3.15, 72)
        lam = math.log(2.0)
        p_surv = 2.0 ** (-t_grid)
        mean_n = 64.0 * p_surv
        std_n = np.sqrt(64.0 * p_surv * (1.0 - p_surv))
        upper_pts = [q_axes.c2p(t, min(64.0, m + s)) for t, m, s in zip(t_grid, mean_n, std_n)]
        lower_pts = [q_axes.c2p(t, max(0.0, m - s)) for t, m, s in zip(reversed(t_grid), reversed(mean_n), reversed(std_n))]
        sigma_band = Polygon(*upper_pts, *lower_pts, stroke_width=0, fill_color=C_YELLOW, fill_opacity=0.12).set_z_index(-2)

        mc_paths = VGroup()
        for _ in range(30):
            dt_arr = mc_rng.exponential(scale=1.0 / lam, size=64)
            rem_c = np.sum(dt_arr[:, None] > t_grid[None, :], axis=0)
            path = VMobject(stroke_color=C_GREEN, stroke_width=1.1, stroke_opacity=0.16)
            path.set_points_as_corners([q_axes.c2p(t, float(n)) for t, n in zip(t_grid, rem_c)])
            path.set_z_index(-1)
            mc_paths.add(path)

        self.sfx(get_velvet_whoosh(1.5, bright=True))
        self.play(FadeOut(lbl_step), FadeIn(sigma_band), LaggedStart(*[Create(p) for p in mc_paths], lag_ratio=0.04), run_time=2.4)
        self.wait(2.8)
        self.play(mc_paths.animate.set_stroke(opacity=0.07), run_time=0.7)

        wrong_line = DashedLine(q_axes.c2p(0, 64), q_axes.c2p(1, 32), color=C_RED, stroke_width=2.0)
        wrong_dot = Dot(q_axes.c2p(0.5, 48), color=C_RED, radius=0.085)
        wrong_txt = MathTex(r"75\%", color=C_RED).scale(0.76).next_to(wrong_dot, UR, buff=0.14)
        wrong_x = Cross(wrong_txt, stroke_color=C_RED, stroke_width=2.5)

        self.play(Create(wrong_line), FadeIn(wrong_dot), Write(wrong_txt), run_time=1.3)
        self.wait(1.8)
        self.sfx(get_soft_thud())
        self.play(Create(wrong_x), run_time=0.8)
        self.wait(1.3)

        true_pos = q_axes.c2p(0.5, 64.0 / math.sqrt(2.0))
        true_orb = make_glow_orb(C_PURPLE, diameter=0.46, max_alpha=0.84).move_to(true_pos)
        true_drop = DashedLine(q_axes.c2p(0.5, 0), true_pos, color=C_PURPLE, stroke_width=1.5)
        true_eq = MathTex(
            r"t = \frac{1}{2}T \implies N_0 \cdot 2^{-\frac{1}{2}} = \frac{N_0}{\sqrt{2}} \approx 70.7\%",
            color=C_PURPLE,
        ).scale(0.84).to_edge(DOWN, buff=0.20)

        self.sfx(get_discovery_chime("purple"))
        self.play(Create(true_drop), FadeIn(true_orb), Flash(true_pos, color=C_PURPLE), Write(true_eq), run_time=2.0)
        self.wait(4.2)

        self.clear_foreground(run_time=0.9)


# ==============================================================================
# فصل ۱۰: منظومه کامل توان و رادیکال + فینال سه‌بعدی 2^{it}
# ==============================================================================
class Scene10GrandSynthesis3D(Studio3DScene):
    def construct(self):
        whisper = make_chapter_whisper("یک قانون برای تمام جهان", C_YELLOW)
        self.add_fixed_in_frame_mobjects(whisper)
        self.play(FadeIn(whisper, shift=DOWN * 0.12), run_time=0.8)

        core_aura = make_soft_aura(C_AMBER, width=5.6, height=2.2, max_alpha=0.22).move_to(ORIGIN)
        core_tex = MathTex(r"a^{x + y} = a^x \cdot a^y", color=C_YELLOW).scale(1.28).move_to(ORIGIN)
        core_ring = RoundedRectangle(
            width=4.1, height=1.22, corner_radius=0.61, stroke_color=C_HAIR, stroke_width=1.4, fill_opacity=0
        ).move_to(ORIGIN)

        self.sfx(get_chord_swell("warm_d", 2.4))
        self.play(Write(core_tex), Create(core_aura), run_time=1.4)
        self.wait(2.0)

        # ۸ شاخه کامل (۴ قانون کلیدی توان در چپ + ۴ قانون کلیدی رادیکال در راست!)
        branches = [
            (r"a^0 = 1", C_GREEN, [-4.35, 2.65, 0]),
            (r"a^{-n} = \frac{1}{a^n}", C_RED, [-4.75, 0.92, 0]),
            (r"\frac{a^m}{a^n} = a^{m-n}", C_BLUE, [-4.75, -0.92, 0]),
            (r"(a^m)^n = a^{mn}", C_PURPLE, [-4.35, -2.65, 0]),
            (r"\sqrt[n]{a^m} = a^{\frac{m}{n}}", C_YELLOW, [4.35, 2.65, 0]),
            (r"\sqrt[n]{ab} = \sqrt[n]{a}\sqrt[n]{b}", C_GREEN, [4.75, 0.92, 0]),
            (r"\sqrt[m]{\sqrt[n]{a}} = \sqrt[mn]{a}", C_PURPLE, [4.75, -0.92, 0]),
            (r"\sqrt[2k]{a^{2k}} = |a|", C_AMBER, [4.35, -2.65, 0]),
        ]
        branch_pitches = [440, 494, 554, 587, 659, 740, 830, 880]

        for b_i, (tex_s, col, pos) in enumerate(branches):
            self.sfx(get_soft_tick(branch_pitches[b_i]), offset=0.1)
            node = MathTex(tex_s, color=col).scale(0.86)
            if node.height > 1.15:
                node.scale_to_fit_height(1.15)
            if node.width > 3.55:
                node.scale_to_fit_width(3.55)
            node.move_to(pos)
            p_start = core_ring.get_left() if pos[0] < 0 else core_ring.get_right()
            p_end = node.get_right() + RIGHT * 0.22 if pos[0] < 0 else node.get_left() + LEFT * 0.22
            filament = Line(p_start, p_end, stroke_color=C_HAIR, stroke_width=1.3)
            end_dot = Dot(p_end, radius=0.042, color=col)
            self.play(Create(filament), FadeIn(end_dot), Write(node), run_time=0.95)
            self.wait(0.95)

        self.play(Indicate(core_tex, color=C_TEXT, scale_factor=1.06), run_time=1.3)
        self.wait(3.8)
        self.clear_all_3d(fixed_list=[whisper], run_time=0.95)

        # --- تیزر اپیزود بعدی: مارپیچ سه‌بعدی 2^{it} ---
        teaser_q = fa_text("اما یک معمای بزرگ‌تر هنوز باقی مانده...", size=28, color=C_MUTED).to_edge(UP, buff=0.6)
        imag_short = MathTex(r"2^i = \; ?", color=C_PURPLE).scale(1.95).move_to(UP * 0.2)
        phase_wheel = ImageMobject(create_complex_phase_wheel_rgba(size=420)).scale_to_fit_width(3.3).move_to(DOWN * 1.65)

        self.add_fixed_in_frame_mobjects(teaser_q, imag_short)
        self.play(FadeIn(teaser_q, shift=DOWN * 0.16), run_time=1.1)
        self.wait(1.4)
        self.sfx(get_chord_swell("mystery_am", 2.6))
        self.play(Write(imag_short), FadeIn(phase_wheel, scale=0.85), run_time=1.6)
        self.wait(2.2)

        self.play(FadeOut(imag_short), FadeOut(phase_wheel), run_time=0.9)
        self.remove_fixed_in_frame_mobjects(imag_short)

        imag_exp = MathTex(r"2^{i t} = \cos(t \ln 2) + i\sin(t \ln 2)", color=C_PURPLE).scale(0.95).next_to(
            teaser_q, DOWN, buff=0.28
        )
        self.add_fixed_in_frame_mobjects(imag_exp)
        self.play(Write(imag_exp), run_time=1.3)

        self.move_camera(phi=68 * DEGREES, theta=-48 * DEGREES, run_time=1.8)

        axes3d = ThreeDAxes(
            x_range=[-4.5, 4.5, 1.5], y_range=[-2.0, 2.0, 1], z_range=[-2.0, 2.0, 1],
            x_length=7.5, y_length=3.6, z_length=3.6,
            axis_config={"color": C_DIM, "stroke_width": 1.5},
        ).shift(DOWN * 0.35)

        ln2 = math.log(2.0)
        t_max = 2.0 * math.pi / ln2

        helix = ParametricFunction(
            lambda t: axes3d.c2p(-3.5 + 7.0 * (t / t_max), 1.35 * math.cos(t * ln2), 1.35 * math.sin(t * ln2)),
            t_range=[0.0, t_max, 0.05], color=C_PURPLE, stroke_width=5.2,
        )
        end_dot = Dot3D(point=axes3d.c2p(3.5, 1.35, 0.0), radius=0.10, color=C_YELLOW)

        hint_fa = fa_text("وقتی توان موهومی شود، فضا دیگر کش نمی‌آید... می‌چرخد!", size=24, color=C_TEXT).to_edge(
            DOWN, buff=0.38
        )
        self.add_fixed_in_frame_mobjects(hint_fa)

        self.play(Create(axes3d), run_time=1.2)
        self.sfx(get_chord_swell("cosmic_f", 3.4))
        self.play(Create(helix), Write(hint_fa), run_time=3.2, rate_func=smooth)
        self.play(FadeIn(end_dot), run_time=0.6)
        self.wait(1.8)

        self.sfx(get_velvet_whoosh(2.0, bright=True))
        self.sfx(get_discovery_chime("purple"), offset=2.1)
        self.move_camera(phi=90 * DEGREES, theta=0 * DEGREES, run_time=2.8, rate_func=smooth)
        self.wait(2.4)

        outro = fa_text("در اپیزود بعدی این راز را باز می‌کنیم", size=24, color=C_YELLOW).to_edge(DOWN, buff=0.38)
        self.play(FadeOut(hint_fa), run_time=0.6)
        self.remove_fixed_in_frame_mobjects(hint_fa)
        self.add_fixed_in_frame_mobjects(outro)
        self.play(Write(outro), run_time=1.1)
        self.wait(4.2)

        self.clear_all_3d(fixed_list=[teaser_q, imag_exp, outro], run_time=1.0)
