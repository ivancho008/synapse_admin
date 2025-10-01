-- Create database (run in MariaDB)
CREATE DATABASE IF NOT EXISTS synapse_example CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE synapse_example;

-- Tables will be created by SQLAlchemy/migrations, but here are starter inserts for testing if using raw SQL.
-- Example: (you can create a test user by inserting with hashed password using flask shell)
