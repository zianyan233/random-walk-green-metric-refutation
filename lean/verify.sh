#!/usr/bin/env bash
# Check each original proof and query its declarations in the same Lean module.
set -euo pipefail
here=$(cd -- "$(dirname -- "$0")" && pwd)
project=${FORMAL_CONJECTURES_DIR:-"$HOME/open-math-agents/.oma/formal-conjectures"}
export ELAN_TOOLCHAIN
ELAN_TOOLCHAIN=$(cat "$project/lean-toolchain")
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT

mode=${1:---oma}
case "$mode" in
    --oma|--standalone) ;;
    *) printf 'Usage: %s [--oma|--standalone]\n' "$0" >&2; exit 2 ;;
esac

lake --dir "$project" env lean --version
printf 'formal-conjectures %s\n' "$(git -C "$project" rev-parse HEAD)"
printf 'mathlib %s\n' "$(git -C "$project/.lake/packages/mathlib" rev-parse HEAD)"

if [[ $mode == --oma ]]; then
    {
        echo 'import OMAReductions.R_mo_456293_R1'
        tail -n +2 "$here/Standalone.lean"
        echo 'example : GreenNote.MetricConjecture = (type_of% @OMA.S_mo_456293.main) := rfl'
        echo 'example : GreenNote.H2 = OMA.R_mo_456293_R1.H2 := rfl'
    } > "$scratch/InterfaceAudit.lean"
    lake --dir "$project" env lean -DwarningAsError=true "$scratch/InterfaceAudit.lean"
    echo 'Standalone targets are definitionally equal to both OMA targets.'
else
    echo 'Standalone replay using only Mathlib.'
fi

verify() {
    local source=$1 module=$2
    shift 2
    local input="$scratch/$module.lean" output="$scratch/$module.log" name
    printf '\nChecking %s\n' "$source"
    (cd "$here" && sha256sum "$source")
    if grep -Enw 'sorry|admit' "$here/$source"; then return 1; fi
    if [[ $mode == --oma ]]; then
        cp -- "$here/$source" "$input"
    else
        # Replace only the OMA import and the three references to its interface.
        cat "$here/Standalone.lean" > "$input"
        sed -e '1d' -e 's/^open OMA\.S_mo_456293$/open GreenNote/' \
            -e 's/type_of% @OMA\.S_mo_456293\.main/GreenNote.MetricConjecture/' \
            -e 's/OMA\.R_mo_456293_R1\.H2/GreenNote.H2/' "$here/$source" >> "$input"
    fi
    for name in "$@"; do printf '\n#print axioms %s\n' "$name" >> "$input"; done
    lake --dir "$project" env lean -DwarningAsError=true "$input" | tee "$output"
    for name in "$@"; do
        grep -Fqx "'$name' depends on axioms: [propext, Classical.choice, Quot.sound]" "$output"
    done
    printf 'Lean exit 0; axiom audit passed.\n'
}

verify mo-456293.lean Disproof OMA.disproof
verify mo-456293.R1.H2.lean Positivity OMA.solution
