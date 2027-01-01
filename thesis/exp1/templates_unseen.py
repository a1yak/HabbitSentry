"""Templates of the "unseen kinds" test corpus of Experiment 1 (trained detector, D5).

The classes C1-C6 and the label definition are those of Table 2, but every file kind is new: none of
these templates, and none of their sentences, labels, names, services or password words, is used in
templates_sensitive.py / templates_negative.py. The corpus is used only to test detectors:
  - the trained detector D5 never sees it in training, feature selection or threshold selection;
  - D3 was developed on development files made from the original templates, so this corpus also shows
    how far its rules carry over to other kinds of files.
The templates were written and committed before D5 was trained (see the git history).

    python3 thesis/exp1/generate_corpus.py --templates unseen --seed 20270101 --out thesis/exp1/corpus/unseen
"""

import base64
import json

import fakes
from tpl_common import Ctx

# ------------------------------------------------------------------ own word lists
FIRST_M = {"en": ["Arthur", "George", "Leo", "Samuel"], "lt": ["Rokas", "Vytautas", "Andrius", "Simonas"],
           "ru": ["Максим", "Роман", "Андрей", "Кирилл"]}
FIRST_F = {"en": ["Isla", "Hannah", "Ruby", "Alice"], "lt": ["Lina", "Monika", "Jurgita", "Kristina"],
           "ru": ["Ирина", "Светлана", "Дарья", "Ксения"]}
LAST_M = {"en": ["Cooper", "Bennett", "Murray", "Foster"], "lt": ["Balčiūnas", "Rimkus", "Navickas", "Mažeika"],
          "ru": ["Фёдоров", "Макаров", "Зайцев", "Беляев"]}
LAST_F = {"en": LAST_M["en"], "lt": ["Balčiūnaitė", "Rimkutė", "Navickienė", "Mažeikaitė"],
          "ru": ["Фёдорова", "Макарова", "Зайцева", "Беляева"]}
LOGINS = {"en": ["arthur", "isla", "hannah", "leo"], "lt": ["rokas", "lina", "monika", "andrius"],
          "ru": ["maxim", "irina", "roman", "dasha"]}
PW_WORDS = {"en": ["garden", "pepper", "rocket", "mustang", "cheese", "yellow"],
            "lt": ["labas", "lietuva", "barsukas", "pienas", "jura", "krepsinis"],
            "ru": ["privet", "pelmeni", "raketa", "kosmos", "barsik", "baikal"]}
HOSTS = {"en": ["warehouse", "clinic", "print", "cottage"], "lt": ["sandelis", "klinika", "ofisas", "sodas"],
         "ru": ["sklad", "klinika", "pechat", "garazh"]}
SERVICES = ["TaxiHub", "FileDrop", "GeoPoint", "InvoiceBee", "ChatLoop", "HeatSense"]


class UnseenCtx(Ctx):
    """Ctx with other names, services, hosts and password styles than the training generator."""

    def first(self):
        return self.pick(FIRST_M[self.lang] + FIRST_F[self.lang])

    def last(self):
        return self.pick(LAST_M[self.lang])

    def person(self):
        if self.chance(0.5):
            return self.pick(FIRST_F[self.lang]), self.pick(LAST_F[self.lang]), True
        return self.pick(FIRST_M[self.lang]), self.pick(LAST_M[self.lang]), False

    def service(self):
        return self.pick(SERVICES)

    def login(self):
        return self.mark("login", fakes.username(self.r, LOGINS[self.lang]), role="context")

    def host(self):
        return self.mark("host", fakes.host(self.r, HOSTS[self.lang]), role="context")

    def email_ctx(self):
        return self.mark("email", fakes.email(self.r, LOGINS[self.lang], LAST_M[self.lang]), role="context")

    def pw(self):
        v = self.r.random()
        w = [self.pick(PW_WORDS[self.lang]) for _ in range(3)]
        if v < 0.35:
            p = fakes.human_password(self.r, PW_WORDS[self.lang])
        elif v < 0.55:  # passphrase
            p = "-".join(w) + "-%d" % self.between(2, 99)
        elif v < 0.75:  # letters swapped for digits and symbols
            p = (w[0] + w[1].capitalize()).replace("a", "@").replace("e", "3").replace("o", "0") + str(self.between(1, 99))
        else:
            p = fakes.random_password(self.r)
        return self.mark("password", p)

    def pw_plain(self):
        p = self.pick(PW_WORDS[self.lang]).capitalize() + self.pick(PW_WORDS[self.lang]) + str(self.between(10, 9999))
        if self.chance(0.5):
            p = "".join(self.r.choice(fakes.ALNUM) for _ in range(self.between(12, 20)))
        return self.mark("password", p)

    def token(self):
        n = self.between(27, 43)
        if self.chance(0.5):
            return self.mark("api_token", "".join(self.r.choice(fakes.ALNUM + "-_") for _ in range(n)))
        return self.mark("api_token", "%s_%s" % (self.pick(["live", "prod", "app"]),
                                                 "".join(self.r.choice(fakes.ALNUM) for _ in range(n))))


def _order(c, seq, lo, hi):
    k = c.between(lo, min(hi, len(seq)))
    return [seq[i] for i in sorted(c.sample(range(len(seq)), k))]


