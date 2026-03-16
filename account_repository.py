import sqlite3
import os
import logging

logger = logging.getLogger('BankServer')

class AccountRepository:
    """Spravuje bankovní účty v SQLite"""
    
    def __init__(self, db_path='data/bank.db'):
        self.db_path = db_path

        os.makedirs(os.path.dirname(db_path) or '.', exist_ok=True)
        
        self._init_schema()
    
    def _init_schema(self):
        """Vytvoří tabulky pokud neexistují"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS accounts (
                account_id INTEGER PRIMARY KEY AUTOINCREMENT,
                account_number INTEGER UNIQUE NOT NULL,
                balance INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                CHECK (account_number >= 10000 AND account_number <= 99999),
                CHECK (balance >= 0)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS transactions (
                tx_id INTEGER PRIMARY KEY AUTOINCREMENT,
                account_number INTEGER NOT NULL,
                tx_type TEXT NOT NULL,
                amount INTEGER NOT NULL,
                balance_before INTEGER,
                balance_after INTEGER,
                status TEXT,
                client_ip TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (account_number) REFERENCES accounts(account_number)
            )
        ''')
        
        conn.commit()
        conn.close()
        logger.debug(f"[DB] Schéma inicializováno: {self.db_path}")
    
    def create_account(self):
        """
        Vytvoří nový účet s auto-generovaným číslem.
        Číslo je v rozsahu 10000-99999.
        
        Returns:
            int: Číslo vytvořeného účtu, nebo None pokud selhalo
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('SELECT MAX(account_number) FROM accounts')
            result = cursor.fetchone()
            max_num = result[0] if result[0] else 9999
            
            new_account_num = max_num + 1
            
            if new_account_num > 99999:
                logger.warning(f"[AC] Dosažen limit účtů (99999)")
                return None
            
            cursor.execute(
                'INSERT INTO accounts (account_number, balance) VALUES (?, ?)',
                (new_account_num, 0)
            )
            conn.commit()
            
            logger.info(f"[AC] Vytvořen účet č. {new_account_num}")
            return new_account_num
        
        except sqlite3.IntegrityError as e:
            logger.error(f"[AC] Integrity error: {e}")
            return None
        
        finally:
            conn.close()
    
    def get_balance(self, account_number):
        """
        Vrátí zůstatek na účtu.
        
        Returns:
            int: Zůstatek, nebo None pokud účet neexistuje
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute(
            'SELECT balance FROM accounts WHERE account_number = ?',
            (account_number,)
        )
        result = cursor.fetchone()
        conn.close()
        
        return result[0] if result else None
    
    def deposit(self, account_number, amount, client_ip=None):
        """
        Vloží peníze na účet.
        
        Returns:
            bool: True pokud úspěšně, False pokud účet neexistuje
        """
        if amount <= 0:
            logger.warning(f"[AD] Negativní nebo nulový vklad: {amount}")
            return False
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('SELECT balance FROM accounts WHERE account_number = ?', (account_number,))
            result = cursor.fetchone()
            
            if not result:
                logger.warning(f"[AD] Účet neexistuje: {account_number}")
                conn.close()
                return False
            
            balance_before = result[0]
            
            cursor.execute(
                'UPDATE accounts SET balance = balance + ? WHERE account_number = ?',
                (amount, account_number)
            )
            
            balance_after = balance_before + amount
            cursor.execute(
                'INSERT INTO transactions (account_number, tx_type, amount, balance_before, balance_after, status, client_ip) VALUES (?, ?, ?, ?, ?, ?, ?)',
                (account_number, 'DEPOSIT', amount, balance_before, balance_after, 'SUCCESS', client_ip)
            )
            
            conn.commit()
            logger.info(f"[AD] Vklad: účet {account_number}, částka {amount}, nový zůstatek {balance_after}")
            return True
        
        except Exception as e:
            logger.error(f"[AD] Chyba: {e}")
            return False
        
        finally:
            conn.close()
    
    def withdraw(self, account_number, amount, client_ip=None):
        """
        Vybere peníze z účtu.
        
        Returns:
            bool: True pokud úspěšně, False pokud účet neexistuje nebo nemá dost peněz
        """
        if amount <= 0:
            logger.warning(f"[AW] Negativní nebo nulový výběr: {amount}")
            return False
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('SELECT balance FROM accounts WHERE account_number = ?', (account_number,))
            result = cursor.fetchone()
            
            if not result:
                logger.warning(f"[AW] Účet neexistuje: {account_number}")
                conn.close()
                return False
            
            balance_before = result[0]
            
            if balance_before < amount:
                logger.warning(f"[AW] Nedostatek prostředků: účet {account_number}, zůstatek {balance_before}, požadavek {amount}")
                return False
            
            cursor.execute(
                'UPDATE accounts SET balance = balance - ? WHERE account_number = ?',
                (amount, account_number)
            )
            
            balance_after = balance_before - amount
            cursor.execute(
                'INSERT INTO transactions (account_number, tx_type, amount, balance_before, balance_after, status, client_ip) VALUES (?, ?, ?, ?, ?, ?, ?)',
                (account_number, 'WITHDRAWAL', amount, balance_before, balance_after, 'SUCCESS', client_ip)
            )
            
            conn.commit()
            logger.info(f"[AW] Výběr: účet {account_number}, částka {amount}, nový zůstatek {balance_after}")
            return True
        
        except Exception as e:
            logger.error(f"[AW] Chyba: {e}")
            return False
        
        finally:
            conn.close()
    
    def delete_account(self, account_number):
        """
        Smaže účet POUZE pokud má zůstatek 0.
        
        Returns:
            bool: True pokud úspěšně smazán
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('SELECT balance FROM accounts WHERE account_number = ?', (account_number,))
            result = cursor.fetchone()
            
            if not result:
                logger.warning(f"[AR] Účet neexistuje: {account_number}")
                return False
            
            if result[0] != 0:
                logger.warning(f"[AR] Nelze smazat - zůstatek není 0: {account_number}")
                return False
            
            cursor.execute('DELETE FROM accounts WHERE account_number = ?', (account_number,))
            conn.commit()
            
            logger.info(f"[AR] Účet smazán: {account_number}")
            return True
        
        except Exception as e:
            logger.error(f"[AR] Chyba: {e}")
            return False
        
        finally:
            conn.close()
    
    def total_amount(self):
        """Vrátí součet všech peněz v bance"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT SUM(balance) FROM accounts')
        result = cursor.fetchone()
        conn.close()
        
        return result[0] if result[0] is not None else 0
    
    def clients_count(self):
        """Vrátí počet účtů (klientů) v bance"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT COUNT(*) FROM accounts')
        result = cursor.fetchone()
        conn.close()
        
        return result[0] if result else 0
    
    def account_exists(self, account_number):
        """Zkontroluje, zda účet existuje"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT 1 FROM accounts WHERE account_number = ?', (account_number,))
        result = cursor.fetchone()
        conn.close()
        
        return result is not None