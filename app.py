from functools import lru_cache
import pickle
import pandas as pd
from flask import Flask, render_template, request, redirect, url_for, abort
from psycopg import Error as DatabaseError
from config import db
from model import FEATURES

app=Flask(__name__)
app.config['MAX_CONTENT_LENGTH']=8192

@app.template_filter('sayi')
def sayi(value):
    return f'{value:,.0f}'.replace(',','.')

@app.template_filter('yuzde')
def yuzde(value):
    return f'{value:.1f}'.replace('.',',')

@app.after_request
def security(response):
    response.headers['X-Content-Type-Options']='nosniff'
    response.headers['Referrer-Policy']='no-referrer'
    response.headers['Cache-Control']='no-store'
    return response

@lru_cache(maxsize=2)
def load_model(mid, payload):
    # Yalnızca uygulamanın kendi hazırlama betiğinin yazdığı veritabanı kullanılır.
    # Kullanıcının yüklediği pickle dosyaları kabul edilmez.
    return pickle.loads(bytes(payload))

def context(conn):
    run=conn.execute('SELECT model_id,algoritma,olcumler FROM otodeger.model_calismasi ORDER BY olusturulma DESC,model_id DESC LIMIT 1').fetchone()
    catalog=conn.execute('''
        SELECT a.arac_id,a.marka,a.seri,a.model,a.yakit,a.vites,a.kasa,
        min(i.yil) AS min_yil,max(i.yil) AS max_yil,count(*) AS adet
        FROM otodeger.arac_tipi a JOIN otodeger.ilan i USING(arac_id)
        GROUP BY a.arac_id ORDER BY a.marka,a.seri,a.model,a.yakit,a.vites,a.kasa
    ''').fetchall()
    latest=conn.execute('''
        SELECT tahmin_id,marka,seri,yil,kilometre,tahmini_fiyat,
        to_char(olusturulma AT TIME ZONE 'Europe/Istanbul','DD.MM.YYYY HH24:MI') AS zaman
        FROM otodeger.tahmin ORDER BY tahmin_id DESC LIMIT 12
    ''').fetchall()
    return run,catalog,latest

@app.get('/')
def home():
    with db() as conn:
        run,catalog,latest=context(conn)
        selected=None
        record_id=request.args.get('tahmin',type=int)
        if record_id is not None:
            selected=conn.execute('SELECT * FROM otodeger.tahmin WHERE tahmin_id=%s',(record_id,)).fetchone()
        comps=None
        if selected:
            comps=conn.execute('''
            SELECT count(*) AS adet, percentile_cont(.5) WITHIN GROUP(ORDER BY i.fiyat) AS medyan
            FROM otodeger.ilan i JOIN otodeger.arac_tipi a USING(arac_id)
            WHERE a.marka=%(marka)s AND a.seri=%(seri)s AND a.model=%(model)s
              AND a.yakit=%(yakit)s AND a.vites=%(vites)s AND a.kasa=%(kasa)s
              AND i.yil BETWEEN %(yil)s-1 AND %(yil)s+1
              AND i.kilometre BETWEEN %(kilometre)s-30000 AND %(kilometre)s+30000
            ''',selected).fetchone()
    return render_template('index.html',run=run,catalog=catalog,latest=latest,
                           selected=selected,comps=comps,error=request.args.get('uyari')=='1')

@app.post('/tahmin')
def predict():
    def bad():
        return redirect(url_for('home',uyari='1',_anchor='hesapla'),code=303)
    try:
        aid=int(request.form['arac_id'])
        yil=int(request.form['yil'])
        km=int(request.form['kilometre'])
        if not (0<aid<2**63 and 1985<=yil<=2026 and 0<=km<=600000):
            return bad()
    except (ValueError,KeyError):
        return bad()
    with db() as conn:
        features=conn.execute('''
        SELECT a.marka,a.seri,a.model,a.yakit,a.vites,a.kasa
        FROM otodeger.arac_tipi a WHERE a.arac_id=%s AND EXISTS (
          SELECT 1 FROM otodeger.ilan i WHERE i.arac_id=a.arac_id AND i.yil=%s
        )''',(aid,yil)).fetchone()
        run=conn.execute('SELECT model_id,model_dosyasi FROM otodeger.model_calismasi ORDER BY olusturulma DESC,model_id DESC LIMIT 1').fetchone()
        if not features or not run:
            return bad()
        features.update(yil=yil,kilometre=km)
        reg=load_model(run['model_id'],bytes(run['model_dosyasi']))
        amount=round(float(reg.predict(pd.DataFrame([features],columns=FEATURES))[0]),2)
        rid=conn.execute('''
        INSERT INTO otodeger.tahmin (model_id,marka,seri,model,yil,kilometre,yakit,vites,kasa,tahmini_fiyat)
        VALUES (%(model_id)s,%(marka)s,%(seri)s,%(model)s,%(yil)s,%(kilometre)s,%(yakit)s,%(vites)s,%(kasa)s,%(tahmini_fiyat)s)
        RETURNING tahmin_id
        ''',dict(features,model_id=run['model_id'],tahmini_fiyat=amount)).fetchone()['tahmin_id']
    return redirect(url_for('home',tahmin=rid,_anchor='sonuc'),code=303)

@app.get('/arac-yillari/<int:arac_id>')
def years(arac_id):
    if not 0 < arac_id < 2**63:
        abort(404)
    with db() as conn:
        rows=conn.execute('SELECT DISTINCT yil FROM otodeger.ilan WHERE arac_id=%s ORDER BY yil DESC',(arac_id,)).fetchall()
    return {'yillar':[r['yil'] for r in rows]}

@app.errorhandler(DatabaseError)
def db_error(exc):
    app.logger.error('PostgreSQL sorgusu tamamlanamadı (%s)',type(exc).__name__)
    return render_template('error.html'),503