def _ts(c):
    return "%02d:%02d" % (c.between(7, 23), c.between(0, 59))


# =============================================================== C1: keyword credentials
def u1_chat(c):
    """Exported chat in which somebody sends a password."""
    a, b = c.first(), c.first()
    d = c.date(2024, 2026)
    before = c.tr({"en": ["are you home already?", "the train is late again", "did you feed the cat?", "can I watch the match at yours?"],
                   "lt": ["ar jau grįžai namo?", "traukinys vėl vėluoja", "ar pamaitinai katę?", "ar galiu pas tave pažiūrėti varžybas?"],
                   "ru": ["ты уже дома?", "поезд опять опаздывает", "ты покормил кота?", "можно у тебя посмотреть матч?"]})
    ask = c.tr({"en": "what was the password for the TV app?", "lt": "koks ten buvo televizijos programėlės slaptažodis?",
                "ru": "какой там был пароль от приложения ТВ?"})
    ans = c.tr({"en": ["password is {p}", "the password should be {p} but try without the capital too"],
                "lt": ["slaptažodis yra {p}", "turėtų būti slaptažodis {p}, jei netiks, parašyk"],
                "ru": ["пароль {p}", "пароль вроде {p}, если не подойдёт, напиши"]})
    after = c.tr({"en": ["works, thanks!", "see you at eight"], "lt": ["veikia, ačiū!", "iki aštuntos"],
                  "ru": ["подошёл, спасибо!", "до восьми"]})
    msgs = [(a, x) for x in c.sample(before, c.between(1, 3))] + [(a, ask), (b, c.pick(ans).format(p=c.pw()))] + \
           [(a, x) for x in _order(c, after, 1, 2)]
    return ["[%s, %s] %s: %s" % (d, _ts(c), who, x) for who, x in msgs]


def u1_handover(c):
    """House-sitting instructions in running text with the alarm or booking password inside a paragraph."""
    t = c.tr({
        "en": ["# While we are away", "Thank you for looking after the house. The plants in the kitchen need water twice a week, the ones upstairs only once.",
               "The boiler sometimes switches itself off; press the green button and wait a minute. If you want to use the computer in the study, the password is {p} and the printer wakes up by itself.",
               "Bins go out on Tuesday evening. Our neighbour has a spare set of keys and knows where the water valve is."],
        "lt": ["# Kol mūsų nebus", "Ačiū, kad prižiūrėsite namus. Virtuvės gėles laistykite du kartus per savaitę, antro aukšto – tik kartą.",
               "Katilas kartais pats išsijungia; paspauskite žalią mygtuką ir minutę palaukite. Jei norėsite naudotis kompiuteriu darbo kambaryje, slaptažodis yra {p}, o spausdintuvas įsijungia pats.",
               "Šiukšlės išvežamos trečiadienio rytą. Kaimynė turi atsarginius raktus ir žino, kur vandens sklendė."],
        "ru": ["# Пока нас не будет", "Спасибо, что присмотрите за домом. Цветы на кухне поливайте два раза в неделю, на втором этаже — один.",
               "Котёл иногда выключается сам; нажмите зелёную кнопку и подождите минуту. Если понадобится компьютер в кабинете, пароль {p}, а принтер включается сам.",
               "Мусор вывозят в среду утром. У соседки есть запасные ключи, и она знает, где перекрыть воду."],
    })
    return [x.format(p=c.pw()) if "{p}" in x else x for x in t]


def u1_xml_export(c):
    """XML export of a password manager or an old mail client."""
    lines = ['<?xml version="1.0" encoding="utf-8"?>', "<export created=\"%s\">" % c.date()]
    for _ in range(c.between(2, 4)):
        lines.append('  <entry title="%s" user="%s" password="%s" />' % (c.service(), c.login(), c.pw().replace("&", "+")))
    c.marks = [dict(m, value=m["value"].replace("&", "+")) for m in c.marks]
    return lines + ["</export>"]


def u1_script(c):
    """Small script with a hard-coded password."""
    cm = c.tr({"en": "send the daily report", "lt": "išsiųsti dienos ataskaitą", "ru": "отправка ежедневного отчёта"})
    return ["# " + cm, "import smtplib", "from email.message import EmailMessage", "",
            'SMTP_HOST = "%s"' % c.host(), 'SMTP_USER = "%s"' % c.login(), 'SMTP_PASSWORD = "%s"' % c.pw(), "",
            "", "def send(text):", "    m = EmailMessage()", "    m.set_content(text)",
            "    with smtplib.SMTP(SMTP_HOST, 587) as s:", "        s.starttls()",
            "        s.login(SMTP_USER, SMTP_PASSWORD)", "        s.send_message(m)"]


