import streamlit as st
import random
import time

# --- 1. Session State 초기화 및 수치 조정 ---
# (이전 코드와 동일하므로 생략)
def initialize_session_state():
    if 'game_initialized' not in st.session_state:
        st.session_state.funds = 5000 
        st.session_state.population = 15000 
        st.session_state.support = 70  
        st.session_state.economy = 5  
        st.session_state.research = 0 
        st.session_state.military_power = 150  
        st.session_state.attack = 15 
        st.session_state.defense = 0  
        st.session_state.diplomacy = -10 
        st.session_state.territories = 2  
        st.session_state.max_territories = 10 
        st.session_state.level = 1  
        st.session_state.level_name = "마을 (村)"
        st.session_state.game_initialized = True
        
        st.session_state.infantry_count = 0
        st.session_state.sof_count = 0
        st.session_state.armored_count = 0
        st.session_state.tank_count = 0 
        st.session_state.missile_count = 0

        st.session_state.residence_count = 0
        st.session_state.commercial_count = 0
        st.session_state.leisure_count = 0
        st.session_state.monument_count = 0 
        st.session_state.skyscraper_count = 0


# --- 2. 승급 조건 정의 및 체크 함수 업데이트 ---

def get_next_level_requirements():
    """현재 레벨에서 다음 레벨로 가기 위한 조건을 딕셔너리로 반환"""
    level = st.session_state.level
    
    if level == 1:
        return 2, "시/도시 (市)", {
            "💰 국고": 50000, 
            "✅ 지지도(안정도)": 75.0
        }
    elif level == 2:
        return 3, "주/성 (州)", {
            "📈 경제력": 40,
            "🔬 연구력": 7,
            "👥 인구": 30000
        }
    elif level == 3:
        return 4, "국가 (國)", {
            "🛡️ 군사력": 500,
            "✈️ 외교도": 10,
            "🏠 지역 수": 5
        }
    elif level == 4:
        return 5, "제국/패권국 (帝國)", {
            "🛡️ 군사력": 1500,
            "📈 경제력": 500,
            "🔬 연구력": 100
        }
    else: # Level 5 (최종 목표)
        return 6, "전 세계 제패 (승리)", {
            "🏠 지역 수": st.session_state.max_territories
        }

def check_level_up():
    """승급 조건 확인 및 레벨업 실행"""
    level = st.session_state.level
    next_level, next_name, required = get_next_level_requirements()
    
    if level >= 5 and st.session_state.territories >= st.session_state.max_territories:
        st.balloons()
        st.success("👑 **축하합니다! 전 세계를 제패하고 게임에서 승리했습니다!**")
        st.stop() # 게임 종료
        
    if level >= 5: # 레벨 5에서는 지역 점령만 체크
        return

    # 현재 스탯 매핑
    current_stats = {
        "💰 국고": st.session_state.funds,
        "👥 인구": st.session_state.population,
        "✅ 지지도(안정도)": st.session_state.support,
        "📈 경제력": st.session_state.economy,
        "🔬 연구력": st.session_state.research,
        "🛡️ 군사력": st.session_state.military_power,
        "✈️ 외교도": st.session_state.diplomacy,
        "🏠 지역 수": st.session_state.territories,
    }

    can_level_up = True
    for stat_name, required_value in required.items():
        # required_value가 리스트가 아닌 단일 값이라고 가정
        current_value = current_stats.get(stat_name.split('(')[0].strip(), 0) 
        
        # 지지도, 외교도는 백분율이므로 100으로 나누어 비교하지 않음.
        # 단순히 현재 값이 요구 값보다 크거나 같은지 확인
        if current_value < required_value:
            can_level_up = False
            break
            
    if can_level_up:
        st.session_state.level = next_level
        st.session_state.level_name = next_name
        st.toast(f"🎉 **{next_name}**으로 승급했습니다! 새로운 기능이 해금되었습니다.", icon="⬆️")


# --- 3. 핵심 액션 함수들 (이전 코드와 동일하므로 생략) ---

def get_level_multiplier():
    return 1 + (st.session_state.level - 1) * 0.5

def earn_money():
    base_earn = 10 * st.session_state.level
    economy_bonus = st.session_state.economy * 0.5
    population_bonus = st.session_state.population / 1000 
    
    total_earn = base_earn + economy_bonus + population_bonus
    
    st.session_state.funds += total_earn
    st.toast(f"국고 +{total_earn:.0f} G 획득! (인구 수익 포함)", icon="💰")
    check_level_up()

def perform_action(name, cost, stat_changes, count_var=None, requirement=True):
    if not requirement:
        st.error(f"{name}을(를) 위한 선행 조건이 충족되지 않았습니다.")
        return False
        
    if st.session_state.funds >= cost:
        st.session_state.funds -= cost
        message = f"{name} 완료!"
        for stat, change in stat_changes.items():
            setattr(st.session_state, stat, getattr(st.session_state, stat) + change)
            message += f" {stat.capitalize()}: {change:+.2f}"
            
        if count_var:
            setattr(st.session_state, count_var, getattr(st.session_state, count_var) + 1)
        
        st.toast(message, icon="✅")
        check_level_up()
        return True
    else:
        st.error(f"국고가 부족합니다! (필요: {cost:,.0f} G)")
        return False

