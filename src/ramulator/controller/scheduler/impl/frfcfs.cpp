#include <cstdlib>
#include <fstream>
#include <cstdint>
#include <algorithm>
#include <functional>
#include "ramulator/controller/controller_base.h"
#include "ramulator/controller/scheduler/i_scheduler.h"

namespace Ramulator {

// First-Ready First-Come-First-Served scheduler.
// Prioritizes requests whose command timing is ready; breaks ties by arrival order.
class FRFCFSScheduler : public IScheduler, public Implementation {
  RAMULATOR_REGISTER_IMPLEMENTATION(IScheduler, FRFCFSScheduler, "FRFCFS")

  ControllerBase* m_ctrl;
  int mode = 0;
  const char* audit_path = nullptr;
  uint64_t audit_hash=1469598103934665603ULL, audit_calls=0;
  void observe(const Request& r, bool eligible) {
    if(!audit_path) return;
    ++audit_calls;
    for(auto v : {uint64_t(m_ctrl->m_clk),uint64_t(r.addr),uint64_t(r.arrive),uint64_t(r.command),uint64_t(eligible)}) {
      audit_hash^=v; audit_hash*=1099511628211ULL;
    }
  }
 public:
  ~FRFCFSScheduler() { if(audit_path) { std::ofstream o(audit_path);o<<audit_calls<<" "<<audit_hash<<"\n"; } }
 private:

  struct Entry { ReqBuffer::iterator it; size_t order; };
  std::vector<Entry> reps;
  std::vector<int> slots;
  std::vector<DRAMNode*> nodes;
  std::vector<std::vector<int>> paths;
  std::vector<signed char> ready;


  void init() override {
    m_ctrl = cast_parent<ControllerBase>();
    audit_path=std::getenv("RAMULATOR_R1_AUDIT");
    if (const char* value = std::getenv("RAMULATOR_R1_MODE")) mode = std::atoi(value);
    // Explicit research scope: native DDR4 bank leaves, pure eligibility filters.
    if (m_ctrl->m_device.m_spec->standard_name != "DDR4") mode = 0;

  }

  ReqBuffer::iterator get_best_request(ReqBuffer& buffer, RequestFilterRef filter) override {
    if (buffer.size() == 0) {
      return buffer.end();
    }

    if (mode) return grouped(buffer, filter);
    auto candidate = buffer.end();
    bool cand_timing_ok = false;

    for (auto it = buffer.begin(); it != buffer.end(); it++) {
      // Derive the current command (prerequisite resolution)
      it->command = m_ctrl->get_preq_command(it->final_command, it->addr_vec);

      // Apply eligibility filter
      bool eligible = !filter || filter(*it);
      observe(*it,eligible);
      if (!eligible) continue;

      // First eligible candidate — take it, check timing once
      if (candidate == buffer.end()) {
        candidate = it;
        cand_timing_ok = m_ctrl->check_timing(it->command, it->addr_vec);
        continue;
      }

      // Compare challenger against incumbent (incumbent timing is cached)
      bool it_timing_ok = m_ctrl->check_timing(it->command, it->addr_vec);
      if (cand_timing_ok != it_timing_ok) {
        if (it_timing_ok) {
          candidate = it;
          cand_timing_ok = true;
        }
      } else if (it->arrive < candidate->arrive) {
        candidate = it;
        // cand_timing_ok unchanged — both had same readiness
      }
    }

    return candidate;
  }
  void prepare() {
    if (!nodes.empty()) return;
    auto& dev = m_ctrl->m_device;
    std::function<void(DRAMNode*)> visit = [&](DRAMNode* n) {
      nodes.push_back(n);
      for (auto& child : n->m_child_nodes) visit(child.get());
    };
    visit(dev.m_root.get());
    for (auto* bank : dev.m_bank_nodes) {
      std::vector<int> path;
      for (auto* n=bank; n; n=n->m_parent_node)
        path.push_back(std::find(nodes.begin(),nodes.end(),n)-nodes.begin());
      std::reverse(path.begin(),path.end()); paths.push_back(path);
    }
    slots.resize(paths.size()*dev.m_spec->command_count);
    ready.resize(nodes.size()*dev.m_spec->command_count);
    reps.reserve(slots.size());
  }
  ReqBuffer::iterator grouped(ReqBuffer& buffer, RequestFilterRef filter) {
    prepare();
    const int nc=m_ctrl->m_device.m_spec->command_count;
    std::fill(slots.begin(),slots.end(),-1); reps.clear();
    if (mode==2) std::fill(ready.begin(),ready.end(),-1);
    size_t order=0;
    // Preserve original derivation/filter invocation order for every request.
    for (auto it=buffer.begin();it!=buffer.end();++it,++order) {
      it->command=m_ctrl->get_preq_command(it->final_command,it->addr_vec);
      bool eligible = !filter || filter(*it); observe(*it,eligible);
      if (!eligible) continue;
      const int bank=m_ctrl->m_device.get_flat_bank_id(it->addr_vec);
      const int key=bank*nc+it->command;
      int& slot=slots[key];
      if(slot<0) { slot=reps.size();reps.push_back({it,order}); }
      else if(it->arrive<reps[slot].it->arrive) reps[slot]={it,order};
    }
    auto best=buffer.end();size_t best_order=0;bool best_ready=false;
    for (const auto& rep:reps) {
      auto it=rep.it;bool ok=true;
      if(mode==1) ok=m_ctrl->check_timing(it->command,it->addr_vec);
      else {
        const int bank=m_ctrl->m_device.get_flat_bank_id(it->addr_vec);
        for(int ni:paths[bank]) {
          auto& cached=ready[ni*nc+it->command];
          if(cached<0) {
            auto d=nodes[ni]->m_cmd_ready_clk[it->command];
            cached=(d==-1 || m_ctrl->m_clk>=d);
          }
          if(!cached) {ok=false;break;}
        }
      }
      if(best==buffer.end() || (ok&&!best_ready) || (ok==best_ready &&
          (it->arrive<best->arrive || (it->arrive==best->arrive && rep.order<best_order)))) {
        best=it;best_order=rep.order;best_ready=ok;
      }
    }
    return best;
  }

};

}  // namespace Ramulator