def u1_club(c):
    """Notice of a club or school group with a shared sign-in written as user / password."""
    t = c.tr({
        "en": ["# Running club - spring season", "Training starts on {d}, meeting point at the stadium gate.",
               "Results and photos are on the club page (login/password: {u} / {p}).",
               "Please bring a reflective vest, it gets dark early.", "Questions: {n}"],
        "lt": ["# Bėgimo klubas – pavasario sezonas", "Treniruotės prasideda {d}, renkamės prie stadiono vartų.",
               "Rezultatai ir nuotraukos – klubo puslapyje (prisijungimas / slaptažodis: {u} / {p}).",
               "Pasiimkite atspindinčią liemenę, nes anksti temsta.", "Klausimai: {n}"],
        "ru": ["# Беговой клуб — весенний сезон", "Тренировки начинаются {d}, встречаемся у ворот стадиона.",
               "Результаты и фото на странице клуба (логин / пароль: {u} / {p}).",
               "Возьмите светоотражающий жилет, темнеет рано.", "Вопросы: {n}"],
    })
    d, n = c.date(2025, 2026), c.full_name()
    return [x.format(d=d, n=n, u=c.login() if "{u}" in x else "", p=c.pw() if "{p}" in x else "") for x in t]


# =============================================================== C2: credentials without keywords
def u2_one_line(c):
    """Devices with address, user and secret on one line, separated by spaces or slashes."""
    dev = c.tr({"en": ["camera", "heating panel", "till", "door station", "scanner"],
                "lt": ["kamera", "šildymo valdiklis", "kasa", "telefonspynė", "skeneris"],
                "ru": ["камера", "котёл", "касса", "домофон", "сканер"]})
    sep = c.pick([" / ", "  ", " | ", ", "])
    return [sep.join([x, c.ip() if c.chance(0.6) else c.host(), c.login(), c.pw()]) for x in c.sample(dev, c.between(2, 4))]


def u2_curl(c):
    """Shell script that calls an API with a bearer token."""
    cm = c.tr({"en": "# fetch yesterday's readings", "lt": "# parsiųsti vakarykščius rodmenis", "ru": "# скачать вчерашние показания"})
    s = c.service().lower()
    return ["#!/bin/sh", cm, "set -e", 'DAY=$(date -d yesterday +%F)',
            'curl -s -H "Authorization: Bearer %s" \\' % c.token(),
            '  "https://api.%s.example.com/v2/readings?day=$DAY" -o "readings-$DAY.json"' % s,
            'gzip -f "readings-$DAY.json"']


def u2_compose(c):
    """Container configuration with secrets inside URLs."""
    red = c.mark("connection_string", "redis://:%s@cache:6379/0" % c.pw_plain())
    mq = c.mark("connection_string", "amqp://%s:%s@%s:5672/" % (c.login(), c.pw_plain(), c.host()))
    lines = ["services:", "  web:", "    image: shop/web:%s" % fakes.version_string(c.r), "    ports:", '      - "8080:80"',
             "    environment:", "      LANG: %s" % c.tr({"en": "en_GB.UTF-8", "lt": "lt_LT.UTF-8", "ru": "ru_RU.UTF-8"}),
             "      CACHE_URL: " + red]
    if c.chance(0.6):
        lines.append("      QUEUE_URL: " + mq)
    else:
        c.marks = [m for m in c.marks if m["value"] in "\n".join(lines)]
    return lines + ["    restart: unless-stopped", "  cache:", "    image: redis:7"]


def u2_pem(c):
    """Private key file pasted into a text file together with a reminder."""
    note = c.tr({"en": "for the %s machine", "lt": "kompiuteriui %s", "ru": "для машины %s"}) % c.host()
    raw = base64.b64encode(bytes(c.r.getrandbits(8) for _ in range(288))).decode()
    body = [raw[i:i + 64] for i in range(0, len(raw), 64)]
    c.mark("private_key", body[0])
    return [note, "", "-----BEGIN PRIVATE KEY-----"] + body + ["-----END PRIVATE KEY-----"]


def u2_sticky(c):
    """Copy of a sticky note: a service or device name, a user name or e-mail and the secret below."""
    names = c.tr({"en": ["tax office", "gym", "electricity", "kids' games", "old phone", "pharmacy"],
                  "lt": ["VMI", "sporto klubas", "elektra", "vaikų žaidimai", "senas telefonas", "vaistinė"],
                  "ru": ["налоговая", "спортзал", "электричество", "детские игры", "старый телефон", "аптека"]})
    lines = []
    for x in c.sample(names, c.between(2, 4)):
        lines += [x, c.email_ctx() if c.chance(0.5) else c.login(), c.pw(), ""]
    return lines[:-1]


# =============================================================== C3: personal identifiers
def _national(c, birth=None, female=None):
    if c.lang == "lt":
        return c.mark("personal_code", fakes.lt_personal_code(c.r, birth=birth or fakes.random_date(c.r, 1955, 2003), female=bool(female)))
    if c.lang == "ru":
        return c.mark("personal_code", fakes.ru_snils(c.r))
    return c.mark("personal_code", fakes.uk_nino(c.r))


