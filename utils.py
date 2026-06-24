import pandas as pd
import streamlit as st
from google_play_scraper import app, search, reviews, Sort
from transformers import pipeline


@st.cache_data(show_spinner="Recherche des apps concurrentes en cours...")
def search_competitor_apps(query: str, n_apps: int = 10, n_reviews: int = 50, lang: str = "en", country: str = "us"):
    """
    Recherche des apps concurrentes sur le Google Play Store à partir d'une query texte.

    Reproduit exactement la logique du Lab 1 : recherche -> détails -> avis,
    mais avec la query, le nombre d'apps et le nombre d'avis en paramètres.

    @st.cache_data : évite de refaire l'appel API (lent) à chaque rerun du script
    si la query (et les autres paramètres) n'ont pas changé. Tant que l'utilisateur
    ne tape pas une nouvelle recherche, Streamlit renvoie directement le résultat
    déjà calculé.

    Args:
        query: terme de recherche (ex: "mental health AI", "note taking ai apps")
        n_apps: nombre d'apps à récupérer parmi les résultats de recherche
        n_reviews: nombre d'avis les plus pertinents à récupérer par app
        lang: langue des résultats
        country: pays des résultats

    Returns:
        apps_data: liste de dictionnaires (un par app), avec une clé "Reviews"
                   contenant la liste des avis de cette app.
    """
    results = search(query, lang=lang, country=country)
    top_apps = results[:n_apps]

    apps_data = []
    for application in top_apps:
        app_id = application["appId"]

        # Détails complets de l'application
        app_details = app(app_id, lang=lang, country=country)

        # Avis les plus pertinents
        app_reviews, _ = reviews(
            app_id,
            lang=lang,
            country=country,
            sort=Sort.MOST_RELEVANT,
            count=n_reviews,
        )

        extracted_data = {
            "App ID": app_id,
            "Title": app_details.get("title"),
            "Summary": app_details.get("summary"),
            "Description": app_details.get("description"),
            "Score": app_details.get("score"),
            "Ratings Count": app_details.get("ratings"),
            "Installs": app_details.get("installs"),
            "Price": app_details.get("price"),
            "Developer": app_details.get("developer"),
            "Icon": app_details.get("icon"),
            "Reviews": [],
        }

        for review in app_reviews:
            extracted_data["Reviews"].append({
                "User": review.get("userName"),
                "Score": review.get("score"),
                "Content": review.get("content"),
            })

        apps_data.append(extracted_data)

    return apps_data


def apps_data_to_dataframe(apps_data: list) -> pd.DataFrame:
    """
    Convertit la liste de dictionnaires apps_data (sortie de search_competitor_apps)
    en DataFrame "à plat" (une ligne par app, sans la colonne Reviews qui est imbriquée).

    Utile pour l'affichage dans st.dataframe / st.data_editor sur la page Results Table.
    """
    if not apps_data:
        return pd.DataFrame()

    df = pd.DataFrame(apps_data)
    df = df.drop(columns=["Reviews"], errors="ignore")
    return df


def get_reviews_dataframe(apps_data: list, app_id: str | None = None) -> pd.DataFrame:
    """
    Construit un DataFrame des avis (Reviews) pour une app donnée (app_id),
    ou pour toutes les apps si app_id est None.

    Utile pour la page Visualizations (ex: word cloud sur le contenu des avis,
    distribution des notes laissées par les utilisateurs).
    """
    rows = []
    for app_entry in apps_data:
        if app_id is not None and app_entry["App ID"] != app_id:
            continue
        for review in app_entry["Reviews"]:
            rows.append({
                "App ID": app_entry["App ID"],
                "Title": app_entry["Title"],
                "User": review["User"],
                "Score": review["Score"],
                "Content": review["Content"],
            })

    return pd.DataFrame(rows)
SENTIMENT_MODEL_NAME = "cardiffnlp/twitter-roberta-base-sentiment-latest"


@st.cache_resource(show_spinner="Chargement du modèle de sentiment analysis...")
def load_sentiment_model():
    """
    Charge le pipeline de sentiment analysis HuggingFace une seule fois,
    et le réutilise pour tous les appels suivants (et toutes les sessions).

    @st.cache_resource (et pas @st.cache_data) car on met en cache un objet
    "ressource" (le modèle ML chargé en mémoire), pas une donnée simple.
    """
    return pipeline("sentiment-analysis", model=SENTIMENT_MODEL_NAME)


def get_app_reviews_content(apps_data: list, app_id: str, max_reviews: int = 30) -> list[str]:
    """
    Retourne la liste des contenus textuels (Content) des avis d'une app donnée,
    limité à max_reviews pour garder un échantillon raisonnable et rapide à traiter.

    Args:
        apps_data: liste de dictionnaires (sortie de search_competitor_apps)
        app_id: identifiant de l'app dont on veut les avis
        max_reviews: nombre maximum d'avis à retourner

    Returns:
        Liste de chaînes de texte (le contenu de chaque avis), sans valeurs vides.
    """
    for app_entry in apps_data:
        if app_entry["App ID"] == app_id:
            contents = [
                review["Content"]
                for review in app_entry["Reviews"]
                if review.get("Content")
            ]
            return contents[:max_reviews]
    return []


@st.cache_data(show_spinner="Calcul des sentiments en cours...")
def compute_sentiments_for_reviews(reviews_content: list[str]) -> pd.DataFrame:
    """
    Calcule le sentiment (label + score de confiance) pour chaque avis textuel donné.

    Args:
        reviews_content: liste de chaînes de texte (contenu des avis)

    Returns:
        DataFrame avec colonnes : Content, Label (negative/neutral/positive), Confidence
    """
    if not reviews_content:
        return pd.DataFrame(columns=["Content", "Label", "Confidence"])

    sentiment_model = load_sentiment_model()
    truncated = [text[:512] for text in reviews_content]
    results = sentiment_model(truncated)

    rows = [
        {
            "Content": content,
            "Label": result["label"],       # "negative" / "neutral" / "positive"
            "Confidence": result["score"],  # score de confiance entre 0 et 1
        }
        for content, result in zip(reviews_content, results)
    ]
    return pd.DataFrame(rows)


def compute_app_sentiment_score(sentiments_df: pd.DataFrame) -> float:
    """
    Calcule un score de sentiment global pour une app, à partir du DataFrame
    de sentiments par avis (sortie de compute_sentiments_for_reviews).

    Convention : positive = +1, neutral = 0, negative = -1, pondéré par la
    confiance du modèle, puis moyenné sur tous les avis. Le résultat est
    un score continu entre -1 (très négatif) et +1 (très positif).

    Returns:
        Score moyen entre -1.0 et 1.0 (0.0 si aucun avis disponible).
    """
    if sentiments_df.empty:
        return 0.0

    label_to_value = {"negative": -1, "neutral": 0, "positive": 1}
    sentiments_df = sentiments_df.copy()
    sentiments_df["Value"] = sentiments_df["Label"].map(label_to_value) * sentiments_df["Confidence"]

    return round(sentiments_df["Value"].mean(), 3)