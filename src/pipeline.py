"""CommerceIQ DR: deterministic local analytics. Source country is always Brazil."""
from pathlib import Path
from decimal import Decimal
import hashlib
import json
import os
import platform
import sys
import warnings

import numpy as np
import pandas as pd

START = pd.Timestamp('2017-02-01')
END = pd.Timestamp('2018-08-01')
SEED = 42


def dump(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2, default=str, allow_nan=False))


def safe_json(df):
    return json.loads(df.to_json(orient='records', date_format='iso'))


def load_sources(root):
    names = {
        'orders': 'olist_orders_dataset.csv', 'items': 'olist_order_items_dataset.csv',
        'products': 'olist_products_dataset.csv', 'customers': 'olist_customers_dataset.csv',
        'payments': 'olist_order_payments_dataset.csv', 'reviews': 'olist_order_reviews_dataset.csv',
        'sellers': 'olist_sellers_dataset.csv', 'geolocation': 'olist_geolocation_dataset.csv',
        'translations': 'product_category_name_translation.csv',
    }
    tables, audit = {}, {'source_country': 'Brazil', 'files': {}}
    for name, filename in names.items():
        path = root / 'data/raw' / filename
        df = pd.read_csv(path, dtype=str)
        tables[name] = df
        audit['files'][name] = {
            'file': filename, 'sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
            'rows': len(df), 'exact_duplicates': int(df.duplicated().sum()),
            'nulls': {c: int(n) for c, n in df.isna().sum().items()},
        }
    keys = {'orders': ['order_id'], 'items': ['order_id', 'order_item_id'],
            'products': ['product_id'], 'customers': ['customer_id'], 'sellers': ['seller_id'],
            'payments': ['order_id', 'payment_sequential'],
            'translations': ['product_category_name']}
    for name, key in keys.items():
        invalid = int(tables[name].duplicated(key).sum())
        missing = int(tables[name][key].isna().any(axis=1).sum())
        audit['files'][name]['duplicate_keys'] = invalid
        audit['files'][name]['missing_keys'] = missing
        if invalid or missing:
            raise ValueError(f'Key violation in {name}: {invalid}, {missing}')
    relationships = [
        ('items', 'order_id', 'orders', 'order_id'), ('items', 'product_id', 'products', 'product_id'),
        ('items', 'seller_id', 'sellers', 'seller_id'), ('orders', 'customer_id', 'customers', 'customer_id'),
        ('payments', 'order_id', 'orders', 'order_id'), ('reviews', 'order_id', 'orders', 'order_id'),
    ]
    audit['orphan_keys'] = {}
    for child, ck, parent, pk in relationships:
        n = int((~tables[child][ck].isin(tables[parent][pk])).sum())
        audit['orphan_keys'][f'{child}.{ck}->{parent}.{pk}'] = n
        if n:
            raise ValueError(f'Orphan keys: {child}.{ck}')
    audit['geolocation_zip_is_unique'] = not tables['geolocation']['geolocation_zip_code_prefix'].duplicated().any()
    # Raw location rows are never joined to items: ZIP is not a unique key.
    for c in ['price', 'freight_value']:
        tables['items'][c] = pd.to_numeric(tables['items'][c], errors='coerce')
        if tables['items'][c].isna().any() or tables['items'][c].lt(0).any():
            raise ValueError(f'Invalid monetary field {c}')
    tables['items']['price_cents'] = tables['items']['price'].map(lambda v: int(Decimal(str(v)) * 100))
    tables['items']['freight_cents'] = tables['items']['freight_value'].map(lambda v: int(Decimal(str(v)) * 100))
    for c in [c for c in tables['orders'] if 'timestamp' in c or c.endswith('_date') or c == 'order_approved_at']:
        original = tables['orders'][c]
        converted = pd.to_datetime(original, errors='coerce', format='%Y-%m-%d %H:%M:%S')
        audit['files']['orders'].setdefault('invalid_dates', {})[c] = int((original.notna() & converted.isna()).sum())
        if (original.notna() & converted.isna()).any():
            raise ValueError(f'Invalid dates: {c}')
        tables['orders'][c] = converted
    audit['orders_by_status'] = tables['orders']['order_status'].value_counts().to_dict()
    audit['orders_without_items'] = int((~tables['orders']['order_id'].isin(tables['items']['order_id'])).sum())
    return tables, audit


