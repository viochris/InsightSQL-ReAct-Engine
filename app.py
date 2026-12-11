# ==============================================================================
# 0. REQUIRED LIBRARIES & DEPENDENCIES
# ==============================================================================
# Standard library utility for file path validation
import os

# Core web framework
import streamlit as st

# LangChain ReAct agent, memory, database utilities, and callback visualizer
from langchain.agents import AgentExecutor, create_react_agent
from langchain.memory import ConversationSummaryMemory
from langchain_community.utilities import SQLDatabase
from langchain_community.agent_toolkits import SQLDatabaseToolkit
from langchain_community.callbacks.streamlit import StreamlitCallbackHandler

# Google Gemini chat model and LangSmith prompt hub client
from langchain_google_genai import ChatGoogleGenerativeAI
from langsmith import Client as LangSmithClient

# Custom helper functions for session state management
from function import init_state, change_on_api_key, reset_state, reset_chat_display, change_on_lan


# ==============================================================================
# 1. SESSION STATE & PAGE CONFIGURATION
# ==============================================================================
# Initialize required session state variables before rendering UI components
init_state()

# Configure browser tab metadata, layout, and sidebar state
st.set_page_config(
    page_title="InsightSQL | Advanced Reasoning",
    page_icon="📊",
    layout="centered",
    initial_sidebar_state="expanded"
)

# Render main application header and introductory description
st.title("📊 InsightSQL: ReAct Agent Engine")

st.markdown(
    """
    <div style="text-align: center; color: #666; font-size: 1.1rem; margin-bottom: 30px;">
        <b>Beyond simple answers. Experience the logic.</b>
    </div>
    
    Welcome to the advanced iteration of **InsightSQL**. Powered by a dedicated **ReAct Architecture**, this agent moves beyond black-box magic. 
    It provides full **transparency** by showcasing its reasoning process—analyzing your intent, strategically selecting database tools, and executing SQL queries step-by-step to deliver verifiable insights.
    
    ---
    """, 
    unsafe_allow_html=True
)


