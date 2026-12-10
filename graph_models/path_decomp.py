from .shortest_paths import * 

"""
Path Decomp Type (E)ccentricity (Ordering). 

Path Decomposition for Undirected or Directed Simple Graph. 

Iterates through the sequence S of nodes of `G`, ordered in ascending 
or descending order by eccentricity. For every node n in the iteration of 
S, if there are nodes in the path P_n of n that have not yet been included 
in the decomposition, add P_n to `path_seq`. 

Path decomposition covers all nodes connected to `start_node`. If `G` is 
a connected graph (single component), all nodes of `G` are covered. 
"""
class PathDecompTypeEO: 

    def __init__(self,G:defaultdict,ascending_order:bool=False,start_node=None,is_bfs:bool=True,\
        prg=None,verbose:bool=False): 

        assert type(G) == defaultdict  
        assert type(ascending_order) == bool 
        assert type(is_bfs) == bool 
        assert type(verbose) == bool 

        self.G = G 
        self.ascending_order = ascending_order 

        self.prg = prg 
        if type(prg) != type(None): 
            self.prg_ = prg 
        else: 
            self.prg_ = default_std_Python_prng() 

        if type(start_node) == type(None): 
            nodeseq = sorted(G.keys()) 
            i = int(self.prg_()) % len(nodeseq) 
            start_node = nodeseq[i] 
        else: 
            assert start_node in G 
        self.start_node = start_node
        self.is_bfs = is_bfs 
        self.verbose = verbose 

        self.bdfs = None 
        self.node_path_order = None 
        self.preproc() 

        self.path_seq = [] 
        return 

    def preproc(self): 
        self.bdfs = BDFSCache(self.start_node,self.G,self.is_bfs,prg=self.prg,\
            edge_cost_function=DEFAULT_EDGE_COST_FUNCTION_2,num_paths_per_node=1) 
        self.bdfs.exec() 

        self.node_path_order = node_eccentricity_ranking(self.bdfs.path_map_to_e2s_format(),\
            prg=self.prg,return_type="node")

        if not self.ascending_order:
            self.node_path_order = self.node_path_order[::-1]
        return

    def decompose(self): 
        available_nodes = set(self.G.keys()) 

        for n in self.node_path_order:
            if len(available_nodes) == 0: 
                break 

            q = self.bdfs.min_paths[n][0] 
            q2 = set(q.p).intersection(available_nodes)
            if len(q2) == 0: continue 

            if self.verbose: 
                print("adding path = {}\nfor new nodes={}".format(q.p,q2))

            self.path_seq.append(q) 
            available_nodes -= set(q.p)