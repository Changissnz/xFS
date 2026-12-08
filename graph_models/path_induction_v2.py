from .shortest_paths import * 
from .micrograph import * 
from .graph_gen import does_path_exist
from collections import Counter 

"""
"""
def does_nodepair_paths_info_fit_graph(P,G): 
    for k,v in P.items(): 
        for p in v: 
            if not does_path_exist(G,p.p): return False 
            if not (p.head() == k[0] and p.tail() == k[1]): return False 
    return True 

DEFAULT_PATH_INDUCTION_V2_MAX_SEARCH_SIZE = 1000

"""
Version 2 of path induction. Version differs from <PathInduction>, which 
induces additional paths, given one reference node and a starting map of 
    target node -> sequence of paths. 

In this version, map `P` is in the form of 
        (source node, target node) -> list of paths from source to target. 
Induction does not fixate on one source node. 

Parameter `G` is optional. `G` would be the reference graph for all paths 
of `P`. To add more paths to `P`, before calling the main method<paths_between_nodes>, 
refer to method<add_subgraph_paths> and method<add_paths_by_bdfs>. If parameter 
`add_new_paths_to_mem` is set to True for method<paths_between_nodes>, the paths 
calculated are added to `P`. 
NOTE: adding more paths to `P` will slow down computing time for path induction, 
      since algorithm needs to iterate through more candidates. 

The class variable<full_induction>, set to True, performs a more thorough induction process, 
at the expense of speed and memory. It is not guaranteed to produce better results 
as when the variable is set to False. When full induction is on, for every node `n` 
of the next subpath to be added to a path candidate X, algorithm searches for paths 
involving `n` to be the next subpaths to X. When full induction is off, algorithm instead 
only adds subpaths with head nodes equal to the tail node of X. 
"""
class PathInductionV2: 

    def __init__(self,P,G:defaultdict,prg=None,num_paths_per_pair:int=2,\
        full_induction:bool=False,max_search_size=DEFAULT_PATH_INDUCTION_V2_MAX_SEARCH_SIZE,\
        max_node_frequency_per_path=4): 

        assert type(P) == dict 
        assert type(G) in {defaultdict,type(None)}
        if type(prg) == type(None): 
            prg = default_std_Python_prng() 
        assert type(prg) in {MethodType,FunctionType}
        assert type(prg) in {FunctionType,MethodType}
        assert type(num_paths_per_pair) == int and num_paths_per_pair > 0 
        assert type(full_induction) == bool 
        assert max_search_size > 0 
        assert max_node_frequency_per_path > 0 

        for k in P.keys(): 
            assert type(k) == tuple and len(k) == 2 

        if type(G) != type(None): 
            assert does_nodepair_paths_info_fit_graph(P,G) 

        # (source node, target node) -> list of paths from source to target 
        self.P = P 
        self.G = G 
        self.prg = prg 
        self.num_paths_per_pair = num_paths_per_pair
        self.full_induction = full_induction
        self.max_search_size = max_search_size
        self.max_nfpp = max_node_frequency_per_path
        self.search_count = 0 
        self.fin_stat = False 

        self.check_nodepair_paths(self.P)

        # element := (set of travelled start|end nodes from `P`,NodePath [concatenated])
        self.squeue = deque() 
        self.scache = deque() 

        # used in process of searching for paths between nodes s and t. 
        self.obj_nodepair = None 
        self.obj_num_paths = None 
        return 

    #----------------------- 

    """
    main method #1 
    """
    def paths_between_nodes(self,s,t,num_paths:int,add_new_paths_to_mem:bool=True): 
        assert type(num_paths) == int and num_paths > 0 
        assert type(add_new_paths_to_mem) == bool 

        q = self[(s,t)][:num_paths] 

        # case: got the paths 
        if len(q) == num_paths: 
            return q  

        self.prepare_queue(s,t,num_paths)

        while self.next_in_queue():
            continue 

        q = sorted(self.scache,key=lambda x:x.cost())

        if add_new_paths_to_mem: 
            for q_ in q: 
                assert q_.head() == s 
                assert q_.tail() == t 
            self.P[(s,t)] = q 
        return q 

    """
    iterates through paths in container to find any paths containing 
    source `s`. 
    """
    def find_paths_for_node__non_ST(self,node,num_paths=float('inf')):  

        ks = sorted(self.P.keys()) 
        npaths = [] 
        c = 0 
        for k in ks:
            p = self.P[k]

            for p_ in p: 
                if node in p_.p: 
                    npaths.append(deepcopy(p_))  
                    c += 1 
                    if c >= num_paths: break  
        return npaths 

    # NOTE: uses depth-first search approach. 
    def next_in_queue(self):

        if len(self.scache) >= self.obj_num_paths: 
            return False 

        if len(self.squeue) == 0: 
            return False 

        x = self.squeue.popleft()  
        index = -1 
        for (i,n) in enumerate(x[1]): 
            if n == self.obj_nodepair[1]: 
                index = i 
        
        # case: target node found 
        if index != -1: 
            q = x[1].subpath(0,index+1) 
            if q not in self.scache and q.head() == self.obj_nodepair[0] \
                and q.tail() == self.obj_nodepair[1]:  
                self.scache.append(q) 

            return True

        if self.fin_stat: 
            return False 

        D = self.fetch_paths_for_source(x[1].tail())

        ks = sorted(D.keys())
        ks = prg_seqsort(ks,self.prg) 

        for k in ks: 
            # case: end node already covered, exclude 
            if k[1] in x[0]: 
                continue 
                        
            for p in D[k]: 
                self.add_path_to_queue(deepcopy(x[1]),x[0],deepcopy(p),0,True)
                if self.fin_stat: break 
            
            if self.fin_stat: break  
        return True

    #----------------------- preprocessing before searching for paths 

    def prepare_queue(self,s,t,num_paths):
        self.reset(s,t,num_paths)

        D = self.fetch_paths_for_source(s)

        # case: s not found in map, search for it. 
        if len(D) == 0: 
            W = self.fetch_paths_for_node__non_ST(s)
            for w in W: 
                i = w.p.index(s)
                self.add_path_to_queue(None,None,deepcopy(w),i,go_forward=True)
                self.add_path_to_queue(None,None,deepcopy(w),i,go_forward=False) 
            return 

        ks = sorted(D.keys()) 
        ks = prg_seqsort(ks,self.prg)

        # case: (s,t) found in memory, make it the first paths 
        if (s,t) in ks: 
            i = ks.index((s,t))
            ks.pop(i)
            self.scache = deque(deepcopy(D[(s,t)][:num_paths])) 
        
        # add all pertinent paths 
        for k in ks: 
            v = D[k] 
            s0,s1 = k 
            for v_ in v: 
                i = v_.p.index(s)
                self.add_path_to_queue(None,None,v_,i,go_forward=True)
        return 

    def reset(self,s,t,num_paths):
        self.squeue.clear() 
        self.scache.clear() 
        self.obj_nodepair = (s,t) 
        self.obj_num_paths = num_paths 
        self.search_count = 0 
        self.fin_stat = False 

    #----------------------- updating paths to queue during path induction  

    def add_path_to_queue(self,p0:NodePath,p0_end_nodes:set,p:NodePath,start_index:int,go_forward:bool): 
        if self.search_count >= self.max_search_size:
            self.fin_stat = True 
            return 
        
        # case: not full induction 
        if not self.full_induction:
            if not go_forward: 
                p2 = p.head_subpath(start_index,True) 
            else: 
                p2 = p.tail_subpath(start_index,True)

            new_end_nodes = {p2.head(),p2.tail()}
            if type(p0) != type(None): 
                p2_ = deepcopy(p0) 
                p2_.add_path(p2) 
                p2 = p2_ 
                new_end_nodes |= p0_end_nodes 

            q = Counter(p2.p)
            if max(q.values()) > self.max_nfpp: 
                return  

            self.squeue.appendleft((new_end_nodes,p2))
            self.search_count += 1 
            return 

        l = len(p) 

        def fetch_sp(j): 
            if go_forward: 
                return p.subpath(start_index,j+1) 
            return p.subpath(j,start_index+1).invert() 

        if go_forward: 
            s0,s1,incr = start_index+1,l,1
        else: 
            s0,s1,incr = start_index-1,-1,-1 

        for i in range(s0,s1,incr):
            p2 = fetch_sp(i) 
            new_end_nodes = {p2.head(),p2.tail()}
            if type(p0) != type(None): 
                p2_ = deepcopy(p0) 
                p2_.add_path(p2) 
                p2 = p2_ 
                new_end_nodes |= p0_end_nodes 

            if self.search_count >= self.max_search_size:
                return 
            
            q = Counter(p2.p) 
            if max(q.values()) > self.max_nfpp: 
                continue 

            self.squeue.appendleft((new_end_nodes,p2))
            self.search_count += 1 

    #----------------------- used for case where node not found as start or end of path in `P`

    """
    iterates through paths in container to find any paths containing 
    source `s`. 
    """
    def fetch_paths_for_node__non_ST(self,node,num_paths=float('inf')):  

        ks = sorted(self.P.keys()) 
        npaths = [] 
        c = 0 
        for k in ks:
            p = self.P[k]

            for p_ in p: 
                if node in p_.p: 
                    npaths.append(deepcopy(p_))  
                    c += 1 
                    if c >= num_paths: break  
        return npaths 

    def fetch_paths_for_source(self,source):  
        D = fetch_paths_for_source_or_target(self.P,{source},is_source=True) 
        if (source,source) in D: 
            del D[(source,source)]

        D2 = fetch_paths_for_source_or_target(self.P,{source},is_source=False) 
        if (source,source) in D2: 
            del D2[(source,source)]

        D_ = deepcopy(D) 
        D = D_ 
        for k,v in D2.items(): 
            x = (k[1],k[0])
            for v_ in v: 
                v1 = v_.invert() 
                if x in D: 
                    D[x].append(v1) 
                else: 
                    D[x] = [v1]

        return D 

    #------------------------ adding finished paths to memory 


    """
    main method #2 
    """
    def add_subgraph_paths(self,nodeset,start_node=None): 
        assert type(self.G) != type(None) 
        assert type(nodeset) == set 
        assert nodeset.issubset(set(self.G.keys())) 

        if type(start_node) == type(None): 
            q = sorted(nodeset) 
            i = int(self.prg()) % len(q) 
            start_node = q[i] 
        else: 
            assert start_node in nodeset 

        bdfs = self.calculate_paths_(nodeset,start_node)
        self.add_paths(bdfs.min_paths) 

    def add_paths(self,min_paths:dict): 
        assert type(min_paths) in {dict,defaultdict}

        for k,v in min_paths.items(): 
            for p in v: 
                self.add_path_to_mem(p) 
        return

    def add_path_to_mem(self,p:NodePath): 
        assert type(p) == NodePath
        x = (p.head(),p.tail())

        if x not in self.P: 
            self.P[x] = [p] 
            return 

        stat = False 
        for (i,p2) in enumerate(self.P[x]):
            if p.cost() <= p2.cost(): 
                self.P[x].insert(i,p) 
                stat = True 
                break 
        
        if not stat: 
            self.P[x].append(p) 
        self.P[x] = self.P[x][:self.num_paths_per_pair]


    def calculate_paths_(self,nodeset,start_node):

        mg = MicroGraph(self.G)
        mg2 = mg.subgraph_by_nodeset_(nodeset)

        is_bfs = bool(int(self.prg()) % 2) 
        
        bdfs = BDFSCache(start_node,mg2.dg,is_bfs=is_bfs,\
            prg=self.prg,edge_cost_function=DEFAULT_EDGE_COST_FUNCTION_2,\
            num_paths_per_node=self.num_paths_per_pair,\
            max_search_radius=float('inf'))
        bdfs.exec() 
        return bdfs 

    """
    main method #3 

    Adds paths to `P` by conducting breadth|depth-first search, starting 
    from `ref_node`. 
    """
    def add_paths_by_bdfs(self,ref_node):
        assert type(self.G) != type(None) 
        assert ref_node in self.G 

        is_bfs = bool(int(self.prg()) % 2) 
        bdfs = BDFSCache(ref_node,self.G,is_bfs=is_bfs,\
            prg=self.prg,edge_cost_function=DEFAULT_EDGE_COST_FUNCTION_2,\
            num_paths_per_node=self.num_paths_per_pair,\
            max_search_radius=float('inf'))
        bdfs.exec() 

        self.add_paths(bdfs.min_paths)

    #----------------------- 

    def __getitem__(self,st:tuple):
        if isinstance(st, slice): 
            raise ValueError("type<slice> not supported")

        assert type(st) == tuple and len(st) == 2 
        if st not in self.P: return []  
        return self.P[st]

    def check_nodepair_paths(self,P): 

        for k,v in P.items(): 
            q = sorted(v,key=lambda x:x.cost())[:self.num_paths_per_pair]
            P[k] = q 
        return 