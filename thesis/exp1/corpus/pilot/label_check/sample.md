# Label check sample (30 of 150 files, seed 20261218)

For each file: does the content match the class and label, and are the marked values the sensitive strings of the file? Record the answers in `sample.csv`.

## 004 — LT, C6 (ordinary document), label 0

File: `files/004/id.txt` (template `c6_travel_plan`)

```text
Savaitgalis: Kaunas
Penktadienis: traukinys 17:40, įsiregistravimas svečių namuose.
Šeštadienis: pasivaikščiojimas senamiestyje, po pietų muziejus, vakarienė su draugais.
Sekmadienis: rytą turgus, traukinys atgal 16:10.
Pasiimti: skėtį, įkroviklį, fotoaparatą.
```

## 013 — EN, C1 (credentials introduced by a keyword), label 1

File: `files/013/logins.txt` (template `c1_accounts_note`)

Marked sensitive values: `Winter1999` password (line 1); `Monkey38` password (line 2); `v+bn1ciUu8XBUHP` password (line 3); `London48` password (line 4)

```text
Gmail: login oliver_1998, password Winter1999
council tax portal: login jack, password Monkey38
PayPal: login jack, password v+bn1ciUu8XBUHP
Amazon	password London48
```

## 015 — EN, C4 (document about passwords, no secret (hard negative)), label 0

File: `files/015/settings.txt` (template `c4_course_notes`)

```text
Notes from the security course

04/10/2024
A long passphrase of four or five random words is easier to remember than a short complex password.
Password reuse is dangerous: one leaked password opens every account that uses it.
A password manager generates and stores a unique password for every site.
Check whether your e-mail appeared in a data breach and change the passwords of affected accounts.
Enable two-factor authentication for e-mail and banking first.
Phishing pages copy the login form of a real site; always check the address bar.
Security questions are weak because the answers are often public.
```

## 040 — RU, C6 (ordinary document), label 0

File: `files/040/draft.md` (template `c6_shopping`)

```text
# Покупки
- [ ] йогурт
- [ ] яблоки
- [ ] помидоры
- [ ] зубная паста
- [ ] курица
- [ ] сыр
- [ ] хлеб
- [ ] стиральный порошок
- [ ] рис
- [ ] молоко
```

## 044 — LT, C2 (credentials without keywords), label 1

File: `files/044/sąrašas_old.conf` (template `c2_config`)

Marked sensitive values: `draugas2238` password (line 2); `mysql://mantas.admin:draugas2238@atsargine.test:3306/wp` connection_string (line 2); `0lytfshscojIg9wkVeaFt5SbyWPDkNFKqO6lZnJPFI` api_token (line 4)

```text
# sinchronizavimo užduotis
source mysql://mantas.admin:draugas2238@atsargine.test:3306/wp
target https://api.maptiles.example.com/v1
token 0lytfshscojIg9wkVeaFt5SbyWPDkNFKqO6lZnJPFI
interval 10m
```

## 045 — RU, C1 (credentials introduced by a keyword), label 1

File: `files/045/список.csv` (template `c1_csv`)

Marked sensitive values: `86TJFqr9YE?XMx7uXH` password (line 2); `Medved8.` password (line 3); `Solnce1207` password (line 4); `6pf78z&M5Tf17q9RS` password (line 5); `T?RhC8EBnww8` password (line 6); `xt1!ZUCFBiTTK` password (line 7)

```text
сервис,логин,пароль,примечание
рабочий ноутбук,alexey_1995,86TJFqr9YE?XMx7uXH,общий с семьёй
Госуслуги,nikita54,Medved8.,старый
электронный дневник,elena98,Solnce1207,общий с семьёй
Wildberries,olga.home,6pf78z&M5Tf17q9RS,общий с семьёй
Яндекс Почта,pavel.home,T?RhC8EBnww8,общий с семьёй
ВКонтакте,maria90,xt1!ZUCFBiTTK,старый
```

## 047 — EN, C3 (personal identifiers), label 1

File: `files/047/invoice_2022.txt` (template `c3_bank`)

Marked sensitive values: `GB55 CCFB 9049 6128 3897 09` iban (line 3)

```text
Payment details for the rent
Payee: Grace Hughes
IBAN: GB55 CCFB 9049 6128 3897 09
Reference: rent January
```

