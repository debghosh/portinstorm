"""
Tab: Trading Signals
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import matplotlib.pyplot as plt
from helper_functions import *


def render(tab9, portfolio_returns, prices, weights, tickers, metrics, current):
    """Render the Trading Signals tab"""
    
    with tab9:
            st.markdown("# 🚦 Trading Signals")
            st.markdown("Multi-indicator trading signals with actionable recommendations")
            st.markdown("---")
            
            if 'prices' in current:
                prices = current['prices']
                tickers = current['tickers']
                
                # Generate signals for all tickers
                signals_data = []
                
                for ticker in tickers:
                    if ticker in prices.columns:
                        # Pass ticker parameter for bond detection
                        signal = generate_trading_signal(prices[ticker], ticker)
                        
                        # Defensive: ensure signals is a list
                        sig_list = signal.get('signals', [])
                        if isinstance(sig_list, str):
                            sig_list = [sig_list]
                        elif not isinstance(sig_list, list):
                            sig_list = []
                        
                        # Join first 3 signals
                        key_signals_text = ', '.join(sig_list[:3]) if sig_list else 'N/A'
                        
                        signals_data.append({
                            'Ticker': ticker,
                            'Signal': signal['signal'],
                            'Action': signal['action'],
                            'Confidence': f"{signal['confidence']:.0f}%",
                            'Score': signal['score'],
                            'RSI': f"{signal['rsi']:.1f}" if signal.get('rsi') and not pd.isna(signal['rsi']) else 'N/A',
                            'Key Signals': key_signals_text
                        })
                
                # Display as table
                signals_df = pd.DataFrame(signals_data)
                
                # Style the table
                def style_signal(row):
                    if 'STRONG BUY' in row['Signal'] or 'BUY' in row['Signal']:
                        return ['background-color: #d4edda']*len(row)
                    elif 'STRONG SELL' in row['Signal'] or 'SELL' in row['Signal']:
                        return ['background-color: #f8d7da']*len(row)
                    else:
                        return ['background-color: #fff3cd']*len(row)
                
                styled_signals = signals_df.style.apply(style_signal, axis=1)
                st.dataframe(
                    styled_signals,
                    use_container_width=True,
                    hide_index=True,
                    column_config={
                        "Score": st.column_config.NumberColumn(
                            "Score",
                            help="**Score Range: -6 to +6**\n\n"
                                "Components:\n"
                                "• Trend: ±3 (most important)\n"
                                "• Momentum: ±2 (confirms trend)\n"
                                "• Extremes: ±1 (timing)\n\n"
                                "Thresholds:\n"
                                "• ≥4: STRONG BUY\n"
                                "• ≥2: BUY\n"
                                "• -2 to +2: HOLD\n"
                                "• ≤-2: SELL\n"
                                "• ≤-4: STRONG SELL"
                        ),
                        "Confidence": st.column_config.TextColumn(
                            "Confidence",
                            help="**How Confidence is Calculated:**\n\n"
                                "Base = |Score| × 15%\n"
                                "Agreement Bonus = +10% if all indicators agree\n"
                                "Total = Base + Bonus (max 100%)\n\n"
                                "**Interpretation:**\n"
                                "• 80-100%: High conviction\n"
                                "• 60-79%: Moderate conviction\n"
                                "• 40-59%: Low conviction\n"
                                "• <40%: Very low conviction"
                        )
                    }
                )
                
                # Detailed breakdown for each ticker
                st.markdown("---")
                st.markdown("## 📊 Detailed Analysis")
                
                for ticker in tickers:
                    if ticker in prices.columns:
                        with st.expander(f"**{ticker}** - Detailed Technical Analysis"):
                            signal = generate_trading_signal(prices[ticker],ticker)
                            col1, col2, col3 = st.columns(3)
                            
                            # COLUMN 1: Signal, Confidence, then Key Signals below
                            with col1:
                                if 'BUY' in signal['signal']:
                                    st.success(f"**{signal['signal']}**")
                                elif 'SELL' in signal['signal']:
                                    st.error(f"**{signal['signal']}**")
                                else:
                                    st.info(f"**{signal['signal']}**")
                                
                                conf_help = (
                                    "**How Confidence is Calculated:**\n\n"
                                    "Base = |Score| × 15%\n"
                                    "Agreement Bonus = +10% if all indicators agree\n"
                                    "Total = Base + Bonus (max 100%)\n\n"
                                    "**Interpretation:**\n"
                                    "• 80-100%: High conviction\n"
                                    "• 60-79%: Moderate conviction\n"
                                    "• 40-59%: Low conviction\n"
                                    "• <40%: Very low conviction"
                                )
                                st.metric("Confidence", f"{signal['confidence']:.0f}%", help=conf_help)
                                
                                # Key Signals below Confidence
                                st.markdown("---")
                                st.markdown("**Key Signals:**")
                                signal_list = signal.get('signals', [])
                                if isinstance(signal_list, str):
                                    signal_list = [signal_list]
                                elif not isinstance(signal_list, list):
                                    signal_list = []
                                
                                if signal_list:
                                    for sig in signal_list:
                                        st.markdown(f"• {sig}")
                                else:
                                    st.markdown("• No signals available")
                            
                            # COLUMN 2: Score, RSI, then Score Breakdown below
                            with col2:
                                score_help = (
                                    "**Score Range: -6 to +6**\n\n"
                                    "**Components:**\n"
                                    "• Trend: ±3 points (most important)\n"
                                    "• Momentum: ±2 points (confirms trend)\n"
                                    "• Extremes: ±1 point (timing)\n\n"
                                    "**Thresholds:**\n"
                                    "• ≥4: STRONG BUY\n"
                                    "• ≥2: BUY\n"
                                    "• -2 to +2: HOLD\n"
                                    "• ≤-2: SELL\n"
                                    "• ≤-4: STRONG SELL"
                                )
                                st.metric("Score", signal['score'], help=score_help)
                                
                                rsi_help = "Relative Strength Index (0-100)\n• <30: Oversold\n• >70: Overbought\n• 40-60: Neutral"
                                st.metric(
                                    "RSI",
                                    f"{signal['rsi']:.1f}" if signal.get('rsi') and not pd.isna(signal['rsi']) else 'N/A',
                                    help=rsi_help
                                )
                                
                                # Score Breakdown below RSI
                                st.markdown("---")
                                st.markdown("**📊 Score Breakdown:**")
                                
                                if 'score_breakdown' in signal and signal.get('score', 0) != 0:
                                    sb = signal['score_breakdown']
                                    
                                    st.markdown(f"**Trend:** {sb.get('trend', 0):+.1f} *(max ±3)*")
                                    st.markdown(f"**Momentum:** {sb.get('momentum', 0):+.1f} *(max ±2)*")
                                    st.markdown(f"**Extremes:** {sb.get('extremes', 0):+.2f} *(max ±1)*")
                                    st.markdown(f"**Total:** {sb.get('total', 0):+.1f}")
                                    
                                    st.markdown("")
                                    st.caption("**How Calculated:**")
                                    if 'computation' in sb:
                                        for comp in sb['computation'][:3]:
                                            st.caption(f"• {comp}")
                                    
                                    st.caption(f"**Formula:** {sb.get('formula', 'N/A')}")
                                else:
                                    st.info("N/A for bonds")
                            
                            # COLUMN 3: Action, vs 200 SMA, then Confidence Breakdown below
                            with col3:
                                st.metric("Action", signal['action'])
                                
                                if signal.get('price_vs_sma200') is not None:
                                    sma_help = "Price distance from 200-day moving average\n• Positive: Above (bullish)\n• Negative: Below (bearish)"
                                    st.metric("vs 200 SMA", f"{signal['price_vs_sma200']:+.2f}%", help=sma_help)
                                
                                # Confidence Breakdown below vs 200 SMA
                                st.markdown("---")
                                st.markdown("**🎯 Confidence:**")
                                
                                if 'confidence_breakdown' in signal:
                                    cb = signal['confidence_breakdown']
                                    
                                    st.markdown(f"**Base:** {cb.get('base', 0):.0f}%")
                                    st.markdown(f"**Bonus:** +{cb.get('agreement_bonus', 0)}%")
                                    st.markdown(f"**Total:** {cb.get('total', 0):.0f}%")
                                    
                                    st.markdown("")
                                    st.caption(f"**Formula:** {cb.get('formula', 'N/A')}")
                                    
                                    # Interpretation
                                    total = cb.get('total', 0)
                                    if total >= 80:
                                        st.caption("🟢 High conviction")
                                    elif total >= 60:
                                        st.caption("🟡 Moderate conviction")
                                    elif total >= 40:
                                        st.caption("🟠 Low conviction")
                                    else:
                                        st.caption("🔴 Very low conviction")
                                    
                                    # Show bond reasoning if applicable
                                    if 'reasoning' in signal and signal.get('score', 0) == 0:
                                        st.markdown("")
                                        st.caption("**Why:**")
                                        for reason in signal.get('reasoning', [])[:3]:
                                            st.caption(f"• {reason}")
                                else:
                                    st.info("N/A")
            else:
                st.info("👆 Build a portfolio first to see trading signals")
        
        
        # =============================================================================
        # TAB 9: TECHNICAL CHARTS (DEEP ANALYSIS)
        # =============================================================================
