class Portfolio:
    def __init__(self):self.positions=[]
    def count(self):return len(self.positions)
    def add(self,p):self.positions.append(p)
