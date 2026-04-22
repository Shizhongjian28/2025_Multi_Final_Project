from turtle import title

from manim import *
import numpy as np
from PIL import Image

class Hook(Scene):
    def construct(self):
        title = Text("How do we see inside the body?", font_size=48)
        self.play(Write(title))
        self.wait(2)

        # Simple "body" representation
        circle = Circle(radius=2, color=BLUE)
        self.play(Transform(title, circle))
        self.wait()

        # Slice lines (CT idea)
        lines = VGroup(*[
            Line(LEFT*3 + UP*y, RIGHT*3 + UP*y, color=YELLOW)
            for y in np.linspace(-2, 2, 10)
        ])
        self.play(Create(lines))
        self.wait(2)

class slide_1(Scene):
    def construct(self):
        # --- PARAMETERS ---
        num_rays = 50
        scan_width = 4
        theta_tracker = ValueTracker(0)

        # ✅ NEW: particle motion tracker
        time_tracker = ValueTracker(0)

        # --- LOAD IMAGE ---
        img_path = "images/Cross-sectional-image-of-abdomen.gif"
        image_mobject = ImageMobject(img_path).scale(1.5)
        self.add(image_mobject)

        # --- IMAGE DATA ---
        img = Image.open(img_path).convert("L")
        img_array = np.array(img)
        h, w = img_array.shape

        img_width = image_mobject.width
        img_height = image_mobject.height
        img_center = image_mobject.get_center()

        def density(p):
            x = (p[0] - img_center[0]) / img_width + 0.5
            y = (p[1] - img_center[1]) / img_height + 0.5

            ix = int(x * w)
            iy = int((1 - y) * h)

            if 0 <= ix < w and 0 <= iy < h:
                return img_array[iy, ix] / 255
            return 0

        # --- EMITTER / DETECTOR ---
        def get_lines():
            theta = theta_tracker.get_value()

            emitter = Line(LEFT*scan_width/2, RIGHT*scan_width/2).shift(UP*2)
            detector = Line(LEFT*scan_width/2, RIGHT*scan_width/2).shift(DOWN*2)

            emitter.rotate(theta, about_point=ORIGIN)
            detector.rotate(theta, about_point=ORIGIN)

            return emitter, detector

        emitter_line = always_redraw(
            lambda: get_lines()[0].set_stroke(color=BLUE, width=2)
        )
        detector_line = always_redraw(
            lambda: get_lines()[1].set_stroke(color=BLUE, width=2)
        )

        self.add(emitter_line, detector_line)

        # --- RAYS (static structure) ---
        def get_rays():
            emitter, detector = get_lines()
            rays = VGroup()

            for i in range(num_rays):
                alpha = i / (num_rays - 1)

                start = emitter.point_from_proportion(alpha)
                end = detector.point_from_proportion(alpha)

                ray = Line(start, end)

                samples = 40
                total = 0

                for t in np.linspace(0, 1, samples):
                    p = interpolate(start, end, t)
                    total += density(p)

                total /= samples
                total = min(total, 1)

                ray.set_stroke(
                    color=BLUE,
                    width=0.5 + 2 * total,
                    opacity=0.5 + 0.3 * total
                )

                rays.add(ray)

            return rays

        rays = always_redraw(get_rays)
        self.add(rays)

        # --- ✅ NEW: PARTICLES (X-ray motion) ---
        def get_particles():
            emitter, detector = get_lines()
            particles = VGroup()

            t_global = time_tracker.get_value()

            for i in range(num_rays):
                alpha = i / (num_rays - 1)

                start = emitter.point_from_proportion(alpha)
                end = detector.point_from_proportion(alpha)

                # stagger motion → continuous beam look
                t = (t_global + alpha) % 1

                pos = interpolate(start, end, t)

                # optional: attenuation effect
                d = density(pos)

                for k in range(5):  # 5 waves
                    t = (t_global + k/5) % 1
                    pos = interpolate(start, end, t)

                    d = density(pos)

                    dot = Dot(pos, radius=0.02, color=BLUE)\
                        .set_opacity(0.2 + 0.3*(1 - d))

                    particles.add(dot)

            return particles

        particles = always_redraw(get_particles)
        self.add(particles)

        # --- ANIMATION ---
        self.play(
            theta_tracker.animate.set_value(PI/2),
            time_tracker.animate.set_value(10),  # controls speed
            run_time=30,
            rate_func=linear
        )

        self.wait()

class slide_2(Scene):
    def construct(self):

        # ----------------------------
        # PARAMETERS (MATCH SLIDE_1 STYLE)
        # ----------------------------
        num_rays = 50
        scan_width = 4
        sheet_distance = 6

        time_tracker = ValueTracker(0)

        # ----------------------------
        # PHANTOM (CIRCLE)
        # ----------------------------
        circle = Circle(radius=1.2, color=WHITE)
        circle.set_fill(WHITE, opacity=1)
        circle.move_to(ORIGIN)

        self.add(circle)

        # ----------------------------
        # DENSITY FUNCTION (same as slide_1 idea but analytic)
        # ----------------------------
        def density(p):
            return 1 if np.linalg.norm(p[:2]) <= 1.2 else 0

        # ----------------------------
        # SHEETS
        # ----------------------------
        emitter_sheet = Line(UP * 3, DOWN * 3).shift(LEFT * sheet_distance / 2)
        detector_sheet = Line(UP * 3, DOWN * 3).shift(RIGHT * sheet_distance / 2)

        emitter_sheet.set_stroke(BLUE, 2)
        detector_sheet.set_stroke(BLUE, 2)

        self.add(emitter_sheet, detector_sheet)

        # ----------------------------
        # RAYS (slide_1 STYLE STROKE LOGIC)
        # ----------------------------
        def get_rays():
            rays = VGroup()

            for i in range(num_rays):
                alpha = i / (num_rays - 1)

                y = interpolate(2.5, -2.5, alpha)

                start = np.array([-sheet_distance / 2, y, 0])
                end = np.array([sheet_distance / 2, y, 0])

                ray = Line(start, end)

                # sample attenuation (slide_1 style)
                samples = 40
                total = 0

                for t in np.linspace(0, 1, samples):
                    p = interpolate(start, end, t)
                    total += density(p)

                total /= samples
                total = min(total, 1)

                ray.set_stroke(
                    color=BLUE,
                    width=0.5 + 2 * total,
                    opacity=0.5 + 0.3 * total
                )

                rays.add(ray)

            return rays

        rays = always_redraw(get_rays)
        self.add(rays)

        # ----------------------------
        # PARTICLES (FIXED — NO DIAGONAL WAVES)
        # ----------------------------
        def get_particles():
            particles = VGroup()
            t_global = time_tracker.get_value()

            for i in range(num_rays):
                alpha = i / (num_rays - 1)

                y = interpolate(2.5, -2.5, alpha)

                start = np.array([-sheet_distance / 2, y, 0])
                end = np.array([sheet_distance / 2, y, 0])
                # base motion along ray (ALL IN SYNC → removes diagonal drift)
                base_t = (t_global % 1)
                pos = interpolate(start, end, base_t)
                # ----------------------------
                # VERTICAL WAVE MODULATION
                # ----------------------------
                wave = 0.15 * np.sin(2 * np.pi * (t_global * 15 - alpha * 30))

                pos = pos + np.array([0, wave, 0])  # ONLY vertical displacement

                d = density(pos)

                dot = Dot(pos, radius=0.02, color=BLUE)\
                    .set_opacity(0.2 + 0.3 * (1 - d))

                particles.add(dot)

            return particles

        particles = always_redraw(get_particles)
        self.add(particles)

        # ----------------------------
        # DETECTOR (YOUR DRAFT, UNCHANGED STRUCTURE)
        # ----------------------------
        graph_origin = RIGHT * 4 + DOWN * 2.5

        def get_measurements():
            bars = VGroup()

            for i in range(num_rays):
                alpha = i / (num_rays - 1)

                y = interpolate(2.5, -2.5, alpha)

                start = np.array([-sheet_distance / 2, y, 0])
                end   = np.array([ sheet_distance / 2, y, 0])

                # ----------------------------
                # compute attenuation for THIS ray
                # ----------------------------
                samples = 80
                total = 0

                dx = sheet_distance / samples  # IMPORTANT normalization

                for s in np.linspace(0, 1, samples):
                    p = interpolate(start, end, s)
                    total += density(p) * dx

                bar_length = 1.0 * total

                # ----------------------------
                # EXACT RAY ENDPOINT (detector hit point)
                # ----------------------------
                detector_point = end

                # ----------------------------
                # bar is anchored at detector point
                # ----------------------------
                bar = Rectangle(
                    width=max(0.01, bar_length),
                    height=0.05,
                    fill_opacity=0.8,
                    fill_color=WHITE,
                    stroke_width=0
                )

                # shift so LEFT edge touches detector point
                bar.move_to(detector_point + RIGHT * bar_length / 2)

                bars.add(bar)

            return bars

        bars = always_redraw(get_measurements)
        self.add(bars)

        # ----------------------------
        # LABELS
        # ----------------------------
        self.add(
            Text("X-ray Source", font_size=24).move_to(LEFT * 3 + UP * 3),
            Text("Detector (Line Integrals)", font_size=24).move_to(RIGHT * 4 + UP * 3)
        )

        # ----------------------------
        # ANIMATION
        # ----------------------------
        self.play(
            time_tracker.animate.set_value(10),
            run_time=30,
            rate_func=linear
        )

        self.wait()

