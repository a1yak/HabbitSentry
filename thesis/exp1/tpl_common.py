"""Shared context object for the Experiment 1 templates.

A template is a function ``tpl(c)`` that returns the content of one file as a list of lines.
``c`` is a Ctx: it carries the random generator, the language, the chosen file format and the list
of marked values. Every sensitive value a template puts in a file is passed through ``c.mark`` (or
a helper that calls it), so the manifest can record its kind and position. Values that only give
context (a host name, a login) are marked with role "context"; they are not sensitive on their own.
"""

import fakes
import lang_data as L


class Ctx:
    def __init__(self, r, lang, fmt):
        self.r = r
        self.lang = lang
        self.fmt = fmt
        self.marks = []

    # --------------------------------------------------------- marking
    def mark(self, kind, value, role="sensitive"):
        self.marks.append({"kind": kind, "value": value, "role": role})
        return value

    # --------------------------------------------------------- random helpers
    def pick(self, seq):
        return self.r.choice(seq)

    def sample(self, seq, k):
        return self.r.sample(list(seq), k)

    def between(self, a, b):
        return self.r.randint(a, b)

    def chance(self, p):
        return self.r.random() < p

    def tr(self, d):
        """Pick the current language's entry of a dict {en: ..., lt: ..., ru: ...}."""
        return d[self.lang]

    # --------------------------------------------------------- people and places
    def first(self):
        return self.pick(L.FIRST_NAMES[self.lang])

    def last(self):
        return self.pick(L.LAST_NAMES[self.lang])

    def person(self):
        """(first name, surname, female) with the surname form matching the gender."""
        female = self.chance(0.5)
        if female:
            return self.pick(L.FIRST_NAMES_F[self.lang]), self.pick(L.LAST_NAMES_F[self.lang]), True
        return self.pick(L.FIRST_NAMES_M[self.lang]), self.pick(L.LAST_NAMES_M[self.lang]), False

    def full_name(self):
        f, l, _ = self.person()
        return "%s %s" % (f, l)

    def city(self):
        return self.pick(L.CITIES[self.lang])

    def address(self):
        return "%s %d, %s" % (self.pick(L.STREETS[self.lang]), self.between(1, 120), self.city()) \
            if self.lang != "en" else "%d %s, %s" % (self.between(1, 120), self.pick(L.STREETS["en"]), self.city())

    def phone(self):
        if self.lang == "lt":
            return "+370 6%02d %05d" % (self.between(0, 99), self.between(0, 99999))
        if self.lang == "ru":
            return "+7 9%02d %03d-%02d-%02d" % (self.between(0, 99), self.between(0, 999),
                                                self.between(0, 99), self.between(0, 99))
        return "07%03d %06d" % (self.between(0, 999), self.between(0, 999999))

    def date(self, y0=2024, y1=2026):
        d = fakes.random_date(self.r, y0, y1)
        return d.strftime("%d.%m.%Y") if self.lang != "en" else d.strftime("%d/%m/%Y")

    # --------------------------------------------------------- context values (not sensitive alone)
    def login(self):
        return self.mark("login", fakes.username(self.r, L.LOGIN_NAMES[self.lang]), role="context")

    def email_ctx(self):
        return self.mark("email", fakes.email(self.r, L.FIRST_NAMES[self.lang], L.LAST_NAMES[self.lang]),
                         role="context")

    def host(self):
        return self.mark("host", fakes.host(self.r, L.HOST_WORDS[self.lang]), role="context")

    def ip(self):
        return self.mark("host", fakes.ip_address(self.r), role="context")

    def service(self):
        return self.pick(L.SERVICE_NAMES)

    # --------------------------------------------------------- secrets
    def pw(self):
        return self.mark("password", fakes.password(self.r, L.PASSWORD_WORDS[self.lang]))

    def pw_plain(self):
        """Password without symbols (safe inside URLs and commands)."""
        p = fakes.human_password(self.r, L.PASSWORD_WORDS[self.lang]).rstrip("!#*.")
        if self.chance(0.5):
            p = "".join(self.r.choice(fakes.ALNUM) for _ in range(self.between(10, 16)))
        return self.mark("password", p)

    def token(self):
        return self.mark("api_token", fakes.api_token(self.r))

    def pin(self, n=4):
        return self.mark("pin", fakes.pin(self.r, n))
