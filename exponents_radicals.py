import numpy as np
from manim import *

# ==============================================================================
# پالت رنگی (بک‌گراند مشکی عمیق + هاله نوری + شبکه محو) و تنظیمات فونت
# ==============================================================================
BG_COLOR = "#000000"
C_TEXT = "#F8FAFC"
C_MUTED = "#94A3B8"
C_BLUE = "#38BDF8"
C_AMBER = "#F59E0B"
C_ROSE = "#F43F5E"
C_EMERALD = "#10B981"
C_PURPLE = "#A855F7"
C_CARD = "#0B0F17"
C_GRID = "#38BDF8"

PERSIAN_FONT = "Vazirmatn"


def fa_text(content: str, size: int = 34, color=C_TEXT, weight: str = "NORMAL") -> Text:
    return Text(content, font=PERSIAN_FONT, font_size=size, color=color, weight=weight)


def build_radial_glow_image(width: int = 1920, height: int = 1080) -> ImageMobject:
    """ساخت پس‌زمینه مشکی با هاله نوری نرم در مرکز و وینیت در گوشه‌ها (بدون باندینگ رنگی)"""
    y, x = np.mgrid[0:height, 0:width].astype(np.float32)
    nx = (x / (width - 1)) * 2.0 - 1.0
    ny = (y / (height - 1)) * 2.0 - 1.0

    # هاله اصلی نرم در مرکز که به سمت گوشه‌ها به مشکی خالص می‌رسد
    r2_main = (nx * 0.95) ** 2 + (ny * 1.15) ** 2
    glow_center = np.exp(-r2_main * 2.2)

    # هاله فرعی بسیار ملایم برای عمق سینمایی
    r2_accent = ((nx + 0.35) * 1.1) ** 2 + ((ny + 0.25) * 1.3) ** 2
    glow_accent = np.exp(-r2_accent * 3.0) * 0.35

    r = glow_center * 10.0 + glow_accent * 14.0
    g = glow_center * 24.0 + glow_accent * 12.0
    b = glow_center * 44.0 + glow_accent * 32.0

    # دیترینگ ملایم برای حذف خطوط پله‌ای (Color Banding) در نمایشگرها و یوتیوب
    rng = np.random.default_rng(42)
    dither = rng.uniform(-0.5, 0.5, size=(height, width)).astype(np.float32)

    pixels = np.zeros((height, width, 3), dtype=np.uint8)
    pixels[:, :, 0] = np.clip(r + dither, 0, 255).astype(np.uint8)
    pixels[:, :, 1] = np.clip(g + dither, 0, 255).astype(np.uint8)
    pixels[:, :, 2] = np.clip(b + dither, 0, 255).astype(np.uint8)

    bg_img = ImageMobject(pixels)
    bg_img.stretch_to_fit_width(config.frame_width)
    bg_img.stretch_to_fit_height(config.frame_height)
    bg_img.move_to(ORIGIN)
    bg_img.set_z_index(-100)
    return bg_img


def build_subtle_grid_layer(step: float = 1.0) -> VGroup:
    """ساخت شبکه مختصاتی و نقطه‌ای برداری (شارپ در 8K) با محوشدگی تدریجی در گوشه‌ها"""
    fw = config.frame_width
    fh = config.frame_height
    half_w = fw / 2.0
    half_h = fh / 2.0

    grid_group = VGroup()

    x_vals = np.arange(-int(half_w), int(half_w) + 1, step)
    y_vals = np.arange(-int(half_h), int(half_h) + 1, step)

    # خطوط شبکه بسیار ظریف و محو
    for x in x_vals:
        falloff = float(np.exp(-((x / half_w) ** 2) * 1.4))
        line = Line(
            start=[x, -half_h, 0],
            end=[x, half_h, 0],
            stroke_color=C_GRID,
            stroke_width=0.9,
            stroke_opacity=0.055 * falloff,
        )
        grid_group.add(line)

    for y in y_vals:
        falloff = float(np.exp(-((y / half_h) ** 2) * 1.4))
        line = Line(
            start=[-half_w, y, 0],
            end=[half_w, y, 0],
            stroke_color=C_GRID,
            stroke_width=0.9,
            stroke_opacity=0.055 * falloff,
        )
        grid_group.add(line)

    # نقاط ظریف روی تقاطع‌های شبکه با محوشدگی شعاعی به سمت لبه‌ها
    for x in x_vals:
        for y in y_vals:
            r2 = (x / half_w) ** 2 + (y / half_h) ** 2
            dot_opacity = float(0.18 * np.exp(-r2 * 1.8))
            if dot_opacity > 0.015:
                dot = Dot(
                    point=[x, y, 0],
                    radius=0.02,
                    color=C_GRID,
                    fill_opacity=dot_opacity,
                    stroke_width=0,
                )
                grid_group.add(dot)

    grid_group.set_z_index(-50)
    return grid_group


