import streamlit as st
import plotly.graph_objects as go
from fpdf import FPDF
from datetime import datetime
import re

# --- 1. CONFIGURATION ---
st.set_page_config(page_title="Stratégie Patrimoniale 360", page_icon="🏛️", layout="wide")

# --- 2. CSS "LIGHT MODE" & MOBILE FRIENDLY ---
st.markdown("""
<style>
    .stApp {background-color: #f4f6f9 !important;}
    h1, h2, h3, p, li, div {color: #1f2937 !important;}
    .stRadio label {color: #1f2937 !important; font-weight: 500;}
    
    /* Cartes */
    .question-card {
        background-color: #ffffff; padding: 20px; border-radius: 15px;
        border: 1px solid #e5e7eb; margin-bottom: 20px;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.05);
    }
    
    /* Sidebar Banques */
    .parrain-box {
        padding: 15px; border-radius: 10px; margin-bottom: 15px; text-align: center;
        box-shadow: 0 2px 5px rgba(0,0,0,0.1);
    }
    .bourso {background-color: #fff0f7 !important; border: 1px solid #d63384;}
    .fortuneo {background-color: #f0fdf4 !important; border: 1px solid #16a34a;}
    
    .bank-link {
        display: block; margin-top: 10px; padding: 10px; border-radius: 5px;
        text-decoration: none; font-weight: bold; font-size: 14px; text-align: center;
    }
    .btn-bourso {background-color: #d63384 !important; color: white !important;}
    .btn-fortuneo {background-color: #16a34a !important; color: white !important;}
    
    /* Bouton Principal */
    .stButton button {
        background: linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%) !important;
        color: white !important; border: none; font-size: 18px; padding: 15px;
    }
    .stButton button p {color: white !important;}
    
    /* Phase Selector */
    div[data-baseweb="select"] > div {background-color: white !important; color: black !important;}
</style>
""", unsafe_allow_html=True)

# --- 3. DONNÉES PARRAINAGE ---
PARRAINAGE = {
    "Bourso": {"code": "GASA8477", "desc": "Le Top pour le PEA & Banque au quotidien", "url": "https://www.boursobank.com/"},
    "Fortuneo": {"code": "13528376", "desc": "Le Top pour l'Assurance Vie & Succession", "url": "https://www.fortuneo.fr/"}
}

# --- 4. LOGIQUE MÉTIER ---

def calculer_profil(phase, score):
    # Logique adaptée par phase
    pct = score / 40 * 100 # Score sur 40 points max par phase
    
    nom = ""
    desc = ""
    alloc = {}
    
    if phase == "Construction (Jeunes)":
        if pct < 30:
            nom = "L'Écureuil Prudent 🐿️"
            alloc = {"Livrets/Cash": 60, "Fonds Euro": 20, "Actions (ETF)": 20}
            desc = "Tu es jeune mais tu n'aimes pas le risque. On commence doucement."
        elif pct < 70:
            nom = "Le Bâtisseur 🏗️"
            alloc = {"Livrets": 20, "Actions (ETF World)": 60, "Crypto/Tech": 20}
            desc = "Tu as compris que le temps est ton allié. Tu construis pour le futur."
        else:
            nom = "La Tête Brûlée 🔥"
            alloc = {"Actions (ETF/Titres)": 60, "Crypto": 30, "Cash": 10}
            desc = "Full risque pour full performance. Attention aux virages !"
            
    elif phase == "Consolidation (Actifs 40-55 ans)":
        if pct < 30:
            nom = "Le Gestionnaire Serein 🛡️"
            alloc = {"Fonds Euro": 50, "Immo (SCPI)": 40, "Actions": 10}
            desc = "L'objectif est de sécuriser les acquis avant tout."
        elif pct < 70:
            nom = "Le Stratège Fiscal ⚖️"
            alloc = {"Fonds Euro": 30, "Immo (SCPI)": 30, "Actions/PER": 40}
            desc = "On optimise les impôts tout en préparant la retraite."
        else:
            nom = "L'Investisseur Dynamique 🚀"
            alloc = {"Immo": 20, "Actions/PER": 60, "Private Equity": 20}
            desc = "Vous voulez booster votre capital avant la retraite."

    elif phase == "Transmission (Seniors 60+)":
        if pct < 30:
            nom = "Le Protecteur 🏰"
            alloc = {"Fonds Euro (AV)": 80, "Obligations": 20, "Actions": 0}
            desc = "Transmission sécurisée, capital garanti pour les héritiers."
        elif pct < 70:
            nom = "Le Sage Rentier 👴"
            alloc = {"Fonds Euro (AV)": 50, "SCPI (Rente)": 40, "Actions (Dividendes)": 10}
            desc = "Un mix parfait entre sécurité et revenus réguliers."
        else:
            nom = "Le Patriarche Audacieux 🦁"
            alloc = {"Fonds Euro": 30, "SCPI": 30, "Actions Mondiales": 40}
            desc = "Vous transmettez du risque mesuré pour plus de gain à terme."
            
    return nom, desc, alloc

