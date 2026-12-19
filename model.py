import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer, TransformedTargetRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

CATS = ['marka','seri','model','yakit','vites','kasa']
NUM = ['yil','kilometre']
FEATURES = CATS + NUM

def train(rows):
    df = pd.DataFrame(rows)
    X = df[FEATURES]
    y = df['fiyat'].astype(float).to_numpy()
    # Birbirine benzeyen ilanlar eğitim / test arasında bölünmez.
    keys = X[['marka','seri','model','yil','kilometre','yakit','vites','kasa']].copy()
    keys['kilometre'] = keys['kilometre'] // 5000
    groups = pd.util.hash_pandas_object(keys, index=False).to_numpy()
    train_ix, test_ix = next(GroupShuffleSplit(test_size=.2, random_state=42).split(X, y, groups))
    assert not (set(groups[train_ix]) & set(groups[test_ix]))
    # Eğitim verisinden seri/yıl medyanı; seyrek gruplarda seri ve genel medyan.
    t = df.iloc[train_ix]
    pair = t.groupby(['marka','seri','yil'])['fiyat'].agg(['median','size'])
    baseline_map = {k: float(v['median']) for k,v in pair.iterrows() if v['size'] >= 5}
    series = t.groupby(['marka','seri'])['fiyat'].median().astype(float).to_dict()
    global_median = float(t['fiyat'].median())
    base = np.array([baseline_map.get((m,s,a),series.get((m,s),global_median)) for m,s,a in X.iloc[test_ix][['marka','seri','yil']].itertuples(index=False,name=None)])
    prep = ColumnTransformer([('kategori',OneHotEncoder(handle_unknown='ignore',min_frequency=5), CATS),('sayisal','passthrough',NUM)])
    forest = RandomForestRegressor(n_estimators=70,max_depth=24,min_samples_leaf=4,max_features=.8,n_jobs=2,random_state=42)
    reg = TransformedTargetRegressor(regressor=Pipeline([('ozellikler',prep),('model',forest)]),func=np.log1p,inverse_func=np.expm1)
    reg.fit(X.iloc[train_ix],y[train_ix])
    yh = reg.predict(X.iloc[test_ix])
    error = abs(y[test_ix]-yh)
    metrics = {
        'egitim': int(len(train_ix)), 'test': int(len(test_ix)),
        'toplam': int(len(df)), 'mae': round(float(mean_absolute_error(y[test_ix],yh)),2),
        'temel_mae': round(float(mean_absolute_error(y[test_ix],base)),2),
        'rmse': round(float(np.sqrt(np.mean((y[test_ix]-yh)**2))),2),
        'r2': round(float(r2_score(y[test_ix],yh)),4),
        'model_donem': 'Aralık 2025', 'para_birimi': 'TRY',
        'ornekler': [{'ilan_fiyati':round(float(y[test_ix][i]),2),'tahmin':round(float(yh[i]),2)} for i in np.linspace(0,len(yh)-1,40,dtype=int)],
    }
    return reg,metrics
