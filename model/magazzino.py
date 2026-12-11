from dataclasses import dataclass

#creo la classe Magazzino
@dataclass
class Magazzino:
    id : int
    nome : str
    citta : str
    superficie : int
    capienza : int
    attivo : int

    def __eq__(self, other):
        return isinstance(other, Magazzino) and self.id == other.id

    def __str__(self):
        return f"il magazzino {self.id} si trova a {self.citta}"

    def __repr__(self):
        return f" magazzino: {self.id}"

    def __hash__(self):
        return hash(self.id)