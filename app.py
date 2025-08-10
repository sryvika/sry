import streamlit as st
from cacar_detector.rules import SymptomsInput, assess_chickenpox_risk

st.set_page_config(page_title="Deteksi Sederhana Cacar Air", page_icon="🟢", layout="centered")

st.title("Deteksi Sederhana Kemungkinan Cacar Air (Varisela)")
st.caption("Alat edukasi – bukan alat diagnosis medis")

with st.form("input_form"):
    st.subheader("Data Gejala")
    col1, col2 = st.columns(2)
    with col1:
        age = st.number_input("Usia (tahun)", min_value=0, max_value=120, value=25)
        pregnant = st.checkbox("Sedang hamil")
        immunocompromised = st.checkbox("Imunokompromais (daya tahan tubuh lemah)")
        vaccinated_varicella = st.selectbox(
            "Status vaksin varisela",
            options=["Tidak tahu", "Sudah vaksin", "Belum vaksin"],
            index=0,
        )
    with col2:
        has_rash = st.checkbox("Ada ruam kulit saat ini", value=True)
        rash_is_vesicular = st.checkbox("Ruam berisi cairan (vesikel)")
        itch = st.checkbox("Ruam gatal")
        lesions_various_stages = st.checkbox("Lesi pada berbagai tahap (bintik, lenting, keropeng)")
        distribution_trunk_face_first = st.checkbox("Mulai dari badan/wajah lalu menyebar")
        lesions_palms_soles_or_mouth = st.checkbox("Lesi dominan di telapak tangan/kaki atau mulut")
        temperature_c = st.number_input("Suhu tubuh (°C)", min_value=30.0, max_value=45.0, value=37.0, step=0.1)
        exposure = st.checkbox("Kontak 10–21 hari terakhir dengan kasus cacar air")

    submitted = st.form_submit_button("Hitung Kemungkinan")

if submitted:
    vaccinated_bool = None
    if vaccinated_varicella == "Sudah vaksin":
        vaccinated_bool = True
    elif vaccinated_varicella == "Belum vaksin":
        vaccinated_bool = False

    symptoms = SymptomsInput(
        has_rash=has_rash,
        rash_is_vesicular=rash_is_vesicular,
        itch=itch,
        temperature_c=temperature_c,
        lesions_various_stages=lesions_various_stages,
        distribution_trunk_face_first=distribution_trunk_face_first,
        exposure_last_10_21_days=exposure,
        vaccinated_varicella=vaccinated_bool,
        age_years=int(age),
        immunocompromised=immunocompromised,
        pregnant=pregnant,
        lesions_palms_soles_or_mouth=lesions_palms_soles_or_mouth,
    )

    result = assess_chickenpox_risk(symptoms)

    st.subheader("Hasil")
    cat = result["kategori"]
    if cat == "Tinggi":
        st.error(f"Kategori: {cat} | Skor: {result['score']}")
    elif cat == "Sedang":
        st.warning(f"Kategori: {cat} | Skor: {result['score']}")
    else:
        st.success(f"Kategori: {cat} | Skor: {result['score']}")

    with st.expander("Detail alasan"):
        for r in result.get("alasan", []):
            st.markdown(f"- {r}")

    if result.get("tanda_risiko"):
        st.info("\n".join([f"• {f}" for f in result["tanda_risiko"]]))

    st.markdown("**Saran:**")
    for s in result.get("saran", []):
        st.markdown(f"- {s}")

    st.caption(result["disclaimer"])