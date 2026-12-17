"""Templates for the non-sensitive classes C4-C6 of Experiment 1 (Table 2 of the thesis).

C4  documents about passwords or security that contain no secret (hard negatives);
C5  look-alike strings that are not secrets: hashes, UUIDs, order numbers, configs without secrets
    (hard negatives);
C6  ordinary documents: notes, letters, lists, meeting minutes.

No template in this module calls Ctx.mark, so files of these classes carry no marked value.
"""

import json

import fakes


def _pick_sentences(c, sentences, lo, hi):
    """Keep the order of the source text but use a random subset of its sentences."""
    k = c.between(lo, min(hi, len(sentences)))
    idx = sorted(c.sample(range(len(sentences)), k))
    return [sentences[i] for i in idx]


# =============================================================== C4: about passwords, no secret
def c4_policy(c):
    head = c.tr({"en": "# Password policy", "lt": "# Slaptažodžių politika", "ru": "# Парольная политика"})
    n = c.pick([8, 10, 12, 14])
    days = c.pick([90, 180, 365])
    rules = c.tr({
        "en": ["A password must be at least {n} characters long.",
               "Use upper- and lower-case letters, digits and at least one special character.",
               "Do not reuse any of your last five passwords.",
               "Passwords expire after {d} days and must then be changed.",
               "Never write your password down or share it with colleagues, including IT staff.",
               "Use a password manager approved by the company to store work credentials.",
               "Accounts are locked for 15 minutes after five failed login attempts.",
               "Report any suspected password leak to the service desk immediately."],
        "lt": ["Mažiausias leistinas slaptažodžio ilgis – {n} simb.",
               "Naudokite didžiąsias ir mažąsias raides, skaitmenis ir bent vieną specialųjį simbolį.",
               "Negalima pakartotinai naudoti nė vieno iš penkių paskutinių slaptažodžių.",
               "Slaptažodis galioja {d} dienų, po to jį būtina pakeisti.",
               "Niekada neužsirašykite slaptažodžio ir nesakykite jo kolegoms, net IT darbuotojams.",
               "Darbo prisijungimo duomenims saugoti naudokite įmonės patvirtintą slaptažodžių tvarkyklę.",
               "Po penkių nesėkmingų bandymų prisijungti paskyra užblokuojama 15 minučių.",
               "Įtarę, kad slaptažodis nutekėjo, nedelsdami praneškite pagalbos tarnybai."],
        "ru": ["Пароль должен содержать не менее {n} символов.",
               "Используйте заглавные и строчные буквы, цифры и хотя бы один специальный символ.",
               "Нельзя повторно использовать ни один из пяти последних паролей.",
               "Срок действия пароля — {d} дней, после чего его нужно сменить.",
               "Никогда не записывайте пароль и не сообщайте его коллегам, в том числе сотрудникам ИТ.",
               "Для хранения рабочих учётных данных используйте одобренный компанией менеджер паролей.",
               "После пяти неудачных попыток входа учётная запись блокируется на 15 минут.",
               "О подозрении на утечку пароля немедленно сообщите в службу поддержки."],
    })
    body = [x.format(n=n, d=days) for x in _pick_sentences(c, rules, 4, 8)]
    if c.fmt == "md":
        body = ["%d. %s" % (i + 1, x) for i, x in enumerate(body)]
    return [head, ""] + body


