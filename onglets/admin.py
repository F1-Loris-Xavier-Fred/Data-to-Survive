import json
from pathlib import Path
import pandas as pd
import streamlit as st

LOGIN_LOG_PATH = Path("logs/login_logs.jsonl")


def _est_admin() -> bool:
    """Vérifie si l'utilisateur connecté possède le rôle admin."""
    for cle in ("user", "utilisateur", "current_user", "auth_user", "profil"):
        val = st.session_state.get(cle)
        if isinstance(val, dict):
            role = str(val.get("role", "")).strip().lower()
            if role:
                return role == "admin"

    role_direct = str(
        st.session_state.get("role")
        or st.session_state.get("user_role")
        or ""
    ).strip().lower()
    return role_direct == "admin"


def _charger_login_logs() -> pd.DataFrame:
    """Charge les logs de connexion uniquement pour un administrateur."""
    if not _est_admin():
        return pd.DataFrame(columns=["date_tentative", "nom_user", "statut", "motif"])

    lignes: list[dict] = []
    if LOGIN_LOG_PATH.exists():
        try:
            with LOGIN_LOG_PATH.open("r", encoding="utf-8") as f:
                for ligne in f:
                    ligne = ligne.strip()
                    if ligne:
                        lignes.append(json.loads(ligne))
        except Exception:
            lignes = []

    if not lignes and _est_admin():
        lignes = list(st.session_state.get("login_logs", []))

    if not lignes:
        return pd.DataFrame(columns=["date_tentative", "nom_user", "statut", "motif"])

    df_logs = pd.DataFrame(lignes)
    return df_logs.iloc[::-1].reset_index(drop=True)


@st.cache_data(ttl=300)
def _charger_table_users() -> pd.DataFrame:
    """Charge la table USERS depuis Snowflake."""
    conn = st.connection("snowflake")
    df = conn.query("SELECT NOM_USER, ROLE FROM DTOS.GOLD.USERS", ttl=300)
    df.columns = df.columns.str.lower()
    return df


def _afficher_section_logs() -> None:
    if not _est_admin():
        st.error("Accès refusé : les logs de connexion sont réservés aux administrateurs.")
        return

    st.markdown("### Logs de connexion")

    with st.expander("Logs",expanded=True):

        col1, col2 = st.columns([4, 1], vertical_alignment="center")

        with col1:
            st.markdown(
                """
                <style>
                div[data-testid="stButton"] > button {
                    margin-left: auto;
                    display: flex;
                }
                </style>
                """,
                unsafe_allow_html=True,
            )
            col_label, col_select = st.columns([1, 8], vertical_alignment="center")

            with col_label:
                st.markdown("**Statut**")
            with col_select:
                filtre_statut = st.selectbox(
                    "Statut",
                    options=["Tous", "SUCCESS", "FAILED"],
                    key="filtre_statut_logs",
                    label_visibility="collapsed",
                )

        with col2:
            st.markdown(
                """
                <style>
                div[data-testid="stButton"] > button {
                    margin-left: auto;
                    display: flex;
                }
                </style>
                """,
                unsafe_allow_html=True,
            )
            if st.button("Rafraîchir les logs", key="btn_refresh_login_logs"):
                st.rerun()
        
        df_logs = _charger_login_logs()
        if df_logs.empty:
            st.info("Aucune tentative de connexion enregistrée pour le moment.")
            return

        df_filtre = df_logs.copy()
        if filtre_statut != "Tous" and "statut" in df_filtre.columns:
            df_filtre = df_filtre[df_filtre["statut"].astype(str).str.upper() == filtre_statut]

        st.dataframe(df_filtre, width="stretch", hide_index=True)


def afficher() -> None:
    """Affiche l'onglet d'administration réservé aux utilisateurs admin."""
    st.subheader("Administration — Utilisateurs")

    if not _est_admin():
        st.error("Accès refusé : cet onglet est réservé aux administrateurs.")
        st.stop()

    try:
        df_users = _charger_table_users()
    except Exception as exc:
        st.error(f"Impossible de charger la table des utilisateurs : {exc}")
        return

    if df_users is None or df_users.empty:
        st.info("Aucun utilisateur trouvé dans la table `USERS`.")
    else:
        df_affichage = df_users.copy()
        recherche = st.text_input(
            "Rechercher un utilisateur",
            placeholder="Filtrer sur les colonnes affichées...",
            key="filtre_admin_users",
        ).strip().lower()

        if recherche:
            masque = df_affichage.apply(
                lambda ligne: ligne.astype(str).str.lower().str.contains(recherche, na=False).any(),
                axis=1,
            )
            df_affichage = df_affichage[masque]

        st.caption(f"{len(df_affichage)} utilisateur(s) affiché(s) sur {len(df_users)}")
        st.dataframe(df_affichage, width="stretch", hide_index=True)

    st.divider()
    _afficher_section_logs()