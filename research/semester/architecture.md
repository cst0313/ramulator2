# The simulation path and its observation points

This account follows the Python-driven trace runs in jobs 6660 and 6661 at
source parent `dcfee51` and identifies the branches used by other frontends.
The central path is GenericDRAM with GenericDDR or HBM34. Other controllers
implement their own tick logic, so these issue-order details are controller
specific.

## Request lifecycle

```mermaid
flowchart LR
    I["Python configuration<br/>Factory init and setup"] --> F["Frontend tick<br/>Generate or retry request"]
    F --> M["Validate size and map channel"]
    M --> A["Map intra-channel address<br/>Assign terminal command"]
    A --> Q["Read or write queue"]
    A --> S["Forward read or<br/>coalesce write"]
    Q --> C["Controller tick<br/>Choose prerequisite or final command"]
    C --> D["Issue<br/>Update timing, then DRAM state"]
    D -.->|changed state for next decision| C
    D --> R["Retire or promote to active"]
    R --> P["Pending read or immediate write callback"]
    S --> P
    P --> F
    F -->|finished| T["Finalize tree<br/>Collect statistics on demand"]
```

1. **Configuration and setup.** Python components supply dictionaries, and
   Python DRAM descriptions supply generated standard-specific C++ definitions.
   The C++ binding creates and connects the factory trees. A controller builds
   its device from a DRAM spec, then initializes the scheduler, mapping, row
   policy, refresh and plugin components as configured. The device constructs
   a node hierarchy and enumerates stable bank pointers for the initial tree.
   Each node allocates deadlines and command histories. See
   [Python entry](../../python/ramulator/__init__.py),
   [code generation](../../python/ramulator/codegen.py),
   [binding](../../src/ramulator/python/bindings.cpp),
   [factory](../../src/ramulator/base/factory.cpp),
   [controller initialization](../../src/ramulator/controller/controller_base.cpp)
   and [device construction](../../src/ramulator/dram/device.cpp).
2. **Clocks and request generation.** `Simulation::run` advances the frontend
   when due, checks frontend termination, then advances the memory system
   when due. GenericDRAM visits controllers in vector order. LoadStoreTrace
   attempts the next load/store address, advances only on acceptance and, in
   the research drain mode, waits for outstanding callbacks. ReadWriteTrace
   supplies decoded address vectors. LatencyThroughputTrace generates
   streaming and probe addresses with pacing and retry state. SimpleO3 advances
   its LLC and cores; completion through the LLC can unblock subsequent
   requests. External delegates to the host's request entry point and has
   its own driving convention. See the [binding](../../src/ramulator/python/bindings.cpp),
   [trace frontends](../../src/ramulator/frontend/impl/memory_trace),
   [SimpleO3](../../src/ramulator/frontend/impl/processor/simpleO3),
   [External](../../src/ramulator/frontend/impl/external.cpp) and
   [gem5 wrapper](../../python/ramulator/gem5.py).
3. **Address mapping and admission.** GenericDRAM checks transaction size,
   applies a channel mapper and routes the request. The controller mapper
   fills the DRAM address vector from the intra-channel address, unless using
   passthrough, and the controller assigns the standard's final command for
   the request type. RoBaRaCoCh is the benchmark choice. Reads matching a
   buffered write enter pending completion with a one-cycle depart time.
   Duplicate buffered writes coalesce and can synchronously call back.
   Otherwise the bounded read/write queue accepts or rejects the request,
   with rejection resetting its arrival stamp. Active requests protect open
   state, and a separate priority queue holds refresh and other injected
   commands. Full original addresses matter to forwarding and coalescing.
   See [GenericDRAM](../../src/ramulator/memory_system/impl/generic_dram_system.cpp),
   [channel mapping](../../src/ramulator/memory_system/channel_mapper/impl),
   [RoBaRaCoCh](../../src/ramulator/controller/addr_mapper/impl/ro_ba_ra_co_ch.cpp),
   [admission](../../src/ramulator/controller/controller_base.cpp) and
   [Request/ReqBuffer](../../src/ramulator/base/request.h).
4. **Tick, completions and refresh.** The controller advances its clock and
   samples queue occupancy before draining due reads from the front of the
   pending deque. It calls the configured refresh manager before row policy
   and plugin pre-schedule hooks. AllBank schedules scope-specific REF commands
   at the configured interval, optionally scattered. It injects via
   `priority_send`, with failure observable. Other managers choose their
   own per-bank cadence and scope. Callback and refresh order can change later
   admission, maintenance traffic and command timestamps. See
   [tick bookkeeping](../../src/ramulator/controller/controller_base.cpp) and
   [refresh managers](../../src/ramulator/controller/refresh/impl).

## Scheduling decision

```mermaid
flowchart TD
    A["Slot search"] --> B["Try active if this slot permits it"]
    B -->|no ready winner| C["Try priority head<br/>prerequisite, timing, active protection, slot"]
    C -->|no winner and priority queue empty| D["Update write mode<br/>scan selected read or write queue"]
    B -->|ready| E["Apply row policy and issue"]
    C -->|ready| E
    D -->|ready| E
    C -->|blocked priority| N["No issue in slot"]
    D -->|no ready winner| N
    D -.-> S["RowHit pass 1<br/>publish prerequisites and earliest hits"]
    S --> T["Pass 2<br/>eligibility, protection, readiness and stable age"]
    T --> U["Controller rechecks winner timing"]
```