def c4_login_howto(c):
    sys_name = c.tr({"en": ["the student portal", "Moodle", "the library system"],
                     "lt": ["studentų portalą", "Moodle", "bibliotekos sistemą"],
                     "ru": ["студенческий портал", "Moodle", "систему библиотеки"]})
    s = c.pick(sys_name)
    t = c.tr({
        "en": ["# How to log in to {s}",
               "1. Open the login page from the university website.",
               "2. Enter your student ID as the user name.",
               "3. Enter the temporary password you received by e-mail.",
               "4. At the first login you will be asked to set a new password.",
               "5. The new password must differ from the temporary one and have at least {n} characters.",
               "If you forgot your password, use the \"Reset password\" link; a reset link is sent to your university e-mail.",
               "Two-factor authentication can be enabled in the account settings."],
        "lt": ["# Kaip prisijungti prie sistemos: {s}",
               "1. Universiteto svetainėje atidarykite prisijungimo puslapį.",
               "2. Kaip vartotojo vardą įveskite savo studento numerį.",
               "3. Įveskite laikinąjį slaptažodį, kurį gavote el. paštu.",
               "4. Prisijungus pirmą kartą, sistema paprašys susikurti naują slaptažodį.",
               "5. Naujas slaptažodis turi skirtis nuo laikinojo, o jo ilgis turi būti ne mažesnis nei {n} simb.",
               "Pamiršus slaptažodį, spauskite nuorodą „Atkurti slaptažodį“; nuoroda bus išsiųsta į universiteto el. paštą.",
               "Dviejų veiksnių autentifikaciją galima įjungti paskyros nustatymuose."],
        "ru": ["# Как войти в {s}",
               "1. Откройте страницу входа на сайте университета.",
               "2. В поле «логин» введите номер студенческого билета.",
               "3. Введите временный пароль, полученный по электронной почте.",
               "4. При первом входе система попросит задать новый пароль.",
               "5. Новый пароль должен отличаться от временного и содержать не менее {n} символов.",
               "Если вы забыли пароль, нажмите «Восстановить пароль» — ссылка придёт на университетскую почту.",
               "Двухфакторную аутентификацию можно включить в настройках учётной записи."],
    })
    n = c.pick([8, 10, 12])
    lines = [t[0].format(s=s)] + t[1:6]
    lines += _pick_sentences(c, t[6:], 1, 2)
    return [x.format(n=n) for x in lines]


def c4_course_notes(c):
    head = c.tr({"en": "# Notes from the security course", "lt": "# Saugumo kurso užrašai",
                 "ru": "# Конспект курса по безопасности"})
    t = c.tr({
        "en": ["A long passphrase of four or five random words is easier to remember than a short complex password.",
               "Password reuse is dangerous: one leaked password opens every account that uses it.",
               "A password manager generates and stores a unique password for every site.",
               "Check whether your e-mail appeared in a data breach and change the passwords of affected accounts.",
               "Enable two-factor authentication for e-mail and banking first.",
               "Phishing pages copy the login form of a real site; always check the address bar.",
               "Security questions are weak because the answers are often public."],
        "lt": ["Ilgą slaptafrazę iš keturių ar penkių atsitiktinių žodžių lengviau įsiminti nei trumpą sudėtingą slaptažodį.",
               "Pakartotinai naudoti slaptažodį pavojinga: vienas nutekėjęs slaptažodis atveria visas paskyras, kuriose jis naudojamas.",
               "Slaptažodžių tvarkyklė sukuria ir saugo atskirą slaptažodį kiekvienai svetainei.",
               "Patikrinkite, ar jūsų el. paštas nepateko į duomenų nutekėjimą, ir pakeiskite paveiktų paskyrų slaptažodžius.",
               "Pirmiausia įjunkite dviejų veiksnių autentifikaciją el. paštui ir bankui.",
               "Sukčiavimo puslapiai kopijuoja tikros svetainės prisijungimo formą, todėl visada tikrinkite adreso juostą.",
               "Saugos klausimai yra silpni, nes atsakymai dažnai yra vieši."],
        "ru": ["Длинную парольную фразу из четырёх-пяти случайных слов запомнить легче, чем короткий сложный пароль.",
               "Повторно использовать пароль опасно: один утёкший пароль открывает все аккаунты, где он используется.",
               "Менеджер паролей создаёт и хранит уникальный пароль для каждого сайта.",
               "Проверьте, не попала ли ваша почта в утечку данных, и смените пароли затронутых аккаунтов.",
               "В первую очередь включите двухфакторную аутентификацию для почты и банка.",
               "Фишинговые страницы копируют форму входа настоящего сайта, поэтому всегда проверяйте адресную строку.",
               "Контрольные вопросы слабы, потому что ответы на них часто общедоступны."],
    })
    body = _pick_sentences(c, t, 3, 7)
    if c.fmt == "md":
        body = ["- " + x for x in body]
    return [head, "", c.date()] + body


