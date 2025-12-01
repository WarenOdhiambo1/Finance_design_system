import streamlit as st
import pandas as pd
from ui.dashboard import Dashboard
from brain.strategies import WhaleHunter, VectorBreakout, LiquiditySweep
from brain.optimizer import Optimizer
from connectors.bridge import Bridge
from core.session_manager import SessionManager

st.set_page_config(
    page_title="TitanFlow",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

def main():
    st.title("⚡ TitanFlow - Institutional Algorithmic Trading")
    
    # Initialize components
    if 'bridge' not in st.session_state:
        st.session_state.bridge = Bridge()
    if 'session_manager' not in st.session_state:
        st.session_state.session_manager = SessionManager()
    
    # Sidebar controls
    with st.sidebar:
        st.header("Strategy Controls")
        
        # Strategy toggles
        whale_active = st.checkbox("WhaleHunter", value=False)
        vector_active = st.checkbox("VectorBreakout", value=False)
        liquidity_active = st.checkbox("LiquiditySweep", value=False)
        
        st.divider()
        
        # Risk controls
        st.header("Risk Management")
        volatility_threshold = st.slider("Volatility Threshold", 0.1, 2.0, 0.5)
        max_lot_size = st.number_input("Max Lot Size", 0.01, 10.0, 1.0)
        
        st.divider()
        
        # Human verification
        if st.button("🛑 Human Verification Pause", type="secondary"):
            st.session_state.human_pause = True
            st.warning("System paused for human verification")
    
    # Database panel
    if st.sidebar.button("📊 View Database"):
        st.session_state.show_db = True
    
    if st.session_state.get('show_db', False):
        from database.lake import Lake
        lake = Lake()
        
        st.subheader("🗄️ Database Contents")
        
        tab1, tab2, tab3, tab4 = st.tabs(["OHLCV", "Signals", "Positions", "Raw Query"])
        
        with tab1:
            ohlcv = lake.conn.execute("SELECT * FROM ohlcv_data ORDER BY timestamp DESC LIMIT 100").df()
            st.dataframe(ohlcv)
        
        with tab2:
            signals = lake.conn.execute("SELECT * FROM strategy_signals ORDER BY timestamp DESC LIMIT 100").df()
            st.dataframe(signals)
        
        with tab3:
            positions = lake.conn.execute("SELECT * FROM portfolio_positions ORDER BY timestamp DESC LIMIT 100").df()
            st.dataframe(positions)
        
        with tab4:
            query = st.text_area("SQL Query:", "SELECT * FROM ohlcv_data LIMIT 10")
            if st.button("Execute"):
                try:
                    result = lake.conn.execute(query).df()
                    st.dataframe(result)
                except Exception as e:
                    st.error(f"Query error: {e}")
    
    # Main dashboard
    dashboard = Dashboard()
    
    # Strategy execution
    if any([whale_active, vector_active, liquidity_active]):
        strategies = []
        if whale_active:
            strategies.append(WhaleHunter())
        if vector_active:
            strategies.append(VectorBreakout())
        if liquidity_active:
            strategies.append(LiquiditySweep())
        
        # Portfolio optimization
        optimizer = Optimizer()
        
        # Display active strategies
        col1, col2, col3 = st.columns(3)
        with col1:
            if whale_active:
                st.success("🐋 WhaleHunter Active")
        with col2:
            if vector_active:
                st.success("📈 VectorBreakout Active")
        with col3:
            if liquidity_active:
                st.success("💧 LiquiditySweep Active")
    
    # Render dashboard
    dashboard.render()

if __name__ == "__main__":
    main()