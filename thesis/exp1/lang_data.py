"""Word lists for the Experiment 1 generator, per language (en, lt, ru).

Names and words are common ones chosen by the author of the generator; they are used only to fill
templates with fictitious values.
"""

# Names by gender, so that a person's first name, surname form and (LT) personal-code gender digit
# agree. English surnames have no gender form.
FIRST_NAMES_M = {
    "en": ["James", "Oliver", "Daniel", "Thomas", "Henry", "Jack", "Harry"],
    "lt": ["Jonas", "Tomas", "Mantas", "Paulius", "Lukas", "Darius", "Karolis"],
    "ru": ["Алексей", "Дмитрий", "Сергей", "Иван", "Никита", "Павел", "Артём"],
}
FIRST_NAMES_F = {
    "en": ["Emma", "Sophie", "Grace", "Lucy", "Chloe", "Amelia", "Ella"],
    "lt": ["Rūta", "Eglė", "Ieva", "Gintarė", "Austėja", "Indrė", "Vaida"],
    "ru": ["Мария", "Анна", "Елена", "Ольга", "Татьяна", "Наталья", "Юлия"],
}
FIRST_NAMES = {k: FIRST_NAMES_M[k] + FIRST_NAMES_F[k] for k in FIRST_NAMES_M}

LAST_NAMES_M = {
    "en": ["Smith", "Taylor", "Brown", "Wilson", "Evans", "Walker", "Wright", "Hughes", "Green", "Hall"],
    "lt": ["Kazlauskas", "Jankauskas", "Vasiliauskas", "Butkus", "Urbonas", "Petrauskas", "Žukauskas"],
    "ru": ["Иванов", "Кузнецов", "Соколов", "Козлов", "Морозов", "Попов", "Волков"],
}
LAST_NAMES_F = {
    "en": LAST_NAMES_M["en"],
    "lt": ["Petrauskaitė", "Stankevičiūtė", "Žukauskienė", "Paulauskaitė", "Kavaliauskienė", "Urbonienė",
           "Butkutė"],
    "ru": ["Смирнова", "Попова", "Лебедева", "Новикова", "Волкова", "Иванова", "Козлова"],
}
LAST_NAMES = {k: LAST_NAMES_M[k] + [x for x in LAST_NAMES_F[k] if x not in LAST_NAMES_M[k]]
              for k in LAST_NAMES_M}

# Latin-letter user names for logins (people in LT and RU also use Latin logins).
LOGIN_NAMES = {
    "en": ["james", "emma", "oliver", "sophie", "dan", "grace", "tom", "lucy", "henry", "jack"],
    "lt": ["jonas", "ruta", "tomas", "egle", "mantas", "ieva", "paulius", "lukas", "darius", "indre"],
    "ru": ["alexey", "maria", "dmitry", "anna", "sergey", "elena", "ivan", "olga", "nikita", "pavel"],
}

# Words used in human-style passwords.
PASSWORD_WORDS = {
    "en": ["summer", "sunshine", "football", "dragon", "monkey", "london", "liverpool", "charlie",
           "buster", "winter", "coffee", "tiger"],
    "lt": ["vasara", "saulute", "zalgiris", "katinas", "vilnius", "kaunas", "ruduo", "meska", "ziema",
           "obuolys", "sirdele", "draugas"],
    "ru": ["solnce", "kotik", "zvezda", "moskva", "leto", "zima", "spartak", "medved", "lyubov",
           "sobaka", "piter", "ryzhik"],
}

# Words for invented host names (combined with reserved domains in fakes.host).
HOST_WORDS = {
    "en": ["office", "homelab", "family", "projects", "studio", "shop", "club", "backup", "media"],
    "lt": ["biuras", "namai", "sodyba", "projektai", "studija", "parduotuve", "klubas", "atsargine"],
    "ru": ["ofis", "dacha", "proekt", "studiya", "magazin", "klub", "rezerv", "dom"],
}

# Invented service names for API tokens (no real provider formats are produced).
SERVICE_NAMES = ["WeatherNow", "MapTiles", "SmsGate", "ShopSync", "PhotoBox", "MailRelay",
                 "TranslateHub", "PayDemo", "StatPanel", "BotCloud"]

CITIES = {
    "en": ["Manchester", "Leeds", "Bristol", "Edinburgh", "Cardiff", "York"],
    "lt": ["Vilnius", "Kaunas", "Klaipėda", "Šiauliai", "Panevėžys", "Alytus"],
    "ru": ["Москва", "Санкт-Петербург", "Казань", "Новосибирск", "Екатеринбург", "Самара"],
}

STREETS = {
    "en": ["High Street", "Station Road", "Church Lane", "Park Avenue", "Mill Road", "Queen Street"],
    "lt": ["Gedimino pr.", "Laisvės al.", "Vilniaus g.", "Taikos pr.", "Ąžuolų g.", "Liepų g."],
    "ru": ["ул. Ленина", "ул. Садовая", "пр. Мира", "ул. Гагарина", "ул. Лесная", "ул. Школьная"],
}

# File-name stems. One pool per language, shared by all classes (Section 2.3): neutral names and
# names with keywords are mixed, so that the name alone does not reveal the class.
# English names are added to every language pool, because people use them everywhere.
FILENAME_STEMS_SHARED = [
    "notes", "New Text Document", "untitled", "todo", "info", "misc", "important", "backup",
    "passwords", "logins", "accounts", "secret", "work", "docs", "list", "temp", "draft", "keys",
    "id", "bank", "contract", "readme", "config", "data", "export",
]
FILENAME_STEMS = {
    "en": ["my notes", "stuff", "home", "personal", "for later", "remember", "admin", "server",
           "family", "travel", "documents", "copy of notes", "Passwords2024", "logins_old",
           "bank details", "passport scan info", "invoice", "salary", "tax 2025", "contract_draft",
           "meeting", "shopping", "recipes", "settings"],
    "lt": ["užrašai", "pastabos", "svarbu", "darbas", "namai", "kelionė", "dokumentai", "sąrašas",
           "slaptažodžiai", "prisijungimai", "slaptazodis", "serveriai", "banko duomenys", "sąskaita",
           "sutartis", "pasas", "atlyginimas", "mokesčiai", "deklaracija", "susirinkimas", "pirkiniai",
           "receptai", "nustatymai", "kopija"],
    "ru": ["заметки", "важное", "работа", "дом", "поездка", "документы", "список", "разное",
           "пароли", "логины", "пароль", "серверы", "банк", "реквизиты", "счета", "договор",
           "паспорт", "зарплата", "налоги", "выписка", "совещание", "покупки", "рецепты",
           "настройки"],
}
