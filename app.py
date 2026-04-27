import streamlit as st
import pandas as pd
import requests
from io import StringIO
from datetime import datetime


# ======================================================
# Streamlit Secrets
# ======================================================

NEXTCLOUD_URL = st.secrets["NEXTCLOUD_URL"]
USERNAME = st.secrets["USERNAME"]
PASSWORD = st.secrets["PASSWORD"]


# ======================================================
# Requests Session
# ======================================================

session = requests.Session()
session.auth = (
    USERNAME,
    PASSWORD
)


# ======================================================
# CSV aus Nextcloud laden
# ======================================================

def load_data():

    try:

        r = session.get(
            NEXTCLOUD_URL,
            timeout=15
        )

        if r.status_code == 200 and r.text.strip():

            df = pd.read_csv(
                StringIO(
                    r.text
                )
            )

            if "Datum" not in df.columns:
                df["Datum"] = pd.NaT

            if "Betrag" not in df.columns:
                df["Betrag"] = 0

            if "Kategorie" not in df.columns:
                df["Kategorie"] = ""

            # Datentypen absichern
            df["Datum"] = pd.to_datetime(
                df["Datum"],
                errors="coerce"
            )

            df["Betrag"] = pd.to_numeric(
                df["Betrag"],
                errors="coerce"
            ).fillna(0)

            return df


        elif r.status_code == 404:

            return pd.DataFrame(
                columns=[
                    "Datum",
                    "Betrag",
                    "Kategorie"
                ]
            )

        else:

            st.warning(
                f"HTTP Fehler {r.status_code}"
            )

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


# ======================================================
# CSV speichern
# ======================================================

def save_data(df):

    try:

        csv_data = df.to_csv(
            index=False
        )

        r = session.put(
            NEXTCLOUD_URL,
            data=csv_data.encode(
                "utf-8"
            ),
            headers={
                "Content-Type":"text/csv"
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
                r.text[:300]
            )

            return False


    except Exception as e:

        st.error(
            f"Speicherfehler: {e}"
        )

        return False


# ======================================================
# Streamlit Setup
# ======================================================

st.set_page_config(
    page_title="Finanz Tracker",
    layout="centered"
)

st.title(
    "💰 Einnahmen / Ausgaben Tracker"
)


# ======================================================
# Daten laden
# ======================================================

df = load_data()


# ======================================================
# Summe
# ======================================================

if len(df) > 0:
    total = df["Betrag"].sum()
else:
    total = 0


st.subheader(
    "Gesamtübersicht"
)


if total > 0:

    st.markdown(
        f"""
        <h2 style='color:green'>
        + {total:.2f} €
        </h2>
        """,
        unsafe_allow_html=True
    )


elif total < 0:

    st.markdown(
        f"""
        <h2 style='color:red'>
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


# ======================================================
# Neue Einträge
# ======================================================

st.subheader(
    "➕ Neuer Eintrag"
)


betrag = st.number_input(
    "Betrag (+ Einnahme / - Ausgabe)",
    value=0.0,
    step=1.0
)

kategorie = st.text_input(
    "Kategorie"
)

datum = st.date_input(
    "Datum",
    value=datetime.today()
)


if st.button(
    "💾 Speichern"
):

    if betrag == 0:

        st.warning(
            "Betrag darf nicht 0 sein."
        )

        st.stop()


    neuer_eintrag = pd.DataFrame(
        {
            "Datum":[
                pd.to_datetime(
                    datum
                )
            ],

            "Betrag":[
                float(
                    betrag
                )
            ],

            "Kategorie":[
                kategorie
            ]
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



# ======================================================
# Tabelle
# ======================================================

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
        "Noch keine Einträge vorhanden."
    )



# ======================================================
# Monatsübersicht
# ======================================================

if len(df) > 0:

    st.subheader(
        "📈 Monatsübersicht"
    )

    df["Datum"] = pd.to_datetime(
        df["Datum"],
        errors="coerce"
    )

    df = df.dropna(
        subset=[
            "Datum"
        ]
    )

    if len(df) > 0:

        df["Monat"] = (
            df["Datum"]
            .dt.to_period("M")
            .astype(str)
        )

        monatssummen = (
            df.groupby(
                "Monat"
            )["Betrag"]
            .sum()
        )

        st.bar_chart(
            monatssummen
        )


# ======================================================
# Debug Test
# ======================================================

with st.expander(
    "🔧 Nextcloud Verbindung testen"
):

    if st.button(
        "Verbindung prüfen"
    ):

        try:

            r = session.get(
                NEXTCLOUD_URL,
                timeout=10
            )

            st.write(
                "HTTP:",
                r.status_code
            )

            if r.status_code in [
                200,
                404
            ]:

                st.success(
                    "Verbindung OK"
                )

            else:

                st.error(
                    "Zugang prüfen."
                )


        except Exception as e:

            st.error(
                e
            )
