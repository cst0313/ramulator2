  bool region_enabled=false;
  std::vector<int>* publication=nullptr;
  void witness(){
   auto&d=m_ctrl->m_device;witness_device=&d;auto*s=d.m_spec;auto funcs=s->funcs;auto targets=s->bank_targets;
   std::vector<int> states;std::vector<decltype(d.m_bank_nodes[0]->m_row_state)> rows;
   for(auto*b:d.m_bank_nodes){states.push_back(b->m_state);rows.push_back(b->m_row_state);}
   auto oldflags=m_bank_rowhit_flags;auto oldarr=m_bank_rowhit_arrivals;bool enabled=region_enabled;
   struct Result{std::vector<int> values;std::string error;bool operator==(const Result&)const=default;};
   auto run=[&](bool use,int kind,int n){
    region_enabled=use;s->funcs=funcs;s->bank_targets=targets;
    for(auto*b:d.m_bank_nodes){b->m_state=DDR4::State::Opened;b->m_row_state.clear();b->m_row_state[17]=0;}
    m_bank_rowhit_flags=oldflags;m_bank_rowhit_arrivals=oldarr;
    if(kind==10)s->funcs.preqs[DDR4::Command::RD]=address_preq;
    if(kind==11)s->funcs.preqs[DDR4::Command::RD]=route_preq;
    if(kind==12)s->funcs.preqs[DDR4::Command::RD]=address_throw_preq;
    if(kind==1)s->funcs.rowhits[DDR4::Command::RD]=mutating_hit;
    if(kind==2)s->funcs.preqs[DDR4::Command::WR]=mutating_preq;
    if(kind==3)s->funcs.rowhits[DDR4::Command::RD]=routing_hit;
    if(kind==5)s->funcs.preqs[DDR4::Command::WR]=throwing_preq;
    if(kind==6)s->funcs.rowhits[DDR4::Command::WR]=throwing_hit;
    if(kind==8){s->funcs.preqs[DDR4::Command::RD]=nullptr;s->funcs.rowhits[DDR4::Command::RD]=nullptr;}
    ReqBuffer q(n);for(int i=0;i<n;i++){Request r;r.source_id=i;r.addr=i*64;r.arrive=i/2;r.final_command=i%2?DDR4::Command::WR:DDR4::Command::RD;r.addr_vec=AddrVec_t(s->level_count,0);r.addr_vec[DDR4::Level::Row]=i%3?17:18;q.enqueue(r);}
    Result out;publication=&out.values;int calls=0;
    auto filter=[&](const Request&r){out.values.push_back(1000+r.source_id);for(auto&x:q.buffer)out.values.push_back(x.command);++calls;
     if(kind==4)s->funcs.preqs[DDR4::Command::RD]=alternate_preq;
     if(kind==7&&calls==3)throw std::runtime_error("filter throw");return r.source_id%3!=0;};
    try{auto it=kind==9?get_best_request(q,{}):get_best_request(q,filter);out.values.push_back(it==q.end()?-1:it->source_id);}catch(const std::exception&e){out.error=e.what();}
    publication=nullptr;for(auto&r:q.buffer){out.values.push_back(r.command);for(int v:r.addr_vec)out.values.push_back(v);}for(bool f:m_bank_rowhit_flags)out.values.push_back(f);for(auto a:m_bank_rowhit_arrivals)out.values.push_back(a);
    return out;
   };
   for(int n:{32,128,512})for(int kind=0;kind<13;kind++){
    auto a=run(false,kind,n),b=run(true,kind,n);if(!(a==b))throw std::runtime_error("actual RowHit mismatch");
    std::fprintf(stderr,"rowhit_witness q=%d kind=%d matched=1 observations=%zu exception=%s\n",n,kind,b.values.size(),b.error.c_str());
   }
   s->funcs=funcs;s->bank_targets=targets;for(size_t i=0;i<states.size();i++){d.m_bank_nodes[i]->m_state=states[i];d.m_bank_nodes[i]->m_row_state=rows[i];}
   m_bank_rowhit_flags=oldflags;m_bank_rowhit_arrivals=oldarr;region_enabled=enabled;
  }
