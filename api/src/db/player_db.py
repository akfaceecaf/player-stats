from abc import ABC, abstractmethod


class PlayerDB(ABC):
    @abstractmethod
    def query(self, player_id, table):
        pass

    @abstractmethod
    def write(self, data, table):
        pass