def build_marts(t, audit):
    o, i = t['orders'].copy(), t['items'].copy()
    review = t['reviews'].copy()
    review['review_score'] = pd.to_numeric(review['review_score'], errors='coerce')
    review = review[review['review_score'].between(1, 5)].copy()
    # Stable rule shared with SQL: latest timestamps, review_id, Unicode text hash, score.
    review['_tie'] = (review.review_comment_title.fillna('')+'|'+review.review_comment_message.fillna('')).map(
        lambda s: hashlib.sha256(s.encode('utf-16-le')).hexdigest().upper())
    sort = ['order_id', 'review_answer_timestamp', 'review_creation_date', 'review_id', '_tie', 'review_score']
    audit['review_orders_with_multiple_rows'] = int(review.groupby('order_id').size().gt(1).sum())
    last = review.sort_values(sort, na_position='first').drop_duplicates('order_id', keep='last')
    last = last[['order_id', 'review_score']]
    product = t['products'][['product_id', 'product_category_name']].rename(columns={'product_category_name': 'category'})
    product['category'] = product['category'].fillna('Sin categoria')
    item = i.merge(product, on='product_id', how='left', validate='many_to_one')
    if item['category'].isna().any():
        raise ValueError('Unmatched products')
    agg = item.groupby('order_id').agg(
        value_cents=('price_cents', 'sum'), freight_cents=('freight_cents', 'sum'),
        units=('order_item_id', 'size'), seller_count=('seller_id', 'nunique'),
    ).reset_index()
    # Primary category for ML only: greatest item value, deterministic lexical tie.
    primary = item.groupby(['order_id', 'category'], as_index=False)['price_cents'].sum()
    primary = primary.sort_values(['order_id', 'price_cents', 'category'], ascending=[True, False, True]).drop_duplicates('order_id')
    order = o.merge(t['customers'][['customer_id', 'customer_unique_id', 'customer_state']], on='customer_id', validate='many_to_one')
    order = order.merge(agg, on='order_id', how='left', validate='one_to_one')
    order = order.merge(last, on='order_id', how='left', validate='one_to_one')
    order = order.merge(primary[['order_id', 'category']], on='order_id', how='left', validate='one_to_one')
    order['month'] = order['order_purchase_timestamp'].dt.strftime('%Y-%m')
    actual = order['order_delivered_customer_date']
    estimate = order['order_estimated_delivery_date']
    eligible = order['order_status'].eq('delivered') & actual.notna() & estimate.notna() & actual.ge(order['order_purchase_timestamp'])
    order['late'] = np.where(eligible, (actual.dt.normalize() > estimate.dt.normalize()).astype(float), np.nan)
    order['delivery_days'] = (actual - order['order_purchase_timestamp']).dt.total_seconds() / 86400
    order.loc[order['delivery_days'] < 0, 'delivery_days'] = np.nan
    audit['delivered_missing_actual_date'] = int((order.order_status.eq('delivered') & actual.isna()).sum())
    audit['delivery_before_purchase'] = int(actual.lt(order['order_purchase_timestamp']).sum())
    audit['approval_before_purchase'] = int(order.order_approved_at.lt(order.order_purchase_timestamp).sum())
    audit['carrier_after_delivery'] = int(order.order_delivered_carrier_date.gt(actual).sum())
    pay = t['payments'].copy()
    pay['payment_value'] = pd.to_numeric(pay['payment_value'], errors='raise')
    pay['payment_cents'] = pay.payment_value.map(lambda v: int(Decimal(str(v)) * 100))
    payments = pay.groupby('order_id').payment_cents.sum()
    order['payment_cents'] = order.order_id.map(payments)
    diff = order.payment_cents - order.value_cents - order.freight_cents
    audit['payment_item_freight_difference_over_1_cent'] = int(diff.abs().gt(1).sum())
    item = item.merge(order.drop(columns=['category']), on='order_id', validate='many_to_one')
    audit['joined_item_rows'] = len(item)
    assert len(item) == len(i)
    return order, item


