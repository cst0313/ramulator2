  bool region_enabled=false; bool prune_enabled=true; unsigned skip_count=0;
  std::vector<int>* publication=nullptr;
  void witness(){
   auto&d=m_ctrl->m_device;witness_device=&d;auto*s=d.m_spec;auto funcs=s->funcs;auto targets=s->bank_targets;
   std::vector<int> states;std::vector<decltype(d.m_bank_nodes[0]->m_row_state)> rows;
   for(auto*b:d.m_bank_nodes){states.push_back(b->m_state);rows.push_back(b->m_row_state);}
   auto oldflags=m_bank_rowhit_flags;auto oldarr=m_bank_rowhit_arrivals;bool enabled=region_enabled; bool saved_prune=prune_enabled; auto ready=d.m_root->m_cmd_ready_clk;
   struct Result{std::vector<int> values;std::string error;bool operator==(const Result&)const=default;};
   auto run=[&](bool use,int kind,int n){
    region_enabled=use;prune_enabled=use;skip_count=0;d.m_root->m_cmd_ready_clk=ready;s->funcs=funcs;s->bank_targets=targets;
    for(auto*b:d.m_bank_nodes){b->m_state=DDR4::State::Opened;b->m_row_state.clear();b->m_row_state[17]=0;}
    m_bank_rowhit_flags=oldflags;m_bank_rowhit_arrivals=oldarr;
    if(kind==15)s->funcs.preqs[DDR4::Command::RD]=address_preq;
    if(kind==16)s->funcs.preqs[DDR4::Command::RD]=route_preq;
    if(kind==17)s->funcs.preqs[DDR4::Command::RD]=address_throw_preq;
    if(kind==1)s->funcs.rowhits[DDR4::Command::RD]=mutating_hit;
    if(kind==2)s->funcs.preqs[DDR4::Command::WR]=mutating_preq;
    if(kind==3)s->funcs.rowhits[DDR4::Command::RD]=routing_hit;
    if(kind==5)s->funcs.preqs[DDR4::Command::WR]=throwing_preq;
    if(kind==6)s->funcs.rowhits[DDR4::Command::WR]=throwing_hit;
    if(kind==8){s->funcs.preqs[DDR4::Command::RD]=nullptr;s->funcs.rowhits[DDR4::Command::RD]=nullptr;}
    ReqBuffer q(n);for(int i=0;i<n;i++){Request r;r.source_id=i;r.addr=i*64;r.arrive=i/2;r.final_command=i%2?DDR4::Command::WR:DDR4::Command::RD;r.addr_vec=AddrVec_t(s->level_count,0);r.addr_vec[DDR4::Level::Row]=i%3?17:18;q.enqueue(r);}
    if(kind==10)for(auto&r:q.buffer)r.arrive=n-r.source_id;
    if(kind==11)for(auto&r:q.buffer)r.arrive=0;
    if(kind==12)for(auto&t:d.m_root->m_cmd_ready_clk)t=m_ctrl->m_clk+100000;
    if(kind==13)d.m_root->m_cmd_ready_clk[DDR4::Command::RD]=m_ctrl->m_clk+100000;
    Result out;publication=&out.values;int calls=0;
    auto filter=[&](const Request&r){out.values.push_back(1000+r.source_id);for(auto&x:q.buffer)out.values.push_back(x.command);++calls;
     if(kind==14&&calls==2)q.buffer.front().arrive=99999;
     if(kind==4)s->funcs.preqs[DDR4::Command::RD]=alternate_preq;
     if(kind==7&&calls==3)throw std::runtime_error("filter throw");return r.source_id%3!=0;};
    try{auto it=kind==9?get_best_request(q,{}):get_best_request(q,filter);out.values.push_back(it==q.end()?-1:it->source_id);}catch(const std::exception&e){out.error=e.what();}
    publication=nullptr;for(auto&r:q.buffer){out.values.push_back(r.command);for(int v:r.addr_vec)out.values.push_back(v);out.values.push_back(r.arrive);}for(bool f:m_bank_rowhit_flags)out.values.push_back(f);for(auto a:m_bank_rowhit_arrivals)out.values.push_back(a);
    return out;
   };
   for(int n:{32,128,512})for(int kind=0;kind<18;kind++){
    auto a=run(false,kind,n),b=run(true,kind,n);if(!(a==b))throw std::runtime_error("actual RowHit mismatch");
    std::fprintf(stderr,"rowhit_witness q=%d kind=%d matched=1 observations=%zu exception=%s\n",n,kind,b.values.size(),b.error.c_str());
   }
   s->funcs=funcs;s->bank_targets=targets;for(size_t i=0;i<states.size();i++){d.m_bank_nodes[i]->m_state=states[i];d.m_bank_nodes[i]->m_row_state=rows[i];}
   m_bank_rowhit_flags=oldflags;m_bank_rowhit_arrivals=oldarr;region_enabled=enabled;prune_enabled=saved_prune;d.m_root->m_cmd_ready_clk=ready;
  }
