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

COULEUR_BLEU_GRAPH = "#0088FF"
COULEUR_MEILLEUR = "#22C55E"
COULEUR_MOINS_BON = "#EF4444"

ORDRE_ERES = [
    "Ancienne ère (<1997)",
    "V10 (1997–2005)",
    "V8 (2006–2013)",
    "V6 Hybride (2014–2016)",
    "Aéro large (2017–2021)",
    "Effet de sol (2022–2025)",
    "Nouvelle ère (>2025)",
]

ERES_SANS_FOND_BLEU = {
    "Ancienne ère (<1997)",
    "Nouvelle ère (>2025)",
}

COLS_VITESSE = [
    "Meilleure vitesse (km/h)",
    "Vitesse médiane (km/h)",
    "Vitesse moyenne (km/h)",
]

COLS_CHRONO = [
    "Meilleur chrono (s)",
    "Chrono médian (s)",
    "Chrono moyen (s)",
]

COLS_DISPERSION = [
    "IQR chrono (s)",
]

COLS_ECART_TYPE = [
    "Écart type vitesse (km/h)",
    "Écart type chrono (s)",
]


def _calculer_kpi(serie: pd.Series, mode: str, meilleur_est_max: bool) -> float | None:
    """Calcule l'indicateur global (meilleur, médiane ou moyenne) sur les tours filtrés."""
    valeurs = pd.to_numeric(serie, errors="coerce").dropna()
    if valeurs.empty:
        return None
    if mode == "best":
        return float(valeurs.max() if meilleur_est_max else valeurs.min())
    if mode == "median":
        return float(valeurs.median())
    return float(valeurs.mean())


def _iqr(serie: pd.Series) -> float:
    """Calcule l'écart interquartile (Q75 - Q25) sur une série numérique."""
    valeurs = pd.to_numeric(serie, errors="coerce").dropna()
    if valeurs.empty:
        return float("nan")
    return float(valeurs.quantile(0.75) - valeurs.quantile(0.25))


def _std_sample(serie: pd.Series) -> float:
    """Calcule l'écart type empirique (ddof=1) sur une série numérique."""
    valeurs = pd.to_numeric(serie, errors="coerce").dropna()
    if len(valeurs) < 2:
        return float("nan")
    return float(valeurs.std(ddof=1))


def _construire_tableau_eres(df_m: pd.DataFrame) -> pd.DataFrame:
    """Agrège vitesse, chronos, effectif et dispersion (IQR & écart type) par ère."""
    df_tmp = df_m.dropna(subset=["id_saison"]).copy()
    if df_tmp.empty:
        return pd.DataFrame()
    df_tmp["vitesse_kmh"] = pd.to_numeric(df_tmp["vitesse_kmh"], errors="coerce")
    df_tmp["lap_sec"] = pd.to_numeric(df_tmp["lap_sec"], errors="coerce")
    df_tmp["Réglementation"] = df_tmp["id_saison"].astype(int).map(_ere_reglementaire)

    tableau = df_tmp.groupby("Réglementation", as_index=False).agg(
        **{
            "Tours": ("id_lap", "count"),
            "Meilleure vitesse (km/h)": ("vitesse_kmh", "max"),
            "Vitesse médiane (km/h)": ("vitesse_kmh", "median"),
            "Vitesse moyenne (km/h)": ("vitesse_kmh", "mean"),
            "Écart type vitesse (km/h)": ("vitesse_kmh", _std_sample),
            "Meilleur chrono (s)": ("lap_sec", "min"),
            "Chrono médian (s)": ("lap_sec", "median"),
            "Chrono moyen (s)": ("lap_sec", "mean"),
            "Écart type chrono (s)": ("lap_sec", _std_sample),
            "IQR chrono (s)": ("lap_sec", _iqr),
        }
    )

    cols_valeurs = COLS_VITESSE + COLS_CHRONO
    tableau = tableau.dropna(subset=cols_valeurs, how="all")
    if tableau.empty:
        return pd.DataFrame()

    ordre = {nom: idx for idx, nom in enumerate(ORDRE_ERES)}
    tableau["_ordre"] = tableau["Réglementation"].map(lambda x: ordre.get(x, 99))
    tableau = tableau.sort_values("_ordre").drop(columns=["_ordre"]).reset_index(drop=True)

    for col in COLS_VITESSE + ["Écart type vitesse (km/h)"]:
        tableau[col] = tableau[col].round(2)
    for col in COLS_CHRONO + COLS_DISPERSION + ["Écart type chrono (s)"]:
        tableau[col] = tableau[col].round(3)
    return tableau


