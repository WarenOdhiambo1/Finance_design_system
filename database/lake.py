import duckdb
import pandas as pd
from typing import Dict, List, Optional
import os
from datetime import datetime

class Lake:
    """Manages DuckDB for high-speed tick storage"""
    
    def __init__(self, db_path: str = 'titanflow.duckdb'):
        self.db_path = db_path
        self.conn = duckdb.connect(db_path)
        self._initialize_tables()
    
    def _initialize_tables(self):
        """Initialize database tables"""
        
        # Tick data table
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS tick_data (
                symbol VARCHAR,
                timestamp TIMESTAMP,
                bid DOUBLE,
                ask DOUBLE,
                volume DOUBLE,
                PRIMARY KEY (symbol, timestamp)
            )
        """)
        
        # OHLCV data table
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS ohlcv_data (
                symbol VARCHAR,
                timeframe VARCHAR,
                timestamp TIMESTAMP,
                open DOUBLE,
                high DOUBLE,
                low DOUBLE,
                close DOUBLE,
                volume DOUBLE,
                PRIMARY KEY (symbol, timeframe, timestamp)
            )
        """)
        
        # Strategy signals table
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS strategy_signals (
                id INTEGER PRIMARY KEY,
                strategy_name VARCHAR,
                symbol VARCHAR,
                timestamp TIMESTAMP,
                signal VARCHAR,
                strength DOUBLE,
                metadata JSON
            )
        """)
        
        # Portfolio positions table
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS portfolio_positions (
                id INTEGER PRIMARY KEY,
                symbol VARCHAR,
                position_size DOUBLE,
                entry_price DOUBLE,
                current_price DOUBLE,
                pnl DOUBLE,
                timestamp TIMESTAMP
            )
        """)
        
        # Create indexes for performance
        self.conn.execute("CREATE INDEX IF NOT EXISTS idx_tick_symbol_time ON tick_data(symbol, timestamp)")
        self.conn.execute("CREATE INDEX IF NOT EXISTS idx_ohlcv_symbol_time ON ohlcv_data(symbol, timestamp)")
        self.conn.execute("CREATE INDEX IF NOT EXISTS idx_signals_strategy_time ON strategy_signals(strategy_name, timestamp)")
    
    def store_tick_data(self, symbol: str, tick_data: List[Dict]) -> bool:
        """Store tick data efficiently"""
        try:
            df = pd.DataFrame(tick_data)
            df['symbol'] = symbol
            
            # Use DuckDB's efficient INSERT
            self.conn.execute("""
                INSERT OR REPLACE INTO tick_data 
                SELECT * FROM df
            """)
            
            return True
        except Exception as e:
            print(f"Failed to store tick data: {e}")
            return False
    
    def store_ohlcv_data(self, symbol: str, timeframe: str, ohlcv_data: pd.DataFrame) -> bool:
        """Store OHLCV data"""
        try:
            df = ohlcv_data.copy()
            df['symbol'] = symbol
            df['timeframe'] = timeframe
            
            self.conn.execute("""
                INSERT OR REPLACE INTO ohlcv_data 
                SELECT * FROM df
            """)
            
            return True
        except Exception as e:
            print(f"Failed to store OHLCV data: {e}")
            return False
    
    def get_ohlcv_data(self, symbol: str, timeframe: str, 
                      start_time: Optional[datetime] = None,
                      end_time: Optional[datetime] = None,
                      limit: int = 1000) -> pd.DataFrame:
        """Retrieve OHLCV data with optional time filtering"""
        try:
            query = """
                SELECT timestamp, open, high, low, close, volume
                FROM ohlcv_data 
                WHERE symbol = ? AND timeframe = ?
            """
            params = [symbol, timeframe]
            
            if start_time:
                query += " AND timestamp >= ?"
                params.append(start_time)
            
            if end_time:
                query += " AND timestamp <= ?"
                params.append(end_time)
            
            query += " ORDER BY timestamp DESC LIMIT ?"
            params.append(limit)
            
            return self.conn.execute(query, params).df()
            
        except Exception as e:
            print(f"Failed to retrieve OHLCV data: {e}")
            return pd.DataFrame()
    
    def store_strategy_signal(self, strategy_name: str, symbol: str, 
                            signal: str, strength: float, 
                            metadata: Dict = None) -> bool:
        """Store strategy signal"""
        try:
            self.conn.execute("""
                INSERT INTO strategy_signals 
                (strategy_name, symbol, timestamp, signal, strength, metadata)
                VALUES (?, ?, ?, ?, ?, ?)
            """, [strategy_name, symbol, datetime.now(), signal, strength, 
                  str(metadata) if metadata else None])
            
            return True
        except Exception as e:
            print(f"Failed to store strategy signal: {e}")
            return False
    
    def get_strategy_signals(self, strategy_name: str, 
                           symbol: Optional[str] = None,
                           limit: int = 100) -> pd.DataFrame:
        """Retrieve strategy signals"""
        try:
            query = """
                SELECT * FROM strategy_signals 
                WHERE strategy_name = ?
            """
            params = [strategy_name]
            
            if symbol:
                query += " AND symbol = ?"
                params.append(symbol)
            
            query += " ORDER BY timestamp DESC LIMIT ?"
            params.append(limit)
            
            return self.conn.execute(query, params).df()
            
        except Exception as e:
            print(f"Failed to retrieve strategy signals: {e}")
            return pd.DataFrame()
    
    def update_portfolio_position(self, symbol: str, position_size: float,
                                entry_price: float, current_price: float) -> bool:
        """Update portfolio position"""
        try:
            pnl = (current_price - entry_price) * position_size
            
            self.conn.execute("""
                INSERT OR REPLACE INTO portfolio_positions 
                (symbol, position_size, entry_price, current_price, pnl, timestamp)
                VALUES (?, ?, ?, ?, ?, ?)
            """, [symbol, position_size, entry_price, current_price, pnl, datetime.now()])
            
            return True
        except Exception as e:
            print(f"Failed to update portfolio position: {e}")
            return False
    
    def get_portfolio_positions(self) -> pd.DataFrame:
        """Get current portfolio positions"""
        try:
            return self.conn.execute("""
                SELECT * FROM portfolio_positions 
                ORDER BY timestamp DESC
            """).df()
        except Exception as e:
            print(f"Failed to retrieve portfolio positions: {e}")
            return pd.DataFrame()
    
    def get_performance_metrics(self, start_date: datetime, end_date: datetime) -> Dict:
        """Calculate performance metrics"""
        try:
            # Total PnL
            total_pnl = self.conn.execute("""
                SELECT SUM(pnl) as total_pnl 
                FROM portfolio_positions 
                WHERE timestamp BETWEEN ? AND ?
            """, [start_date, end_date]).fetchone()[0] or 0
            
            # Number of trades
            trade_count = self.conn.execute("""
                SELECT COUNT(*) as trade_count 
                FROM strategy_signals 
                WHERE timestamp BETWEEN ? AND ? 
                AND signal IN ('BUY', 'SELL')
            """, [start_date, end_date]).fetchone()[0] or 0
            
            # Win rate
            winning_trades = self.conn.execute("""
                SELECT COUNT(*) as winning_trades 
                FROM portfolio_positions 
                WHERE timestamp BETWEEN ? AND ? AND pnl > 0
            """, [start_date, end_date]).fetchone()[0] or 0
            
            win_rate = (winning_trades / trade_count * 100) if trade_count > 0 else 0
            
            return {
                'total_pnl': float(total_pnl),
                'trade_count': int(trade_count),
                'win_rate': float(win_rate),
                'avg_pnl_per_trade': float(total_pnl / trade_count) if trade_count > 0 else 0
            }
            
        except Exception as e:
            print(f"Failed to calculate performance metrics: {e}")
            return {}
    
    def cleanup_old_data(self, days_to_keep: int = 30):
        """Clean up old data to manage database size"""
        try:
            cutoff_date = datetime.now() - pd.Timedelta(days=days_to_keep)
            
            # Clean old tick data
            self.conn.execute("""
                DELETE FROM tick_data 
                WHERE timestamp < ?
            """, [cutoff_date])
            
            # Clean old signals (keep longer for analysis)
            signal_cutoff = datetime.now() - pd.Timedelta(days=days_to_keep * 3)
            self.conn.execute("""
                DELETE FROM strategy_signals 
                WHERE timestamp < ?
            """, [signal_cutoff])
            
            # Vacuum to reclaim space
            self.conn.execute("VACUUM")
            
        except Exception as e:
            print(f"Failed to cleanup old data: {e}")
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()