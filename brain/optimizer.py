import pandas as pd
import numpy as np
import riskfolio as rp
from typing import Dict, List, Optional

class Optimizer:
    """Uses Riskfolio-Lib for Hierarchical Risk Parity (HRP) allocation"""
    
    def __init__(self):
        self.portfolio = None
        self.weights = None
        
    def optimize_portfolio(self, returns: pd.DataFrame, method: str = 'HRP') -> Dict:
        """Optimize portfolio using specified method"""
        try:
            # Create portfolio object
            port = rp.Portfolio(returns=returns)
            
            # Calculate risk measures
            port.assets_stats(method_mu='hist', method_cov='hist')
            
            if method == 'HRP':
                # Hierarchical Risk Parity
                weights = port.optimization(model='HRP', codependence='pearson', 
                                          linkage='single', max_k=10, leaf_order=True)
            elif method == 'HERC':
                # Hierarchical Equal Risk Contribution
                weights = port.optimization(model='HERC', codependence='pearson',
                                          linkage='single', max_k=10, leaf_order=True)
            else:
                # Mean-Variance optimization
                weights = port.optimization(model='Classic', rm='MV', obj='Sharpe',
                                          rf=0.02, l=0)
            
            self.weights = weights
            self.portfolio = port
            
            # Calculate portfolio metrics
            metrics = self._calculate_metrics(returns, weights)
            
            return {
                'status': 'success',
                'weights': weights.to_dict(),
                'metrics': metrics
            }
            
        except Exception as e:
            return {'status': 'error', 'message': str(e)}
    
    def adjust_for_volatility(self, weights: Dict[str, float], 
                            volatility: float, threshold: float = 0.5) -> Dict[str, float]:
        """Adjust position sizes based on volatility threshold"""
        if volatility > threshold:
            # Reduce position sizes proportionally
            reduction_factor = threshold / volatility
            adjusted_weights = {k: v * reduction_factor for k, v in weights.items()}
            
            # Normalize to ensure sum equals 1
            total_weight = sum(adjusted_weights.values())
            if total_weight > 0:
                adjusted_weights = {k: v / total_weight for k, v in adjusted_weights.items()}
            
            return adjusted_weights
        
        return weights
    
    def calculate_position_sizes(self, weights: Dict[str, float], 
                               total_capital: float, 
                               max_lot_size: float = 1.0) -> Dict[str, float]:
        """Calculate actual position sizes from weights"""
        position_sizes = {}
        
        for asset, weight in weights.items():
            position_value = total_capital * weight
            # Convert to lot size (simplified)
            lot_size = min(position_value / 100000, max_lot_size)  # Assuming 100k per lot
            position_sizes[asset] = max(0.01, lot_size)  # Minimum 0.01 lot
        
        return position_sizes
    
    def _calculate_metrics(self, returns: pd.DataFrame, weights: pd.Series) -> Dict:
        """Calculate portfolio performance metrics"""
        try:
            # Portfolio returns
            portfolio_returns = (returns * weights).sum(axis=1)
            
            # Calculate metrics
            annual_return = portfolio_returns.mean() * 252
            annual_volatility = portfolio_returns.std() * np.sqrt(252)
            sharpe_ratio = annual_return / annual_volatility if annual_volatility > 0 else 0
            
            # Maximum drawdown
            cumulative = (1 + portfolio_returns).cumprod()
            running_max = cumulative.expanding().max()
            drawdown = (cumulative - running_max) / running_max
            max_drawdown = drawdown.min()
            
            return {
                'annual_return': float(annual_return),
                'annual_volatility': float(annual_volatility),
                'sharpe_ratio': float(sharpe_ratio),
                'max_drawdown': float(max_drawdown)
            }
        except Exception as e:
            return {'error': str(e)}
    
    def rebalance_check(self, current_weights: Dict[str, float], 
                       target_weights: Dict[str, float], 
                       threshold: float = 0.05) -> bool:
        """Check if portfolio needs rebalancing"""
        for asset in target_weights:
            current = current_weights.get(asset, 0)
            target = target_weights[asset]
            
            if abs(current - target) > threshold:
                return True
        
        return False