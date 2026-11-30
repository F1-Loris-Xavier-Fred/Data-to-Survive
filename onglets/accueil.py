from pathlib import Path
import streamlit as st


def afficher(contexte: dict) -> None:
    st.markdown(
        "Vue d'ensemble du référentiel **Data to Survive** centré sur "
        "l'évolution des chronos et longueurs de tour en course."
    )
    st.markdown("<br>", unsafe_allow_html=True)

    debut, fin = contexte["annees"]
    nb_saisons = fin - debut + 1
    df_analyses = contexte.get("df_laps_filtres")
    exclure_tours_lents = contexte.get("exclure_tours_lents", False)

    if df_analyses is None or df_analyses.empty:
        tours_affiches = 0
    elif (
        exclure_tours_lents
        and {"id_grand_prix", "id_lap"}.issubset(df_analyses.columns)
    ):
        tour_max_gp = df_analyses.groupby("id_grand_prix")["id_lap"].transform("max")
        tours_affiches = int(
            ((df_analyses["id_lap"] > 2) & (df_analyses["id_lap"] < tour_max_gp)).sum()
        )
    else:
        tours_affiches = int(len(df_analyses))

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Période couvertes", f"{debut}–{fin}" if debut != fin else f"{debut}")
    col2.metric("Saisons couvertes", nb_saisons)
    col3.metric(
        "Circuits analysés",
        contexte.get("nb_circuits_affiches", len(contexte.get("circuits", []))),
    )
    col4.metric("Tours analysés", f"{tours_affiches:,}".replace(",", " "))

    st.markdown("<br>", unsafe_allow_html=True)
    img_home = Path("assets/la_team.jpg")
    if img_home.exists():
        st.image(str(img_home), use_container_width=True)