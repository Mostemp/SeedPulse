import os
from sqlalchemy import create_engine, text

# Get URL from .env
from dotenv import load_dotenv
load_dotenv()

db_url = os.environ.get('DATABASE_URL')
if "?pgbouncer=true" in db_url:
    db_url = db_url.replace("?pgbouncer=true", "")

engine = create_engine(db_url)

with engine.begin() as conn:
    print("Creating ENUM Role...")
    try:
        conn.execute(text("CREATE TYPE \"Role\" AS ENUM ('SUPERADMIN', 'STAFF', 'AGRONOMIST');"))
    except Exception as e:
        print("Enum might already exist:", e)

    print("Creating User table...")
    conn.execute(text("""
        CREATE TABLE IF NOT EXISTS "User" (
            "id" SERIAL NOT NULL,
            "email" TEXT NOT NULL,
            "password" TEXT NOT NULL,
            "name" TEXT NOT NULL,
            "role" "Role" NOT NULL DEFAULT 'STAFF',
            "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
            "updatedAt" TIMESTAMP(3) NOT NULL,
            CONSTRAINT "User_pkey" PRIMARY KEY ("id")
        );
    """))
    
    print("Creating unique index on email...")
    try:
        conn.execute(text("CREATE UNIQUE INDEX \"User_email_key\" ON \"User\"(\"email\");"))
    except Exception as e:
        print("Index might already exist:", e)

print("Successfully created User table and Role enum in Supabase!")