def summaries(order, item):
    delivered = item[item.order_status.eq('delivered')].copy()
    historic = delivered.groupby('category').agg(units=('order_id', 'size'), value_cents=('price_cents', 'sum')).reset_index()
    assert historic.units.sum() == len(delivered)
    historic['value_brl'] = historic.value_cents / 100
    historic['avg_item_brl'] = historic.value_brl / historic.units
    historic['value_share_pct'] = historic.value_cents / historic.value_cents.sum() * 100
    window = order.order_purchase_timestamp.ge(START) & order.order_purchase_timestamp.lt(END)
    ow = order[window & order.order_status.eq('delivered')].copy()
    iw = delivered[delivered.order_purchase_timestamp.ge(START) & delivered.order_purchase_timestamp.lt(END)].copy()
    # Distinct order-category bridge prevents multiple items inflating logistics and reviews.
    bridge = iw[['order_id', 'category']].drop_duplicates().merge(
        ow[['order_id', 'late', 'review_score', 'delivery_days']], on='order_id', validate='many_to_one')
    categories = iw.groupby('category').agg(units=('order_id', 'size'), value_cents=('price_cents', 'sum')).reset_index()
    ops = bridge.groupby('category').agg(
        orders=('order_id', 'size'), eligible_orders=('late', 'count'), late_orders=('late', 'sum'),
        review_count=('review_score', 'count'), review_mean=('review_score', 'mean'),
        delivery_median_days=('delivery_days', 'median'),
    ).reset_index()
    categories = categories.merge(ops, on='category', validate='one_to_one')
    categories['value_brl'] = categories.value_cents / 100
    categories['avg_item_brl'] = categories.value_brl / categories.units
    categories['share_pct'] = categories.value_cents / categories.value_cents.sum() * 100
    categories['late_pct'] = categories.late_orders / categories.eligible_orders.replace(0, np.nan) * 100
    categories['review_coverage_pct'] = categories.review_count / categories.orders * 100
    overall_late = ow.late.mean() * 100
    overall_review = ow.review_score.mean()
    # Exploratory transparent screen; not a trained score or a profitability recommendation.
    def screen(row):
        if row.category == 'Sin categoria' or row.orders < 200 or row.eligible_orders < 200 or row.review_count < 100:
            return 'Evidencia limitada'
        if row.share_pct < 2:
            return 'Seguimiento'
        if row.late_pct > overall_late or row.review_mean < overall_review:
            return 'Revisar operación'
        return 'Candidata comercial'
    categories['screen'] = categories.apply(screen, axis=1)
    categories = categories.sort_values('value_cents', ascending=False)
    cm = iw.groupby(['month', 'category']).agg(units=('order_id', 'size'), value_cents=('price_cents', 'sum')).reset_index()
    monthly = iw.groupby('month').agg(orders=('order_id', 'nunique'), units=('order_id', 'size'), value_cents=('price_cents', 'sum')).reset_index()
    monthly['value_brl'] = monthly.value_cents / 100
    monthly['mom_pct'] = monthly.value_brl.pct_change() * 100
    # Compare the same six calendar months, rather than unmatched full years.
    cmp = cm[cm.month.str[5:7].between('02', '07')].copy()
    cmp['year'] = cmp.month.str[:4]
    pivot = cmp.pivot_table(index='category', columns='year', values='value_cents', aggfunc='sum', fill_value=0)
    categories['growth_feb_jul_pct'] = categories.category.map((pivot['2018'] / pivot['2017'].replace(0, np.nan) - 1) * 100)
    states = ow.groupby('customer_state').agg(orders=('order_id', 'size'), eligible=('late', 'count'), late=('late', 'sum'), review_mean=('review_score', 'mean')).reset_index()
    states['late_pct'] = states.late / states.eligible.replace(0, np.nan) * 100
    satisfaction = ow[ow.late.notna()].groupby('late').agg(orders=('order_id', 'size'), reviewed=('review_score', 'count'), review_mean=('review_score', 'mean')).reset_index()
    # All historical delivered purchases before END identify first observed purchase; no left-window reset.
    purchases = order[order.order_status.eq('delivered') & order.order_purchase_timestamp.lt(END)].copy()
    purchases = purchases.sort_values(['customer_unique_id', 'order_purchase_timestamp', 'order_id'])
    first = purchases.groupby('customer_unique_id').order_purchase_timestamp.min()
    purchases['first'] = purchases.customer_unique_id.map(first)
    purchases['days_since_first'] = (purchases.order_purchase_timestamp - purchases['first']).dt.total_seconds() / 86400
    repeaters = set(purchases.loc[purchases.days_since_first.gt(0) & purchases.days_since_first.le(90), 'customer_unique_id'])
    eligible = first[first.ge(START) & first.le(END - pd.Timedelta(days=90))]
    repeat90 = sum(x in repeaters for x in eligible.index) / len(eligible) if len(eligible) else None
    purchases['cohort'] = purchases['first'].dt.strftime('%Y-%m')
    purchases['age_month'] = (purchases.order_purchase_timestamp.dt.year - purchases['first'].dt.year)*12 + purchases.order_purchase_timestamp.dt.month - purchases['first'].dt.month
    retained = purchases[purchases['first'].ge(START)].groupby(['cohort', 'age_month']).customer_unique_id.nunique().reset_index(name='customers')
    base = retained[retained.age_month.eq(0)].set_index('cohort').customers
    retained['retention_pct'] = retained.customers / retained.cohort.map(base) * 100
    month_index = pd.period_range(START, END - pd.Timedelta(days=1), freq='M').astype(str)
    cohort_rows = []
    lookup = retained.set_index(['cohort', 'age_month']).retention_pct.to_dict()
    for cohort in month_index:
        max_age = (pd.Period('2018-07') - pd.Period(cohort)).n
        for age in range(0, 7):
            cohort_rows.append({'cohort': cohort, 'age_month': age, 'retention_pct': lookup.get((cohort, age), 0) if age <= max_age else None})
    kpis = {
        'country': 'Brasil', 'currency': 'BRL', 'start': str(START.date()), 'end_exclusive': str(END.date()),
        'orders': len(ow), 'units': len(iw), 'value_brl': int(iw.price_cents.sum()) / 100,
        'late_eligible': int(ow.late.count()), 'late_pct': float(overall_late),
        'review_mean': float(overall_review), 'review_coverage_pct': float(ow.review_score.notna().mean()*100),
        'repeat90_pct': repeat90 * 100 if repeat90 is not None else None,
        'repeat90_eligible_customers': len(eligible), 'historical_units': len(delivered),
        'historical_value_brl': int(delivered.price_cents.sum())/100,
    }
    assert int(categories.units.sum()) == len(iw)
    assert int(categories.value_cents.sum()) == int(iw.price_cents.sum())
    assert abs(categories.share_pct.sum()-100) < 1e-8
    return {'kpis': kpis, 'categories': categories, 'historical_categories': historic.sort_values('value_cents', ascending=False),
            'monthly': monthly, 'category_monthly': cm, 'states': states, 'satisfaction': satisfaction,
            'cohorts': pd.DataFrame(cohort_rows)}


