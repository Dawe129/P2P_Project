# CHANGELOG

## Projekt: P2P Bankovní Node

### Autoři
- **David Pivoňka** – hlavní autor projektu, architektura, databáze, síťová komunikace  
- **Kryštof Málek** – paralelizace, refaktoring kódu, command parser, dokumentace  

---

## 2026-01-26

### 🔧 Redo README and documentation
**Autor:** David Pivoňka

- Kompletní přepracování README
- Aktualizace dokumentace k architektuře projektu
- Doplnění popisu spuštění aplikace a použití příkazů
- Zpřehlednění struktury projektu a jeho částí

---

### ⚙️ Fixed bugs, changed multiprocessing to threading
**Autor:** Kryštof Málek

- Odstranění chyb v původní implementaci paralelizace
- Nahrazení nevhodného `multiprocessing` řešení za `threading`
- Úprava serveru tak, aby správně obsluhoval více klientů paralelně
- Zajištění stabilního chování serveru při více připojeních

---

### 🚀 Added threading + better code formatting
**Autor:** Kryštof Málek

- Implementace worker poolu (pevný počet vláken)
- Oddělení přijímání klientů a jejich obsluhy
- Refaktoring kódu – odstranění dlouhých `if / elif` bloků
- Zlepšení čitelnosti a struktury tříd

---

## 2026-01-25

### ➕ Added command_parser.py
**Autor:** Kryštof Málek

- Vytvoření samostatné třídy pro zpracování příkazů (`BC`, `AC`, `AD`, `AW`, `AB`, `AR`, `BA`, `BN`)
- Oddělení aplikační logiky od síťové vrstvy
- Centralizované ověřování vstupů a formátování odpovědí
- Připraveno pro rozšíření (proxy, příkaz `RP`)

---

### 🔄 Added ESSENTIALS – proxy a SQLite
**Autor:** David Pivoňka

- Implementace proxy funkcionality pro příkazy `AD`, `AW`, `AB`
- Možnost přeposílání příkazů na jiné bankovní nody podle IP
- Napojení persistentního úložiště (SQLite)
- Zajištění, že data přežijí restart aplikace

---

## 2026-01-19 a dříve

### 🧱 Základ projektu a architektura
**Autor:** David Pivoňka

- Inicializace projektu
- Návrh architektury P2P bankovního systému
- Základní síťová komunikace přes TCP/IP
- První verze databázové vrstvy

---

## Shrnutí přínosu autorů

### Kryštof Málek
- Paralelizace serveru pomocí `threading`
- Worker pool architektura
- Command parser
- Refaktoring kódu
- Technická stabilita při více klientech

### David Pivoňka
- Celková architektura projektu
- Databázová vrstva (SQLite / MySQL)
- Proxy komunikace mezi bankami
- Dokumentace a README
