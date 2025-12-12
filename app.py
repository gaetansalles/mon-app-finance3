import streamlit as st
import plotly.graph_objects as go
from fpdf import FPDF
from datetime import datetime
import re

# --- 1. CONFIGURATION ---
st.set_page_config(page_title="Profil Investisseur Pro", page_icon="💎", layout="wide")

# --- 2. DESIGN (CORRECTIF IPHONE) ---
st.markdown("""
<style>
    /* 1. FORCER LE FOND CLAIR */
    .stApp {
        background-color: #f4f6f9 !important;
    }
    
    /* 2. FORCER LE TEXTE EN GRIS FONCÉ (Contre le mode sombre iPhone) */
    h1, h2, h3, h4, h5, h6, p, li, div {
        color: #1f2937 !important;
    }
    
    /* 3. CORRIGER LES QUESTIONS (Radio Buttons) */
    .stRadio label {
        color: #1f2937 !important;
        font-weight: 500;
    }
    div[role="radiogroup"] {
        color: #1f2937 !important;
    }
    
    /* 4. DESIGN DES CARTES (Questions) */
    .question-card {
        background-color: #ffffff; 
        padding: 20px; 
        border-radius: 15px;
        border: 1px solid #e5e7eb; 
        margin-bottom: 20px;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.05);
    }
    
    /* 5. TEXTE INTERNE AUX CARTES */
    .question-card p, .question-card h3 {
        color: #1f2937 !important;
    }
    
    /* 6. SIDEBAR & BANQUES */
    .parrain-box {
        padding: 15px; border-radius: 10px; margin-bottom: 15px; text-align: center;
        box-shadow: 0 2px 5px rgba(0,0,0,0.1);
    }
    /* Bourso */
    .bourso {background-color: #fff0f7 !important; border: 1px solid #d63384;}
    .bourso h4 {color: #800040 !important;}
    .bourso p {color: #800040 !important;}
    .bourso div {color: #800040 !important;}
    
    /* Fortuneo */
    .fortuneo {background-color: #f0fdf4 !important; border: 1px solid #16a34a;}
    .fortuneo h4 {color: #064e3b !important;}
    .fortuneo p {color: #064e3b !important;}
    .fortuneo div {color: #064e3b !important;}

    /* BOUTONS LIENS */
    .bank-link {
        display: block; margin-top: 10px; padding: 10px; border-radius: 5px;
        text-decoration: none; font-weight: bold; font-size: 14px; text-align: center;
    }
    .btn-bourso {background-color: #d63384 !important; color: white !important;}
    .btn-fortuneo {background-color: #16a34a !important; color: white !important;}
    
    /* BOUTON PRINCIPAL */
    .stButton button {
        background: linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%) !important;
        color: white !important;
        border: none;
        font-size: 18px;
        padding: 15px;
    }
    .stButton button p {
        color: white !important; /* Force le texte du bouton en blanc */
    }
</style>
""", unsafe_allow_html=True)

# --- 3. DONNÉES ---
PARRAINAGE = {
    "Bourso": {"code": "GASA8477", "desc": "Compte + PEA (Frais mini)", "url": "https://www.boursobank.com/"},
    "Fortuneo": {"code": "13528376", "desc": "Assurance Vie & Gold Mastercard", "url": "https://www.fortuneo.fr/"}
}

SCORING_MAP = {
    "Tout de suite": 0, "Dans 2-3 ans": 2, "Dans 5-8 ans": 5, "Dans 15 ans ou Retraite": 10,
    "Rien du tout": 0, "J'ai un Livret A": 2, "Je connais les bases": 5, "J'investis déjà": 10,
    "Je vends tout (Panique)": 0, "Je m'inquiète": 3, "J'attends": 7, "Je renforce (Opportunité)": 10,
    "Variables / Instables": 0, "Précaires": 3, "Stables": 7, "Très confortables": 10,
    "Sécurité totale": 0, "Battre l'inflation": 4, "Performance dynamique": 8, "Rendement maximal": 10,
    "C'est dangereux": 0, "Sceptique": 2, "Curieux (5%)": 6, "Convaincu": 10,
    "Oui, totalement": 0, "Un peu": 3, "Non, pas du tout": 7, "J'aime l'adrénaline": 10
}

# --- 4. FONCTIONS ---
def calculer_profil_detaille(score_total, max_score):
    pct = score_total / max_score * 100
    if pct <= 25:
        nom = "Le Trouillard 🛡️"
        desc = "La sécurité avant tout. Vous préférez ne rien gagner plutôt que de perdre 1€."
        alloc = {"Fonds Euros / Livrets": 80, "Immo (SCPI)": 15, "Actions": 5, "Crypto": 0}
    elif pct <= 50:
        nom = "Le Pépère 🛋️"
        desc = "Un équilibre sain. Vous voulez battre l'inflation sans stresser."
        alloc = {"Fonds Euros": 40, "Immo": 30, "Actions (ETF World)": 25, "Crypto": 5}
    elif pct <= 75:
        nom = "L'Ambitieux 🚀"
        desc = "Vous visez la croissance à long terme et acceptez les secousses."
        alloc = {"Fonds Euros": 10, "Immo": 20, "Actions (ETF/Titres)": 60, "Crypto": 10}
    else:
        nom = "La Tête Brûlée 🔥"
        desc = "Le risque est votre ami. Vous cherchez la performance maximale."
        alloc = {"Cash": 5, "Immo Rendement": 10, "Actions (Tech/Levier)": 55, "Crypto": 30}
    return nom, desc, alloc