GenericDDR considers active, priority, then ordinary read/write traffic.
A nonempty priority queue can stall ordinary traffic even if its head cannot
issue. The ordinary queue filter protects active requests from closing
commands, while write-mode watermarks pick the read or write queue. HBM34
tries a column slot on the rising edge and then a row slot. Its shared HBM
slot implementation considers the active queue only on the column bus.
The row slot uses edge and pseudo-channel/bank pairing checks. On a falling
edge, only permitted precharges issue. A column issue and its hooks can change
state before the row search. LPDDR and PRAC have separate control logic.
See [GenericDDR](../../src/ramulator/controller/impl/generic_ddr_controller.cpp),
[HBM34](../../src/ramulator/controller/impl/hbm34_controller.cpp),
[HBM slot search](../../src/ramulator/controller/impl/hbm_controller_base.cpp)
and [controller helpers](../../src/ramulator/controller/controller_base.cpp).

- **Prerequisites and eligibility.** Device dispatch uses the spec's command
  handlers and target banks. A request for RD or WR can require PRE or ACT
  first. FRFCFS publishes `req.command` and applies the filter before comparing
  each request. RowHit first publishes prerequisites for the entire buffer and
  finds the oldest row hit per bank, even among requests later filtered out.
  Its second pass filters requests and suppresses single-bank nonterminal
  closes that would preempt an equal-or-earlier hit. Both policies prioritize
  readiness, use earlier arrival within the same readiness, and keep the
  incumbent on equal arrival. The controller rechecks the returned candidate.
  See [FRFCFS](../../src/ramulator/controller/scheduler/impl/frfcfs.cpp),
  [RowHit](../../src/ramulator/controller/scheduler/impl/frfcfs_rowhit.cpp)
  and [device dispatch](../../src/ramulator/dram/device.cpp).
- **Timing and issue.** Readiness compares the controller clock with each
  relevant node's command deadline. A concrete child selects one path and
  a wildcard evaluates an ordered short-circuit conjunction of child
  readiness. This path includes ancestor constraints. Issue first updates
  per-command windows, shared histories and descendant/sibling deadlines,
  then dispatches the command action to its target banks. Row-policy upgrades
  and per-request row-hit/miss/conflict statistics run before issue. HBM
  reverts an upgrade if it violates slot eligibility. See
  [node timing](../../src/ramulator/dram/node.cpp),
  [device issue](../../src/ramulator/dram/device.cpp),
  [row policy](../../src/ramulator/controller/rowpolicy/impl/closed_cap.cpp)
  and [request stats](../../src/ramulator/controller/controller_base.cpp).

## Plugin observation and lifecycle

```mermaid
sequenceDiagram
    participant T as Controller tick
    participant C as Completion callback
    participant R as Refresh / row policy
    participant P as Plugins in configured order
    participant D as DRAM device
    T->>C: Drain due reads
    T->>R: Refresh tick, then row-policy pre_schedule
    T->>P: pre_schedule
    opt Each issued slot
        T->>R: Try command upgrade
        T->>D: Update timing and apply command action
        T->>R: on_issue
        T->>P: on_issue
        T->>C: Retire, if terminal write callback
        Note over T,D: Read retirement enqueues future completion
    end
    T->>R: post_schedule
    T->>P: post_schedule
```

An opening prerequisite can promote its request into the active buffer. A
terminal read appends a future completion at the configured read latency, a
terminal write calls back at retirement, and a terminal maintenance request
retires without a frontend completion. A pending read's due callback executes
before its removal in the tick prologue. A coalesced write callback can also
run during frontend admission, outside this diagram. `on_issue` observes the
updated device before request retirement or promotion. Plugins can record
commands and statistics or enqueue new work. HBM can make these effects visible
within the same tick's next slot. On finalize, the frontend and memory system
call their implementation and child components. Stats collection recursively
refreshes derived values and walks the component tree, and plugins can flush
output at finalize or destruction. See [plugin interface](../../src/ramulator/controller/plugin/i_controller_plugin.h),
[trace recorder](../../src/ramulator/controller/plugin/impl/cmd_trace_recorder.cpp),
[RFM manager](../../src/ramulator/controller/plugin/impl/rfm_manager.cpp),
[memory system lifecycle](../../src/ramulator/memory_system/i_memory_system.h),
[frontend lifecycle](../../src/ramulator/frontend/i_frontend.h) and
[recursive stats](../../src/ramulator/base/base.h).

## Why work repeats

| Source of work | Why it repeats | State or observation that constrains reuse |
| --- | --- | --- |
| Mapping rejected trace requests | A frontend retries through the admission API | Address, mapper state, callback and queue capacity |
| Prerequisites for queued requests | Requests persist across cycles and each slot can see new open state | Handler identity, live bank state and publication before filters |
| Row-hit and bank lookup | Prerequisite and row-hit dispatch each resolve the bank and later stats may query it again | Preserve later live reads and handler/target scope |
| Scheduler reduction | The current queue changes on admission, promotion and retirement, and RowHit protects a bank across the whole buffer | Filters, command publication, readiness and stable ties |
| Hierarchical timing reads | Contenders share timing ancestors and issue a final winner recheck | Deadlines, wildcard targets, intervening mutations and calls |
| Timing updates | Every issue interprets timing rules and updates history and affected nodes | Window lengths, siblings, command duration and visibility to hooks |
| Refresh, callbacks, plugin hooks and statistics | Each can be due or observed on a busy cycle even without an ordinary issue | Ordering, effects and control flow remain visible |

The repeated-operation count is distinct from runtime share. A full schedule
usually remains required under dense traffic, and the measured mechanism
shrinks work within each invocation.
