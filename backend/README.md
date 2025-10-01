Backend (Flask) instructions
1. Create MariaDB database:
   CREATE DATABASE synapse_example;
2. Edit DATABASE_URL env var if needed, example:
   export DATABASE_URL='mysql+pymysql://root:password@localhost:3306/synapse_example'
3. Create and activate venv, install requirements:
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
4. Initialize DB and run:
   flask db init
   flask db migrate
   flask db upgrade
   flask run --port=5000
