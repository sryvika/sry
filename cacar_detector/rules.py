from dataclasses import dataclass
from typing import Optional, Dict, Any, List


@dataclass
class SymptomsInput:
    has_rash: bool
    rash_is_vesicular: bool
    itch: bool
    temperature_c: Optional[float]
    lesions_various_stages: bool
    distribution_trunk_face_first: bool
    exposure_last_10_21_days: bool
    vaccinated_varicella: Optional[bool]
    age_years: Optional[int]
    immunocompromised: bool
    pregnant: bool
    lesions_palms_soles_or_mouth: bool


def _bool_to_reason(condition: bool, true_reason: str) -> Optional[str]:
    return true_reason if condition else None


def _has_fever(temperature_c: Optional[float]) -> bool:
    if temperature_c is None:
        return False
    try:
        return float(temperature_c) >= 38.0
    except Exception:
        return False


def assess_chickenpox_risk(symptoms: SymptomsInput) -> Dict[str, Any]:
    score: float = 0.0
    reasons: List[str] = []
    suggestions: List[str] = []

    if symptoms.has_rash:
        score += 2.0
        reasons.append("Ada ruam kulit")
    else:
        # Tanpa ruam aktif, kemungkinan rendah untuk cacar air saat ini
        suggestions.append("Pantau gejala. Jika ruam muncul dalam 1-2 hari, evaluasi ulang.")

    if symptoms.rash_is_vesicular:
        score += 3.0
        reasons.append("Ruam berisi cairan/vesikel (ciri khas cacar air)")

    if symptoms.itch:
        score += 1.0
        reasons.append("Ruam terasa gatal")

    if _has_fever(symptoms.temperature_c):
        score += 1.0
        reasons.append("Demam ≥ 38°C")

    if symptoms.lesions_various_stages:
        score += 3.0
        reasons.append("Lesi pada berbagai tahap (makula, papula, vesikel, keropeng) secara bersamaan")

    if symptoms.distribution_trunk_face_first:
        score += 2.0
        reasons.append("Persebaran mulai dari badan/wajah lalu menyebar")

    if symptoms.exposure_last_10_21_days:
        score += 2.0
        reasons.append("Paparan 10–21 hari terakhir dengan kasus cacar air")

    if symptoms.vaccinated_varicella is True:
        score -= 1.5
        reasons.append("Sudah vaksin varisela (menurunkan kemungkinan)")
    elif symptoms.vaccinated_varicella is False:
        reasons.append("Belum vaksin varisela")

    if symptoms.lesions_palms_soles_or_mouth:
        score -= 2.0
        reasons.append("Lesi dominan di telapak tangan/kaki atau mulut (pertimbangkan HFMD)")

    # Safeguards and thresholding
    if not symptoms.has_rash:
        score = min(score, 1.0)

    # Categorize risk
    if score >= 6.0:
        category = "Tinggi"
    elif score >= 3.0:
        category = "Sedang"
    else:
        category = "Rendah"

    # Special risk flags
    risk_flags: List[str] = []
    if symptoms.immunocompromised:
        risk_flags.append("Imunokompromais: risiko komplikasi lebih tinggi")
    if symptoms.pregnant:
        risk_flags.append("Hamil: konsultasi medis dianjurkan")
    if symptoms.age_years is not None and symptoms.age_years < 1:
        risk_flags.append("Usia < 1 tahun: populasi berisiko")

    # Advice
    if category == "Tinggi":
        suggestions.append(
            "Kemungkinan cacar air tinggi. Hubungi fasilitas kesehatan. Isolasi sampai semua lesi berkeropeng."
        )
    elif category == "Sedang":
        suggestions.append(
            "Kemungkinan cacar air sedang. Pertimbangkan konsultasi dan/atau tes konfirmasi. Pantau gejala."
        )
    else:
        suggestions.append(
            "Kemungkinan cacar air rendah berdasarkan input. Jika gejala memburuk, periksa ke dokter."
        )

    if symptoms.lesions_palms_soles_or_mouth:
        suggestions.append(
            "Pertimbangkan diagnosis banding: Hand-Foot-Mouth Disease (HFMD) terutama bila ada sariawan dan lesi di telapak."
        )

    # Clamp score to 0+ for readability
    score = max(0.0, round(score, 1))

    return {
        "score": score,
        "kategori": category,
        "alasan": [r for r in reasons if r],
        "saran": suggestions,
        "tanda_risiko": risk_flags,
        "disclaimer": (
            "Alat ini bersifat edukatif, bukan diagnosis medis. Hanya tenaga kesehatan yang dapat menegakkan diagnosis."
        ),
    }