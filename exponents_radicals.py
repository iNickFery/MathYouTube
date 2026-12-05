import math
import numpy as np
from manim import *

# ==============================================================================
# پالت رنگی مینیمال (پس‌زمینه مشکی خالص #000000 به سبک کلاسیک 3Blue1Brown)
# ==============================================================================
BG_COLOR = "#000000"
C_TEXT = "#F8FAFC"
C_MUTED = "#94A3B8"
C_DIM = "#475569"
C_BLUE = "#38BDF8"      # آبی فیروزه‌ای
C_CYAN = "#22D3EE"      # فیروزه‌ای روشن
C_AMBER = "#F59E0B"     # کهربایی
C_GOLD = "#FBBF24"      # طلایی
C_ROSE = "#F43F5E"      # قرمز مرجانی
C_EMERALD = "#10B981"   # سبز زمردی
C_PURPLE = "#A855F7"    # بنفش
C_CARD = "#0B0F17"      # پس‌زمینه کارت‌ها

PERSIAN_FONT = "Vazirmatn"


def fa_text(
    content: str,
    size: int = 34,
    color=C_TEXT,
    weight: str = "NORMAL",
    max_width: float = 12.6,
) -> Text:
    """متن فارسی تمیز با فونت وزیرمتن و محافظ خودکار جلوگیری از بیرون‌زدگی از کادر"""
    txt = Text(content, font=PERSIAN_FONT, font_size=size, color=color, weight=weight)
    if txt.width > max_width:
        txt.scale_to_fit_width(max_width)
    return txt


def make_badge(title_fa: str, color=C_BLUE) -> VGroup:
    """برچسب عنوان فصل در بالای صفحه به سبک کانال‌های علمی مدرن"""
    txt = fa_text(title_fa, size=24, color=color, weight="BOLD", max_width=11.0)
    pill = RoundedRectangle(
        width=txt.width + 0.72,
        height=txt.height + 0.34,
        corner_radius=0.22,
        stroke_color=color,
        stroke_width=1.8,
        fill_color=color,
        fill_opacity=0.12,
    )
    return VGroup(pill, txt)


def make_card(
    formula_tex: str,
    subtitle_fa: str,
    accent_color=C_BLUE,
    width: float = 5.6,
    height: float = 1.65,
    formula_scale: float = 1.05,
    sub_size: int = 21,
) -> VGroup:
    card = RoundedRectangle(
        width=width,
        height=height,
        corner_radius=0.2,
        stroke_color=accent_color,
        stroke_width=2.2,
        fill_color=C_CARD,
        fill_opacity=0.93,
    )
    formula = MathTex(formula_tex, color=C_TEXT).scale(formula_scale)
    if formula.width > width - 0.5:
        formula.scale_to_fit_width(width - 0.5)
    formula.move_to(card.get_center() + UP * (height * 0.16))

    sub = fa_text(subtitle_fa, size=sub_size, color=accent_color, max_width=width - 0.45)
    sub.move_to(card.get_center() + DOWN * (height * 0.30))
    return VGroup(card, formula, sub)


class StudioScene(MovingCameraScene):
    """کلاس پایه مینیمال با پس‌زمینه مشکی خالص برای تمام ۸ فصل اپیزود"""

    def setup(self):
        super().setup()
        self.camera.background_color = BG_COLOR
        self.camera.frame.save_state()

    def clear_foreground(self, run_time=0.9):
        if self.mobjects:
            self.play(*[FadeOut(m, shift=DOWN * 0.18) for m in self.mobjects], run_time=run_time)


# ==============================================================================
# فصل ۱: معمای ضربِ غیرممکن (حدود ۶۰ ثانیه)
# ==============================================================================
class Scene1TheParadox(StudioScene):
    def construct(self):
        eq_simple = MathTex(r"2^3", r"=", r"2 \times 2 \times 2", r"=", r"8").scale(1.55)
        eq_simple[0].set_color(C_BLUE)
        eq_simple[4].set_color(C_AMBER)

        self.play(Write(eq_simple[0]), run_time=1.3)
        self.wait(1.8)
        self.play(Write(eq_simple[1:]), run_time=1.8)
        self.wait(3.2)

        self.play(eq_simple.animate.scale(0.75).to_edge(UP, buff=0.65), run_time=1.1)

        def make_node(label_str, pos, color=C_BLUE, r=0.36):
            c = Circle(radius=r, stroke_color=color, stroke_width=2.5, fill_color=color, fill_opacity=0.16).move_to(pos)
            t = MathTex(label_str, color=C_TEXT).scale(0.88).move_to(pos)
            return VGroup(c, t)

        n1 = make_node("1", LEFT * 4.5 + DOWN * 0.15, C_TEXT)
        n2 = make_node("2", LEFT * 1.5 + DOWN * 0.15, C_BLUE)
        n4 = make_node("4", RIGHT * 1.5 + DOWN * 0.15, C_CYAN)
        n8 = make_node("8", RIGHT * 4.5 + DOWN * 0.15, C_AMBER)

        a1 = CurvedArrow(n1.get_top() + UP * 0.14, n2.get_top() + UP * 0.14, angle=-0.55, color=C_BLUE)
        a2 = CurvedArrow(n2.get_top() + UP * 0.14, n4.get_top() + UP * 0.14, angle=-0.55, color=C_CYAN)
        a3 = CurvedArrow(n4.get_top() + UP * 0.14, n8.get_top() + UP * 0.14, angle=-0.55, color=C_AMBER)

        l1 = MathTex(r"\times 2", color=C_BLUE).scale(0.85).next_to(a1, UP, buff=0.14)
        l2 = MathTex(r"\times 2", color=C_CYAN).scale(0.85).next_to(a2, UP, buff=0.14)
        l3 = MathTex(r"\times 2", color=C_AMBER).scale(0.85).next_to(a3, UP, buff=0.14)

        self.play(FadeIn(n1, scale=0.8), run_time=0.9)
        self.play(Create(a1), Write(l1), FadeIn(n2, scale=0.8), run_time=1.2)
        self.play(Create(a2), Write(l2), FadeIn(n4, scale=0.8), run_time=1.2)
        self.play(Create(a3), Write(l3), FadeIn(n8, scale=0.8), run_time=1.2)
        self.wait(2.8)

        naive_def = fa_text("تعریف مدرسه: عدد را به تعداد توان در خودش ضرب کن", size=28, color=C_MUTED).to_edge(
            DOWN, buff=0.75
        )
        self.play(FadeIn(naive_def, shift=UP * 0.2), run_time=1.0)
        self.wait(3.8)

        self.play(
            FadeOut(VGroup(eq_simple, n1, n2, n4, n8, a1, a2, a3, l1, l2, l3), shift=UP * 0.3),
            naive_def.animate.to_edge(UP, buff=0.65).set_color(C_TEXT),
            run_time=1.2,
        )

        mystery_cards = VGroup()
        items = [
            (r"2^0", "صفر بار ضرب؟", C_EMERALD),
            (r"2^{-3}", "منفی سه بار ضرب؟", C_ROSE),
            (r"2^{\frac{1}{2}}", "نصف بار ضرب؟", C_AMBER),
            (r"2^{\sqrt{2}}", "ضرب به تعداد عددی گنگ؟", C_PURPLE),
        ]
        for tex_s, fa_s, col in items:
            mystery_cards.add(make_card(tex_s, fa_s, col, width=5.6, height=1.85))
        mystery_cards.arrange_in_grid(rows=2, cols=2, buff=0.55).shift(DOWN * 0.35)

        for card in mystery_cards:
            self.play(FadeIn(card, scale=0.9), run_time=1.2)
            self.wait(2.4)

        self.wait(3.0)

        strike = Line(
            naive_def.get_left() + LEFT * 0.25,
            naive_def.get_right() + RIGHT * 0.25,
            stroke_color=C_ROSE,
            stroke_width=5,
        )
        self.play(Create(strike), run_time=1.0)
        self.wait(2.8)

        self.play(
            FadeOut(naive_def),
            FadeOut(strike),
            FadeOut(mystery_cards[0]),
            FadeOut(mystery_cards[1]),
            FadeOut(mystery_cards[2]),
            mystery_cards[3].animate.move_to(UP * 0.4).scale(1.18),
            run_time=1.4,
        )
        self.play(Indicate(mystery_cards[3], color=C_GOLD, scale_factor=1.06), run_time=1.3)
        self.wait(3.2)

        self.play(FadeOut(mystery_cards[3], scale=0.85), run_time=0.9)

        ep_title = fa_text("معنای واقعی توان و رادیکال", size=54, color=C_TEXT, weight="BOLD").shift(UP * 0.85)
        ep_sub = fa_text("از ضربِ ساده تا کش آمدنِ پیوسته فضا", size=30, color=C_BLUE).next_to(ep_title, DOWN, buff=0.45)
        divider = Line(LEFT * 4.2, RIGHT * 4.2, stroke_color=C_BLUE, stroke_width=2.2).next_to(ep_sub, DOWN, buff=0.55)
        tagline = fa_text("بدون حفظ کردن حتی یک فرمول!", size=26, color=C_AMBER).next_to(divider, DOWN, buff=0.45)

        self.play(FadeIn(ep_title, shift=DOWN * 0.3), run_time=1.3)
        self.play(FadeIn(ep_sub, shift=UP * 0.2), GrowFromCenter(divider), run_time=1.2)
        self.play(FadeIn(tagline, shift=UP * 0.2), run_time=1.1)
        self.wait(4.5)

        self.clear_foreground(run_time=1.0)


