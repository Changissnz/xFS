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
            
            '''
            print("X: ",x.p)
            print("n: ",ns)
            print()
            '''
            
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
    """
    def swap_nodes(self,parent_node,child_node,swap_type:int=0):
        assert swap_type in {0,1}#,2}

        p = self.path_between_nodes(parent_node,child_node)
        assert type(p) != type(None) 

        isomap = dict() 
        if swap_type == 0: 
            isomap = {parent_node:child_node,child_node:parent_node}
        else: 
            p_ = deepcopy(p.p)  

            '''
            if swap_type == 1: 
                x = p_.pop(0) 
                p_.append(x) 
            else: 
                x = p_.pop(-1)
                p_.insert(0,x) 
            '''
            ###

            x = p_.pop(0) 
            p_.append(x) 
            for x0,x1 in zip(p.p,p_):
                isomap[x0] = x1 

        #print("XX")
        #print(isomap)
        mg = MicroGraph(deepcopy(self.G)) 
        mg2 = MicroGraph.isotransform_MG(mg,deepcopy(isomap),is_partial_map=True) 
        self.G = mg2.dg 
        self.update_paths_with_isomap(isomap)
        #print("YY")
        #print(isomap)
        return isomap 

    def update_paths_with_isomap(self,isomap): 
        x0 = set(isomap.keys()) | set(isomap.values())

        node_pairs = set(self.path_map.keys())
        for n in node_pairs: 
            q = self.path_map[n] 

            if len(set(q.p).intersection(x0)) > 0:
                del self.path_map[n] 
        return 