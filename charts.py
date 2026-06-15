"""Interactive Plotly charts module."""
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from typing import Dict, List, Optional
import streamlit as st

class ChartBuilder:
    """Builds interactive Plotly charts for the dashboard."""

    THEME_COLORS = {
        "primary": "#00b4d8",
        "secondary": "#90e0ef",
        "accent": "#0077b6",
        "success": "#2ecc71",
        "danger": "#e74c3c",
        "warning": "#f39c12",
        "bg": "#0f172a",
        "grid": "#334155",
        "text": "#f1f5f9"
    }

    @staticmethod
    def _apply_theme(fig: go.Figure) -> go.Figure:
        """Apply dark theme to chart."""
        fig.update_layout(
            plot_bgcolor=ChartBuilder.THEME_COLORS["bg"],
            paper_bgcolor="rgba(0,0,0,0)",
            font_color=ChartBuilder.THEME_COLORS["text"],
            title_font_color=ChartBuilder.THEME_COLORS["text"],
            legend_font_color=ChartBuilder.THEME_COLORS["text"],
            xaxis=dict(
                gridcolor=ChartBuilder.THEME_COLORS["grid"],
                linecolor=ChartBuilder.THEME_COLORS["grid"],
                tickfont=dict(color=ChartBuilder.THEME_COLORS["text"])
            ),
            yaxis=dict(
                gridcolor=ChartBuilder.THEME_COLORS["grid"],
                linecolor=ChartBuilder.THEME_COLORS["grid"],
                tickfont=dict(color=ChartBuilder.THEME_COLORS["text"])
            ),
            hoverlabel=dict(
                bgcolor="#1e293b",
                font_color="#f1f5f9",
                bordercolor="#334155"
            ),
            margin=dict(l=50, r=50, t=80, b=50)
        )
        return fig

    @staticmethod
    def create_candlestick_chart(df: pd.DataFrame, ticker: str, period: str) -> go.Figure:
        """Create interactive candlestick chart with improved spacing and styling."""
        if df.empty:
            return go.Figure()

        # Calculate appropriate candle width based on data length
        n_bars = len(df)
        if n_bars <= 50:
            candle_width = 0.6
        elif n_bars <= 200:
            candle_width = 0.8
        elif n_bars <= 500:
            candle_width = 0.9
        else:
            candle_width = 0.95

        fig = make_subplots(
            rows=3, cols=1,
            shared_xaxes=True,
            vertical_spacing=0.06,
            row_heights=[0.58, 0.22, 0.20],
            subplot_titles=(f"", "", "")
        )

        # Candlestick with proper width
        fig.add_trace(
            go.Candlestick(
                x=df["Date"],
                open=df["Open"],
                high=df["High"],
                low=df["Low"],
                close=df["Close"],
                name="Price",
                increasing_line_color=ChartBuilder.THEME_COLORS["success"],
                decreasing_line_color=ChartBuilder.THEME_COLORS["danger"],
                increasing_fillcolor=ChartBuilder.THEME_COLORS["success"],
                decreasing_fillcolor=ChartBuilder.THEME_COLORS["danger"],
                increasing_line_width=1.5,
                decreasing_line_width=1.5,
                whiskerwidth=0.8
            ),
            row=1, col=1
        )

        # Add SMA and EMA if available
        if "SMA_20" in df.columns:
            fig.add_trace(
                go.Scatter(
                    x=df["Date"], y=df["SMA_20"],
                    name="SMA 20",
                    line=dict(color="#f39c12", width=1.5),
                    mode="lines",
                    hovertemplate="SMA 20: $%{y:.2f}<extra></extra>"
                ),
                row=1, col=1
            )

        if "SMA_50" in df.columns:
            fig.add_trace(
                go.Scatter(
                    x=df["Date"], y=df["SMA_50"],
                    name="SMA 50",
                    line=dict(color="#9b59b6", width=1.5),
                    mode="lines",
                    hovertemplate="SMA 50: $%{y:.2f}<extra></extra>"
                ),
                row=1, col=1
            )

        if "EMA_20" in df.columns:
            fig.add_trace(
                go.Scatter(
                    x=df["Date"], y=df["EMA_20"],
                    name="EMA 20",
                    line=dict(color="#3498db", width=1.5, dash="dash"),
                    mode="lines",
                    hovertemplate="EMA 20: $%{y:.2f}<extra></extra>"
                ),
                row=1, col=1
            )

        # Bollinger Bands
        if "BB_Upper" in df.columns and "BB_Lower" in df.columns:
            fig.add_trace(
                go.Scatter(
                    x=df["Date"], y=df["BB_Upper"],
                    name="BB Upper",
                    line=dict(color="rgba(255,255,255,0.2)", width=1, dash="dot"),
                    showlegend=False,
                    hovertemplate="BB Upper: $%{y:.2f}<extra></extra>"
                ),
                row=1, col=1
            )
            fig.add_trace(
                go.Scatter(
                    x=df["Date"], y=df["BB_Lower"],
                    name="BB Lower",
                    line=dict(color="rgba(255,255,255,0.2)", width=1, dash="dot"),
                    fill="tonexty",
                    fillcolor="rgba(128,128,128,0.06)",
                    showlegend=False,
                    hovertemplate="BB Lower: $%{y:.2f}<extra></extra>"
                ),
                row=1, col=1
            )

        # Volume
        colors = [ChartBuilder.THEME_COLORS["success"] if df["Close"].iloc[i] >= df["Open"].iloc[i] 
                  else ChartBuilder.THEME_COLORS["danger"] for i in range(len(df))]

        fig.add_trace(
            go.Bar(
                x=df["Date"],
                y=df["Volume"],
                name="Volume",
                marker_color=colors,
                opacity=0.6,
                hovertemplate="Volume: %{y:,.0f}<extra></extra>"
            ),
            row=2, col=1
        )

        # RSI
        if "RSI" in df.columns:
            fig.add_trace(
                go.Scatter(
                    x=df["Date"], y=df["RSI"],
                    name="RSI",
                    line=dict(color=ChartBuilder.THEME_COLORS["primary"], width=2),
                    fill="tozeroy",
                    fillcolor="rgba(0, 180, 216, 0.1)",
                    hovertemplate="RSI: %{y:.1f}<extra></extra>"
                ),
                row=3, col=1
            )
            # RSI levels
            fig.add_hline(y=70, line_dash="dash", line_color="rgba(231, 76, 60, 0.6)", 
                         opacity=0.8, row=3, col=1, annotation_text="Overbought", 
                         annotation_position="right", annotation_font_color="#e74c3c",
                         annotation_font_size=10)
            fig.add_hline(y=30, line_dash="dash", line_color="rgba(46, 204, 113, 0.6)", 
                         opacity=0.8, row=3, col=1, annotation_text="Oversold",
                         annotation_position="right", annotation_font_color="#2ecc71",
                         annotation_font_size=10)
            fig.add_hline(y=50, line_dash="dot", line_color="rgba(128,128,128,0.3)", 
                         opacity=0.5, row=3, col=1)

        fig.update_layout(
            title=dict(
                text=f"<b>{ticker}</b> - Technical Analysis <span style='color:#64748b'>| {period}</span>",
                font=dict(size=20, color="#f1f5f9"),
                x=0.5,
                xanchor="center"
            ),
            xaxis_rangeslider_visible=False,
            height=850,
            showlegend=True,
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="right",
                x=1,
                bgcolor="rgba(15, 23, 42, 0.8)",
                bordercolor="rgba(0, 180, 216, 0.2)",
                borderwidth=1,
                font=dict(size=11)
            ),
            hovermode="x unified"
        )

        fig.update_yaxes(title_text="Price ($)", row=1, col=1, tickprefix="$")
        fig.update_yaxes(title_text="Volume", row=2, col=1)
        fig.update_yaxes(title_text="RSI", range=[0, 100], row=3, col=1)

        fig.update_xaxes(showgrid=True, gridcolor="rgba(51, 65, 85, 0.3)")
        fig.update_yaxes(showgrid=True, gridcolor="rgba(51, 65, 85, 0.3)")

        return ChartBuilder._apply_theme(fig)

    @staticmethod
    def create_macd_chart(df: pd.DataFrame, ticker: str) -> go.Figure:
        """Create MACD chart."""
        if df.empty or "MACD" not in df.columns:
            return go.Figure()

        fig = make_subplots(rows=1, cols=1)

        fig.add_trace(
            go.Scatter(
                x=df["Date"], y=df["MACD"],
                name="MACD",
                line=dict(color=ChartBuilder.THEME_COLORS["primary"], width=2.5),
                hovertemplate="MACD: %{y:.4f}<extra></extra>"
            )
        )

        fig.add_trace(
            go.Scatter(
                x=df["Date"], y=df["MACD_Signal"],
                name="Signal",
                line=dict(color=ChartBuilder.THEME_COLORS["warning"], width=2),
                hovertemplate="Signal: %{y:.4f}<extra></extra>"
            )
        )

        # Histogram
        colors = [ChartBuilder.THEME_COLORS["success"] if df["MACD_Histogram"].iloc[i] >= 0 
                  else ChartBuilder.THEME_COLORS["danger"] for i in range(len(df))]

        fig.add_trace(
            go.Bar(
                x=df["Date"],
                y=df["MACD_Histogram"],
                name="Histogram",
                marker_color=colors,
                opacity=0.7,
                hovertemplate="Histogram: %{y:.4f}<extra></extra>"
            )
        )

        fig.add_hline(y=0, line_dash="solid", line_color="rgba(128,128,128,0.5)", opacity=0.7)

        fig.update_layout(
            title=dict(
                text=f"<b>{ticker}</b> - MACD",
                font=dict(size=18, color="#f1f5f9"),
                x=0.5,
                xanchor="center"
            ),
            height=420,
            showlegend=True,
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="right",
                x=1,
                bgcolor="rgba(15, 23, 42, 0.8)",
                bordercolor="rgba(0, 180, 216, 0.2)",
                borderwidth=1
            ),
            hovermode="x unified"
        )

        return ChartBuilder._apply_theme(fig)

    @staticmethod
    def create_comparison_chart(data_dict: Dict[str, pd.DataFrame], period: str) -> go.Figure:
        """Create stock comparison chart with normalized performance."""
        if not data_dict:
            return go.Figure()

        fig = go.Figure()
        colors = px.colors.qualitative.Bold

        for idx, (ticker, df) in enumerate(data_dict.items()):
            if df.empty or "Close" not in df.columns:
                continue

            normalized = ((df["Close"] / df["Close"].iloc[0]) - 1) * 100

            fig.add_trace(
                go.Scatter(
                    x=df["Date"],
                    y=normalized,
                    name=ticker,
                    line=dict(color=colors[idx % len(colors)], width=3),
                    mode="lines",
                    hovertemplate=f"{ticker}<br>% Change: %{{y:.2f}}%<extra></extra>"
                )
            )

        fig.add_hline(y=0, line_dash="dash", line_color="rgba(128,128,128,0.5)", opacity=0.7)

        fig.update_layout(
            title=dict(
                text=f"<b>Stock Comparison</b> <span style='color:#64748b'>| % Performance ({period})</span>",
                font=dict(size=20, color="#f1f5f9"),
                x=0.5,
                xanchor="center"
            ),
            xaxis_title="Date",
            yaxis_title="% Change",
            height=600,
            showlegend=True,
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="right",
                x=1,
                bgcolor="rgba(15, 23, 42, 0.8)",
                bordercolor="rgba(0, 180, 216, 0.2)",
                borderwidth=1,
                font=dict(size=12)
            ),
            hovermode="x unified"
        )

        fig.update_yaxes(ticksuffix="%")

        return ChartBuilder._apply_theme(fig)

    @staticmethod
    def create_portfolio_chart(holdings_data: List[Dict]) -> go.Figure:
        """Create portfolio allocation pie chart."""
        if not holdings_data:
            return go.Figure()

        labels = [h["ticker"] for h in holdings_data]
        values = [h["current_value"] for h in holdings_data]
        colors = px.colors.qualitative.Bold

        fig = go.Figure(data=[go.Pie(
            labels=labels,
            values=values,
            hole=0.55,
            marker_colors=colors,
            textinfo="label+percent",
            textfont_size=13,
            textfont_color="#f1f5f9",
            hovertemplate="<b>%{label}</b><br>Value: $%{value:,.2f}<br>Share: %{percent}<extra></extra>",
            pull=[0.02] * len(labels)
        )])

        fig.update_layout(
            title=dict(
                text="<b>Portfolio Allocation</b>",
                font=dict(size=18, color="#f1f5f9"),
                x=0.5,
                xanchor="center"
            ),
            height=500,
            showlegend=True,
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=-0.1,
                xanchor="center",
                x=0.5,
                bgcolor="rgba(15, 23, 42, 0.8)",
                font=dict(size=12)
            ),
            annotations=[dict(
                text="<b>Portfolio</b>",
                x=0.5, y=0.5,
                font_size=16,
                font_color="#f1f5f9",
                showarrow=False
            )]
        )

        return ChartBuilder._apply_theme(fig)

    @staticmethod
    def create_top_movers_chart(data: List[Dict], title: str, color_key: str) -> go.Figure:
        """Create horizontal bar chart for top movers."""
        if not data:
            return go.Figure()

        tickers = [d["ticker"] for d in data]
        values = [d["change_percent"] for d in data]
        colors = [ChartBuilder.THEME_COLORS["success"] if v >= 0 else ChartBuilder.THEME_COLORS["danger"] for v in values]

        fig = go.Figure(data=[go.Bar(
            x=values,
            y=tickers,
            orientation="h",
            marker_color=colors,
            marker=dict(
                line=dict(color="rgba(255,255,255,0.1)", width=1)
            ),
            text=[f"{v:+.2f}%" for v in values],
            textposition="outside",
            textfont=dict(color=ChartBuilder.THEME_COLORS["text"], size=12),
            hovertemplate="<b>%{y}</b><br>Change: %{x:+.2f}%<extra></extra>"
        )])

        fig.update_layout(
            title=dict(
                text=f"<b>{title}</b>",
                font=dict(size=18, color="#f1f5f9"),
                x=0.5,
                xanchor="center"
            ),
            xaxis_title="Change %",
            yaxis=dict(autorange="reversed"),
            height=450,
            showlegend=False,
            margin=dict(l=80, r=80, t=60, b=40)
        )

        fig.update_xaxes(ticksuffix="%")

        return ChartBuilder._apply_theme(fig)
