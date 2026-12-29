from collections import defaultdict,deque 
from copy import deepcopy
import numpy as np 
from morebs2.numerical_generator import prg_seqsort,prg__single_to_int
from morebs2.graph_basics import is_graph_path,endpoints_of_path

DEFAULT_EDGE_COST_FUNCTION = lambda u,v,c: 1
DEFAULT_EDGE_COST_FUNCTION_2 = lambda u,v:1 if u != v else 0
CUMULATIVE_EDGE_COST_FUNCTION = lambda u,v,c: 1 + c  
CUMULATIVE_PATH_COST_FUNC = lambda x: len(x) 

def DEFAULT_PRNG_TO_NEXTNODE_PRIORITY_FUNCTION__BFS(prg): 

    def f(reference,q): 
        q = sorted(q) 
        return prg_seqsort(q,prg__single_to_int(prg)) 
    
    return f 

def DEFAULT_PRNG_TO_NEXTNODE_PRIORITY_FUNCTION__DFS(prg): 

    def f(reference,q): 
        q = sorted(q) 
        i = int(prg()) % len(q) 
        return q[i]  
    
    return f

class NodePath:

    def __init__(self,start_node):
        self.p = [start_node]
        self.pweights = []
        self.index = 0 

    def adjust_weights(self,fx): 
        pw = [] 
        for i in range(len(self.p) -1): 
            u,v = self.p[i],self.p[i+1] 
            pw.append(fx(u,v)) 
        return NodePath.preload(deepcopy(self.p),pw) 

    @staticmethod
    def preload(p,pw):
        if len(p) == 0: 
            assert len(pw) == 0 
            npath = NodePath('void')
            npath.p.clear()
            return npath

        assert len(p) == len(pw) + 1
        npath = NodePath("void")
        npath.p = p
        npath.pweights = pw 
        return npath 

    @staticmethod 
    def from_graph(g:defaultdict,is_dsg:bool,head_node=None,\
        edge_cost_function=DEFAULT_EDGE_COST_FUNCTION_2): 

        e0,e1 = endpoints_of_path(g,is_dsg)
        assert type(e0) != type(None) 

        if type(head_node) != type(None):
            if is_dsg: 
                assert head_node == e0 
            else: 
                assert head_node == e0 or head_node == e1 
        else: 
            head_node = e0 

        n = NodePath(head_node) 
        current_node = head_node 
        done = {head_node} 

        while True: 
            neighbors = g[current_node] - done 
            if len(neighbors) == 0: break 

            n2 = neighbors.pop() 
            n.append(n2,edge_cost_function(current_node,n2)) 

            current_node = n2 
            done |= {n2} 
        return n 

    @staticmethod 
    def nodepath_set_to_graph(nodepath_set,is_dsg:bool=False): 

        D = defaultdict(set) 

        for npath in nodepath_set:
            assert type(npath) == NodePath 
            X = npath.p
            if X[0] not in D: D[X[0]] = set() 
            for i in range(len(X) - 1): 
                x0,x1 = X[i],X[i+1]
                D[x0] |= {x1} 

                if not is_dsg: 
                    D[x1] |= {x0} 
        return D

    def __getitem__(self,i):
        if isinstance(i, slice): 
            return self.p.__getitem__(i)    

        if type(i) in {list,np.ndarray}:
            qx = []
            for i_ in i:
                qx.append(self.__getitem__(i_))
            return qx 

        assert i < len(self) 
        return self.p[i]  

    def __iter__(self):
        self.index = 0
        return self

    def __next__(self):
        if self.index < len(self.p):
            x = self.p[self.index]
            self.index += 1
            return x
        raise StopIteration 

    def __len__(self):
        return len(self.p)

    def __str__(self):
        s1 = str(self.p) + "\n" + str(self.pweights)
        return s1 

    def __add__(self,nw):
        assert len(nw) == 2 and type(nw) == tuple 
        q = deepcopy(self)
        q.append(nw[0],nw[1])
        return q 

    def __eq__(self,npath):
        assert type(npath) == NodePath
        stat1 = self.p == npath.p
        stat2 = self.pweights == npath.pweights
        return stat1 and stat2 

    def add_path(self,p): 
        if len(p) == 0: 
            return 
            
        if len(self) == 0: 
            self.p = p.p 
            self.pweights = p.pweights
            return 

        assert self.tail() == p.head() 
        self.p.extend(p.p[1:]) 
        self.pweights.extend(p.pweights) 

    def add_path_v2(self,p,connector_weight=1): 
        if len(p) == 0: return 

        if len(self) == 0: 
            self.p = p.p 
            self.pweights = p.pweights
            return 

        self.p.extend(p.p) 
        self.pweights.append(connector_weight)
        self.pweights.extend(p.pweights)
        return 


    def head(self):
        return self.p[0] 

    def tail(self):
        return self.p[-1]

    def append(self,node,weight):
        self.p.append(node)
        self.pweights.append(weight)
    
    def prepend(self,node,weight): 
        self.p.insert(0,node) 
        self.pweights.insert(0,weight) 

    def invert(self):
        npath = NodePath("void")
        npath.p = self.p[::-1]
        npath.pweights = self.pweights[::-1]
        return npath 

    def cost(self,cost_func=sum):
        return cost_func(self.pweights) 

    def first_occurrence(self,node): 
        if node not in self.p: return None 
        return self.p.index(node) 

    def subpath(self,start_index,end_index):
        assert 0 <= start_index < end_index <= len(self) 
        px = deepcopy(self.p[start_index:end_index])
        pw_ = deepcopy(self.pweights[start_index:end_index-1]) 
        return NodePath.preload(px,pw_) 

    def head_subpath(self,index,include_first:bool=True): 
        assert 0 <= index < len(self.p) 

        if include_first: 
            index += 1 
        
        p_ = self.p[:index]
        if index - 1 < 0: 
            pw_ = [] 
        else: 
            pw_ = self.pweights[:index -1]

        return NodePath.preload(p_,pw_) 

    def tail_subpath(self,index,include_first:bool=True):
        assert 0 <= index < len(self.p) 
        
        if not include_first: 
            index += 1 

        p_ = self.p[index:]
        pw_ = self.pweights[index:]

        return NodePath.preload(p_,pw_) 

    # NOTE: somewhat duplicate code from method<nodepath_set_to_graph>. 
    def to_graph(self,is_dsg:bool):  
        q = defaultdict(set) 
        q[self.p[0]] = set() 
        q[self.p[-1]] = set() 
        for i in range(0,len(self.p) - 1): 
            p0,p1 = self.p[i],self.p[i+1] 
            q[p0] |= {p1} 
            if not is_dsg: 
                q[p1] |= {p0} 
        return q 