class slide_3(ThreeDScene):
    def construct(self):
        # ----------------------------
        # PARAMETERS
        # ----------------------------
        outer_radius = 2.0
        inner_radius = 1.0

        grid_step = 0.08          # pixel spacing
        pixel_size = 0.07         # x/y footprint of each cube
        outer_height = 0.7        # height for density 1
        inner_height = 1.4        # height for density 2

        final_thickness = 0.08    # thin sheet at the end, but not fully flat
        run_time = 3.5

        base_gray = GREY_B
        outer_final_gray = GREY_C
        inner_final_gray = WHITE

        # ----------------------------
        # DENSITY FUNCTION f(x, y)
        # outer ring = 1, inner disk = 2
        # ----------------------------
        def f(x, y):
            r = np.sqrt(x**2 + y**2)
            if r <= inner_radius:
                return 2
            elif r <= outer_radius:
                return 1
            return 0

        # ----------------------------
        # CAMERA / AXES
        # ----------------------------
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)

        axes = ThreeDAxes(
            x_range=[-2.8, 2.8, 1],
            y_range=[-2.8, 2.8, 1],
            z_range=[0, 1.8, 0.5],
            x_length=6,
            y_length=6,
            z_length=3,
        )

        axis_labels = axes.get_axis_labels(
            x_label=MathTex("x"),
            y_label=MathTex("y"),
            z_label=MathTex("f(x,y)")
        )

        self.add(axes, axis_labels)

        # ----------------------------
        # BUILD "PIXELS" AS 3D PRISMS
        # Each prism stores:
        #   - center (x, y)
        #   - initial height
        #   - target color
        # ----------------------------
        voxels = VGroup()

        xs = np.arange(-2.2, 2.2 + grid_step, grid_step)
        ys = np.arange(-2.2, 2.2 + grid_step, grid_step)

        for x in xs:
            for y in ys:
                val = f(x, y)
                if val == 0:
                    continue

                h0 = inner_height if val == 2 else outer_height
                target_color = inner_final_gray if val == 2 else outer_final_gray

                prism = Prism(
                    dimensions=[pixel_size, pixel_size, h0],
                    fill_color=base_gray,
                    fill_opacity=1.0,
                    stroke_width=0.25,
                    stroke_color=GREY_A,
                )
                prism.move_to([x, y, h0 / 2])

                prism.xy_center = np.array([x, y, 0.0])
                prism.h0 = h0
                prism.target_color = target_color

                voxels.add(prism)

        self.play(FadeIn(voxels), run_time=1.2)
        self.wait(0.5)

        # ----------------------------
        # FAINT GRID TO SUGGEST COORDINATES / PIXELS
        # ----------------------------
        grid = NumberPlane(
            x_range=[-2.5, 2.5, 0.5],
            y_range=[-2.5, 2.5, 0.5],
            x_length=6,
            y_length=6,
            background_line_style={
                "stroke_color": GREY_B,
                "stroke_opacity": 0.18,
                "stroke_width": 1,
            },
        )
        grid.move_to([0, 0, 0.001])

        self.play(FadeIn(grid), run_time=0.8)
        self.wait(0.3)

        # ----------------------------
        # SHRINK + BRIGHTEN
        #
        # Requirement:
        # - inner starts taller
        # - inner shrinks at double the speed of outer
        # - both finish at the same time
        #
        # To make that happen:
        #   outer: H(t) = outer_height -> final_thickness
        #   inner: H(t) = inner_height -> final_thickness
        #
        # Since inner has twice the starting height, it loses height
        # about twice as fast over the same animation duration.
        #
        # Brightness increases linearly with height decrease.
        # ----------------------------
        def voxel_updater(mob, alpha):
            h0 = mob.h0
            h = interpolate(h0, final_thickness, alpha)

            color_alpha = (h0 - h) / (h0 - final_thickness)
            color_alpha = np.clip(color_alpha, 0, 1)
            current_color = interpolate_color(base_gray, mob.target_color, color_alpha)

            new_prism = Prism(
                dimensions=[pixel_size, pixel_size, h],
                fill_color=current_color,
                fill_opacity=1.0,
                stroke_width=0.2,
                stroke_color=GREY_A,
            )
            new_prism.move_to([
                mob.xy_center[0],
                mob.xy_center[1],
                h / 2
            ])

            # preserve stored attributes for safety
            new_prism.xy_center = mob.xy_center
            new_prism.h0 = mob.h0
            new_prism.target_color = mob.target_color

            mob.become(new_prism)

        self.play(
            *[UpdateFromAlphaFunc(v, voxel_updater) for v in voxels],
            run_time=run_time,
            rate_func=linear
        )
        # ----------------------------
        # CINEMATIC ENDING:
        # slight rotation -> fade z-axis while moving top-down
        # ----------------------------
        self.begin_ambient_camera_rotation(rate=0.08)
        self.wait(1.0)
        self.stop_ambient_camera_rotation()

        self.play(
            FadeOut(axes.z_axis),
            FadeOut(axis_labels[2]),
            run_time=1.0
        )

        self.move_camera(
            phi=5 * DEGREES,          # use 5 instead of 0 to avoid awkward exact top-down issues
            theta=-90 * DEGREES,
            zoom=1.45,
            run_time=3.0,
            rate_func=smooth,
        )

        self.wait(1.5)

        self.wait(1.5)

