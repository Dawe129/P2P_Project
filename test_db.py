from db import get_connection, execute_query, fetch_one, commit_close
from config import get_bank_config

print("MySQL config:", get_connection())
print("Bank config:", get_bank_config())

conn = get_connection()
cursor = execute_query(conn, 
    "INSERT IGNORE INTO accounts (account_number, bank_ip, balance) VALUES (%s, %s, 0)", 
    (10001, get_bank_config()['bank_ip']))
commit_close(conn, cursor)

conn = get_connection()
cursor = execute_query(conn, 
    "SELECT balance FROM accounts WHERE account_number=%s", 
    (10001,))
result = fetch_one(cursor)
commit_close(conn, cursor)

print("Účet 10001 balance:", result[0] if result else "Žádný účet")