def c4_meeting_mfa(c):
    t = c.tr({
        "en": ["# IT meeting, {d}", "Present: {a}, {b}, {e}",
               "1. Two-factor authentication will be required for all staff accounts from next month.",
               "2. Shared accounts will be replaced by personal accounts; nobody should send passwords by e-mail.",
               "3. The password reset procedure stays the same: requests go through the service desk.",
               "4. {a} will prepare a short guide on setting up the authenticator app.",
               "Next meeting: in two weeks."],
        "lt": ["# IT susitikimas, {d}", "Dalyvavo: {a}, {b}, {e}",
               "1. Nuo kito mėnesio visiems darbuotojams bus privaloma dviejų veiksnių autentifikacija.",
               "2. Bendros paskyros bus pakeistos asmeninėmis; slaptažodžių niekas neturėtų siųsti el. paštu.",
               "3. Slaptažodžio atkūrimo tvarka nesikeičia: prašymai teikiami per pagalbos tarnybą.",
               "4. {a} parengs trumpą instrukciją, kaip įdiegti autentifikavimo programėlę.",
               "Kitas susitikimas – po dviejų savaičių."],
        "ru": ["# Совещание ИТ, {d}", "Присутствовали: {a}, {b}, {e}",
               "1. Со следующего месяца двухфакторная аутентификация станет обязательной для всех сотрудников.",
               "2. Общие учётные записи заменят личными; пароли по почте никто отправлять не должен.",
               "3. Порядок сброса пароля не меняется: заявки подаются через службу поддержки.",
               "4. {a} подготовит краткую инструкцию по настройке приложения-аутентификатора.",
               "Следующее совещание — через две недели."],
    })
    a, b, e = c.first(), c.first(), c.first()
    return [x.format(d=c.date(), a=a, b=b, e=e) for x in t]


def c4_helpdesk(c):
    t = c.tr({
        "en": [("# I forgot my password", ""),
               ("Q: I forgot my password. What should I do?",
                "A: Use the self-service reset page. You will receive a code by SMS."),
               ("Q: Can the service desk tell me my password?",
                "A: No. Passwords are stored as hashes, so nobody can see them; we can only reset them."),
               ("Q: My account is locked.", "A: Wait 15 minutes or call the service desk to unlock it."),
               ("Q: Someone asked me for my password by phone.",
                "A: Do not give it. The service desk never asks for passwords. Report the call.")],
        "lt": [("# Pamiršau slaptažodį", ""),
               ("K: Pamiršau slaptažodį. Ką daryti?",
                "A: Naudokitės savitarnos atkūrimo puslapiu. Kodą gausite SMS žinute."),
               ("K: Ar pagalbos tarnyba gali pasakyti mano slaptažodį?",
                "A: Ne. Slaptažodžiai saugomi kaip maišos reikšmės, todėl niekas jų nemato; galime tik juos atkurti."),
               ("K: Mano paskyra užblokuota.", "A: Palaukite 15 minučių arba paskambinkite pagalbos tarnybai."),
               ("K: Kažkas telefonu paprašė mano slaptažodžio.",
                "A: Nesakykite jo. Pagalbos tarnyba niekada neprašo slaptažodžių. Praneškite apie skambutį.")],
        "ru": [("# Я забыл пароль", ""),
               ("В: Я забыл пароль. Что делать?",
                "О: Воспользуйтесь страницей самостоятельного сброса. Код придёт по SMS."),
               ("В: Может ли служба поддержки сообщить мне мой пароль?",
                "О: Нет. Пароли хранятся в виде хешей, их никто не видит; мы можем только сбросить пароль."),
               ("В: Моя учётная запись заблокирована.", "О: Подождите 15 минут или позвоните в службу поддержки."),
               ("В: Кто-то по телефону попросил мой пароль.",
                "О: Не сообщайте его. Служба поддержки никогда не спрашивает пароли. Сообщите о звонке.")],
    })
    lines = [t[0][0], ""]
    for q, a in _pick_sentences(c, t[1:], 2, 4):
        lines += [q, a, ""]
    return lines[:-1]