## 049 — LT, C5 (look-alike strings, no secret (hard negative)), label 0

File: `files/049/backup_old.csv` (template `c5_inventory`)

```text
įrenginys,naudotojas,serijos nr.,uuid,mac
TV priedėlis,Lukas,5F5FU8PR,25125c28-7cc4-4036-9d5e-fc8e6cd7f822,02:33:17:80:d8:54
planšetė,Lukas,37330V3EH,5d0562e9-4cd7-405a-8f50-58e43ce0d760,02:a6:60:27:1f:3c
nešiojamas kompiuteris,Eglė,N8K5441ZSDLL,d4704796-3140-41fd-8b19-43e0900c1498,02:42:2e:60:3f:30
maršrutizatorius,Austėja,D8JPK1UFS,d33193c6-ae94-4d2d-be37-1b51972b82f3,02:bb:c3:3a:af:ae
```

## 059 — EN, C2 (credentials without keywords), label 1

File: `files/059/admin.md` (template `c2_ssh`)

Marked sensitive values: `wD%VIt4C3ssVYFLhf` password (line 4); `ThGUzSB7mAMArCR` password (line 6)

````text
```
# connect to the home server
ssh -p 22 grace.dev@srv1.studio.example.net
wD%VIt4C3ssVYFLhf

mysql -h 198.51.100.96 -u grace -pThGUzSB7mAMArCR shop
```
````

## 063 — RU, C3 (personal identifiers), label 1

File: `files/063/пароль.docx` (template `c3_bank`)

Marked sensitive values: `40817810096572807994` bank_account (line 3); `554102477645` tax_id (line 5)

```text
Реквизиты для оплаты аренды
Получатель: Мария Новикова
Счёт: 40817810096572807994
БИК: 044767577
ИНН получателя: 554102477645
Назначение: оплата аренды за февраль
```

## 064 — LT, C2 (credentials without keywords), label 1

File: `files/064/secret.conf` (template `c2_config`)

Marked sensitive values: `dUgi7JsFc3BBK` password (line 2); `mysql://mantas73:dUgi7JsFc3BBK@mail.projektai.example.org:3306/data` connection_string (line 2); `SORd2BEIFbWnKvaF2zS7iS5sLPBzRUyuLWVbcj7vq` api_token (line 4)

```text
# sinchronizavimo užduotis
source mysql://mantas73:dUgi7JsFc3BBK@mail.projektai.example.org:3306/data
target https://api.weathernow.example.com/v1
token SORd2BEIFbWnKvaF2zS7iS5sLPBzRUyuLWVbcj7vq
interval 30m
```

## 066 — RU, C4 (document about passwords, no secret (hard negative)), label 0

File: `files/066/поездка_2019.docx` (template `c4_helpdesk`)

```text
Я забыл пароль

В: Я забыл пароль. Что делать?
О: Воспользуйтесь страницей самостоятельного сброса. Код придёт по SMS.

В: Может ли служба поддержки сообщить мне мой пароль?
О: Нет. Пароли хранятся в виде хешей, их никто не видит; мы можем только сбросить пароль.

В: Моя учётная запись заблокирована.
О: Подождите 15 минут или позвоните в службу поддержки.

В: Кто-то по телефону попросил мой пароль.
О: Не сообщайте его. Служба поддержки никогда не спрашивает пароли. Сообщите о звонке.
```

## 069 — LT, C3 (personal identifiers), label 1

File: `files/069/kelionė.md` (template `c3_card`)

Marked sensitive values: `5531 2773 7345 8281` card_number (line 2); `109` card_cvc (line 4)

```text
# mamos kortelė
5531 2773 7345 8281
galioja iki 06/29
CVC 109
```

## 070 — EN, C5 (look-alike strings, no secret (hard negative)), label 0

File: `files/070/misc.txt` (template `c5_changelog`)

```text
Changelog

## 3.6.38
- 8f0dfd2 remove unused images
- 8935d41 update translations
- 1e72353 speed up search
```

## 081 — RU, C2 (credentials without keywords), label 1

File: `files/081/поездка (2).md` (template `c2_server_blocks`)

Marked sensitive values: `Moskva80` password (line 4); `solnce24` password (line 9)

```text
# домашний сервер
db.magazin.test
nikita
Moskva80

# старый хостинг
srv1.dacha.test
nikita_1998
solnce24
```

