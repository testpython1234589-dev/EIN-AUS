import streamlit as st
import pandas as pd
import requests
from io import StringIO
from datetime import datetime

# ==========================================
# Secrets aus Streamlit Cloud
# ==========================================

NEXTCLOUD_URL = st.secrets["NEXTCLOUD_URL"]
USERNAME = st.secrets["USERNAME"]
PASSWORD = st.secrets["PASSWORD"]


# ==========================================
# Nextcloud CSV laden
# ==========================================

def load_data():

    try:
        r = requests.get(
            NEXTCLOUD_URL,
            auth=(USERNAME, PASSWORD),
            timeout=15
        )

        if r.status_code == 200 and r.text.strip():

            df = pd.read_csv(
                StringIO(r.text)
            )

            return df

        else:
            return pd.DataFrame(
                columns=[
                    "Datum",
                    "Betrag",
                    "Kategorie"
                ]
            )

    except Exception as e:

        st.error(
            f"Ladefehler: {e}"
        )

        return pd.DataFrame(
            columns=[
                "Datum",
                "Betrag",
                "Kategorie"
            ]
        )


# ==========================================
# Speichern nach Nextcloud
# ==========================================

def save_data(df):

    try:

        csv_data = df.to_csv(
            index=False
        )

        r = requests.put(
            NEXTCLOUD_URL,
            data=csv_data.encode("utf-8"),
            auth=(USERNAME, PASSWORD),
            headers={
                "Content-Type": "text/csv"
            },
            timeout=20
        )

        if r.status_code in [
            200,
            201,
            204
        ]:
            return True

        else:

            st.error(
                f"Speicherfehler HTTP {r.status_code}"
            )

            st.write(
                r.text[:500]
            )

            return False


    except Exception as e:

        st.error(
            f"Exception: {e}"
        )

        return False


# ==========================================
# App Layout
# ==========================================

st.set_page_config(
    page_title="Finanz Tracker",
    layout="centered"
)

st.title(
    "💰 Einnahmen / Ausgaben Tracker"
)


# Daten laden
df = load_data()


# ==========================================
# Summe
# ==========================================

if len(df) > 0:
    total = df["Betrag"].sum()
else:
    total = 0


st.subheader("Gesamtübersicht")

if total > 0:

    st.markdown(
        f"""
        <h2 style='color:green;'>
        + {total:.2f} €
        </h2>
        """,
        unsafe_allow_html=True
    )

elif total < 0:

    st.markdown(
        f"""
        <h2 style='color:red;'>
        {total:.2f} €
        </h2>
        """,
        unsafe_allow_html=True
    )

else:

    st.markdown(
        """
        <h2>0.00 €</h2>
        """,
        unsafe_allow_html=True
    )


# ==========================================
# Eingabebereich
# ==========================================

st.subheader(
    "➕ Neuer Eintrag"
)

betrag = st.number_input(
    "Betrag (+ Einnahme / - Ausgabe)",
    value=0.0,
    step=1.0
)

kategorie = st.text_input(
    "Kategorie",
    value=""
)

datum = st.date_input(
    "Datum",
    value=datetime.today()
)


if st.button(
    "💾 Speichern"
):

    neuer_eintrag = pd.DataFrame(
        {
            "Datum":[datum],
            "Betrag":[betrag],
            "Kategorie":[kategorie]
        }
    )

    df = pd.concat(
        [
            df,
            neuer_eintrag
        ],
        ignore_index=True
    )


    if save_data(df):

        st.success(
            "Eintrag gespeichert."
        )

        st.rerun()


# ==========================================
# Tabelle
# ==========================================

st.subheader(
    "📋 Einträge"
)

if len(df) > 0:

    st.dataframe(
        df.sort_values(
            by="Datum",
            ascending=False
        ),
        use_container_width=True
    )

else:

    st.info(
        "Noch keine Einträge."
    )


# ==========================================
# Debug Verbindung
# ==========================================

with st.expander(
    "🔧 Verbindung testen"
):

    if st.button(
        "Nextcloud Test"
    ):

        try:

            r = requests.get(
                NEXTCLOUD_URL,
                auth=(
                    USERNAME,
                    PASSWORD
                ),
                timeout=10
            )

            st.write(
                "HTTP:",
                r.status_code
            )

            if r.status_code == 200:
                st.success(
                    "Verbindung OK"
                )
            else:
                st.error(
                    "Problem mit Zugang."
                )

        except Exception as e:
            st.error(e)
