from abc import ABC,abstractmethod
class BrokerAdapter(ABC):
    @abstractmethod
    def submit(self,order):...
