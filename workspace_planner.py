"""Deterministic advisory assignment for workspace windows; no OS side effects."""
from dataclasses import dataclass
from functools import lru_cache
from typing import Optional, Tuple

@dataclass(frozen=True)
class Slot:
    id: str
    display: str
    role: str
    w: int
    h: int
    emphasis: int = 0

@dataclass(frozen=True)
class Window:
    id: str
    project: Optional[str]
    role: str
    priority: int
    min_w: int
    min_h: int
    current_slot: Optional[str] = None
    preferred_display: Optional[str] = None
    focused: bool = False
    protected: bool = False
    pinned: bool = False
    current_display: Optional[str] = None

@dataclass(frozen=True)
class Plan:
    assignments: Tuple[Tuple[str,str], ...]
    deferred: Tuple[str, ...]
    reasons: Tuple[str, ...]
    auto_eligible: bool
    score: int

def plan(windows: Tuple[Window,...], slots: Tuple[Slot,...], active_project: str, intent: str, stable: bool) -> Plan:
    """Global bounded matching. Slots must be certified disjoint by the caller.
    Unknown/protected/overflow windows prohibit automatic application.
    """
    if intent not in ("focus","parallel","review","control"):
        raise ValueError("unknown intent")
    if not active_project or len(windows)>24 or len(slots)>10:
        raise ValueError("missing project or planning bound exceeded")
    if len({w.id for w in windows})!=len(windows) or len({s.id for s in slots})!=len(slots):
        raise ValueError("duplicate identity")
    roles={"work","reference","monitor","control"}
    if any(not w.id or w.role not in roles or not 0<=w.priority<=100 or min(w.min_w,w.min_h)<=0 for w in windows):
        raise ValueError("invalid window")
    if any(not s.id or not s.display or s.role not in roles or min(s.w,s.h)<=0 or not 0<=s.emphasis<=100 for s in slots):
        raise ValueError("invalid slot")
    ws=tuple(sorted(windows,key=lambda w:w.id))
    ss=tuple(sorted(slots,key=lambda s:s.id))
    reasons=set()
    if not stable: reasons.add("topology not stable")
    def score(w,s):
        if w.protected or w.project is None or w.min_w>s.w or w.min_h>s.h:
            return None
        if w.pinned and w.current_slot!=s.id: return None
        if (w.role=="control")!=(s.role=="control"): return None
        v=100+w.priority
        v+=55 if w.project==active_project else 0
        v+=45 if w.role==s.role else 0
        v+=35 if w.current_slot==s.id else 0
        v+=15 if w.preferred_display==s.display else 0
        if intent=="focus" and w.focused: v+=2*s.emphasis
        elif intent=="review" and w.role in ("work","reference"): v+=s.emphasis
        elif intent=="control" and w.role=="control": v+=s.emphasis
        return v
    # Pinned slots are reserved even if their occupant cannot be moved.
    reserved={}
    for w in ws:
        if w.pinned and w.current_slot:
            if w.current_slot in reserved: raise ValueError("conflicting pins")
            reserved[w.current_slot]=w.id
    @lru_cache(None)
    def solve(i,mask):
        if i==len(ws): return (0,0,())
        w=ws[i]; count,val,tail=solve(i+1,mask); best=(count,val,(-1,)+tail)
        for j,s in enumerate(ss):
            if mask&(1<<j) or (s.id in reserved and reserved[s.id]!=w.id): continue
            v=score(w,s)
            if v is None: continue
            count,val,tail=solve(i+1,mask|(1<<j))
            if (count+1,val+v)>best[:2]: best=(count+1,val+v,(j,)+tail)
        return best
    _,total,choice=solve(0,0)
    assigned=[]; deferred=[]
    for w,j in zip(ws,choice):
        if j<0:
            deferred.append(w.id)
            reasons.add("unassigned or protected window")
        else:
            s=ss[j]; assigned.append((w.id,s.id))
            if w.current_display!=s.display: reasons.add("cross-display or unknown origin")
            if w.project!=active_project: reasons.add("inactive project")
    return Plan(tuple(assigned),tuple(deferred),tuple(sorted(reasons)),not reasons,total)
