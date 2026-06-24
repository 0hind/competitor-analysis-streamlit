import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from wordcloud import WordCloud, STOPWORDS

from utils import apps_data_to_dataframe, get_reviews_dataframe

st.set_page_config(page_title="Visualizations", page_icon="📈", layout="wide")

st.title("📈 Visualisations - Competitor Analysis")
if "apps_data" not in st.session_state:
    st.warning(
        "⚠️ Aucune donnée disponible. Retourne sur la page **Results Table** "
        "et lance une recherche d'abord."
    )
    st.stop()

apps_data = st.session_state["apps_data"]
query = st.session_state["query"]
df = apps_data_to_dataframe(apps_data)

st.markdown(f"Visualisations basées sur la recherche : **{query}** ({len(df)} apps)")
with st.sidebar:
    st.header("Filtres")
    app_ids = df["App ID"].tolist()
    app_titles = df.set_index("App ID")["Title"].to_dict()

    selected_app_ids = st.multiselect(
        "Filtrer par Application (App ID)",
        options=app_ids,
        default=app_ids,
        format_func=lambda app_id: app_titles.get(app_id, app_id),
    )

# Si l'utilisateur a retiré des apps du filtre, on réduit le dataframe utilisé
if selected_app_ids:
    df_filtre = df[df["App ID"].isin(selected_app_ids)]
else:
    df_filtre = df
col1, col2 = st.columns(2)

with col1:
    st.subheader("🏆 Top apps par note")
    df_top_score = df_filtre.sort_values("Score", ascending=False)
    st.bar_chart(df_top_score.set_index("Title")["Score"])

with col2:
    st.subheader("💰 Gratuit vs Payant")
    df_filtre = df_filtre.copy()
    df_filtre["Type"] = df_filtre["Price"].apply(lambda p: "Gratuit" if p == 0 else "Payant")
    repartition = df_filtre["Type"].value_counts()

    fig_pie, ax_pie = plt.subplots()
    ax_pie.pie(repartition.values, labels=repartition.index, autopct="%1.0f%%", startangle=90)
    ax_pie.axis("equal")
    st.pyplot(fig_pie)
col3, col4 = st.columns(2)

with col3:
    st.subheader("⭐ Distribution des notes")
    st.bar_chart(df_filtre.set_index("Title")["Score"], color="#FF8C00")

with col4:
    st.subheader("📥 Nombre d'avis par app")
    st.bar_chart(df_filtre.set_index("Title")["Ratings Count"])
st.subheader("☁️ Word Cloud des descriptions")

descriptions_concatenees = " ".join(df_filtre["Description"].dropna().astype(str))

if descriptions_concatenees.strip():
    wc = WordCloud(
        width=1000,
        height=400,
        background_color="white",
        stopwords=STOPWORDS,
        colormap="viridis",
    ).generate(descriptions_concatenees)

    fig_wc, ax_wc = plt.subplots(figsize=(10, 4))
    ax_wc.imshow(wc, interpolation="bilinear")
    ax_wc.axis("off")
    st.pyplot(fig_wc)
else:
    st.info("Pas de description disponible pour générer le word cloud.")
with st.expander("📋 Voir le tableau détaillé filtré"):
    st.dataframe(
        df_filtre[["Title", "Score", "Ratings Count", "Installs", "Price", "Developer"]],
        hide_index=True,
        use_container_width=True,
    )
