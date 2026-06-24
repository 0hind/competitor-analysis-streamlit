import streamlit as st
import pandas as pd

from utils import (
    apps_data_to_dataframe,
    get_app_reviews_content,
    compute_sentiments_for_reviews,
    compute_app_sentiment_score,
)

st.set_page_config(page_title="Sentiment Analysis", page_icon="🧠", layout="wide")

st.title("🧠 Sentiment Analysis des avis utilisateurs")

st.markdown(
    "Analyse de sentiment basée sur le modèle pré-entraîné HuggingFace "
    "`cardiffnlp/twitter-roberta-base-sentiment-latest` (3 classes : "
    "**negative**, **neutral**, **positive**)."
)
if "apps_data" not in st.session_state:
    st.warning(
        "⚠️ Aucune donnée disponible. Retourne sur la page **Results Table** "
        "et lance une recherche d'abord."
    )
    st.stop()

apps_data = st.session_state["apps_data"]
query = st.session_state["query"]
df_apps = apps_data_to_dataframe(apps_data)

st.markdown(f"Apps analysées pour la recherche : **{query}** ({len(df_apps)} apps)")

NB_AVIS_PAR_APP = 30  # échantillon d'avis utilisé pour le calcul (sur les 50 récupérés)
st.header("📊 Comparaison des scores de sentiment")

with st.spinner("Calcul des scores de sentiment pour toutes les apps..."):
    scores = []
    for _, row in df_apps.iterrows():
        app_id = row["App ID"]
        reviews_content = get_app_reviews_content(apps_data, app_id, max_reviews=NB_AVIS_PAR_APP)
        sentiments_df = compute_sentiments_for_reviews(reviews_content)
        score = compute_app_sentiment_score(sentiments_df)
        scores.append({"App ID": app_id, "Title": row["Title"], "Sentiment Score": score})

df_scores = pd.DataFrame(scores).sort_values("Sentiment Score", ascending=False)

st.bar_chart(df_scores.set_index("Title")["Sentiment Score"])

st.caption(
    "Score moyen entre -1 (très négatif) et +1 (très positif), calculé sur un "
    f"échantillon de {NB_AVIS_PAR_APP} avis par app."
)

with st.expander("📋 Voir le tableau des scores"):
    st.dataframe(
        df_scores,
        column_config={
            "Sentiment Score": st.column_config.NumberColumn(format="%.3f"),
        },
        hide_index=True,
        use_container_width=True,
    )
st.header("🔍 Détail par application")

app_titles = df_apps.set_index("App ID")["Title"].to_dict()

selected_app_id = st.selectbox(
    "Choisis une application",
    options=df_apps["App ID"].tolist(),
    format_func=lambda app_id: app_titles.get(app_id, app_id),
)

if selected_app_id:
    reviews_content = get_app_reviews_content(apps_data, selected_app_id, max_reviews=NB_AVIS_PAR_APP)
    sentiments_df = compute_sentiments_for_reviews(reviews_content)

    if sentiments_df.empty:
        st.info("Aucun avis disponible pour cette application.")
    else:
        col1, col2, col3 = st.columns(3)

        repartition = sentiments_df["Label"].value_counts()
        with col1:
            st.metric("Avis positifs", int(repartition.get("positive", 0)))
        with col2:
            st.metric("Avis neutres", int(repartition.get("neutral", 0)))
        with col3:
            st.metric("Avis négatifs", int(repartition.get("negative", 0)))

        st.subheader("Répartition des sentiments")
        st.bar_chart(repartition)

        st.subheader("Détail des avis analysés")
        st.dataframe(
            sentiments_df,
            column_config={
                "Confidence": st.column_config.ProgressColumn(
                    "Confiance", min_value=0.0, max_value=1.0, format="%.2f"
                ),
            },
            hide_index=True,
            use_container_width=True,
        )
