"""CI only: use a fresh disposable MySQL database, never a production database."""
import csv
import io
import os
import zipfile
from pathlib import Path
from itertools import islice
from decimal import Decimal
import pandas as pd
import pymysql
import requests
from engine import build, verify, SQL, URL

def run_file(name):
    code = Path(name).read_text(encoding="utf-8")
    code = "\n".join(line for line in code.splitlines() if not line.strip().startswith("--"))
    for stmt in code.split(";"):
        if stmt.strip():
            cur.execute(stmt)
            if cur.description:
                print(cur.fetchall())

res = requests.get(URL,timeout=90)
res.raise_for_status()
post, users, audit, reference, fixed = build(res.content)
conn = pymysql.connect(host="127.0.0.1",user="root",password=os.environ["MYSQL_TEST_PASSWORD"],charset="utf8mb4")
with conn, conn.cursor() as cur, zipfile.ZipFile(io.BytesIO(res.content)) as z:
    cur.execute("SELECT VERSION()")
    version = cur.fetchone()[0]
    print("MySQL",version,flush=True)
    assert version.startswith("8.") and "MariaDB" not in version
    run_file("mysql/schema.sql")
    for name,total in [("orders",340249),("stores",28),("experiment_assignment",42000),("cost_rider_by_hour",24)]:
        filename, = [f for f in z.namelist() if f.split("/")[-1]==name+".csv" and "__MACOSX" not in f]
        with z.open(filename) as stream:
            rows=csv.reader(io.TextIOWrapper(stream,encoding="utf-8-sig"))
            columns=next(rows)
            cur.execute(f"SHOW COLUMNS FROM `{name}`")
            assert [r[0] for r in cur.fetchall()]==columns
            query=f"INSERT INTO `{name}` VALUES ("+",".join(["%s"]*len(columns))+")"
            while batch:=list(islice(rows,2500)):
                cur.executemany(query,batch)
            cur.execute(f"SELECT COUNT(*) FROM `{name}`")
            assert cur.fetchone()[0]==total
            print(name,total,flush=True)
    conn.commit()
    run_file("mysql/prepare.sql")
    actual=[]
    for num,query in enumerate(SQL,1):
        cur.execute(query)
        rows=[[float(x) if isinstance(x,Decimal) else x for x in row] for row in cur.fetchall()]
        result=pd.DataFrame(rows,columns=[c[0] for c in cur.description])
        print(f"Q{num}",rows,flush=True)
        pd.testing.assert_frame_equal(result,reference[num-1],check_dtype=False,check_exact=False,rtol=0,atol=0.000001)
        actual.append(result)
    verify(actual,post,users,audit)
    print("PASS: 12 MySQL results match both independent CSV totals and dashboard results.")
