import json
import re
from typing import Optional


class GalelaTranslator:
    def __init__(self, kamus_path: str = "data/kamus.json"):
        # Load kamus
        with open(kamus_path, "r", encoding="utf-8") as f:
            self.kamus_id2galela = json.load(f)

        # Buat kamus terbalik (Galela -> Indonesia)
        # Key-nya HARUS dinormalisasi sama seperti input pengguna (lowercase,
        # tanda baca/apostrof dihapus), supaya "Si'do'oha'wa" di kamus bisa
        # ketemu waktu pengguna mengetik "sidoohawa".
        self.kamus_galela2id = {}
        for kata_id, kata_galela in self.kamus_id2galela.items():
            kunci = self._normalisasi(kata_galela)
            if kunci and kunci not in self.kamus_galela2id:
                self.kamus_galela2id[kunci] = kata_id

        # Aturan afiksasi bahasa Indonesia (sederhana tapi efektif)
        self.AWALAN_ID = [
            "memper", "member", "mempel", "meny", "meng", "mem", "men", "me",
            "diper", "di", "ter", "ber", "ke", "pe", "pen", "peng", "peny"
        ]
        self.AKHIRAN_ID = ["kan", "an", "i", "nya", "lah", "kah"]

    def _normalisasi(self, teks: str) -> str:
        """Bersihkan teks: lowercase, hapus tanda baca."""
        teks = teks.lower().strip()
        teks = re.sub(r"[^\w\s]", "", teks)
        return teks

    def _cari_kata_dasar(self, kata: str, arah: str = "id") -> Optional[str]:
        """
        Cari kata di kamus.
        Jika tidak ditemukan, coba hilangkan afiks.
        """
        kamus = self.kamus_id2galela if arah == "id" else self.kamus_galela2id

        # 1. Langsung ketemu
        if kata in kamus:
            return kamus[kata]

        # 2. Coba hilangkan awalan (khusus bahasa Indonesia)
        if arah == "id":
            for awalan in self.AWALAN_ID:
                if kata.startswith(awalan) and len(kata) > len(awalan):
                    dasar = kata[len(awalan):]
                    if dasar in kamus:
                        return kamus[dasar]

        # 3. Coba hilangkan akhiran
        for akhiran in self.AKHIRAN_ID:
            if kata.endswith(akhiran) and len(kata) > len(akhiran):
                dasar = kata[:-len(akhiran)]
                if dasar in kamus:
                    return kamus[dasar]

        # 4. Coba kombinasi awalan+akhiran
        if arah == "id":
            for awalan in self.AWALAN_ID:
                if kata.startswith(awalan):
                    sisa = kata[len(awalan):]
                    for akhiran in self.AKHIRAN_ID:
                        if sisa.endswith(akhiran):
                            dasar = sisa[:-len(akhiran)]
                            if dasar in kamus:
                                return kamus[dasar]

        return None  # Tidak ditemukan

    def translate(self, teks: str, arah: str = "id2galela") -> dict:
        """
        Terjemahkan teks.

        Parameter:
        - teks: kalimat yang akan diterjemahkan
        - arah: "id2galela" atau "galela2id"

        Return:
        - dict dengan hasil, confidence, dan kata yang tidak dikenal
        """
        teks_bersih = self._normalisasi(teks)

        if not teks_bersih:
            return {
                "hasil": "",
                "confidence": 0,
                "kata_tidak_dikenal": [],
                "detail": {"total_kata": 0, "kata_ditemukan": 0, "kata_tidak_ditemukan": 0}
            }

        kata_list = teks_bersih.split()
        hasil_kata = []
        kata_ditemukan = 0
        kata_hilang = []

        for kata in kata_list:
            hasil = self._cari_kata_dasar(kata, arah="id" if arah == "id2galela" else "galela")

            if hasil:
                hasil_kata.append(hasil)
                kata_ditemukan += 1
            else:
                hasil_kata.append(f"[{kata}]")
                kata_hilang.append(kata)

        total_kata = len(kata_list)
        confidence = kata_ditemukan / total_kata if total_kata > 0 else 0
        hasil_teks = " ".join(hasil_kata)

        return {
            "hasil": hasil_teks,
            "confidence": round(confidence, 2),
            "kata_tidak_dikenal": kata_hilang,
            "detail": {
                "total_kata": total_kata,
                "kata_ditemukan": kata_ditemukan,
                "kata_tidak_ditemukan": len(kata_hilang)
            }
        }

    def jumlah_kata_kamus(self) -> int:
        return len(self.kamus_id2galela)