# ==============================================================================
# فصل ۲: جادوی کش آمدن فضا و قانون مادر توان‌ها (حدود ۶۰ ثانیه)
# ==============================================================================
class Scene2SpaceScaling(StudioScene):
    def construct(self):
        badge = make_badge("فصل اول: توان یعنی کش آمدن فضا", C_BLUE).to_edge(UP, buff=0.42)
        self.play(FadeIn(badge, shift=DOWN * 0.2), run_time=0.9)

        num_line = NumberLine(
            x_range=[0, 9, 1],
            length=11.2,
            color=C_MUTED,
            include_numbers=True,
            font_size=28,
            include_tip=True,
        ).shift(DOWN * 0.55)

        self.play(Create(num_line), run_time=1.6)
        self.wait(2.2)

        scale_t = ValueTracker(1.0)

        def get_stretch_bar():
            val = scale_t.get_value()
            p0 = num_line.n2p(0)
            p1 = num_line.n2p(val)
            bar = Line(p0 + UP * 0.45, p1 + UP * 0.45, stroke_color=C_BLUE, stroke_width=10)
            end_dot = Dot(p1 + UP * 0.45, color=C_AMBER, radius=0.11)
            drop = DashedLine(p1 + UP * 0.45, p1, color=C_AMBER, stroke_width=2)
            ticks = VGroup()
            for k in range(1, 5):
                pk = num_line.n2p(val * k / 4.0)
                ticks.add(Line(pk + UP * 0.34, pk + UP * 0.56, stroke_color=C_CYAN, stroke_width=2.2))
            return VGroup(bar, ticks, drop, end_dot)

        stretch_visual = always_redraw(get_stretch_bar)

        readout_label = fa_text("طولِ نوار واحد:", size=26, color=C_MUTED)
        readout_val = DecimalNumber(1.00, num_decimal_places=2, color=C_AMBER, font_size=40)
        readout_val.add_updater(lambda d: d.set_value(scale_t.get_value()))
        readout_group = VGroup(readout_val, readout_label).arrange(RIGHT, buff=0.35).shift(UP * 1.95)

        step_tag = MathTex(r"2^0 = 1", color=C_EMERALD).scale(1.25).shift(UP * 1.05)

        self.play(FadeIn(stretch_visual), FadeIn(readout_group), Write(step_tag), run_time=1.3)
        self.wait(3.2)

        for target_v, tex_s, col, rt, pause in [
            (2.0, r"2^1 = 2", C_BLUE, 2.4, 3.0),
            (4.0, r"2^2 = 4", C_CYAN, 2.4, 3.0),
            (8.0, r"2^3 = 8", C_AMBER, 2.6, 3.8),
        ]:
            new_step = MathTex(tex_s, color=col).scale(1.25).move_to(step_tag)
            self.play(scale_t.animate.set_value(target_v), Transform(step_tag, new_step), run_time=rt, rate_func=smooth)
            self.wait(pause)

        readout_val.clear_updaters()
        self.play(FadeOut(VGroup(stretch_visual, readout_group, step_tag, num_line)), run_time=1.0)

        top_title = fa_text("دنیای توان‌ها (جمع کردن گام‌ها)", size=26, color=C_BLUE).shift(UP * 2.15)
        exp_line = NumberLine(x_range=[0, 5, 1], length=10.0, color=C_BLUE, include_numbers=True, font_size=28).shift(
            UP * 1.2
        )

        bot_title = fa_text("دنیای فضا (ضرب کردن مقیاس‌ها)", size=26, color=C_AMBER).shift(DOWN * 0.45)
        val_line = Line(LEFT * 5.0, RIGHT * 5.0, color=C_AMBER, stroke_width=2.5).shift(DOWN * 1.45)
        val_ticks = VGroup()
        for i, v_str in enumerate(["1", "2", "4", "8", "16", "32"]):
            px = -5.0 + i * 2.0
            tick = Line([px, -1.58, 0], [px, -1.32, 0], color=C_AMBER, stroke_width=2.5)
            lbl = MathTex(v_str, color=C_AMBER).scale(0.85).move_to([px, -1.92, 0])
            val_ticks.add(VGroup(tick, lbl))

        self.play(FadeIn(top_title), Create(exp_line), run_time=1.4)
        self.play(FadeIn(bot_title), Create(val_line), FadeIn(val_ticks), run_time=1.4)
        self.wait(3.0)

        arc_top_1 = CurvedArrow(exp_line.n2p(0) + UP * 0.15, exp_line.n2p(2) + UP * 0.15, angle=-0.5, color=C_CYAN, stroke_width=3)
        lbl_top_1 = MathTex("+2", color=C_CYAN).scale(0.9).next_to(arc_top_1, UP, buff=0.1)
        arc_top_2 = CurvedArrow(exp_line.n2p(2) + UP * 0.15, exp_line.n2p(5) + UP * 0.15, angle=-0.42, color=C_EMERALD, stroke_width=3)
        lbl_top_2 = MathTex("+3", color=C_EMERALD).scale(0.9).next_to(arc_top_2, UP, buff=0.1)

        arc_bot_1 = CurvedArrow([-5.0, -1.3, 0], [-1.0, -1.3, 0], angle=-0.5, color=C_CYAN, stroke_width=3)
        lbl_bot_1 = MathTex(r"\times 2^2", color=C_CYAN).scale(0.9).next_to(arc_bot_1, UP, buff=0.1)
        arc_bot_2 = CurvedArrow([-1.0, -1.3, 0], [5.0, -1.3, 0], angle=-0.4, color=C_EMERALD, stroke_width=3)
        lbl_bot_2 = MathTex(r"\times 2^3", color=C_EMERALD).scale(0.9).next_to(arc_bot_2, UP, buff=0.1)

        self.play(Create(arc_top_1), Write(lbl_top_1), Create(arc_bot_1), Write(lbl_bot_1), run_time=1.7)
        self.wait(3.0)
        self.play(Create(arc_top_2), Write(lbl_top_2), Create(arc_bot_2), Write(lbl_bot_2), run_time=1.8)
        self.wait(3.5)

        golden_card = make_card(
            r"a^{x + y} = a^x \cdot a^y",
            "قانون مادر: جمع در دنیای توان‌ها = ضرب در دنیای فضا",
            C_GOLD,
            width=8.8,
            height=1.72,
        ).to_edge(DOWN, buff=0.35)

        self.play(
            FadeOut(VGroup(val_ticks, val_line, bot_title, arc_bot_1, lbl_bot_1, arc_bot_2, lbl_bot_2)),
            run_time=0.9,
        )
        self.play(FadeIn(golden_card, shift=UP * 0.35), run_time=1.2)
        self.play(Indicate(golden_card[1], color=C_GOLD, scale_factor=1.08), run_time=1.4)
        self.wait(5.2)

        self.clear_foreground(run_time=0.9)


