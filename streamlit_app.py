import streamlit as st
from datetime import date, datetime, time
from database import init_db, create_user, authenticate_user, get_memories, add_memory, update_memory, delete_memory, get_reminders, add_reminder, update_reminder, delete_reminder, get_categories, add_category

st.set_page_config(page_title="MemoryVault", page_icon="🗃️", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
:root { color-scheme: dark; }
.stApp { background: #090d18; color: #edf2ff; }
[data-testid="stSidebar"] { background: #101729; border-right: 1px solid #25314a; }
.block-container { padding-top: 2rem; max-width: 1250px; }
.mv-hero { padding: 1.5rem 1.7rem; border: 1px solid #293653; border-radius: 18px;
background: linear-gradient(120deg,#17233d,#111a2d 65%,#1c1736); margin-bottom: 1.2rem; }
.mv-muted { color: #9eacc7; }
.mv-card { background: #121b2e; border: 1px solid #293653; border-radius: 15px; padding: 1rem; }
div.stButton > button { border-radius: 10px; border: 1px solid #344566; }
div.stButton > button[kind="primary"] { background: #7557e8; border-color: #7557e8; }
input, textarea, [data-baseweb="select"] { border-radius: 9px !important; }
h1,h2,h3 { letter-spacing: -0.03em; }
</style>
""", unsafe_allow_html=True)

init_db()

def logout():
    st.session_state.clear()
    st.rerun()

def show_auth():
    left, center, right = st.columns([1, 1.25, 1])
    with center:
        st.markdown('<div class="mv-hero"><h1>🗃️ MemoryVault</h1><p class="mv-muted">Your memories. Your space.</p></div>', unsafe_allow_html=True)
        tab_login, tab_register = st.tabs(["Sign in", "Create account"])
        with tab_login:
            with st.form("login_form"):
                email = st.text_input("Email")
                password = st.text_input("Password", type="password")
                submitted = st.form_submit_button("Sign in", type="primary", use_container_width=True)
                if submitted:
                    user = authenticate_user(email.strip().lower(), password)
                    if user:
                        st.session_state.user = user
                        st.rerun()
                    else:
                        st.error("Email or password is incorrect.")
        with tab_register:
            with st.form("register_form"):
                username = st.text_input("Your name")
                email = st.text_input("Email address", key="reg_email")
                password = st.text_input("Password (at least 8 characters)", type="password", key="reg_pass")
                confirm = st.text_input("Confirm password", type="password")
                submitted = st.form_submit_button("Create account", type="primary", use_container_width=True)
                if submitted:
                    if not username.strip() or not email.strip():
                        st.error("Please enter your name and email.")
                    elif len(password) < 8:
                        st.error("Use a password with at least 8 characters.")
                    elif password != confirm:
                        st.error("Passwords do not match.")
                    else:
                        try:
                            create_user(username.strip(), email.strip().lower(), password)
                            st.success("Account created! Sign in using the Sign in tab.")
                        except Exception as e:
                            if "unique" in str(e).lower():
                                st.error("An account with this email already exists.")
                            else:
                                st.error(f"Could not create account: {e}")

if "user" not in st.session_state:
    show_auth()
    st.stop()

user = st.session_state.user
uid = user["id"]

with st.sidebar:
    st.markdown("## 🗃️ MemoryVault")
    st.caption(f"Signed in as **{user['username']}**")
    page = st.radio("NAVIGATION", ["Dashboard", "My Memories", "Reminders", "Categories"], label_visibility="visible")
    st.divider()
    st.caption("A private space for the things worth remembering.")
    if st.button("Sign out", use_container_width=True):
        logout()

if page == "Dashboard":
    memories = get_memories(uid)
    reminders = get_reminders(uid)
    pending = [r for r in reminders if not r["is_done"]]
    today = date.today()
    due = [r for r in pending if r["reminder_date"] <= today]
    st.markdown(f'<div class="mv-hero"><h1>Welcome back, {user["username"]} 👋</h1><p class="mv-muted">A little space for everything you want to keep.</p></div>', unsafe_allow_html=True)
    a,b,c = st.columns(3)
    a.metric("Saved memories", len(memories))
    b.metric("Active reminders", len(pending))
    c.metric("Due today or earlier", len(due))
    st.subheader("Recently saved")
    if memories:
        for m in memories[:5]:
            with st.container(border=True):
                st.markdown(f"**{m['title']}**  ·  `{m['category']}`")
                st.caption(f"Saved {m['created_at'].strftime('%d %b %Y')}")
                st.write(m["content"][:220] + ("…" if len(m["content"]) > 220 else ""))
    else:
        st.info("Your vault is empty. Head to **My Memories** to save your first memory.")
    st.subheader("Upcoming reminders")
    if reminders:
        for r in sorted(reminders, key=lambda x: x["reminder_date"])[:5]:
            status = "✅" if r["is_done"] else "🔔"
            st.write(f"{status} **{r['title']}** — {r['reminder_date'].strftime('%d %b %Y')}")
    else:
        st.caption("No reminders yet.")

elif page == "My Memories":
    st.title("My Memories")
    st.caption("Capture moments, thoughts and things you want to remember.")
    with st.expander("＋ Add a memory", expanded=False):
        with st.form("add_memory_form"):
            title = st.text_input("Title")
            category_options = get_categories(uid)
            category = st.selectbox("Category", category_options if category_options else ["Personal"])
            content = st.text_area("What do you want to remember?", height=150)
            if st.form_submit_button("Save memory", type="primary"):
                if title.strip() and content.strip():
                    add_memory(uid, title.strip(), content.strip(), category)
                    st.success("Memory saved.")
                    st.rerun()
                else:
                    st.error("Add both a title and memory content.")
    query = st.text_input("🔎 Search memories", placeholder="Search by title, content or category")
    memories = get_memories(uid, query=query)
    st.caption(f"{len(memories)} memor{'y' if len(memories)==1 else 'ies'} found")
    if not memories:
        st.info("No memories found. Add one above or try another search.")
    for m in memories:
        with st.container(border=True):
            col1, col2 = st.columns([5,1])
            with col1:
                st.subheader(m["title"])
                st.caption(f"{m['category']}  ·  {m['created_at'].strftime('%d %b %Y, %I:%M %p')}")
            with col2:
                st.write("")
                st.write("")
                if st.button("Delete", key=f"delmem{m['id']}"):
                    delete_memory(uid, m["id"])
                    st.rerun()
            st.write(m["content"])
            with st.expander("Edit memory"):
                with st.form(f"editmem{m['id']}"):
                    new_title = st.text_input("Title", value=m["title"])
                    cats = get_categories(uid)
                    default_cat = cats.index(m["category"]) if m["category"] in cats else 0
                    new_cat = st.selectbox("Category", cats or ["Personal"], index=default_cat)
                    new_content = st.text_area("Content", value=m["content"], height=120)
                    if st.form_submit_button("Save changes"):
                        if new_title.strip() and new_content.strip():
                            update_memory(uid, m["id"], new_title.strip(), new_content.strip(), new_cat)
                            st.success("Updated.")
                            st.rerun()
                        else:
                            st.error("Title and content cannot be empty.")

elif page == "Reminders":
    st.title("Reminders")
    st.caption("Keep important dates within reach.")
    with st.expander("＋ Add a reminder", expanded=True):
        with st.form("add_reminder_form"):
            title = st.text_input("Reminder title")
            details = st.text_area("Details (optional)")
            reminder_date = st.date_input("Reminder date", value=date.today())
            if st.form_submit_button("Create reminder", type="primary"):
                if title.strip():
                    add_reminder(uid, title.strip(), details.strip(), reminder_date)
                    st.success("Reminder created.")
                    st.rerun()
                else:
                    st.error("Enter a reminder title.")
    reminders = get_reminders(uid)
    if not reminders:
        st.info("No reminders yet.")
    for r in reminders:
        with st.container(border=True):
            col1, col2, col3 = st.columns([4,2,1])
            with col1:
                st.markdown(f"**{'✅ ' if r['is_done'] else '🔔 '}{r['title']}**")
                if r["details"]:
                    st.caption(r["details"])
            with col2:
                st.write(r["reminder_date"].strftime("%d %B %Y"))
                if r["reminder_date"] < date.today() and not r["is_done"]:
                    st.caption("Overdue")
            with col3:
                label = "Undo" if r["is_done"] else "Done"
                if st.button(label, key=f"toggle{r['id']}"):
                    update_reminder(uid, r["id"], not r["is_done"])
                    st.rerun()
                if st.button("Delete", key=f"delrem{r['id']}"):
                    delete_reminder(uid, r["id"])
                    st.rerun()

elif page == "Categories":
    st.title("Categories")
    st.caption("Create labels to organize your memories.")
    with st.form("category_form"):
        new_category = st.text_input("New category", placeholder="e.g. College, Family, Travel")
        if st.form_submit_button("Add category", type="primary"):
            if new_category.strip():
                try:
                    add_category(uid, new_category.strip())
                    st.success("Category added.")
                    st.rerun()
                except Exception:
                    st.error("That category already exists.")
    cats = get_categories(uid)
    if cats:
        st.write("Your categories")
        st.write(" · ".join(cats))
    else:
        st.info("No custom categories yet. You can use the default Personal category.")
