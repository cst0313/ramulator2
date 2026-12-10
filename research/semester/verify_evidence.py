"""Check retained evidence, with optional original timing ZIPs and Lean kernel."""

import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from check_effect_slice import check as check_slice
from plot_results import CASES, STANDARDS, read_samples


ROOT = Path(__file__).resolve().parents[2]
RESEARCH = ROOT / "research"
RESULTS = RESEARCH / "results"


def digest(content):
    return hashlib.sha256(content).hexdigest()


def git_content(path, revision="HEAD"):
    return subprocess.check_output(["git", "show", f"{revision}:{path}"], cwd=ROOT)


def json_file(path):
    return json.loads(path.read_bytes())


def check_source_hashes(manifest, baseline=None):
    for path, expected in manifest.items():
        revision = "HEAD"
        if path.startswith("baseline:"):
            assert baseline is not None
            path = path.removeprefix("baseline:")
            revision = baseline
        assert digest(git_content(path, revision)) == expected, path
    return len(manifest)


def check_lean(lean):
    directory = RESEARCH / "lean"
    proof = git_content("research/lean/Rules.lean")
    saved = json_file(directory / "verification.json")
    assert digest(proof) == saved["source_sha256"]
    source_count = check_source_hashes(json_file(directory / "source-manifest.json")["sha256"],
                                      baseline="c6c7a5de")
    names = re.findall(r"^theorem (\w+)", proof.decode(), re.M)
    assert len(names) == saved["theorem_count"] == 16 and set(names) == saved["axioms"].keys()
    allowed = {"propext", "Classical.choice", "Quot.sound"}
    expected_lines = set()
    for name, axioms in saved["axioms"].items():
        assert set(axioms) <= allowed
        statement = f"depends on axioms: [{', '.join(axioms)}]" if axioms else "does not depend on any axioms"
        expected_lines.add(f"'Ramulator.{name}' {statement}")
    stdout = (directory / "proof.log").read_text(encoding="utf-8")
    assert expected_lines == set(stdout.splitlines())
    if lean:
        version = subprocess.check_output([lean, "--version"], text=True).strip()
        assert "version 4.19.0," in version and "6caaee842e94" in version, version
        rerun = subprocess.check_output([lean, "Rules.lean"], cwd=directory, text=True)
        assert expected_lines == set(rerun.splitlines())
    return {"abstract_theorems": len(names), "source_hashes": source_count,
            "kernel_rerun": bool(lean)}


def check_query():
    folder = RESULTS / "query-obligation-6663"
    base = "research/results/query-obligation-6663"
    sources = check_source_hashes(json_file(folder / "sources.json"))
    outcomes = json_file(folder / "observations.json")
    archive_hashes = json_file(folder / "raw-file-hashes.json")
    for control, record in outcomes.items():
        for kind in ("original", "unsafe_omit"):
            name = f"{control}.{kind.replace('_', '-')}.txt"
            content = git_content(f"{base}/{name}")
            assert digest(content) == archive_hashes[name]
            assert content.decode() == record[kind]
            assert record[kind].startswith("public_identity_equal 1\n")
        equal = record["original"] == record["unsafe_omit"]
        assert equal == record["same_full_observation"] == (control == "stock")
        assert record["production_decision"] == "REFUSE"
    assert set(outcomes) == {"stock", "counter", "exception", "arrival", "opaque", "interposition"}
    decision = json_file(folder / "decision.json")
    assert decision["status"] == "REFUSE" and not decision["generated_candidate"]
    assert not decision["stock_positive_certificate"] and decision["performance_gate"] == "NOT ENTERED"
    ipa = (folder / "node-effect-analysis.txt").read_text(encoding="utf-8")
    assert "Function found to be looping pure: bool Ramulator::DRAMNode::check_timing" in ipa
    symbols = (folder / "query-elf-symbols.txt").read_text(encoding="utf-8")
    assert re.search(r"GLOBAL DEFAULT\s+\d+\s+_ZN9Ramulator8DRAMNode12check_timing\w*\n", symbols)
    assert re.search(r"LOCAL\s+DEFAULT\s+\d+\s+_ZN9Ramulator8DRAMNode12check_timing\w*\.localalias", symbols)
    assert "Expected one compiler-emitted node query symbol" in (folder / "attempt-6662.log").read_text()
    return {"source_hashes": sources, "witness_outputs": 2 * len(outcomes), "native_rerun": False}


