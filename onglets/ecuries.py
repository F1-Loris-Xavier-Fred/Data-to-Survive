import pandas as pd
import streamlit as st


def afficher(contexte: dict) -> None:
    debut, fin = contexte["annees"]
    exclure_tours_lents = contexte.get("exclure_tours_lents", False)

    st.subheader("Écuries engagées sur la période")
    st.markdown(
        f"Constructeurs présents en piste sur **{contexte['ere']}** ({debut}–{fin})."
    )

    df_laps = contexte.get("df_laps_filtres")
    df_ecuries = contexte.get("df_ecuries")

    if df_laps is None or df_laps.empty or "id_ecurie" not in df_laps.columns:
        st.info("Aucune donnée de tour disponible pour afficher les écuries sur ce périmètre.")
        return

    if (
        exclure_tours_lents
        and {"id_grand_prix", "id_lap"}.issubset(df_laps.columns)
    ):
        tour_max_gp = df_laps.groupby("id_grand_prix")["id_lap"].transform("max")
        df_laps = df_laps[(df_laps["id_lap"] > 2) & (df_laps["id_lap"] < tour_max_gp)].copy()

    if df_laps.empty:
        st.info("Aucun tour retenu après filtrage.")
        return

    agg_ecuries = (
        df_laps.groupby("id_ecurie", as_index=False)
        .agg(
            nb_tours=("id_lap", "count"),
            nb_gp=("id_grand_prix", "nunique"),
            nb_pilotes=("id_pilote", "nunique"),
        )
        .sort_values("nb_tours", ascending=False)
        .reset_index(drop=True)
    )

    if df_ecuries is not None and not df_ecuries.empty and "id_ecurie" in df_ecuries.columns:
        agg_ecuries = agg_ecuries.merge(df_ecuries, on="id_ecurie", how="left")

    st.metric("Écuries actives sur le périmètre", len(agg_ecuries))
    st.markdown("<br>", unsafe_allow_html=True)

    # Affichage en grille de cards (3 colonnes par ligne)
    cols_par_ligne = 3
    for i in range(0, len(agg_ecuries), cols_par_ligne):
        cols = st.columns(cols_par_ligne)
        for col, (_, row) in zip(cols, agg_ecuries.iloc[i : i + cols_par_ligne].iterrows()):
            with col:
                with st.container(border=True):
                    couleur = row.get("code_couleur")
                    if pd.notna(couleur) and str(couleur).startswith("#"):
                        st.markdown(
                            f"<div style='height:6px;border-radius:4px;background:{couleur};margin-bottom:8px;'></div>",
                            unsafe_allow_html=True,
                        )

                    url_logo = row.get("url_logo") if pd.notna(row.get("url_logo")) else row.get("url_img_ecurie")
                    if pd.notna(url_logo) and str(url_logo).startswith("http"):
                        st.image(str(url_logo), width=120)

                    nom = row.get("nom_ecurie") if pd.notna(row.get("nom_ecurie")) else f"Écurie #{row['id_ecurie']}"
                    st.markdown(f"### {nom}")
                    if pd.notna(row.get("id_pays")):
                        st.caption(f"Nationalité : **{row['id_pays']}**")

                    m1, m2, m3 = st.columns(3)
                    m1.metric("Grands Prix", int(row["nb_gp"]))
                    m2.metric("Pilotes", int(row["nb_pilotes"]))
                    m3.metric("Tours", f"{int(row['nb_tours']):,}".replace(",", " "))
