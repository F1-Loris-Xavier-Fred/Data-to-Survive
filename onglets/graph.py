import pandas as pd
import plotly.express as px
import streamlit as st
from onglets.circuits import formater_nom_circuit

ERES_REPERES = [
    ("V10", 1997, 2005, "rgba(255, 255, 255, 0.03)"),
    ("V8", 2006, 2013, "rgba(255, 255, 255, 0.06)"),
    ("V6 Hybride", 2014, 2016, "rgba(255, 255, 255, 0.03)"),
    ("Aéro", 2017, 2021, "rgba(255, 255, 255, 0.06)"),
    ("Effet de sol", 2022, 2025, "rgba(255, 255, 255, 0.03)"),
]


def _lap_time_vers_secondes(serie: pd.Series) -> pd.Series:
    s = serie.dropna().astype(str).str.strip()
    s_norm = s.where(s.str.count(":") >= 2, "00:" + s)
    td = pd.to_timedelta(s_norm, errors="coerce")
    return td.dt.total_seconds().reindex(serie.index)


def _ajouter_bandes_eres(fig, debut: int, fin: int) -> None:
    for nom_ere, a_deb, a_fin, couleur in ERES_REPERES:
        x0 = max(debut, a_deb) - 0.5
        x1 = min(fin, a_fin) + 0.5
        if x0 < x1:
            fig.add_vrect(
                x0=x0,
                x1=x1,
                fillcolor=couleur,
                line_width=0,
                layer="below",
            )
            milieu = (max(debut, a_deb) + min(fin, a_fin)) / 2
            if debut <= milieu <= fin:
                fig.add_annotation(
                    x=milieu,
                    y=1.0,
                    yref="paper",
                    text=nom_ere,
                    showarrow=False,
                    yshift=12,
                    font={"size": 10, "color": "#B8C0CC"},
                )


def _tracer_courbe_circuit_seul(
    df_circuit: pd.DataFrame,
    col_y: str,
    titre_y: str,
    debut: int,
    fin: int,
    hover_cols: dict,
) -> None:
    fig = px.line(
        df_circuit,
        x="id_saison",
        y=col_y,
        markers=True,
        labels={
            "id_saison": "Saison",
            col_y: titre_y,
        },
        hover_data=hover_cols,
    )
    fig.update_traces(
        line={"width": 2.4},
        marker={"size": 5},
        hovertemplate=(
            "Saison %{x}<br>"
            f"{titre_y} : <b>%{{y:.2f}}</b><extra></extra>"
        ),
    )
    _ajouter_bandes_eres(fig, debut, fin)
    fig.update_xaxes(
        dtick=2,
        tickformat="d",
        showgrid=True,
        gridcolor="rgba(255,255,255,0.08)",
        zeroline=False,
    )
    fig.update_yaxes(
        showgrid=True,
        gridcolor="rgba(255,255,255,0.12)",
        zeroline=False,
    )
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={"color": "#FFFFFF", "size": 11},
        showlegend=False,
        margin={"l": 15, "r": 15, "t": 34, "b": 15},
        height=320,
    )
    st.plotly_chart(fig, use_container_width=True)


