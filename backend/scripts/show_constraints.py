#!/usr/bin/env python3
import os
import re
import pymysql

# Read DATABASE_URL from env or use fallback
DATABASE_URL = os.environ.get('DATABASE_URL', 'mysql+pymysql://root:123456789@localhost:3307/synapse_example')

m = re.match(r'mysql\+pymysql://(?P<user>[^:]+):(?P<pw>[^@]+)@(?P<host>[^:]+)(:(?P<port>\d+))?/(?P<db>\w+)', DATABASE_URL)
if not m:
    print('Could not parse DATABASE_URL:', DATABASE_URL)
    raise SystemExit(1)

a = m.groupdict()
user = a['user']
password = a['pw']
host = a['host']
port = int(a['port']) if a.get('port') else 3306
db = a['db']

print('Connecting to', host, 'db:', db, 'as', user)
conn = pymysql.connect(host=host, user=user, password=password, database=db, port=port, charset='utf8mb4')
try:
    cur = conn.cursor()
    for tbl in ('user_activity', 'tarea'):
        print('\n=== SHOW CREATE TABLE', tbl, '===')
        try:
            cur.execute(f"SHOW CREATE TABLE `{tbl}`;")
            row = cur.fetchone()
            if row:
                # row[1] is the create statement
                print(row[1])
            else:
                print('Table not found or empty result')
        except Exception as e:
            print('Error running SHOW CREATE TABLE', tbl, ':', e)

        print('\n--- SHOW INDEX FROM', tbl, '---')
        try:
            cur.execute(f"SHOW INDEX FROM `{tbl}`;")
            rows = cur.fetchall()
            if rows:
                # print header
                print('\t'.join(['Table','Non_unique','Key_name','Seq_in_index','Column_name','Collation','Cardinality','Sub_part','Packed','Null','Index_type','Comment']))
                for r in rows:
                    print('\t'.join([str(x) if x is not None else '' for x in r]))
            else:
                print('No indexes or table missing')
        except Exception as e:
            print('Error running SHOW INDEX FROM', tbl, ':', e)
finally:
    conn.close()

print('\nDone.')
