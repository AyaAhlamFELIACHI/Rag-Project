import streamlit as st
from .data import load_cases
from .retriever import CaseIndex
from .agent import JurisprudenceAgent
from .config import MAX_ITERATIONS, TOP_K

st.set_page_config(page_title="Agentic RAG — Jurisprudence", layout="wide")
st.title("⚖️ Agentic RAG sur la jurisprudence")
st.caption("Un agent qui recherche, lit une affaire, vérifie les preuves et répond avec provenance.")

@st.cache_resource(show_spinner="Chargement du corpus et construction de l'index…")
def get_agent():
    cases = load_cases()
    index = CaseIndex(cases)
    return JurisprudenceAgent(index, MAX_ITERATIONS, TOP_K), index, len(cases)

try:
    agent, index, n_cases = get_agent()
    st.success(f"Corpus chargé : {n_cases} affaire(s) ; {len(index.docs)} passages indexés.")
except Exception as exc:
    st.error(f"Impossible de charger le dataset : {exc}")
    st.info("Vérifiez votre connexion internet et l'accès au dataset Hugging Face.")
    st.stop()

question = st.text_area("Votre question juridique", placeholder="Ex. Quels éléments sont retenus pour caractériser…")
if st.button("Lancer l'agent", type="primary", disabled=not question.strip()):
    with st.spinner("L'agent travaille…"):
        state = agent.run(question.strip())
    st.subheader("Réponse")
    st.write(state.answer)
    st.caption(f"Vérification : {'réussie' if state.verified else 'non concluante'} · "
               f"{state.iterations} itération(s) · source : corpus de jurisprudence")
    st.subheader("Trace opérationnelle")
    for event in state.events:
        with st.expander(f"{event['step']}. {event['type']} — {event['message']}", expanded=True):
            if event["details"]:
                st.json(event["details"])
    if state.passages:
        st.subheader("Passages utilisés")
        for p in state.passages:
            st.markdown(f"**Affaire {p['case_id']} — passage {p['chunk_id']}** · score {p['score']:.3f}")
            st.write(p["text"])
    if state.results:
        st.subheader("Affaires candidates")
        st.dataframe(state.results, use_container_width=True)
