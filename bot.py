#!/usr/bin/env python3
"""
PLC Quiz Bot - Foydalanuvchi uchun 30 ta tasodifiy savol
"""

import logging, random, os
from dotenv import load_dotenv
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    ContextTypes, ConversationHandler
)

load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")

# --- LOGGING ---
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# === SAVOLLAR MA'LUMOTLAR BAZASI ===
QUESTIONS_DATA = [
    {
        "question": "Boshqaruv tizimi tushunchasiga berilgan eng to'g'ri ta'rif qaysi?",
        "correct": "Inson ishtirokisiz texnik qurilmalar hamkorligida jarayonni boshqaradigan tizim",
        "wrong": ["Insonning doimiy nazorati ostida ishlaydigan barcha mexanik uskunalar majmuasi", "Sanoat korxonalarida mahsulot ishlab chiqarish uchun ishlatiladigan barcha stanoklar", "Elektr energiyasini tejash maqsadida o'rnatiladigan maxsus elektron qurilmalar to'plami"]
    },
    {
        "question": "Analog signallar raqamli signallardan qanday asosiy xususiyati bilan ajralib turadi?",
        "correct": "Signal qiymatlari ma'lum bir interval oralig'ida uzluksiz ravishda o'zgarib boradi",
        "wrong": ["Signal mantiqiy nol va bir holatlaridan iborat bo'lib hisoblanadi", "Ma'lumotlar raqamli kodlar ko'rinishida tarmoq orqali uzatiladi va qabul qilinadi", "Tizimda ishlatiladigan signallar tashqi shovqinlarga nisbatan mutlaqo barqaror bo'ladi"]
    },
    {
        "question": "PLC kirish modullari (input modules) qanday qurilmalardan signal qabul qiladi?",
        "correct": "Tugmalar, datchiklar va kalitlar kabi turli turdagi signal beruvchi manbalardan",
        "wrong": ["Elektr motorlari, klapanlar va signal lampalari kabi ijro etuvchi qurilmalardan", "Tizimni quvvat bilan ta'minlovchi transformatorlar va akkumulyatorlar kabi manbalardan", "Markaziy kompyuter va operator panellari kabi yuqori darajali texnikalardan"]
    },
    {
        "question": "PLC chiqish modullari (output modules) qaysi qurilmalarga buyruq yuboradi?",
        "correct": "Aktuatorlar, motorlar, relelar va turli xil mantiqiy ijro etuvchi mexanizmlarga",
        "wrong": ["Harorat datchiklari, bosim o'lchagichlar va turli xil sath o'lchov datchiklariga", "Markaziy protsessor va xotira bloklari kabi ichki boshqaruvchi elektron qismlarga", "Tizimni dasturlash uchun foydalaniladigan noutbuklar va shaxsiy kompyuter qurilmalariga"]
    },
    {
        "question": "PLCda 'RAM' xotirasi qanday maqsadda ishlatiladi?",
        "correct": "Dastur bajarilishi davomida vaqtinchalik ma'lumotlarni saqlash va tezkor almashish uchun",
        "wrong": ["Elektr ta'minoti uzilganda barcha dasturiy kodlarni doimiy ravishda saqlab qolish", "Ishlab chiqaruvchi tomonidan yozilgan tizim parametrlarini o'zgartirmasdan uzoq muddat saqlash", "Tashqi qurilmalardan keladigan barcha analog signallarni kuchaytirish va filtrlash vazifasini bajaradi"]
    },
    {
        "question": "'Ladder Diagram' (LD) dasturlash tilining asosiy elementi nima?",
        "correct": "Kontaktlar va g'altaklar yordamida tuzilgan mantiqiy zanjirlar hamda elektr sxemalar",
        "wrong": ["Matn ko'rinishidagi murakkab matematik formulalar va turli xil mantiqiy algoritmik operatorlar", "Turli xil geometrik shakllar va ularni bog'lovchi murakkab chiziqlar hamda bloklar", "Ovozli buyruqlar va vizual tasvirlar yordamida boshqariladigan dasturiy muhandislik interfeysi"]
    },
    {
        "question": "PLC tarkibidagi 'Communication Processor' (CP) modulining vazifasi nimadan iborat?",
        "correct": "Tarmoq orqali boshqa PLC yoki kompyuterlar bilan ma'lumot almashishni ta'minlaydi",
        "wrong": ["Barcha kiruvchi signallarni kuchaytiradi va ularni analog ko'rinishdan raqamliga o'tkazadi", "Tizimdagi barcha elektr motorlarini bevosita boshqaradi va ularning quvvatini nazorat qiladi", "Tizimni dasturlash va sozlash uchun ishlatiladigan muhandislik porti hisoblanadi"]
    },
    {
        "question": "'Galvanic isolation' (galvanik ajratish) nima uchun kerak?",
        "correct": "Kontrollerni tashqi yuqori kuchlanishli shovqinlardan va shikastlanishlardan himoya qilish maqsadida ishlatiladi",
        "wrong": ["Ma'lumotlarni tarmoq orqali uzatish tezligini oshirish va xatoliklarni kamaytirish uchun xizmat qiladi", "Analog signallarni raqamli ko'rinishga o'tkazish jarayonini tezlashtirish uchun mo'ljallangan texnik yechim", "Tizimdagi barcha datchiklarning sezgirlik darajasini oshirish va ularni o'zaro moslashtirish vazifasini bajaradi"]
    },
    {
        "question": "PLCda 'Interlock' (blokirovka) tushunchasining ma'nosi nima?",
        "correct": "Bir vaqtning o'zida bir-biriga zid bo'lgan ikki jarayonning bajarilishini texnik jihatdan taqiqlash",
        "wrong": ["Barcha datchiklardan keladigan signallarni bitta umumiy registrga birlashtirish va ularni qayta ishlash jarayoni", "Dastur kodini begonalar tomonidan o'qilishini oldini olish uchun o'rnatiladigan maxsus xavfsizlik paroli tizimi hisoblanadi", "Tizimni masofadan turib boshqarish imkoniyatini beruvchi maxsus aloqa protokoli va uning texnik xususiyatlari"]
    },
    {
        "question": "TIA Portalda 'Hardware Configuration' bosqichida nima qilinadi?",
        "correct": "Loyiha uchun kerakli PLC modellari, I/O modullar va tarmoq interfeyslari tanlanadi hamda joylashtiriladi",
        "wrong": ["Mantiqiy dastur kodlari yoziladi va ulardagi barcha matematik xatoliklar avtomatik tarzda tekshirib chiqiladi", "Operator paneli uchun vizual tasvirlar va boshqaruv tugmalari chiziladi hamda ularning manzillari kiritiladi", "PLC tarkibidagi markaziy protsessorning ichki mikrosxemalari va detallari dasturiy usulda qayta ta'mirlanadi"]
    },
    {
        "question": "'Latch' (o'z-o'zini ushlab qolish) sxemasi LD tilida qanday vazifani bajaradi?",
        "correct": "Tugma qo'yib yuborilgandan keyin ham chiqish signalini faol holatda (yoqilgan) saqlab turish vazifasini bajaradi",
        "wrong": ["Tizimga bitta mantiqiy signal kirishiga ruxsat beradi va qolgan barcha signallarni bloklaydi", "Datchiklardan keladigan shovqinlarni filtrlaydi va signalni mantiqiy 'nol' holatiga o'tkazib berishga xizmat qiladi", "Favqulodda holatlarda barcha qurilmalarni o'chirish uchun ishlatiladigan maxsus xavfsizlik zanjiri va uning bloklari"]
    },
    {
        "question": "Mantiqiy 'NOT' (inkor) amali signalga qanday ta'sir ko'rsatadi?",
        "correct": "Signal holatini teskarisiga o'zgartiradi: nolni bir qiladi, birni esa nol holatiga o'tkazib beradi",
        "wrong": ["Signalni har doim mantiqiy 'nol' holatida saqlaydi va hech qanday o'zgarishga yo'l qo'ymaydi", "Signal kuchlanishini ikki baravarga oshiradi va uni analog ko'rinishdan raqamli ko'rinishga o'tkazib beradi", "Ikkita kirish signali bir xil bo'lganda natijani mantiqiy 'bir' holatiga o'tkazish vazifasini bajaradi"]
    },
    {
        "question": "PLCda 'Flag' (bayroqcha) yoki 'Internal Relay' (ichki rele) nima?",
        "correct": "PLC xotirasidagi oraliq natijalarni saqlash uchun ishlatiladigan mantiqiy bitlar va ularning manzillari",
        "wrong": ["Tizimda nosozlik yuz berganda yonadigan maxsus qizil rangli tashqi indikator lampochka va uning bloki", "Datchiklardan keladigan analog signallarni saqlash uchun mo'ljallangan katta hajmli xotira registrlari majmuasi", "Dastur kodini tarmoq orqali uzatishda ishlatiladigan maxsus xavfsizlik kodi va uning raqamli ko'rinishdagi ifodasi"]
    },
    {
        "question": "TIA Portalda 'Watch Table' (kuzatish jadvali) nima uchun kerak?",
        "correct": "Dastur ishlashi davomida o'zgaruvchilar qiymatini real vaqt rejimida kuzatish va boshqarish uchun ishlatiladi",
        "wrong": ["Loyiha uchun kerakli bo'lgan barcha apparat vositalarining ro'yxatini va ularning narxini hisoblash maqsadida tuziladi", "Datchiklarning ishlash muddatini va ularning texnik holatini monitoring qilish uchun mo'ljallangan maxsus jadval", "Tizimdagi barcha elektr motorlarining quvvat sarfini hisoblaydigan va bu haqda hisobot beradigan dasturiy vosita"]
    },
    {
        "question": "'Step 7' dasturiy ta'minoti Siemens kontrollerlarida nima uchun ishlatiladi?",
        "correct": "S7 seriyasidagi kontrollerlarni konfiguratsiya qilish, dasturlash va ularni diagnostika qilish uchun ishlatiladi",
        "wrong": ["Korxona xodimlarining oylik ish haqini hisoblash va buxgalteriya hisobotlarini yuritish tizimi hisoblanadi", "Internet tarmog'idan ma'lumotlarni qidirish va ularni PLC xotirasiga avtomatik tarzda yuklab olish dasturi", "Elektr motorlarining aylanish tezligini grafik ko'rinishda tasvirlash va ularni analog usulda boshqarish vositasi"]
    },
    {
        "question": "'Emergency Stop' (avariya to'xtatish) tugmasi qanday kontakt turiga ega bo'lishi shart?",
        "correct": "Xavfsizlik nuqtai nazaridan odatda yopiq (NC - Normally Closed) kontakt turiga ega bo'lishi talab etiladi",
        "wrong": ["Odatda ochiq (NO - Normally Open) kontaktga ega bo'lishi va bosilganda zanjirni ulashi maqsadga muvofiq", "Analog signal beradigan va tizimni sekin-asta to'xtatadigan maxsus rezistiv kontaktga ega bo'lishi lozim", "Har qanday turdagi kontaktga ega bo'lishi mumkin va bu tizimning xavfsizlik darajasiga mutlaqo ta'sir qilmaydi"]
    },
    {
        "question": "'Diagnostic Buffer' (diagnostika jurnali) PLCda nima uchun ishlatiladi?",
        "correct": "Tizimda yuz bergan barcha xatoliklar va hodisalar tarixini vaqt bo'yicha ketma-ketlikda saqlash uchun",
        "wrong": ["Datchiklarning ish unumdorligini hisoblash va bu haqda operatorga grafikli hisobot berish maqsadida tuziladi", "Dastur kodini tarmoq orqali uzatish tezligini oshirish va xatolarni kamaytirish uchun mo'ljallangan dasturiy vosita", "Elektr motorlarining quvvat sarfini nazorat qilish va ularni xavfli yuklanishlardan himoya qilish vazifasini bajaradi"]
    },
    {
        "question": "'Analog-to-Digital Converter' (ADC) qurilmasining vazifasi nima?",
        "correct": "Datchikdan kelgan uzluksiz analog signalni kontroller tushunadigan raqamli kodga aylantirib berish",
        "wrong": ["Raqamli kodni qaytadan analog signallarga (masalan kuchlanishga) aylantirish va ijro mexanizmlariga yuborish tizimi", "Mantiqiy 'nol' va 'bir' signallarini kuchaytirish va ularni shovqinlardan tozalash vazifasini bajaradi", "Elektr tarmog'idagi chastotani o'zgartirish orqali motorlar aylanish tezligini tartibga solish uchun xizmat qiladi"]
    },
    {
        "question": "'Digital-to-Analog Converter' (DAC) qurilmasi qanday ishlaydi?",
        "correct": "Kontroller bergan raqamli kodni analog elektr signaliga (tok yoki kuchlanish) aylantirib beradi",
        "wrong": ["Tashqaridan keladigan analog signallarni raqamli ko'rinishga o'tkazadi va protsessorga qayta ishlash uchun uzatadi", "Diskret datchiklardan keladigan signallarni saqlash va ularni mantiqiy tahlil qilish jarayonini bajaradi", "Tizimni zarur bo'lgan quvvat bilan ta'minlash va barcha elektron komponentlarni himoya qilish vazifasini bajaradi"]
    },
    {
        "question": "'PID Controller' (PID rostlagich) sanoatda qanday vazifani bajaradi?",
        "correct": "Texnologik parametrlarni (harorat, bosim) berilgan qiymatda aniq va barqaror saqlash uchun ishlatiladi",
        "wrong": ["Datchiklardan keladigan diskret signallarni sanash va ularni mantiqiy bloklarda qayta ishlash tizimi", "Elektr tarmog'idagi kuchlanish tushishini oldini olish va barcha qurilmalarni avtomatik tarzda o'chirish bloki", "Ma'lumotlarni tarmoq orqali shifrlangan holda uzatish va xavfsizlik darajasini oshirish maqsadida qo'llaniladi"]
    },
    {
        "question": "'Normally Open' (NO) datchik ob'ektni aniqlaganda nima sodir bo'ladi?",
        "correct": "Kontakt holati o'zgaradi, zanjir ulanadi va kontrollerga mantiqiy 'bir' signali uzatiladi",
        "wrong": ["Kontakt ochiqligicha qoladi va elektr zanjiri orqali oqim o'tishiga mutlaqo ruxsat bermaydi", "Tizimda darhol qisqa tutashuv sodir bo'ladi va barcha chiqish modullari avtomatik tarzda o'chirib qo'yiladi", "Datchik ichidagi qarshilik darajasi keskin ko'tarilib ketadi va signal analog ko'rinishga o'tib qoladi"]
    },
    {
        "question": "'Normally Closed' (NC) datchik ob'ektni aniqlaganda qanday signal beradi?",
        "correct": "Oldindan ulanib turgan kontakt uziladi va kontrollerga mantiqiy 'nol' signali borishi ta'minlanadi",
        "wrong": ["Kontakt yanada qattiqroq ulanadi va elektr zanjiri orqali o'tayotgan oqim kuchi keskin ortishi kuzatiladi", "Datchik signal bermaydi va o'zining avvalgi holatini mutlaqo o'zgartirmasdan saqlab qolish xususiyatiga ega", "Yuqori chastotali impulslar yuboradi va tizimni xavfli holat haqida vizual tarzda ogohlantirib boradi"]
    },
    {
        "question": "'Input Image Table' (kirish signallari jadvali) PLCda nimani anglatadi?",
        "correct": "Skanlash sikli boshida barcha kirish modullaridan olingan signallar holati saqlanadigan xotira sohasi",
        "wrong": ["Operator tomonidan qo'lda kiritiladigan barcha o'zgaruvchilar va ularning tavsiflari yozilgan maxsus jadval", "Loyiha uchun kerakli bo'lgan datchiklar ro'yxati va ularning o'rnatilish joylari ko'rsatilgan texnik chizma", "Datchiklardan keladigan analog signallarning grafik ko'rinishidagi tasviri va ularning vaqt bo'yicha o'zgarishi"]
    },
    {
        "question": "'Output Image Table' (chiqish signallari jadvali) PLCda qanday ishlaydi?",
        "correct": "Dastur bajarilishi natijasida hosil bo'lgan va chiqishlarga uzatilishi kerak bo'lgan signallar saqlanadigan soha",
        "wrong": ["Ishlab chiqarilgan mahsulotlar soni va ularning sifat ko'rsatkichlari qayd etiladigan raqamli jurnal", "Tizimdagi barcha elektr motorlarining ishlash vaqti va ularning quvvat sarfi yozilgan maxsus hisobot jadvali", "Dastur kodini tarmoq orqali boshqa kontrollerrlarga uzatishda ishlatiladigan maxsus xizmat ko'rsatuvchi blok"]
    },
    {
        "question": "PLCni dasturlashda 'Symbolic Addressing' (belgili manzillash) afzalligi nimada?",
        "correct": "Manzillar o'rniga tushunarli nomlardan (masalan 'motor_start') foydalanish dasturni o'qishni osonlashtiradi",
        "wrong": ["Dastur kodining hajmini sezilarli darajada kamaytiradi va protsessorning ish tezligini oshirishga xizmat qiladi", "Mantiqiy 'nol' va 'bir' holatlarini ifodalashda ishlatiladi hamda tizim xavfsizligini mutlaqo ta'minlaydi", "Datchiklardan keladigan analog signallarni raqamli ko'rinishga o'tkazish jarayonini bir necha baravarga tezlashtiradi"]
    },
    {
        "question": "PLCda 'Firmware' (ichki dasturiy ta'minot) nima?",
        "correct": "Ishlab chiqaruvchi tomonidan kontroller apparat qismini boshqarish uchun o'rnatilgan asosiy dastur tizimi",
        "wrong": ["Foydalanuvchi tomonidan yozilgan texnologik jarayonni boshqarishga mo'ljallangan mantiqiy algoritmlar to'plami", "Internet tarmog'idan ma'lumotlarni qidirish va ularni PLC xotirasiga yuklash uchun mo'ljallangan brauzer dasturi", "Datchiklardan keladigan analog signallarni grafik ko'rinishda tasvirlash uchun ishlatiladigan vizual vosita"]
    },
    {
        "question": "'Master Reset' (asosiy qayta yuklash) funksiyasi bajarilganda nima sodir bo'ladi?",
        "correct": "Tizim barcha o'zgaruvchilarni dastlabki holatga qaytaradi va barcha chiqish signallarini darhol o'chiradi",
        "wrong": ["Xato yozilgan dasturiy kodlarni o'chirib tashlaydi va to'g'ri kodlarni xotirada saqlab qoladi", "Elektr motorlarining quvvatini maksimal darajaga ko'taradi va ishlab chiqarish jarayonini tezlashtirishni ta'minlaydi", "Tizimdagi barcha datchiklarning sezgirlik darajasini avtomatik tarzda sozlaydi va ularni o'zaro muvofiqlashtiradi"]
    },
    {
        "question": "'OR' (yoki) mantiqiy elementi qachon mantiqiy 'nol' natijasini beradi?",
        "correct": "Barcha kirish signallari bir vaqtning o'zida mantiqiy 'nol' holatida bo'lganda mantiqiy nol natija beradi",
        "wrong": ["Kirish signallaridan kamida bittasi mantiqiy 'bir' holatiga o'tgan vaqtda natijani nolga aylantirib beradi", "Barcha kirish signallari mantiqiy 'bir' holatida bo'lganda teskari natija hosil qiladi va tizimni bloklaydi", "Bitta kirish signali o'zgarganda va qolganlari o'zgarmasdan qolgan holatda mantiqiy nol natija beradi"]
    },
    {
        "question": "'XOR' (istisno yoki) mantiqiy elementi qanday ishlaydi?",
        "correct": "Kirish signallari bir-biridan farq qilganda (biri 0, biri 1 bo'lsa) mantiqiy bir natijasini beradi",
        "wrong": ["Ikkala kirish signali ham bir vaqtda mantiqiy 'bir' holatida bo'lganda mantiqiy bir natijasini beradi", "Ikkala kirish signali bir xil bo'lganda natijani mantiqiy 'bir' holatiga o'tkazish vazifasini bajaradi", "Barcha kirish signallari mantiqiy 'nol' holatida bo'lganda teskari natija hosil qiladi va tizimni yoqadi"]
    },
    {
        "question": "'NOR' (yoki-emas) mantiqiy elementi qanday natija beradi?",
        "correct": "Barcha kirish signallari mantiqiy 'nol' holatida bo'lgandagina mantiqiy bir natijasini beradi",
        "wrong": ["Kirish signallaridan kamida bittasi mantiqiy 'bir' holatiga o'tganda natijani har doim bir qilib beradi", "Barcha kirish signallari mantiqiy 'bir' holatida bo'lganda teskari natija hosil qiladi va tizimni yoqadi", "Ikkala kirish signali bir xil bo'lganda natijani mantiqiy 'nol' holatiga o'tkazish vazifasini bajaradi"]
    },
    {
        "question": "PLCda 'Cold Restart' (sovuq qayta yuklash) nima?",
        "correct": "Tizimni mutlaqo yangidan ishga tushirish, bunda barcha o'zgaruvchilar o'zining boshlang'ich qiymatiga qaytadi",
        "wrong": ["O'chib qolgan elektr motorlarini qaytadan ishga tushirish va ularning quvvatini avtomatik sozlash jarayoni", "Datchiklardan keladigan analog signallarni kalibrlash va ulardagi xatoliklarni bartaraf etish maqsadida ishlatiladi", "Dastur kodini tarmoq orqali uzatish tezligini oshirish va xatolarni kamaytirish uchun mo'ljallangan dasturiy vosita"]
    },
    {
        "question": "'Warm Restart' (issiq qayta yuklash) sovuq yuklashdan nimasi bilan farq qiladi?",
        "correct": "Qayta ishga tushganda 'retentive' deb belgilangan barcha o'zgaruvchilar o'zining oxirgi qiymatini saqlab qoladi",
        "wrong": ["Tizimni mutlaqo yangidan ishga tushiradi va barcha xotira registrlarini butunlay tozalab tashlashni ta'minlaydi", "Xato yozilgan dasturiy kodlarni o'chirib tashlaydi va to'g'ri kodlarni xotirada saqlab qolishni bajaradi", "Elektr motorlarining quvvatini maksimal darajaga ko'taradi va ishlab chiqarish jarayonini tezlashtirishni ta'minlaydi"]
    },
    {
        "question": "'Scan Cycle Time' (skanlash vaqti) juda uzoq bo'lsa nima sodir bo'ladi?",
        "correct": "Tizimning tezkor kirish signallariga javob berish vaqti kechikadi va boshqaruv sifati sezilarli darajada pasayadi",
        "wrong": ["Datchiklar sezgirligi oshadi va ular hatto eng kichik ob'ektlarni ham aniqlay olish imkoniyatiga ega bo'ladi", "PLC xotirasidagi bo'sh joy miqdori ko'payadi va tizim ko'p hajmli ma'lumotlarni saqlash imkoniga ega bo'ladi", "Elektr tarmog'idagi kuchlanishni barqarorlashtiradi va barcha qurilmalarni yuqori voltli yuklanishlardan himoya qiladi"]
    },
    {
        "question": "PLCda 'Redundancy' (zaxiralash) tushunchasining ma'nosi nima?",
        "correct": "Asosiy kontroller ishdan chiqqanda jarayon to'xtab qolmasligi uchun zaxira kontrollerni avtomatik ishga tushirish",
        "wrong": ["Datchiklardan keladigan analog signallarni raqamli ko'rinishga o'tkazish jarayonida foydalaniladigan standart", "PLC xotirasini begonalar kirishidan himoya qilish uchun o'rnatiladigan maxsus dasturiy xavfsizlik devori tizimi", "Elektr motorlarining quvvatini analog usullar bilan masofadan turib boshqarish uchun mo'ljallangan aloqa kanali"]
    },
    {
        "question": "'Limit Switch' (chegaraviy o'chirgich) qanday datchik turiga kiradi?",
        "correct": "Mexanik ta'sir natijasida kontakt holatini o'zgartiruvchi va diskret signal beruvchi datchiklar turiga kiradi",
        "wrong": ["Uzluksiz analog signallar yuboradi va ob'ektning aniq masofasini millimetrlarda o'lchash imkonini beradi", "Yorug'lik nurlari yordamida ishlaydi va ob'ekt rangini aniqlash vazifasini yuqori aniqlikda bajaradi", "Tizimdagi elektr motorlarining haroratini o'lchaydi va xavfli darajaga yetganda operatorni darhol ogohlantiradi"]
    },
    {
        "question": "'Thermocouple' (termojuftlik) datchigining ishlash prinsipi nima?",
        "correct": "Ikki xil metall tutashgan joyda harorat ta'sirida kichik millivolt kuchlanish hosil bo'lishiga asoslangan",
        "wrong": ["Qarshilik darajasini o'zgartirish orqali haroratni o'lchaydi va yuqori aniqlikdagi analog signal beradi", "Datchik ichidagi suyuqlik kengayishi hisobiga mexanik bosim hosil qiladi va kontakt holatini o'zgartiradi", "Tizimdagi barcha datchiklarning sezgirlik darajasini masofadan turib sozlash va ularni o'zaro muvofiqlashtirish"]
    },
    {
        "question": "'Encoder' (enkoder) qurilmasi nima maqsadda qo'llaniladi?",
        "correct": "Valning aylanish burchagi, tezligi va yo'nalishini aniq o'lchab beruvchi impulslar hosil qilish uchun",
        "wrong": ["Datchiklardan keladigan analog signallarni raqamli ko'rinishga o'tkazish jarayonida foydalaniladigan vosita", "Elektr motorlarining quvvatini analog usullar bilan masofadan turib boshqarish uchun mo'ljallangan aloqa kanali", "Tizimni zarur bo'lgan elektr quvvati bilan ta'minlash va akkumulyatorlarni avtomatik tarzda zaryadlash bloki"]
    },
    {
        "question": "'Safety PLC' oddiy PLCdan nimasi bilan farq qiladi?",
        "correct": "Ichki arxitekturasi dublyaj qilingan bo'lib, xavfsizlik darajasi va ishonchliligi o'ta yuqori bo'lgan qurilma",
        "wrong": ["Analog signallar bilan ishlaydi va kiruvchi kuchlanish darajasini raqamli ko'rinishga o'tkazishni bajaradi", "Narxining arzonligi va barcha turdagi elektr motorlarini oraliq relesiz bevosita boshqara olishi bilan ajralib turadi", "Tarmoq orqali keladigan kodlangan ma'lumotlarni qabul qiladigan murakkab aloqa qurilmalari bilan bog'lanadi"]
    },
    {
        "question": "'Modbus TCP' aloqa protokoli qaysi jismoniy tarmoqda ishlaydi?",
        "correct": "Standart Ethernet (RJ45) tarmog'i orqali ma'lumot almashishga asoslangan sanoat aloqa protokoli hisoblanadi",
        "wrong": ["Ikki simli RS-485 interfeysi orqali ishlaydi va uzoq masofalarga ma'lumotlarni uzatish uchun mo'ljallangan", "Simsiz Wi-Fi aloqa kanallari orqali ma'lumotlarni uzatadi va qabul qiladi hamda tizimni tarmoqqa bog'laydi", "Optik tolali kabellar orqali ishlaydi va juda yuqori tezlikdagi ma'lumot almashinuvini ta'minlab beradi"]
    },
    {
        "question": "O'nlik sanoq sistemasidagi '10' soni ikkilikda qanday yoziladi?",
        "correct": "Ikkilik sanoq sistemasida '1010' ko'rinishida yoziladi va tizimda to'rtta bitli joyni egallaydi",
        "wrong": ["Ikkilik sanoq sistemasida '1111' ko'rinishida yoziladi va barcha bitlar yoqilganligini anglatuvchi kod hisoblanadi", "Ikkilik sanoq sistemasida '1001' ko'rinishida yoziladi va mantiqiy hisoblashlarda keng qo'llaniladigan koddir", "Ikkilik sanoq sistemasida '0101' ko'rinishida yoziladi va tizimda besh sonini ifodalovchi raqamli ko'rsatkichdir"]
    },
    {
        "question": "Hexadecimal (o'n oltilik) tizimda 'A' harfi qaysi sonni anglatadi?",
        "correct": "O'n oltilik sanoq sistemasida o'nlik tizimdagi 10 sonini ifodalash uchun ishlatiladigan birinchi harfiy belgi",
        "wrong": ["O'n oltilik sanoq sistemasida o'nlik tizimdagi 12 sonini ifodalash uchun ishlatiladigan uchinchi harfiy belgi", "O'n oltilik sanoq sistemasida o'nlik tizimdagi 15 sonini ifodalash uchun ishlatiladigan oxirgi harfiy belgi", "O'n oltilik sanoq sistemasida o'nlik tizimdagi 11 sonini ifodalash uchun ishlatiladigan ikkinchi harfiy belgi"]
    },
    {
        "question": "'Bitwise AND' amali '1100' va '1010' sonlari uchun qanday natija beradi?",
        "correct": "Bitlar ustida bajariladigan 'AND' amali natijasida '1000' qiymati hosil bo'ladi",
        "wrong": ["Bitlar ustida bajariladigan 'AND' amali natijasida '1110' qiymati hosil bo'ladi", "Bitlar ustida bajariladigan 'AND' amali natijasida '0110' qiymati hosil bo'ladi", "Bitlar ustida bajariladigan 'AND' amali natijasida '1111' qiymati hosil bo'ladi"]
    },
    {
        "question": "'Bitwise OR' amali '1100' va '1010' uchun qanday natija beradi?",
        "correct": "Bitlar ustida bajariladigan 'OR' amali natijasida '1110' qiymati hosil bo'ladi",
        "wrong": ["Bitlar ustida bajariladigan 'OR' amali natijasida '1000' qiymati hosil bo'ladi", "Bitlar ustida bajariladigan 'OR' amali natijasida '1111' qiymati hosil bo'ladi", "Bitlar ustida bajariladigan 'OR' amali natijasida '0001' qiymati hosil bo'ladi"]
    },
    {
        "question": "'Watchdog Fault' yuz berganda kontroller nima qiladi?",
        "correct": "Tizim xavfsizligini ta'minlash uchun barcha chiqishlarni o'chiradi va CPU ni 'STOP' holatiga o'tkazib qo'yadi",
        "wrong": ["Xato yozilgan dasturiy kodlarni o'chirib tashlaydi va to'g'ri kodlarni xotirada saqlab qolishni bajaradi", "Elektr motorlarining quvvatini maksimal darajaga ko'taradi va ishlab chiqarish jarayonini tezlashtirishni ta'minlaydi", "Tizimdagi barcha datchiklarning sezgirlik darajasini avtomatik tarzda sozlaydi va ularni o'zaro muvofiqlashtiradi"]
    },
    {
        "question": "Avtomatlashtirilgan boshqaruv tizimi (ABT) tushunchasiga berilgan eng to'g'ri ta'rif qaysi?",
        "correct": "Inson ishtirokisiz texnik qurilmalar hamkorligida jarayonni boshqaradigan tizim",
        "wrong": ["Insonning doimiy nazorati ostida ishlaydigan barcha mexanik uskunalar majmuasi", "Sanoat korxonalarida mahsulot ishlab chiqarish uchun ishlatiladigan barcha stanoklar", "Elektr energiyasini tejash maqsadida o'rnatiladigan maxsus elektron qurilmalar to'plami"]
    },
    {
        "question": "Boshqarish darajasiga ko'ra bitta obyektni boshqaradigan tizim qanday ataladi?",
        "correct": "Mahalliy boshqaruv tizimi deb ataladi va cheklangan doirada ishlaydi",
        "wrong": ["Markazlashgan tizim deb ataladi va barcha qurilmalarni bittada boshqaradi", "Taqsimlangan boshqaruv tizimi deb ataladi va tarmoq orqali ulanadi", "Global boshqaruv tizimi deb ataladi va butun zavodni nazorat qiladi"]
    },
    {
        "question": "Taqsimlangan boshqaruv tizimi (DCS) ning asosiy xususiyati nimadan iborat?",
        "correct": "Turli joydagi boshqaruv bloklari bir-biri bilan tarmoq orqali bog'lanadi",
        "wrong": ["Barcha texnologik jarayonlar bitta markaziy kompyuter orqali amalga oshiriladi", "Tizimda ishlatiladigan barcha datchiklar analog signallar bilan ishlaydi", "Boshqaruv algoritmi mexanik relelar yordamida zanjirga ulanib bajariladi"]
    },
    {
        "question": "Signal parametri biror intervalda istalgan qiymatni qabul qila olsa qanday ataladi?",
        "correct": "Uzluksiz yoki analog signal deb ataladi va doimiy o'zgaradi",
        "wrong": ["Diskret yoki raqamli signal deb ataladi va aniq qiymatga ega", "Mantiqiy signal deb ataladi va nol va bir bo'ladi", "Impulsli signal deb ataladi va ma'lum vaqt oralig'ida hosil bo'ladi"]
    },
    {
        "question": "Yopiq konturli boshqaruv tizimining ochiq konturli tizimdan asosiy farqi nimada?",
        "correct": "Chiqish natijasi teskari aloqa kanali orqali doimiy ravishda nazorat qilinadi",
        "wrong": ["Tizimda foydalaniladigan sensorlar soni har doim juda ko'p miqdorda bo'ladi", "Boshqaruv algoritmi vaqt intervallariga asoslangan holda ishlab chiqiladi", "Ijro mexanizmlari sifatida yuqori quvvatli elektr motorlaridan foydalanish talab etiladi"]
    },
    {
        "question": "Boshqaruv tizimida sensor (datchik) qanday vazifani amalga oshiradi?",
        "correct": "Boshqariladigan obyektning holatini o'lchaydi va ma'lumotni kontrollerga uzatadi",
        "wrong": ["Kontrollerdan kelgan buyruqni bajaradi va texnologik jarayonni bevosita boshqaradi", "Tizimni zarur bo'lgan elektr energiyasi bilan uzluksiz ta'minlashni bajaradi", "Dastur kodini tahrirlash va xatolarni qidirish uchun muhandislik interfeysini yaratadi"]
    },
    {
        "question": "PLC (dasturlanuvchi mantiqiy kontroller) qurilmasi sanoatda qanday vazifani bajaradi?",
        "correct": "Dastur yordamida kiruvchi signallarni qayta ishlaydi va ijrochilarni boshqaradi",
        "wrong": ["Elektr tarmog'idagi kuchlanishni barqarorlashtiradi va barcha qurilmalarni himoya qiladi", "Sanoat korxonalarida ishlaydigan xodimlarning ish vaqtini hisobga olish tizimini yuritadi", "Ishlab chiqarilgan tayyor mahsulotlarni avtomatik tarzda qadoqlash va sifatini tekshiradi"]
    },
    {
        "question": "PLC tarkibidagi markaziy protsessor (CPU) modulining asosiy vazifasi nima?",
        "correct": "Foydalanuvchi yozgan mantiqiy dasturni bajaradi va tizimni butunlay boshqaradi",
        "wrong": ["Tizimni zarur bo'lgan elektr energiyasi bilan uzluksiz ta'minlab turadi", "Datchiklardan keladigan barcha analog signallarni raqamli ko'rinishga o'tkazadi", "Tayyor mahsulotlar sifatini optik datchiklar yordamida doimiy tekshirib boradi"]
    },
    {
        "question": "PLC ishlash jarayonidagi skanlash tsikli (Scan Cycle) qaysi bosqichlarni o'z ichiga oladi?",
        "correct": "Kirishlarni o'qish, dastur bajarish, chiqishlarni yangilash va diagnostika bosqichlari",
        "wrong": ["Datchiklarni o'rnatish, simlarni ulash, kuchlanishni tekshirish va ishga tushirish bosqichlari", "Dastur kodini tahrirlash, xatolarni qidirish, natijani saqlash va tizimni o'chirish", "Signalni kuchaytirish, filtrlash, uzatish va qabul qilish kabi texnik jarayonlar"]
    },
    {
        "question": "Mikrokontroller va PLC o'rtasidagi ishonchlilik bo'yicha asosiy farq nimada?",
        "correct": "PLC sanoat sharoitlariga va agressiv muhitlarga nisbatan yuqori bardoshlikka ega",
        "wrong": ["Mikrokontrollerlar har doim PLC qurilmalaridan ko'ra ishonchliroq va mustahkamroq hisoblanadi", "PLC qurilmalari maishiy texnikalarni boshqarish uchun mo'ljallangan oddiy bloklardir", "Mikrokontrollerlarda Ladder Diagram (LD) dasturlash tilidan foydalanish imkoni bor"]
    },
    {
        "question": "Diskret signal tushunchasiga berilgan eng to'g'ri tavsif qaysi?",
        "correct": "Ayrim aniq qiymatlarni qabul qiladi va 0 va 1 holatda bo'ladi",
        "wrong": ["Uzluksiz ravishda o'zgarib turadigan barcha fizik kattaliklarni o'z ichiga oladi", "Ma'lumotlarni yorug'lik nurlari yordamida uzatish va qabul qilishni bajaradi", "Tizimdagi barcha elektr motorlarini bevosita yuqori kuchlanish bilan ta'minlaydigan signal"]
    },
    {
        "question": "Normal ochiq (NO - Normally Open) kontaktning ishlash prinsipi qanday?",
        "correct": "Odatda ochiq holatda bo'ladi va bosilganda elektr zanjirini ulaydi",
        "wrong": ["Odatda yopiq holatda bo'ladi va bosilganda elektr zanjirini uzadi", "Elektr zanjirini har doim ulab turadi va signallarni teskarilaydi", "Yuqori kuchlanishli tarmoqlarda avariya holatlarini oldini olishda ishlatiladi"]
    },
    {
        "question": "Normal yopiq (NC - Normally Closed) kontakt bosilganda nima sodir bo'ladi?",
        "correct": "Kontakt holati o'zgaradi va ulanib turgan elektr zanjiri darhol uziladi",
        "wrong": ["Kontakt holati o'zgarmaydi va elektr oqimi o'tishda davom etadi", "Tizimda qisqa tutashuv sodir bo'ladi va barcha datchiklar o'chadi", "Elektr zanjiridagi kuchlanish darajasi ikki baravarga ortib ketishi kuzatiladi"]
    },
    {
        "question": "Induktiv datchiklar qanday turdagi ob'ektlarni aniqlash uchun mo'ljallangan?",
        "correct": "Metall xususiyatiga ega bo'lgan turli xil buyumlar va ob'ektlarni aniqlash",
        "wrong": ["Shisha, plastik va yog'och kabi dielektrik xususiyatga ega bo'lgan barcha buyumlarni", "Suyuqlik darajasini va uning tarkibidagi kimyoviy elementlar miqdorini aniqlashni bajaradi", "Havoning namlik darajasini va atrof-muhit haroratini o'lchash uchun maxsus mo'ljallangan"]
    },
    {
        "question": "Kapasitiv datchiklarning induktiv datchiklardan asosiy farqi nimada?",
        "correct": "Suyuqlik va dielektrik (plastmass, shisha) ob'ektlarni ham aniqlash imkoniyati mavjud",
        "wrong": ["Yuqori haroratli muhitlarda ishlashga mo'ljallangan maxsus himoya qobig'iga ega", "Ma'lumotlarni yorug'lik nurlari yordamida uzatadi va qabul qiladi hamda qayta ishlaydi", "Tizimga analog signallar ko'rinishida ma'lumot beradi va yuqori kuchlanishda ishlaydi"]
    },
    {
        "question": "Rele (relay) qurilmasining boshqaruv tizimidagi asosiy vazifasi nima?",
        "correct": "Kichik signal yordamida yuqori quvvatli elektr zanjirlarini kommutatsiya qilish (ulash/uzish)",
        "wrong": ["Kiruvchi analog signallarni raqamli ko'rinishga o'tkazish va protsessorga uzatishni bajaradi", "Tizimdagi barcha datchiklarning holatini vizual tarzda ko'rsatish va monitoring qilish tizimi", "Elektr tarmog'idagi chastotani o'zgartirish orqali motorlar aylanish tezligini barqaror boshqarish"]
    },
    {
        "question": "Tranzistorli chiqish modullarining asosiy afzalligi nimadan iborat?",
        "correct": "Kommutatsiya tezligining juda yuqoriligi va uzoq muddat xizmat qilish imkoniyati",
        "wrong": ["Yuqori kuchlanishli o'zgaruvchan tok zanjirlarini bevosita boshqarish imkoniyati mavjud bo'lishi", "Tizimni tashqi shovqinlardan mutlaqo himoya qiladi va signallarni analog ko'rinishda saqlaydi", "Narxining arzonligi va barcha turdagi elektr motorlarini oraliq relesiz bevosita boshqarishi"]
    },
    {
        "question": "Mexanik relelar tranzistorli chiqishlarga nisbatan qanday kamchilikka ega?",
        "correct": "Ishlash resursi (ulanish-uzilish sikllari) kamroq va ishlash tezligi pastroq bo'ladi",
        "wrong": ["Yuqori kuchlanishli zanjirlarni boshqarish imkoniyati mutlaqo mavjud emas deb hisoblanadi", "Elektr zanjirini kontroller platasidan galvanik jihatdan ajratish imkonini bermaydi", "Narxi juda qimmat bo'lib, ularni murakkab robototexnika tizimlarida ishlatish mumkin"]
    },
    {
        "question": "PLC diskret kirish (DI) moduli signalni qanday aniqlaydi?",
        "correct": "Kirishga beriladigan kuchlanish darajasi orqali (masalan 24V DC) aniqlanadi",
        "wrong": ["Datchikning qarshiligi o'zgarishi natijasida hosil bo'ladigan tok kuchi orqali", "Yorug'lik nurlari intensivligining o'zgarishi natijasida hosil bo'ladigan signal orqali", "Tarmoq protokollari orqali uzatiladigan murakkab raqamli kodlar ketma-ketligi yordamida"]
    },
    {
        "question": "Simatic S7-300 tizimida modullar rack'da qaysi ketma-ketlikda joylashadi?",
        "correct": "PS (quvvat manbai), CPU (protsessor), SM (signal modullari) tartibida joylashadi",
        "wrong": ["SM (signal modullari), CP (aloqa protsessori), CPU (protsessor), PS (quvvat manbai)", "CPU (protsessor), PS (quvvat manbai), CP (aloqa protsessori), SM (signal modullari)", "CP (aloqa protsessori), SM (signal modullari), PS (quvvat manbai), CPU (protsessor)"]
    },
    {
        "question": "Modulli PLC tizimining asosiy afzalligi nimadan iborat?",
        "correct": "Kerakli modullarni o'rnatish, kengaytirish va xizmat ko'rsatish qulayligi bor",
        "wrong": ["Barcha boshqaruv qismlari bitta umumiy korpus ichiga zich qilib joylashtirilgan bo'ladi", "Tizimni dasturlash uchun hech qanday qo'shimcha dasturiy ta'minot talab etilmaydi", "Elektr energiyasini boshqa turdagi kontrollerlarga nisbatan o'n baravar ko'p tejaydi"]
    },
    {
        "question": "PLC protsessori ish rejimlaridan 'STOP' holatida nima sodir bo'ladi?",
        "correct": "CPU mantiqni bajarmaydi va chiqishlarni yangilamaydi, lekin kirishlarni kuzatishi mumkin",
        "wrong": ["PLC butunlay o'chadi va barcha xotiradagi ma'lumotlar darhol yo'qolib ketadi", "Elektr motorlarining quvvatini maksimal darajaga ko'taradi va jarayonni tezlashtiradi", "Tizimdagi barcha datchiklarning sezgirlik darajasini avtomatik ravishda sozlashni bajaradi"]
    },
    {
        "question": "'Two's Complement' (ikkiyuzlik to'ldiruvchi) kodi nima uchun xizmat qiladi?",
        "correct": "Ikkilik sanoq sistemasida manfiy sonlarni ifodalash va ularni xotirada saqlash uchun",
        "wrong": ["O'n oltilik sanoq sistemasidagi sonlarni ikkilik tizimiga o'tkazish uchun", "Tizimda yuzaga kelishi mumkin bo'lgan barcha mantiqiy xatoliklarni avtomatik tuzatish", "Analog signallarni raqamli ko'rinishga o'tkazishda xatolik darajasini minimal qilish"]
    },
    {
        "question": "O'n oltilik (hexadecimal) sanoq sistemasida 'F' belgisi qaysi o'nlik songa mos keladi?",
        "correct": "O'nlik sanoq sistemasidagi 15 soniga mos keladigan eng yuqori raqamli belgi",
        "wrong": ["O'nlik sanoq sistemasidagi 10 sonini ifodalovchi birinchi harfiy belgi sifatida ishlatiladi", "O'nlik sanoq sistemasidagi 16 soniga teng bo'lgan va tizimda keng qo'llaniladigan ko'rsatkich", "Mantiqiy 'nol' holatini ifodalaydi va barcha bitlar o'chirilganligini anglatuvchi belgi"]
    },
    {
        "question": "IEC 61131-3 standartiga ko'ra 'Structured Text' (ST) qanday dasturlash tili?",
        "correct": "Yuqori darajadagi matnli til bo'lib, Pascal va C tillariga juda o'xshash",
        "wrong": ["Elektr rele kontakt sxemalariga asoslangan grafik ko'rinishdagi chizmalardan iborat til", "Past darajali mashina tili bo'lib, binar kodlar ketma-ketligidan tashkil topgan", "Blokli diagrammalar yordamida funksiyalarni o'zaro bog'laydigan grafik muhandislik vositasi"]
    },
    {
        "question": "AVR mikrokontrollerlarida 'Flash' xotira qanday maqsadda ishlatiladi?",
        "correct": "Dastur buyruqlari ketma-ketligini energiyaga bog'liq bo'lmagan holda saqlash uchun",
        "wrong": ["Vaqtinchalik ma'lumotlarni va dastur bajarilishi davomidagi o'zgaruvchilarni saqlash uchun", "Datchiklarning kalibrlash koeffitsiyentlarini va sozlamalarini uzoq muddat saqlash", "Tashqi qurilmalar bilan ma'lumot almashish tezligini oshirish uchun bufer vazifasini bajaradi"]
    },
    {
        "question": "'EEPROM' xotira turining asosiy xususiyati nimada?",
        "correct": "Energiyaga bog'liq bo'lmagan xotira bo'lib, ma'lumotlarni elektr yordamida ko'p marta qayta yozish mumkin",
        "wrong": ["Ma'lumotlar bir marta yoziladi va keyinchalik ularni mutlaqo o'zgartirib bo'lmaydi", "Elektr ta'minoti o'chirilishi bilan undagi barcha ma'lumotlar darhol yo'qoladigan va tozalanadigan", "Ishlab chiqaruvchi zavod sozlamalarini saqlash uchun ishlatiladigan va foydalanuvchi kira olmaydigan"]
    },
    {
        "question": "AVR mikrokontrollerida 'DDRX' registri qanday vazifani bajaradi?",
        "correct": "Port razryadlarini kirish yoki chiqish sifatida sozlash uchun xizmat qiladi",
        "wrong": ["Port razryadlaridagi mantiqiy darajalarni haqiqiy vaqt rejimida o'qishni ta'minlaydi", "Port chiqishlarining mantiqiy holatini (0 yoki 1) bevosita boshqarish uchun ishlatiladi", "Tizimdagi barcha uzilishlarni (interrupts) faollashtirish va ularning ustuvorligini belgilash"]
    },
    {
        "question": "'AND' mantiqiy funksiyasi qachon mantiqiy 'bir' natijasini beradi?",
        "correct": "Barcha kirish signallari bir vaqtning o'zida mantiqiy 'bir' holatida bo'lganda",
        "wrong": ["Kirish signallaridan kamida bittasi mantiqiy 'bir' holatiga o'tgan vaqtda natija beradi", "Bitta kirish signali mantiqiy 'nol' bo'lganda teskari natija hosil qiladi", "Barcha kirish signallari mantiqiy 'nol' holatida bo'lganda chiqishni yoqishni bajaradi"]
    },
    {
        "question": "'OR' mantiqiy funksiyasi qachon mantiqiy 'bir' natijasini beradi?",
        "correct": "Kirish signallaridan kamida bittasi mantiqiy 'bir' holatida bo'lganda",
        "wrong": ["Barcha kirish signallari mantiqiy 'bir' bo'lgandagina natija hosil qiladi", "Barcha kirish signallari mantiqiy 'nol' bo'lganda teskari mantiqiy natija beradi", "Kirish signallari bir-biridan farq qilganda mantiqiy 'nol' holatiga o'tkazib beradi"]
    },
    {
        "question": "'NOT' mantiqiy funksiyasining asosiy vazifasi nima?",
        "correct": "Kirish signalining holatini teskarisiga (0 ni 1 ga, 1 ni 0 ga) o'zgartiradi",
        "wrong": ["Ikkita kirish signalini mantiqiy qo'shadi va natijani chiqishga uzatishni bajaradi", "Mantiqiy 'bir' signallarini o'tkazadi va qolgan barcha signallarni bloklaydi", "Signal kuchlanishini ikki baravarga oshiradi va uni analog ko'rinishga o'tkazadi"]
    },
    {
        "question": "'NAND' (va-emas) mantiqiy elementi qachon mantiqiy 'nol' beradi?",
        "correct": "Barcha kirish signallari bir vaqtning o'zida mantiqiy 'bir' holatida bo'lganda",
        "wrong": ["Kirish signallaridan hech bo'lmaganda bittasi mantiqiy 'nol' holatida bo'lgan vaqtda", "Barcha kirish signallari mantiqiy 'nol' holatida bo'lganda teskari natija hosil qiladi", "Bitta kirish signali o'zgarganda va qolganlari o'zgarmasdan qolgan holatda"]
    },
    {
        "question": "'NOR' (yoki-emas) mantiqiy elementi qachon mantiqiy 'bir' beradi?",
        "correct": "Barcha kirish signallari bir vaqtning o'zida mantiqiy 'nol' holatida bo'lganda",
        "wrong": ["Kirish signallaridan kamida bittasi mantiqiy 'bir' holatiga o'tganda natija beradi", "Barcha kirish signallari mantiqiy 'bir' holatida bo'lganda teskari natija hosil qiladi", "Ikkala kirish signali bir xil bo'lganda natijani mantiqiy 'nol' qiladi"]
    },
    {
        "question": "'Half-Adder' (yarimsummator) qurilmasi qanday vazifani bajaradi?",
        "correct": "Ikkita bir razryadli ikkilik sonni qo'shadi va yig'indi hamda ko'chirmani hosil qiladi",
        "wrong": ["Analog signallarni raqamli ko'rinishga o'tkazadi va ularni mantiqiy tahlil qilishni bajaradi", "Mantiqiy 'nol' va 'bir' signallarini kuchaytiradi va ularni shovqinlardan tozalaydi", "Elektr tarmog'idagi chastotani o'zgartirish orqali motorlar aylanish tezligini barqarorlaydi"]
    },
    {
        "question": "'Scan Rate' (skanerlash tezligi) parametri nimani anglatadi?",
        "correct": "PLC tomonidan kirish signallarini tekshirish va dasturni bajarishga ketadigan umumiy vaqt",
        "wrong": ["Tarmoq orqali ma'lumotlarni uzatishda ishlatiladigan maksimal tezlik va o'tkazuvchanlik darajasi", "Operator tomonidan dasturni yozish va uni PLC xotirasiga yuklash uchun sarflanadigan vaqt", "Datchiklarning ob'ektni aniqlash va javob signali berish o'rtasidagi minimal kechikish vaqti"]
    },
    {
        "question": "'Watchdog Timer' funksiyasi PLCda qanday vazifani bajaradi?",
        "correct": "Dastur bajarilishida qotib qolish yuz berganda tizimni xavfsiz holatga o'tkazadi",
        "wrong": ["Ishchilarning ish vaqtini hisobga oladi va hisobotlarni kompyuterda saqlab boradi", "Elektr tarmog'idagi kuchlanish pasayganda zaxira quvvat manbalarini avtomatik ishga tushiradi", "Tizimdagi barcha datchiklarning ishlash muddatini nazorat qiladi va operatorni ogohlantiradi"]
    },
    {
        "question": "'PROFINET' aloqa protokoli sanoatda nima uchun ishlatiladi?",
        "correct": "Sanoat qurilmalarini Ethernet tarmog'i orqali yuqori tezlikda bog'lash va boshqarish uchun",
        "wrong": ["Datchiklardan keladigan analog signallarni raqamli ko'rinishga o'tkazish jarayonidagi standart", "PLC xotirasini begonalar kirishidan himoya qilish uchun o'rnatiladigan xavfsizlik devori", "Elektr motorlarining quvvatini analog usullar bilan masofadan boshqarish uchun aloqa kanali"]
    },
    {
        "question": "'HMI' (Human Machine Interface) qurilmasining asosiy vazifasi nima?",
        "correct": "Operatorga jarayonni vizual kuzatish va boshqarish imkonini beruvchi grafik ekran tizimi",
        "wrong": ["Barcha datchiklardan keladigan signallarni kuchaytirish va ularni raqamli ko'rinishga o'tkazish", "Tizimni zarur bo'lgan elektr quvvati bilan ta'minlash va akkumulyatorlarni avtomatik zaryadlash", "Dastur kodini tahrirlash va xatoliklarni aniqlash uchun ishlatiladigan muhandislik vositasi"]
    },
    {
        "question": "Sanoatda 4-20 mA signali 0-10 V signalidan qanday afzallikka ega?",
        "correct": "Tok signali masofaga uzatilganda kuchlanish tushishi va shovqinlarga kamroq sezgir bo'ladi",
        "wrong": ["Tok signali bilan ishlash operator uchun xavfsizroq va u elektr energiyasini tejaydi", "Tok signallarini qayta ishlash uchun PLC tarkibida qo'shimcha modullar o'rnatish talab etilmaydi", "Tok signallari yordamida raqamli ma'lumotlarni uzatish mumkin bo'lib tizimni tezlashtiradi"]
    },
    {
        "question": "'Force' (majburiy qiymat berish) funksiyasi PLCda nima uchun ishlatiladi?",
        "correct": "Dastur mantiqidan qat'i nazar, o'zgaruvchiga majburan ma'lum bir qiymat berish uchun",
        "wrong": ["PLC xotirasidagi barcha ma'lumotlarni butunlay o'chirib tashlash va tizimni qayta sozlash", "Elektr motorlarining aylanish tezligini maksimal darajaga ko'tarish va unumdorlikni oshirish", "Tizimda foydalaniladigan barcha datchiklarning sezgirlik darajasini masofadan turib sozlash"]
    },
    {
        "question": "'SFC' (Sequential Function Chart) dasturlash tili qachon qo'llaniladi?",
        "correct": "Texnologik jarayonlarni bosqichma-bosqich, ketma-ketlik asosida boshqarish talab etilganda",
        "wrong": ["Murakkab matematik hisob-kitoblar va statistik ma'lumotlarni qayta ishlash zarur bo'lganda", "Datchiklarni o'zaro kalibrlash va ulardagi xatoliklarni avtomatik tarzda tuzatish maqsadida", "Elektr motorlarining aylanish tezligini analog usullar bilan boshqarish uchun mo'ljallangan"]
    },
    {
        "question": "'Floating Point' (haqiqiy sonlar) ma'lumot turi nimani ifodalaydi?",
        "correct": "Verguldan keyin raqamlari bo'lgan o'nlik sonlarni saqlash uchun ishlatiladigan format",
        "wrong": ["Butun sonli qiymatlarni ifodalaydi va tizimda keng qo'llaniladigan binar ko'rsatkich", "Mantiqiy 'nol' va 'bir' holatlarini saqlash uchun mo'ljallangan va kam xotira egallaydigan", "O'n oltilik sanoq sistemasidagi barcha harfiy va raqamli belgilarni o'z ichiga oladigan tur"]
    },
    {
        "question": "'BCD' (Binary Coded Decimal) kodi nima uchun kerak?",
        "correct": "O'nlik sanoq sistemasidagi har bir raqamni to'rtta bitdan iborat ikkilik kodda ifodalash",
        "wrong": ["Ma'lumotlarni tarmoq orqali shifrlash va xavfsiz uzatishni ta'minlash uchun ishlatiladi", "Datchiklardan keladigan analog signallarni raqamli ko'rinishga o'tkazishda xatolikni kamaytirish", "Tizimdagi barcha elektr motorlarining ishlash muddatini nazorat qiladi va operatorni ogohlantiradi"]
    },
    {
        "question": "'Grey Code' (Grey kodi) sanoat datchiklarida nima uchun ishlatiladi?",
        "correct": "Bir sonidan keyingisiga o'tishda bitta bitning o'zgarishi hisobiga xatoliklarni kamaytirish",
        "wrong": ["Ma'lumotlarni uzatish tezligini bir necha baravarga oshirish va tizim samaradorligini ko'tarish", "Mantiqiy 'nol' va 'bir' holatlarini ifodalashda ishlatiladi va tizim xavfsizligini ta'minlaydi", "Datchiklardan keladigan analog signallarni raqamli ko'rinishga o'tkazish jarayonini tezlashtiradi"]
    },
    {
        "question": "'Function Block' (FB) va 'Function' (FC) o'rtasidagi farq nimada?",
        "correct": "Function Block (FB) o'zining shaxsiy xotirasiga (Instance DB) ega, Function (FC) da esa yo'q",
        "wrong": ["Function (FC) har doim murakkabroq vazifalarni bajaradi va u tizimning asosiy boshqaruvchisi", "Function Block (FB) analog signallar bilan ishlaydi, Function (FC) esa diskretni boshqaradi", "Ular o'rtasida hech qanday texnik farq yo'q va ikkalasi ham bir xil vazifa uchun mo'ljallangan"]
    },
    {
        "question": "'Baud Rate' parametri aloqa tizimida nimani anglatadi?",
        "correct": "Ma'lumotlarni tarmoq orqali uzatish tezligini (sekundiga uzatiladigan bitlar sonini) anglatadi",
        "wrong": ["Datchiklarning ishlash muddatini nazorat qilish va operatorni ogohlantirish vazifasini bajaradi", "Dastur kodini tarmoq orqali uzatishda ishlatiladigan maksimal tezlik va o'tkazuvchanlik darajasi", "Tizimni zarur bo'lgan elektr quvvati bilan ta'minlash va akkumulyatorlarni avtomatik zaryadlash"]
    },
    {
        "question": "PLCda 'Simulation' (simulyatsiya) rejimi nima uchun kerak?",
        "correct": "Real qurilmalarsiz dastur mantiqini kompyuterda tekshirish va xatoliklarni oldindan aniqlash uchun",
        "wrong": ["Ishlab chiqarilgan mahsulotlar sonini hisoblash va ularning sifatini vizual ko'rsatish", "Elektr tarmog'idagi yuqori kuchlanishni pasaytirish va uni barcha qurilmalar uchun xavfsiz qilish", "Dastur kodini tarmoq orqali uzatish tezligini oshirish va xatolarni kamaytirish uchun vosita"]
    },
    {
        "question": "'Data Logging' (ma'lumotlarni arxivlash) jarayoni nima?",
        "correct": "Texnologik jarayon parametrlarini vaqt bo'yicha doimiy ravishda xotiraga yozib borish va arxivlash",
        "wrong": ["Datchiklarning ishlash muddatini nazorat qilish va operatorni ogohlantirish vazifasini bajaradi", "Dastur kodini tarmoq orqali uzatish tezligini oshirish va xatolarni kamaytirish uchun vosita", "Elektr motorlarining quvvatini maksimal darajaga ko'tarish va ishlab chiqarishni tezlashtirish"]
    },
    {
        "question": "'Interrupt' (uzilish) funksiyasi PLCda qanday ishlaydi?",
        "correct": "Asosiy dastur bajarilishini to'xtatib, o'ta muhim hodisani darhol qayta ishlashga o'tadi",
        "wrong": ["Operator tomonidan tugmalar bosilishini ma'lum bir vaqtga to'xtatib qo'yadigan tizim", "Elektr tarmog'idagi kuchlanishni barqarorlashtiradi va barcha qurilmalarni qisqa tutashuvdan himoyalaydi", "Dastur kodini tarmoq orqali uzatish tezligini oshirish va xatolarni kamaytirish uchun vosita"]
    },
    {
        "question": "'Bit Mask' (bit maskasi) qanday maqsadda qo'llaniladi?",
        "correct": "Bir nechta bitli ma'lumot ichidan kerakli bitlarni ajratib olish va tekshirish uchun",
        "wrong": ["Mantiqiy 'nol' va 'bir' holatlarini ifodalashda ishlatiladi va tizim xavfsizligini ta'minlaydi", "Dastur kodini begonalar tomonidan o'qilishini oldini olish uchun o'rnatiladigan xavfsizlik paroli", "Datchiklardan keladigan analog signallarni raqamli ko'rinishga o'tkazish jarayonini tezlashtiradi"]
    },
    {
        "question": "'Real-Time' (real vaqt) rejimi deganda nima tushuniladi?",
        "correct": "Tizimning tashqi hodisalarga ma'lum bir qat'iy belgilangan vaqt ichida darhol javob berishi",
        "wrong": ["Operator tomonidan kiritilgan buyruqlarni ma'lum bir kechikish bilan bajaradigan tizim", "Internet tarmog'idagi haqiqiy vaqtni ko'rsatadigan va uni PLC xotirasidagi vaqt bilan solishtiradigan", "Elektr motorlarining aylanish tezligini real vaqtda grafik ko'rinishda tasvirlaydigan monitor"]
    },
    {
        "question": "'Sampling Rate' (diskretlash chastotasi) nima?",
        "correct": "Vaqt birligi ichida analog signalning necha marta o'lchanishi va raqamli ko'rinishga o'tkazilishi",
        "wrong": ["Operator tomonidan tugmalar bosilishining umumiy soni va ularning vaqt bo'yicha taqsimlanishi", "Tizimdagi barcha elektr motorlarining aylanish tezligi va ularning quvvat sarfi haqidagi ma'lumot", "Dastur kodini tarmoq orqali uzatishda ishlatiladigan maksimal tezlik va o'tkazuvchanlik darajasi"]
    },
    {
        "question": "'Shielded Cable' (ekranlangan kabel) nima uchun ishlatiladi?",
        "correct": "Signal uzatish simlarini tashqi elektromagnit shovqinlar ta'siridan ishonchli himoya qilish uchun",
        "wrong": ["Simlarning mexanik mustahkamligini oshirish va ularni uzilishdan saqlash maqsadida", "Elektr tarmog'idagi yuqori kuchlanishni pasaytirish va uni barcha qurilmalar uchun xavfsiz qilish", "Ma'lumotlarni tarmoq orqali uzatish tezligini bir necha baravarga oshirish uchun maxsus sim"]
    },
    {
        "question": "'Grounding' (yerga ulash) tizimda qanday vazifani bajaradi?",
        "correct": "Xavfli kuchlanishlarni yerga yo'naltirish orqali xodimlar xavfsizligini ta'minlash va shovqinni kamaytirish",
        "wrong": ["Tizimni zarur bo'lgan elektr quvvati bilan ta'minlash va akkumulyatorlarni avtomatik zaryadlash", "Datchiklardan keladigan analog signallarni raqamli ko'rinishga o'tkazish jarayonidagi vosita", "Dastur kodini tarmoq orqali uzatish tezligini oshirish va xatolarni kamaytirish uchun vosita"]
    },
    {
        "question": "'Noise' (elektr shovqini) boshqaruv tizimiga qanday ta'sir qiladi?",
        "correct": "Signallarni buzadi, noto'g'ri mantiqiy natijalar va tizimning beqaror ishlashiga sabab bo'ladi",
        "wrong": ["Tizimning ish tezligini sezilarli darajada oshiradi va barcha datchiklarning sezgirligini kuchaytiradi", "Dastur kodini shifrlaydi va uni begonalar tomonidan o'qilishini mutlaqo imkonsiz holatga keltiradi", "Elektr tarmog'idagi kuchlanishni barqarorlashtiradi va barcha qurilmalarni qisqa tutashuvdan himoyalaydi"]
    },
    {
        "question": "'Resolution' (ruxsat etish qobiliyati) analog modulda nimani anglatadi?",
        "correct": "Analog signalni raqamli kodga aylantirishda foydalaniladigan bitlar soni va o'lchov aniqligi",
        "wrong": ["Datchiklarni o'rnatish uchun ruxsat etilgan maksimal masofa va ularning o'zaro joylashish tartibi", "Operator paneli ekranidagi tasvirlarning aniqligi va ularning ranglar gammasi darajasi", "Tizimdagi barcha datchiklarning ishlash muddati va ularning texnik holati haqidagi ma'lumot"]
    },
    {
        "question": "'Calibration' (kalibrlash) jarayoni nima uchun o'tkaziladi?",
        "correct": "Datchik ko'rsatkichlarini haqiqiy qiymat bilan solishtirish va o'lchov xatoliklarini bartaraf etish",
        "wrong": ["Datchiklarning tashqi korpusini tozalash va ularni changdan himoya qilish maqsadida bajariladi", "Dastur kodini tarmoq orqali boshqa kontrollerrlarga uzatish tezligini oshirish uchun vosita", "Elektr motorlarining quvvatini maksimal darajaga ko'tarish va ishlab chiqarishni tezlashtirish"]
    },
    {
        "question": "'Step Motor' (qadamli motor) qanday ishlaydi?",
        "correct": "Kirishga keladigan har bir impulsga mos ravishda valni ma'lum bir kichik burchakka buradi",
        "wrong": ["Doimiy kuchlanish berilganda to'xtovsiz aylanadi va uning tezligini analog usulda o'zgartiradi", "Yuqori chastotali radioto'lqinlar yordamida boshqariladi va u masofadan buyruqlarni qabul qiladi", "Hech qanday boshqaruvchi drayverlarsiz bevosita elektr tarmog'iga ulanadi va doimiy tezlikda aylanadi"]
    },
    {
        "question": "'Binary' (ikkilik) sanoq sistemasining asosi nechaga teng?",
        "correct": "Ikkilik sanoq sistemasining asosi ikkiga teng bo'lib, u nol va bir raqamlaridan iborat",
        "wrong": ["O'nlik sanoq sistemasining asosi o'nga teng bo'lib, u noldan to'qqizgacha bo'lgan raqamlardan iborat", "O'n oltilik sanoq sistemasining asosi o'n oltiga teng bo'lib, u raqamlar va harfiy belgilarni o'z ichiga oladi", "Sakkizlik sanoq sistemasining asosi sakkizga teng bo'lib, u noldan yettigacha bo'lgan raqamlardan iborat"]
    },
    {
        "question": "'Data Block' (DB) Siemens PLCda qanday vazifani bajaradi?",
        "correct": "Loyiha uchun kerakli bo'lgan barcha global o'zgaruvchilar va ma'lumotlarni markazlashgan holda saqlaydi",
        "wrong": ["Mantiqiy dastur kodlari yoziladi va ulardagi barcha matematik xatoliklar avtomatik tekshiriladi", "Operator paneli uchun vizual tasvirlar va boshqaruv tugmalari chiziladi va manzillar kiritiladi", "PLC tarkibidagi markaziy protsessorning ichki mikrosxemalari va detallari dasturiy usulda tuzatiladi"]
    },
    {
        "question": "'Logic Gate' (mantiqiy element) deganda nima tushuniladi?",
        "correct": "Kirish signallarining mantiqiy holatiga qarab chiqish signalini hosil qiluvchi elektron qurilma",
        "wrong": ["Elektr energiyasini bir zanjirdan ikkinchisiga uzatishda ishlatiladigan mexanik kalit va uning bloki", "Datchiklardan keladigan analog signallarni saqlash uchun mo'ljallangan katta hajmli xotira registri", "Tizimdagi barcha datchiklarning holatini vizual tarzda ko'rsatish va monitoring qilish uchun interfeys"]
    },
    {
        "question": "'Flip-Flop' (trigger) sxemasi nima uchun ishlatiladi?",
        "correct": "Ikkilik ma'lumotni (bir bitni) saqlash va tizimning holatini xotirada saqlab qolish uchun ishlatiladi",
        "wrong": ["Datchiklardan keladigan analog signallarni kuchaytirish va ularni shovqinlardan tozalashda foydalaniladi", "Elektr tarmog'idagi kuchlanishni barqarorlashtirish va barcha qurilmalarni yuqori voltli yuklanishdan himoya qilish", "Ma'lumotlarni tarmoq orqali shifrlangan holda uzatish va xavfsizlik darajasini oshirish uchun mo'ljallangan"]
    },
    {
        "question": "'Register' deganda PLCda nima tushuniladi?",
        "correct": "Bir nechta bitlardan tashkil topgan va sonli ma'lumotlarni saqlashga mo'ljallangan xotira hujayrasi",
        "wrong": ["Mantiqiy 'nol' va 'bir' holatlarini ko'rsatadigan vizual indikator chiroqlari va mantiqiy bloki", "Datchiklardan keladigan barcha analog signallarni kuchaytirish uchun ishlatiladigan maxsus elektron kuchaytirgich", "Tizimni zarur bo'lgan elektr energiyasi bilan ta'minlaydi va barcha qurilmalarni qisqa tutashuvdan himoyalaydi"]
    },
    {
        "question": "'Absolute Addressing' (absolyut manzillash) qanday ko'rinishda bo'ladi?",
        "correct": "Xotira manzili aniq ko'rsatiladi (masalan, Siemens S7 uchun '%I0.0' yoki '%Q0.1' kabi)",
        "wrong": ["Foydalanuvchi tomonidan ixtiyoriy tanlangan harfiy va raqamli nomlar ketma-ketligidan tashkil topadi", "Dasturdagi barcha o'zgaruvchilarning umumiy soni va ularning tizimdagi egallagan hajmi ko'rinishida bo'ladi", "Tarmoq protokollari nomlari va ularning uzatish tezligi haqidagi ma'lumotlarni o'z ichiga oladi"]
    },
    {
        "question": "'Counter' (hisoblagich) blokining vazifasi PLCda nimadan iborat?",
        "correct": "Kirishga keladigan impulslar sonini sanaydi va belgilangan qiymatga yetganda signal hosil qiladi",
        "wrong": ["Vaqt o'tishini hisobga oladi va belgilangan vaqt tugagach barcha ijrochi qurilmalarni o'chirishni ta'minlaydi", "Tizimdagi elektr energiyasi sarfini o'lchaydi va bu haqda operatorga grafik ko'rinishda ma'lumot beradi", "Datchiklardan keladigan analog signallarning o'rtacha qiymatini hisoblab beradigan mantiqiy blok"]
    },
    {
        "question": "'Timer On Delay' (TON) bloki qanday ishlaydi?",
        "correct": "Kirishga signal kelgandan so'ng, belgilangan vaqt o'tgachgina chiqish signalini faollashtiradi",
        "wrong": ["Kirish signal o'chirilgandan so'ng, chiqishni yana ma'lum bir vaqt davomida yoqilgan holatda saqlaydi", "Signal kelishi bilan darhol chiqishni yoqadi va ma'lum vaqtdan so'ng avtomatik tarzda o'chirib qo'yadi", "Ma'lum bir chastotadagi impulslarni o'tkazadi va qolgan barcha signallarni bloklab turadi"]
    },
    {
        "question": "'Digital Input' (DI) moduliga qanday turdagi elektr signallari ulanadi?",
        "correct": "Ikki xil holatga ega bo'lgan (bor yoki yo'q) diskret ko'rinishdagi elektr signallari",
        "wrong": ["Doimiy o'zgarib turadigan analog kuchlanish signallari (masalan 0 dan 10 voltgacha bo'lgan oraliqdagi)", "Yuqori chastotali radioto'lqinlar va simsiz ma'lumot uzatish qurilmalaridan keladigan murakkab signallar", "Elektr motorlarining aylanish tezligi haqidagi ma'lumotni beruvchi impulsli va yuqori voltli datchiklar"]
    },
    {
        "question": "'Bit' tushunchasi axborot texnologiyalarida nimani anglatadi?",
        "correct": "Axborotning eng kichik o'lchov birligi bo'lib, 0 yoki 1 qiymatlarini qabul qilishi mumkin",
        "wrong": ["Sakkizta baytdan tashkil topgan katta hajmli ma'lumotlar bloki va uning tizimdagi raqamli ko'rinishi", "O'nlik sanoq sistemasidagi sonlarni ifodalash uchun ishlatiladigan maxsus matematik belgi va uning kodi", "Dastur kodini tarmoq orqali uzatish tezligini o'lchaydigan standart xalqaro birlik va uning darajasi"]
    },
    {
        "question": "Bitta 'Byte' (bayt) necha bitdan tashkil topadi?",
        "correct": "Sakkizta bitning o'zaro birlashishidan hosil bo'ladigan standart axborot o'lchov birligi",
        "wrong": ["O'nta bitdan tashkil topgan va o'nlik sanoq sistemasiga asoslangan ma'lumotlar bloki va uning ko'rinishi", "Ikkita bitdan iborat bo'lgan va mantiqiy holatlarni ifodalovchi eng kichik axborot o'lchov birligi", "O'n oltita bitdan tashkil topgan va zamonaviy kontrollerlarda keng qo'llaniladigan ma'lumotlar formati"]
    },
    {
        "question": "'Word' ma'lumot turi PLC xotirasida qancha joy egallaydi?",
        "correct": "O'n olti bitdan (yoki ikki baytdan) tashkil topgan ma'lumotlar maydoni hisoblanadi",
        "wrong": ["Sakkiz bitdan iborat bo'lgan va kichik sonlarni saqlash uchun mo'ljallangan xotira hujayrasi", "O'ttiz ikki bitdan tashkil topgan va katta hajmli sonli ma'lumotlarni saqlashga mo'ljallangan", "To'rt bitdan iborat bo'lgan va o'n oltilik sanoq sistemasidagi raqamlarni saqlaydigan kichik blok"]
    },
    {
        "question": "PLCda 'Analog Input' (AI) moduli qanday datchiklar bilan ishlaydi?",
        "correct": "Harorat, bosim va sathni o'lchovchi uzluksiz elektr signali beruvchi datchiklar bilan ishlaydi",
        "wrong": ["Tugmalar va chegaraviy o'chirgichlar kabi diskret signal beruvchi oddiy qurilmalar bilan ulanadi", "Elektr tarmog'idagi mantiqiy 'nol' va 'bir' holatlarini aniqlaydigan barcha turdagi raqamli sensorlar", "Tarmoq orqali keladigan kodlangan ma'lumotlarni qabul qiladigan murakkab aloqa qurilmalari"]
    },
    {
        "question": "'Proximity Sensor' (yaqinlik datchigi) asosan nima uchun ishlatiladi?",
        "correct": "Ob'ekt bilan bevosita mexanik aloqa qilmasdan uning mavjudligini masofadan aniqlash uchun",
        "wrong": ["Suyuqlik darajasini va uning tarkibidagi kimyoviy elementlar miqdorini aniqlashni bajaradi", "Ob'ektning og'irlik vaznini o'lchaydi va bu haqda kontrollerga analog signal ko'rinishida ma'lumot beradi", "Ma'lumotlarni tarmoq orqali shifrlash va xavfsiz uzatish jarayonini ta'minlash uchun ishlatiladi"]
    },
    {
        "question": "'RTD' (Resistance Temperature Detector) datchigi qanday ishlaydi?",
        "correct": "Harorat o'zgarishi bilan datchikning elektr qarshiligi o'zgaradi va bu analog qiymat sifatida o'lchanadi",
        "wrong": ["Mantiqiy 'nol' va 'bir' signallarini yuboradi va xona harorati me'yorda ekanligini bildiradi", "Yorug'lik nurlarini yuborish orqali ob'ekt haroratini masofadan turib o'lchash imkoniyatini beradi", "Elektr motorlarining aylanish tezligini o'zgartirish orqali ularni qizib ketishdan himoya qilishni bajaradi"]
    },
    {
        "question": "'Ladder Logic'da 'Rung' (zanjir qatori) nima?",
        "correct": "Diagrammadagi gorizontal chiziq bo'lib, unda kirish elementlari va chiqish g'altagi joylashgan",
        "wrong": ["Operator tomonidan kiritiladigan barcha o'zgaruvchilar va tavsiflari yozilgan vertikal ustun", "Loyiha uchun kerakli bo'lgan datchiklar ro'yxati va ularning o'rnatilish joylari ko'rsatilgan chizma", "Dastur kodini tarmoq orqali boshqa kontrollerrlarga uzatishda ishlatiladigan maxsus ulanish"]
    },
    {
        "question": "'Subroutine' (quyi dastur) nima uchun ishlatiladi?",
        "correct": "Asosiy dasturning hajmini kamaytirish va ko'p takrorlanadigan amallarni alohida blokda yozish uchun",
        "wrong": ["Datchiklarning ish unumdorligini hisoblash va bu haqda operatorga grafikli hisobot berish", "Tizimni zarur bo'lgan elektr quvvati bilan ta'minlash va akkumulyatorlarni avtomatik zaryadlash", "Dastur kodini tarmoq orqali uzatish tezligini oshirish va xatolarni kamaytirish uchun vosita"]
    },
    {
        "question": "'Inverter' (chastota o'zgartirgich) sanoatda nima uchun ishlatiladi?",
        "correct": "Elektr motorlarining aylanish tezligini chastotani o'zgartirish orqali silliq boshqarish uchun",
        "wrong": ["Datchiklardan keladigan analog signallarni raqamli ko'rinishga o'tkazish jarayonidagi vosita", "Tizimni zarur bo'lgan elektr quvvati bilan ta'minlash va akkumulyatorlarni avtomatik zaryadlash", "Dastur kodini tahrirlash va xatoliklarni aniqlash uchun ishlatiladigan muhandislik klaviaturasi"]
    },
    {
        "question": "'Servo Motor' oddiy asinxron motordan nimasi bilan farq qiladi?",
        "correct": "Valning holatini (pozitsiyasini) va tezligini juda yuqori aniqlikda boshqarish imkoniyati bor",
        "wrong": ["Yuqori kuchlanishli tarmoqlarda ishlaydi va u elektr energiyasini juda ko'p miqdorda iste'mol qiladi", "Hech qanday datchiklar va teskari aloqa tizimlarisiz ishlaydi hamda bitta yo'nalishda aylanadi", "Kichik o'yinchoqlar va maishiy texnikalarni boshqarish uchun mo'ljallangan past quvvatli motor"]
    },
    {
        "question": "'Status Byte' (holat bayti) nimani ko'rsatadi?",
        "correct": "Muayyan modul yoki qurilmaning joriy ish holati va undagi nosozliklar haqidagi ma'lumotni",
        "wrong": ["Tizimni dasturlash va sozlash uchun ishlatiladigan maxsus port nomini va parametrlarini", "Loyiha uchun kerakli bo'lgan barcha apparat vositalarining ro'yxatini va ularning narxini", "Tizimdagi barcha datchiklarning sezgirlik darajasini masofadan turib sozlash va muvofiqlashtirish"]
    },
    {
        "question": "'Organization Block' (OB1) Siemens PLCda nima uchun ishlatiladi?",
        "correct": "Asosiy dastur sikli shu yerda bajariladi va qolgan barcha bloklar shu yerda chaqiriladi",
        "wrong": ["Datchiklarning ish unumdorligini hisoblash va bu haqda operatorga hisobot berish", "Tizimni zarur bo'lgan elektr quvvati bilan ta'minlash va akkumulyatorlarni avtomatik zaryadlash", "Dastur kodini tarmoq orqali boshqa kontrollerrlarga uzatishda ishlatiladigan maxsus port"]
    },
    {
        "question": "PLCda 'Retentive Memory' (saqlanib qoluvchi xotira) nima?",
        "correct": "Elektr quvvati o'chganda ham o'zgaruvchilarning oxirgi qiymatlarini saqlab qoladigan soha",
        "wrong": ["Dastur kodi yoziladigan va foydalanuvchi tomonidan o'zgartirib bo'lmaydigan xotira", "Tizimda har safar xatolik yuz berganda barcha ma'lumotlarni avtomatik tarzda o'chiradigan", "Datchiklardan keladigan analog signallarni raqamli ko'rinishda saqlash uchun mo'ljallangan"]
    },
]

