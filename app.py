"""
Canteen Rush AI - Main Streamlit Application
Queue management system with AI-powered wait time prediction.
"""

import streamlit as st
from streamlit_autorefresh import st_autorefresh
from datetime import datetime, timedelta
import pandas as pd

import database as db
import ai_engine

# Initialize database
db.init_db()

# Page configuration
st.set_page_config(
    page_title="Canteen Rush AI",
    page_icon="🍔",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS for premium styling
st.markdown("""
<style>
    /* Global Styles */
    .stApp {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
    }
    
    /* Header styling */
    .main-header {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem 2rem;
        border-radius: 16px;
        margin-bottom: 2rem;
        box-shadow: 0 10px 40px rgba(102, 126, 234, 0.3);
    }
    .main-header h1 {
        color: white;
        margin: 0;
        font-size: 2.2rem;
        font-weight: 700;
    }
    .main-header p {
        color: rgba(255,255,255,0.85);
        margin: 0.5rem 0 0 0;
    }
    
    /* Menu card styling */
    .menu-card {
        background: linear-gradient(145deg, #1e2a4a 0%, #243b55 100%);
        border-radius: 16px;
        padding: 1.2rem;
        text-align: center;
        border: 1px solid rgba(255,255,255,0.1);
        transition: all 0.3s ease;
        box-shadow: 0 4px 20px rgba(0,0,0,0.3);
    }
    .menu-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 8px 30px rgba(102, 126, 234, 0.4);
    }
    .menu-card img {
        border-radius: 12px;
        width: 100%;
        height: 140px;
        object-fit: cover;
    }
    .menu-card h3 {
        color: #fff;
        margin: 0.8rem 0 0.4rem 0;
        font-size: 1.2rem;
    }
    .menu-card .price {
        color: #4ade80;
        font-size: 1.4rem;
        font-weight: 700;
    }
    .menu-card .prep-time {
        color: rgba(255,255,255,0.6);
        font-size: 0.85rem;
    }
    
    /* Metric cards */
    .metric-card {
        background: linear-gradient(145deg, #1e2a4a 0%, #2d3a5a 100%);
        border-radius: 12px;
        padding: 1.2rem;
        text-align: center;
        border: 1px solid rgba(255,255,255,0.1);
    }
    .metric-card h4 {
        color: rgba(255,255,255,0.7);
        margin: 0;
        font-size: 0.9rem;
        text-transform: uppercase;
    }
    .metric-card .value {
        color: #fff;
        font-size: 2rem;
        font-weight: 700;
        margin: 0.5rem 0;
    }
    
    /* Token display */
    .token-display {
        background: linear-gradient(90deg, #4ade80 0%, #22c55e 100%);
        color: #000;
        padding: 2rem;
        border-radius: 16px;
        text-align: center;
        font-size: 2.5rem;
        font-weight: 800;
        margin: 1rem 0;
        box-shadow: 0 10px 40px rgba(74, 222, 128, 0.3);
    }
    
    /* Rush hour badge */
    .rush-badge {
        background: linear-gradient(90deg, #ef4444 0%, #dc2626 100%);
        color: white;
        padding: 0.4rem 1rem;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 600;
        display: inline-block;
        animation: pulse 2s infinite;
    }
    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.7; }
    }
    
    /* Status badges */
    .status-received { background: #3b82f6; color: white; padding: 0.3rem 0.8rem; border-radius: 12px; }
    .status-preparing { background: #f59e0b; color: white; padding: 0.3rem 0.8rem; border-radius: 12px; }
    .status-ready { background: #22c55e; color: white; padding: 0.3rem 0.8rem; border-radius: 12px; }
    
    /* Auth container */
    .auth-container {
        max-width: 450px;
        margin: 2rem auto;
        background: linear-gradient(145deg, #1e2a4a 0%, #243b55 100%);
        padding: 2.5rem;
        border-radius: 20px;
        border: 1px solid rgba(255,255,255,0.1);
        box-shadow: 0 20px 60px rgba(0,0,0,0.4);
    }
    
    /* User header */
    .user-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        background: linear-gradient(145deg, #1e2a4a 0%, #2d3a5a 100%);
        padding: 1rem 1.5rem;
        border-radius: 12px;
        margin-bottom: 1.5rem;
    }
    .user-name {
        color: #fff;
        font-size: 1.1rem;
        font-weight: 600;
    }
    .karma-score {
        background: linear-gradient(90deg, #fbbf24 0%, #f59e0b 100%);
        color: #000;
        padding: 0.4rem 1rem;
        border-radius: 20px;
        font-weight: 700;
    }
    
    /* Table styling for vendor */
    .urgent-row {
        background: rgba(239, 68, 68, 0.3) !important;
    }
    .ghost-row {
        background: rgba(234, 179, 8, 0.3) !important;
    }
    
    /* Button styling */
    .stButton > button {
        border-radius: 10px;
        font-weight: 600;
        transition: all 0.3s ease;
    }
</style>
""", unsafe_allow_html=True)


def init_session_state():
    """Initialize session state variables."""
    if "logged_in" not in st.session_state:
        st.session_state.logged_in = False
    if "role" not in st.session_state:
        st.session_state.role = None
    if "user_name" not in st.session_state:
        st.session_state.user_name = None
    if "user_id" not in st.session_state:
        st.session_state.user_id = None
    if "selected_item" not in st.session_state:
        st.session_state.selected_item = None
    if "order_placed" not in st.session_state:
        st.session_state.order_placed = False
    if "last_token" not in st.session_state:
        st.session_state.last_token = None


def render_auth_page():
    """Render authentication page with tabs."""
    st.markdown("""
        <div class="main-header" style="text-align: center;">
            <h1>🍔 Canteen Rush AI</h1>
            <p>AI-Powered Queue Management System</p>
        </div>
    """, unsafe_allow_html=True)
    
    tab1, tab2, tab3 = st.tabs(["🎓 Student Login", "📝 Register", "👨‍🍳 Vendor Login"])
    
    with tab1:
        st.markdown("### Welcome Back, Student!")
        with st.form("student_login"):
            roll_no = st.text_input("Roll Number", placeholder="e.g., 2024CS101")
            pin = st.text_input("4-Digit PIN", type="password", max_chars=4, placeholder="****")
            submitted = st.form_submit_button("🔓 Login", use_container_width=True)
            
            if submitted:
                if roll_no and len(pin) == 4:
                    name = db.verify_user(roll_no, pin)
                    if name:
                        st.session_state.logged_in = True
                        st.session_state.role = "student"
                        st.session_state.user_name = name
                        st.session_state.user_id = roll_no
                        st.rerun()
                    else:
                        st.error("❌ Invalid credentials. Please try again.")
                else:
                    st.warning("⚠️ Please enter Roll Number and 4-digit PIN.")
    
    with tab2:
        st.markdown("### Create New Account")
        with st.form("register"):
            name = st.text_input("Full Name", placeholder="John Doe")
            roll_no = st.text_input("Roll Number", placeholder="e.g., 2024CS101", key="reg_roll")
            pin = st.text_input("Create 4-Digit PIN", type="password", max_chars=4, placeholder="****", key="reg_pin")
            confirm_pin = st.text_input("Confirm PIN", type="password", max_chars=4, placeholder="****")
            submitted = st.form_submit_button("📝 Register", use_container_width=True)
            
            if submitted:
                if name and roll_no and len(pin) == 4:
                    if pin != confirm_pin:
                        st.error("❌ PINs do not match!")
                    elif db.register_user(roll_no, name, pin):
                        st.success("✅ Registration successful! Please login.")
                    else:
                        st.error("❌ Roll Number already exists.")
                else:
                    st.warning("⚠️ Please fill all fields. PIN must be 4 digits.")
    
    with tab3:
        st.markdown("### Vendor Access")
        with st.form("vendor_login"):
            username = st.text_input("Username", placeholder="admin")
            password = st.text_input("Password", type="password", placeholder="****")
            submitted = st.form_submit_button("🔐 Vendor Login", use_container_width=True)
            
            if submitted:
                if username == "admin" and password == "1234":
                    st.session_state.logged_in = True
                    st.session_state.role = "vendor"
                    st.session_state.user_name = "Admin"
                    st.rerun()
                else:
                    st.error("❌ Invalid vendor credentials.")


def render_student_interface():
    """Render student ordering interface."""
    # User Header
    col1, col2, col3 = st.columns([2, 1, 1])
    with col1:
        st.markdown(f"""
            <div class="main-header">
                <h1>🍔 Canteen Rush AI</h1>
                <p>Welcome, {st.session_state.user_name}!</p>
            </div>
        """, unsafe_allow_html=True)
    with col3:
        if st.button("🚪 Logout", use_container_width=True):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()
    
    # User info bar
    st.markdown(f"""
        <div class="user-header">
            <span class="user-name">👤 {st.session_state.user_name} ({st.session_state.user_id})</span>
            <span class="karma-score">⭐ Reliability Score: 100</span>
        </div>
    """, unsafe_allow_html=True)
    
    # Check if order was just placed
    if st.session_state.order_placed and st.session_state.last_token:
        st.balloons()
        st.markdown(f"""
            <div class="token-display">
                🎉 Your Token: {st.session_state.last_token}
            </div>
        """, unsafe_allow_html=True)
        st.success("Order placed successfully! Show this token at the counter.")
        if st.button("📋 Place Another Order", use_container_width=True):
            st.session_state.order_placed = False
            st.session_state.last_token = None
            st.session_state.selected_item = None
            st.rerun()
        return
    
    # Menu Section
    st.markdown("## 📋 Today's Menu")
    
    menu_items = db.get_menu()
    
    if not menu_items:
        st.warning("No items available right now. Please check back later.")
        return
    
    # Display menu as cards
    cols = st.columns(min(len(menu_items), 5))
    
    for idx, item in enumerate(menu_items):
        with cols[idx % 5]:
            st.markdown(f"""
                <div class="menu-card">
                    <img src="{item['image_url']}" alt="{item['item_name']}" 
                         onerror="this.src='https://via.placeholder.com/300x140?text={item['item_name']}'">
                    <h3>{item['item_name']}</h3>
                    <p class="price">₹{item['price']}</p>
                    <p class="prep-time">⏱️ {item['avg_prep_time']} mins prep</p>
                </div>
            """, unsafe_allow_html=True)
            if st.button(f"Select", key=f"select_{item['id']}", use_container_width=True):
                st.session_state.selected_item = item
    
    # Prediction & Order Section
    if st.session_state.selected_item:
        st.markdown("---")
        item = st.session_state.selected_item
        
        # Get AI prediction
        prediction = ai_engine.calculate_wait_time(item['avg_prep_time'])
        
        st.markdown(f"### 🛒 Selected: {item['item_name']}")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Prediction info box
            rush_badge = '<span class="rush-badge">🔥 HIGH TRAFFIC</span>' if prediction['is_rush_hour'] else ''
            st.markdown(f"""
                <div class="metric-card">
                    <h4>AI Prediction</h4>
                    <div class="value">{prediction['formatted_time']}</div>
                    <p style="color: rgba(255,255,255,0.6);">Estimated pickup in ~{prediction['minutes']} mins</p>
                    {rush_badge}
                </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
                <div class="metric-card">
                    <h4>Order Summary</h4>
                    <div class="value">₹{item['price']}</div>
                    <p style="color: rgba(255,255,255,0.6);">{item['item_name']}</p>
                </div>
            """, unsafe_allow_html=True)
        
        st.info(f"📊 Based on current load ({prediction['active_orders']} orders), your pickup is estimated at **{prediction['formatted_time']}**")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("✅ Confirm Order", use_container_width=True, type="primary"):
                token = db.add_order(
                    st.session_state.user_name,
                    st.session_state.user_id,
                    item['item_name'],
                    prediction['formatted_time']
                )
                st.session_state.order_placed = True
                st.session_state.last_token = token
                st.rerun()
        
        with col2:
            if st.button("❌ Cancel", use_container_width=True):
                st.session_state.selected_item = None
                st.rerun()


def render_vendor_dashboard():
    """Render vendor dashboard with queue management."""
    # Auto-refresh every 10 seconds
    st_autorefresh(interval=10000, limit=None, key="vendor_refresh")
    
    # Header
    col1, col2 = st.columns([3, 1])
    with col1:
        st.markdown("""
            <div class="main-header">
                <h1>👨‍🍳 Vendor Dashboard</h1>
                <p>Queue Management & Order Processing</p>
            </div>
        """, unsafe_allow_html=True)
    with col2:
        if st.button("🚪 Logout", use_container_width=True):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()
    
    # Get stats
    stats = ai_engine.get_queue_stats()
    
    # Metrics row
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
            <div class="metric-card">
                <h4>Queue Load</h4>
                <div class="value" style="color: {'#ef4444' if stats['queue_load'] > 20 else '#4ade80'};">
                    {stats['queue_load']}
                </div>
                <p style="color: rgba(255,255,255,0.6);">Active Orders</p>
            </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
            <div class="metric-card">
                <h4>Est. Wait Time</h4>
                <div class="value">{stats['avg_wait_minutes']}</div>
                <p style="color: rgba(255,255,255,0.6);">Minutes</p>
            </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
            <div class="metric-card">
                <h4>Rush Status</h4>
                <div class="value" style="font-size: 1.5rem;">{'🔥 RUSH' if stats['is_rush_hour'] else '✅ Normal'}</div>
                <p style="color: rgba(255,255,255,0.6);">Traffic Level</p>
            </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown("""
            <div class="metric-card">
                <h4>Sustainability Score</h4>
                <div class="value" style="color: #4ade80;">98%</div>
                <p style="color: rgba(255,255,255,0.6);">SDG Metric</p>
            </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Queue Table Section
    st.markdown("## 📋 Order Queue")
    
    orders = db.get_active_orders()
    
    if not orders:
        st.info("🎉 No pending orders. Queue is empty!")
    else:
        # Sort by predicted pickup time
        orders_df = pd.DataFrame(orders)
        
        # Process each order
        now = datetime.now()
        
        for order in orders:
            # Check urgency
            is_urgent = False
            is_ghost = False
            
            # Parse order time for ghost detection
            try:
                order_time = datetime.strptime(order['order_time'], "%Y-%m-%d %H:%M:%S")
                minutes_since_ready = 0
                
                if order['status'] == 'Ready':
                    minutes_since_ready = (now - order_time).total_seconds() / 60
                    if minutes_since_ready > 20:
                        is_ghost = True
                
                # Check if pickup time is within 5 mins
                pickup_str = order['predicted_pickup_time']
                try:
                    pickup_time = datetime.strptime(f"{now.strftime('%Y-%m-%d')} {pickup_str}", "%Y-%m-%d %I:%M %p")
                    time_diff = (pickup_time - now).total_seconds() / 60
                    if 0 < time_diff < 5:
                        is_urgent = True
                except:
                    pass
            except:
                pass
            
            # Determine row style
            row_class = ""
            if is_ghost:
                row_class = "background: rgba(234, 179, 8, 0.3);"
            elif is_urgent:
                row_class = "background: rgba(239, 68, 68, 0.3);"
            
            # Status badge
            status_class = {
                'Received': 'status-received',
                'Preparing': 'status-preparing',
                'Ready': 'status-ready'
            }.get(order['status'], '')
            
            col1, col2, col3, col4, col5 = st.columns([1, 2, 2, 1.5, 2])
            
            with col1:
                st.markdown(f"**{order['token_id']}**")
            
            with col2:
                st.write(f"📦 {order['item_name']}")
                st.caption(f"👤 {order['student_name']}")
            
            with col3:
                st.markdown(f"<span class='{status_class}'>{order['status']}</span>", unsafe_allow_html=True)
                if is_ghost:
                    st.warning("⚠️ No-Show Alert!")
            
            with col4:
                st.write(f"🕐 {order['predicted_pickup_time']}")
                if is_urgent:
                    st.error("⏰ Urgent!")
            
            with col5:
                # Action buttons based on status
                if order['status'] == 'Received':
                    if st.button("🍳 Start Cooking", key=f"cook_{order['id']}"):
                        db.update_status(order['id'], 'Preparing')
                        st.rerun()
                
                elif order['status'] == 'Preparing':
                    if st.button("✅ Mark Ready", key=f"ready_{order['id']}"):
                        db.update_status(order['id'], 'Ready')
                        st.rerun()
                
                elif order['status'] == 'Ready':
                    btn_col1, btn_col2 = st.columns(2)
                    with btn_col1:
                        if st.button("📤 Complete", key=f"complete_{order['id']}"):
                            db.update_status(order['id'], 'Collected')
                            st.rerun()
                    with btn_col2:
                        if is_ghost:
                            if st.button("💀 Expire", key=f"expire_{order['id']}"):
                                db.update_status(order['id'], 'Expired')
                                st.rerun()
            
            st.markdown("---")
    
    # Menu Management Section
    st.markdown("## 🍽️ Menu Management (86 Logic)")
    
    all_menu = db.get_all_menu()
    
    cols = st.columns(5)
    for idx, item in enumerate(all_menu):
        with cols[idx % 5]:
            status_text = "✅ Available" if item['is_available'] else "❌ 86'd"
            btn_text = "86 Item" if item['is_available'] else "Restore"
            
            st.markdown(f"""
                <div class="menu-card" style="padding: 0.8rem;">
                    <h3 style="font-size: 1rem;">{item['item_name']}</h3>
                    <p style="color: {'#4ade80' if item['is_available'] else '#ef4444'};">{status_text}</p>
                </div>
            """, unsafe_allow_html=True)
            
            if st.button(btn_text, key=f"toggle_{item['id']}", use_container_width=True):
                db.toggle_availability(item['item_name'])
                st.rerun()


def main():
    """Main application entry point."""
    init_session_state()
    
    if not st.session_state.logged_in:
        render_auth_page()
    elif st.session_state.role == "student":
        render_student_interface()
    elif st.session_state.role == "vendor":
        render_vendor_dashboard()


if __name__ == "__main__":
    main()
