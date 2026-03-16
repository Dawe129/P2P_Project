import sys
import signal
import configparser
import logging
import socket
from pathlib import Path

from socket_server import SocketServer
from command_parser import CommandParser
from account_repository import AccountRepository
from proxy_client import ProxyClient
from logger_utils import get_logger


def signal_handler(sig, frame):
    """Graceful shutdown na Ctrl+C"""
    print("\n[MAIN] Přerušeno uživatelem")
    sys.exit(0)


def load_config(config_file='config.ini'):
    """Načte konfiguraci z config.ini"""
    config = configparser.ConfigParser()
    config.read(config_file, encoding='utf-8')
    return dict(config['BANK'])


def get_local_ip():
    """Automaticky detekuje lokální IP adresu"""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "127.0.0.1"


def main():
    """Hlavní funkce"""
    print("=" * 60)
    print("P2P BANKOVNÍ SYSTÉM - ESSENTIALS")
    print("=" * 60)
    
    try:
        print("[MAIN] Načítám konfiguraci...")
        cfg = load_config()
        
        port = int(cfg.get('port', 65525))
        timeout = int(cfg.get('timeout', 5))
        bank_ip = cfg.get('bank_ip', '0.0.0.0')
        db_path = cfg.get('db_path', 'data/bank.db')
        log_file = cfg.get('log_file', 'logs/bank.log')
        proxy_timeout = int(cfg.get('proxy_timeout', 5))
        log_level_str = cfg.get('log_level', 'DEBUG')
        
        if bank_ip == '0.0.0.0':
            bank_ip = get_local_ip()
            print(f"[MAIN] Auto-detekce IP: {bank_ip}")
        
        log_level = getattr(logging, log_level_str.upper(), logging.DEBUG)
        
        print(f"[MAIN] Config:")
        print(f"       Port:              {port}")
        print(f"       Timeout:           {timeout}s")
        print(f"       Bank IP:           {bank_ip}")
        print(f"       Database:          {db_path}")
        print(f"       Log file:          {log_file}")
        print(f"       Log level:         {log_level_str}")
        
        print("[MAIN] Inicializuji logger...")
        logger = get_logger(log_file, log_level)
        logging.getLogger('BankServer').info("=" * 60)
        logging.getLogger('BankServer').info("BANKOVNÍ SYSTÉM SPUŠTĚN")
        logging.getLogger('BankServer').info("=" * 60)

        print("[MAIN] Inicializuji databázi...")
        repo = AccountRepository(db_path)

        print("[MAIN] Inicializuji proxy klient...")
        proxy_client = ProxyClient(timeout=proxy_timeout)

        print("[MAIN] Inicializuji command parser...")
        parser = CommandParser(repo, bank_ip, proxy_client, port)

        print("[MAIN] Inicializuji server...")
        server = SocketServer(
            host='0.0.0.0',
            port=port,
            timeout=timeout,
            command_handler=parser.parse
        )

        print("[MAIN] Server spouštím...")
        signal.signal(signal.SIGINT, signal_handler)

        server.run()
    
    except KeyboardInterrupt:
        print("\n[MAIN] Přerušeno")
        sys.exit(0)
    
    except Exception as e:
        print(f"[MAIN] ❌ CHYBA: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
