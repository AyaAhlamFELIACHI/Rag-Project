from dataclasses import dataclass, field
from .llm import answer_from_evidence

@dataclass
class AgentState:
    query: str
    events: list[dict] = field(default_factory=list)
    results: list[dict] = field(default_factory=list)
    selected_case_id: str | None = None
    passages: list[dict] = field(default_factory=list)
    answer: str = ""
    verified: bool = False
    iterations: int = 0

class JurisprudenceAgent:
    def __init__(self, index, max_iterations=5, top_k=5):
        self.index = index
        self.max_iterations = max_iterations
        self.top_k = top_k

    def log(self, state, kind, message, **details):
        state.events.append({"step": len(state.events)+1, "type": kind,
                             "message": message, "details": details})

    def run(self, question: str) -> AgentState:
        state = AgentState(query=question)
        self.log(state, "DECISION", "Une preuve documentaire est nécessaire ; recherche dans le corpus.")
        search_query = question
        while state.iterations < self.max_iterations:
            state.iterations += 1
            try:
                results = self.index.search_cases(search_query, self.top_k)
                state.results = results
                self.log(state, "TOOL", "search_cases", query=search_query, k=self.top_k)
                self.log(state, "OBSERVATION", f"{len(results)} affaire(s) retrouvée(s).",
                         cases=[r["case_id"] for r in results])
                if not results or results[0]["score"] <= 0:
                    self.log(state, "CHECK", "Aucune preuve pertinente détectée.")
                    break
                state.selected_case_id = results[0]["case_id"]
                case = self.index.read_case(state.selected_case_id)
                self.log(state, "TOOL", "read_case", case_id=state.selected_case_id)
                self.log(state, "OBSERVATION", f"Affaire lue : {case['title']}.")
                state.passages = self.index.search_passages(question, state.selected_case_id, k=4)
                enough = bool(state.passages) and state.passages[0]["score"] > 0
                # A second query variation is attempted once if the first evidence is weak.
                if not enough and state.iterations < self.max_iterations:
                    self.log(state, "CHECK", "Preuves insuffisantes ; reformulation de la recherche.")
                    search_query = question + " décision faits procédure motifs"
                    continue
                state.verified = enough and all(p.get("text") for p in state.passages)
                self.log(state, "CHECK", "Preuves suffisantes : oui." if state.verified
                         else "Preuves suffisantes : non.")
                if state.verified:
                    state.answer = answer_from_evidence(question, state.passages)
                    self.log(state, "FINAL", "Réponse produite à partir des passages retrouvés.",
                             source_type="corpus TP2", source_case=state.selected_case_id)
                    return state
                break
            except Exception as exc:
                self.log(state, "ERROR", f"Erreur contrôlée de l'outil : {type(exc).__name__}: {exc}")
                break
        state.answer = ("Je ne peux pas fournir une réponse suffisamment étayée à partir du corpus "
                        "après les recherches effectuées. Il faut préciser la question ou consulter "
                        "une source juridique complémentaire.")
        self.log(state, "FINAL", "Arrêt contrôlé : limite d'itérations atteinte ou preuves insuffisantes.")
        return state
