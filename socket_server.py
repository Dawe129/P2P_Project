import socket
import threading
import logging

logger = logging.getLogger('BankServer')

class SocketServer:
    """TCP server - paralelní obsluha klientů"""
    
    def __init__(self, host='0.0.0.0', port=65525, timeout=5, command_handler=None):
        self.host = host
        self.port = int(port)
        self.timeout = int(timeout)
        self.command_handler = command_handler
        self.running = True
        
        self.server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server.bind((self.host, self.port))
        self.server.listen(50)
        
        logger.info(f"[SERVER] Naslouchám na {self.host}:{self.port}")
    
    def client_handler(self, client_socket, client_address):
        client_ip = client_address[0]
        logger.info(f"[CLIENT] Připojen: {client_ip}")
        
        client_socket.settimeout(self.timeout)
        
        try:
            while True:
                try:
                    data = client_socket.recv(1024)
                    if not data:
                        break
                    
                    command = data.decode('utf-8').strip()
                    if not command:
                        continue
                    
                    if self.command_handler:
                        response = self.command_handler(command, client_ip)
                    else:
                        response = "ER Chyba serveru"
                    
                    client_socket.send((response + '\n').encode('utf-8'))
                
                except socket.timeout:
                    continue
                except Exception as e:
                    logger.error(f"[CLIENT] Chyba: {e}")
                    break
        
        finally:
            try:
                client_socket.close()
            except:
                pass
            logger.info(f"[CLIENT] Odpojeno: {client_ip}")
    
    def run(self):
        try:
            while self.running:
                try:
                    client_sock, addr = self.server.accept()
                    thread = threading.Thread(
                        target=self.client_handler,
                        args=(client_sock, addr),
                        daemon=True
                    )
                    thread.start()
                except KeyboardInterrupt:
                    break
        finally:
            self.shutdown()
    
    def shutdown(self):
        self.running = False
        try:
            self.server.close()
        except:
            pass
        logger.info("[SERVER] Vypnut")