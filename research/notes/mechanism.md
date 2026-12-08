# Why the current combination saves work

The tested scheduler is FRFCFSRowHit. It first resolves each request's command
and records row hits, then selects a request using eligibility, row-hit protection,
timing readiness and arrival order. Controller active/priority/read-write ordering
and plugin callbacks stay outside this transformation and retain their sequence.

## 1. Recognize the supported handler once per invocation

Ordinary reads and writes repeatedly dispatch to the same prerequisite and
row-hit functions. The retained hand region checks their exact function identities
and the prerequisite's single-bank target rule. Inside that scheduler invocation,
known calls can use direct standard-specific functions instead of repeatedly
going through generic dispatch/target traversal. Recognition/setup/fallback cost
is included in every measured run.

An unrecognized call invalidates the local recognition before it executes.
This matters because an extension can mutate handler tables or routing, or throw.
The fallback executes the original operation. The implementation's recognized
native handlers have been inspected; there is no universal plugin purity proof.
The cached facts do not survive into later scheduler invocations or across
controller lifecycle callbacks.

## 2. Forward the bank pointer to the next query

Resolving a normal read/write prerequisite locates its bank. The immediately
following row-hit check would otherwise perform the same address-to-bank lookup.
When the first call is a recognized native handler, the helper passes that pointer
to the second operation and consumes it once. It still reads current bank state.

This is not a per-bank readiness buffer. It does not cache a readiness Boolean,
ignore rank/sibling constraints or reuse a timing decision across cycles. Actual
timing checks still traverse the native timing state wherever they are needed.
Unknown calls clear the forwarding opportunity; mutation and exception witnesses
exercise those boundaries.

## 3. Stop querying contenders that cannot replace the winner

In the second pass, the original filter and row-hit preemption test still run.
Suppose the current winner is ready and another eligible request arrived no
earlier. If the other request is blocked, it loses to readiness. If it is ready,
it loses the stable arrival tie/order. Its timing result cannot change the winner.
The implementation therefore skips this pure timing read.

The guard is `cand_timing_ok && it->arrive >= candidate->arrive` after the existing
eligibility checks. First-pass `req.command` publication, filter calls and their
order remain. The `>=` preserves the original first-in-buffer tie winner.
If no ready winner exists, or the request is older, native timing is still checked.

For this fixed native framework, ControllerBase::check_timing delegates to
DRAMDevice and DRAMNode's read-only timing traversal. Deleting a call would not
be justified for an arbitrary effectful replacement. Prior effect witnesses
show why a value-only comparator theorem is insufficient as a general compiler
transformation.

## What the Arm result does and does not measure

The five arms are original scan, retained hand region, forwarding on that region,
dominance on that region, and both together. Comparing the combination to the
better single tests whether the two shortcuts add useful savings together.
The full gain over original scan includes the older region specialization too.

The R1 representative mechanism is a separate earlier direction. Grouping by a
bank/command and choosing a stable oldest eligible representative needs equal
readiness/prerequisite classes plus preserved side effects; grouping alone is
not a general exactness argument. Job6660's headline result is the RowHit
forwarding/dominance combination, not a new representative-index result.

## Porting to DDR5 and HBM

The old helper explicitly named DDR4 template types. Changing only a Python DRAM
name could leave the helper taking fallback paths and would not test the desired
mechanism. The new builders instantiate the same handler identities with DDR5,
HBM3 or HBM4 and retain each standard's enum/row layout. Diagnostic builds require
nonzero direct-call, forwarded-pointer and timing-skip counts.

HBM3/4 use HBM34Controller, preserving its row/column issue slots, pseudo-channel
filters and edge/pairing constraints. Those filters still execute before the
dominance guard. Each standard compares against its own original controller and
scheduler; no DDR4 command trace is used as an HBM correctness oracle.
