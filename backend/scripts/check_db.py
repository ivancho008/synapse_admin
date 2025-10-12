import pymysql
try:
    conn = pymysql.connect(host='localhost', user='root', password='123456789', port=3307)
    print('Connected to MySQL on 3307')
    conn.close()
except Exception as e:
    print('Connection failed:', e)
