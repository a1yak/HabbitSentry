"""Templates for the sensitive classes C1-C3 of Experiment 1 (Table 2 of the thesis).

C1  credentials introduced by a keyword ("password", "slaptažodis", "пароль");
C2  credentials without keywords: host, login and secret on separate lines, API keys, connection
    strings (no word of the v3 credential keyword lists may appear; tests check this);
C3  personal identifiers: personal code, passport or identity card number, IBAN, payment card.
"""

import json

import fakes


# =============================================================== C1: keyword credentials
_C1_SERVICES = {
    "en": ["Gmail", "Netflix", "Amazon", "eBay", "Spotify", "work laptop", "council tax portal", "PayPal",
           "Dropbox", "school portal"],
    "lt": ["Gmail", "Netflix", "Pigu.lt", "Delfi Plius", "darbo kompiuteris", "Telia savitarna",
           "e. dienynas", "Spotify", "Dropbox", "Elektroninių valdžios vartų paskyra"],
    "ru": ["Госуслуги", "Яндекс Почта", "Wildberries", "Ozon", "ВКонтакте", "рабочий ноутбук",
           "личный кабинет МТС", "Кинопоиск", "Dropbox", "электронный дневник"],
}


def c1_accounts_note(c):
    """A list of accounts with 'login ..., password ...' on each line."""
    head = c.tr({"en": "# Accounts", "lt": "# Paskyros", "ru": "# Аккаунты"})
    fmt = c.tr({
        "en": ["{s}: login {u}, password {p}", "{s} - user {u} / password: {p}", "{s}\tpassword {p}"],
        "lt": ["{s}: prisijungimas {u}, slaptažodis {p}", "{s} - vartotojas {u} / slaptažodis: {p}",
               "{s}\tslaptažodis {p}"],
        "ru": ["{s}: логин {u}, пароль {p}", "{s} - пользователь {u} / пароль: {p}", "{s}\tпароль {p}"],
    })
    lines = [head, ""] if c.chance(0.6) else []
    for s in c.sample(_C1_SERVICES[c.lang], c.between(3, 5)):
        f = c.pick(fmt)
        if c.fmt == "md":
            f = "- " + f
        lines.append(f.format(s=s, u=c.login() if "{u}" in f else "", p=c.pw()))
    return lines


def c1_wifi(c):
    """Home network note: network name and keyword-introduced password, router admin password."""
    t = c.tr({
        "en": ["# Home Wi-Fi", "Network: {ssid}", "Password: {p1}", "",
               "Router settings: http://{ip}", "Admin password: {p2}"],
        "lt": ["# Namų Wi-Fi", "Tinklas: {ssid}", "Slaptažodis: {p1}", "",
               "Maršrutizatoriaus nustatymai: http://{ip}", "Administratoriaus slaptažodis: {p2}"],
        "ru": ["# Домашний Wi-Fi", "Сеть: {ssid}", "Пароль: {p1}", "",
               "Настройки роутера: http://{ip}", "Пароль администратора: {p2}"],
    })
    if c.chance(0.4):
        t = t[:3]
    ssid = "%s-%s" % (c.pick(["Home", "Namai", "Dom", "TP-Link", "Zyxel", "Keenetic"]), fakes.pin(c.r, 4))
    out = []
    for x in t:
        if "{p1}" in x:
            x = x.replace("{p1}", c.pw())
        if "{ip}" in x:
            x = x.replace("{ip}", c.ip())
        if "{p2}" in x:
            x = x.replace("{p2}", c.pw())
        out.append(x.replace("{ssid}", ssid))
    return out


def c1_csv(c):
    """Spreadsheet export of accounts with a localized 'password' column."""
    header = c.tr({"en": "service,login,password,note", "lt": "paslauga,prisijungimas,slaptažodis,pastaba",
                   "ru": "сервис,логин,пароль,примечание"})
    notes = c.tr({"en": ["", "old", "changed in May", "shared with family"],
                  "lt": ["", "senas", "keistas gegužę", "bendras su šeima"],
                  "ru": ["", "старый", "менял в мае", "общий с семьёй"]})
    rows = [header]
    for s in c.sample(_C1_SERVICES[c.lang], c.between(3, 6)):
        rows.append("%s,%s,%s,%s" % (s.replace(",", " "), c.login(), c.pw(), c.pick(notes)))
    return rows


