import random
class PaperBroker:
    def __init__(self,rejection_probability=0,seed=7):self.r=random.Random(seed);self.p=rejection_probability
    def submit(self,order):
        if self.r.random()<self.p:return {"status":"rejected","reason":"simulated_rejection"}
        return {"status":"filled","order":order}
