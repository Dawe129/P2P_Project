import logging
import os
from datetime import datetime


class BankLogger:
    _instance = None
    
    def __new__(cls, log_file='logs/bank.log', log_level=logging.DEBUG):
        if cls._instance is None:
            cls._instance = super(BankLogger, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self, log_file='logs/bank.log', log_level=logging.DEBUG):
        if self._initialized:
            return
        
        self._initialized = True
        
        os.makedirs(os.path.dirname(log_file) or '.', exist_ok=True)
        
        self.logger = logging.getLogger('BankServer')
        self.logger.setLevel(log_level)

        handler = logging.FileHandler(log_file)
        handler.setLevel(log_level)

        formatter = logging.Formatter(
            '%(asctime)s | %(levelname)-8s | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        handler.setFormatter(formatter)

        if not self.logger.handlers:
            self.logger.addHandler(handler)

            console_handler = logging.StreamHandler()
            console_handler.setFormatter(formatter)
            self.logger.addHandler(console_handler)
    
    def info(self, msg):
        """Standardní zpráva"""
        self.logger.info(msg)
    
    def debug(self, msg):
        """Debug zpráva"""
        self.logger.debug(msg)
    
    def warning(self, msg):
        """Varování"""
        self.logger.warning(msg)
    
    def error(self, msg):
        """Chyba"""
        self.logger.error(msg)
    
    def command(self, client_ip, command, response):
        """Zaloguj příkaz a odpověď"""
        cmd_code = command.split()[0] if command else 'UNKNOWN'
        self.info(f"[CMD] Client={client_ip} | Input={command} | Response={response}")
    
    def transaction(self, client_ip, account, amount, tx_type):
        """Zaloguj transakci"""
        self.info(f"[TX] Client={client_ip} | Account={account} | Type={tx_type} | Amount={amount}")
    
    def network_call(self, client_ip, target_ip, command, result):
        """Zaloguj síťové volání (proxy)"""
        self.info(f"[PROXY] Client={client_ip} -> Target={target_ip} | Cmd={command} | Result={result}")


_logger = None

def get_logger(log_file='logs/bank.log', log_level=logging.DEBUG):
    """Vrátí singleton instanci loggeru"""
    global _logger
    if _logger is None:
        _logger = BankLogger(log_file, log_level)
    return _logger
