"""
Manless Check-in Control Room - Dashboard
Ferry Self Service - Operator Dashboard
Built with Streamlit
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import time
import random
import qrcode
import io
from PIL import Image

# Page configuration
st.set_page_config(
    page_title="Control Room - Ferry Self Service",
    page_icon="🎛️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main {
        background-color: #f0f2f6;
    }
    .stMetric {
        background-color: white;
        padding: 15px;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .loket-card {
        background-color: white;
        padding: 20px;
        border-radius: 10px;
        border-left: 5px solid #007bff;
        margin: 10px 0;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .loket-card-error {
        border-left-color: #dc3545;
        background-color: #f8d7da;
    }
    .loket-card-warning {
        border-left-color: #ffc107;
        background-color: #fff3cd;
    }
    .loket-card-success {
        border-left-color: #28a745;
        background-color: #d4edda;
    }
    .device-button {
        margin: 5px;
        padding: 10px 20px;
        border-radius: 5px;
        border: none;
        cursor: pointer;
        font-weight: bold;
    }
    .btn-success {
        background-color: #28a745;
        color: white;
    }
    . btn-danger {
        background-color: #dc3545;
        color: white;
    }
    .btn-warning {
        background-color: #ffc107;
        color: black;
    }
    .validation-panel {
        background-color: white;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    h1, h2, h3 {
        color: #2c3e50;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 10px;
    }
    . stTabs [data-baseweb="tab"] {
        height: 50px;
        padding: 10px 20px;
        font-size: 16px;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'operator_name' not in st.session_state:
    st.session_state.operator_name = "Operator 1"
if 'loket_data' not in st.session_state:
    st.session_state.loket_data = {}
if 'validation_requests' not in st.session_state:
    st.session_state.validation_requests = []
if 'alerts' not in st.session_state:
    st.session_state.alerts = []
if 'shift_data' not in st.session_state:
    st.session_state.shift_data = {
        'total_checkins': 0,
        'successful': 0,
        'failed': 0
    }
if 'show_tutup_dinas' not in st.session_state:
    st.session_state.show_tutup_dinas = False
if 'shift_closed' not in st.session_state:
    st.session_state.shift_closed = False
if 'show_confirmation_dialog' not in st.session_state:
    st.session_state.show_confirmation_dialog = False
if 'selected_loket_for_confirmation' not in st.session_state:
    st.session_state.selected_loket_for_confirmation = None

# Sample data generator
def generate_loket_data():
    """Generate sample loket data"""
    lokets = []
    statuses = ['active', 'idle', 'error', 'warning']
    
    for i in range(1, 7):
        status = random.choice(statuses)
        loket = {
            'id': f'loket_{i:03d}',
            'name': f'Loket Self Check-in {i}',
            'status': status,
            'config_label': random.choice(['Spesifik (III A)', 'Spesifik (II)', 'Non-Aktif']),
            'is_holiday': random.choice([True, False]),
            'current_activity': random.choice([
                'Idle',
                'Scanning barcode',
                'Processing payment',
                'Printing boarding pass',
                'Error: CCTV offline'
            ]),
            'activity_duration': random.randint(0, 300),
            'total_checkins_today': random.randint(20, 80),
            'devices': {
                'sirine': random.choice(['on', 'off']),
                'gate': random.choice(['open', 'closed']),
                'cctv': random.choice(['online', 'offline']),
                'printer': random.choice(['ready', 'error'])
            },
            'alert_message': None if status != 'error' else random.choice([
                'Belanja Tidak Selesai',
                'CCTV Connection Lost',
                'Printer Paper Empty'
            ])
        }
        lokets. append(loket)
    
    return lokets

def generate_validation_requests():
    """Generate sample validation requests"""
    requests = []
    
    for i in range(random.randint(0, 3)):
        req = {
            'id': f'VALREQ_{datetime.now().strftime("%Y%m%d")}_{i:04d}',
            'booking_code': f'BK{random.randint(1000, 9999)}',
            'loket_id': f'loket_{random.randint(1, 6):03d}',
            'vehicle_plate': f'{random.choice(["B", "D", "A"])}{random.randint(1000, 9999)}{random.choice(["AB", "CD", "XY"])}',
            'booked_class': random.choice(['Golongan III', 'Golongan IV-A']),
            'detected_weight': random.randint(3000, 9000),
            'detected_dimensions': {
                'length': random.randint(400, 700),
                'width': random. randint(180, 250),
                'height': random. randint(200, 300)
            },
            'requested_at': datetime.now() - timedelta(minutes=random.randint(1, 10)),
            'status': 'pending',
            'cctv_snapshot': 'https://via.placeholder.com/400x300? text=CCTV+Snapshot'
        }
        requests.append(req)
    
    return requests

def generate_shift_statistics():
    """Generate shift statistics"""
    return {
        'total_checkins': random.randint(150, 250),
        'successful': random. randint(140, 240),
        'failed': random. randint(5, 15),
        'class_upgrades': random.randint(10, 30),
        'class_downgrades': random.randint(5, 15),
        'total_revenue': random.randint(50000000, 100000000),
        'average_duration': random.randint(150, 200),
        'peak_hour': f'{random.randint(8, 16):02d}:00'
    }

# Login page
def login_page():
    """Login page for operators"""
    st.markdown("<h1 style='text-align: center;'>🎛️ Ferry Self Service</h1>", unsafe_allow_html=True)
    st. markdown("<h2 style='text-align: center;'>Control Room Dashboard</h2>", unsafe_allow_html=True)
    
    st.markdown("<br><br>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("<div style='background-color: white; padding: 40px; border-radius: 15px; box-shadow: 0 4px 6px rgba(0,0,0,0. 1);'>", unsafe_allow_html=True)
        
        st.markdown("### 🚢 Login Operator")
        
        username = st.text_input("Username", placeholder="operator_001")
        password = st.text_input("Password", type="password", placeholder="••••••••")
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        if st. button("Login", use_container_width=True, type="primary"):
            if username and password:
                st.session_state.logged_in = True
                st.session_state. operator_name = username
                st.rerun()
            else:
                st.error("Username dan password harus diisi!")
        
        st.markdown("</div>", unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        st.info("💡 Demo: Gunakan username dan password apa saja untuk login")

# Main dashboard
def main_dashboard():
    """Main control room dashboard"""
    
    # Sidebar
    with st.sidebar:
        st.markdown(f"### 👤 {st.session_state.operator_name}")
        st.markdown(f"**Shift:** Morning (06:00 - 14:00)")
        st.markdown(f"**Login:** {datetime.now().strftime('%H:%M:%S')}")
        
        st.markdown("---")
        
        st.markdown("### 🎛️ Quick Actions")
        
        if st.button("🔔 Tutup Semua Sirine", use_container_width=True):
            st.success("✅ Semua sirine dimatikan")
        
        if st.button("📊 Tutup Dinas", use_container_width=True):
            st.session_state.show_tutup_dinas = True
            st.rerun()
        
        if st.button("🔄 Refresh Data", use_container_width=True):
            st.session_state.loket_data = generate_loket_data()
            st.rerun()
        
        st.markdown("---")
        
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.logged_in = False
            st.rerun()
    
    # Header
    col1, col2, col3 = st.columns([2, 1, 1])
    with col1:
        st.markdown("# 🎛️ Ferry Self Service - Control Room")
    with col2:
        st. markdown(f"### {datetime.now().strftime('%d %b %Y')}")
    with col3:
        current_time = st.empty()
        current_time.markdown(f"### {datetime.now().strftime('%H:%M:%S')}")
    
    st.markdown("---")
    
    # Main tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📊 Dashboard",
        "🚗 Validasi Kendaraan", 
        "🖥️ Monitor Loket",
        "⚠️ Alerts & Logs",
        "📈 Laporan"
    ])
    
    with tab1:
        dashboard_tab()
    
    with tab2:
        validation_tab()
    
    with tab3:
        loket_monitor_tab()
    
    with tab4:
        alerts_tab()
    
    with tab5:
        reports_tab()
    
    # Show confirmation dialog if triggered
    if st.session_state.show_confirmation_dialog:
        show_confirmation_dialog()

def dashboard_tab():
    """Dashboard overview tab"""
    
    st.markdown("## Dashboard Overview")
    
    # Metrics
    col1, col2, col3, col4, col5 = st.columns(5)
    
    stats = generate_shift_statistics()
    
    with col1:
        st.metric(
            label="Total Check-ins",
            value=stats['total_checkins'],
            delta=f"+{random.randint(5, 15)} dari kemarin"
        )
    
    with col2:
        st.metric(
            label="Berhasil",
            value=stats['successful'],
            delta=f"{(stats['successful']/stats['total_checkins']*100):.1f}%"
        )
    
    with col3:
        st. metric(
            label="Gagal",
            value=stats['failed'],
            delta=f"-{random.randint(1, 3)} dari kemarin",
            delta_color="inverse"
        )
    
    with col4:
        st. metric(
            label="Avg Duration",
            value=f"{stats['average_duration']}s",
            delta=f"-{random.randint(5, 15)}s"
        )
    
    with col5:
        st.metric(
            label="Peak Hour",
            value=stats['peak_hour'],
            delta=None
        )
    
    st.markdown("---")
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 📈 Check-in Trend (Hourly)")
        
        # Generate sample hourly data
        hours = [f"{h:02d}:00" for h in range(6, 15)]
        checkins = [random.randint(10, 40) for _ in hours]
        
        df_trend = pd.DataFrame({
            'Hour': hours,
            'Check-ins': checkins
        })
        
        fig_trend = px.line(
            df_trend,
            x='Hour',
            y='Check-ins',
            markers=True,
            title="Hourly Check-in Trend"
        )
        fig_trend.update_layout(height=300)
        st.plotly_chart(fig_trend, use_container_width=True)
    
    with col2:
        st.markdown("### 🚗 Vehicle Class Distribution")
        
        class_data = {
            'Class': ['Gol II', 'Gol III', 'Gol IV-A', 'Gol IV-B', 'Gol V'],
            'Count': [
                random.randint(20, 40),
                random.randint(60, 100),
                random. randint(40, 80),
                random. randint(20, 40),
                random.randint(10, 30)
            ]
        }
        
        fig_pie = px.pie(
            class_data,
            values='Count',
            names='Class',
            title="Vehicle Class Distribution"
        )
        fig_pie. update_layout(height=300)
        st.plotly_chart(fig_pie, use_container_width=True)
    
    st.markdown("---")
    
    # Loket status summary
    st.markdown("### 🖥️ Loket Status Summary")
    
    loket_data = generate_loket_data()
    
    cols = st.columns(3)
    
    for idx, loket in enumerate(loket_data):
        with cols[idx % 3]:
            status_color = {
                'active': '🟢',
                'idle': '⚪',
                'error': '🔴',
                'warning': '🟡'
            }
            
            st.markdown(f"""
            <div class='loket-card loket-card-{loket['status']}'>
                <h4>{status_color. get(loket['status'], '⚪')} {loket['name']}</h4>
                <p><strong>Status:</strong> {loket['config_label']}</p>
                <p><strong>Activity:</strong> {loket['current_activity']}</p>
                <p><strong>Check-ins Today:</strong> {loket['total_checkins_today']}</p>
            </div>
            """, unsafe_allow_html=True)

@st.dialog("Loket Self Checkin 2", width="large")
def show_confirmation_dialog():
    """Show vehicle class confirmation dialog"""
    
    loket_info = st.session_state.selected_loket_for_confirmation
    
    if not loket_info:
        st.error("Data loket tidak ditemukan")
        return
    
    # Main layout with 3 columns
    col1, col2, col3 = st.columns([2, 2, 2])
    
    with col1:
        st.markdown("### Kamera CCTV")
        st.markdown("<div style='background-color: #1a1a1a; padding: 10px; border-radius: 5px; text-align: center;'>", unsafe_allow_html=True)
        st.markdown("<div style='background-color: #333; height: 250px; display: flex; align-items: center; justify-content: center; border-radius: 5px;'>", unsafe_allow_html=True)
        st.markdown("<p style='color: white; font-size: 18px;'>📹 Display CCTV</p>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)
    
    with col2:
        st.markdown("### Pilihan Golongan :")
        
        # Radio buttons for vehicle class selection
        vehicle_classes = [
            "Golongan II",
            "Golongan III",
            "Golongan IV A",
            "Golongan IV B"
        ]
        
        selected_class = st.radio(
            "Pilih Golongan",
            options=vehicle_classes,
            index=1,
            label_visibility="collapsed"
        )
    
    with col3:
        st.markdown("### Dimensi & Berat")
        
        panjang = st.text_input(
            "Panjang",
            value="",
            placeholder="Masukkan panjang (cm)",
            key="panjang_input"
        )
        
        lebar = st.text_input(
            "Lebar",
            value="",
            placeholder="Masukkan lebar (cm)",
            key="lebar_input"
        )
        
        berat = st.text_input(
            "Berat",
            value="",
            placeholder="Masukkan berat (kg)",
            key="berat_input"
        )
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Confirmation button
    col_btn1, col_btn2, col_btn3 = st.columns([1, 1, 1])
    
    with col_btn2:
        if st.button("✅ Konfirmasi", use_container_width=True, type="primary"):
            # Validate inputs
            if panjang and lebar and berat:
                st.success(f"✅ Konfirmasi berhasil!\n\nGolongan: {selected_class}\nPanjang: {panjang} cm\nLebar: {lebar} cm\nBerat: {berat} kg")
                time.sleep(1)
                st.session_state.show_confirmation_dialog = False
                st.rerun()
            else:
                st.warning("⚠️ Mohon lengkapi semua data dimensi dan berat")

def validation_tab():
    """Vehicle class validation tab"""
    
    st.markdown("## 🚗 Validasi Golongan Kendaraan")
    
    # Generate validation requests
    if not st.session_state.validation_requests:
        st.session_state.validation_requests = generate_validation_requests()
    
    validation_requests = st.session_state.validation_requests
    
    if not validation_requests:
        st.info("✅ Tidak ada request validasi saat ini")
        
        if st.button("🔄 Refresh"):
            st.session_state. validation_requests = generate_validation_requests()
            st.rerun()
        
        return
    
    # Request list and details
    col1, col2 = st. columns([1, 2])
    
    with col1:
        st.markdown("### 📋 Request List")
        
        selected_request = None
        
        for idx, req in enumerate(validation_requests):
            if st.button(
                f"📄 {req['booking_code']}\n{req['vehicle_plate']}\n⏱️ {(datetime.now() - req['requested_at']).seconds // 60}m ago",
                key=f"req_{idx}",
                use_container_width=True
            ):
                selected_request = req
        
        if not selected_request and validation_requests:
            selected_request = validation_requests[0]
    
    with col2:
        if selected_request:
            st. markdown("### 🔍 Validation Details")
            
            # CCTV Snapshot
            col_img, col_info = st.columns([1, 1])
            
            with col_img:
                st.markdown("#### 📹 CCTV Snapshot")
                st.image(selected_request['cctv_snapshot'], use_container_width=True)
            
            with col_info:
                st. markdown("#### ℹ️ Vehicle Information")
                
                st.markdown(f"""
                **Booking Code:** {selected_request['booking_code']}
                
                **Nomor Polisi:** {selected_request['vehicle_plate']}
                
                **Golongan Dipesan:** {selected_request['booked_class']}
                
                **Berat Terdeteksi:** {selected_request['detected_weight']} kg
                
                **Dimensi:**
                - Panjang: {selected_request['detected_dimensions']['length']} cm
                - Lebar: {selected_request['detected_dimensions']['width']} cm
                - Tinggi: {selected_request['detected_dimensions']['height']} cm
                """)
            
            st.markdown("---")
            
            # Validation actions
            st.markdown("### ✅ Hasil Validasi")
            
            col_action1, col_action2 = st.columns(2)
            
            with col_action1:
                validated_class = st.selectbox(
                    "Golongan Tervalidasi",
                    options=['Golongan II', 'Golongan III', 'Golongan IV-A', 'Golongan IV-B', 'Golongan V'],
                    index=2
                )
                
                additional_fee = st.number_input(
                    "Biaya Tambahan (Rp)",
                    min_value=0,
                    max_value=500000,
                    value=0,
                    step=10000
                )
            
            with col_action2:
                notes = st.text_area(
                    "Catatan Validasi",
                    placeholder="Masukkan catatan.. .",
                    height=100
                )
            
            st.markdown("---")
            
            # Action buttons
            col_btn1, col_btn2, col_btn3 = st. columns(3)
            
            with col_btn1:
                if st.button("✅ Setujui (Golongan Sesuai)", use_container_width=True, type="primary"):
                    st.success(f"✅ Validasi disetujui untuk {selected_request['booking_code']}")
                    st.session_state.validation_requests. remove(selected_request)
                    time.sleep(1)
                    st.rerun()
            
            with col_btn2:
                if st. button("🔼 Naik Golongan", use_container_width=True):
                    st.warning(f"⬆️ Request naik golongan untuk {selected_request['booking_code']}\nBiaya tambahan: Rp {additional_fee:,}")
                    st.session_state.validation_requests.remove(selected_request)
                    time.sleep(1)
                    st.rerun()
            
            with col_btn3:
                if st.button("❌ Tolak", use_container_width=True):
                    st.error(f"❌ Validasi ditolak untuk {selected_request['booking_code']}")
                    st. session_state.validation_requests. remove(selected_request)
                    time.sleep(1)
                    st.rerun()

def loket_monitor_tab():
    """Loket monitoring and control tab"""
    
    st. markdown("## 🖥️ Monitor & Kontrol Loket")
    
    loket_data = generate_loket_data()
    
    # Filter
    col_filter1, col_filter2 = st.columns([3, 1])
    
    with col_filter1:
        status_filter = st.multiselect(
            "Filter Status",
            options=['active', 'idle', 'error', 'warning'],
            default=['active', 'error', 'warning']
        )
    
    with col_filter2:
        if st.button("🔄 Refresh", use_container_width=True):
            st.rerun()
    
    # Loket cards
    filtered_lokets = [l for l in loket_data if l['status'] in status_filter]
    
    for loket in filtered_lokets:
        with st.expander(f"{loket['name']} - {loket['status']. upper()}", expanded=loket['status'] == 'error'):
            col1, col2, col3 = st.columns([2, 2, 1])
            
            with col1:
                st. markdown("#### 📊 Status")
                st.markdown(f"""
                **Status Konfigurasi:** {loket['config_label']}
                
                **Status Libur:** {'Non-Aktif' if loket['is_holiday'] else 'Aktif'}
                
                **Current Activity:** {loket['current_activity']}
                
                **Duration:** {loket['activity_duration']}s
                
                **Check-ins Today:** {loket['total_checkins_today']}
                """)
                
                if loket['alert_message']:
                    st. error(f"⚠️ {loket['alert_message']}")
            
            with col2:
                st.markdown("#### 🎛️ Device Status")
                
                device_icons = {
                    'sirine': '🔔',
                    'gate': '🚧',
                    'cctv': '📹',
                    'printer': '🖨️'
                }
                
                for device, status in loket['devices'].items():
                    status_indicator = '🟢' if status in ['on', 'online', 'ready', 'open'] else '🔴'
                    st.markdown(f"{device_icons. get(device, '⚙️')} **{device. title()}:** {status_indicator} {status}")
            
            with col3:
                st.markdown("#### 🎮 Controls")
                
                if st.button("🔔 Toggle Sirine", key=f"sirine_{loket['id']}", use_container_width=True):
                    st.info(f"Sirine toggled for {loket['name']}")
                
                if st.button("🚧 Toggle Gate", key=f"gate_{loket['id']}", use_container_width=True):
                    st. info(f"Gate toggled for {loket['name']}")
                
                if st.button("📹 View CCTV", key=f"cctv_{loket['id']}", use_container_width=True):
                    st.session_state.selected_loket_for_confirmation = loket
                    st.session_state.show_confirmation_dialog = True
                    st.rerun()
                
                if st.button("🔄 Restart", key=f"restart_{loket['id']}", use_container_width=True):
                    st.warning(f"Restarting {loket['name']}...")

def alerts_tab():
    """Alerts and logs tab"""
    
    st.markdown("## ⚠️ Alerts & System Logs")
    
    # Generate sample alerts
    alert_types = ['error', 'warning', 'info']
    alert_messages = [
        "CCTV connection lost at Loket 3",
        "Printer paper low at Loket 1",
        "High queue detected at Loket 5",
        "Payment gateway timeout at Loket 2",
        "Barcode scanner malfunction at Loket 4"
    ]
    
    # Active alerts
    st.markdown("### 🔴 Active Alerts")
    
    active_alerts = []
    for i in range(random.randint(2, 5)):
        active_alerts.append({
            'id': f'ALERT_{i:04d}',
            'type': random.choice(alert_types),
            'loket': f'Loket {random.randint(1, 6)}',
            'message': random.choice(alert_messages),
            'timestamp': datetime.now() - timedelta(minutes=random.randint(1, 30)),
            'status': 'active'
        })
    
    for alert in active_alerts:
        alert_color = {
            'error': '🔴',
            'warning': '🟡',
            'info': '🔵'
        }
        
        col1, col2, col3 = st.columns([3, 2, 1])
        
        with col1:
            st. markdown(f"{alert_color[alert['type']]} **{alert['message']}**")
        
        with col2:
            st.markdown(f"📍 {alert['loket']} | ⏱️ {(datetime.now() - alert['timestamp']).seconds // 60}m ago")
        
        with col3:
            if st.button("✅ Resolve", key=f"resolve_{alert['id']}", use_container_width=True):
                st.success("Alert resolved")
    
    st.markdown("---")
    
    # System logs
    st.markdown("### 📝 System Logs")
    
    log_data = []
    log_types = ['Check-in', 'Validation', 'Payment', 'Error', 'Device Control']
    
    for i in range(20):
        log_data.append({
            'Timestamp': (datetime.now() - timedelta(minutes=i*5)).strftime('%H:%M:%S'),
            'Type': random.choice(log_types),
            'Loket': f'Loket {random.randint(1, 6)}',
            'Message': f'Log message {i+1}',
            'Status': random.choice(['Success', 'Failed', 'Warning'])
        })
    
    df_logs = pd.DataFrame(log_data)
    
    # Add color to status
    def highlight_status(val):
        if val == 'Success':
            return 'background-color: #d4edda'
        elif val == 'Failed':
            return 'background-color: #f8d7da'
        elif val == 'Warning':
            return 'background-color: #fff3cd'
        return ''
    
    st.dataframe(
        df_logs. style.applymap(highlight_status, subset=['Status']),
        use_container_width=True,
        height=400
    )
    
    # Export logs
    if st.button("📥 Export Logs (CSV)", use_container_width=True):
        csv = df_logs.to_csv(index=False)
        st.download_button(
            label="Download CSV",
            data=csv,
            file_name=f"system_logs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv"
        )

def reports_tab():
    """Reports and analytics tab"""
    
    st.markdown("## 📈 Laporan & Analitik")
    
    # Report type selection
    report_type = st.selectbox(
        "Pilih Jenis Laporan",
        options=[
            "Rekap Check-in",
            "Rekap Naik Golongan",
            "Rekap Turun Golongan",
            "Performance Report",
            "Device Status Report"
        ]
    )
    
    # Date range
    col_date1, col_date2 = st.columns(2)
    
    with col_date1:
        start_date = st.date_input("Tanggal Mulai", datetime.now() - timedelta(days=7))
    
    with col_date2:
        end_date = st.date_input("Tanggal Akhir", datetime.now())
    
    st.markdown("---")
    
    if report_type == "Rekap Check-in":
        show_checkin_report()
    elif report_type == "Rekap Naik Golongan":
        show_upgrade_report()
    elif report_type == "Rekap Turun Golongan":
        show_downgrade_report()
    elif report_type == "Performance Report":
        show_performance_report()
    else:
        show_device_report()

def show_checkin_report():
    """Show check-in summary report"""
    
    st. markdown("### 📊 Rekap Kendaraan Check-in")
    
    # Sample data
    checkin_data = {
        'Golongan': ['Golongan II', 'Golongan III', 'Golongan IV-A', 'Golongan IV-B', 'Golongan V'],
        'Jumlah Kendaraan': [150, 450, 300, 100, 50],
        'Persentase': [15.0, 45.0, 30.0, 10.0, 5.0],
        'Produksi Utama': [
            'Sepeda Motor',
            'Mobil Penumpang',
            'Minibus',
            'Bus',
            'Truck Besar'
        ]
    }
    
    df_checkin = pd.DataFrame(checkin_data)
    
    # Display table
    st.dataframe(df_checkin, use_container_width=True)
    
    # Total
    st.markdown(f"**Total Check-in:** {df_checkin['Jumlah Kendaraan'].sum()} kendaraan")
    
    # Chart
    fig = px.bar(
        df_checkin,
        x='Golongan',
        y='Jumlah Kendaraan',
        title='Distribusi Check-in per Golongan',
        text='Jumlah Kendaraan'
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # Export button
    if st.button("📥 Export Report (Excel)", use_container_width=True):
        st.success("✅ Report exported successfully!")

def show_upgrade_report():
    """Show class upgrade report"""
    
    st.markdown("### 📈 Rekap Kendaraan Naik Golongan")
    
    upgrade_data = {
        'Dari': ['Golongan II', 'Golongan III', 'Golongan IV-A'],
        'Ke': ['Golongan III', 'Golongan IV-A', 'Golongan IV-B'],
        'Jumlah': [25, 180, 95],
        'Nominal per Kendaraan': [25000, 25000, 50000],
        'Total Nominal': [625000, 4500000, 4750000]
    }
    
    df_upgrade = pd.DataFrame(upgrade_data)
    
    st.dataframe(df_upgrade, use_container_width=True)
    
    total_vehicles = df_upgrade['Jumlah'].sum()
    total_revenue = df_upgrade['Total Nominal'].sum()
    
    col1, col2 = st. columns(2)
    with col1:
        st.metric("Total Kendaraan Naik Golongan", f"{total_vehicles}")
    with col2:
        st.metric("Total Pendapatan Tambahan", f"Rp.  {total_revenue:,}")

def show_downgrade_report():
    """Show class downgrade report"""
    
    st.markdown("### 📉 Rekap Kendaraan Turun Golongan")
    
    downgrade_data = {
        'Dari': ['Golongan IV-B', 'Golongan IV-A', 'Golongan III'],
        'Ke': ['Golongan IV-A', 'Golongan III', 'Golongan II'],
        'Jumlah': [15, 45, 20],
        'Nominal per Kendaraan': [50000, 25000, 25000],
        'Total Refund': [750000, 1125000, 500000]
    }
    
    df_downgrade = pd. DataFrame(downgrade_data)
    
    st.dataframe(df_downgrade, use_container_width=True)
    
    total_vehicles = df_downgrade['Jumlah'].sum()
    total_refund = df_downgrade['Total Refund'].sum()
    
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Total Kendaraan Turun Golongan", f"{total_vehicles}")
    with col2:
        st. metric("Total Refund", f"Rp. {total_refund:,}")

def show_performance_report():
    """Show performance metrics report"""
    
    st.markdown("### ⚡ Performance Report")
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Avg Check-in Time", "3m 15s", "-15s")
    with col2:
        st.metric("Success Rate", "96.2%", "+1.5%")
    with col3:
        st.metric("System Uptime", "99.8%", "+0.2%")
    with col4:
        st.metric("Customer Satisfaction", "4.5/5. 0", "+0.3")
    
    st.markdown("---")
    
    # Performance trend
    st.markdown("#### 📈 Performance Trend (Last 7 Days)")
    
    dates = [(datetime.now() - timedelta(days=i)).strftime('%d %b') for i in range(7, 0, -1)]
    success_rates = [random.uniform(94, 98) for _ in range(7)]
    avg_times = [random.uniform(180, 220) for _ in range(7)]
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=dates,
        y=success_rates,
        mode='lines+markers',
        name='Success Rate (%)',
        yaxis='y'
    ))
    
    fig.add_trace(go. Scatter(
        x=dates,
        y=avg_times,
        mode='lines+markers',
        name='Avg Time (s)',
        yaxis='y2'
    ))
    
    fig.update_layout(
        title='Performance Metrics Trend',
        yaxis=dict(title='Success Rate (%)'),
        yaxis2=dict(title='Avg Time (s)', overlaying='y', side='right'),
        height=400
    )
    
    st.plotly_chart(fig, use_container_width=True)

def show_device_report():
    """Show device status report"""
    
    st.markdown("### 🔧 Device Status Report")
    
    device_data = {
        'Device': ['CCTV', 'Printer', 'Barcode Scanner', 'Gate Barrier', 'Sirine', 'Touch Screen'],
        'Total Units': [12, 6, 6, 6, 6, 6],
        'Online': [11, 6, 5, 6, 6, 6],
        'Offline': [1, 0, 1, 0, 0, 0],
        'Uptime %': [91.7, 100.0, 83.3, 100.0, 100.0, 100.0]
    }
    
    df_devices = pd.DataFrame(device_data)
    
    st.dataframe(df_devices, use_container_width=True)
    
    # Device uptime chart
    fig = px.bar(
        df_devices,
        x='Device',
        y='Uptime %',
        title='Device Uptime Percentage',
        text='Uptime %',
        color='Uptime %',
        color_continuous_scale='RdYlGn'
    )
    
    fig.update_traces(texttemplate='%{text:.1f}%', textposition='outside')
    fig.update_layout(height=400)
    
    st.plotly_chart(fig, use_container_width=True)

def tutup_dinas_page():
    """Tutup Dinas - Shift Closing Report Page"""
    
    st.markdown("# 📊 Tutup Dinas - Penutupan Shift")
    st.markdown("---")
    
    # Header with time and shift info
    col1, col2 = st.columns([2, 1])
    with col1:
        st.markdown(f"### Ferry Self Service")
        st.markdown(f"**Tanggal:** {datetime.now().strftime('%d %B %Y')}")
        st.markdown(f"**Waktu:** {datetime.now().strftime('%H:%M:%S')}")
    with col2:
        st.markdown(f"### Petugas {st.session_state.operator_name.split('_')[-1] if '_' in st.session_state.operator_name else '1'}")
        st.markdown(f"**Operator:** {st.session_state.operator_name}")
    
    st.markdown("---")
    
    # Section 1: Rekap Kendaraan Check-In
    st.markdown("## 📋 Rekap Kendaraan Check-In")
    
    checkin_data = {
        'Golongan': [],
        'Produksi': []
    }
    
    # Generate sample data for check-in
    vehicle_classes = [
        ('I', ['Sepeda', 'Becak']),
        ('II', ['Sepeda Motor', 'Motor Roda 3']),
        ('III', ['Mobil Penumpang', 'Jeep', 'Pick Up']),
        ('IV A', ['Minibus (< 5m)', 'Truck Kecil']),
        ('IV B', ['Bus Sedang', 'Truck Sedang (5-7m)']),
        ('V', ['Bus Besar', 'Truck Besar (> 7m)']),
        ('VI', ['Truck Gandeng', 'Trailer']),
        ('VII', ['Alat Berat', 'Kendaraan Khusus'])
    ]
    
    for vehicle_class, products in vehicle_classes:
        count = random.randint(10, 150) if vehicle_class in ['II', 'III', 'IV A'] else random.randint(0, 50)
        if count > 0:
            checkin_data['Golongan'].append(vehicle_class)
            # Randomly pick 1-2 products from the list
            selected_products = random.sample(products, min(random.randint(1, 2), len(products)))
            checkin_data['Produksi'].append(', '.join(selected_products))
    
    df_checkin = pd.DataFrame(checkin_data)
    
    # Display check-in table
    if not df_checkin.empty:
        st.dataframe(df_checkin, use_container_width=True, hide_index=True)
        total_checkin = len(df_checkin)
        st.markdown(f"**Total:** {total_checkin} golongan kendaraan | **Estimasi:** 1000 kendaraan")
    else:
        st.info("Tidak ada data check-in")
    
    st.markdown("---")
    
    # Section 2: Rekap Kendaraan Naik Golongan
    st.markdown("## 📈 Rekap Kendaraan Naik Golongan")
    
    upgrade_data = {
        'Golongan': [],
        'Produksi': [],
        'Nominal': []
    }
    
    # Generate sample upgrade data
    upgrade_cases = [
        ('II → III', ['Sepeda Motor → Mobil'], 25000),
        ('III → IV A', ['Mobil → Minibus'], 50000),
        ('IV A → IV B', ['Minibus → Bus Sedang'], 75000),
        ('IV B → V', ['Bus Sedang → Bus Besar'], 100000),
        ('V → VI', ['Truck Besar → Gandeng'], 150000)
    ]
    
    for upgrade_class, products, nominal in upgrade_cases:
        if random.random() > 0.3:  # 70% chance to have this upgrade
            count = random.randint(1, 30)
            upgrade_data['Golongan'].append(upgrade_class)
            upgrade_data['Produksi'].append(products[0])
            upgrade_data['Nominal'].append(f"Rp. {nominal:,}")
    
    df_upgrade = pd.DataFrame(upgrade_data)
    
    # Display upgrade table
    if not df_upgrade.empty:
        st.dataframe(df_upgrade, use_container_width=True, hide_index=True)
        total_upgrade = len(df_upgrade)
        total_revenue = sum([int(x.replace('Rp. ', '').replace(',', '')) for x in upgrade_data['Nominal']])
        st.markdown(f"**Total:** {total_upgrade} golongan | **Total Nominal:** Rp. {total_revenue:,}")
    else:
        st.info("Tidak ada kendaraan naik golongan")
    
    st.markdown("---")
    
    # Section 3: Rekap Kendaraan Turun Golongan
    st.markdown("## 📉 Rekap Kendaraan Turun Golongan")
    
    downgrade_data = {
        'Golongan': [],
        'Produksi': [],
        'Nominal': []
    }
    
    # Generate sample downgrade data
    downgrade_cases = [
        ('VI → V', ['Gandeng → Truck Besar'], 150000),
        ('V → IV B', ['Bus Besar → Bus Sedang'], 100000),
        ('IV B → IV A', ['Bus Sedang → Minibus'], 75000),
        ('IV A → III', ['Minibus → Mobil'], 50000),
        ('III → II', ['Mobil → Sepeda Motor'], 25000)
    ]
    
    for downgrade_class, products, nominal in downgrade_cases:
        if random.random() > 0.6:  # 40% chance to have this downgrade
            count = random.randint(1, 15)
            downgrade_data['Golongan'].append(downgrade_class)
            downgrade_data['Produksi'].append(products[0])
            downgrade_data['Nominal'].append(f"Rp. {nominal:,}")
    
    df_downgrade = pd.DataFrame(downgrade_data)
    
    # Display downgrade table
    if not df_downgrade.empty:
        st.dataframe(df_downgrade, use_container_width=True, hide_index=True)
        total_downgrade = len(df_downgrade)
        total_refund = sum([int(x.replace('Rp. ', '').replace(',', '')) for x in downgrade_data['Nominal']])
        st.markdown(f"**Total:** {total_downgrade} golongan | **Total Refund:** Rp. {total_refund:,}")
    else:
        st.info("Tidak ada kendaraan turun golongan")
    
    st.markdown("---")
    
    # Action buttons
    col1, col2, col3 = st.columns([1, 1, 1])
    
    with col1:
        if st.button("🖨️ Print", use_container_width=True, type="primary"):
            st.success("✅ Laporan telah dicetak!")
            st.balloons()
    
    with col2:
        if st.button("📥 Download PDF", use_container_width=True):
            st.success("✅ Laporan telah diunduh sebagai PDF!")
    
    with col3:
        if st.button("🔙 Kembali ke Dashboard", use_container_width=True):
            st.session_state.show_tutup_dinas = False
            st.rerun()
    
    st.markdown("---")
    
    # Final confirmation
    st.markdown("## ✅ Konfirmasi Penutupan Shift")
    
    col_confirm1, col_confirm2 = st.columns(2)
    
    with col_confirm1:
        confirm_notes = st.text_area(
            "Catatan Petugas (Opsional)",
            placeholder="Masukkan catatan atau hal penting yang perlu disampaikan...",
            height=100
        )
    
    with col_confirm2:
        st.markdown("### Ringkasan Shift")
        total_transactions = len(df_checkin) if not df_checkin.empty else 0
        total_upgrades = len(df_upgrade) if not df_upgrade.empty else 0
        total_downgrades = len(df_downgrade) if not df_downgrade.empty else 0
        
        st.markdown(f"""
        - **Total Golongan Check-in:** {total_transactions}
        - **Naik Golongan:** {total_upgrades}
        - **Turun Golongan:** {total_downgrades}
        - **Waktu Shift:** {datetime.now().strftime('%H:%M:%S')}
        """)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    col_final1, col_final2, col_final3 = st.columns([1, 1, 1])
    
    with col_final2:
        if st.button("✅ TUTUP DINAS & LOGOUT", use_container_width=True, type="primary"):
            st.session_state.shift_closed = True
            st.success("✅ Shift telah ditutup. Terima kasih atas pelayanan Anda!")
            time.sleep(2)
            st.session_state.logged_in = False
            st.session_state.show_tutup_dinas = False
            st.rerun()

# Main app
def main():
    """Main application"""
    
    if not st.session_state.logged_in:
        login_page()
    elif st.session_state.show_tutup_dinas:
        tutup_dinas_page()
    else:
        main_dashboard()

if __name__ == "__main__":
    main()