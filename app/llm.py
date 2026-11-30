import requests
from .config import OLLAMA_BASE_URL, OLLAMA_MODEL

def generate(prompt: str) -> str | None:
    try:
        response = requests.post(
            f"{OLLAMA_BASE_URL}/api/generate",
            json={"model": OLLAMA_MODEL, "prompt": prompt, "stream": False},
            timeout=90,
        )
        response.raise_for_status()
        return response.json().get("response", "").strip()
    except Exception:
        return None

def answer_from_evidence(question: str, passages: list[dict]) -> str:
    if not passages:
        return "Je ne peux pas répondre de manière fiable : aucun passage pertinent n'a été retrouvé dans le corpus."
    context = "\n\n".join(
        f"[Source {i+1} | affaire {p['case_id']} | passage {p['chunk_id']}]\n{p['text']}"
        for i, p in enumerate(passages)
    )
    prompt = f"""Tu es un assistant d'analyse de jurisprudence. Réponds en français.
Utilise exclusivement les passages ci-dessous. N'ajoute aucun fait, date, article ou conclusion
qui n'y figure pas. Si l'information manque, dis-le explicitement. Cite les sources sous la forme
[Affaire ID, passage N].

QUESTION : {question}

PASSAGES :
{context}

RÉPONSE :"""
    generated = generate(prompt)
    if generated:
        return generated
    # Safe fallback: quote the most relevant retrieved evidence rather than inventing an answer.
    p = passages[0]
    return (f"Le corpus contient le passage suivant, pertinent pour la question :\n\n"
            f"« {p['text']} »\n\n[Affaire {p['case_id']}, passage {p['chunk_id']}]\n"
            "Sans modèle local disponible, cette version restitue l'extrait pertinent sans en déduire "
            "une règle juridique qui ne serait pas explicitement établie.")
