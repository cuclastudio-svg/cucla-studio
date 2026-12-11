"""Deterministic timeline primitives for CUCLA V0.4."""
import math
def smooth(x):
    x=max(0.,min(1.,x))
    return x*x*(3-2*x)
def mix(a,b,u): return a+(b-a)*u
def sample(keys,t):
    if not keys: raise ValueError("Empty animation track")
    if t<=keys[0][0]: return keys[0][1]
    for (a,v),(b,w) in zip(keys,keys[1:]):
        if b<=a: raise ValueError("Unordered keyframes")
        if t<=b:
            u=smooth((t-a)/(b-a))
            return tuple(mix(x,y,u) for x,y in zip(v,w)) if isinstance(v,(tuple,list)) else mix(v,w,u)
    return keys[-1][1]
def reaction(t,event):
    """One-shot anticipation, surprise and recovery; no periodic jumping."""
    u=t-event
    return {
      "head_y":sample([(-.35,0),(-.12,8),(0,-20),(.18,-12),(.65,0)],u),
      "body_scale_y":sample([(-.35,1),(-.12,.85),(0,1.18),(.2,.94),(.65,1)],u),
      "eye_scale":sample([(-.35,1),(0,1.35),(.35,1.15),(.8,1)],u),
      "tail_angle":sample([(-.35,0),(.08,-24),(.3,12),(.8,0)],u)
    }
def camera(t,keys): return sample(keys,t)
def active_scene(scenes,t):
    return next((s for s in scenes if s["start"]<=t<s["end"]),None)
