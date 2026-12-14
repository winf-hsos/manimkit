"""A small example: the binary number 101 is the decimal number 5."""
from manimkit.scene import *

X = [-3, 0, 3]


class Clip(ClipScene):
    def construct(self):
        s = self.style
        self.header()
        question = self.txt("what number do you see?", 0, 2.1, .37, bold=True)
        digits = [self.num(d, x, .2, 1.4) for d, x in zip("101", X)]
        self.add(question, *digits)

        self.at(1)
        places = VGroup(*[self.txt(v, x, -1.25, .34, s.gray_light, mono=True, bold=True) for v, x in zip("421", X)])
        self.play(FadeOut(question), FadeIn(self.heading("binary", "base 2")), run_time=.4)
        self.at(1, mark=0)
        self.play(LaggedStart(*(FadeIn(m, shift=.1 * UP) for m in places[::-1]), lag_ratio=.4), run_time=1.2)

        for mark, k in enumerate([0, 1, 2]):
            self.at(2, mark=mark)
            color = s.yellow if k != 1 else s.gray
            self.play(digits[k].animate.set_color(color), places[k].animate.set_color(color), run_time=.3)

        result = self.txt("binary 101 = decimal 5", 0, -2.35, .4, s.yellow, bold=True)
        self.at(2, mark=3)
        self.show(result)
        self.end()