def generer_conseils(alloc, score_pct):
    conseils = []
    if alloc.get("Actions (ETF/Titres)", 0) > 40 or alloc.get("Actions (Tech/Levier)", 0) > 40:
        conseils.append("📈 **Bourse** : Ouvrez un **PEA chez BoursoBank**. Achetez des ETF MSCI World ou S&P500.")
    elif alloc.get("Actions (ETF World)", 0) > 0:
        conseils.append("📈 **Bourse** : Ouvrez un PEA pour prendre date et mettez un petit versement mensuel sur un ETF World.")
        
    if alloc["Crypto"] > 10:
        conseils.append("⚡ **Crypto** : Allocation dynamique (BTC + ETH + Solana). Attention à la volatilité.")
    elif alloc["Crypto"] > 0:
        conseils.append("⚡ **Crypto** : Juste un peu de Bitcoin (BTC) pour diversifier.")
        
    if score_pct > 60:
        conseils.append("🏢 **Immo** : Regardez le Crowdfunding immo pour viser du 9-10% sur courte durée.")
    else:
        conseils.append("🏢 **Immo** : Privilégiez les SCPI dans une Assurance Vie Fortuneo.")
    return conseils

def creer_pdf_pro(nom, desc, alloc, conseils):
    pdf = FPDF()
    pdf.add_page()
    def txt(t): return t.encode('latin-1', 'replace').decode('latin-1')

    pdf.set_font("Arial", 'B', 24)
    pdf.set_text_color(37, 99, 235)
    pdf.cell(0, 20, txt("RAPPORT INVESTISSEUR"), 0, 1, 'C')
    pdf.set_font("Arial", 'I', 10)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 10, txt(f"Généré le {datetime.now().strftime('%d/%m/%Y')}"), 0, 1, 'C')
    pdf.ln(10)
    
    pdf.set_fill_color(245, 247, 250)
    pdf.rect(10, 45, 190, 30, 'F')
    pdf.set_y(50)
    pdf.set_font("Arial", 'B', 18)
    pdf.set_text_color(0, 0, 0)
    pdf.cell(0, 10, txt(f"Profil : {re.sub(r'[^\w\s]', '', nom)}"), 0, 1, 'C')
    pdf.set_font("Arial", '', 12)
    pdf.set_xy(15, 60)
    pdf.multi_cell(180, 6, txt(desc), 0, 'C')
    pdf.ln(20)

    pdf.set_font("Arial", 'B', 14)
    pdf.set_text_color(255, 255, 255)
    pdf.set_fill_color(37, 99, 235)
    pdf.cell(0, 10, txt(" VOS CODES BONUS "), 0, 1, 'C', 1)
    pdf.ln(5)
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Arial", '', 12)
    pdf.cell(95, 12, txt(f"BoursoBank : {PARRAINAGE['Bourso']['code']}"), 1, 0, 'C')
    pdf.cell(95, 12, txt(f"Fortuneo : {PARRAINAGE['Fortuneo']['code']}"), 1, 1, 'C')
    pdf.ln(10)

    pdf.set_font("Arial", 'B', 14)
    pdf.cell(0, 10, txt("Allocation Recommandée"), 0, 1)
    pdf.set_font("Arial", '', 11)
    for k, v in alloc.items():
        if v > 0: pdf.cell(0, 8, txt(f"• {k} : {v}%"), 0, 1)
    pdf.ln(5)
    
    pdf.set_font("Arial", 'B', 14)
    pdf.cell(0, 10, txt("Stratégie détaillée"), 0, 1)
    pdf.set_font("Arial", '', 10)
    for c in conseils:
        c_clean = re.sub(r'[^\w\s,.%:-]', '', c.replace("**", ""))
        pdf.multi_cell(0, 6, txt(f"- {c_clean}"))
        pdf.ln(2)
    return pdf.output(dest='S').encode('latin-1')

