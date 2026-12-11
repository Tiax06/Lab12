from dataclasses import dataclass

#creo la classe Rotta
@dataclass
class Rotta:
    id : int
    id_magazzino1 : int
    id_magazzino2 : int
    distanza : float
    tipo_strada : str
    durata : float
    anno : int

    def __eq__(self, other):
        return isinstance(other, Rotta) and self.id == other.id

    def __str__(self):
        return f"la rotta {self.id} va da {self.id_magazzino1} a {self.id_magazzino2}"

    def __repr__(self):
        return f"rotta: {self.id}"

    def __hash__(self):
        return hash(self.id)