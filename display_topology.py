"""Pure display-role planner; no macOS side effects or persistence."""
from dataclasses import dataclass
from typing import Optional, Tuple

@dataclass(frozen=True)
class Display:
    id: str
    builtin: bool
    x: float
    y: float
    w: float
    h: float
    mirrored: bool = False

@dataclass(frozen=True)
class Topology:
    mode: str
    primary: Optional[str] = None
    secondary: Optional[str] = None
    control: Optional[str] = None
    reason: str = ""

def classify(displays: Tuple[Display, ...]) -> Topology:
    def blocked(reason):
        return Topology("blocked", reason=reason)
    if not 1 <= len(displays) <= 3:
        return blocked("unsupported display count")
    if len({d.id for d in displays}) != len(displays) or any(not d.id or d.w <= 0 or d.h <= 0 or d.mirrored for d in displays):
        return blocked("invalid or mirrored display")
    builtins = [d for d in displays if d.builtin]
    if len(builtins) != 1:
        return blocked("one active built-in display required")
    mac = builtins[0]
    ext = sorted((d for d in displays if not d.builtin), key=lambda d:d.x, reverse=True)
    if not ext:
        return Topology("solo", primary=mac.id, control=mac.id)
    right = mac
    for d in ext:
        overlap_y = min(right.y + right.h, d.y + d.h) - max(right.y, d.y)
        if d.x+d.w > right.x+16 or abs(d.x+d.w-right.x)>32 or overlap_y < min(d.h,right.h)*0.5:
            return blocked("expected horizontal arrangement, Mac on right")
        if d.w/d.h < 2:
            return blocked("external display is not ultrawide")
        right = d
    return Topology("dual_uw" if len(ext)==2 else "single_uw", primary=ext[0].id, secondary=ext[1].id if len(ext)==2 else None, control=mac.id)
