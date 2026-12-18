"""Two isolated spherical Earths, zero initial relative velocity, radial infall."""
import math

GM = 398600.435507  # km^3/s^2, JPL DE440
MOON_GM = 4902.800118
R = 6371.0084  # mean radius, km
START = 384400.0


def elapsed(d):
    if not 2*R <= d <= START:
        raise ValueError("outside model")
    x = d / START
    return math.sqrt(START**3 / (4*GM)) * (math.acos(math.sqrt(x)) + math.sqrt(x*(1-x)))


def rows():
    for d in (START, START/2, START/4, 2*R):
        yield dict(center_distance_km=d, hours=elapsed(d)/3600,
                   remaining_h=(elapsed(2*R)-elapsed(d))/3600,
                   relative_km_s=math.sqrt(4*GM*(1/d-1/START)),
                   tide_ratio=GM/MOON_GM*(START/d)**3 if d >= START/4 else None)


if __name__ == "__main__":
    for row in rows():
        print(row)


def countdown(hours):
    """Ideal radial model. Radio time excludes electronics and surface offsets."""
    if not 0 <= hours <= elapsed(2*R)/3600:
        raise ValueError("outside model")
    lo,hi=2*R,START
    for _ in range(64):
        d=(lo+hi)*.5
        if elapsed(2*R)-elapsed(d) < hours*3600:
            lo=d
        else:
            hi=d
    return dict(hours_left=hours, distance_km=d,
                closing_km_s=math.sqrt(4*GM*(1/d-1/START)),
                facing_surface_echo_s=2*(d-2*R)/299792.458)
