from .graph_gen import * 
from morebs2.numerical_generator import prg__single_to_int,prg_partition_for_sz__n_rounds,\
    safe_modulo_in_range,prg_uniform_partition_sequence
from .analog_schemes_aux import graph_automorphism,connect_subgraphs__prior_to_current_v2

"""
Graph Generator Type (C)hained (S)ub-(G)raphs. 

Generates `partition_size` subgraphs that comprise the entire graph. Between 
any two contiguous subgraphs (g_i,g_{i+1}), the parameter `sg2sg_conn_ratio` 
is used to calculate the number of source nodes from g_i, and the number of 
nodes from g_{i+1} for each of these source nodes. The PRNG `prg` is then 
used to select the edges drawn from g_i to g_{i+1}.

Each subgraph is connected (single component).
"""
class GraphGenTypeCSG:

    def __init__(self,num_nodes,partition_size,is_uniform_part:bool,is_dsg:bool,\
        edge_conn_range,sg2sg_conn_ratios,prg):
        assert type(num_nodes) == type(partition_size)
        assert 0 <= partition_size <= num_nodes 
        assert type(is_uniform_part) == bool 
        assert type(is_dsg) == bool 
        assert is_valid_range(edge_conn_range,False,True)
        assert 0. <= edge_conn_range[0] <= edge_conn_range[1] <= 1.0 
        assert len(sg2sg_conn_ratios) == 2 
        assert 0. <= sg2sg_conn_ratios[0] <= 1. and 0. <= sg2sg_conn_ratios[1] <= 1.
        assert type(prg) in {MethodType,FunctionType}

        self.num_nodes = num_nodes 
        self.psize = partition_size

        self.is_uniform_part = is_uniform_part
        self.is_dsg = is_dsg 
        self.ec_range = edge_conn_range
        self.sg2sg_conn_ratios = sg2sg_conn_ratios
        self.prg = prg 


        self.prt = None 
        self.p_index = None 
        self.fin_stat = False 
        self.index_ctr = SimpleCounter(0).__next__ 
        # index -> [0] nodeset, 
        #          [1] source nodes to next subgraph 
        #          [2] target nodes from previous subgraph 
        self.sg_info_map = dict() 

        self.G = MicroGraph()
        self.prev_subgraph = None 
        self.preproc() 

    def preproc(self):
        prg_ = prg__single_to_int(self.prg) 

        if self.is_uniform_part: 
            S = [i for i in range(self.num_nodes)]
            q = prg_uniform_partition_sequence(S,self.psize,prg_,distribute_remainder_evenly=True)
            self.prt = [len(q_) for q_ in q]
        else: 
            self.prt = prg_partition_for_sz__n_rounds(self.num_nodes,\
                self.psize,prg_,var=0.5,n=100) 
        self.p_index = 0 
        return 

    def full_run(self):
        while not self.fin_stat:
            next(self)
        return  

    def __next__(self): 
        if self.fin_stat:
            return 

        if self.p_index >= len(self.prt): 
            self.fin_stat = True 
            return 

        nodesize = self.prt[self.p_index] 
        G2 = MicroGraph(self.one_subgraph(nodesize)) 

        if self.p_index == 0: 
            self.G = self.G + G2
            self.sg_info_map[self.p_index] = [set(G2.dg.keys()),\
                set(),set()] 
            
            self.p_index += 1 
            self.prev_subgraph = G2 
            return deepcopy(self.G)

        new_sg,source_nodes,target_nodes = connect_subgraphs__prior_to_current_v2(self.prev_subgraph.dg,\
            deepcopy(G2.dg),is_dsg=self.is_dsg,sg2sg_conn_ratios=self.sg2sg_conn_ratios,\
            prg=self.prg)

        self.G = self.G + MicroGraph(new_sg) 
        self.prev_subgraph = G2 

        self.sg_info_map[self.p_index-1][1] = set(source_nodes) 
        self.sg_info_map[self.p_index] = [set(self.prev_subgraph.dg.keys()),\
            set(),target_nodes]
        self.p_index += 1 

        return deepcopy(self.G) 

    def one_subgraph(self,nodesize):  
        assert 0 < nodesize and type(nodesize) == int 

        is_realtime_gen = bool(int(self.prg()))
        edge_connectivity = round(safe_modulo_in_range(self.prg(),self.ec_range),5)

        gg = GraphGen(self.is_dsg,self.prg,is_realtime_gen,\
            vertex_degree=nodesize,edge_connectivity=edge_connectivity,\
            verbose=False)
        gg.full_run() 

        g = gg.d 
        g = graph_to_one_component(g,self.prg) 

        return graph_automorphism(g,self.index_ctr)[0] 