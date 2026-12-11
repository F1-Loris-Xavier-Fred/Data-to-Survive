from pathlib import Path
import streamlit as st


def afficher(contexte: dict) -> None:
    st.markdown(
        "### À propos du projet ''Data to Survive'' \n"
        "**Data to Survive** analyse l'évolution des performances en Formule 1 à travers les chronos, les vitesses au tour et les longueurs de tracés."
    )

    c1, c2 = st.columns(2)
    with c1:
        with st.container(border=True):
            st.markdown("#### 🎯 Périmètre")
            st.caption("**5 circuits emblématiques** : Monza, Monaco, Spa-Francorchamps, Silverstone, Suzuka")
            st.caption("**5 grandes ères de la réglementation en F1** : V10, V8, V6 Hybride, Aéro large et Effet de sol.")
            st.caption("**Historique couvert** : de 1996 à 2026, avec filtrage des tours lents et courses non terminées.")

    with c2:
        with st.container(border=True):
            st.markdown("#### 🧭 Navigation")
            st.caption("**Entonnoir** : suivi du volume de tours filtrés")
            st.caption("**Graphiques** : évolution des vitesses et chronos")
            st.caption("**Circuits & Écuries** : détail par tracé et constructeur via la barre latérale")
            st.caption("**Admin** : suivi des users et journal des logs")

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
    col1.metric("Période couverte", f"{debut}–{fin}" if debut != fin else f"{debut}")
    col2.metric("Saisons couvertes", nb_saisons)
    col3.metric(
        "Circuits analysés",
        contexte.get("nb_circuits_affiches", len(contexte.get("circuits", []))),
    )
    col4.metric("Tours analysés", f"{tours_affiches:,}".replace(",", " "))
    
    # st.markdown("<br>", unsafe_allow_html=True)
    # img_home = Path("assets/la_team.jpg")
    # if img_home.exists():
    #     st.image(str(img_home), width='stretch')