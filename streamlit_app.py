import streamlit as st
import os
import sys
import uuid

# Add the project root to sys.path to allow importing from lang_chain folder
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from lang_chain.reservation_service import MeetingRoomReservationService
from lang_chain.chat_reservation import ChatReservationService
from lang_graph.graph_reservation import GraphReservationService


# Initialize the services
@st.cache_resource
def get_service():
    return MeetingRoomReservationService()


@st.cache_resource
def get_chat_service():
    return ChatReservationService()


@st.cache_resource
def get_graph_service():
    return GraphReservationService()


service = get_service()
chat_service = get_chat_service()
graph_service = get_graph_service()

st.set_page_config(page_title="Smart Meeting Room Reservation", layout="wide")
st.title("🏢 Smart Meeting Room Reservation System")
st.markdown(
    "This application demonstrates different ways to invoke the reservation agent.")

st.table({
    "Room A": ["Capacity 4", "Projector available", "Whiteboard available"],
    "Room B": ["Capacity 10", "TV available", "Video conferencing available"],
    "Room C": ["Capacity 20", "Projector available", "Sound system available"]
})

# Initialize session state for chat history
if "messages" not in st.session_state:
    st.session_state.messages = []
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

# Create tabs for different execution modes
tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["Basic (Invoke)", "Batch Processing", "Streaming", "Chat with Memory",
     "LangGraph Agent"])

# --- Tab 1: Basic Reservation ---
with tab1:
    st.header("Basic Reservation")
    st.info("Uses `service.invoke()` for a single request.")

    with st.expander("View Meeting Room Info"):
        st.markdown(service.meeting_rooms_info)

    user_input = st.text_area("Enter your request:",
                              value="We need a room for 8 people with video conferencing capabilities.",
                              key="basic_input")

    if st.button("Find Room (Basic)", key="basic_btn"):
        with st.spinner("Consulting the agent..."):
            try:
                result = service.invoke(user_input)
                st.success("Recommendation:")
                st.markdown(result)
            except Exception as e:
                st.error(f"An error occurred: {e}")

# --- Tab 2: Batch Reservation ---
with tab2:
    st.header("Batch Reservation")
    st.info("Uses `service.batch()` to process multiple requests concurrently.")

    default_batch_input = """We need a room for 8 people with video conferencing capabilities.
I need a small room for a quick brainstorming session with 2 colleagues. We need a whiteboard.
We are hosting a large presentation for 18 people and need a sound system.
Our team of 5 needs a quiet space with a TV for a code review.
I need a room for a 1-on-1 interview, preferably quiet.
We have a client meeting with 12 people, need a projector and video conferencing.
Training session for 15 new employees, need a whiteboard and projector.
Quick sync for 3 people, no special equipment needed.
We need a room for 20 people for a company-wide announcement.
I need a room for 6 people to watch a training video on a TV."""

    user_input_batch = st.text_area("Enter requests (one per line):",
                                    value=default_batch_input,
                                    height=300,
                                    key="batch_input")

    if st.button("Process Batch", key="batch_btn"):
        requests = [line.strip() for line in user_input_batch.split('\n') if
                    line.strip()]

        if requests:
            with st.spinner(f"Processing {len(requests)} requests..."):
                try:
                    results = service.batch(requests)

                    for i, (req, res) in enumerate(zip(requests, results)):
                        with st.container():
                            st.subheader(f"Request {i + 1}")
                            st.text(f"Input: {req}")
                            st.markdown(f"**Recommendation:** {res}")
                            st.divider()
                except Exception as e:
                    st.error(f"An error occurred: {e}")
        else:
            st.warning("Please enter at least one request.")

# --- Tab 3: Stream Reservation ---
with tab3:
    st.header("Stream Reservation")
    st.info("Uses `service.stream()` to display the response in real-time.")

    user_input_stream = st.text_area("Enter your request:",
                                     value="We are planning a workshop for 15 people. We need a projector and a sound system. Please analyze the available rooms and explain in detail why the selected room is the best choice compared to others.",
                                     key="stream_input",
                                     height=150)

    if st.button("Find Room (Stream)", key="stream_btn"):
        result_container = st.empty()
        full_response = ""

        try:
            for chunk in service.stream(user_input_stream):
                full_response += chunk
                result_container.markdown(full_response)
        except Exception as e:
            st.error(f"An error occurred: {e}")

# --- Tab 4: Chat with Memory ---
with tab4:
    st.header("Chat with Memory")
    st.info(
        "This chat remembers your previous requests. Try booking a room and then asking for another one.")

    # Display chat messages from history on app rerun
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # React to user input
    if prompt := st.chat_input("What do you need?", key="chat_input"):
        # Display user message in chat message container
        st.chat_message("user").markdown(prompt)
        # Add user message to chat history
        st.session_state.messages.append({"role": "user", "content": prompt})

        # Display assistant response in chat message container
        with st.chat_message("assistant"):
            message_placeholder = st.empty()
            full_response = ""
            try:
                # Use the chat service with memory
                for chunk in chat_service.chat_stream(prompt,
                                                      st.session_state.session_id):
                    full_response += chunk
                    message_placeholder.markdown(full_response + "▌")
                message_placeholder.markdown(full_response)

                # Add assistant response to chat history
                st.session_state.messages.append(
                    {"role": "assistant", "content": full_response})
            except Exception as e:
                st.error(f"An error occurred: {e}")

# --- Tab 5: LangGraph Agent ---
with tab5:
    st.header("LangGraph Agent")
    st.info(
        "Uses LangGraph with state management and conditional edges to handle reservations.")

    # Initialize session state for graph chat history if not exists
    if "graph_messages" not in st.session_state:
        st.session_state.graph_messages = []
    if "graph_session_id" not in st.session_state:
        st.session_state.graph_session_id = str(uuid.uuid4())

    # Display chat messages
    for message in st.session_state.graph_messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # React to user input
    if prompt := st.chat_input("What do you need?", key="graph_input"):
        st.chat_message("user").markdown(prompt)
        st.session_state.graph_messages.append(
            {"role": "user", "content": prompt})

        with st.chat_message("assistant"):
            message_placeholder = st.empty()
            full_response = ""
            try:
                # Use the graph service
                for chunk in graph_service.chat_stream(prompt,
                                                       st.session_state.graph_session_id):
                    full_response += chunk
                    message_placeholder.markdown(full_response + "▌")
                message_placeholder.markdown(full_response)

                st.session_state.graph_messages.append(
                    {"role": "assistant", "content": full_response})
            except Exception as e:
                st.error(f"An error occurred: {e}")