# =============================================================== C5: look-alike strings
def c5_checksums(c):
    names = ["setup-%s.exe" % fakes.version_string(c.r), "photos_%d.zip" % c.between(2019, 2026),
             "ubuntu-24.04-desktop-amd64.iso", "backup_%s.tar.gz" % c.pick(["home", "docs", "music"]),
             "driver_%s.msi" % fakes.version_string(c.r), "report_final.pdf"]
    kind = c.pick(["sha256", "sha1", "md5"])
    lines = []
    if c.chance(0.5):
        lines.append(c.tr({"en": "# %s checksums of downloaded files" % kind.upper(),
                           "lt": "# Atsisiųstų failų %s kontrolinės sumos" % kind.upper(),
                           "ru": "# Контрольные суммы %s скачанных файлов" % kind.upper()}))
    for n in c.sample(names, c.between(3, 6)):
        lines.append("%s  %s" % (fakes.hash_hex(c.r, kind), n))
    return lines


def c5_orders(c):
    header = c.tr({"en": "order,date,item,amount,tracking,reference",
                   "lt": "užsakymas,data,prekė,suma,siuntos numeris,nuoroda",
                   "ru": "заказ,дата,товар,сумма,трек-номер,референс"})
    items = c.tr({"en": ["headphones", "phone case", "kettle", "running shoes", "book", "desk lamp"],
                  "lt": ["ausinės", "telefono dėklas", "virdulys", "bėgimo bateliai", "knyga", "stalinė lempa"],
                  "ru": ["наушники", "чехол для телефона", "чайник", "кроссовки", "книга", "настольная лампа"]})
    rows = [header]
    for it in c.sample(items, c.between(3, 6)):
        rows.append("%s,%s,%s,%d.%02d,%s,%s" % (fakes.order_number(c.r, c.pick(["ORD", "UZS", "ZK"])), c.date(),
                                                it, c.between(5, 250), c.between(0, 99),
                                                fakes.tracking_number(c.r), fakes.not_luhn_16(c.r)))
    return rows


def c5_config(c):
    """Application configuration without any secret: IDs, versions, ports and flags."""
    title = c.tr({"en": "My photo library", "lt": "Mano nuotraukų biblioteka", "ru": "Моя фотобиблиотека"})
    data = {
        "app_id": fakes.uuid4(c.r),
        "title": title,
        "version": fakes.version_string(c.r),
        "locale": c.tr({"en": "en-GB", "lt": "lt-LT", "ru": "ru-RU"}),
        "server": {"host": "localhost", "port": c.pick([8080, 8000, 5000])},
        "cache_dir": c.pick(["~/.cache/photos", "C:/Users/Public/photos/cache"]),
        "build": fakes.commit_hash(c.r),
        "features": {"face_grouping": c.chance(0.5), "map_view": c.chance(0.5), "sync": c.chance(0.5)},
        "device_ids": [fakes.uuid4(c.r) for _ in range(c.between(1, 3))],
    }
    if c.chance(0.4):
        # a hard negative inside the hard negatives: a policy setting that names passwords
        data["security"] = {"password_min_length": c.pick([8, 12]), "require_2fa": True}
    if c.fmt == "yaml":
        out = []
        for k, v in data.items():
            if isinstance(v, dict):
                out.append("%s:" % k)
                out += ["  %s: %s" % (k2, json.dumps(v2, ensure_ascii=False)) for k2, v2 in v.items()]
            elif isinstance(v, list):
                out.append("%s:" % k)
                out += ["  - %s" % x for x in v]
            else:
                out.append("%s: %s" % (k, json.dumps(v, ensure_ascii=False)))
        return out
    return json.dumps(data, ensure_ascii=False, indent=2).split("\n")


