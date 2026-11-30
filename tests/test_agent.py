from app.retriever import CaseIndex
from app.agent import JurisprudenceAgent

def sample_index():
    cases = [
        {"case_id":"A1","title":"Décision sur responsabilité","text":
         "La cour examine la responsabilité contractuelle. Le demandeur invoque un manquement "
         "à ses obligations. La cour rejette le pourvoi au vu des pièces produites."},
        {"case_id":"A2","title":"Décision sur procédure","text":
         "La juridiction statue sur la recevabilité d'un recours et les délais de procédure."}
    ]
    return CaseIndex(cases)

def test_agent_returns_trace_and_stops():
    agent = JurisprudenceAgent(sample_index(), max_iterations=3, top_k=2)
    state = agent.run("Que dit la décision sur la responsabilité contractuelle ?")
    assert state.events
    assert any(e["type"] == "TOOL" for e in state.events)
    assert any(e["type"] == "FINAL" for e in state.events)
    assert len(state.events) < 30

def test_missing_evidence_is_handled():
    agent = JurisprudenceAgent(sample_index(), max_iterations=2, top_k=2)
    state = agent.run("Quelle est la météo sur Mars ?")
    assert state.answer
    assert any(e["type"] == "FINAL" for e in state.events)
