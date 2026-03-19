import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from backend_api import get_api

st.set_page_config(page_title="Company Support Portal", layout="wide", page_icon="🎫")

# Initialize API
api = get_api()

# Initialize session state
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'user_role' not in st.session_state:
    st.session_state.user_role = None
if 'username' not in st.session_state:
    st.session_state.username = None
if 'user_id' not in st.session_state:
    st.session_state.user_id = None
if 'user_name' not in st.session_state:
    st.session_state.user_name = None


def login_page():
    st.title("🔐 Company Support Portal - Login")
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("### Welcome Back!")
        
        tab1, tab2 = st.tabs(["Login", "Register"])
        
        with tab1:
            username = st.text_input("Username", key="login_username")
            password = st.text_input("Password", type="password", key="login_password")
            
            col_a, col_b = st.columns(2)
            with col_a:
                if st.button("Login", use_container_width=True):
                    success, user_data, message = api.login(username, password)
                    if success:
                        st.session_state.logged_in = True
                        st.session_state.username = user_data['username']
                        st.session_state.user_id = user_data['id']
                        st.session_state.user_role = user_data['role']
                        st.session_state.user_name = user_data['full_name']
                        st.success(f"Welcome, {user_data['full_name']}!")
                        st.rerun()
                    else:
                        st.error(message)
            
            with col_b:
                if st.button("Demo Login", use_container_width=True):
                    success, user_data, message = api.login('customer', 'customer123')
                    if success:
                        st.session_state.logged_in = True
                        st.session_state.username = user_data['username']
                        st.session_state.user_id = user_data['id']
                        st.session_state.user_role = user_data['role']
                        st.session_state.user_name = user_data['full_name']
                        st.rerun()
        
        with tab2:
            reg_username = st.text_input("Username", key="reg_username")
            reg_email = st.text_input("Email", key="reg_email")
            reg_fullname = st.text_input("Full Name", key="reg_fullname")
            reg_password = st.text_input("Password", type="password", key="reg_password")
            reg_password2 = st.text_input("Confirm Password", type="password", key="reg_password2")
            
            if st.button("Register", use_container_width=True):
                if reg_password != reg_password2:
                    st.error("Passwords do not match")
                elif not all([reg_username, reg_email, reg_fullname, reg_password]):
                    st.error("Please fill in all fields")
                else:
                    success, user_id, message = api.register_user(
                        reg_username, reg_password, reg_email, reg_fullname, 'customer'
                    )
                    if success:
                        st.success(f"{message}! You can now login.")
                    else:
                        st.error(message)
        
        st.markdown("---")
        st.info("""
        **Demo Accounts:**
        - Admin: `admin` / `admin123`
        - Support Agent: `support` / `support123`
        - Customer: `customer` / `customer123`
        """)


def create_ticket_form():
    st.subheader("📝 Create New Support Ticket")
    
    with st.form("new_ticket_form"):
        title = st.text_input("Title*", placeholder="Brief description of your issue")
        description = st.text_area("Description*", placeholder="Provide detailed information about your issue", height=150)
        
        col1, col2 = st.columns(2)
        with col1:
            category = st.selectbox("Category*", ['Technical', 'Billing', 'Account', 'Product', 'General'])
        with col2:
            priority = st.selectbox("Priority*", ['Low', 'Medium', 'High', 'Critical'])
        
        submitted = st.form_submit_button("Submit Ticket", use_container_width=True)
        
        if submitted:
            success, ticket_id, message = api.create_ticket(
                title, description, category, priority, st.session_state.user_id
            )
            if success:
                st.success(message)
                st.rerun()
            else:
                st.error(message)