def train_model(root, order):
    from sklearn.compose import ColumnTransformer
    from sklearn.impute import SimpleImputer
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import OneHotEncoder, StandardScaler
    from sklearn.linear_model import LogisticRegression
    from sklearn.dummy import DummyClassifier
    from sklearn.metrics import average_precision_score, roc_auc_score, precision_score, recall_score, f1_score, confusion_matrix, brier_score_loss
    from sklearn.calibration import calibration_curve
    import joblib

    data = order[order.late.notna() & order.order_approved_at.notna() & order.units.notna()].copy()
    # Strict prediction-time split: approval time, not purchase time.
    data = data[data.order_approved_at.ge(START) & data.order_approved_at.lt(END)].copy()
    data['approval_hours'] = (data.order_approved_at-data.order_purchase_timestamp).dt.total_seconds()/3600
    data = data[data.approval_hours.ge(0) & data.order_purchase_timestamp.le(data.order_approved_at)].copy()
    # At approval the order must not have been handed to carrier/delivered already.
    pre_event = ((data.order_delivered_carrier_date.isna() | data.order_delivered_carrier_date.ge(data.order_approved_at)) &
                 data.order_delivered_customer_date.ge(data.order_approved_at))
    excluded_pre_event = int((~pre_event).sum())
    data = data[pre_event].copy()
    data['value_brl'] = data.value_cents / 100
    data['freight_brl'] = data.freight_cents / 100
    data['hour'] = data.order_purchase_timestamp.dt.hour
    data['weekday'] = data.order_purchase_timestamp.dt.dayofweek
    data['month_number'] = data.order_purchase_timestamp.dt.month
    numeric = ['value_brl','freight_brl','units','seller_count','approval_hours','hour','weekday','month_number']
    categorical = ['customer_state', 'category']
    features = numeric + categorical
    # Maturation embargo: training/validation orders must have delivered before next segment begins.
    val_start, test_start = pd.Timestamp('2018-01-01'), pd.Timestamp('2018-04-01')
    train = data[data.order_approved_at.lt(val_start) & data.order_delivered_customer_date.lt(val_start)]
    valid = data[data.order_approved_at.ge(val_start) & data.order_approved_at.lt(test_start) & data.order_delivered_customer_date.lt(test_start)]
    test = data[data.order_approved_at.ge(test_start)]
    ytrain = train.late.astype(int)
    preprocessing = ColumnTransformer([
        ('num', Pipeline([('impute', SimpleImputer(strategy='median')), ('scale', StandardScaler())]), numeric),
        ('cat', Pipeline([('impute', SimpleImputer(strategy='most_frequent')), ('onehot', OneHotEncoder(handle_unknown='ignore'))]), categorical),
    ])
    model = Pipeline([('preprocess', preprocessing), ('classifier', LogisticRegression(max_iter=2000, random_state=SEED))])
    model.fit(train[features], ytrain)
    pv = model.predict_proba(valid[features])[:,1]
    yv = valid.late.astype(int)
    # Policy is hypothetical: alert no more than 20% in validation; maximize validation F1.
    thresholds = np.unique(np.r_[np.linspace(.01,.8,160), np.quantile(pv, [.8,.9,.95]), 1.0])
    scored = [(f1_score(yv, pv>=th, zero_division=0), float(th)) for th in thresholds if (pv>=th).mean() <= .20]
    threshold = max(scored)[1]
    pt = model.predict_proba(test[features])[:,1]
    yt = test.late.astype(int)
    baseline = DummyClassifier(strategy='prior').fit(train[features], ytrain)
    pb = baseline.predict_proba(test[features])[:,1]
    def metrics(y, probs, th):
        pred = probs>=th
        return {'n':len(y),'prevalence':float(y.mean()),'average_precision':float(average_precision_score(y,probs)),
                'roc_auc':float(roc_auc_score(y,probs)), 'precision':float(precision_score(y,pred,zero_division=0)),
                'recall':float(recall_score(y,pred,zero_division=0)), 'f1':float(f1_score(y,pred,zero_division=0)),
                'alert_rate':float(pred.mean()), 'brier':float(brier_score_loss(y,probs)),
                'confusion_matrix_tn_fp_fn_tp':confusion_matrix(y,pred,labels=[0,1]).ravel().tolist()}
    report = {'prediction_time':'order approval; static customer and checkout attributes assumed available',
              'features':features, 'excluded_promise_date_feature':True, 'excluded_events_before_prediction':excluded_pre_event,
              'split':'train approval Feb-Dec 2017, validation Jan-Mar 2018, test Apr-Jul 2018; label-maturation embargo at train/validation boundaries',
              'train_n':len(train),'validation_n':len(valid),'threshold_validation':threshold,
              'split_audit':{
                  'train_latest_label':str(train.order_delivered_customer_date.max()),
                  'validation_first_approval':str(valid.order_approved_at.min()),
                  'validation_latest_label':str(valid.order_delivered_customer_date.max()),
                  'test_first_approval':str(test.order_approved_at.min()),
                  'overlapping_order_ids':len(set(train.order_id)&set(valid.order_id))+len(set(valid.order_id)&set(test.order_id))+len(set(train.order_id)&set(test.order_id)),
              },
              'threshold_policy':'maximize validation F1 subject to <=20% alerts; hypothetical capacity, not business-approved',
              'validation':metrics(yv,pv,threshold),'test':metrics(yt,pt,threshold), 'baseline_test':metrics(yt,pb,.5),
              'production_decision':'Do not deploy: low test precision and test alert rate exceeds hypothetical validation capacity.',
              'limitations':['Only delivered orders with valid dates; not all incoming orders.',
                            'Checkout availability of category, item value and freight is assumed from historical extract; validate in a real source system.',
                            'No causal interpretation, production deployment or proven ROI.',
                            'Historical Brazil; not validated for Dominican Republic.']}
    prob_true, prob_pred = calibration_curve(yt,pt,n_bins=8,strategy='quantile')
    report['calibration'] = [{'predicted':float(p),'observed':float(t)} for p,t in zip(prob_pred,prob_true)]
    errors = test[['customer_state']].copy()
    errors['label'] = yt.to_numpy(); errors['probability'] = pt; errors['predicted'] = pt>=threshold
    groups=[]
    for state,g in errors.groupby('customer_state'):
        groups.append({'state':state,'n':len(g),'late_pct':float(g.label.mean()*100),
                       'precision':float(precision_score(g.label,g.predicted,zero_division=0)),
                       'recall':float(recall_score(g.label,g.predicted,zero_division=0)),
                       'brier':float(brier_score_loss(g.label,g.probability))})
    report['test_by_state'] = groups
    joblib.dump({'pipeline':model,'threshold':threshold,'features':features},root/'models/late_delivery.joblib')
    dump(root/'reports/model_metrics.json',report)
    return report