# ==============================================================================
# فصل ۳: به عقب برگرداندن زمان (توان صفر و توان منفی با زوم دوربین — حدود ۷۲ ثانیه)
# ==============================================================================
class Scene3RewindingTime(StudioScene):
    def construct(self):
        badge = make_badge("فصل دوم: به عقب برگرداندن زمان", C_ROSE).to_edge(UP, buff=0.42)
        self.play(FadeIn(badge, shift=DOWN * 0.2), run_time=0.9)

        exps = [r"2^3", r"2^2", r"2^1", r"2^0", r"2^{-1}", r"2^{-2}", r"2^{-3}"]
        vals = [r"8", r"4", r"2", r"1", r"\frac{1}{2}", r"\frac{1}{4}", r"\frac{1}{8}"]
        xs = [-5.4, -3.6, -1.8, 0.0, 1.8, 3.6, 5.4]

        exp_mobs = VGroup()
        val_mobs = VGroup()
        for i, (e_s, v_s, x) in enumerate(zip(exps, vals, xs)):
            col = C_BLUE if i < 3 else (C_EMERALD if i == 3 else C_ROSE)
            exp_mobs.add(MathTex(e_s, color=col).scale(1.12).move_to([x, 1.35, 0]))
            val_mobs.add(MathTex(v_s, color=C_TEXT).scale(1.0).move_to([x, 0.45, 0]))

        self.play(
            LaggedStart(*[FadeIn(exp_mobs[i], shift=DOWN * 0.2) for i in range(3)], lag_ratio=0.3),
            LaggedStart(*[FadeIn(val_mobs[i], shift=UP * 0.2) for i in range(3)], lag_ratio=0.3),
            run_time=1.9,
        )
        self.wait(2.8)

        arrows = VGroup()
        div_lbls = VGroup()
        for i in range(6):
            arc = CurvedArrow(
                exp_mobs[i].get_top() + UP * 0.1,
                exp_mobs[i + 1].get_top() + UP * 0.1,
                angle=-0.85,
                color=C_AMBER,
                tip_length=0.16,
                stroke_width=2.2,
            )
            lbl = MathTex(r"\div 2", color=C_AMBER).scale(0.72).next_to(arc, UP, buff=0.08)
            arrows.add(arc)
            div_lbls.add(lbl)

        self.play(Create(arrows[0]), FadeIn(div_lbls[0]), run_time=0.9)
        self.play(Create(arrows[1]), FadeIn(div_lbls[1]), run_time=0.9)
        self.wait(2.5)

        self.play(Create(arrows[2]), FadeIn(div_lbls[2]), run_time=1.0)
        self.play(Write(exp_mobs[3]), Write(val_mobs[3]), run_time=1.0)
        zero_rect = SurroundingRectangle(VGroup(exp_mobs[3], val_mobs[3]), color=C_EMERALD, buff=0.2, corner_radius=0.14)
        self.play(Create(zero_rect), run_time=0.8)

        zero_note = fa_text("صفر بار کشش = طولِ واحد دست‌نخورده (یک) باقی می‌ماند!", size=25, color=C_EMERALD).shift(
            DOWN * 0.85
        )
        self.play(FadeIn(zero_note, shift=UP * 0.2), run_time=1.0)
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
            color=C_ROSE,
            buff=0.22,
            corner_radius=0.14,
        )
        self.play(Create(neg_rect), run_time=0.9)
        self.wait(3.2)

        self.play(FadeOut(VGroup(exp_mobs, val_mobs, arrows, div_lbls, zero_rect, neg_rect)), run_time=0.9)

        nl = NumberLine(
            x_range=[-1, 4, 1],
            length=11.0,
            color=C_MUTED,
            include_numbers=True,
            font_size=28,
            include_tip=True,
        ).shift(DOWN * 0.45)

        neg_zone = Line(nl.n2p(-1), nl.n2p(0), stroke_color=C_ROSE, stroke_width=8, stroke_opacity=0.35)
        neg_zone_lbl = fa_text("اعداد منفی (هرگز واردش نمی‌شویم!)", size=22, color=C_ROSE).next_to(
            neg_zone, DOWN, buff=0.58
        )

        shrink_t = ValueTracker(4.0)

        def get_shrink_seg():
            v = shrink_t.get_value()
            p0 = nl.n2p(0)
            pv = nl.n2p(v)
            seg = Line(p0 + UP * 0.35, pv + UP * 0.35, stroke_color=C_EMERALD if v >= 1 else C_ROSE, stroke_width=9)
            dot = Dot(pv + UP * 0.35, color=C_GOLD, radius=0.09)
            return VGroup(seg, dot)

        shrink_vis = always_redraw(get_shrink_seg)

        # قرارگیری نمایشگر دقیقاً بالای ناحیه [0, 1] تا در زمان زوم دوربین در کادر بماند
        anchor_x = nl.n2p(0.45)[0]
        val_display = DecimalNumber(4.000, num_decimal_places=3, color=C_GOLD, font_size=38).move_to([anchor_x + 0.8, 1.05, 0])
        val_display.add_updater(lambda d: d.set_value(shrink_t.get_value()))
        eq_sign = MathTex("=", color=C_MUTED).scale(1.15).next_to(val_display, LEFT, buff=0.18)
        exp_badge = MathTex(r"2^2", color=C_BLUE).scale(1.25).next_to(eq_sign, LEFT, buff=0.18)

        self.play(Create(nl), Create(neg_zone), FadeIn(neg_zone_lbl), run_time=1.3)
        self.play(FadeIn(shrink_vis), FadeIn(exp_badge, eq_sign, val_display), run_time=1.0)
        self.wait(1.8)

        steps = [
            (2.0, r"2^1", C_BLUE, 1.5),
            (1.0, r"2^0", C_EMERALD, 1.6),
            (0.5, r"2^{-1}", C_ROSE, 1.7),
            (0.25, r"2^{-2}", C_ROSE, 1.7),
        ]
        for target_v, tex_s, col, rt in steps:
            new_b = MathTex(tex_s, color=col).scale(1.25).move_to(exp_badge)
            self.play(shrink_t.animate.set_value(target_v), Transform(exp_badge, new_b), run_time=rt)
            self.wait(1.4)

        self.play(
            self.camera.frame.animate.scale(0.55).move_to(nl.n2p(0.45) + UP * 0.25),
            run_time=2.0,
            rate_func=smooth,
        )
        new_b_neg3 = MathTex(r"2^{-3}", color=C_ROSE).scale(1.25).move_to(exp_badge)
        self.play(shrink_t.animate.set_value(0.125), Transform(exp_badge, new_b_neg3), run_time=1.8)
        self.wait(1.8)

        new_b_neg4 = MathTex(r"2^{-4}", color=C_ROSE).scale(1.25).move_to(exp_badge)
        self.play(shrink_t.animate.set_value(0.0625), Transform(exp_badge, new_b_neg4), run_time=1.8)
        self.wait(2.8)

        val_display.clear_updaters()
        self.play(Restore(self.camera.frame), run_time=1.6)
        self.play(FadeOut(VGroup(nl, neg_zone, neg_zone_lbl, shrink_vis, exp_badge, eq_sign, val_display)), run_time=0.8)

        c1 = make_card(r"a^0 = 1 \quad (a \neq 0)", "بدون کشش: عددِ واحد ثابت می‌ماند", C_EMERALD, width=5.8)
        c2 = make_card(r"a^{-n} = \frac{1}{a^n}", "توان منفی = فشرده‌سازی به سمت صفر", C_ROSE, width=5.8)
        cards = VGroup(c1, c2).arrange(RIGHT, buff=0.6).shift(DOWN * 0.15)
        self.play(FadeIn(cards, shift=UP * 0.3), run_time=1.2)
        self.wait(4.5)

        self.clear_foreground(run_time=0.9)


