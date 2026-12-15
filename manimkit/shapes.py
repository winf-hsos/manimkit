"""Shapes that recur in computer science clips: logic gates, wires, lamps,
bit dots and the boxes a circuit disappears into, drawn like the gates on the stagekit
slides (outline only, distinctive shapes after IEEE 91).

Every gate is a VGroup with `.inputs` (points, top first) and `.output`, so
wires can be laid from pin to pin:

    g = and_gate(0, -.9, color=style.gray_light)
    wire([a_pin, (x, y), g.inputs[0]])
"""
from __future__ import annotations

import numpy as np
from manim import Arc, Circle, CubicBezier, Dot, Line, RoundedRectangle, VGroup, VMobject


def _p(x, y):
    return np.array([x, y, 0.])


def _gate(parts, inputs, output, color, width):
    g = VGroup(*parts).set_stroke(color, width)
    g.inputs = [_p(*q) for q in inputs]
    g.output = _p(*output)
    return g


def and_gate(x, y, w=1.1, h=.9, color="#B6BEC6", width=3.5, pins=2):
    x0, r = x - w / 2, h / 2
    xm = x0 + w - r
    parts = [Line(_p(x0, y - r), _p(x0, y + r)), Line(_p(x0, y + r), _p(xm, y + r)), Line(_p(x0, y - r), _p(xm, y - r)),
             Arc(radius=r, start_angle=np.pi / 2, angle=-np.pi, arc_center=_p(xm, y))]
    ys = np.linspace(y + h / 4, y - h / 4, pins) if pins > 1 else [y]
    return _gate(parts, [(x0, v) for v in ys], (x + w / 2, y), color, width)


def _or_outline(x0, y, w, h):
    top, bottom, tip = _p(x0, y + h / 2), _p(x0, y - h / 2), _p(x0 + w, y)
    back = CubicBezier(top, _p(x0 + .22 * w, y + h / 4), _p(x0 + .22 * w, y - h / 4), bottom)
    upper = CubicBezier(top, _p(x0 + .55 * w, y + h / 2), _p(x0 + .85 * w, y + .2 * h), tip)
    lower = CubicBezier(bottom, _p(x0 + .55 * w, y - h / 2), _p(x0 + .85 * w, y - .2 * h), tip)
    return [back, upper, lower]


def or_gate(x, y, w=1.1, h=.9, color="#B6BEC6", width=3.5):
    x0 = x - w / 2
    inset = .16 * w
    return _gate(_or_outline(x0, y, w, h), [(x0 + inset, y + h / 4), (x0 + inset, y - h / 4)], (x + w / 2, y), color, width)


def xor_gate(x, y, w=1.1, h=.9, color="#B6BEC6", width=3.5):
    x0 = x - w / 2
    gap = .14 * w
    parts = _or_outline(x0 + gap, y, w - gap, h)
    parts.append(CubicBezier(_p(x0, y + h / 2), _p(x0 + .22 * w, y + h / 4), _p(x0 + .22 * w, y - h / 4), _p(x0, y - h / 2)))
    inset = .15 * w
    return _gate(parts, [(x0 + inset, y + h / 4), (x0 + inset, y - h / 4)], (x + w / 2, y), color, width)


def wire(points, color="#4A5259", width=2.5) -> VMobject:
    """A wire through the given points, corners and all.

    It lies behind everything else (z_index -1), so a dot that travels along it,
    or a gate, lamp or place it ends at, is never crossed by it, whatever order
    they were added in (Nicolas, 2026-12-15: lines always behind what they connect).
    """
    v = VMobject(stroke_color=color, stroke_width=width)
    v.set_points_as_corners([_p(*q[:2]) for q in points])
    v.set_z_index(-1)
    return v


def junction(x, y, color="#4A5259", r=.045):
    return Dot(_p(x, y), radius=r, color=color)


def lamp(x, y, r=.13, color="#7D868F", width=2.5):
    """An output that lights up: lamp.set_fill(color, 1) switches it on."""
    return Circle(radius=r, stroke_color=color, stroke_width=width).move_to(_p(x, y))


def box(x, y, w, h, color="#B6BEC6", width=2.5, radius=.08):
    return RoundedRectangle(width=w, height=h, corner_radius=radius, stroke_color=color, stroke_width=width).move_to(_p(x, y))


def place(x, y, r=.2, color="#4A5259", width=2.5):
    """An empty place for one bit: a ring that a bit dot can fill."""
    return Circle(radius=r, stroke_color=color, stroke_width=width).move_to(_p(x, y))


def bit_dot(x, y, r=.2, color="#FFFFFF"):
    """A one as a solid dot, sized to sit in a place of the same radius."""
    return Circle(radius=r, stroke_width=0, fill_color=color, fill_opacity=1).move_to(_p(x, y))
