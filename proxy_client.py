import socket
import logging

logger = logging.getLogger('BankServer')


class ProxyClient:
    """Komunikuje s ostatními bankami v síti"""
    
    def __init__(self, timeout=5, default_port=65525):
        self.timeout = timeout
        self.default_port = default_port
    
    def send_command(self, target_ip, command, port=None):
        """
        Pošle příkaz cizí bance a vrátí odpověď.
        
        Args:
            target_ip (str): IP adresa cílové banky
            command (str): Příkaz k odeslání (bez newline)
            port (int): Port (default: 65525)
        
        Returns:
            str: Odpověď banky nebo "ER ..." v případě chyby
        """
        if port is None:
            port = self.default_port
        
        try:
            logger.debug(f"[PROXY] Připojuji se na {target_ip}:{port}")
            
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(self.timeout)

            try:
                sock.connect((target_ip, port))
            except socket.timeout:
                logger.warning(f"[PROXY] Timeout při připojování na {target_ip}:{port}")
                return "ER Cílová banka neodpovídá (timeout připojení)"
            except ConnectionRefusedError:
                logger.warning(f"[PROXY] Připojení odmítnuto: {target_ip}:{port}")
                return "ER Cílová banka neodpovídá (připojení odmítnuto)"
            except Exception as e:
                logger.error(f"[PROXY] Chyba připojení: {e}")
                return f"ER Chyba připojení: {str(e)}"

            logger.debug(f"[PROXY] Odesílám: {command}")
            sock.send((command + '\n').encode('utf-8'))

            try:
                response = sock.recv(1024).decode('utf-8').strip()
                logger.debug(f"[PROXY] Obdrženo: {response}")
                return response
            except socket.timeout:
                logger.warning(f"[PROXY] Timeout při čekání na odpověď od {target_ip}")
                return "ER Cílová banka neodpovídá (timeout odpovědi)"
            
        except Exception as e:
            logger.error(f"[PROXY] Neočekávaná chyba: {e}")
            return f"ER Neočekávaná chyba: {str(e)}"
        
        finally:
            try:
                sock.close()
            except:
                pass
    
    def is_bank_available(self, target_ip, port=None):
        """Zkontroluje, zda je banka dostupná (ping pomocí BC)"""
        if port is None:
            port = self.default_port
        
        try:
            response = self.send_command(target_ip, "BC", port)
            return not response.startswith("ER")
        except:
            return False