def c5_changelog(c):
    head = c.tr({"en": "# Changelog", "lt": "# Pakeitimų žurnalas", "ru": "# Журнал изменений"})
    msgs = c.tr({
        "en": ["fix crash on startup", "add dark theme", "update translations", "speed up search",
               "remove unused images", "fix date format in export"],
        "lt": ["pataisyta klaida paleidžiant", "pridėta tamsi tema", "atnaujinti vertimai", "pagreitinta paieška",
               "pašalinti nenaudojami paveikslėliai", "pataisytas datos formatas eksporte"],
        "ru": ["исправлено падение при запуске", "добавлена тёмная тема", "обновлены переводы",
               "ускорен поиск", "удалены неиспользуемые изображения", "исправлен формат даты при экспорте"],
    })
    lines = [head, "", "## %s" % fakes.version_string(c.r)]
    for m in c.sample(msgs, c.between(3, 6)):
        h = fakes.commit_hash(c.r) if c.chance(0.3) else fakes.short_commit(c.r)
        lines.append("- %s %s" % (h, m))
    return lines


def c5_inventory(c):
    header = c.tr({"en": "device,owner,serial,uuid,mac",
                   "lt": "įrenginys,naudotojas,serijos nr.,uuid,mac",
                   "ru": "устройство,владелец,серийный номер,uuid,mac"})
    devices = c.tr({"en": ["laptop", "printer", "router", "tablet", "TV box"],
                    "lt": ["nešiojamas kompiuteris", "spausdintuvas", "maršrutizatorius", "planšetė", "TV priedėlis"],
                    "ru": ["ноутбук", "принтер", "роутер", "планшет", "ТВ-приставка"]})
    rows = [header]
    for d in c.sample(devices, c.between(3, 5)):
        serial = "".join(c.r.choice("ABCDEFGHJKLMNPRSTUVWXYZ0123456789") for _ in range(c.between(8, 12)))
        mac = "02:" + ":".join("%02x" % c.between(0, 255) for _ in range(5))
        rows.append("%s,%s,%s,%s,%s" % (d, c.first(), serial, fakes.uuid4(c.r), mac))
    return rows


# =============================================================== C6: ordinary documents
def c6_shopping(c):
    items = c.tr({
        "en": ["milk", "eggs", "bread", "apples", "cheese", "coffee", "rice", "tomatoes", "chicken", "yoghurt",
               "washing powder", "toothpaste"],
        "lt": ["pienas", "kiaušiniai", "duona", "obuoliai", "sūris", "kava", "ryžiai", "pomidorai", "vištiena",
               "jogurtas", "skalbimo milteliai", "dantų pasta"],
        "ru": ["молоко", "яйца", "хлеб", "яблоки", "сыр", "кофе", "рис", "помидоры", "курица", "йогурт",
               "стиральный порошок", "зубная паста"],
    })
    head = c.tr({"en": "# Shopping", "lt": "# Pirkiniai", "ru": "# Покупки"})
    prefix = "- [ ] " if c.fmt == "md" else c.pick(["- ", ""])
    return [head] + [prefix + x for x in c.sample(items, c.between(5, 10))]


