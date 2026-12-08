from graph_models.graph_gen_v2 import * 
from graph_models.path_induction_v2 import * 
from morebs2.numerical_generator import prg_choose_n
import unittest 

def GraphGenTypeCSG__sample_VUN(): 
    num_nodes = 40 
    partition_size = 6 
    is_uniform_part = True #False 
    is_dsg = False 
    edge_conn_range = [0.2,0.3] 
    prg = prg__LCG(6235.54,-6234,3252.6346,547632.1) 

    J = GraphGenTypeCSG(num_nodes,partition_size,is_uniform_part,is_dsg,\
        edge_conn_range,[0.2,0.25],prg)

    while not J.fin_stat:
        next(J) 
    return J 

def PathInductionV2__sample_QER(full_induction:bool): 
    J = GraphGenTypeCSG__sample_VUN() 

    prg = prg__LCG(6235.54,-6234,3252.6346,547632.1) 
    partition_size = 6 

    X = PathInductionV2(dict(),J.G.dg,prg,num_paths_per_pair=3,full_induction=full_induction)

    q = J.sg_info_map[0]
    X.add_subgraph_paths(q[0],3)

    for i in range(1,J.psize): 
        q1 = J.sg_info_map[i][0]
        q0 = J.sg_info_map[i-1][1] 
        q = q1 | q0 

        q0_ = sorted(q0) 
        j = int(prg()) % len(q0_) 
        start_node = q0_[j]

        X.add_subgraph_paths(q,None) 
    return X 

def collect_paths_from_PathInductionV2(P:PathInductionV2,num_pairs,num_paths,prg): 

    nodeseq = sorted(P.G.keys())
    nodeseq_ = deepcopy(nodeseq) 
    D = {} 
    prg_ = prg__single_to_int(prg) 
    for _ in range(num_pairs): 
        if len(nodeseq_) < 2: 
            nodeseq_ = deepcopy(nodeseq) 
        x0,x1 = prg_choose_n(nodeseq_,2,prg_,is_unique_picker=True)
        print("paths b/t {} and {}".format(x0,x1))
        q = P.paths_between_nodes(x0,x1,num_paths,False)
        D[(x0,x1)] = q

    return D 

