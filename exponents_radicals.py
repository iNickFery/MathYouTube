import math
import numpy as np
from manim import *

from vfx_engine import (
    create_anamorphic_flare_rgba,
    create_complex_phase_wheel_rgba,
    create_glow_orb_rgba,
    create_radiation_ring_rgba,
    create_soft_aura_rgba,
)
from sci_plots import render_monte_carlo_decay_plot

# ==============================================================================
# پالت رنگی مدرن، مینیمال، گرم و خنثی روی پس‌زمینه مشکی خالص (#000000)
# (زرد طلایی، سفید گرم، قرمز مرجانی، سبز مدرن، بنفش نرم، خاکستری خنثی + کمی آبی)
# ==============================================================================
BG_COLOR = "#000000"    # مشکی خالص
C_SURFACE = "#111113"   # خاکستری بسیار تیره و خنثی (سطح کارت‌ها و برچسب‌ها)
C_BORDER = "#27272A"    # حاشیه مویی و خنثی (استایل مینیمال مدرن)
C_TEXT = "#FAF8F5"      # سفید گرم (Warm Off-White)
C_MUTED = "#A8A29E"     # خاکستری گرم خنثی (محورها و متون فرعی)
C_DIM = "#57534E"       # خاکستری تیره خنثی (عناصر غیرفعال)

C_YELLOW = "#FACC15"    # زرد گرم مدرن (رنگ اصلی تاکید)
C_AMBER = "#F59E0B"     # طلایی کهربایی (مکمل گرم زرد)
C_RED = "#F25F5C"       # قرمز مرجانی گرم (توان منفی و هشدارها)
C_GREEN = "#4ADE80"     # سبز مدرن و متعادل (توان صفر، رادیکال، اتم‌های زنده)
C_PURPLE = "#C084FC"    # بنفش لطیف مدرن (توان گنگ، مکعب، مارپیچ مختلط)
C_BLUE = "#60A5FA"      # کمی آبی ملایم (استفاده محدود و حساب‌شده برای کنتراست)

PERSIAN_FONT = "Vazirmatn"


def fa_text(
    content: str,
    size: int = 34,
    color=C_TEXT,
    weight: str = "NORMAL",
    max_width: float = 12.6,
) -> Text:
    """متن فارسی مدرن با فونت وزیرمتن و محافظ خودکار جلوگیری از بیرون‌زدگی از کادر"""
    txt = Text(content, font=PERSIAN_FONT, font_size=size, color=color, weight=weight)
    if txt.width > max_width:
        txt.scale_to_fit_width(max_width)
    return txt


def make_badge(title_fa: str, accent_color=C_YELLOW) -> VGroup:
    """
    برچسب مینیمال مدرن (سبک Linear / Apple):
    پس‌زمینه خنثی تیره + کادر مویی + یک نقطه رنگی ظریف در سمت راست متن فارسی.
    """
    txt = fa_text(title_fa, size=22, color=C_TEXT, weight="MEDIUM", max_width=10.6)
    dot = Dot(radius=0.068, color=accent_color)
    content = VGroup(txt, dot).arrange(RIGHT, buff=0.22)
    pill = RoundedRectangle(
        width=content.width + 0.62,
        height=content.height + 0.34,
        corner_radius=0.22,
        stroke_color=C_BORDER,
        stroke_width=1.4,
        fill_color=C_SURFACE,
        fill_opacity=0.95,
    )
    content.move_to(pill.get_center())
    return VGroup(pill, content)


def make_card(
    formula_tex: str,
    subtitle_fa: str,
    accent_color=C_YELLOW,
    width: float = 5.6,
    height: float = 1.65,
    formula_scale: float = 1.05,
    sub_size: int = 20,
) -> VGroup:
    """
    کارت مینیمال مدرن:
    بدنه خنثی (#111113) با کادر مویی خاکستری و نوار باریک رنگی در لبه بالا برای هویت تمیز و غیرشلوغ.
    """
    card = RoundedRectangle(
        width=width,
        height=height,
        corner_radius=0.18,
        stroke_color=C_BORDER,
        stroke_width=1.5,
        fill_color=C_SURFACE,
        fill_opacity=0.96,
    )
    accent_bar = RoundedRectangle(
        width=min(width * 0.28, 1.8),
        height=0.055,
        corner_radius=0.025,
        stroke_width=0,
        fill_color=accent_color,
        fill_opacity=0.95,
    ).move_to(card.get_top() + DOWN * 0.14)

    formula = MathTex(formula_tex, color=C_TEXT).scale(formula_scale)
    if formula.width > width - 0.55:
        formula.scale_to_fit_width(width - 0.55)
    formula.move_to(card.get_center() + UP * (height * 0.12))

    sub = fa_text(subtitle_fa, size=sub_size, color=accent_color, max_width=width - 0.5)
    sub.move_to(card.get_center() + DOWN * (height * 0.31))
    return VGroup(card, accent_bar, formula, sub)


def make_glow_orb(color_hex: str, diameter: float = 0.52, max_alpha: float = 0.78) -> ImageMobject:
    """نقطه نوری مینیمال و تمیز از موتور VFX"""
    orb = ImageMobject(create_glow_orb_rgba(color_hex, size=192, max_alpha=max_alpha))
    orb.set_width(diameter)
    return orb


def make_soft_aura(color_hex: str, width: float = 6.2, height: float = 2.5, max_alpha: float = 0.22) -> ImageMobject:
    """هاله نوری بسیار ملایم و کنترل‌شده پشت عناصر کلیدی"""
    aura = ImageMobject(create_soft_aura_rgba(color_hex, width=384, height=192, max_alpha=max_alpha))
    aura.stretch_to_fit_width(width)
    aura.stretch_to_fit_height(height)
    aura.set_z_index(-5)
    return aura


def make_anamorphic_flare(color_hex: str, width: float = 9.2, height: float = 0.65) -> ImageMobject:
    """خط نوری افقی ظریف برای تیتراژ"""
    flare = ImageMobject(create_anamorphic_flare_rgba(color_hex, width=768, height=96, max_alpha=0.68))
    flare.stretch_to_fit_width(width)
    flare.stretch_to_fit_height(height)
    flare.set_z_index(-2)
    return flare


class StudioScene(MovingCameraScene):
    """کلاس پایه دو‌بعدی مینیمال با دوربین متحرک و پس‌زمینه مشکی خالص"""

    def setup(self):
        super().setup()
        self.camera.background_color = BG_COLOR
        self.camera.frame.save_state()

    def clear_foreground(self, run_time=0.9):
        if self.mobjects:
            self.play(*[FadeOut(m, shift=DOWN * 0.16) for m in self.mobjects], run_time=run_time)


class Studio3DScene(ThreeDScene):
    """کلاس پایه سه‌بعدی واقعی با دوربین چرخان و پس‌زمینه مشکی خالص"""

    def setup(self):
        super().setup()
        self.camera.background_color = BG_COLOR
        self.set_camera_orientation(phi=0 * DEGREES, theta=-90 * DEGREES)

    def clear_all_3d(self, fixed_list=None, run_time=0.9):
        if self.mobjects:
            self.play(*[FadeOut(m) for m in list(self.mobjects)], run_time=run_time)
        if fixed_list:
            for fm in fixed_list:
                self.remove_fixed_in_frame_mobjects(fm)