# --- 5. SIDEBAR ---
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/4149/4149663.png", width=50)
    st.title("Mes Bonus")
    st.markdown("---")
    
    st.markdown(f"""
    <div class="parrain-box bourso">
        <h4 style="margin:0">BoursoBank</h4>
        <p style="font-size:13px; margin-bottom:5px;">{PARRAINAGE['Bourso']['desc']}</p>
        <div style="background:white; border:1px dashed #d63384; padding:5px; font-weight:bold;">
            {PARRAINAGE['Bourso']['code']}
        </div>
        <a href="{PARRAINAGE['Bourso']['url']}" target="_blank" class="bank-link btn-bourso">
            Ouvrir un compte ➜
        </a>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown(f"""
    <div class="parrain-box fortuneo">
        <h4 style="margin:0">Fortuneo</h4>
        <p style="font-size:13px; margin-bottom:5px;">{PARRAINAGE['Fortuneo']['desc']}</p>
        <div style="background:white; border:1px dashed #16a34a; padding:5px; font-weight:bold;">
            {PARRAINAGE['Fortuneo']['code']}
        </div>
        <a href="{PARRAINAGE['Fortuneo']['url']}" target="_blank" class="bank-link btn-fortuneo">
            Ouvrir un compte ➜
        </a>
    </div>
    """, unsafe_allow_html=True)

# --- 6. QUIZ ---
st.title("🎯 Profil Investisseur & Stratégie")
st.markdown("Répondez aux questions pour générer votre stratégie patrimoniale sur-mesure.")
st.write("")

c1, c2 = st.columns(2)

with c1:
    st.markdown('<div class="question-card">', unsafe_allow_html=True)
    st.subheader("1. Horizon de temps ⏳")
    q1 = st.radio("Quand aurez-vous besoin de cet argent ?", 
             ["Tout de suite", "Dans 2-3 ans", "Dans 5-8 ans", "Dans 15 ans ou Retraite"], key="q1")
    st.markdown('</div>', unsafe_allow_html=True)
    st.markdown('<div class="question-card">', unsafe_allow_html=True)
    st.subheader("2. Expérience 🧠")
    q2 = st.radio("Connaissez-vous la bourse ?", 
             ["Rien du tout", "J'ai un Livret A", "Je connais les bases", "J'investis déjà"], key="q2")
    st.markdown('</div>', unsafe_allow_html=True)
    st.markdown('<div class="question-card">', unsafe_allow_html=True)
    st.subheader("3. Psychologie 📉")
    q3 = st.radio("Si votre portefeuille fait -30% ?", 
             ["Je vends tout (Panique)", "Je m'inquiète", "J'attends", "Je renforce (Opportunité)"], key="q3")
    st.markdown('</div>', unsafe_allow_html=True)
    st.markdown('<div class="question-card">', unsafe_allow_html=True)
    st.subheader("4. Stabilité Pro 💼")
    q4 = st.radio("Vos revenus sont...", 
             ["Variables / Instables", "Précaires", "Stables", "Très confortables"], key="q4")
    st.markdown('</div>', unsafe_allow_html=True)

with c2:
    st.markdown('<div class="question-card">', unsafe_allow_html=True)
    st.subheader("5. Objectif 🎯")
    q5 = st.radio("Votre but principal ?", 
             ["Sécurité totale", "Battre l'inflation", "Performance dynamique", "Rendement maximal"], key="q5")
    st.markdown('</div>', unsafe_allow_html=True)
    st.markdown('<div class="question-card">', unsafe_allow_html=True)
    st.subheader("6. Crypto & Tech ⚡")
    q6 = st.radio("Votre avis sur le Bitcoin ?", 
             ["C'est dangereux", "Sceptique", "Curieux (5%)", "Convaincu"], key="q6")
    st.markdown('</div>', unsafe_allow_html=True)
    st.markdown('<div class="question-card">', unsafe_allow_html=True)
    st.subheader("7. Sommeil 💤")
    q7 = st.radio("La volatilité vous empêche de dormir ?", 
             ["Oui, totalement", "Un peu", "Non, pas du tout", "J'aime l'adrénaline"], key="q7")
    st.markdown('</div>', unsafe_allow_html=True)

# Calcul
total_score = (SCORING_MAP[q1] + SCORING_MAP[q2] + SCORING_MAP[q3] + 
               SCORING_MAP[q4] + SCORING_MAP[q5] + SCORING_MAP[q6] + SCORING_MAP[q7])
max_points = 70

st.write("---")

if st.button("🚀 GÉNÉRER MA STRATÉGIE"):
    nom, desc, alloc = calculer_profil_detaille(total_score, max_points)
    conseils = generer_conseils(alloc, (total_score/max_points)*100)
    
    st.markdown(f"<h2 style='text-align: center; color: #2563eb;'>🏆 {nom}</h2>", unsafe_allow_html=True)
    st.markdown(f"<p style='text-align: center; font-size:18px;'>{desc}</p>", unsafe_allow_html=True)
    
    r1, r2 = st.columns([1, 1])
    with r1:
        st.subheader("📊 Allocation Cible")
        labels = [k for k,v in alloc.items() if v > 0]
        values = [v for k,v in alloc.items() if v > 0]
        colors = ['#10b981', '#f59e0b', '#3b82f6', '#6366f1']
        fig = go.Figure(data=[go.Pie(labels=labels, values=values, hole=.5, marker=dict(colors=colors))])
        fig.update_layout(margin=dict(t=0,b=0,l=0,r=0), height=250, showlegend=True)
        st.plotly_chart(fig, use_container_width=True)

    with r2:
        st.subheader("📝 Plan d'action")
        for c in conseils: st.success(c, icon="✅")
            
    pdf_bytes = creer_pdf_pro(nom, desc, alloc, conseils)
    st.download_button("📥 Télécharger le Rapport PDF", data=pdf_bytes, file_name="Rapport_Investisseur.pdf", mime="application/pdf")
