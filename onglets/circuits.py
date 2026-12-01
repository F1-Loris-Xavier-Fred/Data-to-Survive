import pandas as pd
import streamlit as st
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
LAYOUTS_DIR = ROOT_DIR / "assets" / "track_layouts"
# Sert pour l'import des .svg

CIRCUITS_LABELS = {
    "monza": "Monza",
    "monaco": "Monaco",
    "spa": "Spa-Francorchamps",
    "silverstone": "Silverstone",
    "suzuka": "Suzuka",
}

def get_dernier_layout(nom_circuit: str) -> Path | None:
    fichiers = list(LAYOUTS_DIR.glob(f"{nom_circuit}-*.svg"))
    if not fichiers:
        return None
    return max(fichiers, key=lambda p: int(p.stem.rsplit("-", 1)[1]))

def formater_nom_circuit(slug: str, nom_officiel: str | None = None) -> str:
    cle = str(slug).strip().lower()
    if cle in CIRCUITS_LABELS:
        return CIRCUITS_LABELS[cle]
    return nom_officiel or str(slug)


def afficher(contexte: dict) -> None:
    debut, fin = contexte["annees"]
    exclure_tours_lents = contexte.get("exclure_tours_lents", False)
    perimetre = contexte.get("perimetre_circuits", "Nos 5 circuits cibles")

    st.subheader("Circuits actifs sur la période")
    st.markdown(
        f"Tracés ayant accueilli au moins un Grand Prix sur **{contexte['ere']}** ({debut}–{fin})."
    )

    df_circuits = contexte.get("df_circuits")
    df_gp = contexte.get("df_grand_prix")
    df_laps = contexte.get("df_laps_filtres")

    if df_gp is None or df_gp.empty:
        st.info("Aucun circuit actif trouvé pour les filtres sélectionnés.")
        return

    if (
        exclure_tours_lents
        and df_laps is not None
        and not df_laps.empty
        and {"id_grand_prix", "id_lap"}.issubset(df_laps.columns)
    ):
        tour_max_gp = df_laps.groupby("id_grand_prix")["id_lap"].transform("max")
        df_laps = df_laps[(df_laps["id_lap"] > 2) & (df_laps["id_lap"] < tour_max_gp)].copy()

    gp_par_circuit = df_gp.groupby("id_circuit")["id_grand_prix"].nunique()
    if df_laps is not None and not df_laps.empty and "id_circuit" in df_laps.columns:
        laps_par_circuit = df_laps.groupby("id_circuit")["id_lap"].count()
    else:
        laps_par_circuit = pd.Series(dtype="int64")

    if perimetre == "Tous les circuits":
        df_c = pd.DataFrame({"id_circuit": sorted(df_gp["id_circuit"].dropna().unique())})
        if df_circuits is not None and not df_circuits.empty:
            df_c = df_c.merge(df_circuits, on="id_circuit", how="left")
    else:
        if df_circuits is None or df_circuits.empty:
            st.info("Le référentiel `circuits.csv` est introuvable ou vide.")
            return
        ids_gp_actifs = set(df_gp["id_circuit"].dropna().unique())
        df_c = df_circuits[df_circuits["id_circuit"].isin(ids_gp_actifs)].copy()

    if df_c.empty:
        st.info(f"Aucun circuit n'a disputé de Grand Prix entre {debut} et {fin}.")
        return

    df_c["nb_gp"] = df_c["id_circuit"].map(gp_par_circuit).fillna(0).astype(int)
    df_c["nb_tours"] = df_c["id_circuit"].map(laps_par_circuit).fillna(0).astype(int)

    df_c["circuit_affiche"] = df_c.apply(
        lambda r: (
            formater_nom_circuit(r["nom_circuit"], r.get("nom_officiel"))
            if pd.notna(r.get("nom_circuit"))
            else f"Circuit #{r['id_circuit']}"
        ),
        axis=1,
    )
    df_c = df_c.sort_values(["circuit_affiche", "id_circuit"]).reset_index(drop=True)

    cols_par_ligne = 3
    for i in range(0, len(df_c), cols_par_ligne):
        cols = st.columns(cols_par_ligne)
        for col, (_, row) in zip(cols, df_c.iloc[i : i + cols_par_ligne].iterrows()):
            with col:
                with st.container(border=True):
                    svg.path = get_dernier_layout(row.get("nom_circuit"))
                    if pd.notna(svg.path) and str(svg.path).startswith("http"):
                        st.image(str(svg.path), use_container_width=True)

                    st.markdown(f"### {row['circuit_affiche']}")
                    officiel = row.get("nom_officiel") if pd.notna(row.get("nom_officiel")) else "Référentiel courses/tours"
                    pays = row.get("id_pays") if pd.notna(row.get("id_pays")) else "—"
                    st.caption(f"{officiel} • Pays : **{pays}**")

                    m1, m2 = st.columns(2)
                    m1.metric("Grands Prix", int(row["nb_gp"]))
                    m2.metric("Tours retenus", f"{int(row['nb_tours']):,}".replace(",", " "))