# ==============================================================================
# فصل ۱: معمای ضربِ غیرممکن (مینیمال مدرن با پالت گرم و خنثی)
# ==============================================================================
class Scene1TheParadox(StudioScene):
    def construct(self):
        eq_simple = MathTex(r"2^3", r"=", r"2 \times 2 \times 2", r"=", r"8").scale(1.55)
        eq_simple[0].set_color(C_YELLOW)
        eq_simple[1].set_color(C_MUTED)
        eq_simple[2].set_color(C_TEXT)
        eq_simple[3].set_color(C_MUTED)
        eq_simple[4].set_color(C_AMBER)

        self.play(Write(eq_simple[0]), run_time=1.3)
        self.wait(1.8)
        self.play(Write(eq_simple[1:]), run_time=1.8)
        self.wait(3.2)

        self.play(eq_simple.animate.scale(0.74).to_edge(UP, buff=0.65), run_time=1.1)

        def make_minimal_node(label_str, pos, accent_color=C_YELLOW):
            aura = make_glow_orb(accent_color, diameter=1.05, max_alpha=0.28).move_to(pos)
            c = Circle(radius=0.38, stroke_color=accent_color, stroke_width=2.0, fill_color=C_SURFACE, fill_opacity=0.96).move_to(pos)
            t = MathTex(label_str, color=C_TEXT).scale(0.9).move_to(pos)
            return Group(aura, c, t)

        n1 = make_minimal_node("1", LEFT * 4.5 + DOWN * 0.15, C_MUTED)
        n2 = make_minimal_node("2", LEFT * 1.5 + DOWN * 0.15, C_TEXT)
        n4 = make_minimal_node("4", RIGHT * 1.5 + DOWN * 0.15, C_YELLOW)
        n8 = make_minimal_node("8", RIGHT * 4.5 + DOWN * 0.15, C_AMBER)

        a1 = CurvedArrow(n1[1].get_top() + UP * 0.14, n2[1].get_top() + UP * 0.14, angle=-0.52, color=C_MUTED, stroke_width=2.2)
        a2 = CurvedArrow(n2[1].get_top() + UP * 0.14, n4[1].get_top() + UP * 0.14, angle=-0.52, color=C_YELLOW, stroke_width=2.2)
        a3 = CurvedArrow(n4[1].get_top() + UP * 0.14, n8[1].get_top() + UP * 0.14, angle=-0.52, color=C_AMBER, stroke_width=2.2)

        l1 = MathTex(r"\times 2", color=C_MUTED).scale(0.84).next_to(a1, UP, buff=0.14)
        l2 = MathTex(r"\times 2", color=C_YELLOW).scale(0.84).next_to(a2, UP, buff=0.14)
        l3 = MathTex(r"\times 2", color=C_AMBER).scale(0.84).next_to(a3, UP, buff=0.14)

        self.play(FadeIn(n1, scale=0.88), run_time=0.9)
        self.play(Create(a1), Write(l1), FadeIn(n2, scale=0.88), run_time=1.2)
        self.play(Create(a2), Write(l2), FadeIn(n4, scale=0.88), run_time=1.2)
        self.play(Create(a3), Write(l3), FadeIn(n8, scale=0.88), run_time=1.2)
        self.wait(2.8)

        naive_def = fa_text("تعریف مدرسه: عدد را به تعداد توان در خودش ضرب کن", size=27, color=C_MUTED).to_edge(
            DOWN, buff=0.75
        )
        self.play(FadeIn(naive_def, shift=UP * 0.18), run_time=1.0)
        self.wait(3.8)

        self.play(
            FadeOut(Group(eq_simple, n1, n2, n4, n8, a1, a2, a3, l1, l2, l3), shift=UP * 0.25),
            naive_def.animate.to_edge(UP, buff=0.65).set_color(C_TEXT),
            run_time=1.2,
        )

        mystery_cards = VGroup()
        items = [
            (r"2^0", "صفر بار ضرب؟", C_GREEN),
            (r"2^{-3}", "منفی سه بار ضرب؟", C_RED),
            (r"2^{\frac{1}{2}}", "نصف بار ضرب؟", C_YELLOW),
            (r"2^{\sqrt{2}}", "ضرب به تعداد عددی گنگ؟", C_PURPLE),
        ]
        for tex_s, fa_s, col in items:
            mystery_cards.add(make_card(tex_s, fa_s, col, width=5.6, height=1.85))
        mystery_cards.arrange_in_grid(rows=2, cols=2, buff=0.52).shift(DOWN * 0.35)

        for card in mystery_cards:
            self.play(FadeIn(card, shift=UP * 0.15), run_time=1.15)
            self.wait(2.4)

        self.wait(3.0)

        strike = Line(
            naive_def.get_left() + LEFT * 0.25,
            naive_def.get_right() + RIGHT * 0.25,
            stroke_color=C_RED,
            stroke_width=4.2,
        )
        self.play(Create(strike), run_time=1.0)
        self.wait(2.8)

        purple_aura = make_soft_aura(C_PURPLE, width=7.8, height=3.2, max_alpha=0.24).move_to(UP * 0.4)
        self.play(
            FadeOut(naive_def),
            FadeOut(strike),
            FadeOut(mystery_cards[0]),
            FadeOut(mystery_cards[1]),
            FadeOut(mystery_cards[2]),
            mystery_cards[3].animate.move_to(UP * 0.4).scale(1.16),
            FadeIn(purple_aura),
            run_time=1.4,
        )
        self.play(Indicate(mystery_cards[3][2], color=C_YELLOW, scale_factor=1.08), run_time=1.3)
        self.wait(3.2)

        self.play(FadeOut(mystery_cards[3], scale=0.9), FadeOut(purple_aura), run_time=0.9)

        # تیتراژ مینیمال با خط نوری طلایی گرم
        ep_title = fa_text("معنای واقعی توان و رادیکال", size=54, color=C_TEXT, weight="BOLD").shift(UP * 0.85)
        ep_sub = fa_text("از ضربِ ساده تا کش آمدنِ پیوسته فضا", size=29, color=C_MUTED).next_to(ep_title, DOWN, buff=0.45)
        flare = make_anamorphic_flare(C_YELLOW, width=9.4, height=0.68).next_to(ep_sub, DOWN, buff=0.26)
        tagline = fa_text("بدون حفظ کردن حتی یک فرمول!", size=25, color=C_YELLOW).next_to(flare, DOWN, buff=0.28)

        self.play(FadeIn(ep_title, shift=DOWN * 0.25), run_time=1.3)
        self.play(FadeIn(ep_sub, shift=UP * 0.18), FadeIn(flare, scale=0.8), run_time=1.2)
        self.play(FadeIn(tagline, shift=UP * 0.18), run_time=1.1)
        self.wait(4.5)

        self.clear_foreground(run_time=1.0)


# ==============================================================================
# فصل ۲: جادوی کش آمدن فضا و قانون مادر توان‌ها (زرد طلایی + سفید گرم + سبز)
# ==============================================================================
class Scene2SpaceScaling(StudioScene):
    def construct(self):
        badge = make_badge("فصل اول: توان یعنی کش آمدن فضا", C_YELLOW).to_edge(UP, buff=0.42)
        self.play(FadeIn(badge, shift=DOWN * 0.18), run_time=0.9)

        num_line = NumberLine(
            x_range=[0, 9, 1],
            length=11.2,
            color=C_DIM,
            include_numbers=True,
            font_size=26,
            include_tip=True,
            decimal_number_config={"color": C_MUTED, "num_decimal_places": 0},
        ).shift(DOWN * 0.55)

        self.play(Create(num_line), run_time=1.6)
        self.wait(2.2)

        scale_t = ValueTracker(1.0)
        tip_orb = make_glow_orb(C_YELLOW, diameter=0.56, max_alpha=0.82)
        tip_orb.add_updater(lambda m: m.move_to(num_line.n2p(scale_t.get_value()) + UP * 0.45))

        def get_stretch_bar():
            val = scale_t.get_value()
            p0 = num_line.n2p(0)
            p1 = num_line.n2p(val)
            bar_glow = Line(p0 + UP * 0.45, p1 + UP * 0.45, stroke_color=C_YELLOW, stroke_width=14, stroke_opacity=0.14)
            bar = Line(p0 + UP * 0.45, p1 + UP * 0.45, stroke_color=C_YELLOW, stroke_width=5.5)
            drop = DashedLine(p1 + UP * 0.45, p1, color=C_MUTED, stroke_width=1.5)
            ticks = VGroup()
            for k in range(1, 5):
                pk = num_line.n2p(val * k / 4.0)
                ticks.add(Line(pk + UP * 0.36, pk + UP * 0.54, stroke_color=C_TEXT, stroke_width=1.6, stroke_opacity=0.7))
            return VGroup(bar_glow, bar, ticks, drop)

        stretch_visual = always_redraw(get_stretch_bar)

        readout_label = fa_text("طولِ نوار واحد:", size=25, color=C_MUTED)
        readout_val = DecimalNumber(1.00, num_decimal_places=2, color=C_YELLOW, font_size=40)
        readout_val.add_updater(lambda d: d.set_value(scale_t.get_value()))
        readout_group = VGroup(readout_val, readout_label).arrange(RIGHT, buff=0.35).shift(UP * 1.95)

        step_tag = MathTex(r"2^0 = 1", color=C_GREEN).scale(1.22).shift(UP * 1.05)

        self.play(FadeIn(stretch_visual), FadeIn(tip_orb), FadeIn(readout_group), Write(step_tag), run_time=1.3)
        self.wait(3.2)

        for target_v, tex_s, col, rt, pause in [
            (2.0, r"2^1 = 2", C_TEXT, 2.4, 3.0),
            (4.0, r"2^2 = 4", C_YELLOW, 2.4, 3.0),
            (8.0, r"2^3 = 8", C_AMBER, 2.6, 3.8),
        ]:
            new_step = MathTex(tex_s, color=col).scale(1.22).move_to(step_tag)
            self.play(scale_t.animate.set_value(target_v), Transform(step_tag, new_step), run_time=rt, rate_func=smooth)
            self.wait(pause)

        readout_val.clear_updaters()
        tip_orb.clear_updaters()
        self.play(FadeOut(Group(stretch_visual, tip_orb, readout_group, step_tag, num_line)), run_time=1.0)

        # دو دنیای موازی: جمع (سفید گرم/کمی آبی) و ضرب (زرد طلایی)
        top_title = fa_text("دنیای توان‌ها (جمع کردن گام‌ها)", size=25, color=C_TEXT).shift(UP * 2.15)
        exp_line = NumberLine(
            x_range=[0, 5, 1],
            length=10.0,
            color=C_MUTED,
            include_numbers=True,
            font_size=26,
            decimal_number_config={"color": C_TEXT, "num_decimal_places": 0},
        ).shift(UP * 1.2)

        bot_title = fa_text("دنیای فضا (ضرب کردن مقیاس‌ها)", size=25, color=C_YELLOW).shift(DOWN * 0.45)
        val_line = Line(LEFT * 5.0, RIGHT * 5.0, color=C_AMBER, stroke_width=2.0).shift(DOWN * 1.45)
        val_ticks = VGroup()
        for i, v_str in enumerate(["1", "2", "4", "8", "16", "32"]):
            px = -5.0 + i * 2.0
            tick = Line([px, -1.56, 0], [px, -1.34, 0], color=C_AMBER, stroke_width=2.0)
            lbl = MathTex(v_str, color=C_YELLOW).scale(0.84).move_to([px, -1.92, 0])
            val_ticks.add(VGroup(tick, lbl))

        self.play(FadeIn(top_title), Create(exp_line), run_time=1.4)
        self.play(FadeIn(bot_title), Create(val_line), FadeIn(val_ticks), run_time=1.4)
        self.wait(3.0)

        # گام اول: کمی آبی ملایم | گام دوم: سبز مدرن
        arc_top_1 = CurvedArrow(exp_line.n2p(0) + UP * 0.15, exp_line.n2p(2) + UP * 0.15, angle=-0.48, color=C_BLUE, stroke_width=2.4)
        lbl_top_1 = MathTex("+2", color=C_BLUE).scale(0.88).next_to(arc_top_1, UP, buff=0.1)
        arc_top_2 = CurvedArrow(exp_line.n2p(2) + UP * 0.15, exp_line.n2p(5) + UP * 0.15, angle=-0.40, color=C_GREEN, stroke_width=2.4)
        lbl_top_2 = MathTex("+3", color=C_GREEN).scale(0.88).next_to(arc_top_2, UP, buff=0.1)

        arc_bot_1 = CurvedArrow([-5.0, -1.3, 0], [-1.0, -1.3, 0], angle=-0.48, color=C_BLUE, stroke_width=2.4)
        lbl_bot_1 = MathTex(r"\times 2^2", color=C_BLUE).scale(0.88).next_to(arc_bot_1, UP, buff=0.1)
        arc_bot_2 = CurvedArrow([-1.0, -1.3, 0], [5.0, -1.3, 0], angle=-0.38, color=C_GREEN, stroke_width=2.4)
        lbl_bot_2 = MathTex(r"\times 2^3", color=C_GREEN).scale(0.88).next_to(arc_bot_2, UP, buff=0.1)

        self.play(Create(arc_top_1), Write(lbl_top_1), Create(arc_bot_1), Write(lbl_bot_1), run_time=1.7)
        self.wait(3.0)
        self.play(Create(arc_top_2), Write(lbl_top_2), Create(arc_bot_2), Write(lbl_bot_2), run_time=1.8)
        self.wait(3.5)

        golden_card = make_card(
            r"a^{x + y} = a^x \cdot a^y",
            "قانون مادر: جمع در دنیای توان‌ها = ضرب در دنیای فضا",
            C_YELLOW,
            width=8.8,
            height=1.72,
        ).to_edge(DOWN, buff=0.35)
        gold_aura = make_soft_aura(C_AMBER, width=9.6, height=2.6, max_alpha=0.22).move_to(golden_card)

        self.play(
            FadeOut(VGroup(val_ticks, val_line, bot_title, arc_bot_1, lbl_bot_1, arc_bot_2, lbl_bot_2)),
            run_time=0.9,
        )
        self.play(FadeIn(gold_aura), FadeIn(golden_card, shift=UP * 0.25), run_time=1.2)
        self.play(Indicate(golden_card[2], color=C_YELLOW, scale_factor=1.08), run_time=1.4)
        self.wait(5.2)

        self.clear_foreground(run_time=0.9)


