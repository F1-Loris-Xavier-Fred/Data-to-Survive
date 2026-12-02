import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from onglets.circuits import construire_mapping_circuits

RUPTURES_REGLEMENTAIRES = [
    (2006, "V8", 0),
    (2014, "V6 Hyb.", 0),
    (2017, "Aéro", -14),
    (2022, "Effet de sol", 0),
]

MODES_CALCUL = {
    "Meilleur tour (Max vitesse / Min chrono)": "best",
    "Médiane": "median",
    "Moyenne": "mean",
}

COULEUR_MEILLEUR = "#22C55E"
COULEUR_MOINS_BON = "#EF4444"


def _ere_reglementaire(annee: int) -> str:
    if annee <= 2005:
        return "V10 (1997–2005)"
    if annee <= 2013:
        return "V8 (2006–2013)"
    if annee <= 2016:
        return "V6 Hybride (2014–2016)"
    if annee <= 2021:
        return "Aéro large (2017–2021)"
    if annee <= 2025:
        return "Effet de sol (2022–2025)"
    return "Nouvelle ère (2026+)"


def _lap_time_vers_secondes(serie: pd.Series) -> pd.Series:
    s = serie.dropna().astype(str).str.strip()
    s_norm = s.where(s.str.count(":") >= 2, "00:" + s)
    td = pd.to_timedelta(s_norm, errors="coerce")
    return td.dt.total_seconds().reindex(serie.index)


def _ajouter_reperes_eres(fig: go.Figure, annee_min: int, annee_max: int) -> None:
    for annee, label, decalage_y in RUPTURES_REGLEMENTAIRES:
        if annee_min <= annee <= annee_max:
            fig.add_vline(
                x=annee - 0.5,
                line_width=1.2,
                line_dash="dot",
                line_color="rgba(255, 255, 255, 0.45)",
                annotation_text=label,
                annotation_position="top right",
                annotation_yshift=decalage_y,
                annotation_font_size=10,
                annotation_font_color="rgba(255, 255, 255, 0.75)",
            )


def _tracer_histogramme_circuit(
    df_circuit: pd.DataFrame,
    col_y: str,
    titre_y: str,
    couleur_barre: str,
    meilleur_est_max: bool,
    unite: str,
    decimales: int,
    debut: int,
    fin: int,
) -> None:
    df_plot = df_circuit.copy()
    y_vals = df_plot[col_y].round(decimales)
    y_min = float(y_vals.min())
    y_max = float(y_vals.max())
    marge = max((y_max - y_min) * 0.15, 1.0)

    couleurs = [couleur_barre] * len(df_plot)
    if len(df_plot) > 1:
        idx_meilleur = df_plot[col_y].idxmax() if meilleur_est_max else df_plot[col_y].idxmin()
        idx_moins_bon = df_plot[col_y].idxmin() if meilleur_est_max else df_plot[col_y].idxmax()
        if idx_meilleur != idx_moins_bon:
            pos_meilleur = df_plot.index.get_loc(idx_meilleur)
            pos_moins_bon = df_plot.index.get_loc(idx_moins_bon)
            couleurs[pos_meilleur] = COULEUR_MEILLEUR
            couleurs[pos_moins_bon] = COULEUR_MOINS_BON

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=df_plot["id_saison"],
            y=y_vals,
            marker={"color": couleurs},
            customdata=df_plot[["ere", "nb_tours", "longueur_moy_km"]].values,
            hovertemplate=(
                "<b>Saison %{x}</b> (%{customdata[0]})<br>"
                f"{titre_y} : <b>%{{y:.{decimales}f}} {unite}</b><br>"
                "Tours : %{customdata[1]} | Longueur : %{customdata[2]:.3f} km"
                "<extra></extra>"
            ),
        )
    )
    _ajouter_reperes_eres(fig, debut, fin)
    fig.update_xaxes(
        dtick=2,
        tickformat="d",
        showgrid=False,
    )
    fig.update_yaxes(
        range=[max(0, y_min - marge), y_max + marge],
        showgrid=True,
        gridcolor="rgba(255, 255, 255, 0.1)",
        zeroline=False,
    )
    fig.update_layout(
        xaxis_title="Saison",
        yaxis_title=titre_y,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={"color": "#FFFFFF", "size": 11},
        margin={"l": 15, "r": 15, "t": 38, "b": 20},
        height=330,
    )
    st.plotly_chart(fig, use_container_width=True)


