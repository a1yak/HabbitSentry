"""
File-name classification cases (English, Lithuanian, Russian).

Each case: (file name, expected sensitive, expected credential file).
Decoys check that stems and short forms do not match unrelated words.
Run directly or via run_validation.py.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from habbitsentry.core import classify_filename  # noqa: E402

CASES = [
    # English
    ("passwords.txt", 0, 1), ("passportscan.pdf", 1, 0), ("bank_statement.pdf", 1, 0),
    ("salaries_2025.xlsx", 1, 0), ("my-CV.pdf", 1, 0), ("id_card.jpg", 1, 0),
    # Lithuanian
    ("slaptažodžiai.txt", 0, 1), ("Slaptažodis.docx", 0, 1), ("slaptažodžių_sąrašas.txt", 0, 1),
    ("prisijungimai.xlsx", 0, 1),
    ("pasas.jpg", 1, 0), ("Paso_kopija.pdf", 1, 0), ("paso skenas.jpg", 1, 0),
    ("sutartis.pdf", 1, 0), ("Darbo_sutarties_kopija.pdf", 1, 0), ("nuomos sutartis.docx", 1, 0),
    ("sąskaita_faktūra.pdf", 1, 0), ("Sąskaitos 2025.pdf", 1, 0),
    ("atlyginimo_lapelis.pdf", 1, 0), ("mokesčių deklaracija.pdf", 1, 0), ("GPM_deklaracijos.pdf", 1, 0),
    ("banko_išrašas.pdf", 1, 0), ("išrašo kopija.pdf", 1, 0), ("asmens tapatybės kortelė.jpg", 1, 0),
    # Russian
    ("паспорт.pdf", 1, 0), ("скан паспорта.jpg", 1, 0), ("пароли.txt", 0, 1), ("мой пароль.txt", 0, 1),
    ("логины.txt", 0, 1),
    ("договор аренды.pdf", 1, 0), ("договора.pdf", 1, 0), ("выписка из банка.pdf", 1, 0),
    ("выписки.pdf", 1, 0), ("зарплата.xlsx", 1, 0), ("справка о зарплате.pdf", 1, 0),
    ("налоговая декларация.pdf", 1, 0), ("счёт.pdf", 1, 0), ("счет-фактура.pdf", 1, 0),
    ("банковская карта.jpg", 1, 0), ("резюме.docx", 1, 0),
    # Decoys (must not match)
    ("video_tutorial.mp4", 0, 0), ("embankment_walk.jpg", 0, 0), ("taxi_receipt.jpg", 0, 0),
    ("pasaka.pdf", 0, 0), ("pasakojimas.docx", 0, 0), ("pasėlis.jpg", 0, 0),
    ("счётчик воды.xlsx", 0, 0), ("банкет_меню.pdf", 0, 0),
]


def run(verbose=True):
    wrong = []
    for name, exp_s, exp_c in CASES:
        s, c, _ = classify_filename(name)
        if (int(s), int(c)) != (exp_s, exp_c):
            wrong.append((name, exp_s, exp_c, int(s), int(c)))
    if verbose:
        print("File-name cases: %d/%d correct" % (len(CASES) - len(wrong), len(CASES)))
        for name, es, ec, s, c in wrong:
            print("  WRONG %-32s expected sens=%d cred=%d, got sens=%d cred=%d" % (name, es, ec, s, c))
    return wrong


if __name__ == "__main__":
    sys.exit(1 if run() else 0)
