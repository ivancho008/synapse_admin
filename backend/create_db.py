import os
import sys
try:
    import pymysql
except Exception as e:
    print('pymysql not installed in this environment:', e)
    sys.exit(1)

def main():
    user = os.environ.get('DB_USER', os.environ.get('DATABASE_USER', 'root'))
    password = os.environ.get('DB_PASS', os.environ.get('DATABASE_PASSWORD', ''))
    host = os.environ.get('DB_HOST', os.environ.get('DATABASE_HOST', 'localhost'))
    port = int(os.environ.get('DB_PORT', os.environ.get('DATABASE_PORT', '3306')))
    dbname = os.environ.get('DB_NAME', os.environ.get('DATABASE_NAME', 'synapse_example'))

    try:
        conn = pymysql.connect(host=host, user=user, password=password, port=port)
        cur = conn.cursor()
        cur.execute(f"CREATE DATABASE IF NOT EXISTS `{dbname}` DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;")
        conn.commit()
        cur.close()
        conn.close()
        print('Database ensured:', dbname)
    except Exception as e:
        print('Could not create database:', e)
        sys.exit(2)

if __name__ == '__main__':
    main()
