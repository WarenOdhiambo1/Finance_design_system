import plotly.graph_objects as go
import streamlit as st
from typing import Dict, List, Tuple

class DrawingTools:
    """Enables Plotly's Draw Line/Rect tools"""
    
    def __init__(self):
        self.annotations = []
        self.shapes = []
    
    def enable_drawing_tools(self, fig: go.Figure) -> go.Figure:
        """Enable drawing tools on Plotly chart"""
        
        # Configure drawing tools
        fig.update_layout(
            dragmode='drawline',
            newshape=dict(
                line_color='cyan',
                line_width=2,
                opacity=0.8
            ),
            modebar_add=[
                'drawline',
                'drawopenpath', 
                'drawclosedpath',
                'drawcircle',
                'drawrect',
                'eraseshape'
            ]
        )
        
        return fig
    
    def add_support_resistance_lines(self, fig: go.Figure, 
                                   support_levels: List[float],
                                   resistance_levels: List[float]) -> go.Figure:
        """Add support and resistance lines"""
        
        # Add support lines
        for level in support_levels:
            fig.add_hline(
                y=level,
                line_dash="dash",
                line_color="green",
                annotation_text=f"Support: {level:.4f}",
                annotation_position="bottom right"
            )
        
        # Add resistance lines  
        for level in resistance_levels:
            fig.add_hline(
                y=level,
                line_dash="dash", 
                line_color="red",
                annotation_text=f"Resistance: {level:.4f}",
                annotation_position="top right"
            )
        
        return fig
    
    def add_fibonacci_retracement(self, fig: go.Figure,
                                high_point: Tuple[str, float],
                                low_point: Tuple[str, float]) -> go.Figure:
        """Add Fibonacci retracement levels"""
        
        high_date, high_price = high_point
        low_date, low_price = low_point
        
        # Calculate Fibonacci levels
        diff = high_price - low_price
        fib_levels = [0, 0.236, 0.382, 0.5, 0.618, 0.786, 1.0]
        
        for level in fib_levels:
            fib_price = high_price - (diff * level)
            
            fig.add_hline(
                y=fib_price,
                line_dash="dot",
                line_color="orange",
                annotation_text=f"Fib {level:.1%}: {fib_price:.4f}",
                annotation_position="bottom left"
            )
        
        return fig
    
    def add_trend_channel(self, fig: go.Figure,
                         upper_points: List[Tuple[str, float]],
                         lower_points: List[Tuple[str, float]]) -> go.Figure:
        """Add trend channel"""
        
        if len(upper_points) >= 2 and len(lower_points) >= 2:
            # Upper trend line
            fig.add_trace(go.Scatter(
                x=[point[0] for point in upper_points],
                y=[point[1] for point in upper_points],
                mode='lines',
                line=dict(color='red', dash='dash'),
                name='Upper Trend',
                showlegend=False
            ))
            
            # Lower trend line
            fig.add_trace(go.Scatter(
                x=[point[0] for point in lower_points], 
                y=[point[1] for point in lower_points],
                mode='lines',
                line=dict(color='green', dash='dash'),
                name='Lower Trend',
                showlegend=False
            ))
        
        return fig
    
    def add_order_blocks(self, fig: go.Figure, 
                        order_blocks: List[Dict]) -> go.Figure:
        """Add order block rectangles"""
        
        for block in order_blocks:
            fig.add_shape(
                type="rect",
                x0=block['start_time'],
                y0=block['low'],
                x1=block['end_time'], 
                y1=block['high'],
                fillcolor="rgba(255, 255, 0, 0.2)",
                line=dict(color="yellow", width=1),
                layer="below"
            )
            
            # Add annotation
            fig.add_annotation(
                x=block['start_time'],
                y=block['high'],
                text=f"OB: {block['type']}",
                showarrow=True,
                arrowhead=2,
                arrowcolor="yellow"
            )
        
        return fig
    
    def save_drawing_state(self, fig: go.Figure) -> Dict:
        """Save current drawing state"""
        return {
            'shapes': fig.layout.shapes,
            'annotations': fig.layout.annotations
        }
    
    def load_drawing_state(self, fig: go.Figure, state: Dict) -> go.Figure:
        """Load saved drawing state"""
        if 'shapes' in state:
            fig.update_layout(shapes=state['shapes'])
        if 'annotations' in state:
            fig.update_layout(annotations=state['annotations'])
        
        return fig
    
    def clear_drawings(self, fig: go.Figure) -> go.Figure:
        """Clear all drawings from chart"""
        fig.update_layout(
            shapes=[],
            annotations=[]
        )
        return fig