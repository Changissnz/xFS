from graph_models.node_path import * 
from graph_models.graph_gen import * 

"""
similar to class<CNFGraphMask>. 

<CNFGraphFog> generates subgraphs for every node n in `npath`. Every node n_0's associated 
subgraph does not share edges with any other node n_1's subgraph, besides from the edge 
(n_0,n_1). 
""" 
class CNFGraphFog:

    def __init__(self,npath:NodePath,is_dsg:bool,sg_nodesize_range,edge_conn_range,prg):  
        assert type(npath) == NodePath
        assert type(is_dsg) == bool 
        assert is_valid_range(sg_nodesize_range,True,False) and sg_nodesize_range[0] > 0 
        assert is_valid_range(edge_conn_range,False,True) 
        assert 0. <= edge_conn_range[0] <= edge_conn_range[1] <= 1. 
        assert type(prg) in {MethodType,FunctionType}

        self.npath = npath 
        self.is_dsg = is_dsg 
        self.sg_nodesize_range = sg_nodesize_range
        self.ec_range = edge_conn_range
        self.prg = prg 

        self.node_ctr = None 
        self.G = None 
        self.n_index = None  
        self.fin_stat = None  
        self.cnf_form_ = [] 
        self.reset() 
        return 

    def fog(self): 
        self.reset() 

        while not self.fin_stat: 
            next(self) 

    def reset(self): 
        self.node_ctr = SimpleCounter(0).__next__ 
        self.G = self.npath.to_graph(self.is_dsg)
        self.n_index = 0 
        self.fin_stat = False 
        self.cnf_form_.clear() 

    def __next__(self): 

        if self.fin_stat: return 

        if self.n_index >= len(self.npath): 
            self.fin_stat = True 
            return 

        q = self.npath[self.n_index] 
        g = self.one_subgraph(q) 
        self.cnf_form_.append(self.to_cnf_expression_(g))

        self.n_index += 1 

        self.G = (MicroGraph(self.G) + MicroGraph(g)).dg
        return deepcopy(self.G)

    def one_subgraph(self,n): 
        is_realtime_gen = bool(int(self.prg()) % 2)
        degree = modulo_in_range(int(self.prg()),self.sg_nodesize_range) 
        edge_connectivity = round(modulo_in_range(self.prg(),self.ec_range),5) 
        G = GraphGen(self.is_dsg,self.prg,is_realtime_gen,degree,edge_connectivity) 
        G.full_run() 
        g = G.d 
        g = graph_to_one_component(g,self.prg,fast_mode=True)

        nodes = sorted(g.keys()) 

        isomap = {nodes.pop(0):n}

        for n in nodes: 
            n2 = self.one_node_idn() 
            isomap[n] = n2 

        mg2 = MicroGraph.isotransform_MG(MicroGraph(g),isomap)
        return mg2.dg 

    def cnf_form(self): 
        return "&".join(self.cnf_form_)

    def to_cnf_expression_(self,sg:defaultdict): 
        assert type(sg) == defaultdict 

        nodeseq = sorted(sg.keys())
        nodeseq = [str(n) for n in nodeseq]
        return "(" + "|".join(nodeseq) + ")"

    def one_node_idn(self): 
        while True: 
            n2 = self.node_ctr() 
            if not (n2 in self.G): return n2 
        assert False 