def c1_message(c):
    """A short message that passes on a shared account password."""
    to, frm, s = c.first(), c.first(), c.pick(_C1_SERVICES[c.lang])
    t = c.tr({
        "en": ["Hi {to},", "", "the password for the shared {s} account is: {p}",
               "Please change it after the first login.", "", "Thanks, {frm}"],
        "lt": ["Sveiki,", "", "bendros paskyros „{s}“ slaptažodis: {p}",
               "Prisijungus pirmą kartą, prašau jį pakeisti.", "", "Ačiū, {frm}"],
        "ru": ["Привет, {to}!", "", "Пароль от общего аккаунта «{s}»: {p}",
               "После первого входа, пожалуйста, смени его.", "", "Спасибо, {frm}"],
    })
    return [x.format(to=to, frm=frm, s=s, p=c.pw() if "{p}" in x else "") for x in t]


def c1_todo(c):
    """A to-do note in which one or two items carry a password or PIN after a keyword."""
    items = c.tr({
        "en": ["buy milk and bread", "call the dentist", "pay the electricity bill", "book the car service",
               "send photos to grandma", "return library books"],
        "lt": ["nupirkti pieno ir duonos", "paskambinti odontologui", "sumokėti už elektrą",
               "užsiregistruoti automobilio servise", "nusiųsti nuotraukas močiutei", "grąžinti knygas į biblioteką"],
        "ru": ["купить молоко и хлеб", "позвонить стоматологу", "оплатить электричество",
               "записаться в автосервис", "отправить фото бабушке", "сдать книги в библиотеку"],
    })
    secret_lines = c.tr({
        "en": ["new bank app password: {p}", "card PIN code (password): {pin}", "laptop password {p}"],
        "lt": ["naujas banko programėlės slaptažodis: {p}", "kortelės PIN (slaptažodis): {pin}",
               "nešiojamojo kompiuterio slaptažodis {p}"],
        "ru": ["новый пароль от банковского приложения: {p}", "пароль (ПИН) карты: {pin}",
               "пароль от ноутбука {p}"],
    })
    lines = c.sample(items, c.between(3, 5))
    for s in c.sample(secret_lines, c.between(1, 2)):
        pos = c.between(0, len(lines))
        if "{pin}" in s:
            s = s.format(pin=c.pin())
        else:
            s = s.format(p=c.pw())
        lines.insert(pos, s)
    prefix = "- [ ] " if c.fmt == "md" else c.pick(["- ", "* ", ""])
    head = c.tr({"en": "# To do", "lt": "# Darbai", "ru": "# Дела"})
    return [head] + [prefix + x for x in lines]


# =============================================================== C2: credentials without keywords
def c2_server_blocks(c):
    """Like the supervisor's 'serveriai.txt': blocks of host / user / secret lines, no keywords."""
    labels = c.tr({
        "en": ["office NAS", "home server", "test VM", "family photo storage", "old web hosting"],
        "lt": ["biuro NAS", "namų serveris", "testinė VM", "šeimos nuotraukų saugykla", "senas hostingas"],
        "ru": ["NAS в офисе", "домашний сервер", "тестовая ВМ", "семейный фотоархив", "старый хостинг"],
    })
    lines = []
    for lab in c.sample(labels, c.between(2, 4)):
        if lines:
            lines.append("")
        if c.chance(0.7):
            lines.append(("# " if c.fmt == "md" else "") + lab)
        h = c.ip() if c.chance(0.4) else c.host()
        if c.chance(0.4):
            h = "%s:%d" % (h, fakes.port(c.r))
        lines.append(h)
        lines.append(c.login())
        lines.append(c.pw())
    return lines


