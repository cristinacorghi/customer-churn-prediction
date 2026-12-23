import joblib
import pandas as pd
import streamlit as st

SOGLIA = 0.3

@st.cache_resource
def carica_modello():
    return joblib.load("models/modello_churn.joblib")

modello = carica_modello()

st.title("📞 Rischio abbandono cliente")
st.write("Inserisci i dati del cliente e scopri se è a rischio di andarsene.")

col1, col2 = st.columns(2)
with col1:
    tenure = st.slider("Da quanti mesi è cliente?", 0, 72, 12)
    contratto = st.selectbox("Contratto", ["Month-to-month", "One year", "Two year"])
    internet = st.selectbox("Internet", ["Fiber optic", "DSL", "No"])
    spesa = st.slider("Spesa mensile (€)", 18.0, 120.0, 70.0, step=1.0)
with col2:
    pagamento = st.selectbox("Metodo di pagamento", [
        "Electronic check", "Mailed check",
        "Bank transfer (automatic)", "Credit card (automatic)",
    ])
    sicurezza = st.selectbox("Sicurezza online", ["No", "Yes"])
    assistenza = st.selectbox("Assistenza tecnica", ["No", "Yes"])
    anziano = st.checkbox("Over 65")

if internet == "No":
    sicurezza = "No internet service"
    assistenza = "No internet service"
    altri_servizi = "No internet service"
else:
    altri_servizi = "No"

cliente = pd.DataFrame([{
    "gender": "Female",
    "SeniorCitizen": 1 if anziano else 0,
    "Partner": "No",
    "Dependents": "No",
    "tenure": tenure,
    "PhoneService": "Yes",
    "MultipleLines": "No",
    "InternetService": internet,
    "OnlineSecurity": sicurezza,
    "OnlineBackup": altri_servizi,
    "DeviceProtection": altri_servizi,
    "TechSupport": assistenza,
    "StreamingTV": altri_servizi,
    "StreamingMovies": altri_servizi,
    "Contract": contratto,
    "PaperlessBilling": "Yes",
    "PaymentMethod": pagamento,
    "MonthlyCharges": spesa,
    "TotalCharges": spesa * tenure,
}])

if st.button("Calcola il rischio"):
    p = modello.predict_proba(cliente)[0, 1]
    st.metric("Probabilità di andarsene", f"{p:.0%}")
    if p >= SOGLIA:
        st.error("🚨 Cliente a rischio: conviene contattarlo!")
    else:
        st.success("✅ Cliente tranquillo")