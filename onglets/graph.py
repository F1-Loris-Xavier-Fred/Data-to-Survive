import pandas as pd
import streamlit as st


def _lap_time_vers_secondes(serie: pd.Series) -> pd.Series:
    s = serie.dropna().astype(str).str.strip()
    # Ajoute "00:" devant les temps au format M:SS.mmm (1 seul ':') pour pd.to_timedelta
    s_norm = s.where(s.str.count(":") >= 2, "00:" + s)
    td = pd.to_timedelta(s_norm, errors="coerce")
    return td.dt.total_seconds().reindex(serie.index)


def afficher(contexte: dict) -> None:
    debut, fin = contexte["annees"]
    exclure_tours_lents = contexte.get("exclure_tours_lents", False)

    st.subheader("Vitesse & Chronos en course")
    st.markdown(
        f"Analyse des chronos (`lap_time`) et longueurs de tour (`lap_length`) sur "
        f"**{contexte['ere']}** ({debut}–{fin})."
    )

    df_laps = contexte.get("df_laps_filtres")
    df_gp = contexte.get("df_grand_prix")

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

    if df_laps is not None and not df_laps.empty:
        secs = _lap_time_vers_secondes(df_laps["lap_time"]).dropna()
        if not secs.empty:
            chrono_moyen_sec = float(secs.mean())
        if "lap_length" in df_laps.columns:
            longs = pd.to_numeric(df_laps["lap_length"], errors="coerce").dropna()
            if not longs.empty:
                longueur_moy_km = float(longs.mean())

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Tours filtrés", f"{nb_tours:,}".replace(",", " "))
    col2.metric(
        "Temps moyen / tour",
        f"{chrono_moyen_sec:.3f} s" if chrono_moyen_sec is not None else "N/A",
    )
    col3.metric(
        "Longueur moy. tour",
        f"{longueur_moy_km:.3f} km" if longueur_moy_km is not None else "N/A",
    )
    col4.metric(
        "Filtre validés",
        "Actif (Finished / +Laps)" if contexte["uniquement_termines"] else "Tous statuts",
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

    df_m["lap_sec"] = _lap_time_vers_secondes(df_m["lap_time"])

    agg_saison = (
        df_m.groupby("id_saison", as_index=False)
        .agg(
            nb_tours=("id_lap", "count"),
            temps_moyen_s=("lap_sec", "mean"),
            longueur_moy_km=("lap_length", "mean"),
        )
        .sort_values("id_saison")
    )

    if not agg_saison["temps_moyen_s"].dropna().empty:
        st.markdown("#### Évolution du temps moyen au tour par saison (en secondes)")
        st.line_chart(
            agg_saison.set_index("id_saison")["temps_moyen_s"].dropna(),
            use_container_width=True,
        )

    st.dataframe(agg_saison, use_container_width=True, hide_index=True)