def c2_env(c):
    """A .env file: connection strings with embedded secrets and tokens under neutral names."""
    comment = c.tr({"en": "# production", "lt": "# produkcinė aplinka", "ru": "# боевой сервер"})
    db = c.mark("connection_string", "postgresql://%s:%s@%s:5432/%s" % (
        c.login(), c.pw_plain(), c.host(), c.pick(["app", "shop", "crm", "blog"])))
    svc = c.service().upper()
    lines = [comment, "APP_ENV=production", "APP_PORT=%d" % c.pick([8000, 8080, 3000]),
             "DATABASE_URL=" + db,
             "%s_API_KEY=%s" % (svc, c.token())]
    if c.chance(0.6):
        smtp = c.mark("connection_string", "smtp://%s:%s@%s:587" % (c.login(), c.pw_plain(), c.host()))
        lines.append("MAIL_URL=" + smtp)
    if c.chance(0.5):
        lines.append("AUTH_TOKEN=" + c.token())
    return lines


def c2_config(c):
    """YAML or INI service configuration with a DSN and an API key under neutral names."""
    user, pw, h = c.login(), c.pw_plain(), c.host()
    dsn = c.mark("connection_string", "mysql://%s:%s@%s:3306/%s" % (user, pw, h, c.pick(["site", "data", "wp"])))
    svc = c.service().lower()
    tok = c.token()
    if c.fmt == "ini":
        return ["[database]", "dsn = " + dsn, "pool_size = %d" % c.between(2, 10), "",
                "[%s]" % svc, "endpoint = https://api.%s.example.com/v1" % svc, "api_key = " + tok,
                "timeout = %d" % c.between(5, 30)]
    if c.fmt == "conf":
        return ["# %s" % c.tr({"en": "sync job", "lt": "sinchronizavimo užduotis", "ru": "задача синхронизации"}),
                "source " + dsn, "target https://api.%s.example.com/v1" % svc, "token " + tok,
                "interval %dm" % c.pick([5, 10, 15, 30])]
    return ["database:", "  dsn: \"%s\"" % dsn, "  pool_size: %d" % c.between(2, 10),
            "services:", "  %s:" % svc, "    endpoint: https://api.%s.example.com/v1" % svc,
            "    api_key: %s" % tok, "    timeout: %d" % c.between(5, 30)]


def c2_json(c):
    """JSON list of servers with host, user and an 'auth' value."""
    servers = []
    for _ in range(c.between(1, 3)):
        servers.append({"name": c.pick(["nas", "vps", "pi", "backup", "media"]) + str(c.between(1, 9)),
                        "host": c.host() if c.chance(0.6) else c.ip(),
                        "port": fakes.port(c.r),
                        "user": c.login(),
                        "auth": c.pw()})
    data = {"version": c.between(1, 3), "servers": servers}
    return json.dumps(data, ensure_ascii=False, indent=2).split("\n")


def c2_api_list(c):
    """List of invented services and their API tokens, without the words key/secret/password."""
    head = c.tr({"en": "# Integrations", "lt": "# Integracijos", "ru": "# Интеграции"})
    lines = [head, ""]
    for s in c.sample(__import__("lang_data").SERVICE_NAMES, c.between(2, 4)):
        sep = c.pick([": ", " - ", " = ", "\t"])
        lines.append(("- " if c.fmt == "md" else "") + s + sep + c.token())
    return lines


def c2_ssh(c):
    """Shell commands with the secret on the next line or in a client option."""
    t = c.tr({"en": "# connect to the home server", "lt": "# prisijungti prie namų serverio",
              "ru": "# подключение к домашнему серверу"})
    p = fakes.port(c.r)
    lines = [t, "ssh -p %d %s@%s" % (p, c.login(), c.host()), c.pw(), ""]
    lines.append("mysql -h %s -u %s -p%s %s" % (c.ip(), c.login(), c.pw_plain(), c.pick(["shop", "site", "crm"])))
    if c.fmt == "md":
        lines = ["```"] + lines + ["```"]
    return lines