def u3_rental(c):
    """Rental agreement: the identifiers are inside long sentences."""
    f, l, fem = c.person()
    f2, l2, _ = c.person()
    nat = _national(c, female=fem)
    ib = c.mark("iban", fakes.iban(c.r, "GB" if c.lang == "en" else "LT")) if c.lang != "ru" else \
        c.mark("id_document", fakes.ru_passport(c.r))
    rent = c.between(4, 12) * 50
    t = c.tr({
        "en": ["# Tenancy agreement", "This agreement is made on {d} between {b} (the landlord) and {a}, NI number {n}, currently living at {ad} (the tenant).",
               "The landlord lets the flat to the tenant for twelve months. The rent is {r} pounds a month and is paid by the fifth day of the month to the account {i}.",
               "The tenant keeps the flat clean and reports any damage without delay.", "Either party may end the agreement with one month's notice."],
        "lt": ["# Nuomos sutartis", "Ši sutartis sudaryta {d} tarp nuomotojo {b} ir nuomininko {a}, a. k. {n}, gyvenančio adresu {ad}.",
               "Nuomotojas išnuomoja butą dvylikai mėnesių. Nuomos kaina – {r} eurų per mėnesį, mokama iki penktos mėnesio dienos į sąskaitą {i}.",
               "Nuomininkas palaiko švarą ir nedelsdamas praneša apie gedimus.", "Kiekviena šalis gali nutraukti sutartį įspėjusi prieš mėnesį."],
        "ru": ["# Договор найма", "Договор заключён {d} между наймодателем {b} и нанимателем {a}, паспорт {i}, СНИЛС {n}, проживающим по адресу: {ad}.",
               "Наймодатель сдаёт квартиру на двенадцать месяцев. Плата составляет {r} евро в месяц и вносится до пятого числа.",
               "Наниматель поддерживает чистоту и сразу сообщает о поломках.", "Любая сторона может расторгнуть договор, предупредив за месяц."],
    })
    return [x.format(d=c.date(), a="%s %s" % (f, l), b="%s %s" % (f2, l2), n=nat, ad=c.address(), r=rent, i=ib) for x in t]


def u3_customer_json(c):
    """Customer record exported from an online shop or clinic."""
    f, l, fem = c.person()
    birth = fakes.random_date(c.r, 1955, 2003)
    data = {"customerId": c.between(1000, 99999), "firstName": f, "lastName": l, "birthDate": birth.isoformat(),
            "nationalId": _national(c, birth, fem), "phone": c.phone(), "newsletter": c.chance(0.5)}
    if c.chance(0.5):
        data["payout"] = {"iban": c.mark("iban", fakes.iban(c.r, "GB" if c.lang == "en" else "LT")), "currency": "EUR"}
    return json.dumps(data, ensure_ascii=False, indent=2).split("\n")


def u3_referral(c):
    """Medical referral with the patient's personal code."""
    f, l, fem = c.person()
    birth = fakes.random_date(c.r, 1955, 2003)
    t = c.tr({
        "en": ["# Referral", "Patient {a}, born {b}, NINO {n}.", "Complains of knee pain after running for about three weeks. No swelling, full range of movement.",
               "Please assess and advise on physiotherapy.", "Dr {g}"],
        "lt": ["# Siuntimas", "Pacientas (-ė) {a}, gim. {b}, a.k. {n}.", "Apie tris savaites skundžiasi kelio skausmu po bėgimo. Patinimo nėra, judesiai pilni.",
               "Prašome įvertinti ir rekomenduoti kineziterapiją.", "Gyd. {g}"],
        "ru": ["# Направление", "Пациент {a}, {b} г. р., СНИЛС {n}.", "Около трёх недель жалуется на боль в колене после бега. Отёка нет, движения в полном объёме.",
               "Прошу осмотреть и дать рекомендации по лечебной физкультуре.", "Врач {g}"],
    })
    n = _national(c, birth, fem)
    return [x.format(a="%s %s" % (f, l), b=birth.strftime("%d.%m.%Y"), n=n, g=c.full_name()) for x in t]


def u3_payroll(c):
    """Semicolon-separated payroll export with bank accounts."""
    rows = [c.tr({"en": "employee;department;net pay;account", "lt": "darbuotojas;skyrius;išmokama suma;sąskaita",
                  "ru": "сотрудник;отдел;к выплате;счёт"})]
    dep = c.tr({"en": ["sales", "kitchen", "office"], "lt": ["pardavimai", "virtuvė", "biuras"], "ru": ["продажи", "кухня", "офис"]})
    for _ in range(c.between(3, 6)):
        acc = c.mark("iban", fakes.iban(c.r, "GB" if c.lang == "en" else "LT")) if c.lang != "ru" else \
            c.mark("bank_account", fakes.ru_account(c.r, fakes.ru_bik(c.r)))
        rows.append("%s;%s;%d,%02d;%s" % (c.full_name(), c.pick(dep), c.between(700, 2900), c.between(0, 99), acc))
    return rows


def u3_hotel_mail(c):
    """E-mail to a hotel with the card number and the passport number given in the text."""
    card = c.mark("card_number", fakes.card_number(c.r))
    if c.chance(0.4):  # typed without spaces
        c.marks[-1]["value"] = card = card.replace(" ", "")
    doc = c.mark("id_document", {"lt": fakes.lt_document_number, "ru": fakes.ru_passport, "en": fakes.passport_number_9}[c.lang](c.r))
    t = c.tr({
        "en": ["Good morning,", "", "we would like to confirm the room for two nights from {d}. As you asked, the card to hold the booking is {k}, expiry {e}.",
               "My travel document is {p}. We will arrive late, after ten.", "", "Best wishes,", "{a}"],
        "lt": ["Labas rytas,", "", "norėtume patvirtinti kambarį dviem naktims nuo {d}. Kaip prašėte, kortelė rezervacijai {k}, galioja iki {e}.",
               "Mano paso numeris {p}. Atvyksime vėlai, po dešimtos.", "", "Linkėjimai", "{a}"],
        "ru": ["Доброе утро!", "", "Хотим подтвердить номер на две ночи с {d}. Как вы просили, карта для брони {k}, срок {e}.",
               "Мой документ: {p}. Приедем поздно, после десяти.", "", "Всего доброго,", "{a}"],
    })
    d, e, a = c.date(2026, 2027), fakes.card_expiry(c.r), c.full_name()
    return [x.format(d=d, k=card, e=e, p=doc, a=a) for x in t]


