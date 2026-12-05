from graph_models.community import graph_component_size
from graph_models.graph_gen_v2 import * 
import unittest

def GraphGenTypeCSG_sample_D40(prg,partition_size,is_uniform_part,is_dsg,sg2sg_conn_ratios=[0.2,0.25]): 

    num_nodes = 40 
    is_dsg = False 
    edge_conn_range = [0.2,0.3] 
    return GraphGenTypeCSG(num_nodes,partition_size,is_uniform_part,is_dsg,\
        edge_conn_range,sg2sg_conn_ratios,prg)


def verify_every_subgraph_connected(J):
    assert type(J) == GraphGenTypeCSG

    for k,v in J.sg_info_map.items():
        sgraph = MicroGraph(J.G.dg).subgraph_by_nodeset_(v[0]).dg
        assert graph_component_size(sgraph) == 1 

def verify_correct_sg2sg_connectivity(J): 
    assert type(J) == GraphGenTypeCSG

    # verify the first 
    assert len(J.sg_info_map[0][2]) == 0 
    assert len(J.sg_info_map[0][1]) == ceil(len(J.sg_info_map[0][0]) * \
        J.sg2sg_conn_ratios[0])

    for i in range(1,J.psize -1): 
        x0 = len(J.sg_info_map[i][1])
        x1 = ceil(len(J.sg_info_map[i][0]) * \
            J.sg2sg_conn_ratios[0])
        assert x0 == x1, "i= {}, got {}, expected {}".format(i,x0,x1) 

        for n in J.sg_info_map[i][1]: 
            q = J.G.dg[n] - J.sg_info_map[i][0] - J.sg_info_map[i-1][0]
            assert q.issubset(J.sg_info_map[i+1][0]) 

            x2 = ceil(len(J.sg_info_map[i+1][0]) * J.sg2sg_conn_ratios[1])
            assert len(q) == x2, "got {}, expected {}".format(q,x2) 

### lone file test 
"""
py -m tests.test_graph_gen_v2 
"""
###
class GraphGenTypeCSGClass(unittest.TestCase):

    def test__GraphGenTypeCSG__full_run__case_1(self):

        partition_size = 6 
        is_uniform_part = True
        is_dsg = False 
        prg = prg__LCG(6235.54,-6234,3252.6346,547632.1) 
        J = GraphGenTypeCSG_sample_D40(prg,partition_size,is_uniform_part,is_dsg,sg2sg_conn_ratios=[0.2,0.25])

        J.full_run() 

        verify_every_subgraph_connected(J) 
        verify_correct_sg2sg_connectivity(J) 

        assert len(J.sg_info_map) == partition_size
        assert J.prt == [7, 7, 7, 7, 6, 6], "got {}".format(J.prt) 
        return 

    def test__GraphGenTypeCSG__full_run__case_2(self):

        partition_size = 5 
        is_uniform_part = False
        is_dsg = True  
        prg = prg__LCG(6235.54,-6234,3252.6346,547632.1) 
        J = GraphGenTypeCSG_sample_D40(prg,partition_size,is_uniform_part,is_dsg,sg2sg_conn_ratios=[0.2,0.25])

        J.full_run() 

        verify_every_subgraph_connected(J) 
        verify_correct_sg2sg_connectivity(J) 

        assert len(J.sg_info_map) == partition_size
        assert J.prt == [6, 26, 4, 2, 2], "got {}".format(J.prt) 
        return 

if __name__ == '__main__':
    unittest.main()