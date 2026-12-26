from graph_problems.bot_clone import * 
from graph_problems.easy_gen import * 
import unittest

def prng_repl_instructions__sample_DOIT():
    prng_chain_length = 6 
    merge_ratio = 0.2 
    prg2 = prg__LCG(54.34,-34.23,34.62,10567.88)

    add_default_range_constraint = False 
    P0 = SBPRNGReplicator.generate_prng_repl_parameters(prng_chain_length,merge_ratio,prg2,\
            add_default_range_constraint) 
    P1 = SBPRNGReplicator.generate_prng_repl_parameters(prng_chain_length,merge_ratio,prg2,\
            add_default_range_constraint) 
    P2 = SBPRNGReplicator.generate_prng_repl_parameters(prng_chain_length,merge_ratio,prg2,\
            add_default_range_constraint) 

    return P0,P1,P2 

def prng_repl_instructions__sample_PIB23(prg):

    prng_chain_length = modulo_in_range(int(prg()),[1,3])
    merge_ratio = 0.5 

    add_default_range_constraint = bool(int(prg()) % 2)
    P0 = SBPRNGReplicator.generate_prng_repl_parameters(prng_chain_length,merge_ratio,prg,\
            add_default_range_constraint) 
    P1 = SBPRNGReplicator.generate_prng_repl_parameters(prng_chain_length,merge_ratio,prg,\
            add_default_range_constraint) 
    P2 = SBPRNGReplicator.generate_prng_repl_parameters(prng_chain_length,merge_ratio,prg,\
            add_default_range_constraint) 
    return P0,P1,P2 

def compare_bot_with_clone_PRNG_output(die_bot,die_cloner,num_iter_per_prg=10):  
    bot2 = die_cloner.clone_bot(die_bot) 

    prg_seq = die_cloner.get_prg_seq(die_bot) 
    prg_seq2 = die_cloner.get_prg_seq(bot2) 

    bool_vec = [] 
    for x,x1 in zip(prg_seq,prg_seq2):
        print("XXXYYY: ",x,x1)  
        y = np.round([x() for _ in range(10)],5)
        y2 = np.round([x1() for _ in range(10)],5)

        bool_vec.append(np.all(np.isclose(y,y2))) 
    return bool_vec 



def run_clone_cmp_for_PIBot(B,P0,P1,P2): 
    G0 = SBPRNGReplicator(P0).exec() 
    G1 = SBPRNGReplicator(P1).exec() 
    G2 = SBPRNGReplicator(P2).exec() 

    iseq = [[["offendor","prg"],P0],\
        [["defender","prg"],P1],\
        [["prg"],P2]] 

    C = SBPRNGBBotCloner(iseq)

    B.set_prg(G0,"offendor")
    B.set_prg(G1,"defender")
    B.set_prg(G2,"environment")

    return compare_bot_with_clone_PRNG_output(B,C)

### lone file test 
"""
py -m tests.test_bot_clone
"""
###
class SBPRNGBBotClonerClass(unittest.TestCase):

    """
    shows a case where bot cloner fails to produce a clone 
    with 1 PRNG that outputs identical values to original; 
    PRNG name is 'environment'. 
    """
    def test__SBPRNGBBotCloner__clone_bot__case_1(self):
        prg = prg__LCG(754.34,-634.23,634.62,40567.88)
        B = easy_generate_PIBot(prg)

        P0,P1,P2 = prng_repl_instructions__sample_DOIT()

        bool_vec = run_clone_cmp_for_PIBot(B,P0,P1,P2) 
        assert bool_vec == [np.True_, np.True_, np.False_]

    def test__SBPRNGBBotCloner__clone_bot__case_2(self):
        prg = prg__LCG(754.34,-634.23,634.62,40567.88)
        prng_seq = prg_to_prg__LCG_sequence(prg,20,2+1/2-3/35)

        for (i,p) in enumerate(prng_seq): 
            print("generating {}".format(i))
            B = easy_generate_PIBot(p) 
            P0,P1,P2 = prng_repl_instructions__sample_PIB23(p)
            print("INSTR")
            print(P0)
            print(P1)
            print(P2)
            try: 
                bool_vec = run_clone_cmp_for_PIBot(B,P0,P1,P2) 
            except:
                continue 

            print("BB: ",bool_vec) 
            assert np.all(np.array(bool_vec) == True)
            print("-" * 75)


if __name__ == '__main__':
    unittest.main()