# =============================================================== C4: about passwords, no secret
def u4_news(c):
    t = c.tr({
        "en": ["# Shop chain confirms data leak", "A retail chain said on {d} that attackers had copied a customer database with about {n} thousand records.",
               "The database held e-mail addresses and hashed passwords. Card data was stored separately and was not affected, the company said.",
               "Customers were asked to choose a new password and to change it on other sites where they used the same one.",
               "Researchers say that \"123456\" and \"qwerty\" are still among the most common passwords in such leaks.",
               "The data protection authority has opened an investigation."],
        "lt": ["# Prekybos tinklas patvirtino duomenų nutekėjimą", "Prekybos tinklas {d} pranešė, kad įsilaužėliai nukopijavo klientų duomenų bazę, kurioje apie {n} tūkst. įrašų.",
               "Bazėje buvo el. pašto adresai ir maišos funkcija apsaugoti slaptažodžiai. Kortelių duomenys laikomi atskirai ir nenukentėjo, teigia įmonė.",
               "Klientų paprašyta susikurti naują slaptažodį ir pakeisti jį kitose svetainėse, kur naudojamas tas pats.",
               "Tyrėjai sako, kad „123456“ ir „qwerty“ tebėra vieni dažniausių slaptažodžių tokiuose duomenyse.",
               "Duomenų apsaugos inspekcija pradėjo tyrimą."],
        "ru": ["# Торговая сеть подтвердила утечку данных", "Торговая сеть сообщила {d}, что злоумышленники скопировали базу клиентов, около {n} тысяч записей.",
               "В базе были адреса почты и хеши паролей. Данные карт хранились отдельно и не пострадали, утверждает компания.",
               "Клиентов попросили задать новый пароль и сменить его на других сайтах, где используется тот же.",
               "Исследователи отмечают, что «123456» и «qwerty» по-прежнему среди самых частых паролей в таких утечках.",
               "Регулятор начал проверку."],
    })
    return [x.format(d=c.date(), n=c.between(20, 900)) for x in t[:2] + _order(c, t[2:], 2, 4)]


def u4_validator(c):
    """Program code that checks the strength of a password."""
    cm = c.tr({"en": "checks a new password before it is saved", "lt": "patikrina naują slaptažodį prieš išsaugant",
               "ru": "проверяет новый пароль перед сохранением"})
    n = c.pick([8, 10, 12])
    return ["import re", "import hashlib", "", "MIN_PASSWORD_LENGTH = %d" % n, "", "", "def check_password(password, user_name):",
            '    """%s"""' % cm, "    if len(password) < MIN_PASSWORD_LENGTH:", '        return "too_short"',
            '    if not re.search(r"[A-Z]", password) or not re.search(r"[0-9]", password):', '        return "too_simple"',
            "    if user_name.lower() in password.lower():", '        return "contains_user_name"', "    return None", "", "",
            "def hash_password(password, salt):", '    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, %d)' % c.pick([200000, 600000])]


def u4_env_example(c):
    """Example configuration with placeholders instead of secrets."""
    ph = c.tr({"en": ["<your password>", "changeme", "your-password-here"], "lt": ["<jūsų slaptažodis>", "irasykite-slaptazodi", "changeme"],
               "ru": ["<ваш пароль>", "changeme", "vash-parol"]})
    cm = c.tr({"en": "# copy this file to .env and fill in the values", "lt": "# nukopijuokite failą kaip .env ir įrašykite reikšmes",
               "ru": "# скопируйте файл в .env и заполните значения"})
    return [cm, "APP_ENV=local", "DB_HOST=localhost", "DB_PORT=5432", "DB_USER=app", "DB_PASSWORD=" + c.pick(ph),
            "MAIL_PASSWORD=" + c.pick(ph), "API_TOKEN=", "LOG_LEVEL=info"]


def u4_survey(c):
    """Survey answers about password habits."""
    rows = [c.tr({"en": "respondent,age,reuses passwords,uses a password manager,comment",
                  "lt": "respondentas,amžius,kartoja slaptažodžius,naudoja slaptažodžių tvarkyklę,pastaba",
                  "ru": "респондент,возраст,повторяет пароли,пользуется менеджером паролей,комментарий"})]
    yn = c.tr({"en": ["yes", "no", "sometimes"], "lt": ["taip", "ne", "kartais"], "ru": ["да", "нет", "иногда"]})
    cm = c.tr({"en": ["", "writes passwords on paper", "forgets them often", "got a warning last year"],
               "lt": ["", "užsirašo ant lapelio", "dažnai pamiršta", "pernai gavo įspėjimą"],
               "ru": ["", "записывает на бумаге", "часто забывает", "в прошлом году получил предупреждение"]})
    for i in range(c.between(5, 10)):
        rows.append("R%02d,%d,%s,%s,%s" % (i + 1, c.between(18, 70), c.pick(yn), c.pick(yn), c.pick(cm)))
    return rows


