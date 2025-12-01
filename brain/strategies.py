import pandas as pd
import numpy as np
from smartmoneyconcepts import smc
import trendln
from abc import ABC, abstractmethod

class BaseStrategy(ABC):
    def __init__(self, name: str):
        self.name = name
        self.active = False
        
    @abstractmethod
    def analyze(self, data: pd.DataFrame) -> dict:
        pass
    
    @abstractmethod
    def generate_signal(self, analysis: dict) -> str:
        pass

class WhaleHunter(BaseStrategy):
    """Uses SmartMoneyConcepts for Order Block detection"""
    
    def __init__(self):
        super().__init__("WhaleHunter")
        
    def analyze(self, data: pd.DataFrame) -> dict:
        """Detect order blocks using smart money concepts"""
        try:
            # Calculate order blocks
            ob_data = smc.ob(data, swing_highs_lows=True)
            
            # Find liquidity zones
            liquidity = smc.liquidity(data)
            
            # Calculate fair value gaps
            fvg = smc.fvg(data)
            
            return {
                'order_blocks': ob_data,
                'liquidity_zones': liquidity,
                'fair_value_gaps': fvg,
                'strength': self._calculate_strength(ob_data, liquidity)
            }
        except Exception as e:
            return {'error': str(e), 'strength': 0}
    
    def generate_signal(self, analysis: dict) -> str:
        """Generate trading signal based on order block analysis"""
        if 'error' in analysis:
            return 'HOLD'
            
        strength = analysis.get('strength', 0)
        
        if strength > 0.7:
            return 'BUY'
        elif strength < -0.7:
            return 'SELL'
        else:
            return 'HOLD'
    
    def _calculate_strength(self, order_blocks, liquidity) -> float:
        """Calculate signal strength from order blocks and liquidity"""
        if order_blocks is None or liquidity is None:
            return 0
        
        # Simplified strength calculation
        ob_strength = len(order_blocks) * 0.1 if hasattr(order_blocks, '__len__') else 0
        liq_strength = len(liquidity) * 0.1 if hasattr(liquidity, '__len__') else 0
        
        return min(max(ob_strength + liq_strength - 0.5, -1), 1)

class VectorBreakout(BaseStrategy):
    """Uses Trendln for geometric resistance breaks"""
    
    def __init__(self):
        super().__init__("VectorBreakout")
        
    def analyze(self, data: pd.DataFrame) -> dict:
        """Detect breakouts using trendline analysis"""
        try:
            highs = data['high'].values
            lows = data['low'].values
            closes = data['close'].values
            
            # Calculate support and resistance lines
            mins, maxs = trendln.calc_support_resistance(closes)
            
            # Get trendlines
            sup_trend = trendln.calc_trend_lines(mins, closes)
            res_trend = trendln.calc_trend_lines(maxs, closes)
            
            current_price = closes[-1]
            
            return {
                'support_lines': sup_trend,
                'resistance_lines': res_trend,
                'current_price': current_price,
                'breakout_strength': self._calculate_breakout_strength(current_price, sup_trend, res_trend)
            }
        except Exception as e:
            return {'error': str(e), 'breakout_strength': 0}
    
    def generate_signal(self, analysis: dict) -> str:
        """Generate signal based on trendline breakouts"""
        if 'error' in analysis:
            return 'HOLD'
            
        strength = analysis.get('breakout_strength', 0)
        
        if strength > 0.6:
            return 'BUY'
        elif strength < -0.6:
            return 'SELL'
        else:
            return 'HOLD'
    
    def _calculate_breakout_strength(self, price, support, resistance) -> float:
        """Calculate breakout strength"""
        if not support or not resistance:
            return 0
        
        # Simplified breakout detection
        sup_break = 1 if price < min(support) * 0.99 else 0
        res_break = 1 if price > max(resistance) * 1.01 else 0
        
        return res_break - sup_break

class LiquiditySweep(BaseStrategy):
    """Detects false breakouts and liquidity sweeps"""
    
    def __init__(self):
        super().__init__("LiquiditySweep")
        self.lookback = 20
        
    def analyze(self, data: pd.DataFrame) -> dict:
        """Detect liquidity sweeps and false breakouts"""
        try:
            closes = data['close'].values
            highs = data['high'].values
            lows = data['low'].values
            volumes = data.get('volume', pd.Series([1] * len(data))).values
            
            # Calculate recent highs/lows
            recent_high = np.max(highs[-self.lookback:])
            recent_low = np.min(lows[-self.lookback:])
            current_price = closes[-1]
            
            # Volume analysis
            avg_volume = np.mean(volumes[-self.lookback:])
            current_volume = volumes[-1]
            
            # Detect sweep patterns
            sweep_signal = self._detect_sweep(current_price, recent_high, recent_low, 
                                            current_volume, avg_volume)
            
            return {
                'recent_high': recent_high,
                'recent_low': recent_low,
                'current_price': current_price,
                'volume_ratio': current_volume / avg_volume if avg_volume > 0 else 1,
                'sweep_strength': sweep_signal
            }
        except Exception as e:
            return {'error': str(e), 'sweep_strength': 0}
    
    def generate_signal(self, analysis: dict) -> str:
        """Generate signal based on liquidity sweep detection"""
        if 'error' in analysis:
            return 'HOLD'
            
        strength = analysis.get('sweep_strength', 0)
        
        if strength > 0.5:
            return 'BUY'
        elif strength < -0.5:
            return 'SELL'
        else:
            return 'HOLD'
    
    def _detect_sweep(self, price, high, low, volume, avg_volume) -> float:
        """Detect liquidity sweep patterns"""
        # False breakout above resistance with low volume
        if price > high * 1.001 and volume < avg_volume * 0.8:
            return -0.7  # Bearish sweep
        
        # False breakdown below support with low volume
        if price < low * 0.999 and volume < avg_volume * 0.8:
            return 0.7   # Bullish sweep
        
        return 0