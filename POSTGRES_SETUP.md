# PostgreSQL Setup Instructions

## Step 1: Open PostgreSQL Command Line

1. Find PostgreSQL installation (usually in Program Files)
2. Open Command Prompt
3. Navigate to PostgreSQL bin directory:
   ```
   cd "C:\Program Files\PostgreSQL\15\bin"
   ```

## Step 2: Connect as postgres user

```
psql -U postgres
```

When prompted, enter the postgres password you set during installation.

## Step 3: Create news_user

```sql
CREATE USER news_user WITH PASSWORD 'news_password';
```

## Step 4: Create database

```sql
CREATE DATABASE news_aggregator OWNER news_user;
```

## Step 5: Grant privileges

```sql
GRANT ALL PRIVILEGES ON DATABASE news_aggregator TO news_user;
```

## Step 6: Exit psql

```sql
\q
```

## Step 7: Verify connection

```
psql -U news_user -d news_aggregator -c "SELECT 1;"
```

Should return: 1

## Step 8: Run migration

```
cd "d:\Projects\News agreegator"
python migrate.py
```

---

## Alternative: Using pgAdmin

1. Open pgAdmin
2. Right-click "Databases" > Create > Database
3. Name: news_aggregator
4. Owner: postgres
5. Create
6. Right-click "Login/Group Roles" > Create > Login/Group Role
7. Name: news_user
8. Password: news_password
9. Privileges: Can login (ON)
10. Save
11. Right-click news_aggregator > Properties > Security
12. Grant all privileges to news_user

Then run: python migrate.py