def make_factor_box(label: str, color=C_BLUE, width=1.05, height=0.8) -> VGroup:
    rect = RoundedRectangle(
        width=width,
        height=height,
        corner_radius=0.15,
        stroke_color=color,
        stroke_width=2.5,
        fill_color=color,
        fill_opacity=0.16,
    )
    txt = MathTex(label, color=C_TEXT).scale(1.0)
    return VGroup(rect, txt)


def make_law_card(formula_tex: str, subtitle_fa: str, accent_color=C_BLUE, width=5.6) -> VGroup:
    card = RoundedRectangle(
        width=width,
        height=1.65,
        corner_radius=0.2,
        stroke_color=accent_color,
        stroke_width=2.5,
        fill_color=C_CARD,
        fill_opacity=0.92,
    )
    formula = MathTex(formula_tex, color=C_TEXT).scale(1.05).move_to(card.get_center() + UP * 0.25)
    sub = fa_text(subtitle_fa, size=22, color=accent_color).move_to(card.get_center() + DOWN * 0.48)
    return VGroup(card, formula, sub)


class BaseMathScene(Scene):
    def setup(self):
        self.camera.background_color = BG_COLOR
        self.bg_glow = build_radial_glow_image()
        self.bg_grid = build_subtle_grid_layer(step=1.0)
        self.bg_mobjects = {self.bg_glow, self.bg_grid}
        self.add(self.bg_glow, self.bg_grid)

    def clear_scene(self, run_time=0.7):
        fg_mobjects = [m for m in self.mobjects if m not in self.bg_mobjects]
        if fg_mobjects:
            self.play(*[FadeOut(m, shift=DOWN * 0.2) for m in fg_mobjects], run_time=run_time)


# ==============================================================================
# صحنه ۱: مقدمه و قلاب مفهومی
# ==============================================================================
class Scene1Intro(BaseMathScene):
    def construct(self):
        title = fa_text("قوانین توان و رادیکال", size=52, color=C_TEXT, weight="BOLD").shift(UP * 1.4)
        subtitle = fa_text("یک زبان مشترک، بدون حفظ کردن فرمول!", size=30, color=C_BLUE).next_to(title, DOWN, buff=0.45)
        line = Line(LEFT * 3.5, RIGHT * 3.5, stroke_color=C_BLUE, stroke_width=2).next_to(subtitle, DOWN, buff=0.5)

        exp_form = MathTex(r"a^{\frac{m}{n}}", color=C_AMBER).scale(1.8).shift(DOWN * 1.4)
        rad_form = MathTex(r"\sqrt[n]{a^m}", color=C_EMERALD).scale(1.8).shift(DOWN * 1.4)

        self.play(FadeIn(title, shift=DOWN * 0.3), run_time=1.0)
        self.play(FadeIn(subtitle, shift=UP * 0.2), GrowFromCenter(line), run_time=0.9)
        self.play(Write(exp_form), run_time=1.0)
        self.wait(1.0)

        self.play(TransformMatchingShapes(exp_form, rad_form), run_time=1.2)
        self.wait(1.2)
        self.play(TransformMatchingShapes(rad_form, exp_form), run_time=1.0)
        self.wait(1.0)

        self.clear_scene()