def _styliser_tableau_eres(tableau: pd.DataFrame):
    """Applique fond bleu par défaut (sauf ères <1997 et >2025) et vert/rouge sur meilleur/moins bon."""
    format_dict = {
        "Tours": "{:,}",
        **{col: "{:.2f}" for col in COLS_VITESSE + ["Écart type vitesse (km/h)"]},
        **{col: "{:.3f}" for col in COLS_CHRONO + COLS_DISPERSION + ["Écart type chrono (s)"]},
    }

    def _appliquer_styles(df: pd.DataFrame) -> pd.DataFrame:
        styles = pd.DataFrame("", index=df.index, columns=df.columns)
        style_bleu = f"background-color: {COULEUR_BLEU_GRAPH}; color: #FFFFFF; font-weight: 600;"
        style_vert = f"background-color: {COULEUR_MEILLEUR}; color: #0F172A; font-weight: 700;"
        style_rouge = f"background-color: {COULEUR_MOINS_BON}; color: #FFFFFF; font-weight: 700;"
        style_neutre = "color: #94A3B8;"

        masque_exclues = df["Réglementation"].isin(ERES_SANS_FOND_BLEU)

        for idx, est_exclue in masque_exclues.items():
            styles.loc[idx, :] = style_neutre if est_exclue else style_bleu

        colonnes_metriques = (
            [(c, True) for c in COLS_VITESSE]
            + [(c, False) for c in COLS_CHRONO + COLS_DISPERSION + COLS_ECART_TYPE]
        )
        for col, meilleur_est_max in colonnes_metriques:
            if col not in df.columns:
                continue
            valeurs_valides = pd.to_numeric(df.loc[~masque_exclues, col], errors="coerce").dropna()
            if len(valeurs_valides) <= 1:
                continue

            val_meilleure = valeurs_valides.max() if meilleur_est_max else valeurs_valides.min()
            val_moins_bonne = valeurs_valides.min() if meilleur_est_max else valeurs_valides.max()
            if val_meilleure == val_moins_bonne:
                continue

            for idx in valeurs_valides.index:
                val = df.loc[idx, col]
                if val == val_meilleure:
                    styles.loc[idx, col] = style_vert
                elif val == val_moins_bonne:
                    styles.loc[idx, col] = style_rouge

        return styles

    return tableau.style.format(format_dict, na_rep="—").apply(_appliquer_styles, axis=None)


