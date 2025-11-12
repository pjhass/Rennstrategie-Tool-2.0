import streamlit as st
import pandas as pd
from datetime import datetime, timedelta

st.set_page_config(page_title="Rennstrategie Tool", layout="wide")

# -------------------- STATE INITIALISIERUNG --------------------
if "race_data" not in st.session_state:
    st.session_state.race_data = []
if "drivers" not in st.session_state:
    st.session_state.drivers = []
if "start_time" not in st.session_state:
    st.session_state.start_time = None
if "race_duration" not in st.session_state:
    st.session_state.race_duration = timedelta(hours=6)
if "race_running" not in st.session_state:
    st.session_state.race_running = False
if "current_driver" not in st.session_state:
    st.session_state.current_driver = None
if "driver_times" not in st.session_state:
    st.session_state.driver_times = {}

# -------------------- HEADER --------------------
st.title("🏁 Rennstrategie-Tool (Live mit Echtzeit & Strategie)")

# -------------------- SETUP VOR RENNSTART --------------------
if not st.session_state.race_running:
    st.header("Renneinstellungen")

    race_hours = st.number_input("Renndauer (Stunden)", 1, 24, 6)
    st.session_state.race_duration = timedelta(hours=race_hours)

    drivers_input = st.text_area("Fahrer (durch Komma getrennt)", "Janne, Max, Timo, Lukas")
    st.session_state.drivers = [d.strip() for d in drivers_input.split(",") if d.strip() != ""]

    for d in st.session_state.drivers:
        if d not in st.session_state.driver_times:
            st.session_state.driver_times[d] = timedelta()

    st.write("Gesamtdauer:", st.session_state.race_duration)
    track = st.selectbox("Rennstrecke", ["Meppen", "Nürburgring", "Zandvoort", "Assen", "Zolder", "Spa-Francorchamps"])
    avg_lap_time = st.number_input("Ø Rundenzeit (Sekunden)", 30, 300, 90)

    if st.button("🏎️ Rennen starten"):
        st.session_state.start_time = datetime.now()
        st.session_state.race_running = True
        st.session_state.current_driver = st.session_state.drivers[0]
        st.session_state.race_end = st.session_state.start_time + st.session_state.race_duration
        st.success(f"Rennen gestartet um {st.session_state.start_time.strftime('%H:%M:%S')}!")

# -------------------- WÄHREND DES RENNENS --------------------
else:
    st_autorefresh = st.experimental_rerun

    # --- Live Zeitdaten ---
    now = datetime.now()
    elapsed = now - st.session_state.start_time
    remaining = st.session_state.race_duration - elapsed
    remaining = max(timedelta(seconds=0), remaining)

    st.subheader("⏱️ Live-Status")
    st.metric("Verstrichene Zeit", str(elapsed).split(".")[0])
    st.metric("Verbleibende Zeit", str(remaining).split(".")[0])
    st.metric("Aktueller Fahrer", st.session_state.current_driver)

    # --- Automatische Neuberechnung der Strategie ---
    total_planned = st.session_state.race_duration
    total_driven = sum(st.session_state.driver_times.values(), timedelta())
    time_left = total_planned - total_driven
    drivers = st.session_state.drivers
    avg_stint = time_left / len(drivers) if len(drivers) > 0 else timedelta()

    strategy_data = []
    next_time = now
    for d in drivers:
        driven = st.session_state.driver_times.get(d, timedelta())
        next_time += avg_stint
        strategy_data.append({
            "Fahrer": d,
            "Bisher gefahren": str(driven).split(".")[0],
            "Geplante Restzeit": str(avg_stint).split(".")[0],
            "Voraussichtliche Boxzeit": next_time.strftime("%H:%M:%S")
        })

    st.subheader("📊 Aktuelle Strategie")
    st.dataframe(pd.DataFrame(strategy_data))

    # --- BOXENMODUS ---
    st.subheader("🧰 Boxenmodus")
    col1, col2 = st.columns(2)
    if col1.button("🟥 Boxenmodus starten"):
        st.session_state.box_start = datetime.now()
        st.info(f"Boxenstopp gestartet: {st.session_state.box_start.strftime('%H:%M:%S')}")

    if col2.button("🟩 Boxenmodus beenden"):
        st.session_state.box_end = datetime.now()
        box_dur = st.session_state.box_end - st.session_state.box_start

       