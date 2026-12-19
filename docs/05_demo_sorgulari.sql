-- pgAdmin: otodeger_tr veritabanındaki Query Tool içinde çalıştırın.
SELECT count(*) AS temiz_ilan FROM otodeger.ilan;
SELECT count(*) AS arac_tipi FROM otodeger.arac_tipi;
SELECT model_id, algoritma, olcumler->>'mae' AS mae_try,
       olcumler->>'temel_mae' AS temel_mae_try
FROM otodeger.model_calismasi ORDER BY olusturulma DESC LIMIT 1;
SELECT tahmin_id, model_id, marka, seri, yil, kilometre, tahmini_fiyat
FROM otodeger.tahmin ORDER BY tahmin_id DESC LIMIT 5;

-- Filtreli JOIN için sorgu planı: indeks/bitmap ve sıralı taramayı karşılaştırın.
-- EXPLAIN ANALYZE bir SELECT çalıştırır; kalıcı veri değişikliği yapmaz.
EXPLAIN (ANALYZE, BUFFERS)
SELECT i.yil, i.kilometre, i.fiyat
FROM otodeger.ilan i JOIN otodeger.arac_tipi a USING (arac_id)
WHERE a.marka='Renault' AND a.seri='Clio' AND i.yil=2020;

BEGIN;
SET LOCAL enable_indexscan=off;
SET LOCAL enable_indexonlyscan=off;
SET LOCAL enable_bitmapscan=off;
EXPLAIN (ANALYZE, BUFFERS)
SELECT i.yil, i.kilometre, i.fiyat
FROM otodeger.ilan i JOIN otodeger.arac_tipi a USING (arac_id)
WHERE a.marka='Renault' AND a.seri='Clio' AND i.yil=2020;
ROLLBACK;
