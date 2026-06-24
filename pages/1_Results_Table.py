import streamlit as st
from utils import search_competitor_apps, apps_data_to_dataframe

st.set_page_config(page_title="Results Table", page_icon="🔎", layout="wide")

st.title("🔎 Résultats de recherche")

st.markdown(
    "Tape un terme de recherche pour trouver les apps concurrentes "
    "correspondantes sur le Google Play Store (US, anglais)."
)

query = st.text_input(
    "Terme de recherche",
    value="mental health AI",
    placeholder="Ex: note taking ai apps, fitness tracker, mental health AI...",
)

lancer_recherche = st.button("Lancer la recherche", type="primary")

# On lance la recherche si le bouton est cliqué (et qu'une query a été tapée)
if lancer_recherche and query:
    apps_data = search_competitor_apps(query)

    # On stocke le résultat dans st.session_state pour pouvoir le réutiliser
    # sur la page Visualizations sans refaire l'appel API.
    st.session_state["apps_data"] = apps_data
    st.session_state["query"] = query

if "apps_data" in st.session_state:
    apps_data = st.session_state["apps_data"]
    query_actuelle = st.session_state["query"]

    st.success(f"{len(apps_data)} apps trouvées pour la recherche : **{query_actuelle}**")

    df_resultats = apps_data_to_dataframe(apps_data)

    st.subheader("Tableau des résultats")
    st.dataframe(
        df_resultats,
        column_config={
            "Score": st.column_config.NumberColumn("Score ⭐", format="%.2f"),
            "Ratings Count": st.column_config.NumberColumn("Nb d'avis"),
            "Icon": st.column_config.ImageColumn("Icône"),
            "Price": st.column_config.NumberColumn("Prix ($)", format="%.2f"),
        },
        hide_index=True,
        use_container_width=True,
    )

else:
    st.info("👆 Lance une recherche pour afficher les résultats ici.")
