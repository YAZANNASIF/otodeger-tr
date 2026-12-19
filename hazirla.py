"""Veri kaynağını PostgreSQL'e aktar, SQL ile oku, modeli eğit ve kaydet."""
import argparse
from hashlib import sha256
from pathlib import Path
import pickle
import sys
import urllib.request
import uuid
import pandas as pd
from psycopg.types.json import Jsonb
from config import db
from model import train

SOURCE = 'https://raw.githubusercontent.com/masoudmaleki/used-car-temporal-ml/main/Aral%C4%B1k_2025.xlsx'
DIGEST = '99aa8018807a72082704047a72d93aca202c4e30126c62f1dec8e01d1ad8f77b'
ROOT = Path(__file__).resolve().parent

def getir(path):
    path.parent.mkdir(parents=True,exist_ok=True)
    if not path.exists():
        with urllib.request.urlopen(SOURCE, timeout=60) as r:
            content = r.read(20_000_000)
        if sha256(content).hexdigest() != DIGEST:
            raise ValueError('Kaynak dosyasının SHA-256 özeti eşleşmedi.')
        path.write_bytes(content)
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError('Dosya yayımlanan veri kümesi ile eşleşmiyor.')
    return path

def temizle(path):
    d = pd.read_excel(path,usecols=['id','marka','seri','model','yil','kilometre','vites_tipi','yakit_tipi','kasa_tipi','fiyat'])
    d = d.rename(columns={'id':'ilan_id','vites_tipi':'vites','yakit_tipi':'yakit','kasa_tipi':'kasa'})
    raw = len(d)
    categories = ['marka','seri','model','yakit','vites','kasa']
    for col in categories:
        d[col] = d[col].astype('string').str.replace(r'\s+',' ',regex=True).str.strip().replace('',pd.NA)
    for col in ['ilan_id','yil','kilometre','fiyat']:
        d[col] = pd.to_numeric(d[col],errors='coerce')
    d = d.dropna()
    # Negatif / aşırı değerler ile otomobil dışı taşıtlar dışarıda bırakılır.
    allowed = {'sedan','hatchback/3','hatchback/5','hatchback','station wagon','coupe','cabrio','roadster','suv','mpv','crossover','pick-up','pickup','van','hatchback 3 kapı','hatchback 5 kapı','suv & crossover'}
    d = d[d['kasa'].str.casefold().isin(allowed) & d['yil'].between(1985,2026) &
          d['kilometre'].between(0,600000) & d['fiyat'].between(50000,15000000)]
    fields = ['marka','seri','model','yil','kilometre','yakit','vites','kasa','fiyat']
    d = d.drop_duplicates('ilan_id').drop_duplicates(fields)
    for col in ['ilan_id','yil','kilometre']:
        d[col] = d[col].astype('int64')
    d = d[['ilan_id',*fields]]
    if len(d) < 1000:
        raise ValueError('Temiz veri sayısı beklenenden az.')
    return raw,d

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dosya',type=Path,default=ROOT/'data'/'Aralik_2025.xlsx')
    args=parser.parse_args()
    raw,d=temizle(getir(args.dosya))
    print(f'Kaynak: {raw} ilan. Temizlikten sonra: {len(d)} ilan.',flush=True)
    with db(ask=True) as conn:
        conn.execute((ROOT/'schema.sql').read_text(encoding='utf-8'))
        with conn.cursor() as cur:
            # Aynı kaynak tekrar çalıştırılırsa satırlar çoğalmaz.
            cur.execute('CREATE TEMP TABLE yeni_ilan ON COMMIT DROP AS SELECT * FROM otodeger.egitim_verisi WITH NO DATA')
            with cur.copy('COPY yeni_ilan (ilan_id,marka,seri,model,yil,kilometre,yakit,vites,kasa,fiyat) FROM STDIN') as copy:
                for row in d.itertuples(index=False,name=None):
                    copy.write_row(row)
            cur.execute('INSERT INTO otodeger.arac_tipi(marka,seri,model,yakit,vites,kasa) SELECT DISTINCT marka,seri,model,yakit,vites,kasa FROM yeni_ilan ON CONFLICT DO NOTHING')
            cur.execute('INSERT INTO otodeger.ilan (ilan_id,arac_id,yil,kilometre,fiyat) SELECT n.ilan_id,a.arac_id,n.yil,n.kilometre,n.fiyat FROM yeni_ilan n JOIN otodeger.arac_tipi a USING(marka,seri,model,yakit,vites,kasa) ON CONFLICT (ilan_id) DO NOTHING')
            cur.execute('ANALYZE otodeger.ilan')
            cur.execute('SELECT marka,seri,model,yil,kilometre,yakit,vites,kasa,fiyat FROM otodeger.egitim_verisi ORDER BY ilan_id')
            rows=cur.fetchall()
    print(f'Model için PostgreSQL üzerinden {len(rows)} satır okundu.',flush=True)
    reg,metrics=train(rows)
    metrics['ham_kayit']=raw
    mid='rf-'+uuid.uuid4().hex[:12]
    with db() as conn:
        conn.execute('INSERT INTO otodeger.model_calismasi (model_id,algoritma,olcumler,model_dosyasi) VALUES (%s,%s,%s,%s)',
                     (mid,'Random Forest',Jsonb(metrics),pickle.dumps(reg,protocol=5)))
    print(f'Model kaydedildi: {mid} | MAE: {metrics["mae"]:,.0f} TL | Temel MAE: {metrics["temel_mae"]:,.0f} TL',flush=True)

if __name__=='__main__':
    try: main()
    except Exception as exc:
        print(f'Hazırlık tamamlanamadı: {exc}',file=sys.stderr)
        raise SystemExit(1)
