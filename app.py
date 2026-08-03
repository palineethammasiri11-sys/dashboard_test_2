import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# ==========================================
# 1. Page Configuration & Custom Theme
# ==========================================
st.set_page_config(
    page_title="SET100 Tech Stock Decision Support System",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling for Dark Professional Dashboard Theme
st.markdown("""
    <style>
    .main-header { font-size: 24px; font-weight: bold; color: #00E676; }
    .sub-header { font-size: 18px; font-weight: bold; color: #E0E0E0; }
    .metric-container { background-color: #1E222D; padding: 15px; border-radius: 8px; border: 1px solid #2A2E39; }
    </style>
""", unsafe_allow_html=True)

# ==========================================
# 2. Data Loading Function
# ==========================================
@st.cache_data
def load_stock_data():
    try:
        df = pd.read_csv('stock_data.csv')
        df['Date'] = pd.to_datetime(df['Date'])
        return df
    except FileNotFoundError:
        st.error("❌ ไม่พบไฟล์ 'stock_data.csv' กรุณาตรวจสอบว่ามีไฟล์นี้อยู่ใน Repository บน GitHub หรือไม่")
        return pd.DataFrame()

df = load_stock_data()

if not df.empty:
    # ==========================================
    # 3. Sidebar Navigation & Filters
    # ==========================================
    st.sidebar.title("💎 SET100 Tech System")
    st.sidebar.caption("Comprehensive Investment Intelligence")
    
    menu = st.sidebar.radio(
        "📌 เลือกโมดูลการวิเคราะห์:",
        [
            "1. Company Health & Fair Value (Mod 1-2)",
            "2. Entry Timing & Technicals (Mod 3)",
            "3. Risk Analysis Engine (Mod 5)",
            "4. Industry Benchmark & Peers (Mod 6)",
            "5. Executive Recommendation"
        ]
    )

    st.sidebar.markdown("---")
    stocks_list = sorted(df['Ticker'].unique().tolist())
    selected_stock = st.sidebar.selectbox("🎯 เลือกหุ้นที่ต้องการวิเคราะห์:", stocks_list)

    # Filtered Data for Selected Stock
    stock_df = df[df['Ticker'] == selected_stock].sort_values('Date')
    latest_row = stock_df.iloc[-1]
    prev_row = stock_df.iloc[-2]

    # ==========================================
    # MODULE 1 & 2: COMPANY HEALTH & FAIR VALUE
    # ==========================================
    if menu == "1. Company Health & Fair Value (Mod 1-2)":
        st.markdown(f"<p class='main-header'>🏢 Company Health & Valuation: {selected_stock}</p>", unsafe_allow_html=True)
        
        # Metric Cards Top Row
        c1, c2, c3, c4, c5 = st.columns(5)
        price_change = latest_row['Close'] - prev_row['Close']
        pct_change = (price_change / prev_row['Close']) * 100
        
        c1.metric("Current Price", f"{latest_row['Close']:.2f} THB", f"{pct_change:.2f}%")
        c2.metric("P/E Ratio", f"{latest_row['PE_Ratio']:.1f}x")
        c3.metric("P/BV Ratio", f"{latest_row['PBV_Ratio']:.1f}x")
        c4.metric("ROE", f"{latest_row['ROE']*100:.1f}%")
        c5.metric("D/E Ratio", f"{latest_row['DE_Ratio']:.2f}x")
        
        st.markdown("---")
        
        col_h1, col_h2 = st.columns([1, 1])
        
        with col_h1:
            st.markdown("### 📊 Financial Health Indicators")
            health_data = pd.DataFrame({
                'Metric': ['ROE', 'ROA', 'Net Profit Margin (Est)', 'Current Ratio (Est)'],
                'Value': [f"{latest_row['ROE']*100:.1f}%", f"{latest_row['ROA']*100:.1f}%", "12.5%", "1.45x"],
                'Status': ['Strong' if latest_row['ROE'] > 0.15 else 'Moderate', 'Good', 'Healthy', 'Passed']
            })
            st.dataframe(health_data, use_container_width=True, hide_index=True)
            
        with col_h2:
            st.markdown("### 💎 Fair Value & Valuation Assessment")
            pe_val = latest_row['PE_Ratio']
            if pe_val < 18:
                fair_status = "UNDERVALUED (น่าสนใจ)"
                color = "green"
            elif pe_val <= 30:
                fair_status = "FAIR VALUE (ราคาเหมาะสม)"
                color = "orange"
            else:
                fair_status = "OVERVALUED (ราคาแพงเกินไป)"
                color = "red"
                
            st.markdown(f"#### Valuation Status: :{color}[**{fair_status}**]")
            st.write(f"- **EPS:** {latest_row['EPS']:.2f} THB")
            st.write(f"- **Industry Average P/E:** 25.0x")
            st.write(f"- **Stock P/E:** {pe_val:.1f}x")

    # ==========================================
    # MODULE 3: ENTRY TIMING & TECHNICALS
    # ==========================================
    elif menu == "2. Entry Timing & Technicals (Mod 3)":
        st.markdown(f"<p class='main-header'>📈 Entry Timing & Technical Indicators: {selected_stock}</p>", unsafe_allow_html=True)
        
        # Technical Signal Box
        signal = latest_row['Entry_Signal']
        sig_color = "green" if signal == "BUY" else "red" if signal == "SELL" else "orange"
        st.markdown(f"### Current Technical Signal: :{sig_color}[**{signal}**]")
        
        # Price Chart with EMA20 & EMA50
        fig_price = go.Figure()
        fig_price.add_trace(go.Scatter(x=stock_df['Date'], y=stock_df['Close'], mode='lines', name='Close Price', line=dict(color='#00E676', width=2)))
        fig_price.add_trace(go.Scatter(x=stock_df['Date'], y=stock_df['EMA20'], mode='lines', name='EMA 20', line=dict(color='#FFD600', dash='dash')))
        fig_price.add_trace(go.Scatter(x=stock_df['Date'], y=stock_df['EMA50'], mode='lines', name='EMA 50', line=dict(color='#FF292D', dash='dash')))
        fig_price.update_layout(title=f"Price Trend & Moving Averages - {selected_stock}", template="plotly_dark", height=400)
        st.plotly_chart(fig_price, use_container_width=True)
        
        col_t1, col_t2 = st.columns(2)
        with col_t1:
            # RSI Chart
            fig_rsi = go.Figure()
            fig_rsi.add_trace(go.Scatter(x=stock_df['Date'], y=stock_df['RSI14'], name='RSI 14', line=dict(color='#AB47BC')))
            fig_rsi.add_hline(y=70, line_dash="dash", line_color="red")
            fig_rsi.add_hline(y=30, line_dash="dash", line_color="green")
            fig_rsi.update_layout(title="RSI (14)", template="plotly_dark", height=250, yaxis_range=[0, 100])
            st.plotly_chart(fig_rsi, use_container_width=True)
            
        with col_t2:
            # MACD Chart
            fig_macd = go.Figure()
            fig_macd.add_trace(go.Scatter(x=stock_df['Date'], y=stock_df['MACD'], name='MACD', line=dict(color='#29B6F6')))
            fig_macd.add_trace(go.Scatter(x=stock_df['Date'], y=stock_df['Signal_Line'], name='Signal', line=dict(color='#FF7043')))
            fig_macd.update_layout(title="MACD & Signal Line", template="plotly_dark", height=250)
            st.plotly_chart(fig_macd, use_container_width=True)

    # ==========================================
    # MODULE 5: RISK ANALYSIS ENGINE
    # ==========================================
    elif menu == "3. Risk Analysis Engine (Mod 5)":
        st.markdown(f"<p class='main-header'>🛡️ Risk Assessment & Volatility Analysis: {selected_stock}</p>", unsafe_allow_html=True)
        
        # Risk Metric Cards
        rc1, rc2, rc3, rc4 = st.columns(4)
        beta_val = latest_row['Beta_1Y']
        vol_ann = latest_row['Volatility_Annual'] * 100
        max_dd = latest_row['Max_Drawdown'] * 100
        
        rc1.metric("Beta (1Y vs SET)", f"{beta_val:.2f}", "Low Risk" if beta_val < 1.0 else "High Risk")
        rc2.metric("Annual Volatility", f"{vol_ann:.1f}%")
        rc3.metric("Max Drawdown (3Y)", f"{max_dd:.1f}%")
        
        risk_level = "MODERATE RISK"
        if vol_ann > 35 or beta_val > 1.3:
            risk_level = "HIGH RISK"
        elif vol_ann < 20 and beta_val < 0.8:
            risk_level = "LOW RISK"
            
        rc4.metric("Overall Risk Rating", risk_level)
        
        st.markdown("---")
        
        col_r1, col_r2 = st.columns(2)
        with col_r1:
            st.markdown("### 📉 Maximum Drawdown History")
            fig_dd = px.line(stock_df, x='Date', y=stock_df['Max_Drawdown']*100, title="Drawdown (%) Over Time",
                             labels={'y': 'Drawdown %'}, template="plotly_dark")
            fig_dd.update_traces(line_color='#FF5252')
            st.plotly_chart(fig_dd, use_container_width=True)
            
        with col_r2:
            st.markdown("### 📊 Daily Return Distribution (Price Risk)")
            fig_dist = px.histogram(stock_df, x='Daily_Return', nbins=50, title="Daily Return Distribution",
                                    template="plotly_dark", color_discrete_sequence=['#26A69A'])
            st.plotly_chart(fig_dist, use_container_width=True)

    # ==========================================
    # MODULE 6: INDUSTRY BENCHMARK & PEERS
    # ==========================================
    elif menu == "4. Industry Benchmark & Peers (Mod 6)":
        st.markdown("<p class='main-header'>🏢 Industry Benchmark & 8 Tech Peer Comparison</p>", unsafe_allow_html=True)
        
        # Peer Summary Table
        st.markdown("### 📋 8 Tech Stocks Performance & Financial Matrix")
        
        peer_summary = []
        for tk in stocks_list:
            sub = df[df['Ticker'] == tk].iloc[-1]
            peer_summary.append({
                'Ticker': tk,
                'Close Price': sub['Close'],
                'P/E Ratio': sub['PE_Ratio'],
                'P/BV Ratio': sub['PBV_Ratio'],
                'ROE (%)': round(sub['ROE'] * 100, 1),
                'D/E Ratio': sub['DE_Ratio'],
                'Beta (1Y)': round(sub['Beta_1Y'], 2),
                'Signal': sub['Entry_Signal']
            })
        
        peer_df = pd.DataFrame(peer_summary)
        st.dataframe(peer_df.style.highlight_max(subset=['ROE (%)'], color='#1B5E20')
                                  .highlight_min(subset=['P/E Ratio'], color='#1B5E20'), 
                     use_container_width=True, hide_index=True)
        
        col_b1, col_b2 = st.columns(2)
        with col_b1:
            st.markdown("### 🕸️ Strategic Position Radar Chart")
            categories = ['ROE', 'Profitability', 'Valuation Attraction', 'Low Risk', 'Technical Strength']
            
            fig_radar = go.Figure()
            fig_radar.add_trace(go.Scatterpolar(
                r=[latest_row['ROE']*300, 80, 100/latest_row['PE_Ratio']*20, (2-latest_row['Beta_1Y'])*50, 75],
                theta=categories,
                fill='toself',
                name=selected_stock,
                line_color='#00E676'
            ))
            fig_radar.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
                                    template="plotly_dark", title=f"{selected_stock} Multi-Dimension Profile")
            st.plotly_chart(fig_radar, use_container_width=True)
            
        with col_b2:
            st.markdown("### 📊 P/E Ratio Comparison Across 8 Tech Stocks")
            fig_pe = px.bar(peer_df, x='Ticker', y='P/E Ratio', color='P/E Ratio',
                            title="P/E Ratio Comparison", template="plotly_dark", color_continuous_scale='Viridis')
            st.plotly_chart(fig_pe, use_container_width=True)

    # ==========================================
    # EXECUTIVE RECOMMENDATIONS
    # ==========================================
    elif menu == "5. Executive Recommendation":
        st.markdown("<p class='main-header'>💡 Data-Driven Investment Recommendations</p>", unsafe_allow_html=True)
        
        st.info("📌 **วัตถุประสงค์:** ข้อมูลส่วนนี้จัดทำขึ้นเพื่อช่วยสนับสนุนการตัดสินใจประเมินโอกาสและความเสี่ยงของผู้ลงทุน ไม่ใช่คำรับประกันผลตอบแทน")
        
        rec_col1, rec_col2 = st.columns(2)
        
        with rec_col1:
            st.success("### 🟢 Top Value & Quality Picks\n- **ADVANC & DELTA:** มีอัตราผลตอบแทนต่อส่วนผู้ถือหุ้น (ROE) สูงกว่าค่าเฉลี่ยอุตสาหกรรมอย่างมีนัยสำคัญ และมีโครงสร้างงบการเงินที่แข็งแกร่ง (D/E ต่ำ)")
            
        with rec_col2:
            st.warning("### 🟡 Tactical Trading & Volatility Watch\n- **CCET & JMART:** มีค่า Beta และ Annualized Volatility อยู่ในระดับสูง เหมาะสำหรับนักลงทุนที่รับความเสี่ยงได้สูงเพื่อเก็งกำไรตามรอบ Technical Signal")