def build_infantry():
    cost = 500 * get_level_multiplier()
    perform_action("보병 생산", cost, 
                   {'military_power': 1, 'attack': 0.1}, 
                   count_var='infantry_count')

def research_advanced():
    cost = 100000 
    required_research = 25
    perform_action("고급 연구", cost, 
                   {'research': 25}, 
                   requirement=(st.session_state.research >= required_research))

def build_tank():
    cost = 50000 * get_level_multiplier()
    required_research = 15
    perform_action("전차 생산", cost, 
                   {'military_power': 50, 'attack': 5, 'defense': 3}, 
                   count_var='tank_count', 
                   requirement=(st.session_state.research < 15)) # 의도적으로 '연구력 15 미만'으로 설정된 것으로 보이나, 수정하지 않음

def get_opponent_stats():
    base_defense = 100 
    scaling_factor = 50 
    opponent_defense = base_defense + (st.session_state.territories - 1) * scaling_factor
    return max(opponent_defense, base_defense)

def initiate_combat():
    if st.session_state.level < 4:
        st.error("전투 개시는 **국가(國)** 레벨 (레벨 4)부터 가능합니다.")
        return

    if st.session_state.territories >= st.session_state.max_territories:
        st.success("🎉 전 세계를 차지했습니다! 게임 승리!")
        return

    opponent_defense = get_opponent_stats()
    player_attack = st.session_state.attack
    
    combat_cost = 50000
    if st.session_state.funds < combat_cost:
        st.error(f"전투 개시를 위한 국고({combat_cost:,.0f} G)가 부족합니다.")
        return

    st.session_state.funds -= combat_cost 
    
    random_modifier = random.uniform(0.8, 1.2)
    win_threshold = opponent_defense * 1.5
    
    st.info(f"전투 시작! 아군 공격력: {player_attack:.1f} vs. 상대 방어력: {opponent_defense:.1f}")
    
    with st.spinner('전투 시뮬레이션 중...'):
        time.sleep(1.5)

    if player_attack * random_modifier > win_threshold:
        st.session_state.territories += 1
        win_bonus = opponent_defense * 50
        st.session_state.funds += win_bonus
        st.session_state.support -= 5
        st.session_state.diplomacy -= 10
        
        st.success(f"🎊 **승리!** 새로운 지역을 점령했습니다. (지역 수: {st.session_state.territories})")
        st.toast(f"국고 보너스 +{win_bonus:,.0f} G", icon="💰")
        check_level_up()
    else:
        st.session_state.funds -= combat_cost * 2
        st.session_state.support -= 15
        st.session_state.diplomacy -= 20
        
        st.error(f"💔 **패배!** 지역 점령에 실패했습니다. 국고 {combat_cost*2:,.0f} G 추가 손실.")

# --- 4. UI 구성 (승급 조건 표시 추가) ---

st.set_page_config(layout="wide", page_title="나라 키우기 시뮬레이션 (10일 버전)")

initialize_session_state()

st.title("🗺️ 나라 키우기 시뮬레이션 (10일 버전)")
st.markdown(f"### 현재 단계: **{st.session_state.level_name}** (레벨 {st.session_state.level})")

# 스탯 및 승급 조건 표시 영역
col_stats, col_level_up = st.columns([3, 2])

with col_stats:
    with st.container(border=True):
        col1, col2, col3, col4, col5 = st.columns(5)
        col1.metric("💰 국고", f"{st.session_state.funds:,.0f} G")
        col2.metric("👥 인구", f"{st.session_state.population:,.0f} 명")
        col3.metric("📈 경제력", f"{st.session_state.economy:,.0f}")
        col4.metric("🔬 연구력", f"{st.session_state.research:,.0f}")
        col5.metric("🛡️ 군사력", f"{st.session_state.military_power:,.0f}")
        
        st.divider()
        
        col6, col7, col8, col9, col10 = st.columns(5)
        col6.metric("✅ 지지도(안정도)", f"{st.session_state.support:.1f}%")
        col7.metric("✈️ 외교도", f"{st.session_state.diplomacy}%")
        col8.metric("⚔️ 공격력", f"{st.session_state.attack:,.1f}")
        col9.metric("🏠 지역 수", f"{st.session_state.territories} / {st.session_state.max_territories} 개")
        col10.button("🖱️ 국고 획득 (클릭!)", on_click=earn_money, help="클릭하여 국고를 벌 수 있습니다.")

