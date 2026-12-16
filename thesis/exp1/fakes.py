"""Fictitious values for the Experiment 1 corpus (Section 2.3 of the thesis).

Every value is drawn from a seeded random.Random, so a corpus is reproducible from its seed.
Identifiers that have check digits in real life are generated with valid check digits, so that a
detector which verifies them sees a well-formed value. The values are random: they are not taken
from any list of real people, accounts or cards, and host names use reserved domains
(RFC 2606 / RFC 6761: example.com, example.org, example.net, *.test) or documentation IP ranges
(RFC 5737: 192.0.2.0/24, 198.51.100.0/24, 203.0.113.0/24).

Provider-specific secret formats (cloud access keys, code-hosting tokens and the like) are not
generated on purpose: API keys are generic random tokens for invented services.
"""

import datetime
import hashlib
import re
import string
import uuid

ALNUM = string.ascii_letters + string.digits
HEX = "0123456789abcdef"
SYMBOLS = "!#$%&*?@-_+="

RESERVED_SUFFIXES = ["example.com", "example.org", "example.net", "test"]
TEST_NETS = ["192.0.2", "198.51.100", "203.0.113"]


# ---------------------------------------------------------------- generic secrets
def random_password(r):
    """A machine-like password: 10-18 characters with letters, digits and a symbol."""
    n = r.randint(10, 18)
    chars = [r.choice(ALNUM) for _ in range(n - 2)] + [r.choice(string.digits), r.choice(SYMBOLS)]
    r.shuffle(chars)
    return "".join(chars)


def human_password(r, words):
    """A human-style password: a word from the language's list, digits and maybe a symbol."""
    w = r.choice(words)
    w = w.capitalize() if r.random() < 0.7 else w
    digits = str(r.choice([r.randint(1, 99), r.randint(1970, 2026), r.randint(100, 9999)]))
    sym = r.choice(["", "!", "#", "*", "."]) if r.random() < 0.6 else ""
    return w + digits + sym


def password(r, words):
    return human_password(r, words) if r.random() < 0.5 else random_password(r)


def api_token(r):
    """Generic API token for an invented service: hex or base62, 24-48 characters."""
    if r.random() < 0.5:
        return "".join(r.choice(HEX) for _ in range(r.choice([32, 40])))
    return "".join(r.choice(ALNUM) for _ in range(r.randint(24, 48)))


def pin(r, n=4):
    return "".join(r.choice(string.digits) for _ in range(n))


# ---------------------------------------------------------------- hosts and accounts
def host(r, words):
    w = r.choice(words)
    sub = r.choice(["", "mail.", "vpn.", "db.", "nas.", "git.", "srv1.", "portal."])
    return "%s%s.%s" % (sub, w, r.choice(RESERVED_SUFFIXES))


def ip_address(r):
    return "%s.%d" % (r.choice(TEST_NETS), r.randint(2, 254))


def port(r):
    return r.choice([22, 2222, 3306, 5432, 8080, 8443, 3389, 21, 1433, 6379])


def username(r, first_names):
    n = r.choice(first_names).lower()
    style = r.randint(0, 3)
    if style == 0:
        return n
    if style == 1:
        return "%s%d" % (n, r.randint(1, 99))
    if style == 2:
        return "%s.%s" % (n, r.choice(["admin", "work", "dev", "home"]))
    return "%s_%d" % (n, r.randint(1980, 2005))


def email(r, first_names, last_names):
    f = translit(r.choice(first_names)).lower()
    l = translit(r.choice(last_names)).lower()
    sep = r.choice([".", "_", ""])
    return "%s%s%s@%s" % (f, sep, l, r.choice(["example.com", "example.org", "example.net", "mail.test"]))


_RU_LAT = dict(zip("абвгдеёжзийклмнопрстуфхцчшщъыьэюя",
                   ["a", "b", "v", "g", "d", "e", "e", "zh", "z", "i", "y", "k", "l", "m", "n", "o",
                    "p", "r", "s", "t", "u", "f", "kh", "ts", "ch", "sh", "shch", "", "y", "", "e",
                    "yu", "ya"]))