def _ere_reglementaire(annee: int) -> str:
    if annee < 1997:
        return "Ancienne ère (<1997)"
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
    return "Nouvelle ère (>2025)"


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
    st.plotly_chart(fig, width='stretch')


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

    info_tours = " — hors 2 premiers et dernier tour" if exclure_tours_lents else ""

    if mode == "best":
        desc_mode = f"meilleurs tours en course (pic de performance{info_tours})"
        titre_graph_vitesse = "Vitesse max au tour (km/h)"
        titre_graph_chrono = "Meilleur chrono au tour (s)"
        label_record_vit = "Record vitesse max"
        label_record_chr = "Record meilleur tour"
        kpi_label_vit = "Meilleure vitesse (périmètre)"
        kpi_label_chr = "Meilleur chrono (périmètre)"
    elif mode == "median":
        desc_mode = f"chronos et vitesses médians (rythme de course{info_tours})"
        titre_graph_vitesse = "Vitesse médiane (km/h)"
        titre_graph_chrono = "Temps médian au tour (s)"
        label_record_vit = "Record vitesse médiane"
        label_record_chr = "Meilleur chrono médian"
        kpi_label_vit = "Vitesse médiane (périmètre)"
        kpi_label_chr = "Chrono médian (périmètre)"
    else:
        desc_mode = f"chronos et vitesses moyens (ensemble des tours{info_tours})"
        titre_graph_vitesse = "Vitesse moyenne (km/h)"
        titre_graph_chrono = "Temps moyen au tour (s)"
        label_record_vit = "Record vitesse moyenne"
        label_record_chr = "Meilleur chrono moyen"
        kpi_label_vit = "Vitesse moyenne (périmètre)"
        kpi_label_chr = "Chrono moyen (périmètre)"

    if ere and plage_txt not in ere:
        st.markdown(f"Analyse des {desc_mode} sur **{ere}** ({plage_txt}).")
    else:
        st.markdown(f"Analyse des {desc_mode} sur **{ere or plage_txt}**.")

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

    tableau_eres = _construire_tableau_eres(df_m)
    if not tableau_eres.empty:
        with st.expander("Benchmark par ère réglementaire (Vitesse & Chronos)", expanded=True):
            st.dataframe(
                            _styliser_tableau_eres(tableau_eres),
                            width='stretch',
                            hide_index=True,
                        )
            with st.expander("Glossaire du Benchmark", expanded=False):
                st.caption("🟦 Réglementation : période réglementaire correspondant aux saisons du périmètre")
                st.caption("🟦 Tours : nombre total de tours valides analysés sur l'ère (tous pilotes et circuits confondus)")
                st.caption("🟦 Meilleure vitesse (km/h) : vitesse moyenne max sur un tour (tous pilotes et circuits de l'ère)")
                st.caption("🟦 Vitesse médiane (km/h) : valeur centrale des vitesses moyennes au tour de l'ère (50 % au-dessus, 50 % en dessous)")
                st.caption("🟦 Vitesse moyenne (km/h) : moyenne des vitesses au tour sur l'ensemble des tours de l'ère")
                st.caption("🟦 Écart type vitesse (km/h) : dispersion moyenne des vitesses autour de la moyenne de l'ère (sensible aux extrêmes)")
                st.caption("🟦 Meilleur chrono (s) : temps au tour le plus rapide enregistré sur l'ère (tous pilotes et circuits de l'ère)")
                st.caption("🟦 Chrono médian (s) : valeur centrale des temps au tour de l'ère (50 % plus rapides, 50 % plus lents)")
                st.caption("🟦 Chrono moyen (s) : moyenne des temps au tour sur l'ensemble des tours de l'ère")
                st.caption("🟦 Écart type chrono (s) : dispersion des temps autour de la moyenne de l'ère (sensible aux tours atypiques)")
                st.caption("🟦 IQR chrono (s) : écart interquartile (Q75 − Q25) sur les 50 % de tours centraux, hors extrêmes")
            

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
            kpi_vit = _calculer_kpi(df_m["vitesse_kmh"], mode, meilleur_est_max=True)
            nb_tours_vit = int(pd.to_numeric(df_m["vitesse_kmh"], errors="coerce").dropna().shape[0])
            record_vit = df_v.loc[df_v["vitesse_val"].idxmax()]
            k_vit, k_rec_vit = st.columns([1, 2])
            if kpi_vit is not None:
                k_vit.metric(kpi_label_vit, f"{kpi_vit:.2f} km/h")
            with k_rec_vit:
                st.markdown(
                    f"**{label_record_vit} :** **{record_vit['vitesse_val']:.2f} km/h** "
                    f"— **{record_vit['ere']}** | **{int(record_vit['id_saison'])}** | **{record_vit['circuit_label']}**"
                )
                st.caption(
                    f"Calculé sur {nb_tours_vit:,} tours valides · {plage_txt}".replace(",", " ")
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
                            couleur_barre=COULEUR_BLEU_GRAPH,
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
                    width='stretch',
                    hide_index=True,
                )

    with sous_onglet_chronos:
        df_c = agg_base.dropna(subset=["temps_val"]).copy()
        if df_c.empty:
            st.info("Temps au tour indisponible.")
        else:
            kpi_chr = _calculer_kpi(df_m["lap_sec"], mode, meilleur_est_max=False)
            nb_tours_chr = int(pd.to_numeric(df_m["lap_sec"], errors="coerce").dropna().shape[0])
            record_chr = df_c.loc[df_c["temps_val"].idxmin()]
            k_chr, k_rec_chr = st.columns([1, 2])
            if kpi_chr is not None:
                k_chr.metric(kpi_label_chr, f"{kpi_chr:.3f} s")
            with k_rec_chr:
                st.markdown(
                    f"**{label_record_chr} :** **{record_chr['temps_val']:.3f} s** "
                    f"— **{record_chr['ere']}** | **{int(record_chr['id_saison'])}** | **{record_chr['circuit_label']}**"
                )
                st.caption(
                    f"Calculé sur {nb_tours_chr:,} tours valides · {plage_txt}".replace(",", " ")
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
                    width='stretch',
                    hide_index=True,
                )