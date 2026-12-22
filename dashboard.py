import os
import requests
import pandas as pd
import streamlit as st

API_URL = os.getenv("RESOLVEIQ_API", "http://127.0.0.1:8000")
st.set_page_config(page_title="ResolveIQ | Support Operations", page_icon="🎫", layout="wide")
st.title("ResolveIQ")
st.caption("Intelligent complaint triage and support operations")

def api_get(path):
    try:
        response = requests.get(f"{API_URL}{path}", timeout=5)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as exc:
        st.error(f"Cannot reach API at {API_URL}. Start the FastAPI server first. ({exc})")
        st.stop()

with st.sidebar:
    st.header("Create a ticket")
    with st.form("ticket_form", clear_on_submit=True):
        name = st.text_input("Customer name")
        email = st.text_input("Customer email")
        subject = st.text_input("Subject")
        description = st.text_area("Describe the issue", height=130)
        submitted = st.form_submit_button("Submit complaint", use_container_width=True)
        if submitted:
            try:
                r = requests.post(f"{API_URL}/tickets", json={"customer_name": name,
                    "customer_email": email, "subject": subject, "description": description}, timeout=10)
                if r.status_code == 201:
                    st.success(f"Ticket #{r.json()['ticket_id']} created · {r.json()['priority']} priority")
                else:
                    st.error(r.text)
            except requests.RequestException as exc:
                st.error(str(exc))

summary = api_get("/analytics/summary")
tickets = api_get("/tickets?limit=500")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total tickets", summary["total_tickets"])
c2.metric("Open", summary["by_status"].get("Open", 0))
c3.metric("High priority", summary["by_priority"].get("High", 0))
c4.metric("Resolved", summary["by_status"].get("Resolved", 0))

left, right = st.columns(2)
with left:
    st.subheader("Tickets by priority")
    if summary["by_priority"]:
        st.bar_chart(pd.Series(summary["by_priority"], name="Tickets"))
    else:
        st.info("No tickets yet. Add a complaint from the sidebar.")
with right:
    st.subheader("Tickets by category")
    if summary["by_category"]:
        st.bar_chart(pd.Series(summary["by_category"], name="Tickets"))
    else:
        st.info("Category analytics will appear after tickets are submitted.")

st.subheader("Ticket queue")
if tickets:
    df = pd.DataFrame(tickets)
    wanted = ["id", "created_at", "customer_name", "subject", "category", "sentiment", "priority", "assigned_team", "status"]
    st.dataframe(df[wanted], use_container_width=True, hide_index=True)
    st.subheader("Update ticket")
    ticket_id = st.selectbox("Ticket ID", [t["id"] for t in tickets])
    selected = next(t for t in tickets if t["id"] == ticket_id)
    with st.form("update_form"):
        status = st.selectbox("Status", ["Open", "In Progress", "Resolved", "Closed"],
                              index=["Open", "In Progress", "Resolved", "Closed"].index(selected["status"]))
        note = st.text_input("Resolution note", value=selected.get("resolution_note") or "")
        if st.form_submit_button("Save update"):
            r = requests.patch(f"{API_URL}/tickets/{ticket_id}", json={"status": status, "resolution_note": note})
            if r.ok:
                st.success("Ticket updated. Refresh the page to see changes.")
            else:
                st.error(r.text)
else:
    st.info("No tickets have been submitted yet.")