def translit(s):
    out = []
    for ch in s:
        low = ch.lower()
        if low in _RU_LAT:
            out.append(_RU_LAT[low])
        else:
            out.append(ch)
    t = "".join(out)
    # strip Lithuanian diacritics
    import unicodedata
    t = unicodedata.normalize("NFKD", t)
    return "".join(c for c in t if not unicodedata.combining(c))


# ---------------------------------------------------------------- check-digit identifiers
def luhn_check_digit(digits):
    total = 0
    for i, d in enumerate(reversed(digits)):
        n = int(d)
        if i % 2 == 0:
            n *= 2
            if n > 9:
                n -= 9
        total += n
    return str((10 - total % 10) % 10)


def luhn_valid(number):
    digits = [c for c in number if c.isdigit()]
    return luhn_check_digit("".join(digits[:-1])) == digits[-1]


def card_number(r):
    """16-digit payment-card-shaped number with a valid Luhn digit, grouped by four."""
    prefix = r.choice(["4", "51", "52", "53", "54", "55"])
    body = prefix + "".join(r.choice(string.digits) for _ in range(15 - len(prefix)))
    num = body + luhn_check_digit(body)
    return " ".join(num[i:i + 4] for i in range(0, 16, 4))


def card_expiry(r):
    return "%02d/%02d" % (r.randint(1, 12), r.randint(27, 31))


def not_luhn_16(r):
    """16-digit number whose Luhn digit is wrong (an order or reference number, C5)."""
    body = "".join(r.choice(string.digits) for _ in range(15))
    good = luhn_check_digit(body)
    bad = str((int(good) + r.randint(1, 9)) % 10)
    return body + bad


def _iban_check(country, bban):
    rearranged = bban + country + "00"
    numeric = "".join(str(int(c, 36)) for c in rearranged)
    return "%02d" % (98 - int(numeric) % 97)


def iban(r, country):
    """IBAN with valid ISO 7064 mod-97 check digits. LT: 5-digit bank + 11-digit account;
    GB: 4-letter bank + 6-digit sort code + 8-digit account."""
    if country == "LT":
        bban = "".join(r.choice(string.digits) for _ in range(16))
    elif country == "GB":
        bban = "".join(r.choice(string.ascii_uppercase) for _ in range(4)) + \
            "".join(r.choice(string.digits) for _ in range(14))
    else:
        raise ValueError(country)
    code = country + _iban_check(country, bban) + bban
    return " ".join(code[i:i + 4] for i in range(0, len(code), 4))


def iban_valid(value):
    v = value.replace(" ", "")
    rearranged = v[4:] + v[:4]
    return int("".join(str(int(c, 36)) for c in rearranged)) % 97 == 1


def random_date(r, start_year=1955, end_year=2005):
    start = datetime.date(start_year, 1, 1).toordinal()
    end = datetime.date(end_year, 12, 31).toordinal()
    return datetime.date.fromordinal(r.randint(start, end))