# ==============================================================================
# صحنه ۲: قانون ضرب توان‌های هم‌پایه
# ==============================================================================
class Scene2ProductRule(BaseMathScene):
    def construct(self):
        header = fa_text("۱. ضرب توان‌های هم‌پایه", size=38, color=C_BLUE, weight="BOLD").to_edge(UP, buff=0.45)
        self.play(FadeIn(header, shift=DOWN * 0.2))

        left_boxes = VGroup(*[make_factor_box("2", C_BLUE) for _ in range(2)]).arrange(RIGHT, buff=0.35)
        dot_mul = MathTex(r"\cdot", color=C_TEXT).scale(1.5)
        right_boxes = VGroup(*[make_factor_box("2", C_AMBER) for _ in range(3)]).arrange(RIGHT, buff=0.35)

        VGroup(left_boxes, dot_mul, right_boxes).arrange(RIGHT, buff=0.45).shift(UP * 1.1)

        brace_left = Brace(left_boxes, DOWN, color=C_BLUE)
        label_left = MathTex("2^2", color=C_BLUE).next_to(brace_left, DOWN, buff=0.18)

        brace_right = Brace(right_boxes, DOWN, color=C_AMBER)
        label_right = MathTex("2^3", color=C_AMBER).next_to(brace_right, DOWN, buff=0.18)

        self.play(LaggedStart(*[FadeIn(b, scale=0.8) for b in left_boxes], lag_ratio=0.2))
        self.play(GrowFromCenter(brace_left), Write(label_left))
        self.wait(0.5)

        self.play(FadeIn(dot_mul), LaggedStart(*[FadeIn(b, scale=0.8) for b in right_boxes], lag_ratio=0.2))
        self.play(GrowFromCenter(brace_right), Write(label_right))
        self.wait(1.0)

        merged_boxes = VGroup(*left_boxes, *right_boxes)
        self.play(
            FadeOut(dot_mul),
            FadeOut(brace_left),
            FadeOut(label_left),
            FadeOut(brace_right),
            FadeOut(label_right),
            merged_boxes.animate.arrange(RIGHT, buff=0.35).move_to(UP * 1.1),
            run_time=1.0,
        )

        brace_total = Brace(merged_boxes, DOWN, color=C_EMERALD)
        label_total = MathTex(r"2^{2+3} = 2^5", color=C_EMERALD).scale(1.1).next_to(brace_total, DOWN, buff=0.2)
        self.play(GrowFromCenter(brace_total), Write(label_total))
        self.wait(1.2)

        eq_step = MathTex(r"2^2", r"\cdot", r"2^3", r"=", r"2^{2+3}").scale(1.2).shift(DOWN * 1.15)
        eq_step[0].set_color(C_BLUE)
        eq_step[2].set_color(C_AMBER)
        eq_step[4].set_color(C_EMERALD)

        self.play(Write(eq_step), run_time=1.0)
        self.wait(0.8)

        law_card = make_law_card(r"a^m \cdot a^n = a^{m+n}", "ضربِ پایه‌های برابر = جمعِ توان‌ها", C_BLUE, width=6.4)
        law_card.shift(DOWN * 2.55)
        self.play(FadeIn(law_card, shift=UP * 0.3), run_time=0.9)
        self.wait(1.8)

        self.clear_scene()


