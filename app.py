import streamlit as st
import pandas as pd
import requests
from datetime import datetime
from io import StringIO

# ==============================
# 🔐 Nextcloud Konfiguration
# ==============================


NEXTCLOUD_URL = st.secrets["NEXTCLOUD_URL"]
USERNAME = st.secrets["USERNAME"]
PASSWORD = st.secrets["PASSWORD"]

# ==============================
# 📥 CSV laden
# ==============================
def load_data():
    try:
        response = requests.get(NEXTCLOUD_URL, auth=(USERNAME, PASSWORD))
        if response.status_code == 200:
            data = StringIO(response.text)
            df = pd.read_csv(data)
        else:
            df = pd.DataFrame(columns=["Datum", "Betrag", "Kategorie"])
    except:
        df = pd.DataFrame(columns=["Datum", "Betrag", "Kategorie"])
    return df

# ==============================
# 📤 CSV speichern
# ==============================
def save_data(df):
    csv_data = df.to_csv(index=False)
    response = requests.put(NEXTCLOUD_URL, data=csv_data, auth=(USERNAME, PASSWORD))
    return response.status_code == 201 or response.status_code == 204

# ==============================
# 🖥️ Streamlit UI
# ==============================
st.set_page_config(page_title="Finanz Tracker", layout="centered")

st.title("💰 Einnahmen & Ausgaben Tracker")

# Daten laden
df = load_data()

# ==============================
# ➕ Eingabeformular
# ==============================
st.subheader("➕ Neuer Eintrag")

betrag = st.number_input("Betrag (+ Einnahme / - Ausgabe)", value=0.0, step=1.0)
kategorie = st.text_input("Kategorie", value="")
datum = st.date_input("Datum", value=datetime.today())

if st.button("💾 Speichern"):
    new_entry = pd.DataFrame({
        "Datum": [datum],
        "Betrag": [betrag],
        "Kategorie": [kategorie]
    })

    df = pd.concat([df, new_entry], ignore_index=True)

    if save_data(df):
        st.success("Gespeichert!")
    else:
        st.error("Fehler beim Speichern!")

# ==============================
# 📊 Tabelle anzeigen
# ==============================
st.subheader("📋 Alle Einträge")
st.dataframe(df, use_container_width=True)

# ==============================
# ➗ Summe berechnen
# ==============================
if st.button("📊 Summe berechnen"):
    if not df.empty:
        total = df["Betrag"].sum()

        if total > 0:
            st.markdown(f"<h2 style='color:green;'>💰 Gesamt: {total:.2f} €</h2>", unsafe_allow_html=True)
        elif total < 0:
            st.markdown(f"<h2 style='color:red;'>💸 Gesamt: {total:.2f} €</h2>", unsafe_allow_html=True)
        else:
            st.markdown(f"<h2>⚖️ Gesamt: {total:.2f} €</h2>", unsafe_allow_html=True)
    else:
        st.info("Keine Daten vorhanden.")