def lt_personal_code(r, birth=None, female=None):
    """Lithuanian personal code (asmens kodas): G YYMMDD NNN K with the official check digit."""
    birth = birth or random_date(r)
    female = r.random() < 0.5 if female is None else female
    century = {18: 1, 19: 3, 20: 5}[birth.year // 100] + (1 if female else 0)
    base = "%d%02d%02d%02d%03d" % (century, birth.year % 100, birth.month, birth.day, r.randint(0, 999))
    return base + lt_personal_code_check(base)


def lt_personal_code_check(base10):
    d = [int(c) for c in base10]
    w1 = [1, 2, 3, 4, 5, 6, 7, 8, 9, 1]
    s = sum(a * b for a, b in zip(d, w1)) % 11
    if s != 10:
        return str(s)
    w2 = [3, 4, 5, 6, 7, 8, 9, 1, 2, 3]
    s = sum(a * b for a, b in zip(d, w2)) % 11
    return str(0 if s == 10 else s)


def ru_snils(r):
    """Russian SNILS: XXX-XXX-XXX YY with the official check number."""
    while True:
        d = "".join(r.choice(string.digits) for _ in range(9))
        if int(d) > 1001998:
            break
    return "%s-%s-%s %s" % (d[:3], d[3:6], d[6:], snils_check(d))


def snils_check(d9):
    s = sum(int(c) * w for c, w in zip(d9, range(9, 0, -1)))
    if s < 100:
        cs = s
    elif s in (100, 101):
        cs = 0
    else:
        cs = s % 101
        if cs == 100:
            cs = 0
    return "%02d" % cs


def snils_valid(value):
    d = re.sub(r"\D", "", value)
    return len(d) == 11 and snils_check(d[:9]) == d[9:]


def ru_inn_person(r):
    """12-digit Russian personal INN with both check digits."""
    d = [r.randint(0, 9) for _ in range(10)]
    d[0] = r.randint(1, 9)
    w11 = [7, 2, 4, 10, 3, 5, 9, 4, 6, 8]
    n11 = sum(a * b for a, b in zip(d, w11)) % 11 % 10
    d.append(n11)
    w12 = [3, 7, 2, 4, 10, 3, 5, 9, 4, 6, 8]
    n12 = sum(a * b for a, b in zip(d, w12)) % 11 % 10
    d.append(n12)
    return "".join(map(str, d))


def inn_person_valid(value):
    d = [int(x) for x in value]
    if len(d) != 12:
        return False
    w11 = [7, 2, 4, 10, 3, 5, 9, 4, 6, 8]
    w12 = [3, 7, 2, 4, 10, 3, 5, 9, 4, 6, 8]
    return (sum(a * b for a, b in zip(d, w11)) % 11 % 10 == d[10] and
            sum(a * b for a, b in zip(d, w12)) % 11 % 10 == d[11])


def lt_personal_code_valid(value):
    return len(value) == 11 and value.isdigit() and lt_personal_code_check(value[:10]) == value[10]


def ru_passport(r):
    """Russian internal passport: series (2+2 digits) and 6-digit number (no check digit)."""
    return "%02d %02d %06d" % (r.randint(1, 99), r.randint(0, 25), r.randint(100000, 999999))


def ru_bik(r):
    return "04%07d" % r.randint(0, 9999999)


def ru_account(r, bik):
    """20-digit Russian bank account whose control key (digit 9) is valid for the given BIK."""
    acc = list(r.choice(["40817810", "40817810", "42301810"]) + "0" +
               "".join(r.choice(string.digits) for _ in range(11)))
    weights = [7, 1, 3] * 8
    digits = bik[-3:] + "".join(acc)
    total = sum((int(c) * w) % 10 for c, w in zip(digits, weights))
    acc[8] = str((total % 10) * 3 % 10)
    return "".join(acc)


def ru_account_valid(bik, acc):
    weights = [7, 1, 3] * 8
    digits = bik[-3:] + acc
    return sum((int(c) * w) % 10 for c, w in zip(digits, weights)) % 10 == 0


def uk_nino(r):
    """UK National Insurance number format (two letters, six digits, A-D)."""
    first = r.choice("ABCEGHJKLMNOPRSTWXYZ")
    second = r.choice("ABCEGHJKLMNPRSTWXYZ")
    if first + second in ("GB", "NK", "TN", "ZZ", "BG", "KN", "NT"):
        first, second = "A", "B"
    return "%s%s %02d %02d %02d %s" % (first, second, r.randint(0, 99), r.randint(0, 99),
                                       r.randint(0, 99), r.choice("ABCD"))


def passport_number_9(r):
    return "%09d" % r.randint(100000000, 999999999)


def lt_document_number(r):
    """Lithuanian passport / identity card number: 8 digits."""
    return "%08d" % r.randint(10000000, 99999999)


# ---------------------------------------------------------------- look-alikes (C5)
def hash_hex(r, kind):
    data = bytes(r.getrandbits(8) for _ in range(32))
    return getattr(hashlib, kind)(data).hexdigest()


def uuid4(r):
    return str(uuid.UUID(int=r.getrandbits(128), version=4))


def order_number(r, prefix):
    return "%s-%d-%06d" % (prefix, r.randint(2023, 2026), r.randint(1, 999999))


def tracking_number(r):
    return "%s%09d%s" % ("".join(r.choice(string.ascii_uppercase) for _ in range(2)),
                         r.randint(0, 999999999), r.choice(["LT", "GB", "DE", "PL"]))


def commit_hash(r):
    return "".join(r.choice(HEX) for _ in range(40))


def short_commit(r):
    return "".join(r.choice(HEX) for _ in range(7))


def version_string(r):
    return "%d.%d.%d" % (r.randint(0, 5), r.randint(0, 20), r.randint(0, 40))
