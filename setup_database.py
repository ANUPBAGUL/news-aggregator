import psycopg2
from psycopg2 import sql

# Connect as postgres superuser
try:
    conn = psycopg2.connect(
        host='127.0.0.1',
        port=5432,
        user='postgres',
        password='admin'
    )
except:
    conn = psycopg2.connect(
        host='127.0.0.1',
        port=5432,
        user='postgres'
    )
conn.autocommit = True
cur = conn.cursor()

try:
    # Drop existing database if exists
    cur.execute("DROP DATABASE IF EXISTS news_aggregator")
    print("Dropped existing database")
    
    # Drop existing user if exists
    cur.execute("DROP USER IF EXISTS news_user")
    print("Dropped existing user")
    
    # Create new user
    cur.execute("CREATE USER news_user WITH PASSWORD 'news_password'")
    print("Created news_user")
    
    # Create database
    cur.execute("CREATE DATABASE news_aggregator OWNER news_user")
    print("Created news_aggregator database")
    
    # Grant privileges
    cur.execute("GRANT ALL PRIVILEGES ON DATABASE news_aggregator TO news_user")
    print("Granted privileges")
    
    cur.close()
    conn.close()
    
    # Connect to new database and create schema
    conn = psycopg2.connect(
        host='127.0.0.1',
        port=5432,
        database='news_aggregator',
        user='news_user',
        password='news_password'
    )
    conn.autocommit = True
    cur = conn.cursor()
    
    # Create tables
    cur.execute("""
        CREATE TABLE IF NOT EXISTS news_sources (
            id SERIAL PRIMARY KEY,
            name VARCHAR(100) NOT NULL,
            type VARCHAR(20) NOT NULL,
            url VARCHAR(500) NOT NULL,
            is_active BOOLEAN DEFAULT TRUE,
            last_success TIMESTAMP,
            error_count INTEGER DEFAULT 0,
            config JSONB,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    print("Created news_sources table")
    
    cur.execute("""
        CREATE TABLE IF NOT EXISTS news_articles (
            id SERIAL PRIMARY KEY,
            source_id INTEGER NOT NULL REFERENCES news_sources(id),
            title VARCHAR(500) NOT NULL,
            content TEXT,
            url VARCHAR(500) UNIQUE NOT NULL,
            published_at TIMESTAMP NOT NULL,
            collected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            content_hash VARCHAR(64) UNIQUE,
            symbols TEXT[] DEFAULT '{}',
            relevance_score FLOAT,
            impact_level VARCHAR(10),
            sentiment VARCHAR(10),
            processed BOOLEAN DEFAULT FALSE,
            archived BOOLEAN DEFAULT FALSE,
            category VARCHAR(50) DEFAULT 'stock',
            market_impact VARCHAR(20),
            event_type VARCHAR(50),
            sector VARCHAR(50),
            is_critical BOOLEAN DEFAULT FALSE,
            impact_score FLOAT DEFAULT 0.0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    print("Created news_articles table")
    
    cur.execute("""
        CREATE TABLE IF NOT EXISTS duplicate_records (
            id SERIAL PRIMARY KEY,
            original_article_id INTEGER REFERENCES news_articles(id),
            duplicate_article_id INTEGER REFERENCES news_articles(id),
            similarity_score FLOAT,
            detected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(original_article_id, duplicate_article_id)
        )
    """)
    print("Created duplicate_records table")
    
    cur.execute("""
        CREATE TABLE IF NOT EXISTS source_health (
            id SERIAL PRIMARY KEY,
            source_id INTEGER NOT NULL REFERENCES news_sources(id),
            status VARCHAR(20),
            last_check TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            error_message TEXT,
            response_time_ms INTEGER,
            articles_collected INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    print("Created source_health table")
    
    # Create indexes
    cur.execute("CREATE INDEX IF NOT EXISTS idx_symbols ON news_articles USING GIN(symbols)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_published_at ON news_articles(published_at)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_collected_at ON news_articles(collected_at)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_processed ON news_articles(processed)")
    print("Created indexes")
    
    cur.close()
    conn.close()
    
    print("\nDatabase setup completed successfully!")
    print("Connection string: postgresql://news_user:news_password@127.0.0.1:5432/news_aggregator")
    
except Exception as e:
    print(f"Error: {e}")
    cur.close()
    conn.close()