def display_tickets(filter_status=None, assigned_to_me=False):
    tickets = api.get_tickets(
        st.session_state.user_id,
        st.session_state.user_role,
        status=filter_status if filter_status != 'All' else None,
        assigned_to_me=assigned_to_me
    )
    
    if not tickets:
        st.info("No tickets found")
        return
    
    # Display tickets as cards
    for ticket in tickets:
        priority_colors = {
            'Low': '🟢',
            'Medium': '🟡',
            'High': '🟠',
            'Critical': '🔴'
        }
        
        status_colors = {
            'Open': '🆕',
            'In Progress': '⏳',
            'Resolved': '✅',
            'Closed': '🔒'
        }
        
        assigned_name = ticket.get('assigned_to_name', 'Unassigned') or 'Unassigned'
        
        with st.expander(f"{status_colors.get(ticket['status'], '')} #{ticket['id']} - {ticket['title']} {priority_colors.get(ticket['priority'], '')}"):
            col1, col2, col3 = st.columns(3)
            with col1:
                st.write(f"**Category:** {ticket['category']}")
                st.write(f"**Priority:** {ticket['priority']}")
            with col2:
                st.write(f"**Status:** {ticket['status']}")
                st.write(f"**Assigned:** {assigned_name}")
            with col3:
                st.write(f"**Created:** {ticket['created_at']}")
                st.write(f"**By:** {ticket['created_by_name']}")
            
            st.write("**Description:**")
            st.write(ticket['description'])
            
            # Get and display comments
            comments = api.get_comments(
                ticket['id'],
                st.session_state.user_id,
                st.session_state.user_role
            )
            
            if comments:
                st.write("**Comments:**")
                for comment in comments:
                    internal_badge = " 🔒 Internal" if comment.get('is_internal') else ""
                    st.markdown(f"*{comment['full_name']}* ({comment['created_at']}){internal_badge}: {comment['comment_text']}")
            
            # Actions
            col_a, col_b, col_c = st.columns(3)
            
            with col_a:
                if st.session_state.user_role in ['admin', 'agent']:
                    new_status = st.selectbox(
                        "Update Status",
                        ['Open', 'In Progress', 'Resolved', 'Closed'],
                        index=['Open', 'In Progress', 'Resolved', 'Closed'].index(ticket['status']),
                        key=f"status_{ticket['id']}"
                    )
                    if st.button("Update Status", key=f"update_{ticket['id']}"):
                        success, message = api.update_ticket_status(
                            ticket['id'], new_status,
                            st.session_state.user_id,
                            st.session_state.user_role
                        )
                        if success:
                            st.success(message)
                            st.rerun()
                        else:
                            st.error(message)
            
            with col_b:
                comment_text = st.text_input("Add comment", key=f"comment_{ticket['id']}")
                is_internal = False
                if st.session_state.user_role in ['admin', 'agent']:
                    is_internal = st.checkbox("Internal", key=f"internal_{ticket['id']}")
                
                if st.button("Post", key=f"post_{ticket['id']}"):
                    if comment_text:
                        success, comment_id, message = api.add_comment(
                            ticket['id'],
                            st.session_state.user_id,
                            st.session_state.user_role,
                            comment_text,
                            is_internal
                        )
                        if success:
                            st.success(message)
                            st.rerun()
                        else:
                            st.error(message)
            
            with col_c:
                if st.session_state.user_role in ['admin', 'agent']:
                    agents = api.get_all_agents()
                    agent_options = {f"{a['full_name']}": a['id'] for a in agents}
                    
                    selected_agent = st.selectbox(
                        "Assign to",
                        list(agent_options.keys()),
                        key=f"assign_{ticket['id']}"
                    )
                    
                    if st.button("Assign", key=f"assign_btn_{ticket['id']}"):
                        success, message = api.assign_ticket(
                            ticket['id'],
                            agent_options[selected_agent],
                            st.session_state.user_id,
                            st.session_state.user_role
                        )
                        if success:
                            st.success(message)
                            st.rerun()
                        else:
                            st.error(message)

def dashboard_page():
    st.title("📊 Support Dashboard")
    
    stats = api.get_dashboard_stats(st.session_state.user_id, st.session_state.user_role)
    
    # Metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_tickets = stats.get('total_tickets', 0)
        st.metric("Total Tickets", total_tickets)
    
    with col2:
        open_tickets = stats.get('by_status', {}).get('Open', 0)
        st.metric("Open Tickets", open_tickets)
    
    with col3:
        in_progress = stats.get('by_status', {}).get('In Progress', 0)
        st.metric("In Progress", in_progress)
    
    with col4:
        resolved = stats.get('by_status', {}).get('Resolved', 0) + stats.get('by_status', {}).get('Closed', 0)
        st.metric("Resolved", resolved)
    
    # Role-specific metrics
    if st.session_state.user_role == 'customer':
        st.subheader("My Statistics")
        col_a, col_b, col_c = st.columns(3)
        with col_a:
            st.metric("My Tickets", stats.get('my_tickets', 0))
        with col_b:
            st.metric("My Open", stats.get('my_open', 0))
        with col_c:
            st.metric("My Resolved", stats.get('my_resolved', 0))
    
    elif st.session_state.user_role == 'agent':
        st.subheader("My Performance")
        perf = stats.get('agent_performance', {})
        col_a, col_b, col_c = st.columns(3)
        with col_a:
            st.metric("Assigned to Me", perf.get('total_assigned', 0))
        with col_b:
            st.metric("Resolved", perf.get('resolved', 0))
        with col_c:
            avg_hours = perf.get('avg_resolution_hours', 0)
            st.metric("Avg Resolution (hrs)", f"{avg_hours:.1f}")
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Tickets by Status")
        status_data = stats.get('by_status', {})
        if status_data:
            df_status = pd.DataFrame(list(status_data.items()), columns=['Status', 'Count'])
            st.bar_chart(df_status.set_index('Status'))
    
    with col2:
        st.subheader("Tickets by Priority")
        priority_data = stats.get('by_priority', {})
        if priority_data:
            df_priority = pd.DataFrame(list(priority_data.items()), columns=['Priority', 'Count'])
            st.bar_chart(df_priority.set_index('Priority'))
    
    # Recent tickets
    st.subheader("Recent Tickets")
    recent_tickets = api.get_tickets(
        st.session_state.user_id,
        st.session_state.user_role
    )[:10]
    
    if recent_tickets:
        df = pd.DataFrame(recent_tickets)
        display_cols = ['id', 'title', 'status', 'priority', 'category', 'created_at']
        st.dataframe(df[display_cols], use_container_width=True)