if not BOT_TOKEN:
    raise SystemExit("❌ BOT_TOKEN .env faylida topilmadi! .env fayliga BOT_TOKEN=... yozing.")

QUESTIONS_PER_QUIZ = 30
ANSWERING = 1

def get_user_data(context):
    for k, v in {'questions': [], 'current': 0, 'score': 0, 'answers': []}.items():
        context.user_data.setdefault(k, v)
    return context.user_data

def prepare_quiz(context):
    ud = context.user_data
    ud['questions'] = random.sample(QUESTIONS_DATA, min(QUESTIONS_PER_QUIZ, len(QUESTIONS_DATA)))
    ud['current'] = ud['score'] = 0
    ud['answers'] = []

def build_question_keyboard(qd, q_index):
    opts = [qd['correct']] + qd['wrong']
    random.shuffle(opts)
    kb = []
    for i, o in enumerate(opts):
        c = o == qd['correct']
        kb.append([InlineKeyboardButton(
            f"{'ABCD'[i]}) {o[:50]}{'...' if len(o) > 50 else ''}",
            callback_data=f"ans_{q_index}_{'c' if c else 'w'}_{i}"
        )])
    return kb, opts

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    kb = [[InlineKeyboardButton("🚀 Testni boshlash", callback_data="start_quiz")]]
    await update.message.reply_text(
        f"👋 Salom, {update.effective_user.first_name}!\n\n"
        f"🤖 *PLC va Avtomatika Quiz Boti*\n\n"
        f"📝 Har safar *{QUESTIONS_PER_QUIZ} ta tasodifiy savol*.\n"
        f"✅ Har biriga bitta to'g'ri javob.\n"
        f"📊 Oxirida natija ko'rsatiladi.\n\n"
        f"Tayyor bo'lsangiz bosing!",
        parse_mode='Markdown', reply_markup=InlineKeyboardMarkup(kb))
    return ANSWERING

