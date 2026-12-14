"""Independent audit of affine unilateral contact, without polygon moments.

The production model integrates clipped polygons.  This reviewer integrates
positive x intervals at each y, splitting y wherever the zero-pressure line
crosses a rectangle corner.  Four-point Gaussian quadrature is exact for the
piecewise-polynomial integrands here, up to floating-point roundoff.

Coordinates are metres; affine coefficients are Pa, Pa/m, Pa/m.  This file is
an audit tool and does not generate or modify production mechanics results.
"""
from __future__ import annotations

import math
from typing import Iterable
import numpy as np


def integrate_rect(cx: float, cy: float, length: float, width: float,
                   coefficients: Iterable[float]) -> dict:
    a, b, c = map(float, coefficients)
    xl, xr = cx-length/2, cx+length/2
    yl, yr = cy-width/2, cy+width/2
    splits = [yl, yr]
    if c != 0:
        for x in (xl, xr):
            y = -(a+b*x)/c
            if yl < y < yr:
                splits.append(y)
    splits = sorted(set(splits))
    nodes, weights = np.polynomial.legendre.leggauss(4)
    accum = np.zeros(4)  # contact area, N, integral x*p, integral y*p
    for bottom, top in zip(splits[:-1], splits[1:]):
        half = (top-bottom)/2
        mid = (top+bottom)/2
        for node, weight in zip(nodes, weights):
            y = mid+half*node
            k = a+c*y
            lo, hi = xl, xr
            if b > 0:
                lo = max(lo, -k/b)
            elif b < 0:
                hi = min(hi, -k/b)
            elif k <= 0:
                continue
            if hi <= lo:
                continue
            force = k*(hi-lo)+b*(hi*hi-lo*lo)/2
            first_x = k*(hi*hi-lo*lo)/2+b*(hi**3-lo**3)/3
            accum += half*weight*np.array([hi-lo, force, first_x, y*force])
    area, normal, qx, qy = map(float, accum)
    return {
        'contact_area_m2': area,
        'normal_N': normal,
        'first_moment_x_Nm': qx,
        'first_moment_y_Nm': qy,
        'cop_m': [qx/normal, qy/normal] if normal > 1e-9 else None,
        'peak_pressure_Pa': max(0.0, *(a+b*x+c*y for x in (xl,xr) for y in (yl,yr))),
    }


def integrate_support(feet: list[dict], coefficients: Iterable[float]) -> dict:
    rows = [integrate_rect(f['cx'], f['cy'], f['L'], f['W'], coefficients) for f in feet]
    normal = sum(r['normal_N'] for r in rows)
    qx = sum(r['first_moment_x_Nm'] for r in rows)
    qy = sum(r['first_moment_y_Nm'] for r in rows)
    return {
        'feet': rows,
        'normal_N': normal,
        'first_moment_x_Nm': qx,
        'first_moment_y_Nm': qy,
        'cop_m': [qx/normal,qy/normal] if normal>1e-9 else None,
        'contact_area_m2': sum(r['contact_area_m2'] for r in rows),
        'peak_pressure_Pa': max(r['peak_pressure_Pa'] for r in rows),
    }


def tangential_balance(cops: list[list[float]], normal: list[float],
                       reactions: list[list[float]], target_force: list[float],
                       target_mz: float, mu: float) -> dict:
    actual = np.sum(reactions, axis=0)
    moment = sum(r[0]*t[1]-r[1]*t[0] for r,t in zip(cops,reactions))
    return {
        'force_residual_N': float(np.linalg.norm(actual-np.asarray(target_force))),
        'yaw_residual_Nm': float(abs(moment-target_mz)),
        'mu_required_per_foot': [math.hypot(*t)/n if n>1e-9 else (0. if math.hypot(*t)<1e-9 else math.inf)
                                 for t,n in zip(reactions,normal)],
        'friction_ok': all(math.hypot(*t)<=mu*n+1e-7 for t,n in zip(reactions,normal)),
    }


if __name__ == '__main__':
    import json
    feet=[{'cx':0.,'cy':-1.,'L':2.4,'W':1.1},{'cx':0.,'cy':1.,'L':2.4,'W':1.1}]
    result=integrate_support(feet,[200000/5.28,0,0])
    assert abs(result['normal_N']-200000)<1e-7
    assert abs(result['contact_area_m2']-5.28)<1e-12
    print(json.dumps(result,ensure_ascii=False,indent=2))