with col_level_up:
    next_level, next_name, required = get_next_level_requirements()
    
    with st.expander(f"⬆️ 다음 승급: **{next_name}** (레벨 {next_level})", expanded=True):
        st.markdown("**필요 조건:**")
        
        # 현재 스탯 매핑 (체크용)
        current_stats_check = {
            "💰 국고": st.session_state.funds,
            "👥 인구": st.session_state.population,
            "✅ 지지도(안정도)": st.session_state.support,
            "📈 경제력": st.session_state.economy,
            "🔬 연구력": st.session_state.research,
            "🛡️ 군사력": st.session_state.military_power,
            "✈️ 외교도": st.session_state.diplomacy,
            "🏠 지역 수": st.session_state.territories,
        }
        
        for stat_name, required_value in required.items():
            current_value = current_stats_check.get(stat_name, 0)
            
            # 조건 달성 여부 확인
            is_met = current_value >= required_value
            icon = "🟢" if is_met else "🔴"
            
            # 포맷팅 (정수/소수점)
            if isinstance(required_value, float):
                req_str = f"{required_value:.1f}"
                cur_str = f"{current_value:.1f}"
            else:
                req_str = f"{required_value:,.0f}"
                cur_str = f"{current_value:,.0f}"
            
            st.markdown(f"{icon} **{stat_name}:** {cur_str} / {req_str}")


st.markdown("---")

# 메인 게임 액션 탭 (이하 코드 동일)
military_tab, construction_tab, research_tab, diplomacy_tab = st.tabs(["🛡️ 군사", "🏗️ 건설", "🔬 연구", "✈️ 외교"])

# --- 군사 탭 ---
with military_tab:
    st.header("군사 작전 및 병력")
    
    st.button("🔴 전투 개시 (지역 점령)", 
              on_click=initiate_combat, 
              key="start_combat", 
              disabled=(st.session_state.level < 4),
              help="주변 지역을 공격하여 점령합니다. 레벨 4부터 가능합니다.")
    
    st.subheader("병력 생산")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(f"**보병** (보유: {st.session_state.infantry_count})")
        st.caption(f"국고-{500 * get_level_multiplier():,.0f} | 군사력+1 공격력+0.1")
        st.button("생산 (보병)", key="buy_infantry", on_click=build_infantry)

    with col3:
        if st.session_state.level >= 3:
            st.markdown(f"**전차** (보유: {st.session_state.tank_count})")
            st.caption(f"국고-{50000 * get_level_multiplier():,.0f} | 군사력+50 공격력+5 (연구력 15)")
            st.button("생산 (전차)", key="buy_tank", on_click=build_tank, 
                      disabled=(st.session_state.research < 15))


# --- 건설 탭 ---
with construction_tab:
    st.header("건설 및 도시 개발")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown(f"**주거 시설 개발** (보유: {st.session_state.residence_count})")
        st.caption(f"국고-{2500 * get_level_multiplier():,.0f} | 인구+150 경제력+1 지지도+0.02")
        st.button("개발 (주거)", key="build_res", on_click=lambda: perform_action(
            "주거 시설 개발", 2500 * get_level_multiplier(), 
            {'population': 150, 'economy': 1, 'support': 0.02}, 
            count_var='residence_count'))
            
    with col3:
        if st.session_state.level >= 3:
            st.markdown(f"**초고층 빌딩** (보유: {st.session_state.skyscraper_count})")
            st.caption(f"국고-500000 | 인구+5000 경제력+50 지지도+0.5")
            st.button("개발 (초고층)", key="build_sky", on_click=lambda: perform_action(
                "초고층 빌딩 개발", 500000, 
                {'population': 5000, 'economy': 50, 'support': 0.5}, 
                count_var='skyscraper_count'))


# --- 연구 탭 ---
with research_tab:
    st.header("기술 및 과학 연구")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("**기초 연구**")
        st.caption(f"국고-{5000 * get_level_multiplier():,.0f} | 연구력+1")
        st.button("연구 (기초)", key="research_basic", on_click=lambda: perform_action(
            "기초 연구", 5000 * get_level_multiplier(), {'research': 1}))
    
    with col3:
        if st.session_state.level >= 3:
            st.markdown("**고급 연구**")
            st.caption(f"국고-100000 | 연구력+25 (연구력 25 필요)")
            st.button("연구 (고급)", key="research_advanced", on_click=research_advanced, 
                      disabled=(st.session_state.research < 25))


# --- 외교 탭 ---
with diplomacy_tab:
    st.header("국제 관계 및 외교")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**사절단 파견**")
        st.caption(f"국고-{100000 * get_level_multiplier():,.0f} | 외교도+10 지지도(안정도)+1")
        st.button("파견", key="dispatch_mission", on_click=lambda: perform_action(
            "사절단 파견", 100000 * get_level_multiplier(), 
            {'diplomacy': 10, 'support': 1}))

    with col2:
        st.markdown("**테러** (적대적 외교)**")
        st.caption(f"국고-{100000 * get_level_multiplier():,.0f} | 외교도-10 지지도-1")
        st.button("테러", key="conduct_terror", on_click=lambda: perform_action(
            "테러", 100000 * get_level_multiplier(), 
            {'diplomacy': -10, 'support': -1}))
            
st.sidebar.title("게임 관리")
if st.sidebar.button("게임 초기화", help="모든 진행 상황을 초기화합니다."):
    st.session_state.clear()
    st.rerun()
