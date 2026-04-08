import psycopg2
from config import Config

def migrate():
    # Extract DB URL from config or hardcode the default for this run
    db_url = Config.SQLALCHEMY_DATABASE_URI
    
    if not db_url:
        print("DATABASE_URL not found in environment")
        return
        
    try:
        conn = psycopg2.connect(db_url)
        cur = conn.cursor()
        
        # Add the columns if they don't exist
        print("Adding seuil_vibration...")
        cur.execute("ALTER TABLE machines ADD COLUMN IF NOT EXISTS seuil_vibration FLOAT DEFAULT 0.0;")
        
        print("Adding seuil_piece_cm...")
        cur.execute("ALTER TABLE machines ADD COLUMN IF NOT EXISTS seuil_piece_cm FLOAT DEFAULT 0.0;")
        
        print("Adding delai_mesures...")
        cur.execute("ALTER TABLE machines ADD COLUMN IF NOT EXISTS delai_mesures INTEGER DEFAULT 60;")
        
        conn.commit()
        cur.close()
        conn.close()
        print("Migration successful.")
    except Exception as e:
        print(f"Error during migration: {e}")

if __name__ == "__main__":
    migrate()