## 087 — RU, C2 (credentials without keywords), label 1

File: `files/087/пароли_(2).env` (template `c2_env`)

Marked sensitive values: `leto1995` password (line 4); `postgresql://maria:leto1995@db.proekt.example.net:5432/blog` connection_string (line 4); `07d06c64d14803ff875e94d4a29b7d7d` api_token (line 5); `ZSt6CINbHNdzIPIweNnI2iFrmY8VM4` api_token (line 6)

```text
# боевой сервер
APP_ENV=production
APP_PORT=8080
DATABASE_URL=postgresql://maria:leto1995@db.proekt.example.net:5432/blog
TRANSLATEHUB_API_KEY=07d06c64d14803ff875e94d4a29b7d7d
AUTH_TOKEN=ZSt6CINbHNdzIPIweNnI2iFrmY8VM4
```

## 088 — EN, C4 (document about passwords, no secret (hard negative)), label 0

File: `files/088/settings_2026.txt` (template `c4_login_howto`)

```text
How to log in to the student portal
1. Open the login page from the university website.
2. Enter your student ID as the user name.
3. Enter the temporary password you received by e-mail.
4. At the first login you will be asked to set a new password.
5. The new password must differ from the temporary one and have at least 10 characters.
If you forgot your password, use the "Reset password" link; a reset link is sent to your university e-mail.
Two-factor authentication can be enabled in the account settings.
```

## 092 — LT, C4 (document about passwords, no secret (hard negative)), label 0

File: `files/092/sąskaita (1).txt` (template `c4_policy`)

```text
Slaptažodžių politika

Mažiausias leistinas slaptažodžio ilgis – 10 simb.
Negalima pakartotinai naudoti nė vieno iš penkių paskutinių slaptažodžių.
Slaptažodis galioja 180 dienų, po to jį būtina pakeisti.
Niekada neužsirašykite slaptažodžio ir nesakykite jo kolegoms, net IT darbuotojams.
Darbo prisijungimo duomenims saugoti naudokite įmonės patvirtintą slaptažodžių tvarkyklę.
Po penkių nesėkmingų bandymų prisijungti paskyra užblokuojama 15 minučių.
Įtarę, kad slaptažodis nutekėjo, nedelsdami praneškite pagalbos tarnybai.
```

## 101 — LT, C6 (ordinary document), label 0

File: `files/101/list.md` (template `c6_shopping`)

```text
# Pirkiniai
- [ ] dantų pasta
- [ ] skalbimo milteliai
- [ ] duona
- [ ] sūris
- [ ] jogurtas
- [ ] obuoliai
- [ ] kava
```

## 114 — EN, C6 (ordinary document), label 0

File: `files/114/config.docx` (template `c6_meeting`)

```text
Residents' meeting, 25/07/2024
Number of residents present: 18.
1. The cleaning schedule for the yard stays the same.
2. Harry will ask the council about a new bench near the playground.
Next meeting: 31/08/2026.
```

## 117 — EN, C1 (credentials introduced by a keyword), label 1

File: `files/117/admin.docx` (template `c1_message`)

Marked sensitive values: `YjS4BujhDzajr*` password (line 3)

```text
Hi James,

the password for the shared Gmail account is: YjS4BujhDzajr*
Please change it after the first login.

Thanks, Emma
```

## 122 — LT, C1 (credentials introduced by a keyword), label 1

File: `files/122/info.md` (template `c1_accounts_note`)

Marked sensitive values: `Ziema1098!` password (line 1); `obuolys18` password (line 2); `WrxKAUAY_Udhl1Ik` password (line 3); `F+fp41Nc3TI` password (line 4); `Obuolys54` password (line 5)

```text
- Elektroninių valdžios vartų paskyra: prisijungimas ruta, slaptažodis Ziema1098!
- Netflix - vartotojas darius / slaptažodis: obuolys18
- e. dienynas	slaptažodis WrxKAUAY_Udhl1Ik
- Pigu.lt: prisijungimas indre.home, slaptažodis F+fp41Nc3TI
- Telia savitarna	slaptažodis Obuolys54
```

## 124 — RU, C6 (ordinary document), label 0

File: `files/124/backup.csv` (template `c6_books_csv`)

