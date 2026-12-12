#!/usr/bin/env python3
"""Launch the vendored Agrimate Julia host.

    python drivers/run.py --anomalies --restrictions --t-max 312

Julia 1.6.5 only (Intel build; on Apple Silicon this wraps ``arch -x86_64``).
Do not run ``Pkg.update()`` or ``Pkg.resolve()``. Package versions are pinned
in ``agrimate_julia/Manifest.toml``.

Environment:
    AGRIMATE_JULIA   path to julia 1.6.5 (default: the local 2025 install)
    AGRIMATE_INPUT   input directory of the seven CSVs
    AGRIMATE_OUTPUT  NetCDF output root
"""
from __future__ import annotations

import argparse
import os
import platform
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT / "agrimate_julia"
DEFAULT_JULIA = Path("/Users/mjp38/GitHub/agrimate-2025/julia/julia-1.6.5/bin/julia")
DEFAULT_INPUT = ROOT / "inputs" / "generated" / "agrimate_input"
DEFAULT_OUTPUT = ROOT / "agrimate_julia" / "data"
# Supplier settings from the supplement figure captions (Kuhla et al. 2025,
# Figs. G.1 rice, G.2 maize). Code ζ = 1 − caption ζ₀. Crops not listed keep
# the Params defaults (wheat is the published default).
FIGURE_SETTINGS = {
    "rice": "(α = 2.2, α_foreign = 2.2, ζ = 0.7, x_minimum = 0.2)",
    "maize": "(α = 1.5, α_foreign = 2.7, ζ = 0.5, τ_exp = 0.8)",
}


def julia_cmd() -> list[str]:
    exe = Path(os.environ.get("AGRIMATE_JULIA", DEFAULT_JULIA))
    cmd = [str(exe), f"--project={PROJECT.as_posix()}"]
    # Apple Silicon only: the pinned interpreter is the Intel 1.6.5 build.
    if sys.platform != "win32" and platform.machine() == "arm64":
        cmd = ["arch", "-x86_64", *cmd]
    return cmd


def julia_path(p: Path) -> str:
    """Absolute path with forward slashes so Julia on Windows can open it."""
    return p.expanduser().resolve().as_posix()


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--t-max", type=int, default=312)
    p.add_argument("--crop", choices=("wheat", "rice", "maize"), default="wheat")
    p.add_argument("--anomalies", action="store_true", help='production_anomalies="FAOsince-2005"')
    p.add_argument("--restrictions", action="store_true", help='export_restrictions="2007-2011"')
    p.add_argument("--inputroot", type=Path, default=Path(os.environ.get("AGRIMATE_INPUT", DEFAULT_INPUT)))
    p.add_argument("--outputroot", type=Path, default=Path(os.environ.get("AGRIMATE_OUTPUT", DEFAULT_OUTPUT)))
    p.add_argument("--verbose", action="store_true", default=True)
    p.add_argument("--coupled", action="store_true", help="Gate 1: wheat+rice+maize (GATE1_DESIGN.md)")
    p.add_argument("--xi", type=float, default=0.0, help="Gate 1 substitution scale ξ (0, 0.3, 0.6)")
    p.add_argument("--crops", default="wheat,rice,maize", help="Crops in a coupled run, comma-separated")
    p.add_argument(
        "--refroot",
        type=Path,
        default=None,
        help="Root with reference/crop_price_index_<crop>.csv from undisturbed runs (default: --outputroot)",
    )
    p.add_argument(
        "--figure-settings",
        action="store_true",
        help="Crop-specific α, α_foreign, ζ, x_minimum from FIGURE_SETTINGS (single-crop and coupled)",
    )
    p.add_argument(
        "--use-cache",
        action="store_true",
        help="Reuse agrimate_cache (Nash init). Default is a fresh init.",
    )
    args = p.parse_args()

    anomalies = 'production_anomalies = "FAOsince-2005",' if args.anomalies else ""
    restrictions = 'export_restrictions = "2007-2011",' if args.restrictions else ""
    inputroot = julia_path(args.inputroot)
    outputroot = julia_path(args.outputroot)
    refroot = julia_path(args.refroot) if args.refroot is not None else outputroot
    settings = FIGURE_SETTINGS if args.figure_settings else {}
    crop_params = "Dict{String,Any}(" + ", ".join(f'"{c}" => {v}' for c, v in settings.items()) + ")"
    call = (
        f'simulate_coupled(params; crops = ({", ".join(repr(c.strip()).replace(chr(39), chr(34)) for c in args.crops.split(","))},), '
        f'crop_params = crop_params, ξ = {args.xi}, '
        f't_max = {args.t_max}, inputroot = "{inputroot}", outputroot = "{outputroot}", '
        f'reference_root = "{refroot}", use_cache = {str(args.use_cache).lower()}, '
        f'verbose = {str(args.verbose).lower()})'
        if args.coupled
        else (
            f"simulate(params; t_max = {args.t_max}, "
            f'inputroot = "{inputroot}", outputroot = "{outputroot}", '
            f'use_cache = {str(args.use_cache).lower()}, '
            f"verbose = {str(args.verbose).lower()})"
        )
    )
    wrapper = f"""
using DrWatson
@quickactivate "Agrimate"
using Dates
include(srcdir("simulation.jl"))
params = Params(
    crops = "{args.crop}",
    baseline = "2007-2009",
    regions = "AgrimateEU28",
    extra_regions = Dict{{String,Any}}("Egypt" => "EGY"),
    start = Date(2000, 1, 1),
    ξ = {args.xi},
    {anomalies}
    {restrictions}
)
crop_params = {crop_params}
{"" if args.coupled else f'apply_crop_overrides!(params, get(crop_params, "{args.crop}", NamedTuple()))'}
@info "supplier settings" params.crops params.α params.α_foreign params.ε_d params.ε_d_foreign params.ζ params.x_minimum crop_params
{call}
"""
    cmd = julia_cmd() + ["-e", wrapper]
    print(" ".join(cmd[:4]), "...", file=sys.stderr)
    return subprocess.call(cmd, cwd=PROJECT)


if __name__ == "__main__":
    raise SystemExit(main())