# ==============================================================================
# فصل ۳: به عقب برگرداندن زمان (قرمز مرجانی + سبز + زرد + زوم مینیمال دوربین)
# ==============================================================================
class Scene3RewindingTime(StudioScene):
    def construct(self):
        badge = make_badge("فصل دوم: به عقب برگرداندن زمان", C_RED).to_edge(UP, buff=0.42)
        self.play(FadeIn(badge, shift=DOWN * 0.18), run_time=0.9)

        exps = [r"2^3", r"2^2", r"2^1", r"2^0", r"2^{-1}", r"2^{-2}", r"2^{-3}"]
        vals = [r"8", r"4", r"2", r"1", r"\frac{1}{2}", r"\frac{1}{4}", r"\frac{1}{8}"]
        xs = [-5.4, -3.6, -1.8, 0.0, 1.8, 3.6, 5.4]

        exp_mobs = VGroup()
        val_mobs = VGroup()
        for i, (e_s, v_s, x) in enumerate(zip(exps, vals, xs)):
            col = C_YELLOW if i < 3 else (C_GREEN if i == 3 else C_RED)
            exp_mobs.add(MathTex(e_s, color=col).scale(1.12).move_to([x, 1.35, 0]))
            val_mobs.add(MathTex(v_s, color=C_TEXT).scale(1.0).move_to([x, 0.45, 0]))

        self.play(
            LaggedStart(*[FadeIn(exp_mobs[i], shift=DOWN * 0.18) for i in range(3)], lag_ratio=0.3),
            LaggedStart(*[FadeIn(val_mobs[i], shift=UP * 0.18) for i in range(3)], lag_ratio=0.3),
            run_time=1.9,
        )
        self.wait(2.8)

        arrows = VGroup()
        div_lbls = VGroup()
        for i in range(6):
            arc = CurvedArrow(
                exp_mobs[i].get_top() + UP * 0.1,
                exp_mobs[i + 1].get_top() + UP * 0.1,
                angle=-0.82,
                color=C_MUTED,
                tip_length=0.15,
                stroke_width=1.8,
            )
            lbl = MathTex(r"\div 2", color=C_MUTED).scale(0.70).next_to(arc, UP, buff=0.08)
            arrows.add(arc)
            div_lbls.add(lbl)

        self.play(Create(arrows[0]), FadeIn(div_lbls[0]), run_time=0.9)
        self.play(Create(arrows[1]), FadeIn(div_lbls[1]), run_time=0.9)
        self.wait(2.5)

        self.play(Create(arrows[2]), FadeIn(div_lbls[2]), run_time=1.0)
        self.play(Write(exp_mobs[3]), Write(val_mobs[3]), run_time=1.0)
        zero_rect = SurroundingRectangle(VGroup(exp_mobs[3], val_mobs[3]), color=C_GREEN, buff=0.2, corner_radius=0.14, stroke_width=1.8)
        self.play(Create(zero_rect), run_time=0.8)

        zero_note = fa_text("صفر بار کشش = طولِ واحد دست‌نخورده (یک) باقی می‌ماند!", size=24, color=C_GREEN).shift(
            DOWN * 0.85
        )
        self.play(FadeIn(zero_note, shift=UP * 0.18), run_time=1.0)
        self.wait(4.2)

        zero_proof = MathTex(r"a^x \cdot a^0 = a^{x+0} = a^x \implies a^0 = 1", color=C_TEXT).scale(0.95).shift(
            DOWN * 1.75
        )
        self.play(Write(zero_proof), run_time=1.8)
        self.wait(3.8)
        self.play(FadeOut(zero_note), FadeOut(zero_proof), run_time=0.8)

        for i in [3, 4, 5]:
            self.play(Create(arrows[i]), FadeIn(div_lbls[i]), run_time=0.9)
            self.play(Write(exp_mobs[i + 1]), Write(val_mobs[i + 1]), run_time=0.9)
            self.wait(1.1)

        neg_rect = SurroundingRectangle(
            VGroup(exp_mobs[4], exp_mobs[5], exp_mobs[6], val_mobs[4], val_mobs[5], val_mobs[6]),
            color=C_RED,
            buff=0.22,
            corner_radius=0.14,
            stroke_width=1.8,
        )
        self.play(Create(neg_rect), run_time=0.9)
        self.wait(3.2)

        self.play(FadeOut(VGroup(exp_mobs, val_mobs, arrows, div_lbls, zero_rect, neg_rect)), run_time=0.9)

        nl = NumberLine(
            x_range=[-1, 4, 1],
            length=11.0,
            color=C_DIM,
            include_numbers=True,
            font_size=26,
            include_tip=True,
            decimal_number_config={"color": C_MUTED, "num_decimal_places": 0},
        ).shift(DOWN * 0.45)

        neg_zone = Line(nl.n2p(-1), nl.n2p(0), stroke_color=C_RED, stroke_width=6, stroke_opacity=0.35)
        neg_zone_lbl = fa_text("اعداد منفی (هرگز واردش نمی‌شویم!)", size=21, color=C_RED).next_to(
            neg_zone, DOWN, buff=0.58
        )

        shrink_t = ValueTracker(4.0)
        shrink_orb = make_glow_orb(C_YELLOW, diameter=0.48, max_alpha=0.82)
        shrink_orb.add_updater(lambda m: m.move_to(nl.n2p(shrink_t.get_value()) + UP * 0.35))

        def get_shrink_seg():
            v = shrink_t.get_value()
            p0 = nl.n2p(0)
            pv = nl.n2p(v)
            col = C_GREEN if v >= 1 else C_RED
            seg_glow = Line(p0 + UP * 0.35, pv + UP * 0.35, stroke_color=col, stroke_width=13, stroke_opacity=0.14)
            seg = Line(p0 + UP * 0.35, pv + UP * 0.35, stroke_color=col, stroke_width=5.5)
            return VGroup(seg_glow, seg)

        shrink_vis = always_redraw(get_shrink_seg)

        anchor_x = nl.n2p(0.45)[0]
        val_display = DecimalNumber(4.000, num_decimal_places=3, color=C_TEXT, font_size=38).move_to([anchor_x + 0.8, 1.05, 0])
        val_display.add_updater(lambda d: d.set_value(shrink_t.get_value()))
        eq_sign = MathTex("=", color=C_MUTED).scale(1.12).next_to(val_display, LEFT, buff=0.18)
        exp_badge = MathTex(r"2^2", color=C_YELLOW).scale(1.22).next_to(eq_sign, LEFT, buff=0.18)

        self.play(Create(nl), Create(neg_zone), FadeIn(neg_zone_lbl), run_time=1.3)
        self.play(FadeIn(shrink_vis), FadeIn(shrink_orb), FadeIn(exp_badge), FadeIn(eq_sign), FadeIn(val_display), run_time=1.0)
        self.wait(1.8)

        steps = [
            (2.0, r"2^1", C_YELLOW, 1.5),
            (1.0, r"2^0", C_GREEN, 1.6),
            (0.5, r"2^{-1}", C_RED, 1.7),
            (0.25, r"2^{-2}", C_RED, 1.7),
        ]
        for target_v, tex_s, col, rt in steps:
            new_b = MathTex(tex_s, color=col).scale(1.22).move_to(exp_badge)
            self.play(shrink_t.animate.set_value(target_v), Transform(exp_badge, new_b), run_time=rt)
            self.wait(1.4)

        self.play(
            self.camera.frame.animate.scale(0.55).move_to(nl.n2p(0.45) + UP * 0.25),
            run_time=2.0,
            rate_func=smooth,
        )
        new_b_neg3 = MathTex(r"2^{-3}", color=C_RED).scale(1.22).move_to(exp_badge)
        self.play(shrink_t.animate.set_value(0.125), Transform(exp_badge, new_b_neg3), run_time=1.8)
        self.wait(1.8)

        new_b_neg4 = MathTex(r"2^{-4}", color=C_RED).scale(1.22).move_to(exp_badge)
        self.play(shrink_t.animate.set_value(0.0625), Transform(exp_badge, new_b_neg4), run_time=1.8)
        self.wait(2.8)

        val_display.clear_updaters()
        shrink_orb.clear_updaters()
        self.play(Restore(self.camera.frame), run_time=1.6)
        self.play(FadeOut(Group(nl, neg_zone, neg_zone_lbl, shrink_vis, shrink_orb, exp_badge, eq_sign, val_display)), run_time=0.8)

        c1 = make_card(r"a^0 = 1 \quad (a \neq 0)", "بدون کشش: عددِ واحد ثابت می‌ماند", C_GREEN, width=5.8)
        c2 = make_card(r"a^{-n} = \frac{1}{a^n}", "توان منفی = فشرده‌سازی به سمت صفر", C_RED, width=5.8)
        cards = VGroup(c1, c2).arrange(RIGHT, buff=0.6).shift(DOWN * 0.15)
        self.play(FadeIn(cards, shift=UP * 0.22), run_time=1.2)
        self.wait(4.5)

        self.clear_foreground(run_time=0.9)