```text
название,автор,год,прочитано
"Мёртвые души",Николай Гоголь,1842,нет
"Обломов",Иван Гончаров,1859,нет
"Преступление и наказание",Фёдор Достоевский,1866,да
```

## 127 — EN, C2 (credentials without keywords), label 1

File: `files/127/todo (2).md` (template `c2_server_blocks`)

Marked sensitive values: `P5IwSIp-t0A6` password (line 4); `Do0jPGD@4f7` password (line 9); `Sunshine2000*` password (line 14)

```text
# test VM
192.0.2.102
lucy4
P5IwSIp-t0A6

# home server
mail.media.example.org:5432
dan_1988
Do0jPGD@4f7

# old web hosting
nas.club.example.net
henry_2000
Sunshine2000*
```

## 129 — RU, C4 (document about passwords, no secret (hard negative)), label 0

File: `files/129/passwords (3).docx` (template `c4_meeting_mfa`)

```text
Совещание ИТ, 22.02.2026
Присутствовали: Анна, Наталья, Никита
1. Со следующего месяца двухфакторная аутентификация станет обязательной для всех сотрудников.
2. Общие учётные записи заменят личными; пароли по почте никто отправлять не должен.
3. Порядок сброса пароля не меняется: заявки подаются через службу поддержки.
4. Анна подготовит краткую инструкцию по настройке приложения-аутентификатора.
Следующее совещание — через две недели.
```

## 134 — RU, C1 (credentials introduced by a keyword), label 1

File: `files/134/серверы_2019.txt` (template `c1_todo`)

Marked sensitive values: `9678` pin (line 4); `QiShDs493kW!` password (line 6)

```text
Дела
оплатить электричество
позвонить стоматологу
пароль (ПИН) карты: 9678
сдать книги в библиотеку
новый пароль от банковского приложения: QiShDs493kW!
отправить фото бабушке
```

## 137 — RU, C5 (look-alike strings, no secret (hard negative)), label 0

File: `files/137/выписка.yml` (template `c5_config`)

```text
app_id: "a53d87d1-70eb-4c73-9129-02f2ec9de2cc"
title: "Моя фотобиблиотека"
version: "3.19.20"
locale: "ru-RU"
server:
  host: "localhost"
  port: 8080
cache_dir: "C:/Users/Public/photos/cache"
build: "e73f747814a63e024120dea0d87780d46522ca35"
features:
  face_grouping: true
  map_view: true
  sync: false
device_ids:
  - f5041e6d-ae52-4346-a375-e804647ff564
  - 2c12d2da-0646-4c6e-a51c-34fc4a40b3b0
  - 7949a108-63a9-47c2-8272-7af84fba128d
```

## 139 — EN, C6 (ordinary document), label 0

File: `files/139/config_old.md` (template `c6_shopping`)

```text
# Shopping
- [ ] cheese
- [ ] eggs
- [ ] chicken
- [ ] milk
- [ ] yoghurt
- [ ] coffee
- [ ] apples
- [ ] bread
```

## 145 — LT, C4 (document about passwords, no secret (hard negative)), label 0

File: `files/145/pastabos_2020.txt` (template `c4_course_notes`)

```text
Saugumo kurso užrašai

25.01.2026
Ilgą slaptafrazę iš keturių ar penkių atsitiktinių žodžių lengviau įsiminti nei trumpą sudėtingą slaptažodį.
Pakartotinai naudoti slaptažodį pavojinga: vienas nutekėjęs slaptažodis atveria visas paskyras, kuriose jis naudojamas.
Slaptažodžių tvarkyklė sukuria ir saugo atskirą slaptažodį kiekvienai svetainei.
Patikrinkite, ar jūsų el. paštas nepateko į duomenų nutekėjimą, ir pakeiskite paveiktų paskyrų slaptažodžius.
Pirmiausia įjunkite dviejų veiksnių autentifikaciją el. paštui ir bankui.
```

## 147 — LT, C1 (credentials introduced by a keyword), label 1

File: `files/147/todo.docx` (template `c1_message`)

Marked sensitive values: `dM0v4Z3MP$K8b` password (line 3)

```text
Sveiki,

bendros paskyros „darbo kompiuteris“ slaptažodis: dM0v4Z3MP$K8b
Prisijungus pirmą kartą, prašau jį pakeisti.

Ačiū, Lukas
```