def u4_phishing(c):
    """Warning about phishing e-mails, with a quoted example."""
    t = c.tr({
        "en": ["# Beware of fake bank messages", "This week several colleagues received an e-mail titled \"Your login will be blocked\".",
               "The link leads to www.secure-check.example.net, a page that looks like the bank's and asks for the user name, password and the code from the phone.",
               "The bank never asks for a password by e-mail. Close the page and call the number on the back of your card.",
               "If you already typed your password there, change it now and tell {a}."],
        "lt": ["# Saugokitės netikrų banko laiškų", "Šią savaitę keli kolegos gavo laišką „Jūsų prisijungimas bus užblokuotas“.",
               "Nuoroda veda į www.secure-check.example.net – puslapį, panašų į banko, kuris prašo naudotojo vardo, slaptažodžio ir kodo iš telefono.",
               "Bankas niekada neprašo slaptažodžio laišku. Uždarykite puslapį ir paskambinkite kortelės gale nurodytu numeriu.",
               "Jei slaptažodį jau įvedėte, iškart jį pakeiskite ir praneškite: {a}."],
        "ru": ["# Осторожно: поддельные письма от банка", "На этой неделе несколько коллег получили письмо «Ваш логин будет заблокирован».",
               "Ссылка ведёт на www.secure-check.example.net — страницу, похожую на банковскую, где просят имя, пароль и код из телефона.",
               "Банк никогда не спрашивает пароль по почте. Закройте страницу и позвоните по номеру на обороте карты.",
               "Если вы уже ввели пароль, сразу смените его и сообщите: {a}."],
    })
    return [x.format(a=c.full_name()) for x in t]


# =============================================================== C5: look-alike strings
def u5_log(c):
    """Web-server log with addresses, request IDs and session hashes."""
    paths = ["/index.html", "/static/app.%s.js" % fakes.short_commit(c.r), "/img/logo.png", "/api/v1/items?page=2", "/favicon.ico"]
    out = []
    for _ in range(c.between(6, 12)):
        out.append('%s - - [%02d/Mar/2026:%s:%02d +0200] "GET %s HTTP/1.1" %d %d req=%s' % (
            fakes.ip_address(c.r), c.between(1, 30), _ts(c), c.between(0, 59), c.pick(paths), c.pick([200, 200, 304, 404]),
            c.between(120, 90000), fakes.uuid4(c.r)))
    return out


def u5_lockfile(c):
    """Package lock file with integrity hashes."""
    pk = {}
    for n in c.sample(["left-align", "tiny-date", "color-mix", "deep-copy", "event-bus", "path-join"], c.between(2, 4)):
        raw = base64.b64encode(bytes(c.r.getrandbits(8) for _ in range(64))).decode()
        pk["node_modules/" + n] = {"version": fakes.version_string(c.r), "integrity": "sha512-" + raw}
    name = c.tr({"en": "garden-site", "lt": "sodo-svetaine", "ru": "sait-sada"})
    return json.dumps({"name": name, "lockfileVersion": 3, "packages": pk}, indent=2).split("\n")


def u5_parcel(c):
    """Delivery notice with order, parcel and customer numbers."""
    t = c.tr({
        "en": ["Your parcel is on its way", "Order number: {o}", "Parcel: {t}", "Customer number: {n}", "Expected delivery: {d}, between 9:00 and 17:00.",
               "Nobody at home? The courier leaves the parcel in locker {l}."],
        "lt": ["Jūsų siunta jau pakeliui", "Užsakymo numeris: {o}", "Siunta: {t}", "Kliento numeris: {n}", "Numatoma pristatymo data: {d}, 9:00–17:00.",
               "Nieko nebus namuose? Kurjeris paliks siuntą paštomate {l}."],
        "ru": ["Ваша посылка уже в пути", "Номер заказа: {o}", "Посылка: {t}", "Номер клиента: {n}", "Ожидаемая доставка: {d}, с 9:00 до 17:00.",
               "Никого не будет дома? Курьер оставит посылку в постамате {l}."],
    })
    f = {"o": fakes.order_number(c.r, c.pick(["WEB", "A", "NR"])), "t": fakes.tracking_number(c.r), "n": "%08d" % c.between(10000000, 99999999),
         "d": c.date(2026, 2026), "l": "%s%d" % (c.pick("ABCD"), c.between(10, 99))}
    return [x.format(**f) for x in t]


def u5_parts(c):
    """Parts list with model and article numbers."""
    items = c.tr({"en": ["door seal", "drain pump", "filter", "belt", "handle"], "lt": ["durelių tarpinė", "vandens siurblys", "filtras", "diržas", "rankena"],
                  "ru": ["уплотнитель двери", "сливной насос", "фильтр", "ремень", "ручка"]})
    head = c.tr({"en": "Washing machine WMX%d%s, spare parts", "lt": "Skalbyklė WMX%d%s, atsarginės dalys", "ru": "Стиральная машина WMX%d%s, запчасти"})
    lines = [head % (c.between(1000, 9999), c.pick(["EU", "PL", "B"]))]
    for x in c.sample(items, c.between(3, 5)):
        art = "".join(c.r.choice("ABCDEFGHKLMNPRSTUVWXYZ") for _ in range(2)) + "%05d-%02d%s" % (c.between(0, 99999), c.between(0, 99), c.pick("AXZ"))
        lines.append("%s: %s, %d.%02d EUR" % (x, art, c.between(3, 60), c.between(0, 99)))
    return lines