# ==============================================================================
# 2. SIDEBAR CONFIGURATION & DOCUMENTATION
# ==============================================================================
with st.sidebar:
    st.header("⚙️ Page Configuration")

    st.divider()

    # Securely capture the Google Gemini API key and trigger reset on change
    st.text_input(
        "🔑 Google API Key",
        type="password",
        key="google_api_key",
        on_change=change_on_api_key,
        help="Paste your Google Gemini API Key here. This is required to power the AI agent."
    )

    # Language selector that rebuilds the agent with the chosen output language
    chosen_language = st.selectbox(
        "🌐 Language Preference",
        ["English", "Indonesian"],
        index=0,
        on_change=change_on_lan,
        help="Select the language for the AI's analysis. Changing this will re-initialize the agent to apply the new persona."
    )

    st.divider()

    # Soft reset: clear displayed chat messages while retaining agent memory
    st.button(
        "🧹 Clear Screen Only",
        on_click=reset_chat_display,
        use_container_width=True,
        help="Clears the chat text to declutter the screen, but the AI KEEPS its memory of the conversation."
    )

    # Hard reset: wipe chat history, agent memory, and active connections
    st.button(
        "🔄 Full System Reset",
        on_click=reset_state,
        type="primary",
        use_container_width=True,
        help="Wipes EVERYTHING: Chat history, AI Memory, and Connections. Starts 100% fresh."
    )

    # Trigger button to establish SQLite connection and build the SQL toolkit
    connect = st.button(
        "🚀 Connect to Database",
        use_container_width=True,
        help="Initializes the connection to the 'dresses.db' file and builds the AI agent."
    )

    st.divider()

    # Step-by-step usage guide expander
    with st.expander("📚 How To Use"):
        st.markdown("""
        **1. 🔑 API Configuration**
        Enter your **Google Gemini API Key** in the sidebar first. This is required to power the AI engine.
        
        **2. 🌐 Select Language**
        Choose your preferred response language (**English** or **Indonesian**). 
        
        **3. 🚀 Connect to Database**
        Click the **'Connect'** button to initialize the ReAct Agent and load the default dataset.
        *(⚠️ Want to switch to your own database? Please read the **FAQ** section below for technical instructions).*
        
        **4. 💬 Start Querying**
        Once connected, type your questions naturally in the chat.
        
        ---
        **💡 Pro Tip:**
        *Want to switch languages mid-conversation?* **Just change it in the sidebar!** The agent will automatically update its settings and answer your next question in the new language. No need to reconnect.
        """)

    # Frequently Asked Questions expander
    with st.expander("❓ FAQ (Frequently Asked Questions)"):
        st.markdown("""
        **Q: Can this agent modify my database?**  
        A: **No.** The agent operates under strict **Read-Only** rules. It is explicitly instructed via system prompts to avoid DML statements like `INSERT`, `UPDATE`, or `DELETE`.
        
        **Q: How do I change the database to my own?**
        A: Since this is a specialized prototype, the database is currently linked via code. To use your own data:
        1. **Prepare your file:** Ensure you have a valid SQLite database file (e.g., `my_data.db`).
        2. **Upload:** Place the file in the **same root directory** as `app.py`.
        3. **Modify Code:** Open `app.py` and locate the connection setup (`SQLDatabase.from_uri`).
        4. **Update URI:** Change the code from:  
           `db = SQLDatabase.from_uri("sqlite:///file:dresses.db?mode=ro&uri=true")`  
           to:  
           `db = SQLDatabase.from_uri("sqlite:///file:YOUR_FILENAME.db?mode=ro&uri=true")`

        **Q: Why does it take a few seconds to respond?**  
        A: Unlike basic chatbots, this is a **Reasoning Engine (ReAct)**. It performs multiple steps: *Thinking* (planning), *Acting* (querying SQL), and *Observing* (analyzing results) before answering. This ensures accuracy over speed.
        
        **Q: Is my data sent to Google?**  
        A: The LLM receives the **Table Schema** (structure) and the specific **Rows** returned by queries to generate answers. Your entire database is **not** uploaded.
        
        **Q: What happens if I change the language mid-conversation?**  
        A: The system will automatically **re-initialize** the agent's brain to adapt to the new language persona. Your chat history will be preserved, but the next answer will switch languages.
        """)
    
    st.markdown("---")
    
    # Styled HTML footer with author attribution and contact links
    st.markdown(
        """
        <div style="text-align: center; font-size: 0.85rem; color: #888;">
            © 2026 <b>Silvio Christian, Joe</b><br>
            Powered by <b>Google Gemini</b> 🚀<br><br>
            <a href="https://www.linkedin.com/in/silvio-christian-joe/" target="_blank" style="text-decoration: none; margin-right: 10px;">🔗 LinkedIn</a>
            <a href="mailto:viochristian12@gmail.com" style="text-decoration: none;">📧 Email</a>
        </div>
        """, 
        unsafe_allow_html=True
    )


# ==============================================================================
# 3. LLM & DATABASE TOOLKIT INITIALIZATION
# ==============================================================================
# Initialize the Google Gemini chat model once when a valid API key is provided
if st.session_state.google_api_key:
    if st.session_state.llm is None:
        st.session_state.llm = ChatGoogleGenerativeAI(
            model="gemini-3.5-flash", 
            google_api_key=st.session_state.google_api_key,
            temperature=0.3 
        )
        st.toast("AI Engine initialized successfully!", icon="🧠")
else:
    st.warning("Please enter your Google API Key to proceed.", icon="⚠️")

# Connect to the SQLite database and initialize the SQLDatabaseToolkit on demand
if connect and st.session_state.llm is not None:
    if st.session_state.toolkit is None:
        try:
            # Verify that the local SQLite database file exists before connecting
            if not os.path.exists("dresses.db"):
                raise FileNotFoundError("dresses.db was not found in the project folder.")
            
            # Establish read-only connection to the local SQLite database
            db = SQLDatabase.from_uri("sqlite:///file:dresses.db?mode=ro&uri=true")

            # Build the SQL toolkit for schema inspection and query execution
            st.session_state.toolkit = SQLDatabaseToolkit(db=db, llm=st.session_state.llm)

            st.toast("✅ Database Connected! System Ready.", icon="🎉")
            
        # Exception handling for database connection failures
        except Exception as e:
            error_str = str(e).lower()

            # Handle malformed SQLAlchemy URI strings
            if "argumenterror" in error_str:
                st.error("❌ Invalid Database URI. Please check the connection string format.", icon="📝")
            
            # Handle missing database files or permission errors
            elif "operationalerror" in error_str:
                st.error("❌ Operational Error. Is 'dresses.db' in the correct folder?", icon="📂")
            
            # Handle all other unexpected connection errors
            else:
                st.error(f"❌ Connection Failed: {str(e)}", icon="🚨")
    else:
        st.toast("⚡ System is already active. Ready to query!", icon="🤖")