# ==============================================================================
# صحنه ۳: راز توان صفر و توان منفی
# ==============================================================================
class Scene3ZeroAndNegative(BaseMathScene):
    def construct(self):
        header = fa_text("۲. راز توان صفر و توان منفی", size=38, color=C_ROSE, weight="BOLD").to_edge(UP, buff=0.45)
        self.play(FadeIn(header, shift=DOWN * 0.2))

        exps = [r"2^3", r"2^2", r"2^1", r"2^0", r"2^{-1}", r"2^{-2}"]
        vals = [r"8", r"4", r"2", r"1", r"\frac{1}{2}", r"\frac{1}{4}"]
        xs = [-5.0, -3.0, -1.0, 1.0, 3.0, 5.0]

        exp_mobs = VGroup()
        val_mobs = VGroup()

        for i, (e_str, v_str, x) in enumerate(zip(exps, vals, xs)):
            color = C_BLUE if i < 3 else (C_EMERALD if i == 3 else C_ROSE)
            exp_mobs.add(MathTex(e_str, color=color).scale(1.15).move_to([x, 1.05, 0]))
            val_mobs.add(MathTex(v_str, color=C_TEXT).scale(1.05).move_to([x, 0.1, 0]))

        self.play(
            LaggedStart(*[FadeIn(exp_mobs[i], shift=DOWN * 0.2) for i in range(3)], lag_ratio=0.25),
            LaggedStart(*[FadeIn(val_mobs[i], shift=UP * 0.2) for i in range(3)], lag_ratio=0.25),
            run_time=1.3,
        )
        self.wait(0.8)

        arrows = VGroup()
        div_labels = VGroup()
        for i in range(5):
            start = exp_mobs[i].get_top() + UP * 0.12
            end = exp_mobs[i + 1].get_top() + UP * 0.12
            arc = CurvedArrow(start, end, angle=-0.85, color=C_AMBER, tip_length=0.18, stroke_width=2.5)
            lbl = MathTex(r"\div 2", color=C_AMBER).scale(0.75).next_to(arc, UP, buff=0.1)
            arrows.add(arc)
            div_labels.add(lbl)

        self.play(Create(arrows[0]), FadeIn(div_labels[0]), run_time=0.7)
        self.play(Create(arrows[1]), FadeIn(div_labels[1]), run_time=0.7)
        self.wait(0.9)

        self.play(Create(arrows[2]), FadeIn(div_labels[2]), run_time=0.8)
        self.play(Write(exp_mobs[3]), Write(val_mobs[3]), run_time=0.8)

        zero_box = SurroundingRectangle(VGroup(exp_mobs[3], val_mobs[3]), color=C_EMERALD, buff=0.22, corner_radius=0.15)
        self.play(Create(zero_box), run_time=0.7)
        self.wait(1.3)

        for i in [3, 4]:
            self.play(Create(arrows[i]), FadeIn(div_labels[i]), run_time=0.7)
            self.play(Write(exp_mobs[i + 1]), Write(val_mobs[i + 1]), run_time=0.7)

        neg_box = SurroundingRectangle(
            VGroup(exp_mobs[4], exp_mobs[5], val_mobs[4], val_mobs[5]),
            color=C_ROSE,
            buff=0.22,
            corner_radius=0.15,
        )
        self.play(Create(neg_box), run_time=0.7)
        self.wait(1.2)

        card_zero = make_law_card(r"a^0 = 1 \quad (a \neq 0)", "نتیجه یک گام تقسیم از توان ۱", C_EMERALD, width=5.6)
        card_neg = make_law_card(r"a^{-n} = \frac{1}{a^n}", "توان منفی = معکوس کردن (تقسیم)", C_ROSE, width=5.6)
        cards = VGroup(card_zero, card_neg).arrange(RIGHT, buff=0.7).shift(DOWN * 2.15)

        self.play(FadeIn(cards, shift=UP * 0.3), run_time=1.0)
        self.wait(2.0)

        self.clear_scene()