def afficher(contexte: dict) -> None:
    debut, fin = contexte["annees"]
    exclure_tours_lents = contexte.get("exclure_tours_lents", False)
    ere = str(contexte.get("ere", "")).strip()
    plage_txt = f"{debut}–{fin}" if debut != fin else f"{debut}"

    st.subheader("Vitesse & Chronos en course")

    mode_choisi = st.radio(
        "Indicateur affiché",
        options=list(MODES_CALCUL.keys()),
        index=0,
        horizontal=True,
    )
    mode = MODES_CALCUL[mode_choisi]

    if mode == "best":
        desc_mode = "meilleurs tours en course (plafond de performance)"
        titre_graph_vitesse = "Vitesse max au tour (km/h)"
        titre_graph_chrono = "Meilleur chrono au tour (s)"
        label_record_vit = "Record vitesse max"
        label_record_chr = "Record meilleur tour"
    elif mode == "median":
        desc_mode = "chronos médians et vitesses médianes (rythme de course hors tours lents)"
        titre_graph_vitesse = "Vitesse médiane (km/h)"
        titre_graph_chrono = "Temps médian au tour (s)"
        label_record_vit = "Record vitesse médiane"
        label_record_chr = "Meilleur chrono médian"
    else:
        desc_mode = "chronos moyens et vitesses moyennes sur l'ensemble des tours"
        titre_graph_vitesse = "Vitesse moyenne (km/h)"
        titre_graph_chrono = "Temps moyen au tour (s)"
        label_record_vit = "Record vitesse moyenne"
        label_record_chr = "Meilleur chrono moyen"

    if ere and plage_txt not in ere:
        st.markdown(
            f"Analyse des {desc_mode} (`lap_time`, `lap_length`) sur **{ere}** ({plage_txt})."
        )
    else:
        st.markdown(
            f"Analyse des {desc_mode} (`lap_time`, `lap_length`) sur **{ere or plage_txt}**."
        )

    st.caption("🟢 Meilleure saison sur le circuit · 🔴 Moins bonne saison sur le circuit")

    df_laps = contexte.get("df_laps_filtres")
    df_gp = contexte.get("df_grand_prix")
    df_circuits = contexte.get("df_circuits")

    if (
        exclure_tours_lents
        and df_laps is not None
        and not df_laps.empty
        and {"id_grand_prix", "id_lap"}.issubset(df_laps.columns)
    ):
        tour_max_gp = df_laps.groupby("id_grand_prix")["id_lap"].transform("max")
        df_laps = df_laps[(df_laps["id_lap"] > 2) & (df_laps["id_lap"] < tour_max_gp)].copy()

    nb_tours = int(len(df_laps)) if df_laps is not None and not df_laps.empty else 0
    if df_laps is not None and not df_laps.empty and "annee" in df_laps.columns and df_laps["annee"].notna().any():
        nb_saisons = int(df_laps["annee"].nunique())
    elif df_gp is not None and not df_gp.empty and "id_saison" in df_gp.columns:
        nb_saisons = int(df_gp["id_saison"].nunique())
    else:
        nb_saisons = max(0, fin - debut + 1)

    nb_circuits = int(contexte.get("nb_circuits_affiches", len(contexte.get("circuits", []))))

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Période couverte", plage_txt)
    col2.metric("Saisons couvertes", nb_saisons)
    col3.metric("Circuits analysés", nb_circuits)
    col4.metric("Tours analysés", f"{nb_tours:,}".replace(",", " "))

    if df_laps is None or df_laps.empty or df_gp is None or df_gp.empty:
        st.info("Aucune donnée de tour disponible pour les filtres sélectionnés.")
        return

    cols_gp = [c for c in ["id_grand_prix", "id_saison", "id_circuit", "nom_grand_prix"] if c not in df_laps.columns]
    if cols_gp:
        df_m = df_laps.merge(
            df_gp[["id_grand_prix", *cols_gp]],
            on="id_grand_prix",
            how="inner",
        )
    else:
        df_m = df_laps.copy()

    df_m["id_saison"] = pd.to_numeric(df_m["id_saison"], errors="coerce")
    df_m["id_circuit"] = pd.to_numeric(df_m["id_circuit"], errors="coerce")
    df_m["lap_sec"] = _lap_time_vers_secondes(df_m["lap_time"])
    df_m["lap_length_num"] = (
        pd.to_numeric(df_m["lap_length"], errors="coerce") if "lap_length" in df_m.columns else pd.NA
    )
    df_m["vitesse_kmh"] = ((df_m["lap_length_num"] / df_m["lap_sec"]) * 3600.0).replace(
        [float("inf"), float("-inf")], pd.NA
    )

    mapping_circuits = construire_mapping_circuits(df_circuits, df_gp)

    def _resoudre_nom(cid_val) -> str:
        if pd.isna(cid_val):
            return "Circuit inconnu"
        cid = int(cid_val)
        return mapping_circuits.get(cid, f"Circuit #{cid}")

    df_m["circuit_label"] = df_m["id_circuit"].apply(_resoudre_nom)

    agg_vit = "max" if mode == "best" else mode
    agg_chr = "min" if mode == "best" else mode

    agg_base = (
        df_m.dropna(subset=["id_saison", "circuit_label"])
        .groupby(["id_saison", "circuit_label"], as_index=False)
        .agg(
            nb_tours=("id_lap", "count"),
            vitesse_val=("vitesse_kmh", agg_vit),
            temps_val=("lap_sec", agg_chr),
            longueur_moy_km=("lap_length_num", "mean"),
        )
        .sort_values(["circuit_label", "id_saison"])
    )
    if agg_base.empty:
        st.info("Aucune donnée agrégée disponible pour les filtres sélectionnés.")
        return

    agg_base["id_saison"] = agg_base["id_saison"].astype(int)
    agg_base["ere"] = agg_base["id_saison"].map(_ere_reglementaire)
    circuits_liste = sorted(agg_base["circuit_label"].unique())

    sous_onglet_vitesse, sous_onglet_chronos = st.tabs(["Vitesse", "Chronos"])

    with sous_onglet_vitesse:
        df_v = agg_base.dropna(subset=["vitesse_val"]).copy()
        if df_v.empty:
            st.info("Vitesse indisponible (longueur de tour manquante).")
        else:
            record_vit = df_v.loc[df_v["vitesse_val"].idxmax()]
            st.markdown(
                f"**{label_record_vit} :** **{record_vit['vitesse_val']:.2f} km/h** "
                f"— **{record_vit['ere']}** | **{int(record_vit['id_saison'])}** | **{record_vit['circuit_label']}**"
            )
            for i in range(0, len(circuits_liste), 2):
                cols = st.columns(2)
                for col, circuit in zip(cols, circuits_liste[i : i + 2]):
                    df_c_sub = df_v[df_v["circuit_label"] == circuit]
                    if df_c_sub.empty:
                        continue
                    with col:
                        st.markdown(f"#### {circuit} — {titre_graph_vitesse}")
                        _tracer_histogramme_circuit(
                            df_c_sub,
                            col_y="vitesse_val",
                            titre_y=titre_graph_vitesse,
                            couleur_barre="#0088FF",
                            meilleur_est_max=True,
                            unite="km/h",
                            decimales=2,
                            debut=debut,
                            fin=fin,
                        )
            with st.expander("Voir le tableau des vitesses"):
                st.dataframe(
                    df_v[["ere", "id_saison", "circuit_label", "nb_tours", "vitesse_val", "longueur_moy_km"]].rename(
                        columns={"vitesse_val": titre_graph_vitesse}
                    ),
                    use_container_width=True,
                    hide_index=True,
                )

    with sous_onglet_chronos:
        df_c = agg_base.dropna(subset=["temps_val"]).copy()
        if df_c.empty:
            st.info("Temps au tour indisponible.")
        else:
            record_chr = df_c.loc[df_c["temps_val"].idxmin()]
            st.markdown(
                f"**{label_record_chr} :** **{record_chr['temps_val']:.3f} s** "
                f"— **{record_chr['ere']}** | **{int(record_chr['id_saison'])}** | **{record_chr['circuit_label']}**"
            )
            for i in range(0, len(circuits_liste), 2):
                cols = st.columns(2)
                for col, circuit in zip(cols, circuits_liste[i : i + 2]):
                    df_c_sub = df_c[df_c["circuit_label"] == circuit]
                    if df_c_sub.empty:
                        continue
                    with col:
                        st.markdown(f"#### {circuit} — {titre_graph_chrono}")
                        _tracer_histogramme_circuit(
                            df_c_sub,
                            col_y="temps_val",
                            titre_y=titre_graph_chrono,
                            couleur_barre="#D8F300",
                            meilleur_est_max=False,
                            unite="s",
                            decimales=3,
                            debut=debut,
                            fin=fin,
                        )
            with st.expander("Voir le tableau des chronos"):
                st.dataframe(
                    df_c[["ere", "id_saison", "circuit_label", "nb_tours", "temps_val", "longueur_moy_km"]].rename(
                        columns={"temps_val": titre_graph_chrono}
                    ),
                    use_container_width=True,
                    hide_index=True,
                )