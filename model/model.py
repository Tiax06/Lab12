import copy

import networkx as nx
from networkx.classes import non_edges

from database.dao import DAO
from networkx.exception import NetworkXNoPath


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
    def cammino_minimo_con_nx(self, soglia):

        if self.G is None or self.G.number_of_nodes() < 3: #controllo che le condizioni per il grafo del testo siano verificate
            return []


        sottografo = nx.Graph()  #costruisco un sottografo che ha gli archi con peso > soglia
        for nodo1, nodo2, data in self.G.edges(data=True):
            peso = data.get("weight")
            if peso > soglia:
                sottografo.add_edge(nodo1, nodo2, weight=peso)

        miglior_percorso = []
        miglior_costo = None

        nodi = list(sottografo.nodes()) #creo una lista di tutti i nodi del sottografo
        for i in range(len(nodi)): #cerco il cammino minimo tra tutte le coppie di nodi con almeno 2 archi
            for j in range(i + 1, len(nodi)):
                nodo1 = nodi[i]
                nodo2 = nodi[j]

                #se esiste un collegamento(arco) diretto tra il nodo1 e il nodo2, lo elimino
                collegamento = sottografo.has_edge(nodo1, nodo2)
                if collegamento:
                    peso_collegamento = sottografo[nodo1][nodo2]["weight"] #mi salvo il peso tra i due nodi
                    sottografo.remove_edge(nodo1, nodo2)

                try:
                    costo, percorso = nx.single_source_dijkstra(sottografo, source=nodo1, target=nodo2, weight="weight") #metodo con nx
                    if len(percorso) >= 3 and (miglior_costo is None or costo < miglior_costo): #condizione del testo
                        miglior_costo = costo
                        miglior_percorso = percorso
                except nx.NetworkXNoPath:
                    costo, percorso = (0, None)
                finally:
                    if collegamento: #se ho eliminato momentaneamente il peso tra i due nodi perchè erano collegati, lo riaggiungo
                        sottografo.add_edge(nodo1, nodo2, weight=peso_collegamento)

        return miglior_percorso

    def cammino_minimo_ricorsione(self, soglia):

        if self.G is None or self.G.number_of_nodes() < 3: #controllo che le condizioni per il grafo del testo siano verificate
            return []

        self._pesoMigliore = float("inf")
        self._soluzioneMigliore = None

        for nodo_partenza in self.G.nodes():
            parziale = [nodo_partenza]
            self.ricorsione(parziale, soglia)

        return self._soluzioneMigliore


    def ricorsione(self, parziale, soglia):
        #(caso base): caso in cui ho almeno 2 archi (3 nodi)
        if len(parziale) >= 3:
            peso = self.calcolaPeso(parziale) #calcolo la somma dei pesi degli archi presenti finora in parziale
            if peso < self._pesoMigliore: #se il peso corrente è minore del peso migliore
                self._pesoMigliore = peso
                self._soluzioneMigliore = copy.deepcopy(parziale) #salvo una copia del parziale(perchè parziale verrà poi modificato)

        #altrimenti esploro i vicini dell'ultimo magazzino
        ultimo = parziale[-1]
        for vicino in self.G.neighbors(ultimo): #scorre tutti i magazzini collegati direttamente a ultimo
            if vicino not in parziale: #verifico di non analizzare di nuovo un magazzino che ho già visitato
                peso_arco = self.G[ultimo][vicino].get("weight") #prendo il peso tra ultimo e vicino
                if peso_arco > soglia: #condizione del testo
                    parziale.append(vicino) #aggiungo il vicino alla lista del percorso corrente
                    self.ricorsione(parziale, soglia) #chiamo la ricorsione per continuare ad allungare il percorso a partire da vicino
                    parziale.pop() #backtracking(una volta esplorati tutti i percorsi che passano per vicino, tolgo vicino dalla lista per tornare indietro e provare il vicino successivo del ciclo for)

    def calcolaPeso(self, parziale):
        peso_totale = 0
        for i in range(len(parziale) - 1):
            peso_totale = peso_totale + self.G[parziale[i]][parziale[i + 1]]["weight"] #somma il peso dell'arco che collega il nodo i al nodo i+1
        return peso_totale