def u5_html(c):
    """Small web page with colour codes, a tracking-free embedded image and element IDs."""
    img = base64.b64encode(bytes(c.r.getrandbits(8) for _ in range(90))).decode()
    title = c.tr({"en": "Photo evening", "lt": "Nuotraukų vakaras", "ru": "Вечер фотографий"})
    body = c.tr({"en": "We show pictures from the trip on Friday at seven.", "lt": "Penktadienį septintą rodysime kelionės nuotraukas.",
                 "ru": "В пятницу в семь покажем фотографии из поездки."})
    return ["<!DOCTYPE html>", '<html lang="%s">' % c.lang, '<head><meta charset="utf-8"><title>%s</title>' % title,
            "<style>body{background:#%s;color:#%s}</style></head>" % (fakes.short_commit(c.r)[:6], fakes.short_commit(c.r)[:6]),
            '<body id="p%s">' % fakes.short_commit(c.r), "<h1>%s</h1>" % title, "<p>%s</p>" % body,
            '<img alt="" src="data:image/png;base64,%s">' % img, "</body></html>"]


# =============================================================== C6: ordinary documents
def u6_diary(c):
    t = c.tr({
        "en": ["{d}", "It rained all morning, so we stayed in and finally sorted the old photographs.", "{a} called in the afternoon; they are moving to {y} in the autumn.",
               "I started the book everybody talks about, but it is slow so far.", "Tomorrow: dentist at 9:30, then the market."],
        "lt": ["{d}", "Visą rytą lijo, todėl likome namie ir pagaliau sutvarkėme senas nuotraukas.", "Po pietų skambino {a}; rudenį jie kraustosi į kitą miestą.",
               "Pradėjau knygą, apie kurią visi kalba, bet kol kas lėta.", "Rytoj: odontologas 9:30, paskui turgus."],
        "ru": ["{d}", "Всё утро шёл дождь, поэтому мы остались дома и наконец разобрали старые фотографии.", "Днём звонили друзья: осенью они переезжают.",
               "Начал книгу, о которой все говорят, но пока скучновато.", "Завтра: стоматолог в 9:30, потом рынок."],
    })
    return [x.format(d=c.date(), a=c.first(), y=c.city()) for x in t[:1] + _order(c, t[1:], 3, 4)]


def u6_budget(c):
    rows = [c.tr({"en": "month;rent;food;transport;other", "lt": "mėnuo;nuoma;maistas;transportas;kita", "ru": "месяц;аренда;еда;транспорт;прочее"})]
    months = c.tr({"en": ["January", "February", "March", "April", "May", "June"], "lt": ["sausis", "vasaris", "kovas", "balandis", "gegužė", "birželis"],
                   "ru": ["январь", "февраль", "март", "апрель", "май", "июнь"]})
    for m in months[:c.between(3, 6)]:
        rows.append("%s;%d;%d,%02d;%d;%d,%02d" % (m, c.between(8, 18) * 50, c.between(180, 420), c.between(0, 99), c.between(20, 90), c.between(0, 200), c.between(0, 99)))
    return rows


def u6_lecture(c):
    t = c.tr({
        "en": ["# Lecture 4: photosynthesis", "Light reactions take place in the thylakoid membranes, the Calvin cycle in the stroma.",
               "6 CO2 + 6 H2O -> C6H12O6 + 6 O2", "Chlorophyll a absorbs best at about 430 and 662 nm.", "Read pages 112-130 and answer questions 3, 5 and 8.",
               "Ask about C4 plants at the seminar."],
        "lt": ["# 4 paskaita: fotosintezė", "Šviesos reakcijos vyksta tilakoidų membranose, Kalvino ciklas – stromoje.",
               "6 CO2 + 6 H2O -> C6H12O6 + 6 O2", "Chlorofilas a geriausiai sugeria apie 430 ir 662 nm bangas.", "Perskaityti 112–130 p. ir atsakyti į 3, 5 ir 8 klausimus.",
               "Per seminarą paklausti apie C4 augalus."],
        "ru": ["# Лекция 4: фотосинтез", "Световые реакции идут в мембранах тилакоидов, цикл Кальвина — в строме.",
               "6 CO2 + 6 H2O -> C6H12O6 + 6 O2", "Хлорофилл a лучше всего поглощает около 430 и 662 нм.", "Прочитать с. 112–130 и ответить на вопросы 3, 5 и 8.",
               "На семинаре спросить про C4-растения."],
    })
    return t[:2] + _order(c, t[2:], 2, 4)


