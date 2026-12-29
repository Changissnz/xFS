from graph_models.tree_op import * 
from graph_models.tree_gen import * 
from morebs2.numerical_generator import prg__LCG
from graph_models.graph_gen import * 
import unittest

def tree_sample_SPACE(is_dsg:bool):

    prg = prg__LCG(374.52,-653.2,-1563.44,5449.65) 

    T = TreeGen(starting_nodeset = {0},is_dsg=is_dsg,prg=prg,\
        branching_range=DEFAULT_TREE_BRANCHING_RANGE,growth_type="distributed")
    for _ in range(8): next(T)
    return T.d 

def graph_sample_NOTTREE():

    prg = prg__LCG(374.52,-653.2,-1563.44,5449.65) 

    is_dsg = False
    vertex_degree = 25 
    is_realtime_gen = True 
    edge_connectivity = 0.2 

    gx = GraphGen(is_dsg,prg,is_realtime_gen,\
        vertex_degree,edge_connectivity,verbose=False)

    gx.full_run() 
    g = gx.d
    return graph_to_one_component(g,prg)  

### lone file test 
"""
py -m tests.test_tree_op 
"""
###
class TreeOperatorClass(unittest.TestCase):

    def test__TreeOperator__init__case_1(self):
        G = graph_sample_NOTTREE() 

        # case: no full verification. <TreeOperator> does not 
        #       determine the input graph is not a tree.         
        fully_verify_graph = False   
        root_node = None 
        t_op = TreeOperator(G,fully_verify_graph,root_node=None,\
            edge_cost_function=DEFAULT_EDGE_COST_FUNCTION_2)

        # case: full verification determines `G` is not a tree. 
        fully_verify_graph = True 
        try:
            t_op = TreeOperator(G,fully_verify_graph,root_node=None,\
                edge_cost_function=DEFAULT_EDGE_COST_FUNCTION_2)
            assert False 
        except:
            pass 

    """
    checks that <TreeOperator> can find existing paths between nodes.
    """ 
    def test__TreeOperator__path_between_nodes__case_1(self):
        G = tree_sample_SPACE(is_dsg=True)
        fully_verify_graph = True 
        root_node = None 

        t_op = TreeOperator(G,fully_verify_graph,root_node=None,\
            edge_cost_function=DEFAULT_EDGE_COST_FUNCTION_2)

        P = t_op.path_between_nodes(0,24)
        assert does_path_exist(t_op.G,P.p)
        assert len(t_op.path_map) == 4 

        P2 = t_op.path_between_nodes(2,26)
        assert does_path_exist(t_op.G,P2.p)
        assert len(t_op.path_map) == 6

        P3 = t_op.path_between_nodes(3,19)
        assert does_path_exist(t_op.G,P3.p)
        assert len(t_op.path_map) == 9 

        P4 = t_op.path_between_nodes(12,28)
        assert type(P4) == type(None) 
        assert len(t_op.path_map) == 9 
        return 

    """
    checks that <TreeOperator> can find existing paths between nodes.
    """ 
    def test__TreeOperator__path_between_nodes__case_2(self):
        G = tree_sample_SPACE(is_dsg=False)

        fully_verify_graph = True  
        root_node = None 
        t_op = TreeOperator(G,fully_verify_graph,root_node=None,\
            edge_cost_function=DEFAULT_EDGE_COST_FUNCTION_2)

        P = t_op.path_between_nodes(0,24)
        assert does_path_exist(t_op.G,P.p)

        P2 = t_op.path_between_nodes(24,0)
        assert does_path_exist(t_op.G,P2.p)

        P3 = t_op.path_between_nodes(3,19)
        assert does_path_exist(t_op.G,P3.p)

        P4 = t_op.path_between_nodes(19,3)
        assert does_path_exist(t_op.G,P4.p)

        P5 = t_op.path_between_nodes(12,28)
        assert does_path_exist(t_op.G,P5.p)

        P6 = t_op.path_between_nodes(12,28)
        assert does_path_exist(t_op.G,P6.p)
        assert len(t_op.path_map) == 20 

    def test__TreeOperator__path_between_nodes__case_3(self):
        G = tree_sample_SPACE(is_dsg=True)
        fully_verify_graph = True 
        root_node = None 

        t_op = TreeOperator(G,fully_verify_graph,root_node=None,\
            edge_cost_function=DEFAULT_EDGE_COST_FUNCTION_2)

        x0 = [0,1,2,3,4,5]
        x1 = [11,15,17,25] 

        lseq = [] 
        for x0_ in x0: 
            for x1_ in x1: 
                t_op.path_between_nodes(x0_,x1_) 
                l = len(t_op.path_map) 
                lseq.append(l) 
        assert lseq == [2, 4, 5, 7, 7, 7, 7, 7, 8, 10, 11, \
            13, 13, 13, 13, 13, 13, 13, 13, 13, 13, 13, 13, 13]

        t_op.swap_nodes(0,24,0) 

        l = len(t_op.path_map)
        assert l == 6  

    def test__TreeOperator__swap_nodes__case_1(self):
        G = tree_sample_SPACE(is_dsg=True)

        fully_verify_graph = True  
        root_node = None 
        t_op = TreeOperator(G,fully_verify_graph,root_node=None,\
            edge_cost_function=DEFAULT_EDGE_COST_FUNCTION_2)

        p0 = t_op.path_between_nodes(2,26)
        assert type(p0) != type(None) 

        q = t_op.swap_nodes(2,26,1)
        assert q == {2: 11, 11: 26, 26: 2}, "got {}".format(q) 

        p1 = t_op.path_between_nodes(2,26)
        assert type(p1) == type(None) 

        p2 = t_op.path_between_nodes(26,2)
        assert does_path_exist(t_op.G,p2.p) 

    def test__TreeOperator__swap_nodes__case_2(self):
        G = tree_sample_SPACE(is_dsg=True)

        fully_verify_graph = True  
        root_node = None 
        t_op = TreeOperator(G,fully_verify_graph,root_node=None,\
            edge_cost_function=DEFAULT_EDGE_COST_FUNCTION_2)

        p0 = t_op.path_between_nodes(2,26)
        assert does_path_exist(t_op.G,p0.p) 

        q = t_op.swap_nodes(2,26,0)
        assert q == {2: 26, 26: 2}, "got {}".format(q) 

        p1 = t_op.path_between_nodes(2,26)
        assert type(p1) == type(None) 

        p2 = t_op.path_between_nodes(26,2)
        assert does_path_exist(t_op.G,p2.p) 

    def test__TreeOperator__swap_nodes__case_3(self):
        G = tree_sample_SPACE(is_dsg=False)

        fully_verify_graph = True  
        root_node = None 
        t_op = TreeOperator(G,fully_verify_graph,root_node=None,\
            edge_cost_function=DEFAULT_EDGE_COST_FUNCTION_2)

        p0 = t_op.path_between_nodes(2,26)
        assert does_path_exist(t_op.G,p0.p)

        l0 = len(t_op.path_map)

        q = t_op.swap_nodes(2,26,0)
        assert q == {2: 26, 26: 2}, "got {}".format(q) 

        l1 = len(t_op.path_map)
        assert l0 == 4 == l1 + 4 

        p1 = t_op.path_between_nodes(2,26)
        assert does_path_exist(t_op.G,p1.p)

        p2 = t_op.path_between_nodes(26,2)
        assert does_path_exist(t_op.G,p2.p) 


if __name__ == '__main__':
    unittest.main()