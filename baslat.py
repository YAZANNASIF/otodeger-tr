"""Yerel PostgreSQL veritabanını hazırlar ve tarayıcı arayüzünü başlatır."""
import argparse
from getpass import getpass
import os
from pathlib import Path
import subprocess
import sys
import threading
import webbrowser
import psycopg
from psycopg import sql
from config import db
from app import app

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--yeniden-egit',action='store_true',help='Aynı kaynak verisiyle yeni bir model sürümü oluştur.')
    p.add_argument('--port',type=int,default=5050)
    args=p.parse_args()
    os.environ.setdefault('PGDATABASE','otodeger_tr')
    if 'PGPASSWORD' not in os.environ:
        os.environ['PGPASSWORD']=getpass('PostgreSQL parolası (ekranda görünmez): ')
    name=os.environ['PGDATABASE']
    try:
        with db():
            pass
    except psycopg.Error:
        with psycopg.connect(host=os.getenv('PGHOST','127.0.0.1'),port=os.getenv('PGPORT','5432'),
                        dbname='postgres',user=os.getenv('PGUSER','postgres'),autocommit=True) as conn:
            if not conn.execute('SELECT 1 FROM pg_database WHERE datname=%s',(name,)).fetchone():
                conn.execute(sql.SQL('CREATE DATABASE {}').format(sql.Identifier(name)))
    with db() as conn:
        exists=conn.execute("SELECT to_regclass('otodeger.model_calismasi') AS tablo").fetchone()['tablo']
        ready=exists and conn.execute('SELECT 1 FROM otodeger.model_calismasi LIMIT 1').fetchone()
    if args.yeniden_egit or not ready:
        subprocess.run([sys.executable,str(Path(__file__).with_name('hazirla.py'))],check=True)
    url=f'http://127.0.0.1:{args.port}'
    print(f'OtoDeğer TR: {url}',flush=True)
    timer=threading.Timer(1,lambda:webbrowser.open(url))
    timer.daemon=True
    timer.start()
    app.run(host='127.0.0.1',port=args.port,debug=False)

if __name__=='__main__':
    try:
        main()
    except (psycopg.Error,subprocess.CalledProcessError) as exc:
        print(f'Başlatılamadı: {exc}',file=sys.stderr)
        raise SystemExit(1)
