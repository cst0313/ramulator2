"""One native simulation, with the standard's actual controller."""
from common import STANDARDS
import sys,pathlib,json,time,gc,os
native=pathlib.Path(sys.argv[1]).resolve();sys.path.insert(0,str(native/'python'))
import ramulator as r
standard,trace,q,dest,audit=sys.argv[2:];q=int(q);dest=pathlib.Path(dest)
org,timing,controller=STANDARDS[standard]
plugins=[r.controller_plugin.CmdTraceRecorder(path=str(dest)+'.commands')] if audit=='1' else []
dram=getattr(r.dram,standard)(org_preset=org,timing_preset=timing)
ctrl=getattr(r.controller,controller)(dram=dram,scheduler=r.scheduler.FRFCFSRowHit(),
    refresh_manager=r.refresh_manager.AllBank(),row_policy=r.row_policy.Open(),
    addr_mapper=r.addr_mapper.RoBaRaCoCh(),read_buffer_size=q,write_buffer_size=q,
    controller_plugins=plugins)
fe=r.frontend.LoadStoreTrace(clock_ratio=1,path=trace)
mem=r.memory_system.GenericDRAM(clock_ratio=1,controllers=[ctrl],channel_mapper=r.channel_mapper.CacheLineInterleave())
s=r.Simulation(fe,mem)
pathlib.Path(str(dest)+'.maps').write_text(pathlib.Path('/proc/self/maps').read_text())
t=time.perf_counter();s.run();elapsed=time.perf_counter()-t
s.finalize();stats=s.stats
dest.write_text(json.dumps(dict(seconds=elapsed,stats=stats,standard=standard,
    org=org,timing=timing,controller=controller),indent=2)+'\n')
del s;gc.collect()
