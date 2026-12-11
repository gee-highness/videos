"""es07 camera moves: one move per picture, following the script's {move:...}. Fractions of the focus distance (push, side, rise)."""
CAMERA = {
    "01": dict(push=0.12), "01a": dict(push=0.06), "02": dict(push=0.10),
    "03": dict(side=0.10), "03a": dict(push=0.08), "03b": dict(push=0.08, side=0.02), "03c": dict(push=0.08), "03d": dict(side=0.10),
    "04": dict(side=0.14), "04a": dict(push=0.07),
    "05": dict(push=0.07), "05a": dict(push=0.08), "05b": dict(push=0.07, rise=0.02), "05c": dict(push=0.06),
    "06": dict(push=0.10), "06a": dict(push=0.12),
    "07": dict(push=0.07), "07a": dict(push=0.06),
    "08": dict(push=0.06), "09": dict(push=0.10),
    "10": dict(push=0.12), "10a": dict(side=-0.08, push=0.06),
    "11": dict(push=0.08), "12": dict(),
}
ACTION = {}
