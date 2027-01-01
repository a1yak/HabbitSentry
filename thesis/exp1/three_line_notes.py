#!/usr/bin/env python3
"""Notes without keywords (host, login and password on three lines): share flagged by D5, D5b and D5c.

    python3 thesis/exp1/three_line_notes.py

Makes 500 notes per password style with made-up values (seed below) and writes the share that each trained
detector flags to outputs/d5/three_line_notes.csv. Added after the models were fixed, to find out whether the
narrow miss of one such note by D5b is a single case (Section 4.2 of the thesis). D5 and D5b were not changed
afterwards. D5c was trained later with more password styles to close the gap, so its rows are no independent test.
Needs trained_detector.py and the three model files in this folder; standard library only.
"""
import csv
import os
import random
import string

import trained_detector as td

HERE = os.path.dirname(os.path.abspath(__file__))
SEED, N = 20270101, 500
LOWER, UPPER, DIGIT, SYMBOL = string.ascii_lowercase, string.ascii_uppercase, string.digits, "!@#$%^&*?-_+"
WORDS = ["saule", "vasara", "namas", "katinas", "winter", "garden", "monkey", "coffee", "silver", "rudens", "berzas", "tiger", "summer", "river"]
HOSTS = ["karambola.example.lt", "web12.hosting.example.com", "mail.imone.example", "cp.example.net", "vps3.example.org", "192.0.2.40", "db.svetaine.test"]
LOGINS = ["simona_web", "admin", "jonas", "mantas.k", "info", "root", "petras84", "r.kazlauskas"]
STYLES = {  # name: character sets that must each occur (random password of 10-20 characters), or None for a word
    "random: lower case, capitals, digits and symbols": [LOWER, UPPER, DIGIT, SYMBOL],
    "random: lower case, capitals and digits": [LOWER, UPPER, DIGIT],
    "random: lower case, digits and symbols, no capital": [LOWER, DIGIT, SYMBOL],
    "word with a capital, digits and a symbol": None,
    "word and digits": None,
}


def password(style, r):
    sets = STYLES[style]
    if sets is None:
        word, number = r.choice(WORDS), str(r.randint(10, 2026))
        return word.capitalize() + number + r.choice("!?*#") if "symbol" in style else word + number
    chars = [r.choice(s) for s in sets] + [r.choice("".join(sets)) for _ in range(r.randint(10, 20) - len(sets))]
    r.shuffle(chars)
    return "".join(chars)


def main():
    rows = []
    for name, file in (("D5", "d5_model.json"), ("D5b", "d5b_model.json"), ("D5c", "d5c_model.json")):
        model, r = td.load(os.path.join(HERE, file)), random.Random(SEED)
        for style in STYLES:
            notes = ["%s\n%s\n%s\n" % (r.choice(HOSTS), r.choice(LOGINS), password(style, r)) for _ in range(N)]
            flagged = sum(td.score(t, model)[0] >= model["threshold"] for t in notes)
            rows.append([name, style, N, flagged, "%.3f" % (flagged / N)])
            print(*rows[-1], sep=" | ")
    with open(os.path.join(HERE, "outputs", "d5", "three_line_notes.csv"), "w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([["detector", "password_style", "notes", "flagged", "share"]] + rows)


if __name__ == "__main__":
    main()
