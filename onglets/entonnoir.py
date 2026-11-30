import plotly.graph_objects as go
import streamlit as st


def afficher(contexte: dict) -> None:
    debut, fin = contexte["annees"]
    exclure_tours_lents = contexte.get("exclure_tours_lents", False)

    df_total = contexte.get("df_laps_total")
    df_annees = contexte.get("df_laps_annees")
    df_circuits = contexte.get("df_laps_circuits")
    df_valides = contexte.get("df_laps_filtres")

    total_tours = int(len(df_total)) if df_total is not None else 0
    tours_saisons = int(len(df_annees)) if df_annees is not None else 0
    tours_circuits = int(len(df_circuits)) if df_circuits is not None else 0
    tours_valides = int(len(df_valides)) if df_valides is not None else 0

    if (
        exclure_tours_lents
        and df_valides is not None
        and not df_valides.empty
        and {"id_grand_prix", "id_lap"}.issubset(df_valides.columns)
    ):
        tour_max_gp = df_valides.groupby("id_grand_prix")["id_lap"].transform("max")
        tours_analyses = int(
            ((df_valides["id_lap"] > 2) & (df_valides["id_lap"] < tour_max_gp)).sum()
        )
    else:
        tours_analyses = tours_valides

    st.subheader("Périmètre des données (Entonnoir de filtrage)")
    st.markdown(
        f"Visualisation de la réduction du volume de tours selon les filtres actifs "
        f"(**{debut}–{fin}**, {contexte.get('nb_circuits_affiches', len(contexte['circuits']))} circuit(s))."
    )

    if total_tours == 0:
        st.info("Aucune donnée de tour disponible pour afficher l'entonnoir.")
        return

    fig = go.Figure(
        go.Funnel(
            y=[
                "Base complète (tous tours disponibles)",
                f"Saisons ({debut}–{fin})",
                f"Circuits sélectionnés ({contexte.get('nb_circuits_affiches', len(contexte['circuits']))})",
                "Tours validés"
                if contexte.get("uniquement_termines")
                else "Tous statuts inclus",
                (
                    "Tours analysés (hors 2 premiers & dernier tour)"
                    if exclure_tours_lents
                    else "Tours analysés (tous tours inclus)"
                ),
            ],
            x=[
                total_tours,
                tours_saisons,
                tours_circuits,
                tours_valides,
                tours_analyses,
            ],
            textinfo="value+percent initial",
            marker={
                "color": ["#0088FF", "#3BA3FF", "#6EB952", "#A8DC1E", "#D8F300"],
            },
        )
    )
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={"color": "#FFFFFF"},
        margin={"l": 20, "r": 20, "t": 20, "b": 20},
        height=400,
    )
    st.plotly_chart(fig, use_container_width=True)