import re
import logging
from proxy_client import ProxyClient

logger = logging.getLogger('BankServer')


class CommandParser:
    """Parsuje a vykonává bankovní příkazy dle protokolu (BC/AC/AD/AW/AB/AR/BA/BN)."""

    def __init__(self, repo, bank_ip: str, proxy_client: ProxyClient | None = None, proxy_port: int = 65525):
        self.repo = repo
        self.bank_ip = bank_ip
        self.proxy_client = proxy_client or ProxyClient()
        self.proxy_port = int(proxy_port)

        self._handlers = {
            'BC': self._cmd_bc,
            'AC': self._cmd_ac,
            'AB': self._cmd_ab,
            'AD': self._cmd_ad,
            'AW': self._cmd_aw,
            'AR': self._cmd_ar,
            'BA': self._cmd_ba,
            'BN': self._cmd_bn,
        }

    def parse(self, data: str, client_ip: str) -> str:
        """Přijme příkaz jako text (jedna řádka) a vrátí odpověď (také jedna řádka)."""
        try:
            command_line = (data or '').strip()
            if not command_line:
                return "ER Prázdný příkaz"

            parts = command_line.split()
            cmd = parts[0].upper()

            handler = self._handlers.get(cmd)
            if not handler:
                return f"ER Neznámý příkaz: {cmd}"

            return handler(parts, client_ip)

        except Exception as e:
            logger.exception(f"[PARSE] Neočekávaná chyba: {e}")
            return "ER Chyba v aplikaci, prosím zkuste to později."

    def _cmd_bc(self, parts, client_ip: str) -> str:
        if len(parts) != 1:
            return "ER BC - špatný počet parametrů"
        return f"BC {self.bank_ip}"

    def _cmd_ac(self, parts, client_ip: str) -> str:
        if len(parts) != 1:
            return "ER AC - špatný počet parametrů"

        account_num = self.repo.create_account()
        if account_num:
            logger.info(f"[AC] Vytvořen účet {account_num} pro {client_ip}")
            return f"AC {account_num}/{self.bank_ip}"
        return "ER Nelze vytvořit nový účet (možný limit)"

    def _cmd_bn(self, parts, client_ip: str) -> str:
        if len(parts) != 1:
            return "ER BN - špatný počet parametrů"
        count = self.repo.clients_count()
        logger.info(f"[BN] Počet klientů: {count}")
        return f"BN {count}"

    def _cmd_ba(self, parts, client_ip: str) -> str:
        if len(parts) != 1:
            return "ER BA - špatný počet parametrů"
        total = self.repo.total_amount()
        logger.info(f"[BA] Celková suma v bance: {total}")
        return f"BA {total}"

    def _cmd_ab(self, parts, client_ip: str) -> str:
        if len(parts) != 2:
            return "ER AB - špatný počet parametrů"
        return self._handle_ab(parts[1])

    def _cmd_ad(self, parts, client_ip: str) -> str:
        if len(parts) != 3:
            return "ER AD - špatný počet parametrů"
        return self._handle_ad(parts[1], parts[2], client_ip)

    def _cmd_aw(self, parts, client_ip: str) -> str:
        if len(parts) != 3:
            return "ER AW - špatný počet parametrů"
        return self._handle_aw(parts[1], parts[2], client_ip)

    def _cmd_ar(self, parts, client_ip: str) -> str:
        if len(parts) != 2:
            return "ER AR - špatný počet parametrů"
        return self._handle_ar(parts[1])

    def _parse_account_ip(self, account_ip_str: str):
        """Parsuje 'account_number/ip_address' -> (account_num:int, ip:str) nebo (None, None)."""
        if '/' not in account_ip_str:
            return None, None

        a, ip = account_ip_str.split('/', 1)

        try:
            account_num = int(a)
        except ValueError:
            return None, None

        if not (10000 <= account_num <= 99999):
            return None, None

        if not self._is_valid_ip(ip):
            return None, None

        return account_num, ip

    def _is_valid_ip(self, ip_str: str) -> bool:
        if not re.match(r'^(\d{1,3}\.){3}\d{1,3}$', ip_str or ''):
            return False
        try:
            return all(0 <= int(part) <= 255 for part in ip_str.split('.'))
        except Exception:
            return False

    def _parse_amount_positive(self, amount_str: str):
        """Částka pro AD/AW: > 0, max 2^63-1."""
        try:
            amount = int(amount_str)
        except ValueError:
            return None

        if amount <= 0:
            return None

        if amount > 9223372036854775807:
            return None

        return amount
    
    def _handle_ab(self, account_ip: str) -> str:
        account_num, target_ip = self._parse_account_ip(account_ip)
        if account_num is None:
            return "ER Formát čísla účtu není správný"

        if target_ip == self.bank_ip:
            balance = self.repo.get_balance(account_num)
            if balance is None:
                return "ER Účet neexistuje"
            logger.info(f"[AB] Zůstatek účtu {account_num}: {balance}")
            return f"AB {balance}"

        logger.info(f"[AB] PROXY -> {target_ip} pro účet {account_num}")
        return self.proxy_client.send_command(target_ip, f"AB {account_ip}", self.proxy_port)

    def _handle_ad(self, account_ip: str, amount_str: str, client_ip: str) -> str:
        account_num, target_ip = self._parse_account_ip(account_ip)
        if account_num is None:
            return "ER Formát čísla účtu není správný"

        amount = self._parse_amount_positive(amount_str)
        if amount is None:
            return "ER Částka není ve správném formátu"

        if target_ip == self.bank_ip:
            ok = self.repo.deposit(account_num, amount, client_ip)
            if ok:
                logger.info(f"[AD] Vklad {amount} na účet {account_num}")
                return "AD"
            return "ER Účet neexistuje"

        logger.info(f"[AD] PROXY -> {target_ip} vklad {amount} na účet {account_num}")
        return self.proxy_client.send_command(target_ip, f"AD {account_ip} {amount}", self.proxy_port)

    def _handle_aw(self, account_ip: str, amount_str: str, client_ip: str) -> str:
        account_num, target_ip = self._parse_account_ip(account_ip)
        if account_num is None:
            return "ER Formát čísla účtu není správný"

        amount = self._parse_amount_positive(amount_str)
        if amount is None:
            return "ER Částka není ve správném formátu"

        if target_ip == self.bank_ip:
            if not self.repo.account_exists(account_num):
                return "ER Účet neexistuje"

            ok = self.repo.withdraw(account_num, amount, client_ip)
            if ok:
                logger.info(f"[AW] Výběr {amount} z účtu {account_num}")
                return "AW"
            return "ER Není dostatek finančních prostředků"

        logger.info(f"[AW] PROXY -> {target_ip} výběr {amount} z účtu {account_num}")
        return self.proxy_client.send_command(target_ip, f"AW {account_ip} {amount}", self.proxy_port)

    def _handle_ar(self, account_ip: str) -> str:
        account_num, target_ip = self._parse_account_ip(account_ip)
        if account_num is None:
            return "ER Formát čísla účtu není správný"

        if target_ip == self.bank_ip:
            balance = self.repo.get_balance(account_num)
            if balance is None:
                return "ER Účet neexistuje"
            if balance != 0:
                return "ER Nelze smazat bankovní účet na kterém jsou finance"

            if self.repo.delete_account(account_num):
                logger.info(f"[AR] Účet {account_num} smazán")
                return "AR"
            return "ER Nelze smazat účet"

        logger.info(f"[AR] PROXY -> {target_ip} smazání účtu {account_num}")
        return self.proxy_client.send_command(target_ip, f"AR {account_ip}", self.proxy_port)