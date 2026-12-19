# === À EXÉCUTER DANS GOOGLE COLAB POUR RÉACTUALISER L\'APP STREAMLIT ===
# Principe : Colab met à jour les CSV dans data/ à partir de votre Excel/export, puis pousse sur GitHub.
# Streamlit Community Cloud redéploie l\'application automatiquement en quelques secondes.

from google.colab import userdata
import pandas as pd
import openpyxl, os

REPO_URL = "https://github.com/ORGANISATION/pestipedia-dashboard.git"  # à adapter
TOKEN = userdata.get("GITHUB_TOKEN")  # stocké dans les Secrets Colab (icône clé)
REPO_DIR = "pestipedia-dashboard"

if not os.path.exists(REPO_DIR):
    !git clone https://{TOKEN}@{REPO_URL.replace("https://", "")}

# 1. Exemple : convertir l\'onglet Saisie_CRPPE de votre Excel vers data/saisie_crppe.csv
EXCEL_PATH = "Dashboard_Pilotage_PESTIPEDIA_Financeur.xlsx"  # ou chemin Drive/Shareddrives
df_raw = pd.read_excel(EXCEL_PATH, sheet_name="Saisie_CRPPE", skiprows=3)

rename_map = {
    "CRPPE / Site": "crppe",
    "Pathologie": "pathologie",
    "Type de recrutement": "type_recrutement",
    "Profondeur rétrospectif\n(ex: n-1, n-2, 10 ans)": "retro_profondeur",
    "Début prospectif\n(date)": "prospectif_debut",
    "File active\n(patients)": "file_active",
    "Questionnaires\nenvoyés": "quest_envoyes",
    "Questionnaires\nreçus": "quest_recus",
    "Consultations\nindiquées": "cs_indiquees",
    "Consultations\nréalisées": "cs_realisees",
    "Démarches\nconseillées": "demarches_conseillees",
    "Démarches\nabouties (FIVP)": "demarches_abouties",
    "Profils professions\ndu père": "professions_pere",
    "Profils professions\nde la mère": "professions_mere",
    "ETP mobilisés\n(total CS)": "etp_mobilises",
    "Dernière maj /\nCommentaires": "commentaires",
}
df_clean = df_raw.rename(columns=rename_map)
df_clean = df_clean[df_clean["crppe"].notna()].copy()
df_clean.to_csv(f"{REPO_DIR}/data/saisie_crppe.csv", index=False)

# 2. Push vers GitHub -> mise à jour automatique de l\'app Streamlit
%cd {REPO_DIR}
!git config user.email "bot@pestipedia.local"
!git config user.name "Colab Sync"
!git add data/
!git commit -m "MAJ données PESTIPEDIA depuis Colab"
!git push
