import pathlib,json,subprocess,shlex,hashlib
p=pathlib.Path(__file__).resolve().parent;root=p.parents[2];native=root.parent/'native-r1';build=root.parent/'native-r1-build'
(p/'DDR4.cpp').write_text((native/'src/ramulator/dram/impl/DDR4.cpp').read_text())
s=(native/'src/ramulator/controller/scheduler/impl/frfcfs_rowhit.cpp').read_text();s='#include <cstdlib>\n#include <cstdio>\n'+s
s=s.replace('  void init() override {',(p/'witness.inc').read_text()+'\n  void init() override {')
s=s.replace('    m_bank_rowhit_arrivals.assign(num_banks, -1);','    m_bank_rowhit_arrivals.assign(num_banks, -1);\n    region_enabled=std::getenv("RAMULATOR_REGION")!=nullptr;\n    if(std::getenv("RAMULATOR_REGION_CHECK"))witness();')
s=s.replace('    // Pass 1:', '    RowHitRegion region;\n    // Pass 1:')
s=s.replace('m_ctrl->get_preq_command(it->final_command, it->addr_vec)','(region_enabled?region.resolve(m_ctrl->m_device,it->final_command,it->addr_vec,m_ctrl->m_clk):m_ctrl->get_preq_command(it->final_command,it->addr_vec))')
s=s.replace('      \n      if (m_ctrl->m_device.check_rowbuffer_hit(it->final_command, it->addr_vec, m_ctrl->m_clk)) {','      if(publication){publication->push_back(it->source_id);publication->push_back(it->command);publication->push_back(std::prev(buffer.end())->command);}\n      if (region_enabled?region.rowhit(m_ctrl->m_device,it->final_command,it->addr_vec,m_ctrl->m_clk):m_ctrl->m_device.check_rowbuffer_hit(it->final_command,it->addr_vec,m_ctrl->m_clk)) {')
assert 'region.rowhit' in s
s=s.replace('      if(publication){publication->push_back(it->source_id);publication->push_back(it->command);publication->push_back(std::prev(buffer.end())->command);}', '')
s=s.replace('      bool it_timing_ok =', '      if(prune_enabled && cand_timing_ok && it->arrive >= candidate->arrive) { if(publication) ++skip_count; continue; }\n      bool it_timing_ok =')
(p/'frfcfs_rowhit.cpp').write_text(s);(p/'combined.cpp').write_text('#include "DDR4.cpp"\n#include "region.h"\n#include "frfcfs_rowhit.cpp"\n')
db=json.loads((build/'compile_commands.json').read_text());c=next(c for c in db if c['file'].endswith('/frfcfs_rowhit.cpp'));args=shlex.split(c['command']);args.insert(1,'-I'+str(p));args[args.index('-o')+1]=str(p/'combined.o');args[-1]=str(p/'combined.cpp')
r=subprocess.run(args,cwd=build,capture_output=True,text=True);(p/'build.log').write_text(r.stdout+r.stderr);assert r.returncode==0,r.stderr
link=shlex.split((build/'CMakeFiles/ramulator.dir/link.txt').read_text());link=[x for x in link if not x.startswith('-Wl,--dependency-file=') and not x.endswith('/DDR4.cpp.o')];link=[str(p/'combined.o') if x==c['output'] else x for x in link];link[link.index('-o')+1]=str(p/'libramulator.so')
r=subprocess.run(link,cwd=build,capture_output=True,text=True);(p/'link.log').write_text(r.stdout+r.stderr);assert r.returncode==0,r.stderr
(p/'build.json').write_text(json.dumps(dict(commands=[args,link],cwd=str(build),sha256=hashlib.sha256((p/'libramulator.so').read_bytes()).hexdigest()),indent=2))