# ==============================================================================
# صحنه ۴: قانون توانِ توان
# ==============================================================================
class Scene4PowerOfPower(BaseMathScene):
    def construct(self):
        header = fa_text("۳. توانِ توان (بسته‌های تکراری)", size=38, color=C_PURPLE, weight="BOLD").to_edge(UP, buff=0.45)
        self.play(FadeIn(header, shift=DOWN * 0.2))

        expr = MathTex(r"\left(", r"2^3", r"\right)", r"^2").scale(1.4).shift(UP * 1.9)
        expr[1].set_color(C_BLUE)
        expr[3].set_color(C_PURPLE)
        self.play(Write(expr))
        self.wait(0.7)

        def make_pack():
            inner = VGroup(*[make_factor_box("2", C_BLUE, width=0.8, height=0.7) for _ in range(3)]).arrange(
                RIGHT, buff=0.22
            )
            frame = DashedVMobject(
                RoundedRectangle(
                    width=inner.width + 0.55,
                    height=inner.height + 0.55,
                    corner_radius=0.2,
                    stroke_color=C_PURPLE,
                    stroke_width=2.5,
                ),
                num_dashes=28,
            )
            return VGroup(frame, inner)

        pack1 = make_pack()
        pack2 = make_pack()
        mul_sign = MathTex(r"\cdot", color=C_TEXT).scale(1.5)
        VGroup(pack1, mul_sign, pack2).arrange(RIGHT, buff=0.45).shift(UP * 0.15)

        pack1_center = pack1.copy().move_to(UP * 0.15)
        self.play(FadeIn(pack1_center, scale=0.85), run_time=0.9)
        self.wait(0.6)

        self.play(
            ReplacementTransform(pack1_center, pack1),
            FadeIn(mul_sign),
            FadeIn(pack2, shift=RIGHT * 0.5),
            run_time=1.0,
        )
        self.wait(1.0)

        all_six = VGroup(*pack1[1], *pack2[1])
        self.play(
            FadeOut(pack1[0]),
            FadeOut(pack2[0]),
            FadeOut(mul_sign),
            all_six.animate.arrange(RIGHT, buff=0.3).move_to(UP * 0.15),
            run_time=1.0,
        )

        brace_six = Brace(all_six, DOWN, color=C_PURPLE)
        lbl_six = MathTex(r"2^{3 \times 2} = 2^6", color=C_PURPLE).scale(1.15).next_to(brace_six, DOWN, buff=0.2)
        self.play(GrowFromCenter(brace_six), Write(lbl_six), run_time=0.9)
        self.wait(1.2)

        law_card = make_law_card(r"(a^m)^n = a^{m \cdot n}", "تکرار بسته‌های ضرب = ضرب کردن توان‌ها", C_PURPLE, width=6.6)
        law_card.shift(DOWN * 2.45)
        self.play(FadeIn(law_card, shift=UP * 0.3), run_time=0.9)
        self.wait(1.8)

        self.clear_scene()


