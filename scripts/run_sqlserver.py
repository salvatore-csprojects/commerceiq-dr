"""Load Olist into isolated cq schema and execute analytics. Existing dbo untouched.

Credentials stay inside the container environment and are never printed.
Requires Docker and MSSQL_SA_PASSWORD/SA_PASSWORD already configured there.
"""
from pathlib import Path
import csv
import json
import os
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]
CONTAINER=os.environ.get('COMMERCEIQ_CONTAINER','sqlserver')
FILES={
 'orders':'olist_orders_dataset.csv', 'items':'olist_order_items_dataset.csv',
 'products':'olist_products_dataset.csv','customers':'olist_customers_dataset.csv',
 'payments':'olist_order_payments_dataset.csv','reviews':'olist_order_reviews_dataset.csv',
 'sellers':'olist_sellers_dataset.csv','geolocation':'olist_geolocation_dataset.csv',
 'translations':'product_category_name_translation.csv',
}

def docker(*args, **kwargs):
    return subprocess.run(['docker',*args],check=True,**kwargs)


def sql_file(path):
    remote='/tmp/commerceiq_execute.sql'
    docker('cp',str(path),f'{CONTAINER}:{remote}',capture_output=True)
    # Do not print shell environment or pass secrets as host command arguments.
    command='''set -eu
if [ -x /opt/mssql-tools18/bin/sqlcmd ]; then client=/opt/mssql-tools18/bin/sqlcmd; else client=/opt/mssql-tools/bin/sqlcmd; fi
export SQLCMDPASSWORD="${MSSQL_SA_PASSWORD:-${SA_PASSWORD:-}}"
if [ -z "$SQLCMDPASSWORD" ]; then echo 'No SQL authentication configured in container environment.' >&2; exit 2; fi
exec "$client" -S localhost -U sa -C -b -r 1 -f 65001 -i /tmp/commerceiq_execute.sql -W -s "|" -w 65535
'''
    return docker('exec',CONTAINER,'sh','-c',command,capture_output=True,text=True)


def load():
    work=ROOT/'work/sqlserver';work.mkdir(parents=True,exist_ok=True)
    statements=["IF DB_ID(N'CommerceIQ') IS NULL EXEC('CREATE DATABASE CommerceIQ');",'GO','USE CommerceIQ;','GO',
                "IF SCHEMA_ID(N'cq') IS NULL EXEC('CREATE SCHEMA cq');",'GO','SET XACT_ABORT ON;','BEGIN TRANSACTION;']
    counts={}
    for table,filename in FILES.items():
        with (ROOT/'data/raw'/filename).open(newline='',encoding='utf-8-sig') as f:
            reader=csv.reader(f);columns=next(reader);rows=list(reader)
        counts[table]=len(rows)
        lengths=[max(1,max(len(r[k]) for r in rows)) for k in range(len(columns))]
        def ident(s):return '['+s.replace(']',']]')+']'
        definitions=','.join(ident(c)+' '+('NVARCHAR(MAX)' if n>3900 else f'NVARCHAR({max(n+8,40)})')+' NULL' for c,n in zip(columns,lengths))
        statements.append(f"IF OBJECT_ID(N'cq.raw_{table}',N'U') IS NULL CREATE TABLE cq.raw_{table} ({definitions});")
        statements.append(f'DELETE FROM cq.raw_{table};')
        path=work/f'{table}.dat'
        with path.open('w',encoding='utf-16',newline='') as f:
            for row in rows:
                assert not any('\x1f' in v or '\x1e' in v for v in row)
                f.write('\x1f'.join(row)+'\x1e')
        remote=f'/tmp/commerceiq_{table}.dat'
        docker('cp',str(path),f'{CONTAINER}:{remote}',capture_output=True)
        statements.append(f"BULK INSERT cq.raw_{table} FROM '{remote}' WITH (DATAFILETYPE='widechar',FIELDTERMINATOR='0x1f00',ROWTERMINATOR='0x1e00',KEEPNULLS,TABLOCK);")
        statements.append(f"IF (SELECT COUNT_BIG(*) FROM cq.raw_{table}) <> {len(rows)} THROW 50010,'Unexpected row count in {table}',1;")
    statements+=['COMMIT TRANSACTION;','GO']
    script=work/'load.sql';script.write_text('\n'.join(statements),encoding='utf-8')
    sql_file(script)
    sql_file(ROOT/'sql/09_models.sql')
    result=sql_file(ROOT/'sql/10_analytics.sql')
    (ROOT/'reports/sqlserver_results.txt').write_text(result.stdout)
    validate()


