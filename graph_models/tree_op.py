from .graph_gen import directed_to_undirected_graph
from .community import graph_component_size
from .dfs import * 
from .path_induction_v2 import * 
from morebs2.graph_basics import is_directed_graph,np_degree_map

"""
Assumes G is directed graph. 
"""
def is_tree__partial_check(G,output_root:bool): 

    # check that G is one component 
    G2 = directed_to_undirected_graph(deepcopy(G)) 
    X = graph_component_size(G2)
    if not (graph_component_size(G2) == 1): return False 

    # check that G only has one root node 
    M = np_degree_map(G) 
    s = {k for k,v in M.items() if v[1] == 0} 
    stat = len(s) == 1

    if stat: 
        return stat,s.pop() 
    return stat,None 

def is_proper_tree__single_parent_check(G,root_node): 
    dfsc = DFSCache(root_node,G,\
        edge_cost_function=DEFAULT_EDGE_COST_FUNCTION,\
        search_head_type=1,nextnode_priority_function=None,\
        no_duplicate_touch_nodes=False) 
    dfsc.exec() 
    dfsc.store_minpaths(ns=None,num_paths=3,cost_func=sum,prg=None)
    q = dfsc.path_map_to_e2s_format(is_path_list=True) 

    for k,v in q.items(): 
        if not (len(v) == 1): return False,q
    return True,q 

"""
Operates a tree. If `fully_verify_graph` is set to True, graph `G` 
undergoes verification of being a tree. 

There are two main operations this class does. 

It can calculate the path between any two connected nodes n0,n1. It 
stores the path in memory, so future access, given the condition that 
changes of `G` do not involve n0,n1, is of faster runtime. 

It can also perform a kind of graph isomorphism of `G`, swapping any 
two connected nodes n0,n1. There are two kinds of swaps: direct 
pair (swapping only nodes n0 and n1 for the positions of each other), 
and path. The path swap involves placing the parent node at the 
location of n1, while for all other nodes of path P, connecting n0 and 
n1, the nodes slide up one index of P. 
""" 
class TreeOperator: 

    def __init__(self,G,fully_verify_graph:bool,root_node=None,\
        edge_cost_function=DEFAULT_EDGE_COST_FUNCTION_2): 

        assert type(fully_verify_graph) == bool 

        self.is_directed = is_directed_graph(G) 
        self.G = G 
        self.fully_verify_graph = fully_verify_graph

        self.root_node = None
        self.ecf = edge_cost_function

        self.p_ind = None 
        self.verify(G,root_node)

        self.path_map = dict() 
        return 

    def verify(self,G,root_node): 

        # case: directed, calculate the root node by 
        if self.is_directed: 
            stat,root2 = is_tree__partial_check(G,root_node) 
            assert stat 
            root_node = root2 

        if type(root_node) == type(None): 
            q = sorted(G.keys())
            prg = default_std_Python_prng()
            i = int(prg()) % len(q)
            root_node = q[i] 

        assert root_node in G 

        if self.fully_verify_graph:
            self.full_graph_verification(G,root_node)  

        self.G = G 
        self.root_node = root_node 
        return 

    def full_graph_verification(self,G,root_node): 
        stat,paths = is_proper_tree__single_parent_check(G,root_node)
        assert stat 
        return 

    """
    main method #1 
    """
    def path_between_nodes(self,parent_node,child_node):

        if (parent_node,child_node) in self.path_map: 
            return deepcopy(self.path_map[(parent_node,child_node)])

        p = self.find_path_between_nodes(parent_node,child_node) 
        
        if type(p) != type(None):
            self.load_path_into_map(p,rt=1)  
        return p

    def find_path_between_nodes(self,parent_node,child_node): 
        if parent_node == child_node:
            return NodePath(parent_node)

        p = NodePath(parent_node)
        Q = deque([p]) 

        while len(Q) > 0: 
            x = Q.popleft() 
            t = x.tail() 
            ns = sorted(self.G[t] - set(x.p)) 
            
            if child_node in ns: 
                w = self.ecf(t,child_node)
                x.append(child_node,w) 
                return x 

            for n in ns: 
                x2 = deepcopy(x)
                w = self.ecf(t,n) 
                x2.append(n,w)
                Q.appendleft(x2)  
        return None 

    def load_path_into_map(self,p:NodePath,rt=1):
        assert type(p) == NodePath

        l = len(p)
        h = p.head() 

        for i in range(1,l): 
            p2 = p.subpath(0,i+1)
            t = p2.tail() 
            if (h,t) in self.path_map: continue 
            self.path_map[(h,t)] = p2 

        if not self.is_directed and rt > 0:
            self.load_path_into_map(p.invert(),rt=0)
        return 

    """
    main method #2 

    If `swap_type` is set to 0, then parent node and child node identifiers 
    swap locations on graph. 

    If `swap_type` is set to 1, then swapping occurs along the path P between 
    the parent and the child nodes. The parent node identifier takes the place 
    of child node, and all other nodes of P slide to their upward neighboring node 
    (in the direction from chlid to parent node). 

    Graph `G` is updated by this isomorphism. Any path in the memory of `path_map` 
    are removed if it contains nodes involved in this swap process. 
    """
    def swap_nodes(self,parent_node,child_node,swap_type:int=0):
        assert swap_type in {0,1}

        p = self.path_between_nodes(parent_node,child_node)
        assert type(p) != type(None) 

        isomap = dict() 
        if swap_type == 0: 
            isomap = {parent_node:child_node,child_node:parent_node}
        else: 
            p_ = deepcopy(p.p)  
            x = p_.pop(0) 
            p_.append(x) 
            for x0,x1 in zip(p.p,p_):
                isomap[x0] = x1 

        mg = MicroGraph(deepcopy(self.G)) 
        mg2 = MicroGraph.isotransform_MG(mg,deepcopy(isomap),is_partial_map=True) 
        self.G = mg2.dg 
        self.update_paths_with_isomap(isomap)
        return isomap 

    def update_paths_with_isomap(self,isomap): 
        x0 = set(isomap.keys()) | set(isomap.values())

        node_pairs = set(self.path_map.keys())
        for n in node_pairs: 
            q = self.path_map[n] 

            if len(set(q.p).intersection(x0)) > 0:
                del self.path_map[n] 
        return 