# ==============================================================================
# فصل ۴: شکستن زمان به نیم‌گام‌ها (پیدایش رادیکال از توان کسری — حدود ۶۵ ثانیه)
# ==============================================================================
class Scene4FractionalHalfSteps(StudioScene):
    def construct(self):
        badge = make_badge("فصل سوم: شکستن زمان به نیم‌گام‌ها", C_EMERALD).to_edge(UP, buff=0.42)
        self.play(FadeIn(badge, shift=DOWN * 0.2), run_time=0.9)

        nl = NumberLine(
            x_range=[0, 10, 1],
            length=11.4,
            color=C_MUTED,
            include_numbers=True,
            font_size=26,
            include_tip=True,
        ).shift(DOWN * 0.55)
        self.play(Create(nl), run_time=1.3)

        time_t = ValueTracker(0.0)

        slider_bg = Line(LEFT * 3.0, RIGHT * 3.0, stroke_color=C_DIM, stroke_width=6).shift(UP * 1.95)
        slider_t0 = MathTex("t = 0", color=C_MUTED).scale(0.8).next_to(slider_bg, LEFT, buff=0.25)
        slider_t1 = MathTex("t = 1", color=C_AMBER).scale(0.8).next_to(slider_bg, RIGHT, buff=0.25)

        def get_slider_knob():
            t = time_t.get_value()
            pos = slider_bg.point_from_proportion(t)
            fill_line = Line(slider_bg.get_start(), pos, stroke_color=C_EMERALD, stroke_width=6)
            knob = Dot(pos, color=C_GOLD, radius=0.11)
            return VGroup(fill_line, knob)

        def get_exp_bar():
            t = time_t.get_value()
            val = 9.0 ** t
            p0 = nl.n2p(0)
            pv = nl.n2p(val)
            bar = Line(p0 + UP * 0.42, pv + UP * 0.42, stroke_color=C_EMERALD, stroke_width=10)
            dot = Dot(pv + UP * 0.42, color=C_AMBER, radius=0.11)
            drop = DashedLine(pv + UP * 0.42, pv, color=C_AMBER, stroke_width=2)
            return VGroup(bar, drop, dot)

        slider_knob = always_redraw(get_slider_knob)
        exp_bar = always_redraw(get_exp_bar)

        val_num = DecimalNumber(1.00, num_decimal_places=2, color=C_GOLD, font_size=40).shift(UP * 0.95 + RIGHT * 1.2)
        val_num.add_updater(lambda d: d.set_value(9.0 ** time_t.get_value()))
        t_num = DecimalNumber(0.00, num_decimal_places=2, color=C_EMERALD, font_size=36).shift(UP * 0.95 + LEFT * 1.6)
        t_num.add_updater(lambda d: d.set_value(time_t.get_value()))
        t_lbl = MathTex("t =", color=C_EMERALD).scale(1.0).next_to(t_num, LEFT, buff=0.15)
        v_lbl = MathTex(r"9^t =", color=C_AMBER).scale(1.05).next_to(val_num, LEFT, buff=0.15)

        self.play(
            Create(slider_bg),
            Write(slider_t0),
            Write(slider_t1),
            FadeIn(slider_knob, exp_bar),
            FadeIn(t_lbl, t_num, v_lbl, val_num),
            run_time=1.3,
        )
        self.wait(2.5)

        self.play(time_t.animate.set_value(1.0), run_time=3.0, rate_func=smooth)
        self.wait(2.8)

        self.play(time_t.animate.set_value(0.0), run_time=1.2)
        self.wait(1.2)
        self.play(time_t.animate.set_value(0.5), run_time=2.6, rate_func=smooth)

        mid_marker = Dot(nl.n2p(3), color=C_EMERALD, radius=0.12)
        wrong_mid = Dot(nl.n2p(5), color=C_ROSE, radius=0.09)
        wrong_cross = Cross(wrong_mid, stroke_color=C_ROSE, stroke_width=3).scale(1.8)
        wrong_lbl = fa_text("میانگین جمعی (اشتباه!)", size=20, color=C_ROSE).next_to(wrong_mid, DOWN, buff=0.58)
        right_lbl = fa_text("نیم‌گامِ ضربی!", size=22, color=C_EMERALD).next_to(mid_marker, DOWN, buff=0.58)

        self.play(FadeIn(wrong_mid), Create(wrong_cross), FadeIn(wrong_lbl), run_time=1.2)
        self.wait(2.8)
        self.play(FadeIn(mid_marker), FadeIn(right_lbl), Flash(mid_marker, color=C_EMERALD), run_time=1.2)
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
        proof_half[0].set_color(C_EMERALD)
        proof_half[4].set_color(C_AMBER)
        proof_half[6].set_color(C_GOLD)

        self.play(FadeOut(wrong_mid, wrong_cross, wrong_lbl, right_lbl), run_time=0.7)
        self.play(Write(proof_half[:5]), run_time=2.0)
        self.wait(2.4)
        self.play(Write(proof_half[5:]), run_time=1.6)
        self.wait(4.2)

        val_num.clear_updaters()
        t_num.clear_updaters()
        self.play(
            FadeOut(
                VGroup(nl, slider_bg, slider_t0, slider_t1, slider_knob, exp_bar, t_lbl, t_num, v_lbl, val_num, mid_marker, proof_half)
            ),
            run_time=1.0,
        )

        sub_h = fa_text("شکستن یک گام کامل به سه گام مساوی (ریشه سوم)", size=28, color=C_CYAN).shift(UP * 2.15)
        self.play(FadeIn(sub_h, shift=DOWN * 0.2), run_time=0.9)

        pts = [LEFT * 4.8 + UP * 0.4, LEFT * 1.6 + UP * 0.4, RIGHT * 1.6 + UP * 0.4, RIGHT * 4.8 + UP * 0.4]
        track = Line(pts[0], pts[-1], color=C_DIM, stroke_width=3)
        dots = VGroup(*[Dot(p, color=col, radius=0.11) for p, col in zip(pts, [C_TEXT, C_CYAN, C_AMBER, C_GOLD])])
        val_tags = VGroup(
            MathTex("1", color=C_TEXT).next_to(dots[0], DOWN, buff=0.25),
            MathTex("2", color=C_CYAN).next_to(dots[1], DOWN, buff=0.25),
            MathTex("4", color=C_AMBER).next_to(dots[2], DOWN, buff=0.25),
            MathTex("8", color=C_GOLD).next_to(dots[3], DOWN, buff=0.25),
        )
        exp_tags = VGroup(
            MathTex(r"8^0", color=C_MUTED).scale(0.85).next_to(val_tags[0], DOWN, buff=0.18),
            MathTex(r"8^{\frac{1}{3}}", color=C_CYAN).scale(0.95).next_to(val_tags[1], DOWN, buff=0.18),
            MathTex(r"8^{\frac{2}{3}}", color=C_AMBER).scale(0.95).next_to(val_tags[2], DOWN, buff=0.18),
            MathTex(r"8^{\frac{3}{3}}", color=C_GOLD).scale(0.95).next_to(val_tags[3], DOWN, buff=0.18),
        )

        arcs_3 = VGroup()
        lbls_3 = VGroup()
        for i in range(3):
            a = CurvedArrow(pts[i] + UP * 0.14, pts[i + 1] + UP * 0.14, angle=-0.55, color=C_CYAN, stroke_width=2.8)
            l = MathTex(r"\times \sqrt[3]{8}", color=C_CYAN).scale(0.82).next_to(a, UP, buff=0.12)
            arcs_3.add(a)
            lbls_3.add(l)

        self.play(
            Create(track),
            FadeIn(dots[0], dots[3]),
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

        highlight_23 = SurroundingRectangle(VGroup(dots[2], val_tags[2], exp_tags[2]), color=C_AMBER, buff=0.22, corner_radius=0.16)
        self.play(Create(highlight_23), run_time=0.9)
        self.wait(3.2)

        gen_card = make_card(
            r"a^{\frac{m}{n}} = \sqrt[n]{a^m} = \left(\sqrt[n]{a}\right)^m",
            "مخرج کسر = به چند تکه بشکنیم  |  صورت کسر = چند تکه برداریم",
            C_GOLD,
            width=9.8,
            height=1.75,
        ).to_edge(DOWN, buff=0.35)

        self.play(FadeIn(gen_card, shift=UP * 0.3), run_time=1.2)
        self.wait(5.2)

        self.clear_foreground(run_time=0.9)


# ==============================================================================
# فصل ۵: چهره هندسی رادیکال‌ها و قدرت توانِ توان (حدود ۶۲ ثانیه)
# ==============================================================================
class Scene5GeometricRoots(StudioScene):
    def construct(self):
        badge = make_badge("فصل چهارم: هندسه رادیکال‌ها و توانِ توان", C_PURPLE).to_edge(UP, buff=0.42)
        self.play(FadeIn(badge, shift=DOWN * 0.2), run_time=0.9)

        area_t = ValueTracker(4.0)

        def get_live_square():
            A = area_t.get_value()
            side = math.sqrt(A)
            vis_side = side * 0.85
            return Square(
                side_length=vis_side,
                stroke_color=C_BLUE,
                stroke_width=3.5,
                fill_color=C_BLUE,
                fill_opacity=0.18,
            ).move_to(LEFT * 2.5 + DOWN * 0.15)

        live_sq = always_redraw(get_live_square)

        a_title = fa_text("مساحت مربع", size=24, color=C_MUTED).move_to(RIGHT * 2.8 + UP * 1.45)
        a_dec = DecimalNumber(4.00, num_decimal_places=2, color=C_AMBER, font_size=46).next_to(a_title, DOWN, buff=0.22)
        a_dec.add_updater(lambda d: d.set_value(area_t.get_value()))

        s_title = fa_text("طول ضلع (جذر مساحت)", size=24, color=C_MUTED).move_to(RIGHT * 2.8 + DOWN * 0.3)
        s_dec = DecimalNumber(2.00, num_decimal_places=2, color=C_EMERALD, font_size=46).next_to(s_title, DOWN, buff=0.22)
        s_dec.add_updater(lambda d: d.set_value(math.sqrt(area_t.get_value())))

        sq_formula = MathTex(r"\text{Area} = s^2 \iff s = \sqrt{\text{Area}}", color=C_TEXT).scale(0.95).to_edge(
            DOWN, buff=0.45
        )

        self.play(FadeIn(live_sq), FadeIn(a_title, a_dec, s_title, s_dec), Write(sq_formula), run_time=1.6)
        self.wait(2.8)

        for target_a, pause in [(9.0, 2.8), (16.0, 2.8), (2.0, 3.6)]:
            self.play(area_t.animate.set_value(target_a), run_time=2.4, rate_func=smooth)
            self.wait(pause)

        sqrt2_note = fa_text("ضلعِ مربعی به مساحت ۲ دقیقاً برابر رادیکال ۲ است!", size=24, color=C_EMERALD).next_to(
            sq_formula, UP, buff=0.3
        )
        self.play(FadeIn(sqrt2_note, shift=UP * 0.2), run_time=1.0)
        self.wait(3.5)

        a_dec.clear_updaters()
        s_dec.clear_updaters()
        self.play(FadeOut(VGroup(live_sq, a_title, a_dec, s_title, s_dec, sq_formula, sqrt2_note)), run_time=0.9)

        sub2 = fa_text("قدرت جادویی تبدیل رادیکال به توان کسری", size=30, color=C_GOLD).shift(UP * 2.15)
        self.play(FadeIn(sub2, shift=DOWN * 0.2), run_time=0.9)

        rect_ab = Rectangle(
            width=3.6, height=1.6, stroke_color=C_CYAN, stroke_width=3, fill_color=C_CYAN, fill_opacity=0.16
        ).shift(LEFT * 3.0 + UP * 0.2)
        rect_lbl_w = MathTex("b = 9", color=C_CYAN).scale(0.9).next_to(rect_ab, UP, buff=0.18)
        rect_lbl_h = MathTex("a = 4", color=C_CYAN).scale(0.9).next_to(rect_ab, LEFT, buff=0.18)
        rect_area = MathTex(r"a \cdot b = 36", color=C_TEXT).scale(0.95).move_to(rect_ab)

        sq_eq = Square(
            side_length=2.4, stroke_color=C_EMERALD, stroke_width=3, fill_color=C_EMERALD, fill_opacity=0.16
        ).shift(RIGHT * 3.0 + UP * 0.2)
        sq_lbl = MathTex(r"\sqrt{4} \cdot \sqrt{9} = 6", color=C_EMERALD).scale(0.9).next_to(sq_eq, UP, buff=0.18)
        sq_area = MathTex(r"6^2 = 36", color=C_TEXT).scale(0.95).move_to(sq_eq)

        morph_arrow = Arrow(rect_ab.get_right() + RIGHT * 0.25, sq_eq.get_left() + LEFT * 0.25, color=C_AMBER, stroke_width=4)

        self.play(Create(rect_ab), Write(rect_lbl_w), Write(rect_lbl_h), Write(rect_area), run_time=1.7)
        self.wait(2.4)
        self.play(GrowArrow(morph_arrow), Create(sq_eq), Write(sq_lbl), Write(sq_area), run_time=1.8)
        self.wait(2.8)

        alg_line = MathTex(
            r"\sqrt{a \cdot b}",
            r"=",
            r"(a \cdot b)^{\frac{1}{2}}",
            r"=",
            r"a^{\frac{1}{2}} \cdot b^{\frac{1}{2}}",
            r"=",
            r"\sqrt{a} \cdot \sqrt{b}",
        ).scale(1.05).shift(DOWN * 2.15)
        alg_line[0].set_color(C_CYAN)
        alg_line[2].set_color(C_AMBER)
        alg_line[4].set_color(C_AMBER)
        alg_line[6].set_color(C_EMERALD)

        self.play(Write(alg_line), run_time=2.6)
        self.wait(4.0)

        self.play(
            FadeOut(VGroup(rect_ab, rect_lbl_w, rect_lbl_h, rect_area, sq_eq, sq_lbl, sq_area, morph_arrow, alg_line)),
            run_time=0.9,
        )

        sub3 = fa_text("رادیکال‌های تودرتو؟ فقط قانون توانِ توان را صدا بزنید!", size=28, color=C_PURPLE).move_to(sub2)
        self.play(Transform(sub2, sub3), run_time=0.9)

        pow_rule = make_card(r"(a^m)^n = a^{m \cdot n}", "تکرار کشش‌ها = ضرب کردن توان‌ها", C_PURPLE, width=7.2, height=1.6).shift(
            UP * 0.65
        )
        self.play(FadeIn(pow_rule, shift=UP * 0.25), run_time=1.2)
        self.wait(2.8)

        nested_eq = MathTex(
            r"\sqrt{\sqrt[3]{a}}",
            r"=",
            r"\left(a^{\frac{1}{3}}\right)^{\frac{1}{2}}",
            r"=",
            r"a^{\frac{1}{3} \cdot \frac{1}{2}}",
            r"=",
            r"a^{\frac{1}{6}}",
            r"=",
            r"\sqrt[6]{a}",
        ).scale(1.12).shift(DOWN * 1.45)
        nested_eq[0].set_color(C_PURPLE)
        nested_eq[2].set_color(C_BLUE)
        nested_eq[4].set_color(C_AMBER)
        nested_eq[6].set_color(C_EMERALD)
        nested_eq[8].set_color(C_GOLD)

        self.play(Write(nested_eq[:3]), run_time=1.8)
        self.wait(2.0)
        self.play(Write(nested_eq[3:7]), run_time=1.8)
        self.wait(2.0)
        self.play(Write(nested_eq[7:]), run_time=1.4)
        self.play(Circumscribe(nested_eq[8], color=C_GOLD, fade_out=True), run_time=1.2)
        self.wait(4.4)

        self.clear_foreground(run_time=0.9)


# ==============================================================================
# فصل ۶: تولد منحنی پیوسته و حل معمای 2^(sqrt(2)) (با زوم دوربین — حدود ۶۶ ثانیه)
# ==============================================================================
class Scene6ContinuousCurve(StudioScene):
    def construct(self):
        badge = make_badge("فصل پنجم: حل معمای توان‌های گنگ", C_CYAN).to_edge(UP, buff=0.42)
        self.play(FadeIn(badge, shift=DOWN * 0.2), run_time=0.9)

        axes = Axes(
            x_range=[-3.2, 3.6, 1],
            y_range=[0, 9.5, 1],
            x_length=9.6,
            y_length=5.6,
            axis_config={"color": C_MUTED, "include_numbers": True, "font_size": 24},
            tips=True,
        ).shift(DOWN * 0.35 + LEFT * 0.5)

        x_lbl = MathTex("x", color=C_BLUE).next_to(axes.x_axis.get_end(), RIGHT, buff=0.15)
        y_lbl = MathTex("y = 2^x", color=C_AMBER).next_to(axes.y_axis.get_end(), UP, buff=0.15)

        self.play(Create(axes), Write(x_lbl), Write(y_lbl), run_time=1.6)
        self.wait(2.0)

        int_xs = [-3, -2, -1, 0, 1, 2, 3]
        int_dots = VGroup(*[Dot(axes.c2p(x, 2 ** x), color=C_BLUE, radius=0.085) for x in int_xs])
        step_note = fa_text("گام ۱: فقط توان‌های صحیح", size=23, color=C_BLUE).to_corner(UR, buff=0.5).shift(DOWN * 0.55)

        self.play(LaggedStart(*[FadeIn(d, scale=1.3) for d in int_dots], lag_ratio=0.18), FadeIn(step_note), run_time=2.0)
        self.wait(2.8)

        half_xs = [-2.5, -1.5, -0.5, 0.5, 1.5, 2.5]
        half_dots = VGroup(*[Dot(axes.c2p(x, 2 ** x), color=C_EMERALD, radius=0.075) for x in half_xs])
        self.play(
            LaggedStart(*[FadeIn(d, scale=1.3) for d in half_dots], lag_ratio=0.15),
            Transform(step_note, fa_text("گام ۲: افزودن نیم‌گام‌ها (رادیکال‌ها)", size=23, color=C_EMERALD).move_to(step_note)),
            run_time=2.0,
        )
        self.wait(2.8)

        fine_xs = [k / 8.0 for k in range(-23, 25) if k % 4 != 0]
        fine_dots = VGroup(*[Dot(axes.c2p(x, 2 ** x), color=C_CYAN, radius=0.045) for x in fine_xs])
        self.play(
            LaggedStart(*[FadeIn(d, scale=1.1) for d in fine_dots], lag_ratio=0.03),
            Transform(step_note, fa_text("گام ۳: تمام توان‌های کسری", size=23, color=C_CYAN).move_to(step_note)),
            run_time=2.2,
        )
        self.wait(2.6)

        curve = axes.plot(lambda x: 2 ** x, x_range=[-3.1, 3.22], color=C_BLUE, stroke_width=4.2)
        self.play(
            Create(curve),
            FadeOut(fine_dots),
            FadeOut(half_dots),
            FadeOut(int_dots),
            Transform(step_note, fa_text("تولد منحنی پیوسته نمایی!", size=23, color=C_GOLD).move_to(step_note)),
            run_time=2.4,
        )
        self.wait(2.8)

        x_tracker = ValueTracker(-2.0)

        def get_tracer():
            xv = x_tracker.get_value()
            yv = 2 ** xv
            pt = axes.c2p(xv, yv)
            px = axes.c2p(xv, 0)
            py = axes.c2p(0, yv)
            d_x = DashedLine(pt, px, color=C_AMBER, stroke_width=1.8)
            d_y = DashedLine(pt, py, color=C_EMERALD, stroke_width=1.8)
            dot = Dot(pt, color=C_GOLD, radius=0.09)
            return VGroup(d_x, d_y, dot)

        tracer = always_redraw(get_tracer)

        panel_bg = RoundedRectangle(
            width=3.6, height=1.9, corner_radius=0.18, stroke_color=C_BLUE, stroke_width=1.8, fill_color=C_CARD, fill_opacity=0.92
        ).to_corner(UR, buff=0.45).shift(DOWN * 1.15)

        x_dec = DecimalNumber(-2.000, num_decimal_places=3, color=C_AMBER, font_size=32)
        y_dec = DecimalNumber(0.250, num_decimal_places=3, color=C_EMERALD, font_size=32)
        x_dec.add_updater(lambda d: d.set_value(x_tracker.get_value()))
        y_dec.add_updater(lambda d: d.set_value(2 ** x_tracker.get_value()))

        row_x = VGroup(MathTex("x =", color=C_AMBER).scale(0.85), x_dec).arrange(RIGHT, buff=0.18)
        row_y = VGroup(MathTex("2^x =", color=C_EMERALD).scale(0.85), y_dec).arrange(RIGHT, buff=0.18)
        panel_rows = VGroup(row_x, row_y).arrange(DOWN, aligned_edge=LEFT, buff=0.28).move_to(panel_bg)
        panel = VGroup(panel_bg, panel_rows)

        self.play(FadeIn(tracer), FadeIn(panel), run_time=1.2)
        self.play(x_tracker.animate.set_value(2.8), run_time=4.5, rate_func=smooth)
        self.wait(1.8)

        self.play(
            Transform(step_note, fa_text("پاسخ معمای اول ویدیو!", size=23, color=C_PURPLE).move_to(step_note)),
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

        approx_lbl = MathTex(r"2^{1.4} \approx 2.639", color=C_AMBER).scale(0.62).next_to(target_pt, RIGHT, buff=0.35)
        self.play(Write(approx_lbl), run_time=1.0)
        self.wait(1.8)

        for xv, tex_s, col in [
            (1.41, r"2^{1.41} \approx 2.657", C_CYAN),
            (1.414, r"2^{1.414} \approx 2.6647", C_EMERALD),
            (math.sqrt(2), r"2^{\sqrt{2}} \approx 2.6651\dots", C_PURPLE),
        ]:
            self.play(
                x_tracker.animate.set_value(xv),
                Transform(approx_lbl, MathTex(tex_s, color=col).scale(0.62).next_to(target_pt, RIGHT, buff=0.35)),
                run_time=1.7,
            )
            self.wait(2.0)

        self.play(Flash(target_pt, color=C_GOLD, flash_radius=0.35), run_time=1.1)
        self.wait(3.0)

        x_dec.clear_updaters()
        y_dec.clear_updaters()
        self.play(Restore(self.camera.frame), run_time=1.8)

        closing_note = fa_text(
            "پیوستگی منحنی باعث می‌شود حتی توان‌های گنگ یک مقدار دقیق و یکتا داشته باشند!",
            size=23,
            color=C_GOLD,
        ).to_edge(DOWN, buff=0.32)
        self.play(FadeOut(approx_lbl), FadeIn(closing_note, shift=UP * 0.2), run_time=1.0)
        self.wait(4.6)

        self.clear_foreground(run_time=0.9)


# ==============================================================================
# فصل ۷: اثر انگشت توان‌های کسری و منفی در فیزیک (نیمه‌عمر رادیواکتیو — حدود ۵۵ ثانیه)
# ==============================================================================
class Scene7PhysicsInNature(StudioScene):
    def construct(self):
        badge = make_badge("فصل ششم: در دنیای واقعی و فیزیک", C_AMBER).to_edge(UP, buff=0.42)
        self.play(FadeIn(badge, shift=DOWN * 0.2), run_time=0.9)

        chamber_box = RoundedRectangle(
            width=4.6, height=4.6, corner_radius=0.22, stroke_color=C_EMERALD, stroke_width=2.2, fill_color=C_CARD, fill_opacity=0.9
        ).shift(LEFT * 3.6 + DOWN * 0.25)
        chamber_title = fa_text("نمونه رادیواکتیو (۶۴ اتم)", size=22, color=C_EMERALD).next_to(chamber_box, UP, buff=0.2)

        atoms = VGroup()
        for r in range(8):
            for c in range(8):
                px = chamber_box.get_left()[0] + 0.55 + c * 0.5
                py = chamber_box.get_top()[1] - 0.55 - r * 0.5
                atoms.add(Dot([px, py, 0], radius=0.11, color=C_EMERALD))

        rng = np.random.default_rng(2026)
        decay_order = list(rng.permutation(64))

        axes = Axes(
            x_range=[0, 3.4, 1],
            y_range=[0, 70, 16],
            x_length=5.6,
            y_length=4.4,
            axis_config={"color": C_MUTED, "include_numbers": True, "font_size": 22},
            tips=True,
        ).shift(RIGHT * 2.75 + DOWN * 0.25)

        x_lbl = MathTex(r"t / T", color=C_AMBER).scale(0.85).next_to(axes.x_axis.get_end(), DOWN, buff=0.2)
        y_lbl = MathTex("N(t)", color=C_EMERALD).scale(0.85).next_to(axes.y_axis.get_end(), UP, buff=0.15)
        law_tex = MathTex(r"N(t) = N_0 \cdot 2^{-\frac{t}{T}}", color=C_GOLD).scale(1.05).next_to(axes, UP, buff=0.25)

        self.play(
            Create(chamber_box),
            FadeIn(chamber_title),
            LaggedStart(*[FadeIn(a, scale=0.6) for a in atoms], lag_ratio=0.015),
            Create(axes),
            Write(x_lbl),
            Write(y_lbl),
            run_time=2.4,
        )
        self.play(Write(law_tex), run_time=1.4)
        self.wait(3.2)

        decayed_count = 0

        def decay_to(target_remaining):
            nonlocal decayed_count
            target_decayed = 64 - target_remaining
            anims = []
            for idx in decay_order[decayed_count:target_decayed]:
                anims.append(atoms[idx].animate.set_color(C_DIM).scale(0.65))
            decayed_count = target_decayed
            return anims

        pt0 = Dot(axes.c2p(0, 64), color=C_EMERALD, radius=0.09)
        self.play(FadeIn(pt0), run_time=0.8)
        self.wait(2.0)

        seg1 = axes.plot(lambda t: 64 * (2 ** (-t)), x_range=[0, 1], color=C_AMBER, stroke_width=3.5)
        pt1 = Dot(axes.c2p(1, 32), color=C_AMBER, radius=0.09)
        lbl_t1 = MathTex(r"t=1T \Rightarrow 64 \cdot 2^{-1} = 32", color=C_AMBER).scale(0.88).to_edge(DOWN, buff=0.35)
        self.play(*decay_to(32), Create(seg1), FadeIn(pt1), Write(lbl_t1), run_time=2.3)
        self.wait(3.2)

        seg2 = axes.plot(lambda t: 64 * (2 ** (-t)), x_range=[1, 2], color=C_AMBER, stroke_width=3.5)
        pt2 = Dot(axes.c2p(2, 16), color=C_AMBER, radius=0.09)
        lbl_t2 = MathTex(r"t=2T \Rightarrow 64 \cdot 2^{-2} = 16", color=C_AMBER).scale(0.88).to_edge(DOWN, buff=0.35)
        self.play(*decay_to(16), Create(seg2), FadeIn(pt2), Transform(lbl_t1, lbl_t2), run_time=2.3)
        self.wait(3.0)

        seg3 = axes.plot(lambda t: 64 * (2 ** (-t)), x_range=[2, 3], color=C_AMBER, stroke_width=3.5)
        pt3 = Dot(axes.c2p(3, 8), color=C_AMBER, radius=0.09)
        lbl_t3 = MathTex(r"t=3T \Rightarrow 64 \cdot 2^{-3} = 8", color=C_AMBER).scale(0.88).to_edge(DOWN, buff=0.35)
        self.play(*decay_to(8), Create(seg3), FadeIn(pt3), Transform(lbl_t1, lbl_t3), run_time=2.3)
        self.wait(3.2)

        # چالش فیزیکی: بعد از نصفِ یک نیمه‌عمر چه اتفاقی می‌افتد؟
        reset_anims = [atoms[idx].animate.set_color(C_EMERALD).scale(1 / 0.65) for idx in decay_order[:decayed_count]]
        decayed_count = 0
        self.play(*reset_anims, FadeOut(lbl_t1), run_time=1.4)
        self.wait(1.8)

        wrong_line = DashedLine(axes.c2p(0, 64), axes.c2p(1, 32), color=C_ROSE, stroke_width=2.5)
        wrong_dot = Dot(axes.c2p(0.5, 48), color=C_ROSE, radius=0.09)
        wrong_txt = MathTex(r"75\% \; (48)", color=C_ROSE).scale(0.75).next_to(wrong_dot, UR, buff=0.14)
        wrong_x = Cross(wrong_txt, stroke_color=C_ROSE, stroke_width=3)

        self.play(Create(wrong_line), FadeIn(wrong_dot), Write(wrong_txt), run_time=1.6)
        self.wait(3.0)
        self.play(Create(wrong_x), run_time=0.9)
        self.wait(2.2)

        true_dot = Dot(axes.c2p(0.5, 64 / math.sqrt(2)), color=C_CYAN, radius=0.11)
        true_drop = DashedLine(axes.c2p(0.5, 0), axes.c2p(0.5, 64 / math.sqrt(2)), color=C_CYAN, stroke_width=2)
        true_eq = MathTex(
            r"t = \frac{1}{2}T \implies N_0 \cdot 2^{-\frac{1}{2}} = \frac{N_0}{\sqrt{2}} \approx 70.7\%",
            color=C_CYAN,
        ).scale(0.92).to_edge(DOWN, buff=0.35)

        self.play(
            *decay_to(45),
            Create(true_drop),
            FadeIn(true_dot),
            Flash(true_dot, color=C_CYAN),
            Write(true_eq),
            run_time=2.5,
        )
        self.wait(5.5)

        self.clear_foreground(run_time=0.9)


# ==============================================================================
# فصل ۸: نقشه یکپارچه و قلاب اپیزود بعدی (حدود ۵۶ ثانیه)
# ==============================================================================
class Scene8GrandSynthesis(StudioScene):
    def construct(self):
        badge = make_badge("جمع‌بندی: یک قانون برای تمام جهان", C_GOLD).to_edge(UP, buff=0.42)
        self.play(FadeIn(badge, shift=DOWN * 0.2), run_time=0.9)

        core_circle = RoundedRectangle(
            width=4.3,
            height=1.5,
            corner_radius=0.3,
            stroke_color=C_GOLD,
            stroke_width=3.2,
            fill_color=C_CARD,
            fill_opacity=0.96,
        ).move_to(ORIGIN + DOWN * 0.1)
        core_tex = MathTex(r"a^{x + y} = a^x \cdot a^y", color=C_GOLD).scale(1.12).move_to(core_circle)
        core = VGroup(core_circle, core_tex)

        self.play(FadeIn(core, scale=0.85), run_time=1.3)
        self.wait(2.8)

        branches_data = [
            (r"a^0 = 1", "صفر گام", C_EMERALD, [-4.5, 2.0, 0]),
            (r"a^{-n} = \frac{1}{a^n}", "گام به عقب", C_ROSE, [-4.75, -0.1, 0]),
            (r"(a^m)^n = a^{m \cdot n}", "بسته‌های تکراری", C_PURPLE, [-4.5, -2.2, 0]),
            (r"a^{\frac{1}{n}} = \sqrt[n]{a}", "شکستن گام", C_CYAN, [4.5, 2.0, 0]),
            (r"a^{\frac{m}{n}} = \sqrt[n]{a^m}", "توان و فرجه", C_BLUE, [4.75, -0.1, 0]),
            (r"a^{\sqrt{2}}", "پیوستگی کامل", C_AMBER, [4.5, -2.2, 0]),
        ]

        branch_nodes = VGroup()
        branch_lines = VGroup()

        for tex_s, fa_s, col, pos in branches_data:
            node = make_card(
                tex_s,
                fa_s,
                col,
                width=3.45,
                height=1.38,
                formula_scale=0.88,
                sub_size=19,
            ).move_to(pos)
            start = core_circle.get_left() if pos[0] < 0 else core_circle.get_right()
            end = node.get_right() if pos[0] < 0 else node.get_left()
            conn = Line(start, end, stroke_color=col, stroke_width=2.4, stroke_opacity=0.75)
            branch_lines.add(conn)
            branch_nodes.add(node)

        for conn, node in zip(branch_lines, branch_nodes):
            self.play(Create(conn), FadeIn(node, scale=0.9), run_time=1.2)
            self.wait(1.8)

        self.play(Indicate(core, color=C_GOLD, scale_factor=1.06), run_time=1.4)
        self.wait(4.5)

        self.clear_foreground(run_time=1.0)

        teaser_q = fa_text("اما یک معمای بزرگ‌تر هنوز باقی مانده...", size=32, color=C_MUTED).shift(UP * 1.95)
        self.play(FadeIn(teaser_q, shift=DOWN * 0.2), run_time=1.2)
        self.wait(2.4)

        imag_exp = MathTex(r"2^i = \; ?", color=C_PURPLE).scale(2.0).shift(UP * 0.45)
        self.play(Write(imag_exp), run_time=1.7)
        self.wait(2.8)

        unit_circle = Circle(radius=1.25, stroke_color=C_BLUE, stroke_width=2.2, stroke_opacity=0.65).shift(DOWN * 1.55)
        angle_t = ValueTracker(0.0)

        def get_rot_vec():
            ang = angle_t.get_value()
            center = unit_circle.get_center()
            tip = center + np.array([1.25 * math.cos(ang), 1.25 * math.sin(ang), 0.0])
            vec = Arrow(center, tip, buff=0, color=C_GOLD, stroke_width=4, max_tip_length_to_length_ratio=0.18)
            dot = Dot(tip, color=C_PURPLE, radius=0.09)
            return VGroup(vec, dot)

        rot_vec = always_redraw(get_rot_vec)
        hint_fa = fa_text("وقتی توان موهومی شود، فضا دیگر کش نمی‌آید... می‌چرخد!", size=26, color=C_CYAN).to_edge(
            DOWN, buff=0.35
        )

        self.play(Create(unit_circle), FadeIn(rot_vec), run_time=1.3)
        self.play(angle_t.animate.set_value(2 * math.pi), FadeIn(hint_fa, shift=UP * 0.2), run_time=3.8, rate_func=smooth)
        self.wait(3.2)

        outro = fa_text("سابسکرایب کنید تا در اپیزود بعدی این راز را باز کنیم!", size=26, color=C_GOLD).move_to(hint_fa)
        self.play(Transform(hint_fa, outro), run_time=1.1)
        self.wait(4.5)

        self.clear_foreground(run_time=1.0)
