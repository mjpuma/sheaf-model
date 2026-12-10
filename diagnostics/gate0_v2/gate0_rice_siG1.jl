# Rice hindcast on Kilian's 2026-11-18 inputs, default parameters or the
# Supplement Fig. G.1 caption set (alpha=2.2, alpha_I=2.2, zeta_0=0.3, x_min=0.2).
# Host: /Users/mjp38/GitHub/agrimate (NLopt_jll 2.7.1), published maxtime=60.
#
#   cd /Users/mjp38/GitHub/agrimate && \
#   arch -x86_64 .../julia-1.6.5/bin/julia --project=/Users/mjp38/GitHub/agrimate \
#     /Users/mjp38/GitHub/sheaf-model/diagnostics/gate0_v2/gate0_rice_siG1.jl PARAMSET [SCENARIO]
#
# PARAMSET  default (code defaults, same as rice_t312_kilian_v2), g1z, or g1
# SCENARIO  crisis (default), undisturbed, anomalies_only, restrictions_only
#
# g1z mapping (paper -> code): alpha -> α, alpha_I -> α_foreign,
# zeta_0 -> ζ = 1 - zeta_0, x_min -> x_minimum. The code weights the sales
# penalty by (1 - ζ); the published sensitivity runs labelled ζ=0.0 and ζ=0.5
# store ζ = 1.0 and 0.5. g1 is the earlier run with ζ = zeta_0 = 0.3, kept so
# its outputs still match their provenance. α_domestic is left at its default;
# α_adj = true rescales it per region. ε_d and ε_d_foreign follow from α and
# α_foreign by default.
using DrWatson
@quickactivate "Agrimate"

using Dates
using SHA: sha256

include(srcdir("simulation.jl"))

const AGRIMATE = "/Users/mjp38/GitHub/agrimate"
const SHEAF = dirname(dirname(dirname(@__FILE__)))
const INPUTROOT = joinpath(AGRIMATE, "data", "gate0_v2", "inputs_kilian_2026-11-18")
const OUTPARENT = joinpath(SHEAF, "diagnostics", "gate0_v2", "runs")
const SCENARIOS = Dict(
    "crisis" => (production_anomalies = "FAOsince-2005", export_restrictions = "2007-2011"),
    "undisturbed" => (production_anomalies = nothing, export_restrictions = nothing),
    "anomalies_only" => (production_anomalies = "FAOsince-2005", export_restrictions = nothing),
    "restrictions_only" => (production_anomalies = nothing, export_restrictions = "2007-2011"),
)
const PARAMSETS = Dict(
    "default" => NamedTuple(),
    "g1z" => (α = 2.2, α_foreign = 2.2, ζ = 0.7, x_minimum = 0.2),
    "g1" => (α = 2.2, α_foreign = 2.2, ζ = 0.3, x_minimum = 0.2),
)

function head_or_refuse(repo; untracked = "all")
    por = strip(read(`git -C $repo status --porcelain --untracked-files=$untracked`, String))
    isempty(por) || error("refusing to write outputs: $repo is dirty:\n$por")
    return readchomp(`git -C $repo rev-parse HEAD`)
end

function main()
    1 <= length(ARGS) <= 2 || error("usage: gate0_rice_siG1.jl PARAMSET [SCENARIO]")
    paramset = ARGS[1]
    scenario = length(ARGS) >= 2 ? ARGS[2] : "crisis"
    haskey(PARAMSETS, paramset) || error("unknown paramset $paramset")
    haskey(SCENARIOS, scenario) || error("unknown scenario $scenario")
    agrimate_commit = head_or_refuse(AGRIMATE)
    sheaf_commit = head_or_refuse(SHEAF; untracked = "no")
    name = join(filter(!isempty, [
        "rice_t312_kilian_v2_$(paramset)",
        scenario == "crisis" ? "" : scenario,
    ]), "_")
    outputroot = joinpath(OUTPARENT, name)
    isdir(outputroot) && rm(outputroot; recursive = true)
    mkpath(outputroot)
    rice_files = sort(filter(f -> occursin("crop=rice", f), readdir(INPUTROOT; join = true)))
    overrides = PARAMSETS[paramset]
    open(joinpath(outputroot, "provenance.txt"), "w") do io
        println(io, "agrimate_commit $agrimate_commit")
        println(io, "sheaf_commit $sheaf_commit")
        println(io, "crop rice  t_max 312  inputs kilian_v2  scenario $scenario")
        println(io, "paramset $paramset  overrides $overrides")
        println(io, "stop_rule SLSQP maxtime = 60 (published)")
        for f in rice_files
            println(io, bytes2hex(open(sha256, f)), "  ", f)
        end
    end
    params = Params(;
        crops = "rice",
        baseline = "2007-2009",
        regions = "AgrimateEU28",
        extra_regions = Dict{String,Any}("Egypt" => "EGY"),
        start = Date(2000, 1, 1),
        SCENARIOS[scenario]...,
        overrides...,
    )
    println("paramset $paramset scenario $scenario α=$(params.α) α_foreign=$(params.α_foreign) ",
            "ε_d=$(params.ε_d) ε_d_foreign=$(params.ε_d_foreign) ζ=$(params.ζ) x_minimum=$(params.x_minimum)")
    flush(stdout)
    t0 = time()
    simulate(params; t_max = 312, inputroot = INPUTROOT, outputroot = outputroot,
             verbose = true, use_cache = false, use_netcdf_input = false,
             progressbar_name = "rice_$(paramset)")
    dt = time() - t0
    open(joinpath(outputroot, "walltime.txt"), "w") do io
        println(io, "agrimate_commit $agrimate_commit")
        println(io, "seconds $dt")
    end
    println("done $name $dt")
end

main()