# ==============================================================================
# فصل ۴: شکستن زمان به نیم‌گام‌ها (سبز مدرن + زرد طلایی + بنفش + سفید گرم)
# ==============================================================================
class Scene4FractionalHalfSteps(StudioScene):
    def construct(self):
        badge = make_badge("فصل سوم: شکستن زمان به نیم‌گام‌ها", C_GREEN).to_edge(UP, buff=0.42)
        self.play(FadeIn(badge, shift=DOWN * 0.18), run_time=0.9)

        nl = NumberLine(
            x_range=[0, 10, 1],
            length=11.4,
            color=C_DIM,
            include_numbers=True,
            font_size=25,
            include_tip=True,
            decimal_number_config={"color": C_MUTED, "num_decimal_places": 0},
        ).shift(DOWN * 0.55)
        self.play(Create(nl), run_time=1.3)

        time_t = ValueTracker(0.0)

        slider_bg = Line(LEFT * 3.0, RIGHT * 3.0, stroke_color=C_BORDER, stroke_width=5).shift(UP * 1.95)
        slider_t0 = MathTex("t = 0", color=C_MUTED).scale(0.78).next_to(slider_bg, LEFT, buff=0.25)
        slider_t1 = MathTex("t = 1", color=C_YELLOW).scale(0.78).next_to(slider_bg, RIGHT, buff=0.25)

        bar_orb = make_glow_orb(C_GREEN, diameter=0.54, max_alpha=0.82)
        bar_orb.add_updater(lambda m: m.move_to(nl.n2p(9.0 ** time_t.get_value()) + UP * 0.42))

        def get_slider_knob():
            t = time_t.get_value()
            pos = slider_bg.point_from_proportion(t)
            fill_line = Line(slider_bg.get_start(), pos, stroke_color=C_GREEN, stroke_width=5)
            knob = Dot(pos, color=C_TEXT, radius=0.095)
            return VGroup(fill_line, knob)

        def get_exp_bar():
            t = time_t.get_value()
            val = 9.0 ** t
            p0 = nl.n2p(0)
            pv = nl.n2p(val)
            bar_glow = Line(p0 + UP * 0.42, pv + UP * 0.42, stroke_color=C_GREEN, stroke_width=14, stroke_opacity=0.14)
            bar = Line(p0 + UP * 0.42, pv + UP * 0.42, stroke_color=C_GREEN, stroke_width=5.5)
            drop = DashedLine(pv + UP * 0.42, pv, color=C_MUTED, stroke_width=1.5)
            return VGroup(bar_glow, bar, drop)

        slider_knob = always_redraw(get_slider_knob)
        exp_bar = always_redraw(get_exp_bar)

        val_num = DecimalNumber(1.00, num_decimal_places=2, color=C_YELLOW, font_size=38).shift(UP * 0.95 + RIGHT * 1.2)
        val_num.add_updater(lambda d: d.set_value(9.0 ** time_t.get_value()))
        t_num = DecimalNumber(0.00, num_decimal_places=2, color=C_GREEN, font_size=34).shift(UP * 0.95 + LEFT * 1.6)
        t_num.add_updater(lambda d: d.set_value(time_t.get_value()))
        t_lbl = MathTex("t =", color=C_MUTED).scale(0.95).next_to(t_num, LEFT, buff=0.15)
        v_lbl = MathTex(r"9^t =", color=C_MUTED).scale(1.0).next_to(val_num, LEFT, buff=0.15)

        self.play(
            Create(slider_bg),
            Write(slider_t0),
            Write(slider_t1),
            FadeIn(slider_knob),
            FadeIn(exp_bar),
            FadeIn(bar_orb),
            FadeIn(t_lbl),
            FadeIn(t_num),
            FadeIn(v_lbl),
            FadeIn(val_num),
            run_time=1.3,
        )
        self.wait(2.5)

        self.play(time_t.animate.set_value(1.0), run_time=3.0, rate_func=smooth)
        self.wait(2.8)

        self.play(time_t.animate.set_value(0.0), run_time=1.2)
        self.wait(1.2)
        self.play(time_t.animate.set_value(0.5), run_time=2.6, rate_func=smooth)

        mid_marker = Dot(nl.n2p(3), color=C_GREEN, radius=0.11)
        wrong_mid = Dot(nl.n2p(5), color=C_RED, radius=0.085)
        wrong_cross = Cross(wrong_mid, stroke_color=C_RED, stroke_width=2.6).scale(1.7)
        wrong_lbl = fa_text("میانگین جمعی (اشتباه!)", size=20, color=C_RED).next_to(wrong_mid, DOWN, buff=0.58)
        right_lbl = fa_text("نیم‌گامِ ضربی!", size=21, color=C_GREEN).next_to(mid_marker, DOWN, buff=0.58)

        self.play(FadeIn(wrong_mid), Create(wrong_cross), FadeIn(wrong_lbl), run_time=1.2)
        self.wait(2.8)
        self.play(FadeIn(mid_marker), FadeIn(right_lbl), Flash(mid_marker, color=C_GREEN), run_time=1.2)
        self.wait(3.2)

        proof_half = MathTex(
            r"9^{\frac{1}{2}} \cdot 9^{\frac{1}{2}}",
            r"=",
            r"9^{\frac{1}{2} + \frac{1}{2}}",
            r"=",
            r"9^1 = 9",
            r"\implies",
            r"9^{\frac{1}{2}} = \sqrt{9} = 3",
        ).scale(0.95).to_edge(DOWN, buff=0.55)
        proof_half[0].set_color(C_GREEN)
        proof_half[4].set_color(C_TEXT)
        proof_half[6].set_color(C_YELLOW)

        self.play(FadeOut(wrong_mid), FadeOut(wrong_cross), FadeOut(wrong_lbl), FadeOut(right_lbl), run_time=0.7)
        self.play(Write(proof_half[:5]), run_time=2.0)
        self.wait(2.4)
        self.play(Write(proof_half[5:]), run_time=1.6)
        self.wait(4.2)

        val_num.clear_updaters()
        t_num.clear_updaters()
        bar_orb.clear_updaters()
        self.play(
            FadeOut(
                Group(nl, slider_bg, slider_t0, slider_t1, slider_knob, exp_bar, bar_orb, t_lbl, t_num, v_lbl, val_num, mid_marker, proof_half)
            ),
            run_time=1.0,
        )

        # شکستن ۱ به ۸ در سه گام (رنگ‌های گرم: سفید -> سبز -> زرد -> طلایی)
        sub_h = fa_text("شکستن یک گام کامل به سه گام مساوی (ریشه سوم)", size=27, color=C_TEXT).shift(UP * 2.15)
        self.play(FadeIn(sub_h, shift=DOWN * 0.18), run_time=0.9)

        pts = [LEFT * 4.8 + UP * 0.4, LEFT * 1.6 + UP * 0.4, RIGHT * 1.6 + UP * 0.4, RIGHT * 4.8 + UP * 0.4]
        track = Line(pts[0], pts[-1], color=C_BORDER, stroke_width=2.5)
        dots = VGroup(*[Dot(p, color=col, radius=0.10) for p, col in zip(pts, [C_MUTED, C_GREEN, C_YELLOW, C_AMBER])])
        val_tags = VGroup(
            MathTex("1", color=C_MUTED).next_to(dots[0], DOWN, buff=0.25),
            MathTex("2", color=C_GREEN).next_to(dots[1], DOWN, buff=0.25),
            MathTex("4", color=C_YELLOW).next_to(dots[2], DOWN, buff=0.25),
            MathTex("8", color=C_AMBER).next_to(dots[3], DOWN, buff=0.25),
        )
        exp_tags = VGroup(
            MathTex(r"8^0", color=C_DIM).scale(0.85).next_to(val_tags[0], DOWN, buff=0.18),
            MathTex(r"8^{\frac{1}{3}}", color=C_GREEN).scale(0.95).next_to(val_tags[1], DOWN, buff=0.18),
            MathTex(r"8^{\frac{2}{3}}", color=C_YELLOW).scale(0.95).next_to(val_tags[2], DOWN, buff=0.18),
            MathTex(r"8^{\frac{3}{3}}", color=C_AMBER).scale(0.95).next_to(val_tags[3], DOWN, buff=0.18),
        )

        arcs_3 = VGroup()
        lbls_3 = VGroup()
        for i in range(3):
            a = CurvedArrow(pts[i] + UP * 0.14, pts[i + 1] + UP * 0.14, angle=-0.52, color=C_GREEN, stroke_width=2.2)
            l = MathTex(r"\times \sqrt[3]{8}", color=C_GREEN).scale(0.80).next_to(a, UP, buff=0.12)
            arcs_3.add(a)
            lbls_3.add(l)

        self.play(
            Create(track),
            FadeIn(dots[0]),
            FadeIn(dots[3]),
            Write(val_tags[0]),
            Write(val_tags[3]),
            Write(exp_tags[0]),
            Write(exp_tags[3]),
            run_time=1.3,
        )
        self.wait(2.0)

        for i in range(3):
            anims = [Create(arcs_3[i]), Write(lbls_3[i])]
            if i < 2:
                anims += [FadeIn(dots[i + 1], scale=1.2), Write(val_tags[i + 1]), Write(exp_tags[i + 1])]
            self.play(*anims, run_time=1.5)
            self.wait(1.6)

        highlight_23 = SurroundingRectangle(
            VGroup(dots[2], val_tags[2], exp_tags[2]),
            color=C_YELLOW,
            buff=0.22,
            corner_radius=0.16,
            stroke_width=1.8,
        )
        self.play(Create(highlight_23), run_time=0.9)
        self.wait(3.2)

        gen_card = make_card(
            r"a^{\frac{m}{n}} = \sqrt[n]{a^m} = \left(\sqrt[n]{a}\right)^m",
            "مخرج کسر = به چند تکه بشکنیم  |  صورت کسر = چند تکه برداریم",
            C_YELLOW,
            width=9.8,
            height=1.75,
        ).to_edge(DOWN, buff=0.35)

        self.play(FadeIn(gen_card, shift=UP * 0.24), run_time=1.2)
        self.wait(5.2)

        self.clear_foreground(run_time=0.9)


