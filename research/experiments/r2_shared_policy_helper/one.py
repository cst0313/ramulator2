import sys,pathlib,json,time,gc,os
native=pathlib.Path(sys.argv[1]).resolve();sys.path.insert(0,str(native/'python'))
import ramulator as r
trace,q,dest,audit=sys.argv[2:];q=int(q);dest=pathlib.Path(dest)
plugins=[]
if audit=='1':plugins=[r.controller_plugin.CmdTraceRecorder(path=str(dest)+'.commands')]
fe=r.frontend.LoadStoreTrace(clock_ratio=1,path=trace)
ctrl=r.controller.GenericDDR(dram=r.dram.DDR4(org_preset='DDR4_8Gb_x8',timing_preset='DDR4_2400R',rank=1),scheduler=(r.scheduler.FRFCFSRowHit() if os.getenv("ROW_HIT") else r.scheduler.FRFCFS()),refresh_manager=r.refresh_manager.AllBank(),row_policy=r.row_policy.Open(),addr_mapper=r.addr_mapper.RoBaRaCoCh(),read_buffer_size=q,write_buffer_size=q,controller_plugins=plugins)
mem=r.memory_system.GenericDRAM(clock_ratio=1,controllers=[ctrl],channel_mapper=r.channel_mapper.CacheLineInterleave())
s=r.Simulation(fe,mem);pathlib.Path(str(dest)+".maps").write_text(pathlib.Path("/proc/self/maps").read_text());t=time.perf_counter();s.run();elapsed=time.perf_counter()-t;s.finalize();stats=s.stats
dest.write_text(json.dumps({'seconds':elapsed,'stats':stats},indent=2)+'\n');del s;gc.collect()