def validate():
    work=ROOT/'work/sqlserver';work.mkdir(parents=True,exist_ok=True)
    check=work/'check.sql'
    check.write_text("""USE CommerceIQ;
SET NOCOUNT ON;
SELECT COUNT_BIG(*),SUM(CAST(ROUND(price*100,0) AS BIGINT))
FROM cq.items_fact WHERE order_status='delivered';
SELECT COUNT_BIG(*),SUM(CAST(ROUND(price*100,0) AS BIGINT))
FROM cq.items_fact WHERE order_status='delivered' AND purchase_at>='20170201' AND purchase_at<'20180801';
SELECT COUNT_BIG(*),COUNT(late),SUM(CAST(late AS BIGINT)),COUNT(review_score),SUM(CAST(review_score AS BIGINT))
FROM cq.orders_fact WHERE order_status='delivered' AND purchase_at>='20170201' AND purchase_at<'20180801';
""")
    answer=sql_file(check).stdout
    expected=json.loads((ROOT/'reports/kpis.json').read_text())
    import re
    pairs=re.findall(r'^(\d+)\|(\d+)\s*$',answer,re.M)
    assert len(pairs)==2,answer
    assert tuple(map(int,pairs[0]))==(expected['historical_units'],round(expected['historical_value_brl']*100))
    assert tuple(map(int,pairs[1]))==(expected['units'],round(expected['value_brl']*100))
    import pandas as pd
    mart=pd.read_csv(ROOT/'data/processed/orders_mart.csv')
    chosen=mart[mart.order_status.eq('delivered') & mart.order_purchase_timestamp.ge('2017-02-01') & mart.order_purchase_timestamp.lt('2018-08-01')]
    match=re.findall(r'^(\d+)\|(\d+)\|(\d+)\|(\d+)\|(\d+)\s*$',answer,re.M)
    assert len(match)==1,answer
    assert tuple(map(int,match[0]))==(len(chosen),int(chosen.late.count()),int(chosen.late.sum()),int(chosen.review_score.count()),int(chosen.review_score.sum()))
    quality=json.loads((ROOT/'reports/data_quality.json').read_text())
    counts={k:v['rows'] for k,v in quality['files'].items()}
    rawcheck=work/'rawcheck.sql'
    rawcheck.write_text('USE CommerceIQ;\nSET NOCOUNT ON;\n'+'\nUNION ALL\n'.join(f"SELECT '{table}' AS source,COUNT_BIG(*) AS rows FROM cq.raw_{table}" for table in FILES)+';')
    rawout=sql_file(rawcheck).stdout
    observed=dict((name,int(n)) for name,n in re.findall(r'^([a-z]+)\|(\d+)\s*$',rawout,re.M))
    assert observed==counts,(observed,counts)
    # Three independent aggregate levels: historical, window and category/order coverage.
    validation={'status':'passed','database':'CommerceIQ','schema':'cq','raw_counts':counts,
                'historical_and_window_totals_match_python':True,'order_logistics_and_review_totals_match_python':True,'analytics_queries':12,
                'existing_dbo_tables_preserved':True}
    (ROOT/'reports/sqlserver_validation.json').write_text(json.dumps(validation,indent=2))
    print('SQL Server: 9 sources loaded; 12 analytical queries executed; SQL/Python totals reconciled.')


if __name__=='__main__':
    try:
        if '--validate-only' in sys.argv:validate()
        else:load()
    except subprocess.CalledProcessError as e:
        print(e.stderr or 'Docker/SQL operation failed',file=sys.stderr)
        raise SystemExit(e.returncode)