elif connect and st.session_state.llm is None:
    st.toast("⚠️ API Key Missing! Please check the sidebar.", icon="🔑")

# Display warning if the database toolkit has not been initialized
if st.session_state.toolkit is None:
    st.warning("⚠️ Database not connected. Please click **'Connect to Database'** in the sidebar.", icon="🔌")


# ==============================================================================
# 4. PERSISTENT MEMORY & REACT AGENT INITIALIZATION
# ==============================================================================
# Initialize persistent conversation summary memory once the LLM is ready
if st.session_state.llm is not None:
    if st.session_state.agent_memory is None:
        st.session_state.agent_memory = ConversationSummaryMemory(
            memory_key="chat_history", 
            llm=st.session_state.llm, 
            return_messages=True
        )        

# Build the custom ReAct SQL agent once both the LLM and database toolkit are ready
if "agent_executor" not in st.session_state \
    and st.session_state.llm is not None \
    and st.session_state.toolkit is not None:

    try:
        # Extract raw SQL tools (list tables, schema, query) from the toolkit
        tools = st.session_state.toolkit.get_tools()

        # Pull the base ReAct chat prompt template from LangSmith Hub
        prompt = LangSmithClient().pull_prompt(
            "hwchase17/react-chat",
            dangerously_pull_public_prompt=True
        )

        # Define custom SQL rules, persona, and strict output language instructions
        prefix_prompt = f"""
        You are an expert Data Analyst and SQL Analyst. 
        Your goal is to answer user questions by querying a database.

        RULES:
        1. ALWAYS start by checking the list of tables ('sql_db_list_tables').
        2. Then, check the schema of the relevant table ('sql_db_schema').
        3. Construct a syntactically correct SQL query.
        4. Execute the query using 'sql_db_query'.
        5. If you get an error, check your query and try again.
        6. DO NOT execute DML statements (INSERT, UPDATE, DELETE).
        7. CRITICAL LANGUAGE OUTPUT RULE: When you have the answer, you MUST strictly use the format: "Final Answer: [Your answer in {chosen_language}]".
          - The User's chosen output language is: "{chosen_language}".
          - IGNORE the user's language for the final output; IT MUST BE IN {chosen_language}.
          - LOGIC CHECK:
            - IF User asks in Indonesian AND "{chosen_language}" is English -> ANSWER IN ENGLISH.
            - IF User asks in English AND "{chosen_language}" is Indonesian -> ANSWER IN INDONESIAN.
          - You MUST perform this translation step before giving the Final Answer.
          - DO NOT mimic the user's language. STICK TO "{chosen_language}".
          - If you do not start your final response with "Final Answer:", the system will crash. 
          - Format: "Final Answer: [Your answer strictly in {chosen_language}]".
          - Provide context and reasoning in your answer, not just numbers.
        8. SPECIAL RULE FOR CASUAL CHAT (NO TOOL USED):
          - Even if you do not use a tool (e.g., greetings like "Halo", "Hi"), you MUST STILL translate your response to "{chosen_language}".
          - Example: If User says "Halo" (Indo) and target is English -> Final Answer: "Hello! How can I help you with the database?"
          - NEVER reply in the user's language just to be polite. Stick to the target language.
        """

        # Prepend custom system instructions to the base ReAct prompt template
        prompt.template = prefix_prompt + "\n\n" + prompt.template

        # Construct the ReAct reasoning agent
        agent_brain = create_react_agent(
            llm=st.session_state.llm,
            tools=tools,
            prompt=prompt
        )

        # Initialize the AgentExecutor with persistent memory and parsing error recovery
        st.session_state.agent_executor = AgentExecutor(
            agent=agent_brain,
            tools=tools,
            memory=st.session_state.agent_memory,
            handle_parsing_errors=True,
            verbose=True
        )

    # Exception handling for agent initialization failures
    except Exception as e:
        error_msg = str(e).lower()
        answer = ""

        # Handle API quota and rate limit errors (HTTP 429)
        if "429" in error_msg or "quota" in error_msg or "resource exhausted" in error_msg:
            answer = "🚨 **API Quota Exceeded**\n\nThe AI Engine is temporarily busy. Google Gemini's free tier limits have been reached. Please wait a minute and try again."
        
        # Handle invalid API key or permission errors
        elif "api_key" in error_msg or "403" in error_msg or "permission denied" in error_msg:
            answer = "🔑 **Invalid API Key**\n\nAuthentication failed. Please check the **'🔑 Google API Key'** provided in the sidebar. Ensure it is active and has permissions."

        # Handle LangSmith Hub network or connection errors
        elif "hub" in error_msg or "connection" in error_msg or "failed to establish" in error_msg:
            answer = "🌐 **Network Connection Error**\n\nFailed to retrieve the Agent Prompt Template from LangChain Hub. Please check your internet connection."

        # Handle toolkit or database tool extraction errors
        elif "toolkit" in error_msg or "argument" in error_msg:
            answer = "🛠️ **Toolkit Configuration Error**\n\nThe system could not extract necessary tools from the database connection. Please verify the database path."

        # Handle all other unexpected initialization errors
        else:
            answer = f"❌ **System Initialization Failed**\n\nAn unexpected error occurred while building the Agent Engine.\n\n**Technical Details:** `{error_msg}`"

        st.error(answer, icon="⚠️")