# ==============================================================================
# صحنه ۵: پل طلایی به رادیکال‌ها
# ==============================================================================
class Scene5RadicalsBridge(BaseMathScene):
    def construct(self):
        header = fa_text("۴. رادیکال چیست؟ توانِ کسری!", size=38, color=C_EMERALD, weight="BOLD").to_edge(UP, buff=0.45)
        self.play(FadeIn(header, shift=DOWN * 0.2))

        line = Line(LEFT * 4.2, RIGHT * 4.2, color=C_MUTED, stroke_width=2).shift(UP * 1.15)
        dot_1 = Dot(LEFT * 4.2 + UP * 1.15, color=C_TEXT, radius=0.09)
        dot_mid = Dot(UP * 1.15, color=C_EMERALD, radius=0.09)
        dot_9 = Dot(RIGHT * 4.2 + UP * 1.15, color=C_AMBER, radius=0.09)

        lbl_1 = MathTex("1", color=C_TEXT).next_to(dot_1, LEFT, buff=0.25)
        lbl_9 = MathTex("9", color=C_AMBER).next_to(dot_9, RIGHT, buff=0.25)
        lbl_q = MathTex("?", color=C_EMERALD).scale(1.2).next_to(dot_mid, DOWN, buff=0.25)

        full_arc = CurvedArrow(
            dot_1.get_top() + UP * 0.1,
            dot_9.get_top() + UP * 0.1,
            angle=-0.45,
            color=C_AMBER,
            stroke_width=3,
        )
        full_lbl = MathTex(r"\times 9^1", color=C_AMBER).next_to(full_arc, UP, buff=0.15)

        self.play(Create(line), FadeIn(dot_1, dot_9), Write(lbl_1), Write(lbl_9))
        self.play(Create(full_arc), Write(full_lbl), run_time=1.0)
        self.wait(1.0)

        half_arc_1 = CurvedArrow(
            dot_1.get_bottom() + DOWN * 0.08,
            dot_mid.get_bottom() + DOWN * 0.08,
            angle=0.55,
            color=C_EMERALD,
            stroke_width=2.8,
        )
        half_arc_2 = CurvedArrow(
            dot_mid.get_bottom() + DOWN * 0.08,
            dot_9.get_bottom() + DOWN * 0.08,
            angle=0.55,
            color=C_EMERALD,
            stroke_width=2.8,
        )
        half_lbl_1 = MathTex(r"\times 9^{\frac{1}{2}}", color=C_EMERALD).scale(0.9).next_to(half_arc_1, DOWN, buff=0.15)
        half_lbl_2 = MathTex(r"\times 9^{\frac{1}{2}}", color=C_EMERALD).scale(0.9).next_to(half_arc_2, DOWN, buff=0.15)

        self.play(FadeIn(dot_mid), Write(lbl_q))
        self.play(Create(half_arc_1), Write(half_lbl_1), run_time=0.8)
        self.play(Create(half_arc_2), Write(half_lbl_2), run_time=0.8)
        self.wait(1.0)

        proof_1 = MathTex(
            r"9^{\frac{1}{2}} \cdot 9^{\frac{1}{2}}", r"=", r"9^{\frac{1}{2} + \frac{1}{2}}", r"=", r"9^1 = 9"
        ).scale(1.05).shift(DOWN * 1.45)
        proof_1[0].set_color(C_EMERALD)
        proof_1[4].set_color(C_AMBER)

        self.play(Write(proof_1), run_time=1.4)
        self.wait(1.0)

        lbl_3 = MathTex("3", color=C_EMERALD).scale(1.25).move_to(lbl_q)
        proof_2 = MathTex(r"\implies \quad 9^{\frac{1}{2}} = \sqrt{9} = 3", color=C_TEXT).scale(1.15).shift(DOWN * 2.55)
        proof_2_box = SurroundingRectangle(proof_2, color=C_EMERALD, buff=0.2, corner_radius=0.15)

        self.play(ReplacementTransform(lbl_q, lbl_3), run_time=0.8)
        self.play(Write(proof_2), Create(proof_2_box), run_time=1.0)
        self.wait(1.8)

        self.clear_scene(run_time=0.6)
        header2 = fa_text("۴. تعمیم قانون رادیکال‌ها", size=38, color=C_EMERALD, weight="BOLD").to_edge(UP, buff=0.45)
        self.play(FadeIn(header2))

        card_root = make_law_card(r"a^{\frac{1}{n}} = \sqrt[n]{a}", "ریشه nام = شکستن گام به n بخش برابر", C_EMERALD, width=5.7)
        card_gen = make_law_card(
            r"a^{\frac{m}{n}} = \sqrt[n]{a^m} = \left(\sqrt[n]{a}\right)^m",
            "صورت کسر = توان | مخرج کسر = فرجه رادیکال",
            C_AMBER,
            width=6.3,
        )
        VGroup(card_root, card_gen).arrange(RIGHT, buff=0.5).shift(UP * 0.85)

        self.play(FadeIn(card_root, shift=UP * 0.25), run_time=0.9)
        self.wait(0.8)
        self.play(FadeIn(card_gen, shift=UP * 0.25), run_time=0.9)
        self.wait(1.2)

        bonus_title = fa_text("نتیجه شگفت‌انگیز: هر قانون رادیکال خودبه‌خود ثابت می‌شود!", size=26, color=C_BLUE).shift(
            DOWN * 0.95
        )
        bonus_eq = MathTex(
            r"\sqrt{a \cdot b}",
            r"=",
            r"(a \cdot b)^{\frac{1}{2}}",
            r"=",
            r"a^{\frac{1}{2}} \cdot b^{\frac{1}{2}}",
            r"=",
            r"\sqrt{a} \cdot \sqrt{b}",
        ).scale(1.1).shift(DOWN * 2.05)
        bonus_eq[0].set_color(C_EMERALD)
        bonus_eq[2].set_color(C_BLUE)
        bonus_eq[4].set_color(C_BLUE)
        bonus_eq[6].set_color(C_AMBER)

        self.play(FadeIn(bonus_title, shift=UP * 0.2))
        self.play(Write(bonus_eq), run_time=2.0)
        self.wait(2.2)

        self.clear_scene()


