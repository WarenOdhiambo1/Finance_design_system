import ccxt
import pandas as pd
import numpy as np
from typing import Dict, Optional, List
import time
import random

try:
    import MetaTrader5 as mt5
    MT5_AVAILABLE = True
except ImportError:
    MT5_AVAILABLE = False

class Bridge:
    """Unified interface for Binance (API) and HFM (MT5)"""
    
    def __init__(self):
        self.binance = None
        self.mt5_connected = False
        self.active_broker = None
        
    def connect_binance(self, api_key: str, secret: str, testnet: bool = True) -> bool:
        """Connect to Binance exchange"""
        try:
            self.binance = ccxt.binance({
                'apiKey': api_key,
                'secret': secret,
                'sandbox': testnet,
                'enableRateLimit': True,
            })
            self.binance.load_markets()
            self.active_broker = 'binance'
            return True
        except Exception as e:
            print(f"Binance connection failed: {e}")
            return False
    
    def connect_mt5(self, login: int, password: str, server: str) -> bool:
        """Connect to MT5 (HFM)"""
        if not MT5_AVAILABLE:
            print("MetaTrader5 not available on this system")
            return False
            
        try:
            if not mt5.initialize():
                print("MT5 initialization failed")
                return False
            
            # Stealth timing - randomized sleep
            time.sleep(random.uniform(1.5, 3.0))
            
            authorized = mt5.login(login, password=password, server=server)
            if authorized:
                self.mt5_connected = True
                self.active_broker = 'mt5'
                return True
            else:
                print("MT5 login failed")
                return False
        except Exception as e:
            print(f"MT5 connection failed: {e}")
            return False
    
    def get_ohlcv(self, symbol: str, timeframe: str = '1h', limit: int = 100) -> pd.DataFrame:
        """Get OHLCV data from active broker"""
        if self.active_broker == 'binance' and self.binance:
            return self._get_binance_ohlcv(symbol, timeframe, limit)
        elif self.active_broker == 'mt5' and self.mt5_connected:
            return self._get_mt5_ohlcv(symbol, timeframe, limit)
        else:
            return self._generate_mock_data(symbol, limit)
    
    def _get_binance_ohlcv(self, symbol: str, timeframe: str, limit: int) -> pd.DataFrame:
        """Get OHLCV from Binance"""
        try:
            ohlcv = self.binance.fetch_ohlcv(symbol, timeframe, limit=limit)
            df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            return df
        except Exception as e:
            print(f"Binance OHLCV fetch failed: {e}")
            return self._generate_mock_data(symbol, limit)
    
    def _get_mt5_ohlcv(self, symbol: str, timeframe: str, limit: int) -> pd.DataFrame:
        """Get OHLCV from MT5"""
        try:
            # Convert timeframe
            tf_map = {
                '1m': mt5.TIMEFRAME_M1,
                '5m': mt5.TIMEFRAME_M5,
                '15m': mt5.TIMEFRAME_M15,
                '1h': mt5.TIMEFRAME_H1,
                '4h': mt5.TIMEFRAME_H4,
                '1d': mt5.TIMEFRAME_D1
            }
            
            mt5_timeframe = tf_map.get(timeframe, mt5.TIMEFRAME_H1)
            rates = mt5.copy_rates_from_pos(symbol, mt5_timeframe, 0, limit)
            
            if rates is not None:
                df = pd.DataFrame(rates)
                df['timestamp'] = pd.to_datetime(df['time'], unit='s')
                return df[['timestamp', 'open', 'high', 'low', 'close', 'tick_volume']].rename(
                    columns={'tick_volume': 'volume'})
            else:
                return self._generate_mock_data(symbol, limit)
        except Exception as e:
            print(f"MT5 OHLCV fetch failed: {e}")
            return self._generate_mock_data(symbol, limit)
    
    def _generate_mock_data(self, symbol: str, limit: int) -> pd.DataFrame:
        """Generate mock OHLCV data for testing"""
        np.random.seed(42)
        
        # Generate realistic price movement
        base_price = 50000 if 'BTC' in symbol.upper() else 1.1
        returns = np.random.normal(0, 0.02, limit)
        prices = [base_price]
        
        for ret in returns:
            prices.append(prices[-1] * (1 + ret))
        
        data = []
        for i in range(limit):
            open_price = prices[i]
            close_price = prices[i + 1]
            high_price = max(open_price, close_price) * (1 + abs(np.random.normal(0, 0.01)))
            low_price = min(open_price, close_price) * (1 - abs(np.random.normal(0, 0.01)))
            volume = np.random.uniform(1000, 10000)
            
            data.append({
                'timestamp': pd.Timestamp.now() - pd.Timedelta(hours=limit-i),
                'open': open_price,
                'high': high_price,
                'low': low_price,
                'close': close_price,
                'volume': volume
            })
        
        return pd.DataFrame(data)
    
    def place_order(self, symbol: str, side: str, amount: float, price: Optional[float] = None) -> Dict:
        """Place order through active broker"""
        if self.active_broker == 'binance' and self.binance:
            return self._place_binance_order(symbol, side, amount, price)
        elif self.active_broker == 'mt5' and self.mt5_connected:
            return self._place_mt5_order(symbol, side, amount, price)
        else:
            return {'status': 'error', 'message': 'No active broker connection'}
    
    def _place_binance_order(self, symbol: str, side: str, amount: float, price: Optional[float]) -> Dict:
        """Place order on Binance"""
        try:
            if price:
                order = self.binance.create_limit_order(symbol, side, amount, price)
            else:
                order = self.binance.create_market_order(symbol, side, amount)
            return {'status': 'success', 'order': order}
        except Exception as e:
            return {'status': 'error', 'message': str(e)}
    
    def _place_mt5_order(self, symbol: str, side: str, amount: float, price: Optional[float]) -> Dict:
        """Place order on MT5"""
        try:
            order_type = mt5.ORDER_TYPE_BUY if side.lower() == 'buy' else mt5.ORDER_TYPE_SELL
            
            if price:
                order_type = mt5.ORDER_TYPE_BUY_LIMIT if side.lower() == 'buy' else mt5.ORDER_TYPE_SELL_LIMIT
            
            request = {
                "action": mt5.TRADE_ACTION_DEAL,
                "symbol": symbol,
                "volume": amount,
                "type": order_type,
                "price": price or mt5.symbol_info_tick(symbol).ask,
                "deviation": 20,
                "magic": 234000,
                "comment": "TitanFlow order",
                "type_time": mt5.ORDER_TIME_GTC,
                "type_filling": mt5.ORDER_FILLING_IOC,
            }
            
            result = mt5.order_send(request)
            if result.retcode == mt5.TRADE_RETCODE_DONE:
                return {'status': 'success', 'order': result}
            else:
                return {'status': 'error', 'message': f'Order failed: {result.retcode}'}
        except Exception as e:
            return {'status': 'error', 'message': str(e)}
    
    def get_balance(self) -> Dict:
        """Get account balance"""
        if self.active_broker == 'binance' and self.binance:
            try:
                balance = self.binance.fetch_balance()
                return {'status': 'success', 'balance': balance}
            except Exception as e:
                return {'status': 'error', 'message': str(e)}
        elif self.active_broker == 'mt5' and self.mt5_connected:
            try:
                account_info = mt5.account_info()
                return {
                    'status': 'success', 
                    'balance': {
                        'total': account_info.balance,
                        'equity': account_info.equity,
                        'margin': account_info.margin
                    }
                }
            except Exception as e:
                return {'status': 'error', 'message': str(e)}
        else:
            return {'status': 'error', 'message': 'No active broker connection'}
    
    def disconnect(self):
        """Disconnect from all brokers"""
        if self.mt5_connected and MT5_AVAILABLE:
            mt5.shutdown()
            self.mt5_connected = False
        
        self.binance = None
        self.active_broker = None