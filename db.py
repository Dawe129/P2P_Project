import configparser


def get_config(section='BANK'):
    """Načte config.ini (deprecated)"""
    config = configparser.ConfigParser()
    config.read('config.ini')
    return dict(config[section])
