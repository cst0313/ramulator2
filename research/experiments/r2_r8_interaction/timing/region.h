#pragma once
#include "ramulator/dram/device.h"
namespace Ramulator {
// Invocation-local facts; unknown calls invalidate before dispatch, including throws.
struct RowHitRegion {
 bool valid=false,preq[2]{},hit[2]{}; DRAMNode* forwarded=nullptr;
 void capture(DRAMDevice&d){
  auto*s=d.m_spec;
  for(int k=0;k<2;k++){
   int c=k?DDR4::Command::WR:DDR4::Command::RD;
   preq[k]=size_t(c)<s->funcs.preqs.size()&&size_t(c)<s->bank_targets.size()&&s->bank_targets[c]==BankTarget::Single&&s->funcs.preqs[c]==(k?Cmd::WR<DDR4>::preq:Cmd::RD<DDR4>::preq);
   hit[k]=size_t(c)<s->funcs.rowhits.size()&&s->funcs.rowhits[c]==(k?Cmd::WR<DDR4>::rowhit:Cmd::RD<DDR4>::rowhit);
  }valid=true;
 }
 int resolve(DRAMDevice&d,int c,const AddrVec_t&a,Clk_t clk){
  forwarded=nullptr;
  if(!valid)capture(d);int k=c==DDR4::Command::RD?0:c==DDR4::Command::WR?1:-1;
  if(k>=0&&preq[k]){auto*b=d.m_bank_nodes[d.get_flat_bank_id(a)];forwarded=b;return k?Cmd::WR<DDR4>::preq(b,c,a,clk):Cmd::RD<DDR4>::preq(b,c,a,clk);}
  valid=false;return d.get_preq_command(c,a,clk);
 }
 bool rowhit(DRAMDevice&d,int c,const AddrVec_t&a,Clk_t clk){
  auto* token=forwarded;forwarded=nullptr;
  if(!valid)capture(d);int k=c==DDR4::Command::RD?0:c==DDR4::Command::WR?1:-1;
  if(k>=0&&hit[k]){auto*b=token?token:d.m_bank_nodes[d.get_flat_bank_id(a)];return k?Cmd::WR<DDR4>::rowhit(b,c,a,clk):Cmd::RD<DDR4>::rowhit(b,c,a,clk);}
  valid=false;return d.check_rowbuffer_hit(c,a,clk);
 }
};
static DRAMDevice* witness_device;
static int alternate_preq(DRAMNode*,int,const AddrVec_t&,Clk_t){return DDR4::Command::ACT;}
static bool mutating_hit(DRAMNode*,int,const AddrVec_t&,Clk_t){witness_device->m_spec->funcs.preqs[DDR4::Command::RD]=alternate_preq;return false;}
static int mutating_preq(DRAMNode*,int c,const AddrVec_t&,Clk_t){witness_device->m_spec->funcs.preqs[DDR4::Command::RD]=alternate_preq;return c;}
static bool routing_hit(DRAMNode*,int,const AddrVec_t&,Clk_t){witness_device->m_spec->bank_targets[DDR4::Command::RD]=BankTarget::All;return false;}
static int throwing_preq(DRAMNode*,int,const AddrVec_t&,Clk_t){throw std::runtime_error("preq throw");}
static bool throwing_hit(DRAMNode*,int,const AddrVec_t&,Clk_t){throw std::runtime_error("hit throw");}
}

namespace Ramulator {
static int address_preq(DRAMNode*,int c,const AddrVec_t&a,Clk_t){const_cast<AddrVec_t&>(a)[DDR4::Level::Bank]=1;return c;}
static int route_preq(DRAMNode*,int c,const AddrVec_t&,Clk_t){witness_device->m_spec->bank_targets[c]=BankTarget::All;return c;}
static int address_throw_preq(DRAMNode*,int,const AddrVec_t&a,Clk_t){const_cast<AddrVec_t&>(a)[DDR4::Level::Bank]=1;throw std::runtime_error("address mutation then throw");}
}
