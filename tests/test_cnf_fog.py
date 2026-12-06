from quant.cnf_fog import * 
import unittest

def verify_correct_fog_subgraphs(F):
    assert type(F) == CNFGraphFog

    while not F.fin_stat: 
        q = len(F.G) 
        next(F) 
        
        if F.fin_stat: 
            continue  

        node_diff = len(F.G) - q 
        assert F.sg_nodesize_range[0] -1 <= node_diff < F.sg_nodesize_range[1] -1 

    S = F.cnf_form()
    S2 = S.split("&")

    for s2 in S2: 
        s3 = s2.split("|") 
        assert F.sg_nodesize_range[0] <= len(s3) < F.sg_nodesize_range[1] 

    return

def CNFGraphFog__sample_37(prg,is_dsg): 
    npath = NodePath.preload([5,16,74,31,22],[1,1,1,1])
    sg_nodesize_range = [3,7] #[40,80]
    edge_conn_range = [0.1,0.2] 

    return CNFGraphFog(npath,is_dsg,sg_nodesize_range,edge_conn_range,prg)


### lone file test 
"""
py -m tests.test_cnf_fog 
"""
###
class CNFGraphFogClass(unittest.TestCase):

    def test__CNFGraphFog__next__case_1(self): 
        prg = prg__LCG(235.54,-234,252.6346,7632.1) 
        is_dsg = True 

        F = CNFGraphFog__sample_37(prg,is_dsg)
        verify_correct_fog_subgraphs(F) 

    def test__CNFGraphFog__next__case_2(self): 
        prg = prg__LCG(235.54,-234,252.6346,7632.1) 
        is_dsg = False 

        F = CNFGraphFog__sample_37(prg,is_dsg)
        verify_correct_fog_subgraphs(F) 

    def test__CNFGraphFog__next__case_3(self): 
        prg = prg__LCG(1235.54,-734,452.6346,9832.1) 
        is_dsg = True 

        F = CNFGraphFog__sample_37(prg,is_dsg)
        verify_correct_fog_subgraphs(F) 

    def test__CNFGraphFog__next__case_4(self): 
        prg = prg__LCG(1235.54,-734,452.6346,9832.1) 
        is_dsg = False 

        F = CNFGraphFog__sample_37(prg,is_dsg)
        verify_correct_fog_subgraphs(F) 

if __name__ == '__main__':
    unittest.main()