def plots(root, results, model):
    os.environ.setdefault('MPLCONFIGDIR', str(root/'work/matplotlib'))
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False})
    cats=results['categories'].head(10).iloc[::-1]
    fig,ax=plt.subplots(figsize=(10,6))
    ax.barh(cats.category,cats.value_brl/1e6,color='#187d8c')
    ax.set_xlabel('Valor de artículos (millones BRL, sin flete)')
    ax.set_title('Olist · Brasil | Feb 2017–Jul 2018 | Pedidos entregados')
    fig.tight_layout();fig.savefig(root/'reports/category_value.png',dpi=150);plt.close(fig)
    m=results['monthly']
    fig,ax=plt.subplots(figsize=(10,4))
    ax.plot(m.month,m.value_brl/1000,marker='o',color='#187d8c')
    ax.tick_params(axis='x',rotation=60);ax.set_ylabel('Miles BRL');ax.set_title('Valor por mes de compra · Brasil · sin flete')
    fig.tight_layout();fig.savefig(root/'reports/monthly_value.png',dpi=150);plt.close(fig)
    fig,ax=plt.subplots(figsize=(9,5))
    ax.scatter(results['categories'].late_pct,results['categories'].review_mean,s=results['categories'].units/50+8,alpha=.65,color='#187d8c')
    ax.set_xlabel('Pedidos atrasados (%)');ax.set_ylabel('Calificación media (1–5)');ax.set_title('Asociación por categoría · tamaño = unidades · no causal')
    fig.tight_layout();fig.savefig(root/'reports/delivery_reviews.png',dpi=150);plt.close(fig)
    fig,ax=plt.subplots(figsize=(6,5))
    c=model['calibration'];ax.plot([x['predicted'] for x in c],[x['observed'] for x in c],marker='o',label='Modelo (test)')
    ax.plot([0,1],[0,1],'--',color='gray');ax.set_xlabel('Probabilidad media predicha');ax.set_ylabel('Proporción observada');ax.legend();ax.set_title('Calibración · test temporal · Brasil')
    fig.tight_layout();fig.savefig(root/'reports/model_calibration.png',dpi=150);plt.close(fig)


