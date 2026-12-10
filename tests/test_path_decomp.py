from graph_models.path_decomp import * 
from graph_models.graph_gen import * 
from morebs2.numerical_generator import prg__LCG
import unittest 

def graph_and_prg_sample_PD50():
    # generate the graph 
    is_dsg = False 
    prg = prg__LCG(14.52,53.2,-563.44,3449.65) 

    is_realtime_gen = True 
    vertex_degree = 50 
    edge_connectivity = 0.12 

    G = GraphGen(is_dsg,prg,is_realtime_gen,\
        vertex_degree=vertex_degree,edge_connectivity=edge_connectivity,\
        verbose=False)
    G.full_run() 

    return graph_to_one_component(G.d,prg),prg 

### lone file test 
"""
py -m tests.test_path_decomp
"""
class PathDecompTypeEOClass(unittest.TestCase):

    def test__PathDecompTypeEO__decompose__case_1(self): 

        g,prg = graph_and_prg_sample_PD50() 

        # conduct path decomposition 
        pd = PathDecompTypeEO(g,ascending_order=False,start_node=5,is_bfs=True,\
                prg=prg,verbose=True)
        pd.decompose() 

        top_three = [[5, 15, 18, 9, 41],\
            [5, 15, 18, 32],\
            [5, 21, 44, 45]]

        bottom_three = [[5, 15, 47],\
            [5, 43, 4],\
            [5, 1]]

        for i in range(3): 
            assert pd.path_seq[i].p == top_three[i]  

        for i in range(3): 
            j = len(pd.path_seq) - 3 + i 
            assert pd.path_seq[j].p == bottom_three[i]

        return 

    def test__PathDecompTypeEO__decompose__case_2(self): 

        g,prg = graph_and_prg_sample_PD50() 

        # conduct path decomposition 
        pd = PathDecompTypeEO(g,ascending_order=True,start_node=5,is_bfs=True,\
                prg=prg,verbose=True)
        pd.decompose() 

        top_three = [[5, 15],[5, 19],[5, 43]]

        bottom_three = [[5, 21, 44, 45],[5, 15, 18, 32],\
            [5, 15, 18, 9, 41]] 

        for i in range(3): 
            assert pd.path_seq[i].p == top_three[i]  

        for i in range(3): 
            j = len(pd.path_seq) - 3 + i 
            assert pd.path_seq[j].p == bottom_three[i]
        return 

if __name__ == '__main__':
    unittest.main()