async def show_question(update: Update, context: ContextTypes.DEFAULT_TYPE):
    d = get_user_data(context)
    if d['current'] >= len(d['questions']):
        await show_results(update, context)
        return ANSWERING
    q = d['questions'][d['current']]
    kb, opts = build_question_keyboard(q, d['current'])
    d['answers'].append({'question': q['question'], 'correct': q['correct'],
                         'options': opts, 'user_answer': None})
    t = f"📋 Savol {d['current']+1}/{len(d['questions'])} | ✅ {d['score']} | ❌ {d['current']-d['score']}\n\n❓ *{q['question']}*"
    msg = update.callback_query or update.message
    try:
        await (update.callback_query.edit_message_text if update.callback_query else update.message.reply_text)(
            t, parse_mode='Markdown', reply_markup=InlineKeyboardMarkup(kb))
    except:
        await update.callback_query.message.reply_text(t, parse_mode='Markdown', reply_markup=InlineKeyboardMarkup(kb))
    return ANSWERING

async def handle_answer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    if q.data in ("start_quiz", "restart"):
        prepare_quiz(context)
        return await show_question(update, context)
    if q.data == "show_answers":
        return await show_all_answers(update, context)
    parts = q.data.split('_')
    if parts[0] == 'ans' and len(parts) >= 4:
        idx = int(parts[1])
        correct = parts[2] == 'c'
        opt_i = int(parts[3])
        d = get_user_data(context)
        if idx != d['current']:
            return ANSWERING
        if d['answers']:
            d['answers'][d['current']].update(user_answer=d['answers'][d['current']]['options'][opt_i], is_correct=correct)
        if correct:
            d['score'] += 1
        fb = "✅ To'g'ri!" if correct else f"❌ Noto'g'ri!\n✅ To'g'ri javob: _{d['questions'][d['current']]['correct']}_"
        d['current'] += 1
        nb = "➡️ Keyingi savol" if d['current'] < len(d['questions']) else "📊 Natijani ko'rish"
        try:
            await q.edit_message_text(f"{fb}\n\nSavol {idx+1}/{len(d['questions'])}", parse_mode='Markdown',
                                      reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton(nb, callback_data="nq")]]))
        except Exception as e:
            logger.error(f"Edit error: {e}")
    elif q.data == "nq":
        return await show_question(update, context)
    return ANSWERING