# =============================================================== C3: personal identifiers
def _id_lines(c, birth, female):
    """Language-specific identifier lines (label, value) with marked values."""
    if c.lang == "lt":
        out = [("Asmens kodas", c.mark("personal_code", fakes.lt_personal_code(c.r, birth=birth, female=female)))]
        doc = c.pick(["Paso numeris", "Asmens tapatybės kortelės Nr."])
        out.append((doc, c.mark("id_document", fakes.lt_document_number(c.r))))
        return out
    if c.lang == "ru":
        return [("Паспорт (серия, номер)", c.mark("id_document", fakes.ru_passport(c.r))),
                ("СНИЛС", c.mark("personal_code", fakes.ru_snils(c.r))),
                ("ИНН", c.mark("tax_id", fakes.ru_inn_person(c.r)))]
    return [("National Insurance number", c.mark("personal_code", fakes.uk_nino(c.r))),
            ("Passport number", c.mark("id_document", fakes.passport_number_9(c.r)))]


def _fmt_date(c, d):
    return d.strftime("%d/%m/%Y") if c.lang == "en" else d.strftime("%d.%m.%Y")


def c3_form(c):
    """Filled-in application form with name, birth date, identifiers, address and phone."""
    head = c.tr({"en": "# Application details", "lt": "# Prašymo duomenys", "ru": "# Данные для заявления"})
    lab = c.tr({"en": ("Name", "Date of birth", "Address", "Phone"),
                "lt": ("Vardas, pavardė", "Gimimo data", "Adresas", "Telefonas"),
                "ru": ("ФИО", "Дата рождения", "Адрес", "Телефон")})
    first, last, female = c.person()
    birth = fakes.random_date(c.r, 1960, 2004)
    lines = [head, "", "%s: %s %s" % (lab[0], first, last), "%s: %s" % (lab[1], _fmt_date(c, birth))]
    for k, v in _id_lines(c, birth, female):
        lines.append("%s: %s" % (k, v))
    lines += ["%s: %s" % (lab[2], c.address()), "%s: %s" % (lab[3], c.phone())]
    return lines


def c3_bank(c):
    """Payment details: recipient and IBAN (LT/EN) or account, BIK and INN (RU)."""
    name = c.full_name()
    if c.lang == "ru":
        bik = fakes.ru_bik(c.r)
        acc = c.mark("bank_account", fakes.ru_account(c.r, bik))
        lines = ["# Реквизиты для оплаты аренды", "Получатель: " + name, "Счёт: " + acc, "БИК: " + bik,
                 "ИНН получателя: " + c.mark("tax_id", fakes.ru_inn_person(c.r)),
                 "Назначение: оплата аренды за %s" % c.pick(["январь", "февраль", "март", "апрель"])]
    elif c.lang == "lt":
        first, last, female = c.person()
        lines = ["# Mokėjimo duomenys nuomai", "Gavėjas: %s %s" % (first, last),
                 "IBAN: " + c.mark("iban", fakes.iban(c.r, "LT")),
                 "Paskirtis: nuoma už %s" % c.pick(["sausį", "vasarį", "kovą", "balandį"])]
        if c.chance(0.5):
            code = fakes.lt_personal_code(c.r, female=female)
            lines.insert(3, "Gavėjo asmens kodas: " + c.mark("personal_code", code))
    else:
        lines = ["# Payment details for the rent", "Payee: " + name,
                 "IBAN: " + c.mark("iban", fakes.iban(c.r, "GB")),
                 "Reference: rent %s" % c.pick(["January", "February", "March", "April"])]
    return lines


def c3_card(c):
    """A family member's payment card written down in a note."""
    who = c.tr({"en": ["Mum's card", "my card", "card for online shopping"],
                "lt": ["mamos kortelė", "mano kortelė", "kortelė pirkiniams internete"],
                "ru": ["мамина карта", "моя карта", "карта для покупок в интернете"]})
    valid = c.tr({"en": "valid until", "lt": "galioja iki", "ru": "действует до"})
    lines = [("# " if c.fmt == "md" else "") + c.pick(who),
             c.mark("card_number", fakes.card_number(c.r)),
             "%s %s" % (valid, fakes.card_expiry(c.r)),
             "CVC " + c.mark("card_cvc", fakes.pin(c.r, 3))]
    if c.chance(0.4):
        lines.append(fakes.translit(c.full_name()).upper())
    return lines


