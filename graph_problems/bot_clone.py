from seqbuild.face.prng_repl import * 

"""
(S)eq(B)uild (P)seudo-(R)andom (N)umber (G)enerator (B)ased Bot Cloner. 

Is able to clone a PRNG-based "bot". 

A PRNG-based "bot" has this abstract definition in this Python program: a Python 
class that operates with the use of 1+ PRNGs. 

Class is designed to deal with "uncopiable" PRNGs. Acceptable PRNGs are those from 
the <seqbuild> Python library. However, there are examples of PRNGs that are still 
not replicable. See the corresponding test file for more information. 

NOTE: 
See the comments for the <seqbuild> class, <SBPRNGReplicator>, for more information 
on how this bot replicates PRNGs. The Github link for this class is at 
https://github.com/Changissnz/seqbuild/blob/main/face/prng_repl.py . 

"""
class SBPRNGBBotCloner:

    def __init__(self,prng_repl_instr_seq): 
        # [0] list of strings, specifying the __getattr__ access path to PRNG 
        # [1] Seqbuild PRNG replication instructions, one of the following: 
        #   [-] four real numbers (LCG),
        #   [-] vector of merge operators ('+','-','/','*','%'), accompanied by a 
        #       1 (forward) or -1 (backward) at the end that specifies the direction 
        #       of merging the present generators in the current chain.  
        #   [-] name of Seqbuild generator. For list of names, see 
        #       section<PRNG Categories in Comm Lang> in the 
        #       README.md of the <seqbuild> project. The Github link for the 
        #       <seqbuild> project is 
        #           https://github.com/Changissnz/seqbuild . 
        self.prng_repl_instr_seq = prng_repl_instr_seq
        return

    def clone_bot(self,die_bot): 
        q = deepcopy(die_bot) 

        for x in self.prng_repl_instr_seq:
            self.set_prg_for_bot(x[0],x[1],q) 
        return q  

    def set_prg_for_bot(self,prg_gettr_seq,repl_instr,die_bot): 

        R = SBPRNGReplicator(repl_instr)
        prg = R.exec() 

        l = len(prg_gettr_seq) 
        x = die_bot 
        for i in range(l - 1): 
            n = prg_gettr_seq[i]
            x = getattr(x,n)

        n = prg_gettr_seq[-1]
        setattr(x,n,prg)
        return

    def get_prg_seq(self,die_bot): 
        prg_seq = [] 
        for x in self.prng_repl_instr_seq:
            x_ = x[0] 
            prg_seq.append(self.get_prg(x_,die_bot))
        return prg_seq 

    def get_prg(self,prg_gettr_seq,die_bot): 
        x = die_bot 
        l = len(prg_gettr_seq)
        for i in range(l - 1): 
            n = prg_gettr_seq[i]
            x = getattr(x,n)

        n = prg_gettr_seq[-1]
        return getattr(x,n)

    @staticmethod
    def clone(die_bot,prng_repl_instr_seq):
        bc = SBPRNGBBotCloner(prng_repl_instr_seq)
        return bc.clone_bot(q) 