def executive_report(root, results, model, audit):
    c=results['categories'];k=results['kpis'];m=results['monthly'];mt=model['test'];base=model['baseline_test']
    lines=['# CommerceIQ DR — informe ejecutivo', '', 'Datos históricos de Olist, **Brasil**. Santo Domingo es un escenario empresarial ficticio; no son resultados dominicanos.',
           '', '## Decisión y alcance',
           'Identificar categorías para revisión comercial u operativa, considerando valor, evolución y experiencia. Ventana provisional: febrero de 2017 a julio de 2018 (mes de compra), pedidos entregados. No se mide rentabilidad ni se recomiendan recortes de catálogo sin costos, inventario y validación local.',
           '', '## Resumen verificado',
           f'- {k["orders"]:,} pedidos entregados; {k["units"]:,} unidades; BRL {k["value_brl"]:,.2f} en artículos, sin flete.',
           f'- Retrasos: {k["late_pct"]:.2f}% de {k["late_eligible"]:,} pedidos elegibles. Fecha real posterior al día calendario prometido.',
           f'- Calificación media {k["review_mean"]:.2f}/5; cobertura de reseñas {k["review_coverage_pct"]:.2f}%. Una reseña determinística por pedido.',
           f'- Recompra observada a 90 días: {k["repeat90_pct"]:.2f}% de {k["repeat90_eligible_customers"]:,} clientes con ventana completa. No mide fidelidad de por vida.',
           '', '## Categorías principales (misma ventana)',
           '| Categoría original | Valor BRL | Participación | Retraso % | Reseña | Crecimiento feb–jul 2018/2017 % | Lectura exploratoria |',
           '|---|---:|---:|---:|---:|---:|---|']
    for row in c.head(10).itertuples():
        lines.append(f'| {row.category} | {row.value_brl:,.2f} | {row.share_pct:.2f}% | {row.late_pct:.2f} | {row.review_mean:.2f} | {row.growth_feb_jul_pct:.1f} | {row.screen} |')
    candidates=c[c.screen.eq('Candidata comercial')]
    operational=c[c.screen.eq('Revisar operación')]
    def names(df):return ', '.join(df.head(3).category.tolist()) or 'ninguna bajo estos criterios'
    peak=m.loc[m.value_brl.idxmax()]
    lines += ['', '## Acciones propuestas',
              f'1. Evaluar un piloto comercial acotado en {names(candidates)}. Su volumen y valor justifican atención y pasan la comparación operativa descriptiva; medir margen e incremento neto antes de ampliar presupuesto.',
              f'2. Investigar vendedores, estados brasileños y mezcla de pedidos en {names(operational)} antes de impulsar demanda. La etiqueta señala retrasos por encima del promedio o reseñas por debajo, no prueba que la categoría cause el problema.',
              f'3. Planificar capacidad revisando picos y la mezcla de categorías: el mayor valor mensual observado fue {peak.month}, BRL {peak.value_brl:,.2f}. Un pico no demuestra estacionalidad repetible ni efecto causal de una campaña.',
              '4. Recuperar la clasificación ausente y validar costos, disponibilidad y márgenes por categoría. Sin esos datos, no convertir este análisis en una recomendación de rentabilidad.',
              '', '## Cómo se construye la lectura exploratoria',
              'Evidencia limitada: categoría desconocida, <200 pedidos, <200 fechas elegibles o <100 reseñas. Para categorías con suficiente evidencia y >=2% de valor, se propone revisar operación si el retraso supera el promedio general o la reseña está debajo del promedio general; las demás son candidatas comerciales. El resto queda en seguimiento. Estos umbrales son supuestos transparentes, no un score validado; no controlan confusores ni incertidumbre estadística. Las tasas por categoría usan pedidos distintos, que pueden aparecer en varias categorías.',
              '', '## Modelo experimental de retrasos',
              f'Regresión logística contra probabilidad constante. Test temporal: AP {mt["average_precision"]:.3f} (referencia {base["average_precision"]:.3f}), ROC-AUC {mt["roc_auc"]:.3f}, precisión {mt["precision"]:.3f}, recall {mt["recall"]:.3f}, F1 {mt["f1"]:.3f}; alertas {mt["alert_rate"]:.1%}. Brier {mt["brier"]:.4f}. Matriz [TN,FP,FN,TP]: {mt["confusion_matrix_tn_fp_fn_tp"]}.',
              'Instante: aprobación. Separación por aprobación, con embargo de etiquetas en entrenamiento y validación. Umbral elegido solo en validación maximizando F1 con <=20% de alertas (capacidad hipotética). No se reajusta con test. Se excluyen eventos posteriores, reseñas y fecha prometida de las variables. La etiqueta usa fechas de entrega y promesa, únicamente para evaluación.',
              'No se recomienda desplegar: precisión baja y tasa de alertas en test superior al 20% hipotético usado en validación. No se cambia el umbral después de observar test. Hay cambio de distribución temporal; la política requiere rediseño y nueva validación futura.',
              'Se asume que valor, flete, categoría y ubicación de cliente están disponibles al aprobar; esto debe comprobarse en el sistema real. El modelo se evaluó únicamente entre pedidos entregados con fechas válidas. No cubre cancelaciones ni pedidos sin entrega y no está aprobado para producción.',
              '', '## Calidad y límites',
              f'- Pedidos sin artículos: {audit["orders_without_items"]}; no asignarles ventas artificiales.',
              f'- Pedidos entregados sin fecha real: {audit["delivered_missing_actual_date"]}; excluidos de tasa de retrasos.',
              f'- Aprobación anterior a compra: {audit["approval_before_purchase"]}; excluida de ML. Entrega anterior a compra: {audit["delivery_before_purchase"]}; no elegible para logística.',
              '- Todos los originales se conservan; hashes e inventario en reports/data_quality.json. ZIP geográfico no es único; no se une sin agregación previa.',
              '- Diferencias entre pagos y artículos+flete se registran, no se corrigen inventando ingresos.',
              '- Meses extremos excluidos provisionalmente. Mejor cobertura aparente no garantiza completitud; agosto de 2018 se trata como sensibilidad, no se interpreta como caída de demanda.',
              '- Las recomendaciones se basan en Brasil histórico. Aplicación dominicana requiere datos y validación locales. No hay conversión a DOP.',
              '', '## Entregables y reproducción',
              'README.md contiene el comando de reproducción. Tablero: dashboards/commerceiq.html. Notebook ejecutado: notebooks/commerceiq_analysis.ipynb. SQL Server: sql/10_analytics.sql y scripts/run_sqlserver.py. Las validaciones ejecutadas y sus límites se registran en reports/validation.json.', '']
    (root/'reports/informe_ejecutivo.md').write_text('\n'.join(lines))


