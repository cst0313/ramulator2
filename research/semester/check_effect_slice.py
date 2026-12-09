"""Finite checks for a dead-result, ordered short-circuit readiness model."""

import argparse
from itertools import product
import json
from pathlib import Path


# A gate returns a Boolean, emits before returning, throws, or never returns.
PURE = ("true", "false")
OPAQUE = (*PURE, "emit_true", "emit_false", "throw", "nonreturn")


def evaluate(gates, *, start=0, stop=None, observe_result=False):
    events = []
    visited = []
    ready = True
    for index in range(start, len(gates) if stop is None else stop):
        gate = gates[index]
        visited.append(index)
        if gate.startswith("emit_"):
            events.append(["emit", index])
        if gate in ("throw", "nonreturn"):
            return {"events": events, "exit": gate, "visited": visited}
        if gate.endswith("false"):
            ready = False
            break
    if observe_result:
        events.append(["ready", ready])
    return {"events": events, "exit": "return", "visited": visited}


def observation(result):
    return result["events"], result["exit"]


def check():
    placements = []
    for size in range(1, 6):
        for mask in product((False, True), repeat=size):
            prefix_length = max((i + 1 for i, effect in enumerate(mask) if effect), default=0)
            cases = 0
            max_saved = 0
            shorter_prefixes_distinguished = set()
            for gates in product(*(OPAQUE if effect else PURE for effect in mask)):
                original = evaluate(gates)
                residual = evaluate(gates, stop=prefix_length)
                assert observation(original) == observation(residual), (mask, gates)
                assert residual["visited"] == original["visited"][:prefix_length]
                max_saved = max(max_saved, len(original["visited"]) - len(residual["visited"]))
                for stop in range(prefix_length):
                    if observation(original) != observation(evaluate(gates, stop=stop)):
                        shorter_prefixes_distinguished.add(stop)
                cases += 1
            assert shorter_prefixes_distinguished == set(range(prefix_length))
            assert max_saved == size - prefix_length
            placements.append({
                "gates": size, "opaque_positions_zero_based": [i for i, effect in enumerate(mask) if effect],
                "assignments": cases, "worst_case_residual_visits": prefix_length,
                "max_removed_visits": max_saved,
            })

    examples = {
        "pure_prefix_masks_emit": (("false", "emit_true"), {}, {"start": 1}),
        "pure_prefix_masks_throw": (("false", "throw"), {}, {"start": 1}),
        "live_terminal_result": (("emit_true", "false"), {"observe_result": True},
                                 {"stop": 1, "observe_result": True}),
        "uncertified_suffix_may_not_return": (("emit_true", "nonreturn"), {}, {"stop": 1}),
        "independent_entry_emit_allows_pure_suffix": (("emit_true", "false"), {}, {"stop": 1}),
    }
    witnesses = {}
    for name, (gates, reference_args, slice_args) in examples.items():
        original = evaluate(gates, **reference_args)
        residual = evaluate(gates, **slice_args)
        equal = observation(original) == observation(residual)
        assert equal == (name == "independent_entry_emit_allows_pure_suffix")
        witnesses[name] = {"gates": gates, "original": original, "slice": residual, "equal": equal}
    return {
        "scope": "Python model only. A gate visit is an operation count, never time.",
        "assignments": sum(row["assignments"] for row in placements),
        "placements": placements,
        "witnesses": witnesses,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    result = check()
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"Checked {result['assignments']:,} assignments across {len(result['placements'])} placements.")