### lone file test 
"""
py -m tests.test_path_induction_v2
"""
class PathInductionV2Class(unittest.TestCase):

    """
    simple graph case: one path. 

    Shows inability of <PathInductionV2> to induce path 
    when available paths do not connect subgraphs to each 
    other. 
    """
    def test__PathInductionV2__one_path_case_0(self): 
        num_nodes = 15 
        G = generate_graph__path(num_nodes,0,False) 

        # subcase 0: path b/t start and end cannot be induced 
        s0 = 6
        sg0 = {i for i in range(s0)}
        sg1 = {i for i in range(s0,num_nodes)} 

        X = PathInductionV2(dict(),G,None,num_paths_per_pair=3,max_search_size=1000)
        X.add_subgraph_paths(sg0,0)
        X.add_subgraph_paths(sg1,s0)

        q = X.paths_between_nodes(0,14,3)
        assert len(q) == 0 

        # subcase 1: path b/t start and end cannot be induced 
        sg0_ = {i for i in range(s0+1)}

        X2 = PathInductionV2(dict(),G,None,num_paths_per_pair=3,max_search_size=1000)
        X2.add_subgraph_paths(sg0_,0)
        X2.add_subgraph_paths(sg1,s0)

        y0 = 0 
        y1 = num_nodes - 1
        q2 = X2.paths_between_nodes(y0,y1,3)
        assert len(q2) == 1 
        assert does_path_exist(G,q2[0].p)
        assert q2[0].head() == y0 and q2[0].tail() == y1 

    """
    based on graph `G` generated from <GraphGenTypeCSG>. 

    Full induction is set to False. 

    Available paths in <PathInductionV2> connect the 
    subgraphs of `G` to each other. 

    Ensures that target node 37 in last subgraph reachable 
    by source node 3 in first subgraph. 
    """
    def test__PathInductionV2__one_path_case_1(self): 
        X = PathInductionV2__sample_QER(full_induction=False)

        s0,s1 = 3,37 
        P = X.paths_between_nodes(s0,s1,5,True)
        assert len(P) == 5 

        lengths = [] 
        P_ = [] 
        while len(P) > 0:
            p = P.pop(0)  
            assert does_path_exist(X.G,p.p) 
            assert p.head() == s0 and p.tail() == s1 
            lengths.append(len(p))

            assert not p in P_
            P_.append(p)
        assert lengths == [19, 21, 23, 24, 24]

    """
    Case is identical to #1, except full induction is set to 
    True. 

    Available paths in <PathInductionV2> connect the 
    subgraphs of `G` to each other. 

    Ensures that target node 37 in last subgraph reachable 
    by source node 3 in first subgraph. 

    Path lengths differ from #1. 
    """
    def test__PathInductionV2__one_path_case_2(self): 
        X = PathInductionV2__sample_QER(full_induction=True)

        s0,s1 = 3,37 
        P = X.paths_between_nodes(s0,s1,5,True)
        assert len(P) == 5 

        lengths = [] 
        P_ = [] 
        while len(P) > 0:
            p = P.pop(0)  
            assert does_path_exist(X.G,p.p) 
            assert p.head() == s0 and p.tail() == s1 
            lengths.append(len(p))

            assert not p in P_
            P_.append(p)
        assert lengths == [23, 25, 26, 26, 28]

    '''
    Ensures that all target nodes in last subgraph reachable 
    by source nodes in first subgraph. 
    '''
    def test__PathInductionV2__one_path_case_3(self): 
        
        # subcase 1 
        J = GraphGenTypeCSG__sample_VUN()
        partition_size = 6 

        start_nodeset = J.sg_info_map[0][1]
        end_nodeset = J.sg_info_map[partition_size-1][2]

        X = PathInductionV2__sample_QER(full_induction=True)
        F = Counter() 
        for x in start_nodeset:

            for x2 in end_nodeset: 
                P = X.paths_between_nodes(x,x2,5,True)
                F[len(P)] += 1 

        assert dict(F) ==  {5: 2, 3: 2, 0: 1, 4: 1}, "got {}".format(F) 

        # subcase 2: full induction set to False, performs better than case 1
        J2 = GraphGenTypeCSG__sample_VUN()
        X = PathInductionV2__sample_QER(full_induction=False)
        F2 = Counter() 
        for x in start_nodeset:

            for x2 in end_nodeset: 
                P = X.paths_between_nodes(x,x2,5,False) 
                F2[len(P)] += 1 

        assert dict(F2) == {5: 6}, "got {}".format(F2) 

    """
    demonstrates path induction for 190 node pairs. 
    """
    def test__PathInductionV2__one_path_case_4(self):
        J = GraphGenTypeCSG__sample_VUN()
        prg = prg__LCG(543.54,-234,252.6346,7632.1) 

        bdfs = BDFSCache(4,J.G.dg,is_bfs=True,\
            prg=prg,num_paths_per_node=3) 

        bdfs.exec() 
        Q = bdfs.min_paths
        Q = {(4,k):v for k,v in Q.items()} 

        X = PathInductionV2(deepcopy(Q),J.G.dg,None,num_paths_per_pair=3)

        D = collect_paths_from_PathInductionV2(X,200,5,prg) 
        F = Counter([len(v) for v in D.values()]) 
        assert dict(F) == {5: 158, 3: 19, 2: 7, 1: 5, 4: 1}, "got {}".format(F) 

    """
    demonstrates path induction for 185 node pairs. 
    """
    def test__PathInductionV2__one_path_case_5(self):
        prg = prg__LCG(543.54,-234,252.6346,7632.1) 

        J = GraphGenTypeCSG__sample_VUN()
        X = PathInductionV2__sample_QER(full_induction=False)

        D = collect_paths_from_PathInductionV2(X,200,5,prg) 
        F = Counter([len(v) for v in D.values()]) 
        assert dict(F) ==  {5: 114, 0: 26, 1: 16, 3: 14, 4: 8, 2: 7}, "got {}".format(F) 

if __name__ == '__main__':
    unittest.main()