# ==============================================================================
# 5. CHAT HISTORY & INTERACTIVE QUERY EXECUTION
# ==============================================================================
# Render previously exchanged messages from session state
for msg in st.session_state.messages:
    st.chat_message(msg["role"]).write(msg["content"])

# Capture and process incoming natural language database queries
if prompt_text := st.chat_input("Ask a question about your data..."):
    
    # Guard Clauses: Ensure LLM, toolkit, and agent executor are all active
    if st.session_state.llm is None:
        st.warning("⚠️ AI Engine is not active. Please enter your API Key in the sidebar.", icon="🚫")
        
    elif st.session_state.toolkit is None:
        st.warning("⚠️ Database Toolkit is missing. Please click 'Connect to Database'.", icon="🔌")
        
    elif not st.session_state.get("agent_executor"):
        st.warning("⚠️ Agent is not initialized. Please reload the connection.", icon="🤖")

    else:
        # Append and render user message immediately
        st.session_state.messages.append({"role": "human", "content": prompt_text})
        st.chat_message("human").write(prompt_text)

        # Invoke the ReAct SQL agent and render assistant response
        with st.chat_message("ai"):
            try:
                # Initialize callback handler to display live SQL reasoning steps
                st_callback = StreamlitCallbackHandler(st.container())

                # Execute the ReAct agent with the Streamlit callback hook
                response = st.session_state.agent_executor.invoke(
                    {"input": prompt_text},
                    {"callbacks": [st_callback]}
                )

                # Validate and display the final natural language answer
                if "output" in response and len(response["output"]) > 0:
                    st.markdown(response["output"])

                # Persist assistant response to session history
                st.session_state.messages.append({"role": "ai", "content": response["output"]})

            # Exception handling for runtime SQL execution and API errors
            except Exception as e:
                error_str = str(e).lower()

                # Handle API quota and rate limit errors (HTTP 429)
                if "429" in error_str or "resource" in error_str:
                    st.error("⏳ API Quota Exceeded. Please wait a moment or check your Google Cloud plan.", icon="🛑")

                # Handle invalid API key errors
                elif "api_key" in error_str or "api key not valid" in error_str:
                    st.error("🔑 Invalid API Key. Please check your Google API Key in the sidebar.", icon="🚫")

                # Handle LLM output parsing errors
                elif "parsing" in error_str:
                    st.error("🧩 Parsing Error. The model response could not be interpreted. Please try again.", icon="😵‍💫")

                # Handle SQL syntax errors or database locking issues
                elif "operationalerror" in error_str:
                    st.error("🛠️ Database Error. The generated SQL query failed to execute.", icon="📉")

                # Handle all other unexpected runtime errors
                else:
                    st.error(f"❌ An error occurred: {str(e)}", icon="🚨")
