import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import networkx as nx
from datetime import datetime
import copy

# --- إعداد الصفحة ---
st.set_page_config(
    page_title="Horus University | OS Deadlock Detection Studio",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- بيانات الفريق ---
TEAM_MEMBERS = [
    {"name": "Kareem Waleed", "id": "8251536", "is_leader": True},
    {"name": "Abdulrahman Mohamed", "id": "8251537", "is_leader": False},
    {"name": "Saad Elsaeed", "id": "8241272", "is_leader": False},
    {"name": "Zyad Abdelrazik", "id": "8251314", "is_leader": False},
    {"name": "Omar Hassan", "id": "8241388", "is_leader": False},
]

# --- قاموس الترجمة (English / العربية) ---
TEXTS = {
    "English": {
        "dir": "ltr",
        "align": "left",
        "uni_badge": "🎓 HORUS UNIVERSITY — FACULTY OF ARTIFICIAL INTELLIGENCE",
        "title": "🛡️ Operating Systems — Deadlock Detection & Recovery Studio",
        "subtitle": "Interactive Multi-Instance Deadlock Detection Algorithm, RAG & Wait-For Graph, Step Player, and Recovery Engine",
        "sidebar_header": "🎛️ Simulation Control Panel",
        "team_header": "👥 Project Team",
        "leader_tag": "Leader",
        "input_mode": "Input Mode",
        "mode_preset": "Preset Scenarios",
        "mode_custom": "Custom Matrix Builder",
        "select_scenario": "Select Test Scenario",
        "reset_btn": "🔄 Reset Scenario",
        "undo_btn": "↩️ Undo Last Action",
        "custom_dims": "🛠️ Custom System Dimensions",
        "num_p": "Number of Processes",
        "num_r": "Number of Resources",
        "gen_btn": "✨ Generate Blank Custom System",
        "kpi_status": "SYSTEM STATUS",
        "status_dl": "🚨 DEADLOCK",
        "status_safe": "✅ SAFE STATE",
        "kpi_dl_procs": "DEADLOCKED PROCESSES",
        "none_stuck": "None (0 Stuck)",
        "kpi_order": "EXECUTION ORDER",
        "blocked": "Blocked",
        "kpi_work": "FINAL WORK VECTOR",
        "rec_expander": "🚑 Deadlock Recovery & Preemption Engine",
        "rec_warn": "Deadlock Detected! Processes **{procs}** are waiting indefinitely for resources held by each other.",
        "rec_safe_note": "System is currently in a **SAFE STATE** (no deadlock). You can still test process termination or resource preemption, or click **Reset Scenario**.",
        "select_victim": "Select Process",
        "select_res": "Select Resource to Preempt (1 Unit)",
        "kill_btn": "💀 Terminate Process",
        "preempt_btn": "🧲 Preempt 1 Resource Unit",
        "auto_btn": "⚡ Auto-Resolve (Min-Cost)",
        "matrices_title": "📊 Interactive System Matrices",
        "matrices_cap": "Edit any cell below to test custom scenarios live:",
        "alloc_lbl": "Allocation Matrix",
        "req_lbl": "Request Matrix",
        "avail_lbl": "Available Resources Vector",
        "rag_title": "🕸️ Graph Visualizer",
        "graph_mode": "Graph View Mode",
        "mode_rag": "Resource Allocation Graph (RAG)",
        "mode_wfg": "Wait-For Graph (WFG: P → P)",
        "step_player_title": "⏯️ Step-by-Step Algorithm Playback",
        "step_slider": "Algorithm Step",
        "tab_trace": "🔍 Algorithm Execution Trace",
        "tab_coffman": "📚 Coffman Conditions Analysis",
        "tab_report": "📄 Export Report",
        "trace_header": "Step-by-Step Detection Algorithm Log",
        "trace_halted": "🚨 Algorithm Halted: Remaining processes **{procs}** cannot satisfy their Request vector with current Work = {work}. Deadlock Confirmed!",
        "no_req": "No active requests found.",
        "coffman_header": "4 Necessary Conditions for Deadlock (Coffman Conditions)",
        "c1": "1. Mutual Exclusion: ✔️ Active — Resources are assigned in discrete non-shareable units.",
        "c2_yes": "2. Hold and Wait: ✔️ Detected — Processes hold resources while requesting additional ones.",
        "c2_no": "2. Hold and Wait: ❌ Not Present — No process is simultaneously holding and requesting resources.",
        "c3": "3. No Preemption: ✔️ Active — Resources are only released voluntarily unless Recovery/Preemption is triggered.",
        "c4_yes": "4. Circular Wait: ✔️ Confirmed Cycle / Resource Starvation preventing completion.",
        "c4_no": "4. Circular Wait: ❌ No Unresolvable Wait Cycle detected.",
        "dl_btn": "⬇️ Download Full Simulation Report (.txt)",
        "leg_safe": "Safe Process",
        "leg_dl": "Deadlocked Process",
        "leg_res": "Resource (Avail/Total)",
        "leg_alloc": "Allocation (R → P)",
        "leg_req": "Blocked Request (P → R)",
        "leg_wait": "Waits For (P → P)",
    },
    "العربية": {
        "dir": "rtl",
        "align": "right",
        "uni_badge": "🎓 جامعة حورس (Horus University) — كلية الذكاء الاصطناعي",
        "title": "🛡️ محاكي اكتشاف وحل الاختناق في أنظمة التشغيل (Deadlock Studio)",
        "subtitle": "محاكاة تفاعلية لخوارزمية اكتشاف الـ Deadlock، ومخطط RAG وWait-For Graph، ومشغل الخطوات، ومحرك فك الاختناق",
        "sidebar_header": "🎛️ لوحة التحكم في المحاكاة",
        "team_header": "👥 فريق المشروع",
        "leader_tag": "الليدر",
        "input_mode": "وضع الإدخال",
        "mode_preset": "سيناريوهات جاهزة",
        "mode_custom": "بناء مصفوفة مخصصة",
        "select_scenario": "اختر سيناريو الاختبار",
        "reset_btn": "🔄 إعادة ضبط السيناريو",
        "undo_btn": "↩️ تراجع عن آخر إجراء",
        "custom_dims": "🛠️ أبعاد النظام المخصص",
        "num_p": "عدد العمليات (Processes)",
        "num_r": "عدد الموارد (Resources)",
        "gen_btn": "✨ إنشاء نظام فارغ جديد",
        "kpi_status": "حالة النظام",
        "status_dl": "🚨 يوجد اختناق (DEADLOCK)",
        "status_safe": "✅ حالة آمنة (SAFE)",
        "kpi_dl_procs": "العمليات العالقة",
        "none_stuck": "لا يوجد (0 عالقة)",
        "kpi_order": "ترتيب التنفيذ الآمن",
        "blocked": "متوقف",
        "kpi_work": "متجه الموارد المتاحة النهائي (Work)",
        "rec_expander": "🚑 محرك حل الاختناق وسحب الموارد (Recovery & Preemption)",
        "rec_warn": "تم اكتشاف اختناق! العمليات **{procs}** تنتظر إلى ما لا نهاية موارد محجوزة لدى بعضها البعض.",
        "rec_safe_note": "النظام حالياً في **حالة آمنة (SAFE)** ولا يوجد Deadlock. يمكنك تجربة إنهاء عملية أو سحب وحدة مورد أو الضغط على **إعادة ضبط السيناريو**.",
        "select_victim": "اختر العملية",
        "select_res": "اختر المورد لسحب وحدة واحدة منه",
        "kill_btn": "💀 إنهاء العملية",
        "preempt_btn": "🧲 سحب وحدة مورد (Preempt)",
        "auto_btn": "⚡ حل تلقائي (أقل تكلفة)",
        "matrices_title": "📊 مصفوفات حالة النظام التفاعلية",
        "matrices_cap": "عدّل أي رقم في الجداول بالأسفل لاختبار أي سيناريو مباشرة:",
        "alloc_lbl": "مصفوفة الموارد المخصصة (Allocation Matrix)",
        "req_lbl": "مصفوفة الطلبات (Request Matrix)",
        "avail_lbl": "متجه الموارد المتاحة (Available Vector)",
        "rag_title": "🕸️ عارض الرسوم البيانية للنظام",
        "graph_mode": "نوع الرسم البياني",
        "mode_rag": "مخطط تخصيص الموارد (RAG)",
        "mode_wfg": "مخطط الانتظار بين العمليات (Wait-For Graph)",
        "step_player_title": "⏯️ تتبع الخوارزمية خطوة بخطوة",
        "step_slider": "رقم الخطوة",
        "tab_trace": "🔍 تتبع خطوات الخوارزمية",
        "tab_coffman": "📚 تحليل شروط كوفمان الأربعة",
        "tab_report": "📄 تصدير التقرير",
        "trace_header": "سجل تنفيذ خوارزمية الاكتشاف خطوة بخطوة",
        "trace_halted": "🚨 توقفت الخوارزمية: العمليات المتبقية **{procs}** لا يمكنها تلبية طلباتها بالموارد المتاحة حالياً Work = {work}. تم تأكيد الـ Deadlock!",
        "no_req": "لا توجد طلبات نشطة حالياً.",
        "coffman_header": "الشروط الأربعة الضرورية لحدوث الاختناق (Coffman Conditions)",
        "c1": "1. الاستبعاد المتبادل (Mutual Exclusion): ✔️ متحقق — الموارد تُخصَّص كوحدات غير قابلة للمشاركة في نفس اللحظة.",
        "c2_yes": "2. الاحتجاز والانتظار (Hold and Wait): ✔️ متحقق — توجد عمليات تحتجز موارد وتطلب موارد إضافية في نفس الوقت.",
        "c2_no": "2. الاحتجاز والانتظار (Hold and Wait): ❌ غير متحقق — لا توجد عملية تحتجز مورداً وتطلب آخر في آنٍ واحد.",
        "c3": "3. عدم الانتزاع (No Preemption): ✔️ متحقق — لا تُسحب الموارد قسراً إلا عند تفعيل الإنهاء أو السحب (Preemption).",
        "c4_yes": "4. الانتظار الدائري (Circular Wait): ✔️ متحقق — توجد حلقة انتظار مغلقة تمنع استكمال العمليات.",
        "c4_no": "4. الانتظار الدائري (Circular Wait): ❌ غير متحقق — لا توجد حلقة انتظار تمنع التنفيذ.",
        "dl_btn": "⬇️ تحميل تقرير المحاكاة الكامل (.txt)",
        "leg_safe": "عملية آمنة",
        "leg_dl": "عملية في Deadlock",
        "leg_res": "مورد (متاح/إجمالي)",
        "leg_alloc": "تخصيص (R → P)",
        "leg_req": "طلب معلق (P → R)",
        "leg_wait": "تنتظر مورداً لدى (P → P)",
    },
}

lang = st.sidebar.radio("🌐 Language / اللغة", ["English", "العربية"], horizontal=True)
T = TEXTS[lang]

# --- تنسيق CSS احترافي ---
st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800&family=JetBrains+Mono:wght@400;600&display=swap');

    html, body, [class*="css"] {{
        font-family: 'Cairo', sans-serif;
    }}

    .stApp {{
        background: radial-gradient(circle at top right, #1e293b 0%, #0f172a 55%, #090d16 100%);
        color: #f8fafc;
    }}

    section[data-testid="stSidebar"] {{
        background-color: #0b1120;
        border-right: 1px solid #1e293b;
    }}

    .team-card {{
        direction: {T["dir"]};
        text-align: {T["align"]};
        background: rgba(30, 41, 59, 0.55);
        border: 1px solid rgba(56, 189, 248, 0.22);
        border-radius: 12px;
        padding: 12px 14px;
        margin-top: 8px;
    }}

    .team-row {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 6px 0;
        border-bottom: 1px solid rgba(148, 163, 184, 0.12);
        font-size: 0.86rem;
    }}

    .team-row:last-child {{
        border-bottom: none;
    }}

    .team-name {{
        color: #f1f5f9;
        font-weight: 600;
    }}

    .team-id {{
        font-family: 'JetBrains Mono', monospace;
        color: #7dd3fc;
        font-size: 0.8rem;
        background: rgba(56, 189, 248, 0.12);
        padding: 2px 7px;
        border-radius: 6px;
    }}

    .leader-pill {{
        background: rgba(52, 211, 153, 0.18);
        color: #6ee7b7;
        border: 1px solid rgba(52, 211, 153, 0.35);
        font-size: 0.7rem;
        font-weight: 700;
        padding: 1px 6px;
        border-radius: 999px;
        margin-inline-start: 5px;
    }}

    .hero-banner {{
        direction: {T["dir"]};
        text-align: {T["align"]};
        background: linear-gradient(135deg, rgba(30, 41, 59, 0.9), rgba(15, 23, 42, 0.96));
        border: 1px solid rgba(56, 189, 248, 0.3);
        border-radius: 16px;
        padding: 20px 28px;
        margin-bottom: 20px;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.4);
    }}

    .uni-badge {{
        display: inline-block;
        background: linear-gradient(90deg, rgba(56, 189, 248, 0.18), rgba(129, 140, 248, 0.18));
        border: 1px solid rgba(56, 189, 248, 0.45);
        color: #7dd3fc;
        font-weight: 800;
        font-size: 0.95rem;
        letter-spacing: 0.6px;
        padding: 6px 16px;
        border-radius: 999px;
        margin-bottom: 12px;
    }}

    .hero-title {{
        font-size: 1.85rem;
        font-weight: 700;
        background: linear-gradient(90deg, #38bdf8, #818cf8, #f472b6);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0;
    }}

    .hero-sub {{
        color: #94a3b8;
        font-size: 0.98rem;
        margin-top: 6px;
    }}

    .kpi-card {{
        background: rgba(30, 41, 59, 0.65);
        border: 1px solid rgba(148, 163, 184, 0.18);
        border-radius: 14px;
        padding: 16px 20px;
        text-align: center;
        backdrop-filter: blur(8px);
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.25);
    }}

    .kpi-label {{
        color: #94a3b8;
        font-size: 0.85rem;
        margin-bottom: 6px;
    }}

    .kpi-value-danger {{
        color: #f87171;
        font-size: 1.35rem;
        font-weight: 700;
    }}

    .kpi-value-safe {{
        color: #34d399;
        font-size: 1.35rem;
        font-weight: 700;
    }}

    .kpi-value-info {{
        color: #38bdf8;
        font-size: 1.35rem;
        font-weight: 700;
        font-family: 'JetBrains Mono', monospace;
    }}

    .trace-step {{
        direction: {T["dir"]};
        text-align: {T["align"]};
        background: rgba(15, 23, 42, 0.85);
        border-left: 4px solid #38bdf8;
        padding: 10px 14px;
        border-radius: 8px;
        margin-bottom: 8px;
        font-size: 0.9rem;
        color: #e2e8f0;
    }}

    .trace-deadlock {{
        direction: {T["dir"]};
        text-align: {T["align"]};
        background: rgba(127, 29, 29, 0.35);
        border-left: 4px solid #ef4444;
        padding: 12px 14px;
        border-radius: 8px;
        margin-bottom: 8px;
        font-size: 0.92rem;
        color: #fecaca;
    }}

    .coffman-box {{
        direction: {T["dir"]};
        text-align: {T["align"]};
        background: rgba(30, 41, 59, 0.55);
        border: 1px solid rgba(148, 163, 184, 0.15);
        border-radius: 12px;
        padding: 12px 15px;
        margin-bottom: 8px;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

# --- السيناريوهات الجاهزة ---
SCENARIOS = {
    "1. Classic Circular Deadlock (3 Processes, 2 Resources)": {
        "processes": ["P0", "P1", "P2"],
        "resources": ["R0", "R1"],
        "available": [0, 0],
        "allocation": [
            [1, 0],
            [0, 1],
            [0, 0],
        ],
        "request": [
            [0, 1],
            [1, 0],
            [1, 0],
        ],
    },
    "2. Multi-Instance Resource Deadlock (4 Processes, 3 Resources)": {
        "processes": ["P0", "P1", "P2", "P3"],
        "resources": ["R0", "R1", "R2"],
        "available": [0, 0, 0],
        "allocation": [
            [0, 1, 0],
            [2, 0, 0],
            [3, 0, 3],
            [2, 1, 1],
        ],
        "request": [
            [0, 0, 0],
            [2, 0, 2],
            [0, 0, 1],
            [1, 0, 0],
        ],
    },
    "3. Safe Execution State (No Deadlock)": {
        "processes": ["P0", "P1", "P2", "P3"],
        "resources": ["R0", "R1", "R2"],
        "available": [1, 1, 1],
        "allocation": [
            [1, 0, 0],
            [0, 1, 0],
            [0, 0, 1],
            [1, 1, 0],
        ],
        "request": [
            [0, 1, 0],
            [0, 0, 1],
            [1, 0, 0],
            [0, 0, 1],
        ],
    },
    "4. Partial Deadlock (Some Processes Finish, Others Stuck)": {
        "processes": ["P0", "P1", "P2", "P3"],
        "resources": ["R0", "R1"],
        "available": [1, 0],
        "allocation": [
            [0, 0],
            [1, 0],
            [0, 1],
            [0, 0],
        ],
        "request": [
            [1, 0],
            [0, 1],
            [1, 0],
            [0, 1],
        ],
    },
}


def clone_scenario(sc_dict):
    return copy.deepcopy(sc_dict)


def detect_deadlock(processes, available, allocation, request, current_lang):
    n_p = len(processes)
    n_r = len(available)
    work = available[:]
    finish = [False] * n_p
    steps = []
    snapshots = [{"work": work[:], "finish": finish[:], "completed": None, "desc": "Initial State"}]
    safe_sequence = []

    for i in range(n_p):
        if sum(allocation[i]) == 0 and sum(request[i]) == 0:
            finish[i] = True
            safe_sequence.append(processes[i])
            msg = (
                f"خطوة {len(steps)+1}: العملية {processes[i]} لا تحتجز ولا تطلب موارد -> اكتملت. Work = {work}"
                if current_lang == "العربية"
                else f"Step {len(steps)+1}: {processes[i]} holds & requests 0 resources -> Marked Finished. Work = {work}"
            )
            steps.append(msg)
            snapshots.append({"work": work[:], "finish": finish[:], "completed": processes[i], "desc": msg})

    changed = True
    while changed:
        changed = False
        for i in range(n_p):
            if not finish[i]:
                if all(request[i][j] <= work[j] for j in range(n_r)):
                    for j in range(n_r):
                        work[j] += allocation[i][j]
                    finish[i] = True
                    changed = True
                    safe_sequence.append(processes[i])
                    msg = (
                        f"خطوة {len(steps)+1}: طلب {processes[i]} هو {request[i]} <= المتاح -> اكتملت وحررت {allocation[i]}. المتاح الجديد Work = {work}"
                        if current_lang == "العربية"
                        else f"Step {len(steps)+1}: {processes[i]} Request {request[i]} <= Work -> Completed & released {allocation[i]}. New Work = {work}"
                    )
                    steps.append(msg)
                    snapshots.append({"work": work[:], "finish": finish[:], "completed": processes[i], "desc": msg})

    deadlocked = [processes[i] for i in range(n_p) if not finish[i]]
    return len(deadlocked) > 0, deadlocked, safe_sequence, steps, work, snapshots


# --- تهيئة آمنة لـ Session State ---
st.session_state.setdefault("current_scenario", list(SCENARIOS.keys())[0])
st.session_state.setdefault("sim_data", clone_scenario(SCENARIOS[st.session_state.current_scenario]))
st.session_state.setdefault("history_stack", [])
st.session_state.setdefault("recovery_log", [])
st.session_state.setdefault("editor_version", 0)


def terminate_process_action(proc_name, mode_label):
    st.session_state.history_stack.append(clone_scenario(st.session_state.sim_data))
    p_idx = st.session_state.sim_data["processes"].index(proc_name)
    released = st.session_state.sim_data["allocation"][p_idx][:]
    for j in range(len(st.session_state.sim_data["resources"])):
        st.session_state.sim_data["available"][j] += st.session_state.sim_data["allocation"][p_idx][j]
        st.session_state.sim_data["allocation"][p_idx][j] = 0
        st.session_state.sim_data["request"][p_idx][j] = 0
    msg = (
        f"{mode_label} {proc_name}: تحرير الموارد {released} -> المتاح = {st.session_state.sim_data['available']}"
        if lang == "العربية"
        else f"{mode_label} {proc_name}: Released {released} -> Available = {st.session_state.sim_data['available']}"
    )
    st.session_state.recovery_log.append(msg)
    st.session_state.editor_version += 1


def preempt_resource_action(proc_name, res_name):
    p_idx = st.session_state.sim_data["processes"].index(proc_name)
    r_idx = st.session_state.sim_data["resources"].index(res_name)
    if st.session_state.sim_data["allocation"][p_idx][r_idx] > 0:
        st.session_state.history_stack.append(clone_scenario(st.session_state.sim_data))
        st.session_state.sim_data["allocation"][p_idx][r_idx] -= 1
        st.session_state.sim_data["available"][r_idx] += 1
        msg = (
            f"سحب وحدة من {res_name} من العملية {proc_name} -> المتاح = {st.session_state.sim_data['available']}"
            if lang == "العربية"
            else f"Preempted 1 unit of {res_name} from {proc_name} -> Available = {st.session_state.sim_data['available']}"
        )
        st.session_state.recovery_log.append(msg)
        st.session_state.editor_version += 1
        return True
    return False


# --- Header Banner ---
st.markdown(
    f"""
    <div class="hero-banner">
        <div class="uni-badge">{T["uni_badge"]}</div>
        <div class="hero-title">{T["title"]}</div>
        <div class="hero-sub">{T["subtitle"]}</div>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- الشريط الجانبي ---
st.sidebar.header(T["sidebar_header"])
mode = st.sidebar.radio(T["input_mode"], [T["mode_preset"], T["mode_custom"]], index=0)

if mode == T["mode_preset"]:
    chosen = st.sidebar.selectbox(T["select_scenario"], list(SCENARIOS.keys()))
    if chosen != st.session_state.current_scenario:
        st.session_state.current_scenario = chosen
        st.session_state.sim_data = clone_scenario(SCENARIOS[chosen])
        st.session_state.history_stack = []
        st.session_state.recovery_log = []
        st.session_state.editor_version += 1
        st.rerun()

    b_col1, b_col2 = st.sidebar.columns(2)
    if b_col1.button(T["reset_btn"], use_container_width=True):
        st.session_state.sim_data = clone_scenario(SCENARIOS[st.session_state.current_scenario])
        st.session_state.history_stack = []
        st.session_state.recovery_log = []
        st.session_state.editor_version += 1
        st.rerun()

    if b_col2.button(T["undo_btn"], disabled=(len(st.session_state.history_stack) == 0), use_container_width=True):
        st.session_state.sim_data = st.session_state.history_stack.pop()
        if st.session_state.recovery_log:
            st.session_state.recovery_log.pop()
        st.session_state.editor_version += 1
        st.rerun()
else:
    st.sidebar.subheader(T["custom_dims"])
    num_p = st.sidebar.slider(T["num_p"], 2, 6, 3)
    num_r = st.sidebar.slider(T["num_r"], 2, 5, 2)
    if st.sidebar.button(T["gen_btn"], use_container_width=True):
        st.session_state.current_scenario = "Custom System"
        st.session_state.sim_data = {
            "processes": [f"P{i}" for i in range(num_p)],
            "resources": [f"R{j}" for j in range(num_r)],
            "available": [0] * num_r,
            "allocation": [[0] * num_r for _ in range(num_p)],
            "request": [[0] * num_r for _ in range(num_p)],
        }
        st.session_state.history_stack = []
        st.session_state.recovery_log = []
        st.session_state.editor_version += 1
        st.rerun()

# --- بطاقة أعضاء الفريق في الشريط الجانبي ---
st.sidebar.markdown("---")
st.sidebar.markdown(f"**{T['team_header']}**")
team_rows_html = ""
for member in TEAM_MEMBERS:
    badge_html = f'<span class="leader-pill">{T["leader_tag"]}</span>' if member["is_leader"] else ""
    team_rows_html += (
        f'<div class="team-row">'
        f'<div><span class="team-name">{member["name"]}</span>{badge_html}</div>'
        f'<span class="team-id">{member["id"]}</span>'
        f'</div>'
    )
st.sidebar.markdown(f'<div class="team-card">{team_rows_html}</div>', unsafe_allow_html=True)

data = st.session_state.sim_data
processes = data["processes"]
resources = data["resources"]
available = data["available"]
allocation = data["allocation"]
request = data["request"]

has_deadlock, deadlocked_procs, safe_seq, steps, final_work, snapshots = detect_deadlock(
    processes, available, allocation, request, lang
)

# --- بطاقات المؤشرات ---
k1, k2, k3, k4 = st.columns(4)
with k1:
    status_html = (
        f'<div class="kpi-value-danger">{T["status_dl"]}</div>'
        if has_deadlock
        else f'<div class="kpi-value-safe">{T["status_safe"]}</div>'
    )
    st.markdown(f'<div class="kpi-card"><div class="kpi-label">{T["kpi_status"]}</div>{status_html}</div>', unsafe_allow_html=True)

with k2:
    dl_text = ", ".join(deadlocked_procs) if deadlocked_procs else T["none_stuck"]
    dl_class = "kpi-value-danger" if deadlocked_procs else "kpi-value-safe"
    st.markdown(f'<div class="kpi-card"><div class="kpi-label">{T["kpi_dl_procs"]}</div><div class="{dl_class}">{dl_text}</div></div>', unsafe_allow_html=True)

with k3:
    seq_text = " → ".join(safe_seq) if safe_seq else T["blocked"]
    st.markdown(f'<div class="kpi-card"><div class="kpi-label">{T["kpi_order"]}</div><div class="kpi-value-info">{seq_text}</div></div>', unsafe_allow_html=True)

with k4:
    st.markdown(f'<div class="kpi-card"><div class="kpi-label">{T["kpi_work"]}</div><div class="kpi-value-info">{final_work}</div></div>', unsafe_allow_html=True)

st.write("")

# --- محرك Recovery و Preemption ظاهر ومفتوح دائماً ---
with st.expander(T["rec_expander"], expanded=True):
    if has_deadlock:
        st.warning(T["rec_warn"].format(procs=", ".join(deadlocked_procs)))
        candidate_procs = deadlocked_procs
    else:
        st.info(T["rec_safe_note"])
        candidate_procs = processes

    rc1, rc2, rc3, rc4 = st.columns([1.1, 1.1, 1.2, 1.2])
    victim = rc1.selectbox(T["select_victim"], candidate_procs, key=f"victim_sel_{st.session_state.editor_version}")
    res_choice = rc2.selectbox(T["select_res"], resources, key=f"res_sel_{st.session_state.editor_version}")

    if rc3.button(T["kill_btn"], use_container_width=True):
        label = "إنهاء العملية" if lang == "العربية" else "Terminated"
        terminate_process_action(victim, label)
        st.rerun()

    if rc4.button(T["preempt_btn"], use_container_width=True):
        if not preempt_resource_action(victim, res_choice):
            warn_msg = (
                f"العملية {victim} لا تحتجز أي وحدات من المورد {res_choice}"
                if lang == "العربية"
                else f"Process {victim} holds 0 units of {res_choice}"
            )
            st.toast(warn_msg, icon="⚠️")
        else:
            st.rerun()

    ac1, ac2 = st.columns([1.4, 1.0])
    if ac1.button(T["auto_btn"], disabled=(not has_deadlock), use_container_width=True):
        best_v = min(deadlocked_procs, key=lambda p: sum(allocation[processes.index(p)]) or 999)
        label = "الحل التلقائي أنهى" if lang == "العربية" else "Auto-Recovery killed"
        terminate_process_action(best_v, label)
        st.rerun()

    if ac2.button(T["reset_btn"], use_container_width=True):
        if st.session_state.current_scenario in SCENARIOS:
            st.session_state.sim_data = clone_scenario(SCENARIOS[st.session_state.current_scenario])
            st.session_state.history_stack = []
            st.session_state.recovery_log = []
            st.session_state.editor_version += 1
            st.rerun()

    for msg in st.session_state.recovery_log:
        st.success(f"🛠️ {msg}")

# --- الجداول والرسم البياني (RAG / WFG) ---
left_col, right_col = st.columns([1.05, 1.35])
v_key = st.session_state.editor_version

with left_col:
    st.subheader(T["matrices_title"])
    st.caption(T["matrices_cap"])

    st.markdown(f"**{T['alloc_lbl']}**")
    alloc_df = pd.DataFrame(allocation, index=processes, columns=resources)
    edited_alloc = st.data_editor(alloc_df, key=f"alloc_editor_{v_key}", use_container_width=True)

    st.markdown(f"**{T['req_lbl']}**")
    req_df = pd.DataFrame(request, index=processes, columns=resources)
    edited_req = st.data_editor(req_df, key=f"req_editor_{v_key}", use_container_width=True)

    st.markdown(f"**{T['avail_lbl']}**")
    avail_df = pd.DataFrame([available], index=["Available"], columns=resources)
    edited_avail = st.data_editor(avail_df, key=f"avail_editor_{v_key}", use_container_width=True)

    new_alloc = edited_alloc.values.astype(int).tolist()
    new_req = edited_req.values.astype(int).tolist()
    new_avail = edited_avail.values.astype(int).tolist()[0]

    if new_alloc != allocation or new_req != request or new_avail != available:
        st.session_state.sim_data["allocation"] = new_alloc
        st.session_state.sim_data["request"] = new_req
        st.session_state.sim_data["available"] = new_avail
        st.rerun()

with right_col:
    st.subheader(T["rag_title"])
    g_mode = st.radio(T["graph_mode"], [T["mode_rag"], T["mode_wfg"]], horizontal=True)

    G = nx.DiGraph()
    pos = {}
    p_count = len(processes)
    r_count = len(resources)

    fig, ax = plt.subplots(figsize=(8, 5.2))
    fig.patch.set_facecolor("#0f172a")
    ax.set_facecolor("#0f172a")

    if g_mode == T["mode_rag"]:
        for idx, p in enumerate(processes):
            x = (idx - (p_count - 1) / 2) * 2.2
            pos[p] = (x, 1.2)
            G.add_node(p, node_type="process", deadlocked=(p in deadlocked_procs))

        for idx, r in enumerate(resources):
            x = (idx - (r_count - 1) / 2) * 2.5
            pos[r] = (x, -1.2)
            G.add_node(r, node_type="resource")

        alloc_edges = []
        req_edges_dl = []
        req_edges_ok = []
        edge_labels = {}

        for i, p in enumerate(processes):
            for j, r in enumerate(resources):
                if allocation[i][j] > 0:
                    alloc_edges.append((r, p))
                    edge_labels[(r, p)] = f"Alloc: {allocation[i][j]}"
                if request[i][j] > 0:
                    if p in deadlocked_procs:
                        req_edges_dl.append((p, r))
                    else:
                        req_edges_ok.append((p, r))
                    edge_labels[(p, r)] = f"Req: {request[i][j]}"

        p_colors = ["#ef4444" if G.nodes[p]["deadlocked"] else "#3b82f6" for p in processes]
        nx.draw_networkx_nodes(
            G, pos, nodelist=processes, node_shape="o", node_color=p_colors,
            node_size=1850, edgecolors="#f8fafc", linewidths=2, ax=ax
        )
        nx.draw_networkx_nodes(
            G, pos, nodelist=resources, node_shape="s", node_color="#10b981",
            node_size=1650, edgecolors="#f8fafc", linewidths=2, ax=ax
        )

        labels = {p: p for p in processes}
        for j, r in enumerate(resources):
            total_r = available[j] + sum(allocation[i][j] for i in range(p_count))
            labels[r] = f"{r}\n({available[j]}/{total_r})"
        nx.draw_networkx_labels(G, pos, labels=labels, font_color="white", font_weight="bold", font_size=10, ax=ax)

        nx.draw_networkx_edges(
            G, pos, edgelist=alloc_edges, edge_color="#38bdf8",
            arrows=True, arrowsize=20, width=2.3, connectionstyle="arc3,rad=0.14", ax=ax
        )
        nx.draw_networkx_edges(
            G, pos, edgelist=req_edges_ok, edge_color="#fbbf24",
            arrows=True, arrowsize=20, width=2.2, style="dashed", connectionstyle="arc3,rad=0.14", ax=ax
        )
        nx.draw_networkx_edges(
            G, pos, edgelist=req_edges_dl, edge_color="#f87171",
            arrows=True, arrowsize=22, width=2.8, connectionstyle="arc3,rad=0.14", ax=ax
        )
        nx.draw_networkx_edge_labels(
            G, pos, edge_labels=edge_labels, font_size=8.5, font_color="#e2e8f0",
            bbox=dict(boxstyle="round,pad=0.2", fc="#1e293b", ec="none", alpha=0.85),
            label_pos=0.35, ax=ax
        )
        legend_handles = [
            mpatches.Patch(color="#3b82f6", label=T["leg_safe"]),
            mpatches.Patch(color="#ef4444", label=T["leg_dl"]),
            mpatches.Patch(color="#10b981", label=T["leg_res"]),
            mpatches.Patch(color="#38bdf8", label=T["leg_alloc"]),
            mpatches.Patch(color="#f87171", label=T["leg_req"]),
        ]
        ax.set_xlim(-max(p_count, r_count) * 1.35, max(p_count, r_count) * 1.35)
        ax.set_ylim(-1.85, 1.85)
    else:
        pos = nx.circular_layout(processes) if p_count > 2 else {processes[0]: (-1.2, 0), processes[1]: (1.2, 0)}
        for p in processes:
            G.add_node(p, deadlocked=(p in deadlocked_procs))

        wait_edges = []
        edge_labels = {}
        for i, pi in enumerate(processes):
            for j, r in enumerate(resources):
                if request[i][j] > 0:
                    for k, pk in enumerate(processes):
                        if k != i and allocation[k][j] > 0:
                            edge_key = (pi, pk)
                            wait_edges.append(edge_key)
                            edge_labels[edge_key] = f"{r}"

        p_colors = ["#ef4444" if G.nodes[p]["deadlocked"] else "#3b82f6" for p in processes]
        nx.draw_networkx_nodes(
            G, pos, nodelist=processes, node_shape="o", node_color=p_colors,
            node_size=2100, edgecolors="#f8fafc", linewidths=2.2, ax=ax
        )
        nx.draw_networkx_labels(G, pos, font_color="white", font_weight="bold", font_size=11, ax=ax)
        nx.draw_networkx_edges(
            G, pos, edgelist=wait_edges, edge_color="#f472b6",
            arrows=True, arrowsize=24, width=2.6, connectionstyle="arc3,rad=0.16", ax=ax
        )
        nx.draw_networkx_edge_labels(
            G, pos, edge_labels=edge_labels, font_size=9, font_color="#fbcfe8",
            bbox=dict(boxstyle="round,pad=0.22", fc="#1e293b", ec="none", alpha=0.9), ax=ax
        )
        legend_handles = [
            mpatches.Patch(color="#3b82f6", label=T["leg_safe"]),
            mpatches.Patch(color="#ef4444", label=T["leg_dl"]),
            mpatches.Patch(color="#f472b6", label=T["leg_wait"]),
        ]
        ax.set_xlim(-1.8, 1.8)
        ax.set_ylim(-1.6, 1.6)

    ax.legend(
        handles=legend_handles, loc="upper center", bbox_to_anchor=(0.5, -0.02),
        ncol=3, frameon=False, labelcolor="#cbd5e1", fontsize=8.5
    )
    ax.axis("off")
    st.pyplot(fig)

st.divider()

# --- التبويبات السفلية ---
tab1, tab2, tab3 = st.tabs([T["tab_trace"], T["tab_coffman"], T["tab_report"]])

with tab1:
    st.subheader(T["step_player_title"])
    max_s = len(snapshots) - 1
    if max_s > 0:
        s_idx = st.slider(T["step_slider"], 0, max_s, max_s)
        snap = snapshots[s_idx]
        st.info(f"**{snap['desc']}**  |  Work = `{snap['work']}`")

    st.subheader(T["trace_header"])
    if steps:
        for s in steps:
            st.markdown(f'<div class="trace-step">✅ {s}</div>', unsafe_allow_html=True)
    if has_deadlock:
        st.markdown(
            f'<div class="trace-deadlock">{T["trace_halted"].format(procs=", ".join(deadlocked_procs), work=final_work)}</div>',
            unsafe_allow_html=True,
        )
    elif not steps:
        st.info(T["no_req"])

with tab2:
    st.subheader(T["coffman_header"])
    c1, c2 = st.columns(2)
    with c1:
        st.markdown(f'<div class="coffman-box"><b>{T["c1"]}</b></div>', unsafe_allow_html=True)
        hold_wait = any(sum(allocation[i]) > 0 and sum(request[i]) > 0 for i in range(len(processes)))
        hw_text = T["c2_yes"] if hold_wait else T["c2_no"]
        st.markdown(f'<div class="coffman-box"><b>{hw_text}</b></div>', unsafe_allow_html=True)
    with c2:
        st.markdown(f'<div class="coffman-box"><b>{T["c3"]}</b></div>', unsafe_allow_html=True)
        cw_text = T["c4_yes"] if has_deadlock else T["c4_no"]
        st.markdown(f'<div class="coffman-box"><b>{cw_text}</b></div>', unsafe_allow_html=True)

with tab3:
    report_lines = [
        "=== HORUS UNIVERSITY | OPERATING SYSTEMS DEADLOCK DETECTION REPORT ===",
        f"Generated At: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"Scenario: {st.session_state.current_scenario}",
        f"Status: {'DEADLOCK DETECTED' if has_deadlock else 'SAFE STATE'}",
        f"Deadlocked Processes: {', '.join(deadlocked_procs) if deadlocked_procs else 'None'}",
        f"Safe Execution Sequence: {' -> '.join(safe_seq) if safe_seq else 'None'}",
        f"Initial Available: {available}",
        f"Final Work Vector: {final_work}",
        "\n--- Execution Trace ---",
        *steps,
    ]
    report_text = "\n".join(report_lines)
    st.code(report_text, language="text")
    st.download_button(
        label=T["dl_btn"],
        data=report_text,
        file_name="Horus_University_Deadlock_Report.txt",
        mime="text/plain",
    )
