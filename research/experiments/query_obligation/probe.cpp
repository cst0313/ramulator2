#include <cstdlib>
#include <dlfcn.h>
#include <iostream>
#include <stdexcept>
#include <string>
#include "ramulator/dram/device.h"

using namespace Ramulator;

long incumbent_arrival = 1;
int effects = 0;
int cookie = 0;

extern "C" void query_effect(const char* mode) {
  ++effects;
  std::cout << "effect " << mode << '\n';
  if (std::string(mode) == "exception") throw std::runtime_error("query exception");
  if (std::string(mode) == "arrival") incumbent_arrival = 3;
  if (std::string(mode) == "opaque") cookie = 41;
}

extern "C" void* public_query_address();
extern "C" const char* public_query_name();

int main(int argc, char** argv) {
  const bool unsafe_omit = argc == 2 && std::string(argv[1]) == "unsafe-omit";
  DRAMSpec spec;
  spec.command_count = 1;
  spec.levels["Row"] = 1;
  spec.init_states = {0};
  spec.timing_cons.resize(1);
  spec.timing_cons[0].resize(1);
  DRAMDevice device;
  device.m_spec = &spec;
  device.m_root = std::make_unique<DRAMNode>(&spec, nullptr, 0, 0);
  AddrVec_t address = {0, 0};
  std::cout << "public_identity_equal "
            << (public_query_address() == dlsym(RTLD_DEFAULT, public_query_name())) << '\n';
  std::cout << "command 0\neligible 1\n";
  int winner = 0;
  try {
    bool challenger_ready = false;
    if (!unsafe_omit) challenger_ready = device.check_timing(0, address, 0);
    if (challenger_ready && 2 < incumbent_arrival) winner = 1;
    std::cout << "winner " << winner << '\n';
  } catch (const std::exception& error) {
    std::cout << "exception " << error.what() << '\n';
  }
  std::cout << "effects " << effects << " arrival " << incumbent_arrival
            << " cookie " << cookie << '\n';
}
