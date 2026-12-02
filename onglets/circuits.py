import pandas as pd
import streamlit as st
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
LAYOUTS_DIR = ROOT_DIR / "assets" / "track_layouts"
# Sert pour l'import des .svg

NOMS_FORMATES_CIRCUITS = {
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

def formater_nom_circuit(nom_circuit: str | None, nom_officiel: str | None = None) -> str:
    slug = str(nom_circuit or "").strip().lower()
    if slug in NOMS_FORMATES_CIRCUITS:
        return NOMS_FORMATES_CIRCUITS[slug]
    if pd.notna(nom_officiel) and str(nom_officiel).strip():
        return str(nom_officiel).strip()
    if slug:
        return slug.replace("_", " ").replace("-", " ").title()
    return ""


def construire_mapping_circuits(
    df_circuits: pd.DataFrame | None,
    df_gp: pd.DataFrame | None = None,
) -> dict[int, str]:
    mapping: dict[int, str] = {}

    # 1. Repli sur le nom de Grand Prix majoritaire dans grand_prix.csv
    if df_gp is not None and not df_gp.empty and {"id_circuit", "nom_grand_prix"}.issubset(df_gp.columns):
        gp_tmp = df_gp[["id_circuit", "nom_grand_prix"]].dropna(subset=["id_circuit", "nom_grand_prix"]).copy()
        gp_tmp["id_circuit"] = pd.to_numeric(gp_tmp["id_circuit"], errors="coerce")
        gp_tmp["nom_grand_prix"] = gp_tmp["nom_grand_prix"].astype(str).str.strip()
        gp_tmp = gp_tmp.dropna(subset=["id_circuit"])
        gp_tmp = gp_tmp[gp_tmp["nom_grand_prix"] != ""]

        for cid, grp in gp_tmp.groupby("id_circuit"):
            modes = grp["nom_grand_prix"].mode()
            mapping[int(cid)] = str(modes.iloc[0]) if not modes.empty else str(grp["nom_grand_prix"].iloc[0])

    # 2. Priorité aux noms officiels / formatés de circuits.csv
    if df_circuits is not None and not df_circuits.empty and "id_circuit" in df_circuits.columns:
        c_tmp = df_circuits.copy()
        c_tmp["id_circuit"] = pd.to_numeric(c_tmp["id_circuit"], errors="coerce")
        for _, r in c_tmp.dropna(subset=["id_circuit"]).iterrows():
            cid = int(r["id_circuit"])
            if "label_circuit" in r and pd.notna(r["label_circuit"]) and str(r["label_circuit"]).strip():
                mapping[cid] = str(r["label_circuit"]).strip()
            else:
                lbl = formater_nom_circuit(r.get("nom_circuit", ""), r.get("nom_officiel"))
                if lbl:
                    mapping[cid] = lbl

    return mapping


def afficher(contexte: dict) -> None:
    debut, fin = contexte["annees"]
    exclure_tours_lents = contexte.get("exclure_tours_lents", False)

    st.subheader("Circuits actifs sur la période")
    st.markdown(
        f"Tracés ayant accueilli au moins un Grand Prix sur **{contexte['ere']}** ({debut}–{fin})."
    )

    df_laps = contexte.get("df_laps_filtres")
    df_gp = contexte.get("df_grand_prix")
    df_circuits = contexte.get("df_circuits")

    if df_laps is None or df_laps.empty or "id_circuit" not in df_laps.columns:
        st.info("Aucune donnée disponible pour afficher les circuits sur ce périmètre.")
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

    mapping_circuits = construire_mapping_circuits(df_circuits, df_gp)

    agg_circuits = (
        df_laps.dropna(subset=["id_circuit"])
        .groupby("id_circuit", as_index=False)
        .agg(
            nb_gp=("id_grand_prix", "nunique"),
            nb_tours=("id_lap", "count"),
        )
        .sort_values("nb_tours", ascending=False)
        .reset_index(drop=True)
    )

    if df_circuits is not None and not df_circuits.empty and "id_circuit" in df_circuits.columns:
        agg_circuits = agg_circuits.merge(df_circuits, on="id_circuit", how="left")

    cols_par_ligne = 3
    for i in range(0, len(agg_circuits), cols_par_ligne):
        cols = st.columns(cols_par_ligne)
        for col, (_, row) in zip(cols, agg_circuits.iloc[i : i + cols_par_ligne].iterrows()):
            cid = int(row["id_circuit"])
            nom_affiche = mapping_circuits.get(cid, f"Circuit #{cid}")
            dans_ref_circuits = pd.notna(row.get("nom_circuit")) or pd.notna(row.get("nom_officiel"))

            with col:
                with st.container(border=True):
                    svg.path = get_dernier_layout(row.get("nom_circuit"))
                    if pd.notna(svg.path) and str(svg.path).startswith("http"):
                        st.image(str(svg.path), use_container_width=True)

                    st.markdown(f"### {nom_affiche}")

                    if dans_ref_circuits:
                        nom_off = row.get("nom_officiel")
                        pays = row.get("id_pays") if pd.notna(row.get("id_pays")) else "—"
                        sous_titre = f"{nom_off} · Pays : **{pays}**" if pd.notna(nom_off) else f"Pays : **{pays}**"
                        st.caption(sous_titre)
                    else:
                        st.caption("Source : **grand_prix.csv**")

                    m1, m2 = st.columns(2)
                    m1.metric("Grands Prix", int(row["nb_gp"]))
                    m2.metric("Tours retenus", f"{int(row['nb_tours']):,}".replace(",", " "))