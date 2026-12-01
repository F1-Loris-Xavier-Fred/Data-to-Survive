import pandas as pd
import streamlit as st


def _lap_time_vers_secondes(serie: pd.Series) -> pd.Series:
    td = pd.to_timedelta(serie.astype(str), errors="coerce")
    return td.dt.total_seconds()


def afficher(contexte: dict) -> None:
    debut, fin = contexte["annees"]
    st.subheader("Vitesse & Chronos en course")
    st.markdown(
        f"Analyse des chronos (`lap_time`) et longueurs de tour (`lap_length`) sur "
        f"**{contexte['ere']}** ({debut}–{fin})."
    )

    df_laps = contexte.get("df_laps")
    df_gp = contexte.get("df_grand_prix")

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
        "Actif (id_statu = 1)" if contexte["uniquement_termines"] else "Tous statuts",
    )

    if df_laps is None or df_laps.empty or df_gp is None or df_gp.empty:
        st.info("Aucune donnée de tour disponible pour les filtres sélectionnés.")
        return

    df_m = df_laps.merge(
        df_gp[["id_grand_prix", "id_saison", "id_circuit", "nom_grand_prix"]],
        on="id_grand_prix",
        how="inner",
    )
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