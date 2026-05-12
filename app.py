import streamlit as st
import pandas as pd
import plotly.express as px
import os

st.set_page_config(page_title="GRAC 게임물 등급분류 대시보드", page_icon="🎮", layout="wide")

CSV_FILE = "grac_game_data_full.csv"

@st.cache_data
def load_csv_data():
    """Load data from the local CSV file."""
    if os.path.exists(CSV_FILE):
        df = pd.read_csv(CSV_FILE)
        # 문자열 검색 시 에러 방지를 위해 문자열 타입으로 변환
        df['gametitle'] = df['gametitle'].astype(str) 
        return df
    else:
        st.error(f"데이터 파일 '{CSV_FILE}'을 찾을 수 없습니다. 먼저 다운로드 스크립트를 실행해주세요.")
        return pd.DataFrame()

# --- Sidebar UI ---
st.sidebar.title("🎮 GRAC 데이터 검색")
st.sidebar.markdown("저장된 3만여 건의 전체 게임물 등급분류 데이터를 시각화합니다.")

search_title = st.sidebar.text_input("게임명 검색 (선택)", placeholder="예: 마인크래프트")

st.sidebar.markdown("---")
st.sidebar.caption("데이터 출처: [게임물관리위원회 (GRAC)](https://www.grac.or.kr/)")

# --- Load Data ---
with st.spinner("CSV 데이터를 불러오는 중입니다..."):
    full_df = load_csv_data()
    total_count_db = len(full_df)
    
    if search_title and not full_df.empty:
        # 게임명에 검색어가 포함된 데이터 필터링 (대소문자 무시)
        df = full_df[full_df['gametitle'].str.contains(search_title, case=False, na=False)]
    else:
        df = full_df
        
    total_count = len(df)

# --- Main Dashboard ---
st.title("📊 게임물 등급분류 대시보드")

if df.empty:
    st.warning("조건에 맞는 검색 결과가 없거나 데이터를 불러올 수 없습니다.")
else:
    # 1. 요약 지표 (Metrics)
    st.subheader("💡 요약 정보")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("저장된 전체 데이터 수", f"{total_count_db:,}건")
    with col2:
        st.metric("검색된 데이터 수", f"{len(df):,}건")
    with col3:
        # Calculate most frequent rating in the loaded data
        most_common_rate = df['givenrate'].mode()[0] if not df['givenrate'].empty else "N/A"
        st.metric("가장 많은 이용등급 (검색 결과)", most_common_rate)
        
    st.markdown("---")

    # 2. 차트 영역
    st.subheader("📈 시각화 분석")
    chart_col1, chart_col2 = st.columns(2)
    
    with chart_col1:
        # Pie Chart: 이용등급 분포
        if 'givenrate' in df.columns:
            rate_counts = df['givenrate'].value_counts().reset_index()
            rate_counts.columns = ['이용등급', 'Count']
            fig_pie = px.pie(
                rate_counts, 
                names='이용등급', 
                values='Count', 
                title="이용등급 분포 비율",
                hole=0.4,
                color_discrete_sequence=px.colors.qualitative.Pastel
            )
            fig_pie.update_traces(textposition='inside', textinfo='percent+label')
            st.plotly_chart(fig_pie, use_container_width=True)

    with chart_col2:
        # Bar Chart: 플랫폼별 분포
        if 'platform' in df.columns:
            platform_counts = df['platform'].value_counts().reset_index()
            platform_counts.columns = ['플랫폼', 'Count']
            fig_bar = px.bar(
                platform_counts, 
                x='플랫폼', 
                y='Count', 
                title="플랫폼별 등급분류 건수",
                color='플랫폼',
                text_auto=True
            )
            fig_bar.update_layout(xaxis_title="플랫폼", yaxis_title="건수", showlegend=False)
            st.plotly_chart(fig_bar, use_container_width=True)
            
    # Bar Chart: 장르별 분포 (Full width)
    if 'genre' in df.columns:
        genre_counts = df['genre'].value_counts().reset_index()
        genre_counts.columns = ['장르', 'Count']
        fig_genre = px.bar(
            genre_counts,
            x='장르',
            y='Count',
            title="장르별 등급분류 건수",
            color='Count',
            color_continuous_scale="Viridis",
            text_auto=True
        )
        st.plotly_chart(fig_genre, use_container_width=True)

    st.markdown("---")
    
    # 3. 데이터 원본 테이블
    st.subheader("📋 등급분류 데이터 원본")
    st.markdown("원하는 열을 클릭하여 정렬하거나 우측 상단의 아이콘을 통해 데이터를 다운로드할 수 있습니다.")
    
    # Select specific columns to show cleanly
    columns_to_show = ['gametitle', 'entname', 'givenrate', 'genre', 'platform', 'rateddate', 'rateno']
    display_df = df[[c for c in columns_to_show if c in df.columns]].copy()
    
    # Rename columns for better readability
    display_df.rename(columns={
        'gametitle': '게임명',
        'entname': '제작사/신청자',
        'givenrate': '이용등급',
        'genre': '장르',
        'platform': '플랫폼',
        'rateddate': '분류일자',
        'rateno': '분류번호'
    }, inplace=True)
    
    st.dataframe(display_df, use_container_width=True, hide_index=True)