# ==============================================================================
# فصل ۵: هندسه دو‌بعدی مینیمال و مکعب سه‌بعدی (ThreeDScene با پالت گرم و بنفش)
# ==============================================================================
class Scene5GeometricRoots3D(Studio3DScene):
    def construct(self):
        badge = make_badge("فصل چهارم: هندسه دو‌بعدی و سه‌بعدی رادیکال‌ها", C_PURPLE).to_edge(UP, buff=0.42)
        self.add_fixed_in_frame_mobjects(badge)
        self.play(FadeIn(badge, shift=DOWN * 0.18), run_time=0.9)

        # --- بخش ۱: مربع زنده دو‌بعدی مینیمال (زرد گرم + سفید + سبز) ---
        area_t = ValueTracker(4.0)

        def get_live_square():
            A = area_t.get_value()
            side = math.sqrt(A) * 0.85
            return Square(
                side_length=side,
                stroke_color=C_YELLOW,
                stroke_width=2.6,
                fill_color=C_YELLOW,
                fill_opacity=0.11,
            ).move_to(LEFT * 2.5 + DOWN * 0.15)

        live_sq = always_redraw(get_live_square)

        a_title = fa_text("مساحت مربع", size=23, color=C_MUTED).move_to(RIGHT * 2.8 + UP * 1.45)
        a_dec = DecimalNumber(4.00, num_decimal_places=2, color=C_YELLOW, font_size=46).next_to(a_title, DOWN, buff=0.22)
        a_dec.add_updater(lambda d: d.set_value(area_t.get_value()))

        s_title = fa_text("طول ضلع (جذر مساحت)", size=23, color=C_MUTED).move_to(RIGHT * 2.8 + DOWN * 0.3)
        s_dec = DecimalNumber(2.00, num_decimal_places=2, color=C_GREEN, font_size=46).next_to(s_title, DOWN, buff=0.22)
        s_dec.add_updater(lambda d: d.set_value(math.sqrt(area_t.get_value())))

        sq_formula = MathTex(r"\text{Area} = s^2 \iff s = \sqrt{\text{Area}}", color=C_TEXT).scale(0.95).to_edge(
            DOWN, buff=0.45
        )
        hud_2d = [a_title, a_dec, s_title, s_dec, sq_formula]
        self.add_fixed_in_frame_mobjects(*hud_2d)

        self.play(FadeIn(live_sq), *[FadeIn(h) for h in hud_2d], run_time=1.5)
        self.wait(2.2)

        for target_a, pause in [(9.0, 2.0), (2.0, 2.8)]:
            self.play(area_t.animate.set_value(target_a), run_time=2.2, rate_func=smooth)
            self.wait(pause)

        a_dec.clear_updaters()
        s_dec.clear_updaters()
        self.play(FadeOut(live_sq), *[FadeOut(h) for h in hud_2d], run_time=0.9)
        for h in hud_2d:
            self.remove_fixed_in_frame_mobjects(h)

        # --- بخش ۲: مکعب سه‌بعدی واقعی و چرخان (بنفش نرم + طلایی) ---
        self.move_camera(phi=64 * DEGREES, theta=-42 * DEGREES, run_time=1.8)

        vol_t = ValueTracker(8.0)
        cube_3d = Cube(
            side_length=1.7,
            fill_color=C_PURPLE,
            fill_opacity=0.22,
            stroke_color=C_YELLOW,
            stroke_width=2.2,
        ).move_to(LEFT * 1.4 + DOWN * 0.15)

        v_title = fa_text("حجم مکعب سه‌بعدی", size=23, color=C_MUTED).to_edge(RIGHT, buff=1.0).shift(UP * 1.4)
        v_dec = DecimalNumber(8.00, num_decimal_places=2, color=C_YELLOW, font_size=46).next_to(v_title, DOWN, buff=0.22)
        v_dec.add_updater(lambda d: d.set_value(vol_t.get_value()))

        e_title = fa_text("طول یال (ریشه سوم حجم)", size=23, color=C_MUTED).to_edge(RIGHT, buff=0.8).shift(DOWN * 0.35)
        e_dec = DecimalNumber(2.00, num_decimal_places=2, color=C_PURPLE, font_size=46).next_to(e_title, DOWN, buff=0.22)
        e_dec.add_updater(lambda d: d.set_value(vol_t.get_value() ** (1.0 / 3.0)))

        cube_formula = MathTex(r"\text{Volume} = s^3 \iff s = \sqrt[3]{\text{Volume}}", color=C_TEXT).scale(0.95).to_edge(
            DOWN, buff=0.45
        )
        hud_3d = [v_title, v_dec, e_title, e_dec, cube_formula]
        self.add_fixed_in_frame_mobjects(*hud_3d)

        self.play(Create(cube_3d), *[FadeIn(h) for h in hud_3d], run_time=1.8)
        self.begin_ambient_camera_rotation(rate=0.28)
        self.wait(2.2)

        self.play(cube_3d.animate.scale(3.0 / 2.0), vol_t.animate.set_value(27.0), run_time=2.4, rate_func=smooth)
        self.wait(2.4)
        self.play(
            cube_3d.animate.scale((2.0 ** (1.0 / 3.0)) / 3.0),
            vol_t.animate.set_value(2.0),
            run_time=2.4,
            rate_func=smooth,
        )
        self.wait(3.0)

        self.stop_ambient_camera_rotation()
        v_dec.clear_updaters()
        e_dec.clear_updaters()
        self.play(FadeOut(cube_3d), *[FadeOut(h) for h in hud_3d], run_time=1.0)
        for h in hud_3d:
            self.remove_fixed_in_frame_mobjects(h)

        # بازگشت به نمای دو‌بعدی مینیمال برای قوانین رادیکال و توانِ توان
        self.move_camera(phi=0 * DEGREES, theta=-90 * DEGREES, run_time=1.4)

        sub2 = fa_text("قدرت جادویی تبدیل رادیکال به توان کسری", size=29, color=C_TEXT).shift(UP * 2.15)
        self.play(FadeIn(sub2, shift=DOWN * 0.18), run_time=0.9)

        alg_line = MathTex(
            r"\sqrt{a \cdot b}",
            r"=",
            r"(a \cdot b)^{\frac{1}{2}}",
            r"=",
            r"a^{\frac{1}{2}} \cdot b^{\frac{1}{2}}",
            r"=",
            r"\sqrt{a} \cdot \sqrt{b}",
        ).scale(1.14).shift(UP * 0.7)
        alg_line[0].set_color(C_GREEN)
        alg_line[2].set_color(C_YELLOW)
        alg_line[4].set_color(C_YELLOW)
        alg_line[6].set_color(C_TEXT)

        self.play(Write(alg_line), run_time=2.5)
        self.wait(3.2)

        pow_rule = make_card(r"(a^m)^n = a^{m \cdot n}", "تکرار کشش‌ها = ضرب کردن توان‌ها", C_PURPLE, width=7.2, height=1.5).shift(
            DOWN * 0.8
        )
        nested_eq = MathTex(
            r"\sqrt{\sqrt[3]{a}}",
            r"=",
            r"\left(a^{\frac{1}{3}}\right)^{\frac{1}{2}}",
            r"=",
            r"a^{\frac{1}{3} \cdot \frac{1}{2}}",
            r"=",
            r"\sqrt[6]{a}",
        ).scale(1.12).shift(DOWN * 2.55)
        nested_eq[0].set_color(C_PURPLE)
        nested_eq[2].set_color(C_MUTED)
        nested_eq[4].set_color(C_YELLOW)
        nested_eq[6].set_color(C_GREEN)

        self.play(FadeIn(pow_rule, shift=UP * 0.2), run_time=1.2)
        self.wait(2.2)
        self.play(Write(nested_eq), run_time=2.4)
        self.play(Circumscribe(nested_eq[6], color=C_YELLOW, fade_out=True), run_time=1.2)
        self.wait(3.8)

        self.clear_all_3d(fixed_list=[badge], run_time=0.9)


