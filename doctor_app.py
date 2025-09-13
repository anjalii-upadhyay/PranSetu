import streamlit as st
import datetime

# ---- Mock Data ----
mock_patients = {
    "P001": {"name": "Ravi Kumar", "age": 45, "gender": "Male"},
    "P002": {"name": "Anjali Sharma", "age": 32, "gender": "Female"},
    "P003": {"name": "Amit Verma", "age": 60, "gender": "Male"},
}

mock_history = {
    "P001": ["2023-12-10: Diabetes - Metformin", "2024-05-12: Hypertension - Amlodipine"],
    "P002": ["2024-01-15: Asthma - Inhaler", "2024-07-20: Migraines - Paracetamol"],
    "P003": ["2024-02-25: Arthritis - Ibuprofen"],
}

disease_codes = {
    "Diabetes": {"NAMASTE": "N-101", "ICD11": "5A11"},
    "Hypertension": {"NAMASTE": "N-102", "ICD11": "BA00"},
    "Asthma": {"NAMASTE": "N-103", "ICD11": "CA23"},
    "Tuberculosis": {"NAMASTE": "N-104", "ICD11": "1B12"},
    "COVID-19": {"NAMASTE": "N-105", "ICD11": "RA01"},
}

suggestions = {
    "Diabetes": ["Metformin (side effect: nausea)", "Insulin therapy"],
    "Hypertension": ["Amlodipine (side effect: swelling)", "Lifestyle modification"],
    "Asthma": ["Inhaler - Salbutamol", "Avoid allergens"],
    "Tuberculosis": ["Rifampicin + Isoniazid (side effect: liver issues)"],
    "COVID-19": ["Paracetamol", "Rest & Fluids"],
}

# ---- Page Config ----
st.set_page_config(page_title="Doctor Portal - PranSetu", page_icon="🩺", layout="wide")

# ---- State ----
if "page" not in st.session_state:
    st.session_state.page = "login"
if "records" not in st.session_state:
    st.session_state.records = []  # patient uploaded reports

# ---- Centering Utility ----
def center_container(width=700):
    left, center, right = st.columns([1, 2, 1])
    with center:
        st.container()
    return center

# ------------------------------------ Login Page -----------------------------------
if st.session_state.page == "login":
    with center_container():
        st.title("🔐 Doctor Login - PranSetu")
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        if st.button("Login"):
            if username:
                st.session_state.page = "dashboard"
                st.success(f"Welcome Dr. {username}!")
                st.rerun()
            else:
                st.error("Enter username")


# ---------------------------------- Dashboard ---------------------------------
elif st.session_state.page == "dashboard":
    with center_container():
        st.title("👨‍⚕️ Doctor Dashboard - PranSetu")

        col1, col2 = st.columns([3, 1])

        # Expanded diseases (merge new + old)
        expanded_diseases = {
            "Diabetes Type 1": {"NAMASTE": "N-201", "ICD11": "5A10"},
            "Diabetes Type 2": {"NAMASTE": "N-202", "ICD11": "5A11"},
            "Gestational Diabetes": {"NAMASTE": "N-203", "ICD11": "5A12"},
            "Pre-diabetes": {"NAMASTE": "N-204", "ICD11": "5A13"},
            "Secondary Diabetes": {"NAMASTE": "N-205", "ICD11": "5A14"},
            **disease_codes,
        }

        with col1:
            search_query = st.text_input(
                "Search Disease", st.session_state.get("search_query", "")
            )

            matches = []
            if search_query:
                matches = [d for d in expanded_diseases if search_query.lower() in d.lower()]

            # Case A: Doctor is typing (not pressed enter, not exact match)
            if search_query and matches and search_query not in expanded_diseases and not st.session_state.get("enter_pressed", False):
                st.write("**Suggestions:**")
                for m in matches[:5]:
                    if st.button(f"➡️ {m}"):
                        st.session_state.search_query = m
                        st.session_state.matches = [m]
                        st.session_state.enter_pressed = False
                        st.rerun()

            # Case B: Doctor presses Enter (partial word) → Show Table
            if st.session_state.get("enter_pressed", False) or (search_query in expanded_diseases):
                if matches:
                    st.write("**Relevant Diseases:**")
                    import pandas as pd
                    df = pd.DataFrame([
                        {
                            "Disease Name": m,
                            "NAMASTE Code": expanded_diseases[m]["NAMASTE"],
                            "ICD-11 Code": expanded_diseases[m]["ICD11"]
                        }
                        for m in matches
                    ])
                    st.dataframe(df, use_container_width=True)

                    for m in matches:
                        if st.button(f"🔍 Open {m}"):
                            st.session_state.page = "diagnosis"
                            st.session_state.selected_disease = m
                            st.session_state.enter_pressed = False
                            st.rerun()
                else:
                    st.warning("No matching diseases found.")

        # Reset enter flag when typing again
        if st.session_state.get("search_query") != search_query:
            st.session_state.enter_pressed = False

        # Capture Enter key (trick: compare with previous)
        if st.session_state.get("search_query") == search_query and matches and search_query not in expanded_diseases:
            st.session_state.enter_pressed = True

        # Right column - Patient ID
        with col2:
            pid = st.text_input("Enter Patient ID")
            if pid and pid in mock_patients:
                st.success("Patient Found ✅")
                st.session_state.current_patient = pid
            elif pid:
                st.error("Patient not found")