#--------------------------------------------------------------------------

def path_map_to_e2s_format(min_paths,is_path_list:bool,reverse_paths:bool): 

    D = dict() 

    for t,ps in min_paths.items(): 
        if len(ps) == 0: continue 

        ps_ = ps 
        if reverse_paths:
            ps_ = [p_.invert() for p_ in ps_]

        q = ps_ if is_path_list else ps_[0]

        h,t2 = ps_[0].head(),ps_[0].tail()
        D[(h,t2)] = q 
    return D


# NOTE: there are some features not yet implemented, such as 
#           parameter<cost_func> for function<store_minpaths>. 
"""
parent class for DFSCache and BFSCache 
"""
class XFSCache: 

    def __init__(self,start_node,d:defaultdict,\
        edge_cost_function=DEFAULT_EDGE_COST_FUNCTION,
        nextnode_priority_function=None,no_duplicate_touch_nodes:bool=False):
        assert type(d) == defaultdict 
        self.start_node = start_node
        self.d = d
        self.ecf = edge_cost_function
        self.nnpf = nextnode_priority_function
        self.no_duplicate_touch_nodes = no_duplicate_touch_nodes
        self.reference = None
        self.reference_varcache = deque() 

        # record-keeping vars
        ## vertex -> nodes travelled
        self.ref_neighbors_travelled = defaultdict(set) 

        ## vertex -> previous vertex -> score 
        self.costfrom_table = defaultdict(defaultdict)

        # used to keep track of previous move
        self.previous_edges = [] 

        # target node -> list of paths
        self.min_paths = defaultdict(list)
        self.init_cache() 
        self.touched_nodes = set([self.reference]) 
        self.fin_stat = False 

    """
    return:
    - a dict of the format, 
        (`start_node`,target node) -> first path from `min_paths[target node]`
    """
    def path_map_to_e2s_format(self,is_path_list:bool=False): 
        return path_map_to_e2s_format(self.min_paths,is_path_list,reverse_paths=True) 

    def init_cache(self):
        self.reference = deepcopy(self.start_node)
        self.costfrom_table[self.reference][self.reference] = 0 
        return

    def exec(self):
        while self.move_one(): 
            continue 
        return 

    def move_one(self):
        return 

    """
    return:
    - finished? 
    """
    def check_for_expired_reference(self): 
        if type(self.reference) == type(None):
            return 

        if self.reference not in self.d: 
            if len(self.reference_varcache) == 0: 
                self.fin_stat = True 
                return True  

            self.reference = self.reference_varcache.popleft()
        return False 

    def costs_to_node(self,node):
        d = defaultdict(int)

        for k,v in self.costfrom_table.items():
            if node in v:
                d[k] = v[node]
        return d

    def invert_costtable(self):
        q = defaultdict(defaultdict)

        for k,v in self.costfrom_table.items():
            for k2,v2 in v.items():
                q[k2][k] = v2
        return q

    def fetch_edge_cost(self,ref,q):
        pcs = list(self.costs_to_node(ref).values())
        prev_cost = min(pcs) if len(pcs) > 0 else 0
        return self.ecf(ref,q,prev_cost)

    """
    backtracing uses BFS algorithm;
    no loops! 
    """
    def paths_to_head(self,node,num_paths=float('inf')):
        paths = [NodePath(node)]
        
        cft_copy = self.invert_costtable() 
        results = [] 
        while len(paths) > 0 and len(results) < num_paths:
            p = paths.pop(0)
            t = p.tail()
            q = cft_copy[t]

            # check to see if path is result
            stat1 = p.tail() == self.start_node          
            if stat1:
                results.append(p)
                continue
    
            pq = list(set(q.keys()) - set(p.p))
            pq = sorted(pq,key=lambda x: q[x])#[::-1]
            for k in pq:
                v = q[k] 
                p2 = p + (k,v)
                paths.insert(0,p2)
        return results 

    # NOTE: `cost_func`not fully implemented yet. 
    def store_minpaths(self,ns=None,num_paths=1,cost_func=sum,prg=None):
        if type(ns) == type(None):
            ns = set(self.ref_neighbors_travelled.keys())
        
        if type(prg) != type(None): 
            ns = prg_seqsort(sorted(ns),prg__single_to_int(prg)) 

        for k in ns:
            paths = self.paths_to_head(k,num_paths)
            sorted_paths = sorted(paths,key=lambda p: p.cost(cost_func))
            self.min_paths[k] = sorted_paths
        return

    """
    return:
    - set, nodes that have shortest path of `d` to `start_node`
    """
    def nodeset_of_distance_d(self,d,cost_func=sum):
        assert d > 0 and type(d) == int
        nsd = set() 
        for k,v in self.min_paths.items():
            c = v[0].cost(cost_func)
            if c == d: nsd = nsd | {k}
        return nsd

    def remove_nodeset_from_refvarcache(self,nodeset): 
        i = 0 
        while i < len(self.reference_varcache):
            if self.reference_varcache[i] in nodeset:
                del self.reference_varcache[i]
            else:
                i += 1 

        if self.reference in nodeset: 
            self.reference = None 

        if len(self.reference_varcache) > 0:
            self.reference = self.reference_varcache.popleft()

    def filter_no_duplicate_touch_nodes(self,q): 
        if not self.no_duplicate_touch_nodes: 
            return q 
        return [q_ for q_ in q if q_ not in self.touched_nodes] 