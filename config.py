from getpass import getpass
import os
import psycopg
from psycopg.rows import dict_row

def db(ask=False):
    if ask and 'PGPASSWORD' not in os.environ:
        os.environ['PGPASSWORD'] = getpass('PostgreSQL parolası (ekranda görünmez): ')
    return psycopg.connect(
        host=os.getenv('PGHOST', '127.0.0.1'), port=os.getenv('PGPORT', '5432'),
        dbname=os.getenv('PGDATABASE', 'otodeger_tr'), user=os.getenv('PGUSER', 'postgres'),
        row_factory=dict_row, connect_timeout=5)
