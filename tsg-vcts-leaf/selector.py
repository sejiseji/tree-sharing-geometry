"""VCTS perspective size contract. Units: metres, pixels, positive camera depth.
Bound is a screen-space L-infinity diameter upper bound, not a radiance or aggregate image guarantee."""
import math
NEAR,MID,FAR=0,1,2
def bound(center,radius,diameter,focal_px,near_clip):
    if not all(math.isfinite(x) for x in (*center,radius,diameter,focal_px,near_clip)) or radius<0 or diameter<0 or focal_px<=0 or near_clip<=0:
        return math.inf
    x,y,z=center
    zmin=z-radius
    if zmin<=near_clip:return math.inf
    m=max(abs(x),abs(y))+radius
    return focal_px*diameter*(1/zmin+m/zmin**2)
def select(previous,u):
    # High-detail entry is immediate; coarsening requires a smaller upper bound.
    if previous not in (NEAR,MID,FAR) or not math.isfinite(u) or u<0:return NEAR
    if previous==NEAR:
        if u<=1.7:return FAR
        return MID if u<=6 else NEAR
    if previous==MID:
        if u>8:return NEAR
        return FAR if u<=1.7 else MID
    if u>8:return NEAR
    return MID if u>2.5 else FAR
