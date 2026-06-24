import streamlit as st

st.set_page_config(
    page_title="Competitor Analysis",
    page_icon="📊",
    layout="wide",
)

st.title("📊 Competitor Analysis - Google Play Store")

st.markdown(
    """
    ## À propos de ce projet

    Cette application analyse des **apps concurrentes sur le Google Play Store**,
    à partir d'une recherche par mots-clés choisis par l'utilisateur (Lab 1 utilisait
    une query fixe : `"mental health AI"` ; ici la query devient dynamique).

    ### Fonctionnalités

    - **Page "Results Table"** : tape un terme de recherche, récupère les 10 apps
      les plus pertinentes sur le Play Store avec leurs détails (note, nombre
      d'installations, prix, développeur...) et leurs 50 avis les plus pertinents.
    - **Page "Visualizations"** : explore les données récupérées à travers plusieurs
      graphiques (distribution des notes, gratuit vs payant, top apps, etc.)

    ### Comment l'utiliser

    1. Va sur la page **1 Results Table** dans le menu à gauche
    2. Tape un terme de recherche (ex: `note taking ai apps`, `mental health AI`,
       `fitness tracker`...)
    3. Va ensuite sur la page **2 Visualizations** pour explorer les graphiques

    ### Ce qui reste à améliorer

    - Ajouter des données issues d'autres sources (ProductHunt, GitHub)
    - Ajouter des visualisations plus riches (heatmaps, box plots)
    - Améliorer l'UX (spinners de chargement, messages d'erreur plus clairs)

    ---
    """
)