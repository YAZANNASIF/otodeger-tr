import unittest
from config import db
from app import app

class UcUcaTesti(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        app.testing=True
        cls.client=app.test_client()
        with db() as conn:
            cls.arac=conn.execute("""
                SELECT arac_id, min(yil) AS yil FROM otodeger.ilan
                GROUP BY arac_id ORDER BY count(*) DESC LIMIT 1
            """).fetchone()

    def test_ana_sayfa_ve_katalog(self):
        page=self.client.get('/')
        self.assertEqual(page.status_code,200)
        self.assertIn('OtoDeğer TR',page.get_data(as_text=True))
        self.assertIn('52.051',page.get_data(as_text=True))
        y=self.client.get('/arac-yillari/'+str(self.arac['arac_id']))
        self.assertIn(self.arac['yil'],y.json['yillar'])

    def test_tahmin_kaydi_ve_tekrar_okuma(self):
        r=self.client.post('/tahmin',data=dict(arac_id=self.arac['arac_id'],yil=self.arac['yil'],kilometre=100000))
        self.assertEqual(r.status_code,303)
        self.assertIn('tahmin=',r.location)
        self.assertIn('PostgreSQL’e kaydedildi',self.client.get(r.location).get_data(as_text=True))
        with db() as conn:
            saved=conn.execute('SELECT tahmini_fiyat,kilometre,model_id FROM otodeger.tahmin ORDER BY tahmin_id DESC LIMIT 1').fetchone()
        self.assertEqual(saved['kilometre'],100000)
        self.assertGreater(saved['tahmini_fiyat'],0)
        self.assertTrue(saved['model_id'].startswith('rf-'))

    def test_gecersiz_form_yazmaz(self):
        with db() as conn:
            before=conn.execute('SELECT count(*) AS n FROM otodeger.tahmin').fetchone()['n']
        r=self.client.post('/tahmin',data=dict(arac_id=self.arac['arac_id'],yil=2500,kilometre=-10))
        self.assertIn('uyari=1',r.location)
        with db() as conn:
            after=conn.execute('SELECT count(*) AS n FROM otodeger.tahmin').fetchone()['n']
        self.assertEqual(before,after)

if __name__=='__main__':
    unittest.main()