# ==============================================================================
# صحنه ۶: نقشه یکپارچه و جمع‌بندی
# ==============================================================================
class Scene6UnifiedSummary(BaseMathScene):
    def construct(self):
        header = fa_text("نقشه یکپارچه قوانین توان و رادیکال", size=40, color=C_TEXT, weight="BOLD").to_edge(UP, buff=0.45)
        self.play(FadeIn(header, shift=DOWN * 0.2))

        left_bg = RoundedRectangle(
            width=5.6, height=4.8, corner_radius=0.22, stroke_color=C_BLUE, stroke_width=2, fill_color=C_CARD, fill_opacity=0.92
        )
        left_title = fa_text("قوانین توان", size=28, color=C_BLUE, weight="BOLD").move_to(left_bg.get_top() + DOWN * 0.5)
        left_items = VGroup(
            MathTex(r"a^m \cdot a^n = a^{m+n}"),
            MathTex(r"\frac{a^m}{a^n} = a^{m-n}"),
            MathTex(r"(a^m)^n = a^{m \cdot n}"),
            MathTex(r"a^0 = 1 \ , \quad a^{-n} = \frac{1}{a^n}"),
        ).arrange(DOWN, buff=0.45).move_to(left_bg.get_center() + DOWN * 0.35)
        left_col = VGroup(left_bg, left_title, left_items)

        right_bg = RoundedRectangle(
            width=5.6, height=4.8, corner_radius=0.22, stroke_color=C_EMERALD, stroke_width=2, fill_color=C_CARD, fill_opacity=0.92
        )
        right_title = fa_text("قوانین رادیکال", size=28, color=C_EMERALD, weight="BOLD").move_to(right_bg.get_top() + DOWN * 0.5)
        right_items = VGroup(
            MathTex(r"\sqrt[n]{a} = a^{\frac{1}{n}}"),
            MathTex(r"\sqrt[n]{a^m} = a^{\frac{m}{n}}"),
            MathTex(r"\sqrt[n]{a \cdot b} = \sqrt[n]{a} \cdot \sqrt[n]{b}"),
            MathTex(r"\sqrt[m]{\sqrt[n]{a}} = \sqrt[m \cdot n]{a}"),
        ).arrange(DOWN, buff=0.42).move_to(right_bg.get_center() + DOWN * 0.35)
        right_col = VGroup(right_bg, right_title, right_items)

        VGroup(left_col, right_col).arrange(RIGHT, buff=0.8).shift(DOWN * 0.35)

        self.play(FadeIn(left_col, shift=RIGHT * 0.3), FadeIn(right_col, shift=LEFT * 0.3), run_time=1.2)

        bridge_arrow = DoubleArrow(
            left_bg.get_right(), right_bg.get_left(), color=C_AMBER, buff=0.08, stroke_width=3, tip_length=0.2
        )
        self.play(GrowFromCenter(bridge_arrow), run_time=0.8)

        footer = fa_text("فقط کافیست قوانین توان را بفهمید؛ رادیکال‌ها زیرمجموعه آن هستند!", size=26, color=C_AMBER).to_edge(
            DOWN, buff=0.35
        )
        self.play(FadeIn(footer, shift=UP * 0.2), run_time=0.9)
        self.wait(3.0)
        self.clear_scene()