def generer_conseils(phase, alloc):
    conseils = []
    
    # CONSEILS JEUNES
    if phase == "Construction (Jeunes)":
        if alloc.get("Actions (ETF/Titres)", 0) > 0 or alloc.get("Actions (ETF World)", 0) > 0:
            conseils.append("📈 **Action N°1** : Ouvre un **PEA chez BoursoBank**. C'est l'enveloppe fiscale magique : 0% d'impôt sur les gains après 5 ans.")
            conseils.append("💡 **Stratégie** : Mets en place un virement auto (DCA) sur un ETF MSCI World (ex: iShares ou Amundi).")
        if alloc.get("Crypto", 0) > 0:
            conseils.append("⚡ **Crypto** : Reste sur les majeurs (BTC/ETH). Ne dépasse pas ce que tu peux perdre.")

    # CONSEILS ACTIFS
    elif phase == "Consolidation (Actifs 40-55 ans)":
        conseils.append("💼 **Impôts** : Si vous payez beaucoup d'impôts (TMI > 30%), ouvrez un **PER (Plan Épargne Retraite)**. Vos versements sont déduits de vos impôts aujourd'hui.")
        conseils.append("🏢 **Immobilier** : Intégrez des SCPI dans une Assurance Vie Fortuneo. C'est de l'immo sans gestion, avec fiscalité allégée.")
        conseils.append("🏦 **Banque** : Gardez BoursoBank pour réduire vos frais bancaires annuels au minimum.")

    # CONSEILS SENIORS
    elif phase == "Transmission (Seniors 60+)":
        conseils.append("🎁 **Succession** : La priorité est l'Assurance Vie (Fortuneo). Chaque bénéficiaire a droit à 152 500€ sans droits de succession (si versé avant 70 ans).")
        conseils.append("📅 **Urgence** : Si vous approchez de 70 ans, faites le plein de l'Assurance Vie maintenant !")
        if alloc.get("SCPI (Rente)", 0) > 0:
            conseils.append("💶 **Revenus** : Les SCPI de rendement peuvent vous verser des loyers trimestriels pour compléter la retraite.")

    return conseils

# --- 5. PDF GENERATOR ---
def creer_pdf(nom, desc, alloc, conseils, phase):
    pdf = FPDF()
    pdf.add_page()
    def txt(t): return t.encode('latin-1', 'replace').decode('latin-1')

    # Header
    pdf.set_font("Arial", 'B', 22)
    pdf.set_text_color(37, 99, 235)
    pdf.cell(0, 20, txt(f"BILAN PATRIMONIAL : {phase.upper().split('(')[0]}"), 0, 1, 'C')
    
    # Profil
    pdf.set_fill_color(240, 240, 240)
    pdf.rect(10, 35, 190, 30, 'F')
    pdf.set_y(40)
    pdf.set_font("Arial", 'B', 16)
    pdf.set_text_color(0, 0, 0)
    pdf.cell(0, 10, txt(f"Profil : {re.sub(r'[^\w\s]', '', nom)}"), 0, 1, 'C')
    pdf.set_font("Arial", 'I', 11)
    pdf.cell(0, 10, txt(desc), 0, 1, 'C')
    pdf.ln(15)

    # Offres (Contextualisées)
    pdf.set_font("Arial", 'B', 14)
    pdf.set_fill_color(37, 99, 235)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(0, 10, txt(" VOS OUTILS RECOMMANDÉS "), 0, 1, 'C', 1)
    pdf.ln(5)
    
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Arial", '', 11)
    
    msg_bourso = "Idéal pour le PEA et les frais réduits"
    msg_fortu = "Idéal pour l'Assurance Vie et la Succession"
    
    pdf.cell(95, 15, txt(f"BoursoBank ({msg_bourso})\nCode : {PARRAINAGE['Bourso']['code']}"), 1, 0, 'C')
    pdf.cell(95, 15, txt(f"Fortuneo ({msg_fortu})\nCode : {PARRAINAGE['Fortuneo']['code']}"), 1, 1, 'C')
    pdf.ln(10)

    # Alloc
    pdf.set_font("Arial", 'B', 14)
    pdf.cell(0, 10, txt("Allocation Stratégique"), 0, 1)
    pdf.set_font("Arial", '', 11)
    for k, v in alloc.items():
        if v > 0: pdf.cell(0, 8, txt(f"• {k} : {v}%"), 0, 1)
    pdf.ln(5)
    
    # Conseils
    pdf.set_font("Arial", 'B', 14)
    pdf.cell(0, 10, txt("Plan d'action"), 0, 1)
    pdf.set_font("Arial", '', 10)
    for c in conseils:
        clean = re.sub(r'[^\w\s,.%:-]', '', c.replace("**", ""))
        pdf.multi_cell(0, 6, txt(f"- {clean}"))
        pdf.ln(2)
        
    return pdf.output(dest='S').encode('latin-1')

