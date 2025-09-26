import streamlit as st
import os
import sys
from pathlib import Path

# Add current directory to path
sys.path.append(str(Path(__file__).parent))

# Import our modules with error handling
try:
    from medical_agent import create_agent, AgentState
    AGENT_AVAILABLE = True
except ImportError as e:
    print(f"❌ Agent import error: {e}")
    AGENT_AVAILABLE = False

# Configure Streamlit
st.set_page_config(
    page_title="Medical Scheduling Agent",
    page_icon="🏥",
    layout="centered"
)

def check_data_files():
    """Check if required data files exist"""
    missing_files = []

    # Check in current directory and data subdirectory
    for filename in ["patients.csv", "doctor_schedules.xlsx"]:
        if not any(Path(location).exists() for location in [filename, f"data/{filename}"]):
            missing_files.append(filename)

    return missing_files

def display_system_status():
    """Display system status in sidebar"""
    with st.sidebar:
        st.header("🔧 System Status")

        # Check Groq API key
        groq_key = os.getenv('GROQ_API_KEY')
        if groq_key:
            st.success("✅ Groq API Key")
        else:
            st.warning("⚠️ No Groq API Key")
            st.info("Get free key: https://console.groq.com/")

        # Check LangSmith tracking
        langsmith_key = os.getenv('LANGCHAIN_API_KEY') or os.getenv('LANGSMITH_API_KEY')
        if langsmith_key and os.getenv('LANGCHAIN_TRACING_V2', '').lower() == 'true':
            st.success("✅ LangSmith Tracking")
        else:
            st.info("ℹ️ LangSmith Disabled")

        # Check email configuration
        email_config = os.getenv('EMAIL_ADDRESS') and os.getenv('EMAIL_PASSWORD')
        if email_config:
            st.success("✅ Email Configured")
        else:
            st.info("ℹ️ Email Simulation Mode")

        # Data files status
        missing_files = check_data_files()
        if not missing_files:
            st.success("✅ Data Files Found")
        else:
            st.warning(f"⚠️ Missing: {', '.join(missing_files)}")
            st.info("Will use demo data")

def main():
    """Main Streamlit app"""
    st.title("🏥 Medical Scheduling Agent")
    st.markdown("### Simple AI-powered appointment booking system")
    st.markdown("*Built for Final Year Project with LangGraph + Groq*")

    # Display system status
    display_system_status()

    # Check if agent is available
    if not AGENT_AVAILABLE:
        st.error("❌ Medical agent not available - check imports and dependencies")
        st.info("Make sure all files are in the same directory and dependencies are installed")
        st.stop()

    # Initialize session state
    if 'agent' not in st.session_state:
        with st.spinner("🔄 Initializing Medical Agent..."):
            try:
                st.session_state.agent = create_agent()
                st.session_state.state = AgentState()
                st.session_state.chat_history = []
                st.success("✅ Agent initialized successfully!")
            except Exception as e:
                st.error(f"❌ Failed to initialize agent: {e}")
                st.stop()

    # Instructions
    with st.expander("📋 How to Use", expanded=False):
        st.markdown("""
        **Simple 4-step process:**

        1. **Say Hello** - Start the conversation
        2. **Provide Your Name** - Give your full name (e.g., "John Smith")  
        3. **Choose Appointment** - Select from available time slots (e.g., "1")
        4. **Get Confirmation** - Receive appointment details and email

        **Example conversation:**
        - You: "Hello"
        - Agent: "Hello! Please provide your full name..."
        - You: "John Smith"  
        - Agent: "Found you! Available appointments: 1) Dr. Smith..."
        - You: "1"
        - Agent: "✅ Appointment confirmed! Email sent..."
        """)

    # Main chat interface
    st.markdown("---")
    st.subheader("💬 Chat with Agent")

    # Display chat history
    for message in st.session_state.chat_history:
        with st.chat_message(message["role"]):
            st.write(message["content"])

    # Chat input
    if prompt := st.chat_input("Type your message here... (Start with 'Hello')"):
        # Add user message to chat
        st.session_state.chat_history.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.write(prompt)

        # Process with agent
        with st.chat_message("assistant"):
            with st.spinner("🤔 Processing your request..."):
                try:
                    # Get response from agent
                    result_state = st.session_state.agent.process_message(prompt, st.session_state.state)

                    # Get the latest message
                    if result_state.messages:
                        latest_message = result_state.messages[-1]
                        st.write(latest_message)

                        # Add to chat history
                        st.session_state.chat_history.append({
                            "role": "assistant", 
                            "content": latest_message
                        })
                    else:
                        st.write("I'm sorry, I didn't understand that. Could you please rephrase?")

                    # Update state
                    st.session_state.state = result_state

                except Exception as e:
                    st.error(f"❌ Error processing message: {e}")
                    st.write("I encountered an error. Please try again or restart the conversation.")

    # Sidebar with current status
    with st.sidebar:
        st.markdown("---")
        st.header("📊 Current Session")

        state = st.session_state.state

        # Current step
        step_display = state.current_step.replace('_', ' ').title()
        st.write(f"**Step:** {step_display}")

        # Patient info
        if state.patient_info:
            st.write(f"**Patient:** {state.patient_info.get('name', 'N/A')}")
            st.write(f"**Status:** {state.patient_info.get('status', 'N/A')}")
            if state.patient_info.get('insurance'):
                st.write(f"**Insurance:** {state.patient_info.get('insurance')}")

        # Appointment status
        if state.appointment_booked:
            st.success("🎉 Appointment Confirmed!")

        # Reset button
        st.markdown("---")
        if st.button("🔄 Reset Conversation", key="reset_sidebar"):
            st.session_state.state = AgentState()
            st.session_state.chat_history = []
            st.success("Conversation reset!")
            st.rerun()

    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: #666;'>
    <small>
    🏥 Medical Scheduling Agent | Built with LangGraph + Groq + Streamlit<br>
    Final Year Project | Python 3.12 Compatible
    </small>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()