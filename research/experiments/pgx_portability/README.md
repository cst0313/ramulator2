> Historical preparation note, 7 December 2026. Its access-blocked/no-result status is superseded by [the verified job6660 result](../../notes/pgx-ddr4-result.md). The original outer process timer has the documented polling limitation. Retained below for provenance.

# Ramulator Arm benchmark handoff

Prepared 7 December 2026, Europe/Zurich. **No PGX job has been submitted and no Arm result exists in this bundle.**

The execution workspace cannot resolve safari-sparky4.ethz.ch and has no SSH identity. Jeffrey confirmed ETH VPN is required. The laptop VPN is not available to this separate workspace. No further unchanged connection attempts were made; no SSH security checks were disabled.

## Question and decision rule

Does the retained DDR4 RowHit combination improve native wall-clock runtime on a PGX Arm CPU, including maintenance costs? Prediction: eliminating repeated lookup and irrelevant timing queries may still help, but the magnitude and ranking can differ from x86-64. Positive evidence requires exact semantic gates and consistent paired gains on read q128 and mixed q512. Report all five ratios, median and spread; a median over 1.03 with all five wins supports a scoped signal, not statistical significance. A reversal or mixed result remains a regression or ambiguity rather than a promoted win. q32 and H264 results are reported separately.

## Run from a VPN-connected terminal

1. Upload and extract this archive into a new directory on the cluster. Keep the directory writable and accessible from compute nodes. Do not place it over your existing checkout.
2. Check available Arm nodes/partitions with `sinfo -N -o '%N %P %t %f'` and confirm the correct partition/account with the cluster documentation. This bundle does not guess those names or assume the login host is a PGX compute node.
3. Load the site's GCC/CMake/Python environment. Requirements: C++20 compiler (original evidence used GCC 14.2), CMake, Unix Make, Python >=3.10 with development headers and PyYAML, and `flock`. Set `PYTHON` to the absolute path of that Python interpreter if needed. No packages are downloaded by the bundle.
4. From the extracted `ramulator-pgx` directory, submit `sbatch --partition=YOUR_ARM_PARTITION job.sbatch`, adding the site's required `--account` or `--constraint` options if applicable. The job requests one exclusive node for up to one hour, four build CPUs, 8 GiB RAM, and runs timings serially pinned to one allocated CPU. Select the PGX node/constraint explicitly when a partition contains multiple Arm models.
5. Check `ramulator-arm-JOBID.log` and `results-JOBID/COMPLETE`. If the build or a semantic check fails, the job stops before benchmarks; retain logs and fix the specific cause. Do not rerun a completed measurement set unchanged or overwrite old outputs. A clean extraction is required for a justified new run.
6. Return the entire `results-JOBID` directory, job log and build logs/commands, plus manifest.json. Those contain raw samples and hardware details needed to interpret the supervisor's question.

## Experiment

Five arms: original RowHit scan, retained hand-specialized region, bank-pointer forwarding alone, streaming dominance alone, and their retained combination. All use the same native framework, compiler flags and full-drain frontend harness. The original scan is within the pinned research harness; it is not an untouched release executable. Forwarding/dominance/combined include the earlier specialization. Both original-relative and incremental comparisons are reported.

Four fixed 32,768-operation workloads: read q128, mixed q512, mixed q32 and MemBen H264 prefix q128. DDR4_8Gb_x8 / DDR4_2400R, one channel/rank, RowHit/Open/AllBank. No extensions or policy semantics are changed for this hardware check. This is not the first R1 representatives/shared-traversal experiment, which was already completed on x86-64; it evaluates the later retained RowHit lead.

Before timing: four fresh original audits, four instrumented combined audits including the existing 54 targeted scheduler comparisons, four combined timing-build audits and one timing-build audit for each of the three controls. Compare commands/addresses/timestamps, callback digests and normalized statistics. Any mismatch stops the run. Other-control full audit coverage is mixed q32; all timed runs must match the original statistics for their workload. These finite tests do not prove arbitrary-extension equivalence.

Then 100 fresh timed child processes: five arms, five cyclic order-balanced rounds, four workloads. No added warm-up, retries, parallel timings or discarded samples. Simulation.run wall time includes scheduler, maintenance and drain; excludes initialization/finalization/import. Separately measured child-process wall time includes startup, setup, finalization and result/map output, so it is harness process time, not a clean CLI-only metric. Preserve both; do not conflate them. Input/output artifacts use the same filesystem location for all arms.

H264 is saturated address replay with instruction gaps removed, not a CPU-feedback or complete-application benchmark. Five short samples remain limited evidence even with exclusive allocation. Hardware model and Slurm allocation must be inspected after execution before labeling a result PGX-specific.

## Sources and reproducibility

Research parent: 2caad404a836f813c35942e92dbd1961ab983292. Native source snapshot: a287ed8c58654c5eb29459be2eb0c2de58af4a74, based on c6c7a5de0cef35935d6fad7369e6271406798865. Sources, vendored dependencies, selected experiment builders and fixed traces are included with licenses and SHA256 manifest; no prebuilt x86 libraries are included. Generated native and Python files are frozen. The only CMake adaptation disconnects automatic code generation/formatting so the target compiler uses the same generated source. The original CMake file is included and checksummed before adaptation.

Original experiment sources are copied without modifying the tested mechanisms. Builds use their existing compiler-command/link-command procedure, regenerated by CMake on the target architecture. The small launcher adds fresh Arm references, order balance, process timing, hardware recording, strict loaded-library checks and overwrite protection. Local validation is described in STATUS.md; it must not be reported as Arm benchmarking.