# --- 6. SIDEBAR ---
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/4149/4149663.png", width=50)
    st.title("Bonus Ouverture")
    st.markdown("---")
    
    st.markdown(f"""
    <div class="parrain-box bourso">
        <h4 style="margin:0">BoursoBank</h4>
        <p style="font-size:12px; margin-bottom:5px;">{PARRAINAGE['Bourso']['desc']}</p>
        <div style="background:white; border:1px dashed #d63384; padding:5px; font-weight:bold;">
            {PARRAINAGE['Bourso']['code']}
        </div>
        <a href="{PARRAINAGE['Bourso']['url']}" target="_blank" class="bank-link btn-bourso">Ouvrir un compte ➜</a>
    </div>
    <div class="parrain-box fortuneo">
        <h4 style="margin:0">Fortuneo</h4>
        <p style="font-size:12px; margin-bottom:5px;">{PARRAINAGE['Fortuneo']['desc']}</p>
        <div style="background:white; border:1px dashed #16a34a; padding:5px; font-weight:bold;">
            {PARRAINAGE['Fortuneo']['code']}
        </div>
        <a href="{PARRAINAGE['Fortuneo']['url']}" target="_blank" class="bank-link btn-fortuneo">Ouvrir un compte ➜</a>
    </div>
    """, unsafe_allow_html=True)

# --- 7. UI PRINCIPALE ---

st.title("🎯 Stratégie Patrimoniale 360")
st.markdown("Une approche sur-mesure adaptée à votre étape de vie.")

# SÉLECTEUR DE PHASE
st.markdown("### 1. Quelle est votre situation actuelle ?")
phase_vie = st.radio("Sélectionnez votre profil :", 
    ["Construction (Jeunes)", "Consolidation (Actifs 40-55 ans)", "Transmission (Seniors 60+)"], 
    horizontal=False)

st.write("---")
st.markdown("### 2. Le Questionnaire")

score_final = 0

# --- QUESTIONNAIRE DYNAMIQUE ---

if phase_vie == "Construction (Jeunes)":
    c1, c2 = st.columns(2)
    with c1:
        st.markdown('<div class="question-card">', unsafe_allow_html=True)
        q_j1 = st.radio("Capacité d'épargne mensuelle ?", ["Juste 50€ (0)", "200-500€ (5)", "Plus de 1000€ (10)"])
        st.markdown('</div>', unsafe_allow_html=True)
        st.markdown('<div class="question-card">', unsafe_allow_html=True)
        q_j2 = st.radio("Votre vision de la crypto ?", ["Arnaque (0)", "Curieux (5)", "Convaincu (10)"])
        st.markdown('</div>', unsafe_allow_html=True)
    with c2:
        st.markdown('<div class="question-card">', unsafe_allow_html=True)
        q_j3 = st.radio("Si la bourse perd 40% ?", ["Je vends tout (0)", "J'attends (5)", "Je rachète ! (10)"])
        st.markdown('</div>', unsafe_allow_html=True)
        st.markdown('<div class="question-card">', unsafe_allow_html=True)
        q_j4 = st.radio("Objectif principal ?", ["Sécurité (0)", "Achat Immo (5)", "Richesse future (10)"])
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Calcul simple (somme des valeurs entre parenthèses)
    def calc(txt): return int(re.search(r'\((\d+)\)', txt).group(1))
    score_final = calc(q_j1) + calc(q_j2) + calc(q_j3) + calc(q_j4)