class slide_4(Scene):
    def construct(self):
        # ----------------------------
        # 1) Coordinate plane
        # ----------------------------
        plane = Axes(
            x_range=[-4.5, 4.5, 1],
            y_range=[-4.5, 4.5, 1],
            x_length=8,
            y_length=8,
            axis_config={"include_numbers": False},
            tips=False,
        )
        plane_labels = plane.get_axis_labels(
            MathTex("x").scale(0.8),
            MathTex("y").scale(0.8)
        )

        origin = Dot(plane.c2p(0, 0), radius=0.05, color=WHITE)
        origin_label = MathTex("O").scale(0.6).next_to(origin, DOWN + LEFT, buff=0.1)

        title = Tex(
            r"Slide 4 — Line Parameterization ",
            r"$(\phi, p)$",
            font_size=34
        )

        title.to_edge(UP)

        self.play(Create(plane), FadeIn(plane_labels), FadeIn(origin, origin_label), Write(title))
        self.wait(0.5)

        # ----------------------------
        # 2) Parameters
        # ----------------------------
        phi = ValueTracker(PI / 6)   # angle
        p = ValueTracker(1.2)        # distance from origin

        # Unit normal vector n = (cos(phi), sin(phi))
        def normal_vec():
            return np.array([
                np.cos(phi.get_value()),
                np.sin(phi.get_value()),
                0
            ])

        # Direction vector along the line
        def tangent_vec():
            n = normal_vec()
            return np.array([-n[1], n[0], 0])

        # Foot of perpendicular from origin to line
        def foot_point():
            return plane.c2p(*(p.get_value() * normal_vec()[:2]))

        # ----------------------------
        # 3) Dynamic line
        # Equation: x cos(phi) + y sin(phi) = p
        # A point on the line is p*n, direction is (-sin(phi), cos(phi))
        # ----------------------------
        line = always_redraw(
            lambda: Line(
                foot_point() - 4.8 * tangent_vec(),
                foot_point() + 4.8 * tangent_vec(),
                color=YELLOW,
                stroke_width=6,
            )
        )

        self.play(Create(line))
        self.wait(0.5)

        # ----------------------------
        # 4) Perpendicular distance p
        # ----------------------------
        p_segment = always_redraw(
            lambda: DashedLine(
                plane.c2p(0, 0),
                foot_point(),
                color=BLUE,
                stroke_width=3,
                dash_length=0.12,
            )
        )

        foot_dot = always_redraw(
            lambda: Dot(foot_point(), color=BLUE, radius=0.06)
        )

        p_label = always_redraw(
            lambda: MathTex("p", color=BLUE).scale(0.9).move_to(
                (plane.c2p(0, 0) + foot_point()) / 2 + np.array([0, 0.3, 0])
            )
        )

        self.play(Create(p_segment), FadeIn(foot_dot), Write(p_label))
        self.wait(0.5)

        # ----------------------------
        # 5) Angle phi
        # Show angle between +x-axis and the normal vector
        # ----------------------------
        x_axis_ray = Line(
            plane.c2p(0, 0),
            plane.c2p(1.3, 0),
            color=GRAY_B,
            stroke_width=3,
        )

        normal_ray = always_redraw(
            lambda: Line(
                plane.c2p(0, 0),
                plane.c2p(*(1.3 * normal_vec()[:2])),
                color=RED,
                stroke_width=4,
            )
        )

        angle_arc = always_redraw(
            lambda: Angle(
                Line(plane.c2p(0, 0), plane.c2p(1.3, 0)),
                Line(plane.c2p(0, 0), plane.c2p(*(1.3 * normal_vec()[:2]))),
                radius=0.6,
                other_angle=False,
                color=RED,
            )
        )

        phi_label = always_redraw(
            lambda: MathTex(r"\phi", color=RED).scale(0.9).move_to(
                plane.c2p(
                    1.0 * np.cos(phi.get_value() / 2),
                    1.0 * np.sin(phi.get_value() / 2)
                )
            )
        )

        self.play(Create(x_axis_ray), Create(normal_ray), Create(angle_arc), Write(phi_label))

        # ----------------------------
        # 6) Formula and side explanation
        # ----------------------------
        formula = MathTex(
            r"x\cos\phi + y\sin\phi = p"
        ).scale(1.0).to_corner(UR).shift(LEFT * 0.5 + DOWN * 0.6)

        meaning = VGroup(
            Tex(r"$\phi$ = angle", font_size=30),
            Tex(r"$p$ = distance from origin", font_size=30),
            Tex(r"Coordinate shift: $(x,y)\rightarrow (p,\phi)$", font_size=30),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        meaning.next_to(formula, DOWN, aligned_edge=LEFT, buff=0.35)

        box = SurroundingRectangle(VGroup(formula, meaning), buff=0.2, color=GRAY_D)

        self.play(Write(formula))
        self.play(FadeIn(meaning), Create(box))
        self.wait(1)

        # ----------------------------
        # 6.5) Live parameter scales for p and phi
        # Keep original motion, enlarge scale range
        # ----------------------------

        # Actual displayed scale ranges (larger than labeled points)
        p_scale_min, p_scale_max = -2.5, 2.5
        phi_scale_min, phi_scale_max = 0.0, 3.2

        # Labeled reference values only
        p_label_left_val = -1
        p_label_mid_val = 0
        p_label_right_val = 1

        phi_label_mid_val = 0
        phi_label_half_val = PI/2
        phi_label_right_val = PI

        def map_to_scale(val, vmin, vmax, x0, x1, y):
            alpha = (val - vmin) / (vmax - vmin)
            alpha = np.clip(alpha, 0, 1)
            return np.array([
                x0 + alpha * (x1 - x0),
                y,
                0
            ])

        # Make the scales physically wider too
        scale_x0 = 3.2
        scale_x1 = 6.8

        p_scale_y = -1.2
        phi_scale_y = -2.2

        # Baselines
        p_scale_line = Line(
            [scale_x0, p_scale_y, 0],
            [scale_x1, p_scale_y, 0],
            color=BLUE_E,
            stroke_opacity=0.6
        )

        phi_scale_line = Line(
            [scale_x0, phi_scale_y, 0],
            [scale_x1, phi_scale_y, 0],
            color=RED_E,
            stroke_opacity=0.6
        )

        # Faint center dot for 0
        p_zero_pos = map_to_scale(0, p_scale_min, p_scale_max, scale_x0, scale_x1, p_scale_y)
        phi_zero_pos = map_to_scale(0, phi_scale_min, phi_scale_max, scale_x0, scale_x1, phi_scale_y)

        p_zero_dot = Dot(
            p_zero_pos,
            radius=0.045,
            color=BLUE,
            fill_opacity=0.3,
            stroke_opacity=0.3,
        )

        phi_zero_dot = Dot(
            phi_zero_pos,
            radius=0.045,
            color=RED,
            fill_opacity=0.3,
            stroke_opacity=0.3,
        )

        # Tick helper
        def tick(x, y, color):
            return Line([x, y - 0.08, 0], [x, y + 0.08, 0], color=color)

        # p labeled ticks stay at -1, 0, 1
        p_left_x = map_to_scale(p_label_left_val, p_scale_min, p_scale_max, scale_x0, scale_x1, p_scale_y)[0]
        p_mid_x = map_to_scale(p_label_mid_val, p_scale_min, p_scale_max, scale_x0, scale_x1, p_scale_y)[0]
        p_right_x = map_to_scale(p_label_right_val, p_scale_min, p_scale_max, scale_x0, scale_x1, p_scale_y)[0]

        p_left_tick = tick(p_left_x, p_scale_y, BLUE_E)
        p_mid_tick = tick(p_mid_x, p_scale_y, BLUE_E)
        p_right_tick = tick(p_right_x, p_scale_y, BLUE_E)

        # phi labeled ticks stay at 0, pi/2, pi
        phi_mid_x = map_to_scale(phi_label_mid_val, phi_scale_min, phi_scale_max, scale_x0, scale_x1, phi_scale_y)[0]
        phi_half_x = map_to_scale(phi_label_half_val, phi_scale_min, phi_scale_max, scale_x0, scale_x1, phi_scale_y)[0]
        phi_right_x = map_to_scale(phi_label_right_val, phi_scale_min, phi_scale_max, scale_x0, scale_x1, phi_scale_y)[0]

        phi_mid_tick = tick(phi_mid_x, phi_scale_y, RED_E)
        phi_half_tick = tick(phi_half_x, phi_scale_y, RED_E)
        phi_right_tick = tick(phi_right_x, phi_scale_y, RED_E)

        # Titles
        p_scale_title = MathTex("p", color=BLUE).scale(0.8).next_to(p_scale_line, LEFT, buff=0.2)
        phi_scale_title = MathTex(r"\phi", color=RED).scale(0.8).next_to(phi_scale_line, LEFT, buff=0.2)

        # Labels
        p_left_label = MathTex("-1", color=BLUE).scale(0.55).next_to(p_left_tick, DOWN, buff=0.08)
        p_mid_label = MathTex("0", color=BLUE).scale(0.5).next_to(p_mid_tick, DOWN, buff=0.08)
        p_right_label = MathTex("1", color=BLUE).scale(0.55).next_to(p_right_tick, DOWN, buff=0.08)

        phi_mid_label = MathTex("0", color=RED).scale(0.5).next_to(phi_mid_tick, DOWN, buff=0.08)
        phi_half_label = MathTex(r"\pi/2", color=RED).scale(0.55).next_to(phi_half_tick, DOWN, buff=0.08)
        phi_right_label = MathTex(r"\pi", color=RED).scale(0.55).next_to(phi_right_tick, DOWN, buff=0.08)

        # Moving dots track the real values
        p_tracker_dot = always_redraw(
            lambda: Dot(
                map_to_scale(
                    p.get_value(),
                    p_scale_min, p_scale_max,
                    scale_x0, scale_x1, p_scale_y
                ),
                radius=0.07,
                color=BLUE
            )
        )

        phi_tracker_dot = always_redraw(
            lambda: Dot(
                map_to_scale(
                    phi.get_value(),
                    phi_scale_min, phi_scale_max,
                    scale_x0, scale_x1, phi_scale_y
                ),
                radius=0.07,
                color=RED
            )
        )

        p_value_text = always_redraw(
            lambda: MathTex(
                rf"p={p.get_value():.2f}",
                color=BLUE
            ).scale(0.55).next_to(p_scale_line, UP, buff=0.08)
        )

        phi_value_text = always_redraw(
            lambda: MathTex(
                rf"\phi={phi.get_value():.2f}",
                color=RED
            ).scale(0.55).next_to(phi_scale_line, UP, buff=0.08)
        )

        p_scale_group = VGroup(
            p_scale_line,
            p_zero_dot,
            p_left_tick, p_mid_tick, p_right_tick,
            p_scale_title,
            p_left_label, p_mid_label, p_right_label,
            p_tracker_dot, p_value_text
        )

        phi_scale_group = VGroup(
            phi_scale_line,
            phi_zero_dot,
            phi_mid_tick, phi_half_tick, phi_right_tick,
            phi_scale_title,
            phi_mid_label, phi_half_label, phi_right_label,
            phi_tracker_dot, phi_value_text
        )

        self.play(FadeIn(p_scale_group), FadeIn(phi_scale_group))
        self.wait(0.5)

        # ----------------------------
        # 7) Animate phi changing (rotation)
        # ----------------------------
        self.play(phi.animate.set_value(2.2), run_time=3)
        self.wait(0.4)

        self.play(phi.animate.set_value(0.7), run_time=2.5)
        self.wait(0.5)

        # ----------------------------
        # 8) Animate p changing (slider-like outward push)
        # ----------------------------
        self.play(p.animate.set_value(2.4), run_time=2.5)
        self.wait(0.4)

        self.play(p.animate.set_value(-1.4), run_time=3)
        self.wait(0.6)

        # ----------------------------
        # 9) Combine both for CT-style motion
        # ----------------------------
        self.play(
            phi.animate.set_value(2.7),
            p.animate.set_value(1.6),
            run_time=3.5
        )
        self.wait(2)

class slide_5(Scene):
    def construct(self):
        # ----------------------------
        # PARAMETERS
        # ----------------------------
        outer_radius = 2.0
        inner_radius = 1.0

        phi = 30 * DEGREES          # fixed scan angle for this slide
        p_min, p_max = -2.4, 2.4
        line_half_length = 3.2

        object_center = LEFT * 3.5
        graph_center = RIGHT * 3.2

        p_tracker = ValueTracker(p_min)

        # ----------------------------
        # DENSITY FUNCTION
        # ----------------------------
        def f(x, y):
            r = np.sqrt(x**2 + y**2)
            if r <= inner_radius:
                return 2
            elif r <= outer_radius:
                return 1
            return 0

        # ----------------------------
        # LINE PARAMETRIZATION
        # Normal direction n = (cos phi, sin phi)
        # Tangent direction v = (-sin phi, cos phi)
        # Line: X(s) = p n + s v
        # ----------------------------
        n = np.array([np.cos(phi), np.sin(phi), 0])
        v = np.array([-np.sin(phi), np.cos(phi), 0])

        def line_point(p, s):
            return object_center + p * n + s * v

        # ----------------------------
        # NUMERICAL LINE INTEGRAL
        # ----------------------------
        def projection_value(p, samples=300):
            s_vals = np.linspace(-line_half_length, line_half_length, samples)
            ds = s_vals[1] - s_vals[0]
            total = 0

            for s in s_vals:
                x, y, _ = p * n + s * v
                total += f(x, y) * ds

            return total

        # Precompute graph scale
        p_samples = np.linspace(p_min, p_max, 300)
        max_proj = max(projection_value(p) for p in p_samples)

        # ----------------------------
        # LEFT: OBJECT / DENSITY MAP
        # ----------------------------
        plane = NumberPlane(
            x_range=[-2.5, 2.5, 1],
            y_range=[-2.5, 2.5, 1],
            x_length=5.2,
            y_length=5.2,
            background_line_style={
                "stroke_opacity": 0.18,
                "stroke_width": 1,
                "stroke_color": GREY_B,
            },
        ).move_to(object_center)

        outer_disk = Circle(radius=2.0, color=WHITE, stroke_width=1.5)
        outer_disk.set_fill(GREY_C, opacity=1).move_to(object_center)

        inner_disk = Circle(radius=1.0, color=WHITE, stroke_width=1.5)
        inner_disk.set_fill(WHITE, opacity=1).move_to(object_center)

        object_label = MathTex("f(x,y)").scale(0.9)
        object_label.next_to(plane, UP, buff=0.2)
        object_label.align_to(plane.get_corner(UL), LEFT)
        object_label.shift(RIGHT * 0.18)

        self.play(FadeIn(plane), FadeIn(outer_disk), FadeIn(inner_disk), Write(object_label))

        # ----------------------------
        # FORMULA
        # ----------------------------
        formula = MathTex(
            r"f_{\phi}^{\vee}(p)=\int_{L_{\phi,p}} f(x,y)\,ds"
        ).scale(0.95).to_edge(UP)
        subtitle = Text(
            "Line integral = adds up density along one line",
            font_size=28
        ).to_edge(DOWN)

        self.play(Write(formula))
        self.play(FadeIn(subtitle, shift=UP * 0.2))

        # ----------------------------
        # MOVING LINE + HIGHLIGHTED SEGMENTS
        # ----------------------------
        def make_scan_line():
            p = p_tracker.get_value()
            start = line_point(p, -line_half_length)
            end = line_point(p, line_half_length)
            return Line(start, end, color=YELLOW, stroke_width=4)

        scan_line = always_redraw(make_scan_line)

        def make_sample_dots():
            p = p_tracker.get_value()
            dots = VGroup()

            s_vals = np.linspace(-2.6, 2.6, 45)
            for s in s_vals:
                world = line_point(p, s)
                local = p * n + s * v
                density = f(local[0], local[1])

                if density > 0:
                    radius = 0.03 + 0.015 * density
                    opacity = 0.45 + 0.2 * density
                    dot = Dot(world, radius=radius, color=RED).set_opacity(opacity)
                    dots.add(dot)

            return dots

        sample_dots = always_redraw(make_sample_dots)

        line_label = always_redraw(
            lambda: MathTex("L_{\\phi,p}", color=YELLOW)
            .scale(0.8)
            .next_to(scan_line, UP, buff=0.15)
        )

        self.play(Create(scan_line), FadeIn(sample_dots), FadeIn(line_label))

        # ----------------------------
        # RIGHT: GRAPH OF PROJECTION
        # ----------------------------
        axes = Axes(
            x_range=[p_min, p_max, 1],
            y_range=[0, max_proj * 1.15, 2],
            x_length=5.2,
            y_length=3.6,
            axis_config={"include_numbers": False},
            tips=False,
        ).move_to(graph_center + DOWN * 0.2)

        x_label = MathTex("p").next_to(axes.x_axis, RIGHT, buff=0.15)

        y_label = MathTex("f_{\\phi}^{\\vee}(p)").scale(0.8)
        y_label.next_to(axes.y_axis, LEFT, buff=0.2)
        y_label.shift(UP * 1.6)

        graph_title = Text("Projection", font_size=28)
        graph_title.next_to(axes, UP, buff=0.35)
        graph_title.shift(RIGHT * 0.6)

        self.play(Create(axes), FadeIn(x_label), FadeIn(y_label), FadeIn(graph_title))
        self.play(
            FadeOut(subtitle, shift=DOWN * 0.2),
            run_time=0.8
        )

        # ----------------------------
        # LIVE NUMBER DISPLAY
        # ----------------------------
        integral_text = Text("Line integral =", font_size=30)
        integral_text.next_to(axes, DOWN, buff=0.55).align_to(axes, LEFT)

        decimal = DecimalNumber(
            0,
            num_decimal_places=2,
            font_size=30
        ).next_to(integral_text, RIGHT, buff=0.2)

        decimal.add_updater(lambda d: d.set_value(projection_value(p_tracker.get_value())))

        self.play(FadeIn(integral_text), FadeIn(decimal))

        # ----------------------------
        # BUILD GRAPH POINT-BY-POINT
        # ----------------------------
        traced_points = VGroup()
        traced_curve = VMobject(color=BLUE, stroke_width=4)

        sampled_ps = np.linspace(p_min, p_max, 80)
        sampled_coords = []

        for i, p in enumerate(sampled_ps):
            value = projection_value(p)
            sampled_coords.append(axes.c2p(p, value))

        traced_curve.set_points_as_corners([sampled_coords[0], sampled_coords[0]])

        self.add(traced_points, traced_curve)

        # animate sweep in chunks so graph builds with the line
        for i, p in enumerate(sampled_ps):
            self.play(
                p_tracker.animate.set_value(p),
                run_time=0.06,
                rate_func=linear
            )

            point = Dot(axes.c2p(p, projection_value(p)), radius=0.035, color=BLUE)
            traced_points.add(point)

            partial_curve = VMobject(color=BLUE, stroke_width=4)
            partial_curve.set_points_as_corners(sampled_coords[: i + 1] if i > 0 else [sampled_coords[0], sampled_coords[0]])
            traced_curve.become(partial_curve)

            self.add(point, traced_curve)

        # ----------------------------
        # FINAL EMPHASIS
        # ----------------------------
        box = SurroundingRectangle(formula, color=YELLOW, buff=0.18)
        emphasis = Text(
            "This is the core multivariable calculus idea in CT.",
            font_size=30
        ).to_edge(DOWN)

        self.play(Create(box))
        self.play(FadeIn(emphasis, shift=UP * 0.2))

        self.wait(2)

class slide_6(Scene):
    def construct(self):
        SLOW = 2   # 1.5–2.0 is a good range
        # ============================================================
        # PARAMETERS
        # ============================================================
        phi = 35 * DEGREES
        p_val = 1.1

        # main graph center at first
        graph_origin = ORIGIN + LEFT * 0.5

        # final small graph position
        side_origin = LEFT * 4.6 + UP * 0.6

        n = np.array([np.cos(phi), np.sin(phi), 0])          # normal
        t = np.array([-np.sin(phi), np.cos(phi), 0])         # tangent

        # ============================================================
        # HELPERS
        # ============================================================
        def world_point(origin, x, y):
            return origin + np.array([x, y, 0])

        def line_point(origin, p, s):
            xy = p * n + s * t
            return world_point(origin, xy[0], xy[1])

        # ============================================================
        # TITLE
        # ============================================================
        title = Text("Change of Variables", font_size=40).to_edge(UP)
        self.play(Write(title))

        # ============================================================
        # BIG GRAPH FIRST
        # ============================================================
        plane = NumberPlane(
            x_range=[-3, 3, 1],
            y_range=[-3, 3, 1],
            x_length=6.2,
            y_length=6.2,
            background_line_style={
                "stroke_color": GREY_B,
                "stroke_opacity": 0.28,
                "stroke_width": 1,
            },
            axis_config={
                "stroke_opacity": 0.7,
                "stroke_width": 2,
            }
        ).move_to(graph_origin)

        x_label = MathTex("x").scale(0.8).next_to(plane.x_axis, RIGHT, buff=0.12)
        y_label = MathTex("y").scale(0.8).next_to(plane.y_axis, UP, buff=0.12)

        origin_dot = Dot(graph_origin, radius=0.05, color=WHITE)

        line = Line(
            line_point(graph_origin, p_val, -3.4),
            line_point(graph_origin, p_val,  3.4),
            color=YELLOW,
            stroke_width=5
        )

        line_label = MathTex("L_{\\phi,p}", color=YELLOW).scale(0.85)
        line_label.next_to(line.get_center(), UP + RIGHT, buff=0.12)

        foot = world_point(graph_origin, *(p_val * n)[:2])
        p_segment = DashedLine(graph_origin, foot, color=BLUE, stroke_width=3)

        p_label = MathTex("p", color=BLUE).scale(0.85)
        p_label.move_to((graph_origin + foot) / 2 + 0.18 * LEFT + 0.12 * UP)

        normal_arrow = Arrow(
            graph_origin,
            world_point(graph_origin, *(1.35 * n)[:2]),
            buff=0,
            color=BLUE,
            stroke_width=5,
            max_tip_length_to_length_ratio=0.18
        )

        phi_arc = Arc(
            radius=0.55,
            start_angle=0,
            angle=phi,
            arc_center=graph_origin,
            color=BLUE
        )

        phi_label = MathTex("\\phi", color=BLUE).scale(0.8)
        phi_label.move_to(graph_origin + 0.82 * RIGHT + 0.4 * UP)

        tangent_arrow = Arrow(
            foot,
            line_point(graph_origin, p_val, 1.2),
            buff=0,
            color=RED,
            stroke_width=5,
            max_tip_length_to_length_ratio=0.18
        )

        s_label = MathTex("s", color=RED).scale(0.85)
        s_label.next_to(tangent_arrow.get_center(), RIGHT, buff=0.12)

        moving_dot = Dot(line_point(graph_origin, p_val, 0.2), radius=0.06, color=RED)

        graph_group = VGroup(
            plane, x_label, y_label,
            origin_dot, line, line_label,
            p_segment, p_label,
            normal_arrow, phi_arc, phi_label,
            tangent_arrow, s_label,
            moving_dot
        )

        self.play(Create(plane), FadeIn(x_label), FadeIn(y_label))
        self.play(Create(line), FadeIn(line_label))
        self.play(Create(p_segment), FadeIn(p_label))
        self.play(Create(normal_arrow), Create(phi_arc), FadeIn(phi_label))
        self.play(Create(tangent_arrow), FadeIn(s_label), FadeIn(moving_dot))
        self.wait(0.5)

        # ============================================================
        # SHRINK GRAPH AND MOVE TO SIDE
        # ============================================================
        self.play(
            graph_group.animate.scale(0.58).move_to(side_origin),
            run_time=1.6*SLOW
        )
        self.wait(0.3)

        # ============================================================
        # NORMAL/TANGENT TEXT AT TOP
        # ============================================================
        basis_text = MathTex(
            r"\text{normal direction }(\cos\phi,\sin\phi),"
            r"\qquad"
            r"\text{tangent direction }(-\sin\phi,\cos\phi)"
        ).scale(0.78).next_to(title, DOWN, buff=0.35)

        self.play(Write(basis_text))
        self.wait(0.4)

        # ============================================================
        # A POINT ON THE LINE...
        # ============================================================
        sentence = Text(
            "A point on the line can be written as",
            font_size=30
        ).move_to(RIGHT * 1.9 + UP * 1.5)

        self.play(FadeIn(sentence, shift=UP * 0.15))
        self.wait(0.3)

        # ============================================================
        # base point + s * tangent direction
        # ============================================================
        decomposition = MathTex(
            r"\text{base point} + s\cdot \text{tangent direction}"
        ).scale(0.95).next_to(sentence, DOWN, buff=0.35)

        self.play(Write(decomposition))
        self.wait(0.6)

        # ============================================================
        # (x,y) = ...
        # ============================================================
        xy_formula = MathTex(
            r"(x,y)=",
            r"(p\cos\phi,\;p\sin\phi)",
            r"+",
            r"s(-\sin\phi,\;\cos\phi)"
        ).scale(0.95).next_to(decomposition, DOWN, buff=0.5)

        self.play(Write(xy_formula))
        self.wait(0.8)

        # ============================================================
        # x = ..., y = ...
        # ============================================================
        split_formula = MathTex(
            r"x = p\cos\phi - s\sin\phi",
            r"\qquad",
            r"y = p\sin\phi + s\cos\phi"
        ).scale(0.95).next_to(xy_formula, DOWN, buff=0.5)

        underline_x = Underline(split_formula[0], color=WHITE, buff=0.02)
        underline_y = Underline(split_formula[2], color=WHITE, buff=0.02)

        self.play(Write(split_formula))

        self.play(Create(underline_x), Create(underline_y))
        self.wait(0.7)

        # ============================================================
        # LINE INTEGRAL
        # ============================================================
        line_integral_intro = Text(
            "So the line integral becomes",
            font_size=30
        ).next_to(split_formula, DOWN, buff=0.7)

        self.play(FadeIn(line_integral_intro, shift=UP * 0.12))

        integral1 = MathTex(
            r"f_{\phi}^{\vee}(p)=\int_{L_{\phi,p}} f(x,y)\,ds"
        ).scale(0.92).next_to(line_integral_intro, DOWN, buff=0.3)

        self.play(Write(integral1))
        self.wait(0.6)

        integral2 = MathTex(
            r"f_{\phi}^{\vee}(p)=",
            r"\int_{-\infty}^{\infty}",
            r"f(",
            r"p\cos\phi-s\sin\phi",
            r",",
            r"p\sin\phi+s\cos\phi",
            r")\,ds"
        ).scale(0.88).next_to(line_integral_intro, DOWN, buff=0.3)

        self.play(TransformMatchingTex(integral1, integral2), run_time=1.8*SLOW)
        self.wait(0.5)

        # optional highlight
        final_box = SurroundingRectangle(integral2, color=YELLOW, buff=0.14)
        self.play(Create(final_box))
        self.wait(2)

class slide_7(Scene):
    def construct(self):
        SLOW = 1.6

        # ============================================================
        # PARAMETERS
        # ============================================================
        phi = 0 * DEGREES
        p_min, p_max = -2.4, 2.4
        line_half_length = 2.18   # just a little bigger than outer radius 2

        object_center = LEFT * 3.8
        graph_center = RIGHT * 3.2

        p_tracker = ValueTracker(p_min)

        n = np.array([np.cos(phi), np.sin(phi), 0])   # normal direction
        t = np.array([-np.sin(phi), np.cos(phi), 0])  # tangent direction

        # ============================================================
        # DENSITY FUNCTION
        # ============================================================
        def f(x, y):
            r = np.sqrt(x**2 + y**2)
            if r <= 1.0:
                return 2
            elif r <= 2.0:
                return 1
            return 0

        # ============================================================
        # HELPERS
        # ============================================================
        def world_point(origin, x, y):
            return origin + np.array([x, y, 0])

        def line_point(origin, p, s):
            xy = p * n + s * t
            return world_point(origin, xy[0], xy[1])

        def projection_value(p, samples=350):
            s_vals = np.linspace(-line_half_length, line_half_length, samples)
            ds = s_vals[1] - s_vals[0]
            total = 0
            for s in s_vals:
                x, y, _ = p * n + s * t
                total += f(x, y) * ds
            return total

        p_samples_dense = np.linspace(p_min, p_max, 300)
        max_proj = max(projection_value(p) for p in p_samples_dense)

        # ============================================================
        # TITLE / TEXT
        # ============================================================
        title = Text("What a Projection Looks Like", font_size=40).to_edge(UP)

        subtitle = Text(
            "Fix one angle. Sweep across the object.",
            font_size=28
        ).next_to(title, DOWN, buff=0.2)

        bottom_text = Text(
            "One angle gives a 1D function of p",
            font_size=30
        ).to_edge(DOWN)

        self.play(Write(title), run_time=1.0 * SLOW, rate_func=smooth)
        self.play(FadeIn(subtitle, shift=UP * 0.15), run_time=0.8 * SLOW, rate_func=smooth)

        # ============================================================
        # LEFT: OBJECT / DENSITY MAP
        # ============================================================
        plane = NumberPlane(
            x_range=[-2.5, 2.5, 1],
            y_range=[-2.5, 2.5, 1],
            x_length=5.2,
            y_length=5.2,
            background_line_style={
                "stroke_opacity": 0.18,
                "stroke_width": 1,
                "stroke_color": GREY_B,
            },
        ).move_to(object_center)

        outer_disk = Circle(radius=2.0, color=WHITE, stroke_width=1.5)
        outer_disk.set_fill(GREY_C, opacity=1).move_to(object_center)

        inner_disk = Circle(radius=1.0, color=WHITE, stroke_width=1.5)
        inner_disk.set_fill(WHITE, opacity=1).move_to(object_center)

        object_label = MathTex("f(x,y)").scale(0.9).next_to(plane, UP)
        object_label.shift(DOWN * 0.1)

        self.play(
            FadeIn(plane),
            FadeIn(outer_disk),
            FadeIn(inner_disk),
            FadeIn(object_label),
            run_time=1.0 * SLOW,
            rate_func=smooth
        )

        # ============================================================
        # FIXED ANGLE LABEL
        # ============================================================
        angle_label = MathTex(r"\phi = 0^\circ").scale(0.85)
        angle_label.next_to(plane, UP + LEFT, buff=0.15)
        angle_label.shift(RIGHT * 1)

        self.play(FadeIn(angle_label), run_time=0.6 * SLOW, rate_func=smooth)

        # ============================================================
        # MOVING SCAN LINE
        # ============================================================
        scan_line = always_redraw(
            lambda: Line(
                line_point(object_center, p_tracker.get_value(), -line_half_length),
                line_point(object_center, p_tracker.get_value(),  line_half_length),
                color=YELLOW,
                stroke_width=5
            )
        )

        scan_label = always_redraw(
            lambda: MathTex("L_{\\phi,p}", color=YELLOW)
            .scale(0.75)
            .next_to(scan_line, DOWN, buff=0.12)
        )

        sample_dots = always_redraw(
            lambda: VGroup(*[
                Dot(
                    line_point(object_center, p_tracker.get_value(), s),
                    radius=0.03 + 0.012 * f(*(p_tracker.get_value() * n + s * t)[:2]),
                    color=RED
                ).set_opacity(
                    0.3 + 0.2 * f(*(p_tracker.get_value() * n + s * t)[:2])
                )
                for s in np.linspace(-2.0, 2.0, 34)
                if f(*(p_tracker.get_value() * n + s * t)[:2]) > 0
            ])
        )

        self.play(
            Create(scan_line),
            FadeIn(scan_label),
            FadeIn(sample_dots),
            run_time=0.8 * SLOW,
            rate_func=smooth
        )

        # ============================================================
        # RIGHT: PROJECTION GRAPH
        # ============================================================
        axes = Axes(
            x_range=[p_min, p_max, 1],
            y_range=[0, max_proj * 1.15, 2],
            x_length=5.2,
            y_length=3.8,
            axis_config={"include_numbers": False},
            tips=False,
        ).move_to(graph_center + DOWN * 0.15)

        x_label = MathTex("p").next_to(axes.x_axis, RIGHT, buff=0.15)

        graph_title = Text("Projection", font_size=28)
        graph_title.next_to(axes, UP, buff=0.35)

        y_label = MathTex("f_{\\phi}^{\\vee}(p)").scale(0.8)
        y_label.next_to(graph_title, RIGHT, buff=0.2)

        self.play(
            Create(axes),
            FadeIn(x_label),
            FadeIn(graph_title),
            FadeIn(y_label),
            run_time=1.0 * SLOW,
            rate_func=smooth
        )

        # remove subtitle after both visual areas are set up
        self.play(
            FadeOut(subtitle, shift=UP * 0.1),
            run_time=0.6 * SLOW,
            rate_func=smooth
        )

        # ============================================================
        # LIVE GRAPH INDICATORS
        # ============================================================
        graph_guide = always_redraw(
            lambda: DashedLine(
                axes.c2p(p_tracker.get_value(), 0),
                axes.c2p(p_tracker.get_value(), projection_value(p_tracker.get_value())),
                color=YELLOW,
                stroke_width=2
            )
        )

        graph_dot = always_redraw(
            lambda: Dot(
                axes.c2p(p_tracker.get_value(), projection_value(p_tracker.get_value())),
                radius=0.05,
                color=BLUE
            )
        )

        value_text = Text("Line integral =", font_size=28)
        value_text.next_to(axes, DOWN, buff=0.45).align_to(axes, LEFT)

        value_number = DecimalNumber(
            0,
            num_decimal_places=2,
            font_size=28
        ).next_to(value_text, RIGHT, buff=0.18)

        value_number.add_updater(
            lambda d: d.set_value(projection_value(p_tracker.get_value()))
        )

        self.play(
            FadeIn(graph_guide),
            FadeIn(graph_dot),
            FadeIn(value_text),
            FadeIn(value_number),
            run_time=0.7 * SLOW,
            rate_func=smooth
        )

        # ============================================================
        # BUILD PROJECTION CURVE AS LINE SWEEPS
        # ============================================================
        projection_curve = VMobject(color=BLUE, stroke_width=4)
        traced_points = VGroup()

        sampled_ps = np.linspace(p_min, p_max, 100)
        coords = [axes.c2p(sampled_ps[0], projection_value(sampled_ps[0]))]
        projection_curve.set_points_as_corners(coords)

        self.add(projection_curve, traced_points)

        self.play(
            FadeIn(bottom_text, shift=UP * 0.15),
            run_time=0.7 * SLOW,
            rate_func=smooth
        )

        for i, p in enumerate(sampled_ps):
            self.play(
                p_tracker.animate.set_value(p),
                run_time=0.055 * SLOW,
                rate_func=linear
            )

            pt = axes.c2p(p, projection_value(p))
            new_dot = Dot(pt, radius=0.025, color=BLUE)
            traced_points.add(new_dot)

            partial_coords = [axes.c2p(pp, projection_value(pp)) for pp in sampled_ps[: i + 1]]
            if len(partial_coords) == 1:
                partial_coords = [partial_coords[0], partial_coords[0]]

            new_curve = VMobject(color=BLUE, stroke_width=4)
            new_curve.set_points_as_corners(partial_coords)
            projection_curve.become(new_curve)

            self.add(new_dot, projection_curve)

        # ============================================================
        # FINAL EMPHASIS
        # ============================================================
        final_text = Text(
            "We compress 2D information into a 1D function.",
            font_size=30
        ).to_edge(DOWN)

        final_box = SurroundingRectangle(
            VGroup(graph_title, y_label),
            color=YELLOW,
            buff=0.14
        )

        self.play(
            FadeOut(bottom_text, shift=DOWN * 0.15),
            FadeIn(final_text, shift=UP * 0.15),
            Create(final_box),
            run_time=1.0 * SLOW,
            rate_func=smooth
        )

        self.wait(2)

class slide_8(Scene):
    def construct(self):
        SPEED = 0.55   # smaller = faster overall

        # ============================================================
        # PARAMETERS
        # ============================================================
        object_center = LEFT * 4.0
        stack_center = RIGHT * 3.0

        p_min, p_max = -2.6, 2.6
        line_half_length = 2.8

        phis = [0, PI/8, PI/4, 3*PI/8]   # 0, 22.5, 45, 67.5 degrees

        phi_tracker = ValueTracker(phis[0])
        p_tracker = ValueTracker(p_min)
        reveal_tracker = ValueTracker(0)

        # ============================================================
        # DENSITY FUNCTION: DOUBLE RECTANGLE
        # ============================================================
        outer_w, outer_h = 3.2, 2.2
        inner_w, inner_h = 1.6, 1.0

        def f(x, y):
            if abs(x) <= inner_w / 2 and abs(y) <= inner_h / 2:
                return 2
            elif abs(x) <= outer_w / 2 and abs(y) <= outer_h / 2:
                return 1
            return 0

        # ============================================================
        # HELPERS
        # ============================================================
        def world_point(origin, x, y):
            return origin + np.array([x, y, 0])

        def line_point(origin, phi, p, s):
            n = np.array([np.cos(phi), np.sin(phi), 0])
            t = np.array([-np.sin(phi), np.cos(phi), 0])
            xy = p * n + s * t
            return world_point(origin, xy[0], xy[1])

        # Faster numerical projection
        def projection_value(phi, p, samples=160):
            n = np.array([np.cos(phi), np.sin(phi)])
            t = np.array([-np.sin(phi), np.cos(phi)])

            s_vals = np.linspace(-line_half_length, line_half_length, samples)
            pts = p * n[None, :] + s_vals[:, None] * t[None, :]
            vals = np.array([f(x, y) for x, y in pts])

            ds = s_vals[1] - s_vals[0]
            return np.sum(vals) * ds

        def angle_color(alpha):
            return interpolate_color(BLUE, ORANGE, alpha)

        # ============================================================
        # PRECOMPUTE PROJECTIONS ONCE
        # ============================================================
        sampled_ps = np.linspace(p_min, p_max, 90)   # fewer points, still smooth
        all_values = {}
        max_proj = 0

        for phi in phis:
            vals = [projection_value(phi, p) for p in sampled_ps]
            all_values[phi] = vals
            max_proj = max(max_proj, max(vals))

        # ============================================================
        # TITLE / TEXT
        # ============================================================
        title = Text("Multiple Angles → More Information", font_size=40).to_edge(UP)

        subtitle = Text(
            "Each angle gives a different projection.",
            font_size=28
        ).next_to(title, DOWN, buff=0.2)

        self.play(Write(title), run_time=0.45 * SPEED)
        self.play(FadeIn(subtitle, shift=UP * 0.12), run_time=0.35 * SPEED)

        # ============================================================
        # LEFT: COORDINATE SYSTEM + OBJECT
        # ============================================================
        plane = NumberPlane(
            x_range=[-2.5, 2.5, 1],
            y_range=[-2.5, 2.5, 1],
            x_length=5.2,
            y_length=5.2,
            background_line_style={
                "stroke_opacity": 0.18,
                "stroke_width": 1,
                "stroke_color": GREY_B,
            },
        ).move_to(object_center)

        object_label = MathTex("f(x,y)").scale(0.9).next_to(plane, UP, buff=0.2)
        object_label.align_to(plane.get_corner(UL), LEFT)
        object_label.shift(RIGHT * 0.18)

        outer_circle = Circle(radius=2.0, color=WHITE, stroke_width=1.5)
        outer_circle.set_fill(GREY_C, opacity=1).move_to(object_center)

        inner_circle = Circle(radius=1.0, color=WHITE, stroke_width=1.5)
        inner_circle.set_fill(WHITE, opacity=1).move_to(object_center)

        self.play(
            FadeIn(plane),
            FadeIn(object_label),
            FadeIn(outer_circle),
            FadeIn(inner_circle),
            run_time=0.5 * SPEED
        )

        outer_rect = Rectangle(
            width=outer_w,
            height=outer_h,
            color=WHITE,
            stroke_width=1.5
        ).set_fill(GREY_C, opacity=1).move_to(object_center)

        inner_rect = Rectangle(
            width=inner_w,
            height=inner_h,
            color=WHITE,
            stroke_width=1.5
        ).set_fill(WHITE, opacity=1).move_to(object_center)

        self.play(
            Transform(outer_circle, outer_rect),
            Transform(inner_circle, inner_rect),
            run_time=6.5 * SPEED
        )

        # ============================================================
        # RIGHT: STACK FRAME
        # ============================================================
        stack_frame = Rectangle(
            width=6.0,
            height=5.2,
            stroke_color=GREY_B,
            stroke_width=1.2
        ).move_to(stack_center)

        stack_title = Text("Projection data", font_size=28).next_to(stack_frame, UP, buff=0.2)
        stack_title.shift(DOWN * 0.2)
        p_label = MathTex("p").scale(0.8).next_to(stack_frame, DOWN, buff=0.18)

        self.play(
            Create(stack_frame),
            FadeIn(stack_title),
            FadeIn(p_label),
            run_time=0.4 * SPEED
        )

        self.play(FadeOut(subtitle, shift=UP * 0.08), run_time=0.2 * SPEED)

        # ============================================================
        # LEFT: ACTIVE RODS
        # ============================================================
        main_rod = always_redraw(
            lambda: Line(
                line_point(object_center, phi_tracker.get_value(), 0, -line_half_length),
                line_point(object_center, phi_tracker.get_value(), 0,  line_half_length),
                color=angle_color(phi_tracker.get_value() / (3 * PI / 8)),
                stroke_width=5
            )
        )

        sweep_rod = always_redraw(
            lambda: Line(
                line_point(object_center, phi_tracker.get_value(), p_tracker.get_value(), -line_half_length),
                line_point(object_center, phi_tracker.get_value(), p_tracker.get_value(),  line_half_length),
                color=YELLOW,
                stroke_width=2.2
            )
        )

        angle_label = always_redraw(
            lambda: MathTex(
                rf"\phi={phi_tracker.get_value()/DEGREES:.1f}^\circ",
                color=angle_color(phi_tracker.get_value() / (3 * PI / 8))
            ).scale(0.8).next_to(plane.get_corner(UL), RIGHT, buff=0.18)
        )

        rod_label = always_redraw(
            lambda: MathTex(
                "L_{\\phi,0}",
                color=angle_color(phi_tracker.get_value() / (3 * PI / 8))
            ).scale(0.72).next_to(main_rod, DOWN, buff=0.12)
        )

        self.play(
            Create(main_rod),
            Create(sweep_rod),
            FadeIn(angle_label),
            FadeIn(rod_label),
            run_time=0.45 * SPEED
        )

        # ============================================================
        # ROW POSITIONS
        # ============================================================
        row_ys = np.linspace(
            stack_frame.get_top()[1] - 1.2,
            stack_frame.get_bottom()[1] + 0.8,
            len(phis)
        )

        intro_text = Text(
            "For each angle, sweep across to build one projection.",
            font_size=26
        ).to_edge(DOWN)

        self.play(FadeIn(intro_text, shift=UP * 0.12), run_time=0.3 * SPEED)

        # ============================================================
        # BUILD STACKED PROJECTIONS MUCH FASTER
        # ============================================================
        for i, phi in enumerate(phis):
            alpha = i / max(1, len(phis) - 1)
            color = angle_color(alpha)

            # rotate to new angle
            self.play(
                phi_tracker.animate.set_value(phi),
                p_tracker.animate.set_value(p_min),
                reveal_tracker.animate.set_value(0),
                run_time=0.4 * SPEED
            )

            # row baseline
            row_line = NumberLine(
                x_range=[p_min, p_max, 1],
                length=4.9,
                include_ticks=False,
                include_numbers=False,
                stroke_width=0.8,
                color=GREY_B,
            )
            row_line.move_to([stack_center[0], row_ys[i], 0])

            phi_tag = MathTex(
                rf"{phi/DEGREES:.1f}^\circ",
                color=color
            ).scale(0.6).next_to(row_line, LEFT, buff=0.12)

            self.play(
                FadeIn(row_line),
                FadeIn(phi_tag),
                run_time=0.18 * SPEED
            )

            values = all_values[phi]

            full_curve = VMobject(color=color, stroke_width=3.2)
            curve_points = []
            for p_val, val in zip(sampled_ps, values):
                x = row_line.n2p(p_val)[0]
                y = row_line.get_center()[1] + 0.5 * (val / max_proj)
                curve_points.append(np.array([x, y, 0]))
            full_curve.set_points_as_corners(curve_points)

            visible_curve = VMobject(color=color, stroke_width=3.2)
            visible_curve.add_updater(
                lambda mob, fc=full_curve: mob.become(
                    fc.copy().pointwise_become_partial(fc, 0, reveal_tracker.get_value())
                )
            )
            self.add(visible_curve)

            graph_dot = always_redraw(
                lambda rl=row_line, ph=phi: Dot(
                    np.array([
                        rl.n2p(p_tracker.get_value())[0],
                        rl.get_center()[1] + 0.5 * (projection_value(ph, p_tracker.get_value(), samples=120) / max_proj),
                        0
                    ]),
                    radius=0.04,
                    color=YELLOW
                )
            )
            self.add(graph_dot)

            # one continuous sweep instead of 90-120 tiny plays
            self.play(
                p_tracker.animate.set_value(p_max),
                reveal_tracker.animate.set_value(1),
                run_time=1.8 * SPEED,
                rate_func=linear
            )

            visible_curve.clear_updaters()
            visible_curve.become(full_curve)
            self.remove(graph_dot)

        # ============================================================
        # FINAL EMPHASIS
        # ============================================================
        final_text = Text(
            "Many angles build a dataset of line integrals.",
            font_size=28
        ).to_edge(DOWN)

        self.play(
            FadeOut(intro_text, shift=DOWN * 0.12),
            FadeIn(final_text, shift=UP * 0.12),
            run_time=0.4 * SPEED
        )

        self.wait(0.8)