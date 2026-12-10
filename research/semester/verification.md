# Verification of the semester report

10 December 2026, Europe/Zurich. This check covered the evidence used in the
report: the original timing archives, the frozen input bundle, the compiler
witnesses, the abstract proofs and model, and the figures. It ran on Windows
and did not execute another simulator benchmark.

| Evidence | What passed | Scope |
| --- | --- | --- |
| Job 6660, DDR4 | Matched the original ZIP hash and all 100 timing samples. Rechecked 11 non-reference issued-command and callback-digest pairs, 54 targeted comparisons, and stats and library maps for 115 invocations. | The original whole-process timer remains coarse. Use this job's simulation interval for precise paired claims. |
| Job 6661, DDR5/HBM3/HBM4 | Matched the original ZIP hash, 300 timing samples, all paired ratios and both metrics' dense gates. Rechecked 60 issued-command traces, 60 callback count/digest records, 162 targeted observations, and stats and library maps for 372 invocations. The launcher source matches the archive and the baseline library's recorded hash matches Job 6660. | One Arm allocation. Callback digests are compact checks. The collector kept hashes and library maps rather than library bytes. |
| Frozen inputs | All 271 SHA-256 hashes match the files in the downloaded benchmark bundle. | The bundle and the raw job archives stay outside Git. |
| Job 6663 and failed Job 6662 | Verified five canonical C++ source hashes, all 12 saved witness outputs, the recorded compiler inference and ELF binding, the failed compiler-script attempt and the refusal decision. | Rechecked the retained export. The private compiler ZIP was unavailable locally, and no native witness or compiler job was repeated. |
| Lean proofs | Ran the official Lean 4.19.0 Windows kernel at commit `6caaee842e94`. All 16 theorems and their axiom reports matched the earlier run. Also checked the proof source hash and all eight C++ source references. | The theorems concern the abstract rules. C++ refinement is still open. |
| Ordered model | Reexecuted all 37,448 assignments across 62 placements. The regenerated witness and count data match the committed model output. | The model enumerates finite cases and represents failure to return as an outcome. |
| Figures | Rebuilt the earlier analysis figures and the revised poster and Plotly chart. The rebuilt files match byte for byte. Inspected the poster preview and checked the exported PDF's page size, text and links. | The poster charts 60 same-round comparisons from one allocation. The horizontal ranges are the observed minimum and maximum. |

The Job 6661 checker previously interpreted Linux paths using the host
platform's path rules. On Windows this caused a false library-map mismatch.
The checker now uses POSIX path rules for paths recorded inside the ZIP.
The raw archives and their findings are unchanged.

## Commands

Run the public checks from the repository root with the
[Python dependencies](requirements.txt):

```sh
python research/semester/verify_evidence.py
```

To recheck the original archives and run the Lean kernel, add the local paths:

```sh
python research/semester/verify_evidence.py \
  --archive-6660 /path/to/ramulator-results-6660.zip \
  --archive-6661 /path/to/ramulator-standards-results-6661.zip \
  --input-bundle /path/to/Ramulator-PGX-Benchmark.zip \
  --lean /path/to/lean-4.19.0/bin/lean
```

The [official Lean release](https://github.com/leanprover/lean4/releases/tag/v4.19.0)
lists the Windows archive. The downloaded bytes hashed to
`cf2eab6eb2a688d07bacdfa7fb60751d93f959aca04865ee5656523f6e885c8b`.

See the [claim table](claims.md) for the evidence behind specific statements
and the [article](article.md#reproduction-and-remaining-questions) for figure
generation. Older exploratory branches with only ledger entries or summary
notes still have the evidence limits stated in those records.
