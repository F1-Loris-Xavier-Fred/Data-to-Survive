from datetime import datetime, timezone
from zoneinfo import ZoneInfo
import bcrypt
import streamlit as st

def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8"))


def enregistrer_tentative_login(nom_user: str, succes: bool, motif: str) -> None:
    """Enregistre une tentative de connexion (succès ou échec) dans Snowflake."""
    evenement = {
        "date_tentative": datetime.now(ZoneInfo("Europe/Paris")).strftime("%Y-%m-%d %H:%M:%S %Z"),
        "nom_user": (nom_user or "").strip() or "<vide>",
        "statut": "SUCCESS" if succes else "FAILED",
        "motif": motif,
    }

    # On ne garde l'historique en session que pour un admin
    user = st.session_state.get("user")
    if isinstance(user, dict) and str(user.get("role", "")).strip().lower() == "admin":
        historique = st.session_state.setdefault("login_logs", [])
        historique.append(evenement)
    else:
        st.session_state.pop("login_logs", None)

    conn = st.connection("snowflake")
    safe_date = evenement["date_tentative"].replace("'", "''")
    safe_user = evenement["nom_user"].replace("'", "''")
    safe_statut = evenement["statut"].replace("'", "''")
    safe_motif = evenement["motif"].replace("'", "''")

    sql = f"""
        INSERT INTO DTOS.GOLD.LOGIN_LOGS (DATE_TENTATIVE, NOM_USER, STATUT, MOTIF)
        VALUES ('{safe_date}', '{safe_user}', '{safe_statut}', '{safe_motif}')
    """

    raw_conn = conn.raw_connection
    cursor = raw_conn.cursor()
    try:
        cursor.execute(sql)
        raw_conn.commit()
    finally:
        cursor.close()


def verifier_connexion(nom_user: str, mdp_user: str) -> tuple[dict | None, str]:
    identifiant = (nom_user or "").strip()
    if not identifiant or not mdp_user:
        return None, "Identifiant ou mot de passe vide"

    conn = st.connection("snowflake")
    df = conn.query(
        """
        SELECT ID_USER, NOM_USER, MDP_USER, ROLE
        FROM DTOS.GOLD.USERS
        WHERE NOM_USER = :1
        """,
        params=[identifiant],
        ttl=0,
    )
    if df.empty:
        return None, "Utilisateur introuvable"

    df.columns = df.columns.str.upper()
    hash_en_base = df.iloc[0]["MDP_USER"]
    if verify_password(mdp_user, hash_en_base):
        return (
            {
                "id_user": int(df.iloc[0]["ID_USER"]),
                "nom_user": df.iloc[0]["NOM_USER"],
                "role": df.iloc[0]["ROLE"],
            },
            "Connexion réussie",
        )

    return None, "Mot de passe incorrect"


def gerer_acces() -> bool:
    """Affiche le formulaire de connexion si non connecté, ou le bouton de déconnexion en sidebar."""
    if "user" not in st.session_state:
        st.session_state["user"] = None

    if st.session_state["user"] is not None:
        user = st.session_state["user"]
        with st.sidebar:
            st.markdown(f"Connecté : **{user['nom_user']}** (`{user['role']}`)")
            if st.button("Se déconnecter", width="stretch"):
                st.session_state["user"] = None
                st.rerun()
        return True

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.title("Accès Data to Survive")
        with st.form("form_login"):
            nom = st.text_input("Identifiant")
            mdp = st.text_input("Mot de passe", type="password")
            if st.form_submit_button("Se connecter", width="stretch"):
                user_info, motif = verifier_connexion(nom, mdp)
                enregistrer_tentative_login(nom, succes=user_info is not None, motif=motif)
                if user_info:
                    st.session_state["user"] = user_info
                    st.rerun()
                else:
                    st.error("Identifiant ou mot de passe incorrect.")

    return False