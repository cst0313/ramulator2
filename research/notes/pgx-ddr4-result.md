# Verified Arm DDR4 result

Reviewed 8 December 2026, Europe/Zurich. User-run job6660 on a DGX Spark Arm host,
GCC13.3/C++20 Release/Python3.12.3. The process was pinned to logical CPU1 within
an exclusive allocation. The CPU inventory contains Cortex-X925 and Cortex-A725;
the first archive does not map CPU1 to a specific core type. No architectural
cause, huge-cache explanation or Arm-versus-x86 superiority is inferred.

Configuration: DDR4_8Gb_x8 / DDR4_2400R, one rank/channel, FRFCFSRowHit, Open row
policy, AllBank refresh and full drain. Four 32,768-request inputs: read q128,
mixed q512, mixed q32, and the H264 memory-trace prefix q128. The latter omits
non-memory instruction gaps for saturated memory replay; it is not application
IPC or a complete application execution. Trace source/conversion is in
`experiments/r1_native/provenance.json`.

Five arms, five cyclic position-balanced rounds per workload: 100 serial native
samples, no discarded outliers, retries or retuning. Separate semantic runs
precede timing. Times below are medians; ratios are medians of same-round ratios.

| Workload | Original seconds | Combined seconds | Original / combined | Faster single / combined |
| --- | ---: | ---: | ---: | ---: |
| read q128 | 0.796613 | 0.604127 | 1.321266 | 1.078134 |
| mixed q512 | 2.095763 | 1.619629 | 1.293612 | 1.080647 |
| mixed q32 | 0.241362 | 0.200332 | 1.206289 | 1.062251 |
| H264 q128 | 0.518631 | 0.410457 | 1.265434 | 1.060399 |

The combination wins all five pairs against every comparator in all four cases
on elapsed wall-clock around native Simulation.run. It includes frontend,
controller, refresh, maintenance and drain, excluding Python startup, object
initialization, finalization and result serialization. The predeclared dense
gate (five wins and median above1.03) passes. This supports this configuration;
five rounds are not a broad significance or workload-distribution claim.

## Semantic evidence

All 15 semantic invocations completed. Eleven non-reference audits match fresh
reference command/address/clock traces and callback count+digest files.
Correction (job6661 review): these callback files are not full event streams;
matching64-bit digests are a compact check, not collision-free equality proof. Both combined audit
and timing builds were checked on all four cases; each individual shortcut and
hand-region arm additionally has a q32 audit. All54 targeted scheduler comparisons
passed. All115 invocations' normalized stats and loaded-library paths match their
expected references. A read-only archive analysis independently checked the raw
files, pairing order and summary ratios. This is stronger than aggregate-stat
matching alone and remains limited to the exercised behaviours.

## Important correction to process timing

The original outer timer wrapped `subprocess.run(timeout=300)` with output sent
to files. Python's POSIX timeout wait polls with short sleeps. The raw process
times visibly cluster at roughly50ms intervals, consistent with the wait
implementation's capped polling delay. See the primary
[Python wait documentation](https://docs.python.org/3.12/library/subprocess.html#subprocess.Popen.wait).
Exact target subprocess source was not archived; the diagnosis is a source-
supported inference from the harness and timing pattern.

Preserve these numbers, but do not report precise startup-to-exit percentages:
baseline/combined paired medians are1.3010/1.2624/1.1895/1.3241 in table order.
Mixed q32 is0.9990 against the faster single (0/5 wins), although simulation time
is consistently better. The small process-level difference is unresolved, not a
meaningful regression. No assumed polling delay has been subtracted from samples.
The new standards runner uses blocking waitpid with an independent watchdog.
Its process timing is a changed measurement method, not a retroactive correction.

## Reproduce the numerical summary

```bash
python3 research/results/pgx-6660/recompute.py
```

The public directory contains unmodified timing/semantic record JSON and the
original summary. Full command traces, process maps and account-specific logs
are retained in the owner's private archive. Original result ZIP SHA256:
`58e2bf2da45fab0a6cf6459d5e8fda2b7bdcaa09c66cc1c8538bc0b939943a54`.
Verified checkpoint SHA256:
`9c4998cdaba7fec2946bb14b0d481d03ed7afcd5554df0510f87e765ae1df64e`.

Job6598 failed CMake header discovery and produced no performance result. The
successful run used extracted Python development headers and the explicit
`Python_INCLUDE_DIR` override. The exact two-line build-script change is retained
as `results/pgx-6660/header-fix.patch`; simulator source was unchanged by that fix.

Decision: retain the existing combination and add scoped Arm portability
evidence. Next: the authorized DDR5/HBM experiment. Broader automatic-policy
generalization and plugin effect certification remain unsolved.