def c3_family_csv(c):
    """Family members with birth dates and personal codes."""
    if c.lang == "lt":
        rows = ["vardas,pavardė,gimimo data,asmens kodas"]
        for _ in range(c.between(2, 4)):
            b = fakes.random_date(c.r, 1950, 2015)
            first, last, female = c.person()
            code = c.mark("personal_code", fakes.lt_personal_code(c.r, birth=b, female=female))
            rows.append("%s,%s,%s,%s" % (first, last, b.strftime("%Y-%m-%d"), code))
        return rows
    if c.lang == "ru":
        rows = ["имя,фамилия,дата рождения,СНИЛС"]
        for _ in range(c.between(2, 4)):
            b = fakes.random_date(c.r, 1950, 2015)
            first, last, _ = c.person()
            rows.append("%s,%s,%s,%s" % (first, last, b.strftime("%d.%m.%Y"),
                                         c.mark("personal_code", fakes.ru_snils(c.r))))
        return rows
    rows = ["first name,last name,date of birth,NI number"]
    for _ in range(c.between(2, 4)):
        b = fakes.random_date(c.r, 1950, 2005)
        first, last, _ = c.person()
        rows.append("%s,%s,%s,%s" % (first, last, b.strftime("%d/%m/%Y"),
                                     c.mark("personal_code", fakes.uk_nino(c.r))))
    return rows


def c3_travel(c):
    """Flight booking details with passport number and expiry."""
    t = c.tr({
        "en": ["# Flight booking", "Passenger: {n}", "Nationality: British", "Passport: {doc}",
               "Expires: {exp}", "Flight: {fl}, {d}"],
        "lt": ["# Skrydžio rezervacija", "Keleivis: {n}", "Pilietybė: Lietuvos", "Paso Nr.: {doc}",
               "Galioja iki: {exp}", "Skrydis: {fl}, {d}"],
        "ru": ["# Бронирование перелёта", "Пассажир: {n}", "Гражданство: РФ", "Загранпаспорт: {doc}",
               "Действителен до: {exp}", "Рейс: {fl}, {d}"],
    })
    if c.lang == "ru":
        doc = c.mark("id_document", "%02d %07d" % (c.between(70, 79), c.between(1000000, 9999999)))
    elif c.lang == "lt":
        doc = c.mark("id_document", fakes.lt_document_number(c.r))
    else:
        doc = c.mark("id_document", fakes.passport_number_9(c.r))
    fl = "%s%d" % (c.pick(["XY", "QZ", "ZZ"]), c.between(100, 999))
    return [x.format(n=c.full_name() if "{n}" in x else "", doc=doc, exp=c.date(2027, 2034), fl=fl,
                     d=c.date(2026, 2027)) for x in t]


TEMPLATES = {
    "C1": [("c1_accounts_note", c1_accounts_note, ("txt", "md", "docx")),
           ("c1_wifi", c1_wifi, ("txt", "md")),
           ("c1_csv", c1_csv, ("csv",)),
           ("c1_message", c1_message, ("txt", "docx")),
           ("c1_todo", c1_todo, ("txt", "md"))],
    "C2": [("c2_server_blocks", c2_server_blocks, ("txt", "md")),
           ("c2_env", c2_env, ("env",)),
           ("c2_config", c2_config, ("yaml", "ini", "conf")),
           ("c2_json", c2_json, ("json",)),
           ("c2_api_list", c2_api_list, ("txt", "md", "docx")),
           ("c2_ssh", c2_ssh, ("txt", "md"))],
    "C3": [("c3_form", c3_form, ("txt", "docx")),
           ("c3_bank", c3_bank, ("txt", "md", "docx")),
           ("c3_card", c3_card, ("txt", "md")),
           ("c3_family_csv", c3_family_csv, ("csv",)),
           ("c3_travel", c3_travel, ("txt", "docx", "md"))],
}
