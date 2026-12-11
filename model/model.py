import networkx as nx
from networkx.classes import non_edges

from database.dao import DAO


class Model:
    def __init__(self):
        """Definire le strutture dati utili"""
        # TODO
        self.G = nx.Graph()

    def build_weighted_graph(self, year: int):
        """
        Costruisce il grafo pesato dei magazzini considerando solo le rotte con campo `anno` <= year passato
        come argomento.
        Il peso del grafo è dato dal prodotto "distanza * fattore_strada"
        """
        # TODO
        magazzini = DAO.get_magazzini()  # importo i magazzini dal DAO (dizionario di oggetti)
        rotte = DAO.get_rotte()  # importo le rotte dal DAO (dizionario di oggetti)
        fattore_strada = {"autostrada" : 1, "statale" : 1.5 , "sterrata" : 2}

        grafo = nx.Graph()  # creo un grafo vuoto

        for id_rotta, rotta in rotte.items():  # itero sulle singole rotte
            if rotta.anno <= year:  # condizione del testo (se l'anno è minore dell'anno selezionato)
                magazzino1 = magazzini.get(
                    rotta.id_magazzino1)  # mi trova il valore del magazzino1 dentro il dizionario deli magazzini
                magazzino2 = magazzini.get(
                    rotta.id_magazzino2)  # mi trova il valore del magazzino2 dentro il dizionario deli magazzini

                if magazzino1 is not None and magazzino2 is not None:
                    grafo.add_node(magazzino1)  # aggiungo il nodo magazzino1
                    grafo.add_node(magazzino2)  # aggiungo il nodo magazzino2
                    grafo.add_edge(magazzino1,
                                   magazzino2,
                                   id=id_rotta,
                                   distanza=rotta.distanza,
                                   tipo_strada=rotta.tipo_strada,
                                   durata=rotta.durata,
                                   anno=rotta.anno,
                                   weight = float(rotta.distanza) * fattore_strada[rotta.tipo_strada],
                                   )  # aggiungo l'arco pesato tra magazzino1 e magazzino2

        self.G = grafo

    def get_edges_weight_min_max(self):
        """
        Restituisce min e max peso degli archi nel grafo
        :return: il peso minimo degli archi nel grafo
        :return: il peso massimo degli archi nel grafo
        """
        # TODO
        peso_max = None
        peso_min = None

        for nodo1, nodo2, rotta in self.G.edges(data=True):
            if "weight" in rotta:
                peso = rotta["weight"]
                if peso_min is None or peso < peso_min:
                    peso_min = peso
                if peso_max is None or peso > peso_max:
                    peso_max = peso

        return peso_min, peso_max

    def count_edges_by_threshold(self, soglia):
        """
        Conta il numero di archi con peso < soglia e > soglia
        :param soglia: soglia da considerare nel conteggio degli archi
        :return minori: archi con peso < soglia
        :return maggiori: archi con peso > soglia
        """
        # TODO
        minori = 0
        maggiori = 0

        for nodo1, nodo2, rotta in self.G.edges(data=True):
            if "weight" in rotta:
                peso = rotta["weight"]
                if peso < soglia:
                    minori  = minori + 1
                elif peso > soglia:
                    maggiori = maggiori + 1

        return minori, maggiori

    """Implementare la parte di ricerca del cammino minimo"""
    # TODO
