CREATE SCHEMA IF NOT EXISTS otodeger;
CREATE TABLE IF NOT EXISTS otodeger.arac_tipi (
    arac_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    marka text NOT NULL, seri text NOT NULL, model text NOT NULL,
    yakit text NOT NULL, vites text NOT NULL, kasa text NOT NULL,
    UNIQUE (marka, seri, model, yakit, vites, kasa)
);
CREATE TABLE IF NOT EXISTS otodeger.ilan (
    ilan_id bigint PRIMARY KEY,
    arac_id bigint NOT NULL REFERENCES otodeger.arac_tipi(arac_id),
    yil smallint NOT NULL CHECK (yil BETWEEN 1985 AND 2026),
    kilometre integer NOT NULL CHECK (kilometre BETWEEN 0 AND 600000),
    fiyat numeric(14,2) NOT NULL CHECK (fiyat > 0)
);
CREATE INDEX IF NOT EXISTS ilan_arac_yil_idx ON otodeger.ilan (arac_id, yil);
CREATE OR REPLACE VIEW otodeger.egitim_verisi AS
SELECT i.ilan_id,a.marka,a.seri,a.model,i.yil,i.kilometre,a.yakit,a.vites,a.kasa,i.fiyat
FROM otodeger.ilan i JOIN otodeger.arac_tipi a USING (arac_id);
CREATE TABLE IF NOT EXISTS otodeger.model_calismasi (
    model_id text PRIMARY KEY, olusturulma timestamptz NOT NULL DEFAULT now(),
    algoritma text NOT NULL, olcumler jsonb NOT NULL, model_dosyasi bytea NOT NULL
);
CREATE TABLE IF NOT EXISTS otodeger.tahmin (
    tahmin_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    model_id text NOT NULL REFERENCES otodeger.model_calismasi(model_id),
    marka text NOT NULL, seri text NOT NULL, model text NOT NULL,
    yil smallint NOT NULL CHECK (yil BETWEEN 1985 AND 2026),
    kilometre integer NOT NULL CHECK (kilometre BETWEEN 0 AND 600000),
    yakit text NOT NULL, vites text NOT NULL, kasa text NOT NULL,
    tahmini_fiyat numeric(14,2) NOT NULL CHECK (tahmini_fiyat > 0),
    olusturulma timestamptz NOT NULL DEFAULT now()
);