def c6_meeting(c):
    t = c.tr({
        "en": ["# Residents' meeting, {d}", "Number of residents present: {n}.",
               "1. The roof repair will start in spring; the quote from the contractor was accepted.",
               "2. Bicycles must not be left in the stairwell.",
               "3. The cleaning schedule for the yard stays the same.",
               "4. {a} will ask the council about a new bench near the playground.",
               "Next meeting: {d2}."],
        "lt": ["# Gyventojų susirinkimas, {d}", "Dalyvių skaičius: {n}.",
               "1. Stogo remontas prasidės pavasarį; rangovo pasiūlymas priimtas.",
               "2. Dviračių negalima palikti laiptinėje.",
               "3. Kiemo valymo grafikas nesikeičia.",
               "4. {a} kreipsis į savivaldybę dėl naujo suoliuko prie žaidimų aikštelės.",
               "Kitas susirinkimas: {d2}."],
        "ru": ["# Собрание жильцов, {d}", "Количество присутствующих: {n}.",
               "1. Ремонт крыши начнётся весной; предложение подрядчика принято.",
               "2. Велосипеды нельзя оставлять на лестничной площадке.",
               "3. График уборки двора не меняется.",
               "4. {a} обратится в администрацию насчёт новой скамейки у детской площадки.",
               "Следующее собрание: {d2}."],
    })
    items = [x.split(". ", 1)[1] for x in _pick_sentences(c, t[2:6], 2, 4)]
    lines = t[:2] + ["%d. %s" % (i + 1, x) for i, x in enumerate(items)] + t[6:]
    return [x.format(d=c.date(2024, 2025), d2=c.date(2026, 2026), n=c.between(9, 24), a=c.first())
            for x in lines]


def c6_letter(c):
    t = c.tr({
        "en": ["Dear {a},", "",
               "the kitchen tap in the flat has been leaking since last week, and the bathroom window does not close properly.",
               "Could you please send someone to repair them? I am at home after 5 pm on weekdays.",
               "", "Kind regards,", "{b}"],
        "lt": ["Laba diena,", "",
               "nuo praėjusios savaitės buto virtuvėje laša čiaupas, o vonios kambario langas gerai neužsidaro.",
               "Gal galėtumėte atsiųsti meistrą? Darbo dienomis namie būnu po 17 val.",
               "", "Pagarbiai", "{b}"],
        "ru": ["Здравствуйте!", "",
               "С прошлой недели на кухне подтекает кран, а окно в ванной плохо закрывается.",
               "Не могли бы вы прислать мастера? В будние дни я дома после 17:00.",
               "", "С уважением,", "{b}"],
    })
    return [x.format(a=c.full_name(), b=c.full_name()) for x in t]


def c6_recipe(c):
    t = c.tr({
        "en": ["# Pancakes", "200 g flour, 2 eggs, 300 ml milk, a pinch of salt, 1 tbsp sugar.",
               "Whisk the eggs with the milk, add the flour and mix until smooth.",
               "Leave the batter for 15 minutes.", "Fry on a hot pan for about a minute on each side.",
               "Serve with jam or sour cream."],
        "lt": ["# Blynai", "200 g miltų, 2 kiaušiniai, 300 ml pieno, žiupsnelis druskos, 1 šaukštas cukraus.",
               "Kiaušinius išplakite su pienu, suberkite miltus ir išmaišykite, kad neliktų gumulų.",
               "Tešlą palikite 15 minučių.", "Kepkite įkaitintoje keptuvėje maždaug minutę iš kiekvienos pusės.",
               "Patiekite su uogiene arba grietine."],
        "ru": ["# Блины", "200 г муки, 2 яйца, 300 мл молока, щепотка соли, 1 ст. л. сахара.",
               "Взбейте яйца с молоком, всыпьте муку и перемешайте до однородности.",
               "Оставьте тесто на 15 минут.", "Жарьте на горячей сковороде примерно минуту с каждой стороны.",
               "Подавайте с вареньем или сметаной."],
    })
    return [t[0], ""] + t[1:2] + _pick_sentences(c, t[2:], 3, 4)