def check_6660_archive(path):
    expected = "58e2bf2da45fab0a6cf6459d5e8fda2b7bdcaa09c66cc1c8538bc0b939943a54"
    assert digest(path.read_bytes()) == expected
    with ZipFile(path) as archive:
        assert archive.testzip() is None
        names = archive.namelist()
        assert len(names) == len(set(names))
        read = lambda name: archive.read("results-6660/" + name)
        for name in ("samples.json", "summary.json", "semantic.json", "COMPLETE"):
            assert read(name) == git_content(f"research/results/pgx-6660/{name}")
        environment = json.loads(read("environment.json"))
        assert environment["machine"] == "aarch64"
        assert environment["pinned_cpu"] in environment["allocated_cpus"]
        semantic = json.loads(read("semantic.json"))
        timed = json.loads(read("samples.json"))
        assert len(semantic) == 15 and len(timed) == 100
        refs, command_count, witness_count = {}, 0, 0
        for sample in semantic + timed:
            case = f"{sample['traffic']}{sample['q']}"
            tag, mode = sample["tag"], sample["mode"]
            stem = f"{case}.{tag}.{mode}"
            payload = json.loads(read(stem + ".json"))
            assert payload["seconds"] == sample["simulation_seconds"]
            loaded = {line.split()[-1] for line in read(stem + ".json.maps").decode().splitlines()
                      if "libramulator.so" in line}
            assert loaded == {environment["binaries"][mode]["path"]}
            payload["stats"]["memory_system"]["controller"].pop("controller_plugin", None)
            if tag == "semantic" and mode == "baseline":
                refs[case] = payload["stats"]
            assert payload["stats"] == refs[case], stem
            if tag == "semantic":
                base = f"{case}.semantic.baseline"
                for suffix in (".json.commands.ch0", ".json.callback"):
                    assert read(stem + suffix) == read(base + suffix), (stem, suffix)
                assert read(stem + ".json.commands.ch0").startswith(b"clock,command,")
                count, fingerprint = map(int, read(stem + ".json.callback").split())
                assert count == 65536 and 0 <= fingerprint < 2**64
                command_count += mode != "baseline"
                log = read(stem + ".log").decode()
                witness_count += len(re.findall(r"rowhit_witness q=\d+ kind=\d+ matched=1", log))
        assert command_count == 11 and witness_count == 54
    return {"archive_sha256": expected, "semantic_invocations": len(semantic),
            "timings": len(timed), "command_and_callback_pairs": command_count,
            "targeted_comparisons": witness_count, "stats_and_mappings": len(semantic) + len(timed)}


def check_6661_archive(path, prior):
    committed = RESULTS / "pgx-6661"
    invocation = [sys.executable, str(committed / "analyze.py"), str(path)]
    with TemporaryDirectory() as scratch:
        root = Path(scratch)
        harness = root / "research" / "experiments" / "pgx_standards"
        harness.mkdir(parents=True)
        with ZipFile(path) as archive:
            for name in archive.namelist():
                if name.startswith("harness/"):
                    item = PurePosixPath(name).name
                    (harness / item).write_bytes(git_content(f"research/experiments/pgx_standards/{item}"))
        output = root / "verified"
        invocation += ["--output", str(output), "--source-root", str(root)]
        if prior:
            invocation += ["--prior-archive", str(prior)]
        subprocess.run(invocation, check=True, capture_output=True, text=True)
        for name in ("samples.json", "summary.json", "semantic.json", "COMPLETE"):
            assert (output / name).read_bytes() == git_content(f"research/results/pgx-6661/{name}")
        recomputed = json_file(output / "findings.json")
    previous = json_file(committed / "findings.json")
    if not prior:
        previous.pop("baseline_hash_matches_job6660", None)
    assert recomputed == previous
    return {
        name: recomputed[name] for name in (
            "archive_sha256", "timed_samples", "semantic_invocations", "full_command_trace_comparisons",
            "callback_count_and_digest_comparisons", "targeted_vector_comparisons",
            "stats_and_library_mapping_records", "dense_gates",
        )
    }


def check_input_bundle(path):
    manifest = json_file(RESEARCH / "experiments/pgx_standards/expected-inputs.json")
    assert len(manifest) == 271
    with ZipFile(path) as archive:
        assert archive.testzip() is None
        names = archive.namelist()
        assert len(names) == len(set(names))
        for name, expected in manifest.items():
            assert digest(archive.read(f"ramulator-pgx/{name}")) == expected, name
    return len(manifest)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive-6660", type=Path)
    parser.add_argument("--archive-6661", type=Path)
    parser.add_argument("--input-bundle", type=Path)
    parser.add_argument("--lean")
    args = parser.parse_args()
    old, _, _ = read_samples(6660, STANDARDS[:1])
    new, paired, _ = read_samples(6661, STANDARDS[1:])
    for traffic, q in CASES[:2]:
        dense = paired.query("traffic == @traffic and q == @q and comparator in ['baseline', 'best_single']")
        for _, cell in dense.groupby(["standard", "metric", "comparator"]):
            assert len(cell) == 5 and (cell["ratio"] > 1).all() and cell["ratio"].median() > 1.03
    model = check_slice()
    assert json.loads(json.dumps(model)) == json_file(RESEARCH / "semester" / "effect-slice-evidence.json")
    result = {
        "public_timing_samples": len(old) + len(new),
        "effect_slice_assignments": model["assignments"],
        "job_6663": check_query(),
        "lean": check_lean(args.lean),
    }
    if args.archive_6660:
        result["job_6660"] = check_6660_archive(args.archive_6660)
    if args.archive_6661:
        result["job_6661"] = check_6661_archive(args.archive_6661, args.archive_6660)
    if args.input_bundle:
        result["frozen_input_hashes"] = check_input_bundle(args.input_bundle)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
