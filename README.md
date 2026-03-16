# P2P Bankovní Systém - ESSENTIALS

Implementace P2P bankovního systému s PROXY funkcionalitou. Bankovní node komunikuje s ostatními bankami v síti přes TCP/IP a umožňuje mezibankovní transakce.

**Varianta:** ESSENTIALS (proxy komunikace pro cizí banky)  
**Dosažitelné známky:** 2, 3, 4, 5

---

## 🚀 Rychlý start

```bash
python main.py
```

Server naslouchá na portu **65525** (konfigurabilní v `config.ini`).

---

## 📡 Základní příkazy

```
BC                          # Bank code (vrátí IP)
AC                          # Create account
BN                          # Počet klientů
BA                          # Suma v bance
AB 10001/127.0.0.1         # Zůstatek
AD 10001/127.0.0.1 1000    # Vklad
AW 10001/127.0.0.1 500     # Výběr
AR 10001/127.0.0.1         # Smazání
```

---

## 🌐 Proxy komunikace (ESSENTIALS)

Když zadáš cizí IP, server se automaticky připojí na tu banku:

```
AB 55000/192.168.1.100
→ Váš server se připojí na 192.168.1.100 a vrátí zůstatek

AD 55000/192.168.1.100 1000
→ Vloží peníze na tu banku
```

---

## 📁 Struktura projektu

```
P2P_Project/
├── main.py              # Entry point
├── socket_server.py     # TCP server (threading)
├── command_parser.py    # Parser + proxy logika
├── account_repository.py # DAO + SQLite
├── proxy_client.py      # Proxy klient
├── logger_utils.py      # Logging
├── config.ini           # Konfigurace
├── data/bank.db        # SQLite (auto-vytvoří se)
├── documentation.txt    # Kompletní dokumentace
└── README.md            # Tento soubor
```

---

## ⚙️ Konfigurace

Soubor `config.ini`:

```ini
[BANK]
port = 65525            # Port (65525-65535)
timeout = 5             # Timeout pro klienty (sekund)
bank_ip = 127.0.0.1    # IP banky (0.0.0.0 = auto-detekce)
db_path = data/bank.db # Cesta k SQLite
log_level = DEBUG      # Úroveň logování
log_file = logs/bank.log
proxy_timeout = 5      # Timeout pro proxy
```

---

## 💾 Persistence

Data se ukládají v **SQLite** (`data/bank.db`):

- **Tabulka `accounts`** - bankovní účty (account_number, balance, created_at)
- **Tabulka `transactions`** - audit trail (account_number, tx_type, amount, client_ip)

Data **přeživují restart** aplikace.

---

## 📝 Logování

Logy: `logs/bank.log` + stdout

Formát: `[ČAS] | LEVEL | ZPRÁVA`

Příklady:
```
2026-01-26 14:23:45 | INFO | [SERVER] Naslouchám na 0.0.0.0:65525
2026-01-26 14:23:51 | INFO | [AC] Vytvořen účet č. 10001
2026-01-26 14:23:56 | INFO | [AB] PROXY odpověď: AB 2500
```

---

## 🏗️ Architektura

Vrstvená architektura:

```
main.py
  ↓
socket_server.py (TCP + threading)
  ↓
command_parser.py (parser + PROXY)
  ↓
account_repository.py (DAO + SQLite)
  ↓
data/bank.db (SQLite databáze)
```

---

## 🧪 Testování

```bash
# Terminal 1: Spustit server
python main.py

# Terminal 2: Připojit se (telnet/PuTTy)
telnet 127.0.0.1 65525

# Poslat příkazy:
BC
AC
AD 10001/127.0.0.1 1000
AB 10001/127.0.0.1
```

---

## 📚 Kompletní dokumentace

Detailní dokumentace s příklady, troubleshootingem a architekturou:  
**→ [documentation.txt](documentation.txt)**

---

## 🔗 Zdroje

**Oficiální dokumentace:**
- Python socket: https://docs.python.org/3/library/socket.html
- Python sqlite3: https://docs.python.org/3/library/sqlite3.html
- Python threading: https://docs.python.org/3/library/threading.html
- Python logging: https://docs.python.org/3/library/logging.html

**Znovu-použitý kód:**
- [BankomatThreads1/account.py](../BankomatThreads1/account.py) - Model transakcí
- [BankomatThreads1/main.py](../BankomatThreads1/main.py) - Threading pattern
- [DatabazePortfolio-D1/src/dao/base_dao.py](../DatabazePortfolio-D1/src/dao/base_dao.py) - DAO pattern

**AI asistence:** Žádný kód z ChatGPT či jiných AI nástrojů.

---

## ✅ Implementace

- ✅ Všech 8 příkazů (BC, AC, BN, BA, AB, AD, AW, AR)
- ✅ ESSENTIALS: Proxy komunikace
- ✅ Timeout hlídání (5s default)
- ✅ SQLite persistence
- ✅ Threading (paralelní klienti)
- ✅ Logovací systém
- ✅ Validace vstupů
- ✅ Error handling
- ✅ Znovu-použitý kód

---

**Verze:** 1.0 - ESSENTIALS s PROXY  
**Autor:** Dominik Pivoňka  
**Datum:** 26.1.2026