def main_app():
    # Sidebar
    with st.sidebar:
        st.title("🎫 Support Portal")
        st.write(f"**User:** {st.session_state.user_name}")
        st.write(f"**Role:** {st.session_state.user_role.title()}")
        
        st.markdown("---")
        
        if st.session_state.user_role in ['admin', 'agent']:
            page = st.radio(
                "Navigation",
                ["Dashboard", "My Tickets", "All Tickets", "Create Ticket", "Analytics"]
            )
        else:
            page = st.radio(
                "Navigation",
                ["Dashboard", "My Tickets", "Create Ticket"]
            )
        
        st.markdown("---")
        
        if st.button("Logout"):
            st.session_state.logged_in = False
            st.session_state.username = None
            st.session_state.user_id = None
            st.session_state.user_role = None
            st.session_state.user_name = None
            st.rerun()
    
    # Main content
    if page == "Dashboard":
        dashboard_page()
    
    elif page == "My Tickets":
        st.title("🎫 My Tickets")
        filter_status = st.selectbox("Filter by Status", ['All', 'Open', 'In Progress', 'Resolved', 'Closed'])
        
        if st.session_state.user_role == 'agent':
            show_assigned = st.checkbox("Show only assigned to me", value=True)
            display_tickets(filter_status=filter_status, assigned_to_me=show_assigned)
        else:
            display_tickets(filter_status=filter_status)
    
    elif page == "Create Ticket":
        create_ticket_form()
    
    elif page == "All Tickets":
        st.title("📋 All Support Tickets")
        col1, col2 = st.columns(2)
        with col1:
            filter_status = st.selectbox("Filter by Status", ['All', 'Open', 'In Progress', 'Resolved', 'Closed'])
        with col2:
            filter_priority = st.selectbox("Filter by Priority", ['All', 'Low', 'Medium', 'High', 'Critical'])
        
        display_tickets(filter_status=filter_status if filter_status != 'All' else None)
    
    elif page == "Analytics":
        st.title("📈 Analytics & Reports")
        
        if st.session_state.user_role in ['admin', 'agent']:
            tab1, tab2 = st.tabs(["Overview", "Agent Performance"])
            
            with tab1:
                stats = api.get_dashboard_stats(st.session_state.user_id, st.session_state.user_role)
                
                st.subheader("Overall Statistics")
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Total Tickets", stats.get('total_tickets', 0))
                with col2:
                    avg_resolution = stats.get('avg_resolution_hours', 0)
                    st.metric("Avg Resolution Time", f"{avg_resolution:.1f} hrs")
                with col3:
                    open_rate = stats.get('by_status', {}).get('Open', 0)
                    st.metric("Open Tickets", open_rate)
                
                st.subheader("Category Distribution")
                category_data = stats.get('by_category', {})
                if category_data:
                    df_cat = pd.DataFrame(list(category_data.items()), columns=['Category', 'Count'])
                    st.bar_chart(df_cat.set_index('Category'))
            
            with tab2:
                st.subheader("Agent Performance")
                agents = api.get_all_agents()
                
                if agents:
                    agent_stats = []
                    for agent in agents:
                        perf = api.get_agent_performance_report(agent['id'])
                        agent_stats.append({
                            'Agent': agent['full_name'],
                            'Total Assigned': perf.get('total_assigned', 0),
                            'Resolved': perf.get('resolved', 0),
                            'Resolution Rate': f"{perf.get('resolution_rate', 0):.1f}%",
                            'Avg Resolution (hrs)': f"{perf.get('avg_resolution_hours', 0):.1f}"
                        })
                    
                    df_agents = pd.DataFrame(agent_stats)
                    st.dataframe(df_agents, use_container_width=True)


# Main execution
if not st.session_state.logged_in:
    login_page()
else:
    main_app()