# ---------------------------- Diagnosis Tab -------------------------------
elif st.session_state.page == "diagnosis":
    st.title(f"📝 Diagnosis - {st.session_state.selected_disease}")

    # Use expanded dictionary
    expanded_diseases = {
        "Diabetes Type 1": {"NAMASTE": "N-201", "ICD11": "5A10"},
        "Diabetes Type 2": {"NAMASTE": "N-202", "ICD11": "5A11"},
        "Gestational Diabetes": {"NAMASTE": "N-203", "ICD11": "5A12"},
        "Pre-diabetes": {"NAMASTE": "N-204", "ICD11": "5A13"},
        "Secondary Diabetes": {"NAMASTE": "N-205", "ICD11": "5A14"},
        **disease_codes,
    }

    disease = st.session_state.selected_disease
    pid = st.session_state.get("current_patient", None)

    if disease in expanded_diseases:
        codes = expanded_diseases[disease]
        st.write(f"**NAMASTE Code:** {codes['NAMASTE']} | **ICD-11 Code:** {codes['ICD11']}")

    # 3 column layout
    col_left, col_mid, col_right = st.columns([1.2, 2, 1.2])

    # ---- Left Column: Suggestions ----
    with col_left:
        st.subheader("💡 Suggested Treatments")
        for s in suggestions.get(disease, ["No suggestions available"]):
            st.markdown(f"- {s}")

    # ---- Middle Column: Core Form ----
    with col_mid:
        st.subheader("👤 Patient Details")

        if pid and pid in mock_patients:
            patient = mock_patients[pid]
            name = st.text_input("Name", patient.get("name", ""))
            age = st.number_input("Age", value=patient.get("age", 0), step=1)
            gender = st.selectbox("Gender", ["Male", "Female", "Other"], 
                                index=["Male", "Female", "Other"].index(patient.get("gender", "Male")))
        else:
            name = st.text_input("Name", "")
            age = st.number_input("Age", value=0, step=1)
            gender = st.selectbox("Gender", ["Male", "Female", "Other"])

        weight = st.number_input("Weight (kg)", value=0, step=1)
        abha = st.text_input("Enter ABHA ID (Optional)")


        st.subheader("🩺 Final Diagnosis")
        final_diag = st.text_area("Diagnosis details")

        st.subheader("💊 Prescription")
        prescription = st.text_area("Prescription details")

        if st.button("📤 Upload Report"):
            record = {
                "patient": pid if pid else "LOCAL",
                "name": name,
                "age": age,
                "gender": gender,
                "doctor": "Dr. Demo",
                "hospital": "PranSetu Hospital",
                "date": datetime.date.today().strftime("%d-%m-%Y"),
                "disease": disease,
                "diagnosis": final_diag,
                "prescription": prescription,
            }
            st.session_state.records.append(record)
            st.success("Report uploaded & linked to patient dashboard ✅")

    # ---- Right Column: History ----
    with col_right:
        st.subheader("📜 Medical History")
        if abha:
            history = mock_history.get(pid, [])
            if history:
                for rec in history:
                    st.markdown(f"- {rec}")
            else:
                st.info("No records found in ABHA history.")
        elif pid and pid in mock_patients:
            if st.session_state.records:
                for rec in st.session_state.records:
                    if rec["patient"] == pid or rec["patient"] == "LOCAL":
                        st.markdown(
                            f"**{rec['date']}** - {rec['disease']}<br>"
                            f"👨‍⚕️ {rec['doctor']} ({rec['hospital']})<br>"
                            f"💊 {rec['prescription']}",
                            unsafe_allow_html=True
                        )
            else:
                st.info("No uploaded records yet.")
        else:
            st.info("Enter Patient ID or ABHA ID to view history.")


# -------------------------- Chatbot Placeholder ------------------------------
st.markdown(
    """
    <div style="position: fixed; bottom: 20px; right: 20px; 
                background-color: #0078ff; color: white; 
                border-radius: 50%; width: 50px; height: 50px; 
                display: flex; justify-content: center; 
                align-items: center; font-size: 24px; cursor: pointer;">
        💬
    </div>
    """,
    unsafe_allow_html=True
)