# ==============================================================================
# فصل ۶: تولد منحنی پیوسته و حل معمای 2^(sqrt(2)) (منحنی طلایی گرم + بنفش + کمی آبی)
# ==============================================================================
class Scene6ContinuousCurve(StudioScene):
    def construct(self):
        badge = make_badge("فصل پنجم: حل معمای توان‌های گنگ", C_PURPLE).to_edge(UP, buff=0.42)
        self.play(FadeIn(badge, shift=DOWN * 0.18), run_time=0.9)

        axes = Axes(
            x_range=[-3.2, 3.6, 1],
            y_range=[0, 9.5, 1],
            x_length=9.6,
            y_length=5.6,
            axis_config={
                "color": C_DIM,
                "include_numbers": True,
                "font_size": 23,
                "decimal_number_config": {"color": C_MUTED, "num_decimal_places": 0},
            },
            tips=True,
        ).shift(DOWN * 0.35 + LEFT * 0.5)

        x_lbl = MathTex("x", color=C_MUTED).next_to(axes.x_axis.get_end(), RIGHT, buff=0.15)
        y_lbl = MathTex("y = 2^x", color=C_YELLOW).next_to(axes.y_axis.get_end(), UP, buff=0.15)

        self.play(Create(axes), Write(x_lbl), Write(y_lbl), run_time=1.6)
        self.wait(2.0)

        # گام ۱: نقاط صحیح (سفید گرم)
        int_xs = [-3, -2, -1, 0, 1, 2, 3]
        int_dots = VGroup(*[Dot(axes.c2p(x, 2 ** x), color=C_TEXT, radius=0.08) for x in int_xs])
        step_note = fa_text("گام ۱: فقط توان‌های صحیح", size=22, color=C_TEXT).to_corner(UR, buff=0.5).shift(DOWN * 0.55)

        self.play(LaggedStart(*[FadeIn(d, scale=1.25) for d in int_dots], lag_ratio=0.18), FadeIn(step_note), run_time=2.0)
        self.wait(2.8)

        # گام ۲: نیم‌گام‌ها / رادیکال‌ها (سبز مدرن)
        half_xs = [-2.5, -1.5, -0.5, 0.5, 1.5, 2.5]
        half_dots = VGroup(*[Dot(axes.c2p(x, 2 ** x), color=C_GREEN, radius=0.07) for x in half_xs])
        self.play(
            LaggedStart(*[FadeIn(d, scale=1.25) for d in half_dots], lag_ratio=0.15),
            Transform(step_note, fa_text("گام ۲: افزودن نیم‌گام‌ها (رادیکال‌ها)", size=22, color=C_GREEN).move_to(step_note)),
            run_time=2.0,
        )
        self.wait(2.8)

        # گام ۳: تمام توان‌های کسری (کمی آبی ملایم به‌عنوان لایه ظریف میانی)
        fine_xs = [k / 8.0 for k in range(-23, 25) if k % 4 != 0]
        fine_dots = VGroup(*[Dot(axes.c2p(x, 2 ** x), color=C_BLUE, radius=0.042) for x in fine_xs])
        self.play(
            LaggedStart(*[FadeIn(d, scale=1.1) for d in fine_dots], lag_ratio=0.03),
            Transform(step_note, fa_text("گام ۳: تمام توان‌های کسری", size=22, color=C_BLUE).move_to(step_note)),
            run_time=2.2,
        )
        self.wait(2.6)

        # گام ۴: منحنی پیوسته طلایی گرم!
        curve_glow = axes.plot(lambda x: 2 ** x, x_range=[-3.1, 3.22], color=C_AMBER, stroke_width=10, stroke_opacity=0.14)
        curve = axes.plot(lambda x: 2 ** x, x_range=[-3.1, 3.22], color=C_YELLOW, stroke_width=3.2)
        self.play(
            Create(curve_glow),
            Create(curve),
            FadeOut(fine_dots),
            FadeOut(half_dots),
            FadeOut(int_dots),
            Transform(step_note, fa_text("تولد منحنی پیوسته نمایی!", size=22, color=C_YELLOW).move_to(step_note)),
            run_time=2.4,
        )
        self.wait(2.8)

        x_tracker = ValueTracker(-2.0)
        tracer_orb = make_glow_orb(C_YELLOW, diameter=0.50, max_alpha=0.84)
        tracer_orb.add_updater(lambda m: m.move_to(axes.c2p(x_tracker.get_value(), 2 ** x_tracker.get_value())))

        def get_tracer_lines():
            xv = x_tracker.get_value()
            yv = 2 ** xv
            pt = axes.c2p(xv, yv)
            px = axes.c2p(xv, 0)
            py = axes.c2p(0, yv)
            d_x = DashedLine(pt, px, color=C_MUTED, stroke_width=1.4)
            d_y = DashedLine(pt, py, color=C_MUTED, stroke_width=1.4)
            return VGroup(d_x, d_y)

        tracer_lines = always_redraw(get_tracer_lines)

        # پنل نمایشگر مینیمال و خنثی
        panel_bg = RoundedRectangle(
            width=3.55,
            height=1.85,
            corner_radius=0.16,
            stroke_color=C_BORDER,
            stroke_width=1.5,
            fill_color=C_SURFACE,
            fill_opacity=0.95,
        ).to_corner(UR, buff=0.45).shift(DOWN * 1.15)

        x_dec = DecimalNumber(-2.000, num_decimal_places=3, color=C_TEXT, font_size=30)
        y_dec = DecimalNumber(0.250, num_decimal_places=3, color=C_YELLOW, font_size=30)
        x_dec.add_updater(lambda d: d.set_value(x_tracker.get_value()))
        y_dec.add_updater(lambda d: d.set_value(2 ** x_tracker.get_value()))

        row_x = VGroup(MathTex("x =", color=C_MUTED).scale(0.84), x_dec).arrange(RIGHT, buff=0.18)
        row_y = VGroup(MathTex("2^x =", color=C_MUTED).scale(0.84), y_dec).arrange(RIGHT, buff=0.18)
        panel_rows = VGroup(row_x, row_y).arrange(DOWN, aligned_edge=LEFT, buff=0.28).move_to(panel_bg)
        panel = VGroup(panel_bg, panel_rows)

        self.play(FadeIn(tracer_lines), FadeIn(tracer_orb), FadeIn(panel), run_time=1.2)
        self.play(x_tracker.animate.set_value(2.8), run_time=4.5, rate_func=smooth)
        self.wait(1.8)

        self.play(
            Transform(step_note, fa_text("پاسخ معمای اول ویدیو!", size=22, color=C_PURPLE).move_to(step_note)),
            x_tracker.animate.set_value(1.4),
            run_time=2.2,
        )
        self.wait(2.0)

        target_pt = axes.c2p(math.sqrt(2), 2 ** math.sqrt(2))
        self.play(
            FadeOut(panel),
            FadeOut(step_note),
            self.camera.frame.animate.scale(0.42).move_to(target_pt + RIGHT * 0.4),
            run_time=2.2,
            rate_func=smooth,
        )

        approx_lbl = MathTex(r"2^{1.4} \approx 2.639", color=C_TEXT).scale(0.62).next_to(target_pt, RIGHT, buff=0.35)
        self.play(Write(approx_lbl), run_time=1.0)
        self.wait(1.8)

        for xv, tex_s, col in [
            (1.41, r"2^{1.41} \approx 2.657", C_YELLOW),
            (1.414, r"2^{1.414} \approx 2.6647", C_GREEN),
            (math.sqrt(2), r"2^{\sqrt{2}} \approx 2.6651\dots", C_PURPLE),
        ]:
            self.play(
                x_tracker.animate.set_value(xv),
                Transform(approx_lbl, MathTex(tex_s, color=col).scale(0.62).next_to(target_pt, RIGHT, buff=0.35)),
                run_time=1.7,
            )
            self.wait(2.0)

        self.play(Flash(target_pt, color=C_PURPLE, flash_radius=0.35), run_time=1.1)
        self.wait(3.0)

        x_dec.clear_updaters()
        y_dec.clear_updaters()
        tracer_orb.clear_updaters()
        self.play(Restore(self.camera.frame), run_time=1.8)

        closing_note = fa_text(
            "پیوستگی منحنی باعث می‌شود حتی توان‌های گنگ یک مقدار دقیق و یکتا داشته باشند!",
            size=23,
            color=C_YELLOW,
        ).to_edge(DOWN, buff=0.32)
        self.play(FadeOut(approx_lbl), FadeIn(closing_note, shift=UP * 0.18), run_time=1.0)
        self.wait(4.6)

        self.clear_foreground(run_time=0.9)