elif phase_vie == "Consolidation (Actifs 40-55 ans)":
    c1, c2 = st.columns(2)
    with c1:
        st.markdown('<div class="question-card">', unsafe_allow_html=True)
        q_a1 = st.radio("Votre pression fiscale (Impôts) ?", ["Faible (0)", "Moyenne (5)", "Étouffante (10)"])
        st.markdown('</div>', unsafe_allow_html=True)
        st.markdown('<div class="question-card">', unsafe_allow_html=True)
        q_a2 = st.radio("Propriétaire de votre résidence ?", ["Non (0)", "En cours (5)", "Oui, payée (10)"])
        st.markdown('</div>', unsafe_allow_html=True)
    with c2:
        st.markdown('<div class="question-card">', unsafe_allow_html=True)
        q_a3 = st.radio("Horizon Retraite ?", ["Dans 5 ans (0)", "Dans 10 ans (5)", "Dans 20 ans (10)"])
        st.markdown('</div>', unsafe_allow_html=True)
        st.markdown('<div class="question-card">', unsafe_allow_html=True)
        q_a4 = st.radio("Tolérance au risque ?", ["Nulle (0)", "Modérée (5)", "Élevée (10)"])
        st.markdown('</div>', unsafe_allow_html=True)

    def calc(txt): return int(re.search(r'\((\d+)\)', txt).group(1))
    score_final = calc(q_a1) + calc(q_a2) + calc(q_a3) + calc(q_a4)

elif phase_vie == "Transmission (Seniors 60+)":
    c1, c2 = st.columns(2)
    with c1:
        st.markdown('<div class="question-card">', unsafe_allow_html=True)
        q_s1 = st.radio("Priorité principale ?", ["Sécuriser le capital (0)", "Revenus complémentaires (5)", "Transmettre aux enfants (10)"])
        st.markdown('</div>', unsafe_allow_html=True)
        st.markdown('<div class="question-card">', unsafe_allow_html=True)
        q_s2 = st.radio("Avez-vous préparé la succession ?", ["Non (0)", "Un peu (Assurance Vie) (5)", "Tout est prêt (Donations) (10)"])
        st.markdown('</div>', unsafe_allow_html=True)
    with c2:
        st.markdown('<div class="question-card">', unsafe_allow_html=True)
        q_s3 = st.radio("Besoin de liquidités immédiates ?", ["Oui, besoin vital (0)", "Ça dépend (5)", "Non, retraite confortable (10)"])
        st.markdown('</div>', unsafe_allow_html=True)
        st.markdown('<div class="question-card">', unsafe_allow_html=True)
        q_s4 = st.radio("Expérience financière ?", ["Livret A uniquement (0)", "Classique (5)", "Expert (10)"])
        st.markdown('</div>', unsafe_allow_html=True)

    def calc(txt): return int(re.search(r'\((\d+)\)', txt).group(1))
    score_final = calc(q_s1) + calc(q_s2) + calc(q_s3) + calc(q_s4)

st.write("---")

if st.button("🚀 ANALYSER MA SITUATION"):
    nom, desc, alloc = calculer_profil(phase_vie, score_final)
    conseils = generer_conseils(phase_vie, alloc)
    
    st.markdown(f"<h2 style='text-align: center; color: #2563eb;'>{nom}</h2>", unsafe_allow_html=True)
    st.markdown(f"<p style='text-align: center; font-size:18px;'>{desc}</p>", unsafe_allow_html=True)
    
    col1, col2 = st.columns([1, 1])
    with col1:
        st.subheader("📊 Allocation Recommandée")
        labels = [k for k,v in alloc.items() if v > 0]
        values = [v for k,v in alloc.items() if v > 0]
        fig = go.Figure(data=[go.Pie(labels=labels, values=values, hole=.5)])
        fig.update_layout(height=250, margin=dict(t=0,b=0,l=0,r=0))
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("📝 Stratégie & Produits")
        for c in conseils: st.success(c, icon="✅")
            
    pdf_bytes = creer_pdf(nom, desc, alloc, conseils, phase_vie)
    st.download_button("📥 Télécharger le Bilan PDF", data=pdf_bytes, file_name="Bilan_Patrimonial.pdf", mime="application/pdf")
