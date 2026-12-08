#include <cstdlib>
#include <dlfcn.h>
#include <stdexcept>
#include "ramulator/dram/node.h"

extern "C" void query_effect(const char*);
extern "C" const char* public_query_name();

namespace Ramulator {
bool DRAMNode::check_timing(int command, const AddrVec_t& address, Clk_t clock) {
  const char* mode = std::getenv("QUERY_EFFECT");
  query_effect(mode ? mode : "counter");
  using Query = bool (*)(DRAMNode*, int, const AddrVec_t&, Clk_t);
  auto original = reinterpret_cast<Query>(dlsym(RTLD_NEXT, public_query_name()));
  if (!original) throw std::runtime_error("unresolved original timing query");
  return original(this, command, address, clock);
}
}