# ==============================================================================
# فصل ۷: فیزیک هسته‌ای — محفظه ۶۴ اتم (سبز مدرن) + مونت‌کارلو گرم + نقطه بنفش
# ==============================================================================
class Scene7PhysicsInNature(StudioScene):
    def construct(self):
        badge = make_badge("فصل ششم: در دنیای واقعی و فیزیک هسته‌ای", C_AMBER).to_edge(UP, buff=0.42)
        self.play(FadeIn(badge, shift=DOWN * 0.18), run_time=0.9)

        mc_png_path = render_monte_carlo_decay_plot("_mc_decay_hd.png", dpi=360)
        mc_chart = ImageMobject(mc_png_path).set_width(6.2).move_to(RIGHT * 2.85 + DOWN * 0.25)

        chamber_box = RoundedRectangle(
            width=4.6,
            height=4.6,
            corner_radius=0.2,
            stroke_color=C_BORDER,
            stroke_width=1.6,
            fill_color=C_SURFACE,
            fill_opacity=0.95,
        ).shift(LEFT * 3.6 + DOWN * 0.25)
        chamber_title = fa_text("نمونه رادیواکتیو (۶۴ اتم)", size=21, color=C_MUTED).next_to(chamber_box, UP, buff=0.22)

        orb_template = create_glow_orb_rgba(C_GREEN, size=96, max_alpha=0.62)
        ring_template = create_radiation_ring_rgba(C_YELLOW, size=128)

        atoms = VGroup()
        atom_glows = Group()
        for r in range(8):
            for c in range(8):
                px = chamber_box.get_left()[0] + 0.55 + c * 0.5
                py = chamber_box.get_top()[1] - 0.55 - r * 0.5
                atoms.add(Dot([px, py, 0], radius=0.09, color=C_GREEN))
                g = ImageMobject(orb_template).set_width(0.32).move_to([px, py, 0]).set_z_index(-1)
                atom_glows.add(g)

        rng = np.random.default_rng(2026)
        decay_order = list(rng.permutation(64))

        axes = Axes(
            x_range=[0, 3.4, 1],
            y_range=[0, 70, 16],
            x_length=5.6,
            y_length=4.4,
            axis_config={
                "color": C_DIM,
                "include_numbers": True,
                "font_size": 21,
                "decimal_number_config": {"color": C_MUTED, "num_decimal_places": 0},
            },
            tips=True,
        ).shift(RIGHT * 2.75 + DOWN * 0.25)

        x_lbl = MathTex(r"t / T", color=C_MUTED).scale(0.84).next_to(axes.x_axis.get_end(), DOWN, buff=0.2)
        y_lbl = MathTex("N(t)", color=C_MUTED).scale(0.84).next_to(axes.y_axis.get_end(), UP, buff=0.15)
        law_tex = MathTex(r"N(t) = N_0 \cdot 2^{-\frac{t}{T}}", color=C_YELLOW).scale(1.04).next_to(axes, UP, buff=0.25)

        self.play(
            Create(chamber_box),
            FadeIn(chamber_title),
            LaggedStart(*[FadeIn(a, scale=0.6) for a in atoms], lag_ratio=0.012),
            FadeIn(atom_glows),
            Create(axes),
            Write(x_lbl),
            Write(y_lbl),
            run_time=2.4,
        )
        self.play(Write(law_tex), run_time=1.4)
        self.wait(2.8)

        decayed_count = 0

        def decay_batch_with_shockwaves(target_remaining):
            nonlocal decayed_count
            target_decayed = 64 - target_remaining
            batch_indices = decay_order[decayed_count:target_decayed]
            decayed_count = target_decayed

            anims = []
            shock_rings = []
            for k, idx in enumerate(batch_indices):
                anims.append(atoms[idx].animate.set_color(C_DIM).scale(0.62))
                anims.append(FadeOut(atom_glows[idx]))
                if k < 5:
                    sr = ImageMobject(ring_template).set_width(0.18).move_to(atoms[idx].get_center())
                    shock_rings.append(sr)
            return anims, shock_rings

        pt0 = Dot(axes.c2p(0, 64), color=C_GREEN, radius=0.085)
        self.play(FadeIn(pt0), run_time=0.7)
        self.wait(1.6)

        seg_group = VGroup(pt0)
        lbl_step = None
        for step_t, rem, tex_s in [
            (1, 32, r"t=1T \Rightarrow 64 \cdot 2^{-1} = 32"),
            (2, 16, r"t=2T \Rightarrow 64 \cdot 2^{-2} = 16"),
            (3, 8, r"t=3T \Rightarrow 64 \cdot 2^{-3} = 8"),
        ]:
            seg = axes.plot(lambda t: 64 * (2 ** (-t)), x_range=[step_t - 1, step_t], color=C_YELLOW, stroke_width=3.2)
            pt = Dot(axes.c2p(step_t, rem), color=C_YELLOW, radius=0.085)
            seg_group.add(seg, pt)
            new_lbl = MathTex(tex_s, color=C_TEXT).scale(0.88).to_edge(DOWN, buff=0.35)
            d_anims, s_rings = decay_batch_with_shockwaves(rem)
            for sr in s_rings:
                self.add(sr)
            ring_anims = [FadeOut(sr, scale=3.8) for sr in s_rings]

            if lbl_step is None:
                lbl_step = new_lbl
                self.play(*d_anims, *ring_anims, Create(seg), FadeIn(pt), Write(lbl_step), run_time=2.3)
            else:
                self.play(*d_anims, *ring_anims, Create(seg), FadeIn(pt), Transform(lbl_step, new_lbl), run_time=2.3)
            for sr in s_rings:
                self.remove(sr)
            self.wait(2.5)

        mc_caption = fa_text(
            "۴۰ شبیه‌سازی مونت‌کارلو: میانگینِ آمارِ کوانتومی دقیقاً روی منحنی نمایی می‌نشیند!",
            size=21,
            color=C_YELLOW,
        ).to_edge(DOWN, buff=0.35)
        self.play(
            FadeOut(axes),
            FadeOut(x_lbl),
            FadeOut(y_lbl),
            FadeOut(seg_group),
            FadeOut(lbl_step),
            FadeIn(mc_chart, scale=0.96),
            FadeIn(mc_caption, shift=UP * 0.18),
            run_time=1.8,
        )
        self.wait(4.5)

        self.play(
            FadeOut(mc_chart),
            FadeOut(mc_caption),
            FadeIn(axes),
            FadeIn(x_lbl),
            FadeIn(y_lbl),
            FadeIn(seg_group),
            run_time=1.3,
        )

        wrong_line = DashedLine(axes.c2p(0, 64), axes.c2p(1, 32), color=C_RED, stroke_width=2.2)
        wrong_dot = Dot(axes.c2p(0.5, 48), color=C_RED, radius=0.085)
        wrong_txt = MathTex(r"75\% \; (48)", color=C_RED).scale(0.75).next_to(wrong_dot, UR, buff=0.14)
        wrong_x = Cross(wrong_txt, stroke_color=C_RED, stroke_width=2.6)

        self.play(Create(wrong_line), FadeIn(wrong_dot), Write(wrong_txt), run_time=1.6)
        self.wait(2.6)
        self.play(Create(wrong_x), run_time=0.9)
        self.wait(1.8)

        true_pos = axes.c2p(0.5, 64 / math.sqrt(2))
        true_orb = make_glow_orb(C_PURPLE, diameter=0.52, max_alpha=0.84).move_to(true_pos)
        true_drop = DashedLine(axes.c2p(0.5, 0), true_pos, color=C_PURPLE, stroke_width=1.6)
        true_eq = MathTex(
            r"t = \frac{1}{2}T \implies N_0 \cdot 2^{-\frac{1}{2}} = \frac{N_0}{\sqrt{2}} \approx 70.7\%",
            color=C_PURPLE,
        ).scale(0.92).to_edge(DOWN, buff=0.35)

        self.play(Create(true_drop), FadeIn(true_orb), Flash(true_pos, color=C_PURPLE), Write(true_eq), run_time=2.4)
        self.wait(5.0)

        self.clear_foreground(run_time=0.9)


