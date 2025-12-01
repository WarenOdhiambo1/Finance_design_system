import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from typing import Dict, List

class Dashboard:
    """Dark-mode Plotly interface with Nunito font"""
    
    def __init__(self):
        self.theme = {
            'bg_color': '#0E1117',
            'paper_color': '#262730',
            'text_color': '#FAFAFA',
            'grid_color': '#2F3349',
            'font_family': 'Nunito, sans-serif'
        }
        
    def render(self):
        """Render main dashboard"""
        # Market overview
        self._render_market_overview()
        
        # Strategy performance
        self._render_strategy_performance()
        
        # Portfolio allocation
        self._render_portfolio_allocation()
        
        # Risk metrics
        self._render_risk_metrics()
    
    def _render_market_overview(self):
        """Render market overview section"""
        st.subheader("📊 Market Overview")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("BTC/USD", "45,230", "2.3%", delta_color="normal")
        with col2:
            st.metric("EUR/USD", "1.0845", "-0.1%", delta_color="inverse")
        with col3:
            st.metric("Portfolio Value", "$125,430", "1.8%")
        with col4:
            st.metric("Daily P&L", "$2,340", "0.9%")
    
    def _render_strategy_performance(self):
        """Render strategy performance charts"""
        st.subheader("🎯 Strategy Performance")
        
        # Mock performance data
        dates = pd.date_range(start='2024-01-01', periods=30, freq='D')
        whale_performance = [100 + i * 0.5 + (i % 3) * 0.2 for i in range(30)]
        vector_performance = [100 + i * 0.3 + (i % 5) * 0.3 for i in range(30)]
        liquidity_performance = [100 + i * 0.4 + (i % 4) * 0.1 for i in range(30)]
        
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=dates, y=whale_performance,
            mode='lines', name='WhaleHunter',
            line=dict(color='#00D4AA', width=2)
        ))
        
        fig.add_trace(go.Scatter(
            x=dates, y=vector_performance,
            mode='lines', name='VectorBreakout',
            line=dict(color='#FF6B6B', width=2)
        ))
        
        fig.add_trace(go.Scatter(
            x=dates, y=liquidity_performance,
            mode='lines', name='LiquiditySweep',
            line=dict(color='#4ECDC4', width=2)
        ))
        
        fig.update_layout(
            plot_bgcolor=self.theme['bg_color'],
            paper_bgcolor=self.theme['paper_color'],
            font_color=self.theme['text_color'],
            font_family=self.theme['font_family'],
            xaxis=dict(gridcolor=self.theme['grid_color']),
            yaxis=dict(gridcolor=self.theme['grid_color']),
            title="Strategy Performance (30 Days)",
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    def _render_portfolio_allocation(self):
        """Render portfolio allocation pie chart"""
        st.subheader("💼 Portfolio Allocation")
        
        # Mock allocation data
        allocation = {
            'BTC/USD': 35,
            'EUR/USD': 25,
            'GBP/USD': 20,
            'Gold': 15,
            'Oil': 5
        }
        
        fig = go.Figure(data=[go.Pie(
            labels=list(allocation.keys()),
            values=list(allocation.values()),
            hole=0.4,
            marker_colors=['#00D4AA', '#FF6B6B', '#4ECDC4', '#FFD93D', '#6BCF7F']
        )])
        
        fig.update_layout(
            plot_bgcolor=self.theme['bg_color'],
            paper_bgcolor=self.theme['paper_color'],
            font_color=self.theme['text_color'],
            font_family=self.theme['font_family'],
            title="Current Allocation",
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    def _render_risk_metrics(self):
        """Render risk metrics dashboard"""
        st.subheader("⚠️ Risk Metrics")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # VaR chart
            var_data = [0.02, 0.015, 0.025, 0.018, 0.022, 0.019, 0.016]
            dates = pd.date_range(start='2024-01-01', periods=7, freq='D')
            
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=dates, y=var_data,
                mode='lines+markers',
                name='Daily VaR',
                line=dict(color='#FF6B6B', width=2)
            ))
            
            fig.update_layout(
                plot_bgcolor=self.theme['bg_color'],
                paper_bgcolor=self.theme['paper_color'],
                font_color=self.theme['text_color'],
                font_family=self.theme['font_family'],
                title="Value at Risk (95%)",
                height=300
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Risk metrics table
            risk_metrics = pd.DataFrame({
                'Metric': ['Sharpe Ratio', 'Max Drawdown', 'Volatility', 'Beta'],
                'Value': [1.45, '-3.2%', '12.8%', 0.85],
                'Status': ['Good', 'Acceptable', 'Low', 'Stable']
            })
            
            st.dataframe(
                risk_metrics,
                use_container_width=True,
                hide_index=True
            )
    
    def create_candlestick_chart(self, data: pd.DataFrame, title: str = "Price Chart") -> go.Figure:
        """Create candlestick chart with drawing tools"""
        fig = go.Figure(data=[go.Candlestick(
            x=data['timestamp'],
            open=data['open'],
            high=data['high'],
            low=data['low'],
            close=data['close'],
            name="OHLC"
        )])
        
        fig.update_layout(
            plot_bgcolor=self.theme['bg_color'],
            paper_bgcolor=self.theme['paper_color'],
            font_color=self.theme['text_color'],
            font_family=self.theme['font_family'],
            title=title,
            xaxis_rangeslider_visible=False,
            dragmode='drawline',  # Enable drawing tools
            newshape=dict(line_color='cyan'),
            height=500
        )
        
        # Add drawing tools config
        fig.update_layout(
            modebar_add=['drawline', 'drawopenpath', 'drawclosedpath', 
                        'drawcircle', 'drawrect', 'eraseshape']
        )
        
        return fig