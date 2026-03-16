from db import get_config

BANK_CFG = get_config('BANK')
BANK_CFG['bank_ip'] = BANK_CFG.get('bank_ip', '127.0.0.1')

def get_bank_config():
    return BANK_CFG
    