# ==============================================================================
# فصل ۸: نقشه یکپارچه مینیمال + فینال سه‌بعدی مارپیچ 2^(it)
# ==============================================================================
class Scene8GrandSynthesis3D(Studio3DScene):
    def construct(self):
        badge = make_badge("جمع‌بندی: یک قانون برای تمام جهان", C_YELLOW).to_edge(UP, buff=0.42)
        self.add_fixed_in_frame_mobjects(badge)
        self.play(FadeIn(badge, shift=DOWN * 0.18), run_time=0.9)

        # هسته مرکزی مینیمال طلایی
        core_aura = make_soft_aura(C_AMBER, width=6.0, height=2.6, max_alpha=0.22).move_to(ORIGIN + DOWN * 0.1)
        core_box = RoundedRectangle(
            width=4.3,
            height=1.5,
            corner_radius=0.22,
            stroke_color=C_YELLOW,
            stroke_width=2.2,
            fill_color=C_SURFACE,
            fill_opacity=0.98,
        ).move_to(ORIGIN + DOWN * 0.1)
        core_tex = MathTex(r"a^{x + y} = a^x \cdot a^y", color=C_YELLOW).scale(1.12).move_to(core_box)
        core = VGroup(core_box, core_tex)

        self.play(FadeIn(core_aura), FadeIn(core, scale=0.9), run_time=1.3)
        self.wait(2.5)

        # توزیع متعادل پالت گرم و خنثی در ۶ شاخه (سبز، قرمز، بنفش، زرد، کمی آبی، سفید گرم)
        branches_data = [
            (r"a^0 = 1", "صفر گام", C_GREEN, [-4.5, 2.0, 0]),
            (r"a^{-n} = \frac{1}{a^n}", "گام به عقب", C_RED, [-4.75, -0.1, 0]),
            (r"(a^m)^n = a^{m \cdot n}", "بسته‌های تکراری", C_PURPLE, [-4.5, -2.2, 0]),
            (r"a^{\frac{1}{n}} = \sqrt[n]{a}", "شکستن گام", C_YELLOW, [4.5, 2.0, 0]),
            (r"a^{\frac{m}{n}} = \sqrt[n]{a^m}", "توان و فرجه", C_BLUE, [4.75, -0.1, 0]),
            (r"a^{\sqrt{2}}", "پیوستگی کامل", C_AMBER, [4.5, -2.2, 0]),
        ]

        branch_nodes = VGroup()
        branch_lines = VGroup()
        for tex_s, fa_s, col, pos in branches_data:
            node = make_card(tex_s, fa_s, col, width=3.45, height=1.38, formula_scale=0.88, sub_size=19).move_to(pos)
            start = core_box.get_left() if pos[0] < 0 else core_box.get_right()
            end = node.get_right() if pos[0] < 0 else node.get_left()
            conn = Line(start, end, stroke_color=C_BORDER, stroke_width=1.8)
            branch_lines.add(conn)
            branch_nodes.add(node)

        for conn, node in zip(branch_lines, branch_nodes):
            self.play(Create(conn), FadeIn(node, scale=0.92), run_time=1.1)
            self.wait(1.5)

        self.play(Indicate(core, color=C_YELLOW, scale_factor=1.05), run_time=1.3)
        self.wait(4.0)

        self.clear_all_3d(fixed_list=[badge], run_time=1.0)

        # فینال تیزر اپیزود بعد: مارپیچ سه‌بعدی 2^(i*t) با بنفش نرم و طلایی
        teaser_q = fa_text("اما یک معمای بزرگ‌تر هنوز باقی مانده...", size=29, color=C_MUTED).to_edge(UP, buff=0.55)
        imag_exp = MathTex(r"2^{i t} = \cos(t \ln 2) + i\sin(t \ln 2)", color=C_PURPLE).scale(0.95).next_to(
            teaser_q, DOWN, buff=0.3
        )
        imag_short = MathTex(r"2^i = \; ?", color=C_PURPLE).scale(1.9).move_to(UP * 0.2)
        phase_wheel = ImageMobject(create_complex_phase_wheel_rgba(size=420)).set_width(3.4).move_to(DOWN * 1.65)

        self.add_fixed_in_frame_mobjects(teaser_q, imag_short)
        self.play(FadeIn(teaser_q, shift=DOWN * 0.18), run_time=1.1)
        self.wait(1.6)
        self.play(Write(imag_short), FadeIn(phase_wheel, scale=0.85), run_time=1.6)
        self.wait(2.4)

        self.play(FadeOut(imag_short), FadeOut(phase_wheel), run_time=0.9)
        self.remove_fixed_in_frame_mobjects(imag_short)

        self.add_fixed_in_frame_mobjects(imag_exp)
        self.play(Write(imag_exp), run_time=1.3)

        self.move_camera(phi=68 * DEGREES, theta=-48 * DEGREES, run_time=1.8)

        axes3d = ThreeDAxes(
            x_range=[-4.5, 4.5, 1.5],
            y_range=[-2.0, 2.0, 1],
            z_range=[-2.0, 2.0, 1],
            x_length=7.5,
            y_length=3.6,
            z_length=3.6,
            axis_config={"color": C_DIM, "stroke_width": 1.6},
        ).shift(DOWN * 0.35)

        ln2 = math.log(2.0)
        t_max = 2.0 * math.pi / ln2

        helix = ParametricFunction(
            lambda t: axes3d.c2p(-3.5 + 7.0 * (t / t_max), 1.35 * math.cos(t * ln2), 1.35 * math.sin(t * ln2)),
            t_range=[0.0, t_max, 0.05],
            color=C_PURPLE,
            stroke_width=3.8,
        )
        helix_glow = ParametricFunction(
            lambda t: axes3d.c2p(-3.5 + 7.0 * (t / t_max), 1.35 * math.cos(t * ln2), 1.35 * math.sin(t * ln2)),
            t_range=[0.0, t_max, 0.08],
            color=C_YELLOW,
            stroke_width=8.5,
            stroke_opacity=0.14,
        )
        end_dot = Dot3D(
            point=axes3d.c2p(3.5, 1.35, 0.0),
            radius=0.10,
            color=C_YELLOW,
        )

        hint_fa = fa_text("وقتی توان موهومی شود، فضا دیگر کش نمی‌آید... می‌چرخد!", size=25, color=C_TEXT).to_edge(
            DOWN, buff=0.35
        )
        self.add_fixed_in_frame_mobjects(hint_fa)

        self.play(Create(axes3d), run_time=1.2)
        self.play(Create(helix_glow), Create(helix), FadeIn(hint_fa, shift=UP * 0.18), run_time=3.2, rate_func=smooth)
        self.play(FadeIn(end_dot), run_time=0.6)
        self.wait(1.8)

        self.move_camera(phi=90 * DEGREES, theta=0 * DEGREES, run_time=2.8, rate_func=smooth)
        self.wait(2.4)

        outro = fa_text("سابسکرایب کنید تا در اپیزود بعدی این راز را باز کنیم!", size=25, color=C_YELLOW).to_edge(
            DOWN, buff=0.35
        )
        self.play(FadeOut(hint_fa), run_time=0.6)
        self.remove_fixed_in_frame_mobjects(hint_fa)
        self.add_fixed_in_frame_mobjects(outro)
        self.play(FadeIn(outro, shift=UP * 0.18), run_time=1.0)
        self.wait(4.2)

        self.clear_all_3d(fixed_list=[teaser_q, imag_exp, outro], run_time=1.0)
