#!/usr/bin/env python3
import sys
from typing import Optional

from cacar_detector.rules import SymptomsInput, assess_chickenpox_risk


def ask_yes_no(prompt: str) -> bool:
    while True:
        ans = input(f"{prompt} (y/n): ").strip().lower()
        if ans in {"y", "ya", "yes"}:
            return True
        if ans in {"n", "no"}:
            return False
        print("Mohon jawab dengan 'y' atau 'n'.")


def ask_optional_float(prompt: str) -> Optional[float]:
    text = input(f"{prompt} (kosongkan jika tidak tahu): ").strip()
    if not text:
        return None
    try:
        return float(text.replace(",", "."))
    except Exception:
        print("Input suhu tidak valid. Lewati.")
        return None


def ask_optional_int(prompt: str) -> Optional[int]:
    text = input(f"{prompt} (kosongkan jika tidak ingin menjawab): ").strip()
    if not text:
        return None
    try:
        return int(text)
    except Exception:
        print("Input angka tidak valid. Lewati.")
        return None


def main() -> int:
    print("=== Detektor Sederhana Kemungkinan Cacar Air (Varisela) ===")
    print("Catatan: Ini bukan alat diagnosis. Konsultasikan dengan tenaga kesehatan untuk kepastian.")

    age = ask_optional_int("Usia (tahun)")
    pregnant = ask_yes_no("Apakah sedang hamil?")
    immunocompromised = ask_yes_no("Apakah memiliki kondisi yang menurunkan imunitas?")

    has_rash = ask_yes_no("Apakah ada ruam kulit saat ini?")
    rash_is_vesicular = ask_yes_no("Apakah ruam berupa lenting/berisi cairan (vesikel)?")
    itch = ask_yes_no("Apakah ruam terasa gatal?")
    lesions_various_stages = ask_yes_no("Apakah tampak lesi pada berbagai tahap sekaligus (bintik, lenting, keropeng)?")
    distribution_trunk_face_first = ask_yes_no("Apakah ruam mulai dari badan/wajah lalu menyebar?")
    lesions_palms_soles_or_mouth = ask_yes_no("Apakah lesi dominan di telapak tangan/kaki atau di dalam mulut?")

    temperature_c = ask_optional_float("Suhu tubuh terakhir (°C)")
    exposure = ask_yes_no("Apakah 10–21 hari terakhir kontak dengan orang yang cacar air?")

    vaccinated_text = input("Apakah sudah vaksin varisela? (y/n/kosongkan jika tidak tahu): ").strip().lower()
    if vaccinated_text in {"y", "ya", "yes"}:
        vaccinated_varicella: Optional[bool] = True
    elif vaccinated_text in {"n", "no"}:
        vaccinated_varicella = False
    else:
        vaccinated_varicella = None

    symptoms = SymptomsInput(
        has_rash=has_rash,
        rash_is_vesicular=rash_is_vesicular,
        itch=itch,
        temperature_c=temperature_c,
        lesions_various_stages=lesions_various_stages,
        distribution_trunk_face_first=distribution_trunk_face_first,
        exposure_last_10_21_days=exposure,
        vaccinated_varicella=vaccinated_varicella,
        age_years=age,
        immunocompromised=immunocompromised,
        pregnant=pregnant,
        lesions_palms_soles_or_mouth=lesions_palms_soles_or_mouth,
    )

    result = assess_chickenpox_risk(symptoms)

    print("\n--- Hasil ---")
    print(f"Skor: {result['score']}")
    print(f"Kategori: {result['kategori']}")

    if result.get("alasan"):
        print("Alasan:")
        for r in result["alasan"]:
            print(f" - {r}")

    if result.get("tanda_risiko"):
        print("Tanda Risiko:")
        for f in result["tanda_risiko"]:
            print(f" - {f}")

    if result.get("saran"):
        print("Saran:")
        for s in result["saran"]:
            print(f" - {s}")

    print(f"\n{result['disclaimer']}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())