def afficher(contexte: dict) -> None:
    debut, fin = contexte["annees"]
    exclure_tours_lents = contexte.get("exclure_tours_lents", False)
    ere = str(contexte.get("ere", "")).strip()
    plage_txt = f"{debut}–{fin}" if debut != fin else f"{debut}"

    st.subheader("Vitesse & Chronos en course")
    if ere and plage_txt not in ere:
        st.markdown(
            f"Analyse des chronos (`lap_time`), vitesses moyennes et longueurs de tour "
            f"(`lap_length`) sur **{ere}** ({plage_txt})."
        )
    else:
        st.markdown(
            f"Analyse des chronos (`lap_time`), vitesses moyennes et longueurs de tour "
            f"(`lap_length`) sur **{ere or plage_txt}**."
        )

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
    chrono_moyen_sec = None
    longueur_moy_km = None
    vitesse_moy_kmh = None

    if df_laps is not None and not df_laps.empty:
        secs = _lap_time_vers_secondes(df_laps["lap_time"])
        secs_valides = secs.dropna()
        if not secs_valides.empty:
            chrono_moyen_sec = float(secs_valides.mean())

        if "lap_length" in df_laps.columns:
            longs = pd.to_numeric(df_laps["lap_length"], errors="coerce")
            longs_valides = longs.dropna()
            if not longs_valides.empty:
                longueur_moy_km = float(longs_valides.mean())

            vitesses = ((longs / secs) * 3600.0).replace([float("inf"), float("-inf")], pd.NA).dropna()
            if not vitesses.empty:
                vitesse_moy_kmh = float(vitesses.mean())

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Tours filtrés", f"{nb_tours:,}".replace(",", " "))
    col2.metric(
        "Temps moyen / tour",
        f"{chrono_moyen_sec:.3f} s" if chrono_moyen_sec is not None else "N/A",
    )
    col3.metric(
        "Vitesse moy. / tour",
        f"{vitesse_moy_kmh:.1f} km/h" if vitesse_moy_kmh is not None else "N/A",
    )
    col4.metric(
        "Longueur moy. tour",
        f"{longueur_moy_km:.3f} km" if longueur_moy_km is not None else "N/A",
    )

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

    mapping_circuits = {}
    if df_circuits is not None and not df_circuits.empty and "id_circuit" in df_circuits.columns:
        df_c_ref = df_circuits.copy()
        df_c_ref["id_circuit"] = pd.to_numeric(df_c_ref["id_circuit"], errors="coerce")
        for _, r in df_c_ref.dropna(subset=["id_circuit"]).iterrows():
            cid = int(r["id_circuit"])
            if "label_circuit" in r and pd.notna(r["label_circuit"]) and str(r["label_circuit"]).strip():
                mapping_circuits[cid] = str(r["label_circuit"]).strip()
            else:
                mapping_circuits[cid] = formater_nom_circuit(
                    r.get("nom_circuit", ""), r.get("nom_officiel")
                )

    if "nom_grand_prix" in df_m.columns:
        gp_noms = (
            df_m.dropna(subset=["id_circuit", "nom_grand_prix"])
            .groupby("id_circuit")["nom_grand_prix"]
            .first()
            .to_dict()
        )
    else:
        gp_noms = {}

    def _resoudre_nom(cid_val):
        if pd.isna(cid_val):
            return "Circuit inconnu"
        cid = int(cid_val)
        if cid in mapping_circuits:
            return mapping_circuits[cid]
        if cid in gp_noms:
            return str(gp_noms[cid]).replace(" Grand Prix", "")
        return f"Circuit #{cid}"

    df_m["circuit_label"] = df_m["id_circuit"].apply(_resoudre_nom)

    agg_base = (
        df_m.dropna(subset=["id_saison", "circuit_label"])
        .groupby(["id_saison", "circuit_label"], as_index=False)
        .agg(
            nb_tours=("id_lap", "count"),
            vitesse_moy_kmh=("vitesse_kmh", "mean"),
            temps_moyen_s=("lap_sec", "mean"),
            longueur_moy_km=("lap_length_num", "mean"),
        )
        .sort_values(["circuit_label", "id_saison"])
    )
    if agg_base.empty:
        st.info("Aucune donnée agrégée disponible pour les filtres sélectionnés.")
        return

    agg_base["id_saison"] = agg_base["id_saison"].astype(int)
    circuits_liste = sorted(agg_base["circuit_label"].unique())

    sous_onglet_vitesse, sous_onglet_chronos = st.tabs(["Vitesse (km/h)", "Chronos (s)"])

    with sous_onglet_vitesse:
        df_v = agg_base.dropna(subset=["vitesse_moy_kmh"]).copy()
        if df_v.empty:
            st.info("Vitesse moyenne indisponible (longueur de tour manquante).")
        else:
            for i in range(0, len(circuits_liste), 2):
                cols = st.columns(2)
                for col, circuit in zip(cols, circuits_liste[i : i + 2]):
                    df_c_sub = df_v[df_v["circuit_label"] == circuit]
                    if df_c_sub.empty:
                        continue
                    with col:
                        st.markdown(f"#### {circuit} — Vitesse moyenne (km/h)")
                        _tracer_courbe_circuit_seul(
                            df_c_sub,
                            col_y="vitesse_moy_kmh",
                            titre_y="Vitesse moyenne (km/h)",
                            debut=debut,
                            fin=fin,
                            hover_cols={
                                "nb_tours": True,
                                "vitesse_moy_kmh": ":.1f",
                                "temps_moyen_s": ":.3f",
                                "longueur_moy_km": ":.3f",
                            },
                        )
            with st.expander("Voir le tableau des vitesses"):
                st.dataframe(
                    df_v[["id_saison", "circuit_label", "nb_tours", "vitesse_moy_kmh", "longueur_moy_km"]],
                    use_container_width=True,
                    hide_index=True,
                )

    with sous_onglet_chronos:
        df_c = agg_base.dropna(subset=["temps_moyen_s"]).copy()
        if df_c.empty:
            st.info("Temps au tour indisponible.")
        else:
            for i in range(0, len(circuits_liste), 2):
                cols = st.columns(2)
                for col, circuit in zip(cols, circuits_liste[i : i + 2]):
                    df_c_sub = df_c[df_c["circuit_label"] == circuit]
                    if df_c_sub.empty:
                        continue
                    with col:
                        st.markdown(f"#### {circuit} — Temps moyen au tour (s)")
                        _tracer_courbe_circuit_seul(
                            df_c_sub,
                            col_y="temps_moyen_s",
                            titre_y="Temps moyen au tour (s)",
                            debut=debut,
                            fin=fin,
                            hover_cols={
                                "nb_tours": True,
                                "temps_moyen_s": ":.3f",
                                "vitesse_moy_kmh": ":.1f",
                                "longueur_moy_km": ":.3f",
                            },
                        )
            with st.expander("Voir le tableau des chronos"):
                st.dataframe(
                    df_c[["id_saison", "circuit_label", "nb_tours", "temps_moyen_s", "longueur_moy_km"]],
                    use_container_width=True,
                    hide_index=True,
                )