async def show_results(update: Update, context: ContextTypes.DEFAULT_TYPE):
    d = get_user_data(context)
    pct = (d['score'] / len(d['questions']) * 100) if d['questions'] else 0
    if pct >= 90: em, gr = "🏆", "A'lo"
    elif pct >= 75: em, gr = "🥈", "Yaxshi"
    elif pct >= 60: em, gr = "🥉", "Qoniqarli"
    else: em, gr = "📚", "Ko'proq o'qish kerak"
    t = f"{em} *Quiz tugadi!*\n\n✅ To'g'ri: *{d['score']}/{len(d['questions'])}*\n📈 {pct:.1f}%\n🎯 *{gr}*"
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton("📋 Javoblarni ko'rish", callback_data="show_answers")],
        [InlineKeyboardButton("🔄 Qayta boshlash", callback_data="restart")]])
    try:
        await update.callback_query.edit_message_text(t, parse_mode='Markdown', reply_markup=kb)
    except:
        await update.callback_query.message.reply_text(t, parse_mode='Markdown', reply_markup=kb)

async def show_all_answers(update: Update, context: ContextTypes.DEFAULT_TYPE):
    answers = get_user_data(context).get('answers', [])
    if not answers:
        await update.callback_query.answer("Ma'lumot topilmadi")
        return ANSWERING
    parts, n = [], 0
    for i, a in enumerate(answers):
        e = f"{'✅' if a.get('is_correct') else '❌'} *{i+1}. {a['question']}*\n📌 To'g'ri: _{a['correct']}_"
        if not a.get('is_correct'):
            e += f"\nSiz: _{a.get('user_answer', 'Javob berilmadi')}_"
        e += "\n"
        if len('\n'.join(parts)) + len(e) > 3500:
            await update.callback_query.message.reply_text(
                (f"📋 *Javoblar ({len(answers)} ta):*\n\n" if n == 0 else "") + '\n'.join(parts),
                parse_mode='Markdown')
            parts, n = [], n + 1
        parts.append(e)
    if parts:
        await update.callback_query.message.reply_text(
            (f"📋 *Javoblar ({len(answers)} ta):*\n\n" if n == 0 else "") + '\n'.join(parts),
            parse_mode='Markdown',
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔄 Qayta boshlash", callback_data="restart")]]))
    return ANSWERING

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "ℹ️ *PLC Quiz Bot*\n\n"
        "/start - Boshlash\n/help - Yordam\n\n"
        "Har testda 30 ta tasodifiy savol.",
        parse_mode='Markdown')

def main():
    app = (Application.builder().token(BOT_TOKEN)
           .read_timeout(15).write_timeout(15).connect_timeout(10).pool_timeout(10)
           .concurrent_updates(True).build())
    app.add_handler(ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={ANSWERING: [CallbackQueryHandler(handle_answer)]},
        fallbacks=[CommandHandler("start", start), CommandHandler("help", help_command)],
        per_user=True, per_chat=True))
    app.add_handler(CommandHandler("help", help_command))
    print("✅ PLC Quiz Bot ishga tushdi...")
    app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main()
