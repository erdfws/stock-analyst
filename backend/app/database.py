"""
Database initialization and session management
"""
import aiosqlite
import os

DATABASE_PATH = "data/stock_analyst.db"

async def init_db():
    """Initialize SQLite database with required tables"""
    os.makedirs("data", exist_ok=True)
    
    async with aiosqlite.connect(DATABASE_PATH) as db:
        # Settings table
        await db.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Analysis history table
        await db.execute("""
            CREATE TABLE IF NOT EXISTS analysis_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                stock_code TEXT NOT NULL,
                market TEXT NOT NULL,
                analysis_result TEXT,
                rating TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Cache table for API responses
        await db.execute("""
            CREATE TABLE IF NOT EXISTS cache (
                cache_key TEXT PRIMARY KEY,
                data TEXT NOT NULL,
                expires_at TIMESTAMP NOT NULL
            )
        """)
        
        await db.commit()

async def get_setting(key: str, default: str = None) -> str:
    """Get a setting value from database"""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        cursor = await db.execute(
            "SELECT value FROM settings WHERE key = ?", (key,)
        )
        row = await cursor.fetchone()
        return row[0] if row else default

async def set_setting(key: str, value: str):
    """Set a setting value in database"""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute("""
            INSERT OR REPLACE INTO settings (key, value, updated_at)
            VALUES (?, ?, CURRENT_TIMESTAMP)
        """, (key, value))
        await db.commit()

async def get_all_settings() -> dict:
    """Get all settings as a dictionary"""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        cursor = await db.execute("SELECT key, value FROM settings")
        rows = await cursor.fetchall()
        return {row[0]: row[1] for row in rows}

async def save_analysis_history(stock_code: str, stock_name: str, market: str, 
                                 rating: str, analysis_result: str, analysis_type: str = "normal"):
    """Save analysis result to history
    
    Args:
        analysis_type: "normal" for regular analysis, "deep" for deep analysis
    """
    async with aiosqlite.connect(DATABASE_PATH) as db:
        # 确保 analysis_type 列存在
        try:
            cursor = await db.execute("PRAGMA table_info(analysis_history)")
            columns = [row[1] for row in await cursor.fetchall()]
            if 'analysis_type' not in columns:
                await db.execute("ALTER TABLE analysis_history ADD COLUMN analysis_type TEXT DEFAULT 'normal'")
                await db.commit()
        except:
            pass
        
        await db.execute("""
            INSERT INTO analysis_history (stock_code, stock_name, market, rating, analysis_result, analysis_type, created_at)
            VALUES (?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        """, (stock_code, stock_name, market, rating, analysis_result, analysis_type))
        await db.commit()


async def get_analysis_history(limit: int = 20) -> list:
    """Get recent analysis history"""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        # 先检查表结构，如果缺少 stock_name 列则添加
        try:
            cursor = await db.execute("PRAGMA table_info(analysis_history)")
            columns = [row[1] for row in await cursor.fetchall()]
            if 'stock_name' not in columns:
                await db.execute("ALTER TABLE analysis_history ADD COLUMN stock_name TEXT DEFAULT ''")
                await db.commit()
        except:
            pass
        
        cursor = await db.execute("""
            SELECT id, stock_code, COALESCE(stock_name, stock_code) as stock_name, 
                   market, rating, created_at, COALESCE(analysis_type, 'normal') as analysis_type
            FROM analysis_history 
            ORDER BY created_at DESC 
            LIMIT ?
        """, (limit,))
        rows = await cursor.fetchall()
        return [
            {
                "id": row[0],
                "stock_code": row[1],
                "stock_name": row[2],
                "market": row[3],
                "rating": row[4],
                "created_at": row[5],
                "analysis_type": row[6]
            }
            for row in rows
        ]

async def get_history_detail(history_id: int) -> dict:
    """Get a specific history record with full analysis result"""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        cursor = await db.execute("""
            SELECT id, stock_code, COALESCE(stock_name, stock_code) as stock_name, 
                   market, rating, analysis_result, created_at 
            FROM analysis_history 
            WHERE id = ?
        """, (history_id,))
        row = await cursor.fetchone()
        if row:
            return {
                "id": row[0],
                "stock_code": row[1],
                "stock_name": row[2],
                "market": row[3],
                "rating": row[4],
                "analysis_result": row[5],
                "created_at": row[6]
            }
        return None

async def delete_analysis_history(history_id: int):
    """Delete a specific history record"""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute("DELETE FROM analysis_history WHERE id = ?", (history_id,))
        await db.commit()

async def clear_all_history():
    """Clear all analysis history"""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute("DELETE FROM analysis_history")
        await db.commit()


# ============ 自选股 (Watchlist) ============

async def init_watchlist_table():
    """Initialize watchlist table"""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS watchlist (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                stock_code TEXT NOT NULL UNIQUE,
                stock_name TEXT,
                market TEXT,
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.commit()

async def add_to_watchlist(stock_code: str, stock_name: str = "", market: str = "A", notes: str = ""):
    """Add a stock to watchlist"""
    await init_watchlist_table()
    async with aiosqlite.connect(DATABASE_PATH) as db:
        try:
            await db.execute("""
                INSERT OR REPLACE INTO watchlist (stock_code, stock_name, market, notes, created_at)
                VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
            """, (stock_code, stock_name, market, notes))
            await db.commit()
            return True
        except Exception as e:
            print(f"Error adding to watchlist: {e}")
            return False

async def remove_from_watchlist(stock_code: str):
    """Remove a stock from watchlist"""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute("DELETE FROM watchlist WHERE stock_code = ?", (stock_code,))
        await db.commit()

async def get_watchlist() -> list:
    """Get all stocks in watchlist"""
    await init_watchlist_table()
    async with aiosqlite.connect(DATABASE_PATH) as db:
        cursor = await db.execute("""
            SELECT stock_code, stock_name, market, notes, created_at 
            FROM watchlist ORDER BY created_at DESC
        """)
        rows = await cursor.fetchall()
        return [
            {
                "stock_code": row[0],
                "stock_name": row[1],
                "market": row[2],
                "notes": row[3],
                "created_at": row[4]
            }
            for row in rows
        ]


# ============ 持仓 (Portfolio) ============

async def init_portfolio_table():
    """Initialize portfolio table"""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS portfolio (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                stock_code TEXT NOT NULL UNIQUE,
                stock_name TEXT,
                market TEXT,
                quantity INTEGER DEFAULT 0,
                cost_price REAL DEFAULT 0,
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.commit()

async def add_to_portfolio(stock_code: str, stock_name: str = "", market: str = "A", 
                           quantity: int = 0, cost_price: float = 0, notes: str = ""):
    """Add or update a position in portfolio"""
    await init_portfolio_table()
    async with aiosqlite.connect(DATABASE_PATH) as db:
        try:
            await db.execute("""
                INSERT OR REPLACE INTO portfolio 
                (stock_code, stock_name, market, quantity, cost_price, notes, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            """, (stock_code, stock_name, market, quantity, cost_price, notes))
            await db.commit()
            return True
        except Exception as e:
            print(f"Error adding to portfolio: {e}")
            return False

async def remove_from_portfolio(stock_code: str):
    """Remove a position from portfolio"""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute("DELETE FROM portfolio WHERE stock_code = ?", (stock_code,))
        await db.commit()

async def get_portfolio() -> list:
    """Get all positions in portfolio"""
    await init_portfolio_table()
    async with aiosqlite.connect(DATABASE_PATH) as db:
        cursor = await db.execute("""
            SELECT stock_code, stock_name, market, quantity, cost_price, notes, updated_at 
            FROM portfolio ORDER BY updated_at DESC
        """)
        rows = await cursor.fetchall()
        return [
            {
                "stock_code": row[0],
                "stock_name": row[1],
                "market": row[2],
                "quantity": row[3],
                "cost_price": row[4],
                "notes": row[5],
                "updated_at": row[6]
            }
            for row in rows
        ]

async def update_portfolio_position(stock_code: str, quantity: int = None, cost_price: float = None, notes: str = None):
    """Update an existing position"""
    await init_portfolio_table()
    async with aiosqlite.connect(DATABASE_PATH) as db:
        updates = []
        params = []
        if quantity is not None:
            updates.append("quantity = ?")
            params.append(quantity)
        if cost_price is not None:
            updates.append("cost_price = ?")
            params.append(cost_price)
        if notes is not None:
            updates.append("notes = ?")
            params.append(notes)
        
        if updates:
            updates.append("updated_at = CURRENT_TIMESTAMP")
            params.append(stock_code)
            await db.execute(
                f"UPDATE portfolio SET {', '.join(updates)} WHERE stock_code = ?",
                params
            )
            await db.commit()


