"""es08 camera moves: one per picture, following the script's {move:...}. Fractions of the focus distance."""
CAMERA = {
    "01": dict(push=0.12), "01a": dict(push=0.10), "02": dict(push=0.12),
    "03": dict(push=0.10), "03a": dict(push=0.25),
    "04": dict(push=0.08), "04a": dict(push=0.06), "04b": dict(push=0.10),
    "05": dict(push=0.08),
    "06": dict(push=0.14), "06a": dict(side=0.06, push=0.08),
    "07": dict(side=0.12), "07a": dict(push=0.12), "07b": dict(push=0.08),
    "08": dict(push=0.06), "09": dict(push=0.10), "09a": dict(rise=0.05, push=0.07),
    "10": dict(push=0.10), "10a": dict(push=0.10), "11": dict(push=0.12), "12": dict(),
}
ACTION = {}