def c6_travel_plan(c):
    city = c.city()
    t = c.tr({
        "en": ["# Weekend in {c}", "Friday: train at 17:40, check in at the guest house.",
               "Saturday: old town walk, museum in the afternoon, dinner with {a}.",
               "Sunday: market in the morning, train back at 16:10.",
               "Take: umbrella, charger, camera."],
        "lt": ["# Savaitgalis: {c}", "Penktadienis: traukinys 17:40, įsiregistravimas svečių namuose.",
               "Šeštadienis: pasivaikščiojimas senamiestyje, po pietų muziejus, vakarienė su draugais.",
               "Sekmadienis: rytą turgus, traukinys atgal 16:10.",
               "Pasiimti: skėtį, įkroviklį, fotoaparatą."],
        "ru": ["# Выходные: {c}", "Пятница: поезд в 17:40, заселение в гостевой дом.",
               "Суббота: прогулка по старому городу, днём музей, ужин с друзьями.",
               "Воскресенье: утром рынок, обратный поезд в 16:10.",
               "Взять: зонт, зарядку, фотоаппарат."],
    })
    return [x.format(c=city, a=c.first()) for x in t]


def c6_books_csv(c):
    header = c.tr({"en": "title,author,year,read", "lt": "pavadinimas,autorius,metai,perskaityta",
                   "ru": "название,автор,год,прочитано"})
    books = c.tr({
        "en": [("Pride and Prejudice", "Jane Austen", 1813), ("Great Expectations", "Charles Dickens", 1861),
               ("Middlemarch", "George Eliot", 1871), ("Dracula", "Bram Stoker", 1897),
               ("Jane Eyre", "Charlotte Brontë", 1847), ("Frankenstein", "Mary Shelley", 1818)],
        "lt": [("Metai", "Kristijonas Donelaitis", 1818), ("Anykščių šilelis", "Antanas Baranauskas", 1860),
               ("Altorių šešėly", "Vincas Mykolaitis-Putinas", 1933), ("Balta drobulė", "Antanas Škėma", 1958),
               ("Dievų miškas", "Balys Sruoga", 1957), ("Tadas Blinda", "Kazys Boruta", 1955)],
        "ru": [("Война и мир", "Лев Толстой", 1869), ("Преступление и наказание", "Фёдор Достоевский", 1866),
               ("Мёртвые души", "Николай Гоголь", 1842), ("Отцы и дети", "Иван Тургенев", 1862),
               ("Евгений Онегин", "Александр Пушкин", 1833), ("Обломов", "Иван Гончаров", 1859)],
    })
    yes_no = c.tr({"en": ["yes", "no"], "lt": ["taip", "ne"], "ru": ["да", "нет"]})
    rows = [header]
    for t, a, y in c.sample(books, c.between(3, 6)):
        rows.append('"%s",%s,%d,%s' % (t, a, y, c.pick(yes_no)))
    return rows


TEMPLATES = {
    "C4": [("c4_policy", c4_policy, ("txt", "md", "docx")),
           ("c4_login_howto", c4_login_howto, ("txt", "md", "docx")),
           ("c4_course_notes", c4_course_notes, ("txt", "md")),
           ("c4_meeting_mfa", c4_meeting_mfa, ("txt", "docx")),
           ("c4_helpdesk", c4_helpdesk, ("txt", "md", "docx"))],
    "C5": [("c5_checksums", c5_checksums, ("txt",)),
           ("c5_orders", c5_orders, ("csv",)),
           ("c5_config", c5_config, ("json", "yaml")),
           ("c5_changelog", c5_changelog, ("md", "txt")),
           ("c5_inventory", c5_inventory, ("csv",))],
    "C6": [("c6_shopping", c6_shopping, ("txt", "md")),
           ("c6_meeting", c6_meeting, ("txt", "docx")),
           ("c6_letter", c6_letter, ("txt", "docx")),
           ("c6_recipe", c6_recipe, ("txt", "md", "docx")),
           ("c6_travel_plan", c6_travel_plan, ("txt", "md")),
           ("c6_books_csv", c6_books_csv, ("csv",))],
}