def u6_invitation(c):
    t = c.tr({
        "en": ["You are invited!", "{a} turns {n} and we are having a party on {d} at 15:00.", "Place: {ad}", "Please let us know by phone if you can come: {p}", "No presents, just bring a good mood."],
        "lt": ["Kviečiame į šventę!", "Švęsime {n}-ąjį gimtadienį {d}, 15:00 val. Jubiliatas – {a}.", "Vieta: {ad}", "Ar atvyksite, praneškite telefonu {p}", "Dovanų nereikia, atsineškite gerą nuotaiką."],
        "ru": ["Приглашаем на праздник!", "{a} празднует день рождения: {n}! Ждём вас {d} в 15:00.", "Место: {ad}", "Сообщите, пожалуйста, придёте ли вы: {p}", "Подарков не нужно, берите хорошее настроение."],
    })
    f = {"a": c.first(), "n": c.between(6, 70), "d": c.date(2026, 2026), "ad": c.address(), "p": c.phone()}
    return [x.format(**f) for x in t]


def u6_workout(c):
    t = c.tr({
        "en": ["# Training plan", "| day | exercise | sets |", "|---|---|---|", "| Mon | squats, 40 kg | 3x10 |", "| Wed | run 5 km, 5:40 min/km | 1 |", "| Fri | bench press, 35 kg | 4x8 |", "| Sun | rest or swimming | - |"],
        "lt": ["# Treniruočių planas", "| diena | pratimas | serijos |", "|---|---|---|", "| Pr | pritūpimai, 40 kg | 3x10 |", "| Tr | bėgimas 5 km, 5:40 min/km | 1 |", "| Pn | spaudimas gulint, 35 kg | 4x8 |", "| Sk | poilsis arba baseinas | - |"],
        "ru": ["# План тренировок", "| день | упражнение | подходы |", "|---|---|---|", "| Пн | приседания, 40 кг | 3x10 |", "| Ср | бег 5 км, 5:40 мин/км | 1 |", "| Пт | жим лёжа, 35 кг | 4x8 |", "| Вс | отдых или бассейн | - |"],
    })
    return t[:3] + _order(c, t[3:], 2, 4)


def u6_cover_letter(c):
    t = c.tr({
        "en": ["Dear hiring team,", "", "I am writing about the position of warehouse planner published on {d}.", "For the last {n} years I have scheduled deliveries for a furniture company and led a team of four.",
               "I speak English and German and hold a category B driving licence.", "I would be glad to meet you and talk about the work.", "", "Yours sincerely,", "{a}", "{p}"],
        "lt": ["Gerbiama atrankos komanda,", "", "rašau dėl sandėlio planuotojo pareigų, paskelbtų {d}.", "Pastaruosius {n} metus planavau baldų įmonės pristatymus ir vadovavau keturių žmonių komandai.",
               "Kalbu lietuviškai ir angliškai, turiu B kategorijos vairuotojo pažymėjimą.", "Mielai susitikčiau ir aptarčiau darbą.", "", "Pagarbiai", "{a}", "{p}"],
        "ru": ["Здравствуйте!", "", "Пишу по поводу вакансии планировщика склада, опубликованной {d}.", "Последние {n} года я планировал доставки мебельной компании и руководил командой из четырёх человек.",
               "Говорю по-русски и по-английски, есть водительские права категории B.", "Буду рад встретиться и обсудить работу.", "", "С уважением,", "{a}", "{p}"],
    })
    f = {"d": c.date(), "n": c.between(2, 4), "a": c.full_name(), "p": c.phone()}
    return [x.format(**f) for x in t]


TEMPLATES = {
    "C1": [("u1_chat", u1_chat, ("txt",)), ("u1_handover", u1_handover, ("docx", "txt")), ("u1_xml_export", u1_xml_export, ("xml",)),
           ("u1_script", u1_script, ("py",)), ("u1_club", u1_club, ("docx", "txt", "md"))],
    "C2": [("u2_one_line", u2_one_line, ("txt", "docx")), ("u2_curl", u2_curl, ("sh",)), ("u2_compose", u2_compose, ("yaml",)),
           ("u2_pem", u2_pem, ("txt",)), ("u2_sticky", u2_sticky, ("txt", "docx"))],
    "C3": [("u3_rental", u3_rental, ("docx", "txt")), ("u3_customer_json", u3_customer_json, ("json",)), ("u3_referral", u3_referral, ("docx", "txt")),
           ("u3_payroll", u3_payroll, ("csv",)), ("u3_hotel_mail", u3_hotel_mail, ("txt",))],
    "C4": [("u4_news", u4_news, ("txt", "docx")), ("u4_validator", u4_validator, ("py",)), ("u4_env_example", u4_env_example, ("env",)),
           ("u4_survey", u4_survey, ("csv",)), ("u4_phishing", u4_phishing, ("txt", "docx", "md"))],
    "C5": [("u5_log", u5_log, ("log",)), ("u5_lockfile", u5_lockfile, ("json",)), ("u5_parcel", u5_parcel, ("txt", "docx")),
           ("u5_parts", u5_parts, ("txt", "md")), ("u5_html", u5_html, ("html",))],
    "C6": [("u6_diary", u6_diary, ("txt", "docx")), ("u6_budget", u6_budget, ("csv",)), ("u6_lecture", u6_lecture, ("md", "docx")),
           ("u6_invitation", u6_invitation, ("txt", "docx")), ("u6_workout", u6_workout, ("md",)), ("u6_cover_letter", u6_cover_letter, ("docx", "txt"))],
}
