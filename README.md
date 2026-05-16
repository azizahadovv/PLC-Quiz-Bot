# 🤖 PLC Quiz Telegram Bot

## O'rnatish va ishga tushirish

### 1-qadam: Bot token olish
1. Telegramda **@BotFather** ga yozing
2. `/newbot` buyrug'ini yuboring
3. Botingiz nomini kiriting (masalan: `PLC Quiz Bot`)
4. Username kiriting (masalan: `plc_quiz_bot`)
5. BotFather sizga token beradi: `123456789:ABCdef...`

### 2-qadam: Tokenni botga kiriting
`bot.py` faylini oching va quyidagi satrni toping:
```python
BOT_TOKEN = "YOUR_BOT_TOKEN_HERE"
```
O'sha joyga o'zingizning tokeningizni qo'ying:
```python
BOT_TOKEN = "123456789:ABCdefGHIjklMNOpqrSTUvwxYZ"
```

### 3-qadam: Kutubxonalarni o'rnatish
```bash
pip install -r requirements.txt
```

### 4-qadam: Botni ishga tushirish
```bash
python bot.py
```

---

## Bot imkoniyatlari

- ✅ **135 ta savol** ma'lumotlar bazasidan **30 ta tasodifiy** savol tanlanadi
- 🔀 Har safar savol va javob variantlari **aralashtirib** beriladi
- 📊 Test oxirida **ball va foiz** ko'rsatiladi
- 📋 **Barcha to'g'ri javoblar** ro'yxati ko'rsatiladi
- 🔄 **Qayta boshlash** imkoniyati mavjud
- 👤 Har foydalanuvchi **alohida** testga ega

## Bot buyruqlari

| Buyruq | Izoh |
|--------|------|
| `/start` | Botni boshlash |
| `/help` | Yordam ko'rsatish |

---

## Xatoliklar

**Agar bot ishlamasa:**
- Token to'g'ri kiritilganini tekshiring
- Internet bor-yo'qligini tekshiring
- `pip install python-telegram-bot==20.7` qayta ishlating

---

## Server da ishlatish (doim yoniq)

### Systemd service (Linux)
```bash
sudo nano /etc/systemd/system/plcquizbot.service
```
```ini
[Unit]
Description=PLC Quiz Telegram Bot
After=network.target

[Service]
User=ubuntu
WorkingDirectory=/path/to/quiz_bot
ExecStart=/usr/bin/python3 /path/to/quiz_bot/bot.py
Restart=always

[Install]
WantedBy=multi-user.target
```
```bash
sudo systemctl enable plcquizbot
sudo systemctl start plcquizbot
```