def run(root):
    for folder in ['reports','models','data/processed','work']:(root/folder).mkdir(parents=True,exist_ok=True)
    tables,audit=load_sources(root)
    order,item=build_marts(tables,audit)
    results=summaries(order,item)
    for key,value in results.items():
        if isinstance(value,pd.DataFrame):value.to_csv(root/f'reports/{key}.csv',index=False)
    # Private marts: excluded from publication/Git.
    order.to_csv(root/'data/processed/orders_mart.csv',index=False)
    model=train_model(root,order)
    plots(root,results,model)
    payload={key:safe_json(v) if isinstance(v,pd.DataFrame) else v for key,v in results.items()}
    payload['model']=model
    dump(root/'reports/dashboard_data.json',payload)
    dump(root/'reports/data_quality.json',audit)
    dump(root/'reports/kpis.json',results['kpis'])
    executive_report(root,results,model,audit)
    from src.dashboard import build_dashboard
    build_dashboard(root,payload)
    dump(root/'reports/run_manifest.json',{'python':sys.version,'platform':platform.platform(),'seed':SEED,'start':str(START),'end_exclusive':str(END),
                                          'source_country':'Brazil','source_hashes':{k:v['sha256'] for k,v in audit['files'].items()}})
    print(json.dumps(results['kpis'],indent=2))
    return results,model,audit
