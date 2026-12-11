# 📊 InsightSQL (ReAct Agent Engine)

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-1C3C3C?logo=langchain&logoColor=white)
![Google Gemini](https://img.shields.io/badge/Gemini%203.5%20Flash-8E75B2?logo=google&logoColor=white)
![SQLite](https://img.shields.io/badge/Database-SQLite-003B57?logo=sqlite&logoColor=white)
![Status](https://img.shields.io/badge/Status-Active-success)
[![Live Demo](https://img.shields.io/badge/Live%20Demo-Streamlit-FF4B4B?logo=streamlit&logoColor=white)](https://insightsql-react-engine.streamlit.app/)

## 📌 Overview
**InsightSQL** is an advanced AI Data Assistant powered by Google's **Gemini 3.5 Flash** and built on the **ReAct (Reasoning + Acting)** architecture.

It connects to a SQLite database, lets the user ask questions in natural language, and answers them from the real data. Instead of guessing, the agent works in a loop: it thinks about what it needs, uses a database tool, reads the result, and repeats until it can write the final answer. The answer is written in the language that the user selects in the sidebar, English or Indonesian, whatever the language of the question.

SQL (Structured Query Language) is the language that databases understand. Normally, getting an answer out of a database means knowing the names of the tables and columns and writing a query in exactly the right syntax. InsightSQL puts an **AI agent** between the user and the database. An agent is a language model that can use tools. Here the tools let it look at the database, run queries, and read the results, and the model decides which tool to use at each step.

This is the **ReAct Agent Engine** version of the project, the upgrade of the Basic SQL Agent ([InsightSQL-Simple](https://github.com/viochris/InsightSQL-Simple)). Compared with the basic version, it builds the agent itself with `create_react_agent` and a custom prompt, it **remembers the conversation** through a summary memory, it enforces the **answer language** with a prompt rule, and it has two separate reset buttons.

> 🔗 **Try it live:** [InsightSQL ReAct Agent Engine on Streamlit Cloud](https://insightsql-react-engine.streamlit.app/). You will need your own Google Gemini API key.

### ✨ At a Glance
* 💬 **Ask in plain language.** Type a question about your data, and the agent writes and runs the SQL for you.
* 🧠 **Remembers the conversation.** A summary memory lets you ask follow-up questions such as *"What about the average price for that category?"*.
* 🌐 **Choose the answer language.** Pick English or Indonesian in the sidebar. The prompt tells the agent to answer in that language even when the question is in the other one.
* 👀 **See the work.** Every tool call of the agent appears live as a card under the question.
* 🧹 **Two reset modes.** Clear only the screen, or wipe the whole system.
* 🔒 **Read-only database.** The database is opened in SQLite's read-only mode, so the agent cannot change your data.
* 🗄️ **SQLite ready.** The demo connects to a SQLite file named `dresses.db`, and you can point it at your own SQLite database.

---

## ✨ Key Features

### 🧠 ReAct Agent Engine
The agent is created with LangChain's `create_react_agent` and run by an `AgentExecutor`. ReAct is a text-based loop in which the model writes its reasoning and its next action as text, the app runs the action, and the result is given back to the model:
1.  **Thought:** The model decides what it needs to know and which tool to use.
2.  **Action:** The model names a tool and its input, for example a SQL query for `sql_db_query`.
3.  **Observation:** The tool runs and its result is given back to the model.
4.  **Final Answer:** When the model has enough information, it writes the answer in the selected language.

The agent gets the tools of LangChain's `SQLDatabaseToolkit`: `sql_db_list_tables`, `sql_db_schema`, `sql_db_query`, and `sql_db_query_checker`. The schema tool returns the definition of a table together with a few sample rows (3 by default). By default, LangChain's `AgentExecutor` stops an agent after 15 steps for one question.

**The prompt.** The app downloads the public ReAct chat prompt `hwchase17/react-chat` from LangChain Hub and puts its own instructions in front of it. The instructions say that the agent is an expert data and SQL analyst and set eight rules:
* Always start by listing the tables with `sql_db_list_tables`.
* Then read the schema of the relevant table with `sql_db_schema`.
* Write a syntactically correct SQL query.
* Run it with `sql_db_query`.
* If an error appears, check the query and try again.
* Do not run statements that change data (INSERT, UPDATE, DELETE).
* End with `Final Answer:` in the selected language, with context and reasoning and not only numbers.
* Even for casual chat without any tool, such as a greeting, answer in the selected language.

The model is `gemini-3.5-flash` with a temperature of `0.3`. Temperature controls how much randomness the model uses when it writes, and a low value keeps the generated SQL consistent.

### 🧬 Persistent Conversation Memory
* **Summary memory:** The agent uses LangChain's `ConversationSummaryMemory`. After each exchange, the model writes a short summary of the conversation so far, and this summary is given to the agent in the next question. Follow-up questions can therefore refer to earlier answers.
* **Cost of memory:** Writing the summary is one more model call after each answer, so each question uses a little more time and API quota.
* **Lives in the session:** The memory is kept in Streamlit session state, so it lasts as long as the browser tab and is lost on refresh.
* **Clear Screen Only keeps it:** The memory survives the "Clear Screen Only" button, the language change, and the screen being cleared. It is wiped by "Full System Reset" and by changing the API key.

### 🌐 Multilingual Intelligence
* **Language selector:** A drop-down in the sidebar offers **English** (default) and **Indonesian**.
* **Strict language rule:** The prompt contains a dedicated rule, filled in with the selected language. It tells the agent to ignore the language of the question for the final answer. For example, a question in Indonesian is answered in English while English is selected, and the other way around. The rule also covers greetings.
* **Live switching:** Changing the language removes the agent and builds it again with the new setting. The chat, the memory, and the database connection stay in place, so there is no need to connect again. The next answer uses the new language.
* **Instruction-based:** The rule is part of the prompt. It guides the model and is not a technical filter.

### 🛠️ Professional Control & State Management
* **Dual Reset Modes:**
    * `🧹 Clear Screen Only`: Clears the chat on the screen and **keeps the memory** of the agent, so the AI still remembers the earlier discussion.
    * `🔄 Full System Reset`: Clears the chat, wipes the memory, and removes the model, the database toolkit, and the agent. The API key stays in its field, so the model is created again automatically, but **Connect to Database** must be clicked again.
* **API Key Protection:** Entering a different API key does the same wipe as a full reset, so everything is created again with the new key.
* **Singleton Pattern:** The model, the toolkit, the memory, and the agent are created once per session and reused.
* **Read-Only Connection:** The connection address `sqlite:///file:dresses.db?mode=ro&uri=true` opens the database in read-only mode. Together with the prompt rule, this means that statements that change data are refused by SQLite itself. Before connecting, the app also checks that the database file exists, so a wrong filename produces a clear message and not an empty database.

### 👁️ Transparent Reasoning (Glass Box AI)
* **Streamlit Callback Handler:** The UI shows each tool call of the agent as a card while it works.
* **What a card shows:** The title of a card is the tool name followed by the start of the tool input, for example `sql_db_schema: dresses` or `sql_db_query: SELECT Style, AVG(Rating) AS Average_Rating, SUM(Recommendat...`. The table list tool needs no input, so its title ends right after the name. The input in a title is cut after 60 characters and ends with "...". Opening a card shows the result that the tool returned.
* **"Complete!" cards:** LangChain uses the label "Complete!" for a reasoning step that is closed without a tool call of its own. The screenshots show these cards between the tool cards and after the last one, right before the answer.
* **What the screen does not show:** The written reasoning text of the model (the Thought lines) is not shown on the screen. The agent is created with `verbose=True`, so the full text, including the complete SQL, is printed in the terminal where Streamlit runs.
* **Visual Feedback:** Interactive toast notifications (`st.toast`), which are small pop-up messages, and status icons keep you informed about connection states and errors.

### 🛡️ Robust Error Handling
Errors are caught in three places, and each shows a friendly message instead of a crash:
* **While connecting to the database:** a missing database file (checked first, with the message "dresses.db was not found in the project folder"), an invalid database address, an operational error such as an unreadable file, or any other connection failure.
* **While creating the agent:** an exceeded API quota, an invalid API key, a network problem while downloading the prompt from LangChain Hub, a toolkit or database path problem, or any other failure, which is shown together with its technical details.
* **While answering a question:** an exceeded API quota, an invalid API key, a parsing error, a database error, or any other error, which is shown together with its technical details.
* **How errors are recognized:** The app looks for key words in the error message (for example "429", "api_key", "hub", or "parsing"). An error whose message does not contain one of these words is shown with its technical details.
* **Self-correction:** If a SQL query fails, the error text goes back to the agent as an observation, and the prompt tells it to check the query and try again. If the model writes text in a format that the agent cannot read, `handle_parsing_errors=True` sends a correction message to the model instead of stopping, so the model can retry. Both retries are limited by the 15-step limit.
* **Guard Messages:** If the API key is missing, the database is not connected, or the agent is not ready, the app tells the user what to do instead of failing silently.
* **Security:** The API key is typed into a masked password field and is kept only in the session state of the browser tab.

### 📖 Built-in Help
A collapsible **"📚 How To Use"** panel with four steps and a pro tip about switching the language, and an **"❓ FAQ (Frequently Asked Questions)"** panel with five questions sit in the sidebar, above a footer with the author name and LinkedIn and email links.

---

## 🎯 Context & Problem Statement

InsightSQL is built around a common situation: the answer a person needs is sitting in a database, but getting it out requires skills that many people do not have. The Basic SQL Agent solved the first step of this. The ReAct Agent Engine goes further, and each point below describes a friction point that it is designed around.

### 🗄️ The Problems
1. **Querying a database requires knowing SQL.** A manager, an analyst, or a student who only wants to know "which style has the best rating" must either learn SQL or ask someone else.
2. **A one-shot answer does not allow a conversation.** Real analysis comes in steps: a question, a follow-up, a refinement. An agent that forgets each question cannot take part in that.
3. **An AI answer alone is hard to trust.** A fluent sentence does not show which data it came from or how the numbers were produced.
4. **Generated queries and replies can go wrong.** A language model can write SQL with a wrong column name, or reply in a format that the agent cannot read, and a tool that stops at the first problem is frustrating to use.
5. **The answer should come in the reader's language.** The person who asks, the person who reads the answer, and the language of the data are not always the same.

### 💡 The Solution
1. 💬 **Addressing the SQL barrier.** The user types a question in natural language, and the agent translates it into SQL, runs it, and reports the result with context.
2. 🧬 **Addressing the lack of conversation.** A summary memory keeps the gist of the earlier discussion, so follow-up questions work.
3. 👀 **Addressing trust.** Every tool call is shown as a card, and the full reasoning is printed in the terminal.
4. 🔁 **Addressing failures.** SQL errors and unreadable replies go back to the model, which can correct itself.
5. 🌐 **Addressing the language.** A language selector and a strict prompt rule control the language of the final answer.

### 🧩 Problem, Solution, and Where It Lives in the Code

| Problem | How InsightSQL addresses it | Where to find it |
| :--- | :--- | :--- |
| SQL knowledge is required | Natural language to SQL with a ReAct agent | Agent creation (section 4) and chat execution (section 5) in `app.py` |
| No conversation | `ConversationSummaryMemory` given to the `AgentExecutor` | Section 4 in `app.py`, memory state in `function.py` |
| Hard-to-trust answers | Live tool cards and `verbose=True` terminal output | Chat execution (section 5) in `app.py` |
| Failed queries and replies | Retry through observations and `handle_parsing_errors=True` | Prompt rules and `AgentExecutor` in section 4 of `app.py` |
| Language | Language selector with a strict prompt rule | Sidebar (section 2) and prompt (section 4) in `app.py`, `change_on_lan` in `function.py` |

### 🧭 Why This App Was Built
The goal is to make the agent's work visible and its behavior controllable. The user can see the steps, continue a conversation, and choose the language of the answer. It is the next step after the Basic SQL Agent, which is kept as a smaller and easier starting point.

### 🔀 Basic Agent vs. ReAct Engine

| Topic | Basic SQL Agent ([InsightSQL-Simple](https://github.com/viochris/InsightSQL-Simple)) | ReAct Agent Engine (this project) |
| :--- | :--- | :--- |
| Agent creation | `create_sql_agent` with LangChain's default SQL prompt | `create_react_agent` and `AgentExecutor` with a custom prompt on top of `hwchase17/react-chat` |
| Memory | None, every question is new | `ConversationSummaryMemory` |
| Answer language | The language of the question | The language chosen in the sidebar |
| Reset buttons | One, for the chat | Two: Clear Screen Only and Full System Reset |
| Unreadable model reply | The run stops with an error | The error is sent back to the model for a retry |
| Needs internet at agent creation | No, besides the model itself | Yes, to download the prompt from LangChain Hub |

---

## 🛠️ Tech Stack
* **LLM:** Google Gemini 3.5 Flash (`gemini-3.5-flash`, `temperature=0.3`, via `ChatGoogleGenerativeAI`).
* **Framework:** Streamlit.
* **Orchestration:** LangChain (`create_react_agent`, `AgentExecutor`, `SQLDatabaseToolkit`).
* **Memory:** `ConversationSummaryMemory`.
* **Prompt source:** LangChain Hub through the LangSmith client (`hwchase17/react-chat`).
* **Database:** SQLite via SQLAlchemy.

### 🧩 Component Roles

| Layer | Tool | Role |
| :--- | :--- | :--- |
| **Frontend & state** | Streamlit (`st.session_state`, sidebar, chat UI, expanders, toasts) | Page layout, API key and language inputs, buttons, chat display, and the in-session storage for messages, the model, the toolkit, the memory, and the agent |
| **LLM** | `ChatGoogleGenerativeAI` with `gemini-3.5-flash` | Writes the reasoning steps, the SQL queries, the memory summaries, and the final answer |
| **Database access** | `SQLDatabase` over SQLAlchemy, with SQLite | Checks that `dresses.db` exists, opens it in read-only mode, reads its structure, and runs queries |
| **Toolkit** | `SQLDatabaseToolkit` | Provides the tools: list tables, read schema, run a query, and check a query |
| **Prompt** | LangSmith `Client().pull_prompt` and a custom prefix | Downloads the base ReAct chat prompt and puts the analyst rules and the language rule in front of it |
| **Agent** | `create_react_agent` and `AgentExecutor` | Runs the thought, action, observation loop with memory and parsing error recovery |
| **Memory** | `ConversationSummaryMemory` | Keeps a running summary of the conversation for follow-up questions |
| **Live reasoning view** | `StreamlitCallbackHandler` | Shows the agent's tool calls as cards in the chat |
| **Helpers** | `function.py` | Session state setup and the callbacks for the two resets, the API key change, and the language change |

---

## 🚀 How It Works
1.  **Setup:** The user enters a Google Gemini API Key and selects the answer language.
2.  **Connect:** The user clicks **Connect to Database**. The app opens the SQLite file and builds the toolkit, and then the memory and the agent.
3.  **Ask:** The user types a question in the chat box.
4.  **Think and Act:** The agent lists the tables, reads the schema, writes a SQL query, and runs it.
5.  **Answer:** The agent writes the answer in the selected language, the tool cards stay visible above it, and the memory is updated.

### 🔎 The Workflow in Detail
**Preparing the system**
1.  **Model.** As soon as an API key is entered, the app creates the `gemini-3.5-flash` model once and shows a toast that the AI engine is ready. Until a key exists, a warning asks for it.
2.  **Connection.** When the user clicks **Connect to Database**, the app first checks that `dresses.db` exists, then opens it in read-only mode and builds the `SQLDatabaseToolkit`. A toast confirms the connection. If the system is already connected, a toast says so. If the key is missing, a toast asks for it.
3.  **Memory.** Once the model exists, the app creates the summary memory once.
4.  **Agent.** Once both the model and the toolkit exist, the app takes the tools from the toolkit, downloads the base prompt from LangChain Hub, puts the analyst rules and the selected language in front of it, and creates the ReAct agent with the memory and `handle_parsing_errors=True`.

**Answering a question**
1.  **Guards.** If the model or the toolkit is missing, the app shows a warning and stops.
2.  **Exploring.** The agent calls `sql_db_list_tables` and then `sql_db_schema` for the relevant table.
3.  **Querying.** The agent writes a SQL query and runs it with `sql_db_query`. If the query fails, the error comes back as an observation, and the agent can rewrite the query.
4.  **Answering.** The agent writes `Final Answer:` in the selected language and the app shows it. The tool cards remain visible above the answer.
5.  **Remembering.** The question and the answer are added to the chat on the screen, and the memory writes a new summary of the conversation.

### 🔄 Application Flowchart

```mermaid
flowchart TD
    A["User enters Google API Key and selects the answer language"] --> B["Gemini 3.5 Flash model and summary memory are created"]
    B --> C["Click Connect to Database"]
    C --> D["Check that dresses.db exists, open it read-only, and build the SQL toolkit"]
    D --> E["Download react-chat prompt, add analyst rules and language rule"]
    E --> F["Create ReAct agent with memory and parsing error recovery"]
    F --> G["User asks a question in the chat"]
    G --> H["Thought: agent decides the next step"]
    H --> I["Action: list tables, read schema, or run SQL"]
    I --> J["Observation: tool result goes back to the agent"]
    J --> K{"Enough information?"}
    K -- "No" --> H
    K -- "Yes" --> L["Final Answer in the selected language"]
    L --> M["Answer shown with the tool cards, memory summary updated"]
    M --> G
```

### 🧭 Interface Walkthrough
The page uses a centered layout with the sidebar expanded. The browser tab is titled "InsightSQL | Advanced Reasoning" with a bar chart icon, and the page heading reads "📊 InsightSQL: ReAct Agent Engine".

**Sidebar (⚙️ Page Configuration)**
* **🔑 Google API Key:** A password field with a help tooltip. Changing the key wipes the chat, the model, the toolkit, the memory, and the agent.
* **🌐 Language Preference:** A drop-down with English (default) and Indonesian. Changing it rebuilds the agent and keeps the chat, the memory, and the connection.
* **🧹 Clear Screen Only:** Clears the chat on the screen and keeps the memory of the agent.
* **🔄 Full System Reset:** A highlighted (primary) button that wipes the chat, the memory, the model, the toolkit, and the agent.
* **🚀 Connect to Database:** Opens the SQLite file and builds the toolkit and the agent.
* **📚 How To Use:** A four-step guide (API key, language, connect, query) with a pro tip about changing the language during a conversation.
* **❓ FAQ (Frequently Asked Questions):** Answers five questions: whether the agent can modify the database, how to use your own database, why answers take a few seconds, whether data is sent to Google, and what happens when the language changes.
* **Footer:** The author name, a "Powered by Google Gemini" line, and LinkedIn and email links.

**Main area**
* **Heading and introduction:** The title, the tagline "Beyond simple answers. Experience the logic.", and a short description of the ReAct architecture.
* **Warning banners:** While no API key is entered, a warning asks for it. While the database is not connected, a second warning asks the user to click **Connect to Database**.
* **Chat area:** Earlier questions and answers, the chat box "Ask a question about your data...", and, for a new question, the live tool cards followed by the answer.

### 🔁 Session Behavior Worth Knowing
* The chat, the model, the toolkit, the memory, and the agent live in Streamlit session state, which is the temporary memory that Streamlit keeps for one open browser tab. Refreshing the page wipes all of it, and the database must be connected again.
* **Clear Screen Only** removes only the messages on the screen. The memory, the connection, and the agent stay, so a follow-up question still works.
* **Full System Reset** removes the chat, the memory, the toolkit, and the agent. The API key stays in the field, so the model is created again by itself, but the database must be connected again.
* Changing the **API key** has the same effect as a full reset, with the new key.
* Changing the **language** rebuilds only the agent. The chat, the memory, and the connection stay in place.

---

## 📦 Installation & Usage

### 📋 Prerequisites
* **Python** 3.10 or newer. The pinned Streamlit version (1.52.2) requires it.
* **Package Manager** pip
* A **Google Gemini API Key** (subject to the quota limits of your Google account or plan)
* A **SQLite database file** (the demo uses `dresses.db`)
* An internet connection, since the app calls the Gemini API and downloads the prompt template from LangChain Hub

### 🛠️ Setup

1.  **Clone the Repository**
    ```bash
    git clone https://github.com/viochris/InsightSQL-ReAct-Engine.git
    cd InsightSQL-ReAct-Engine
    ```

2.  **Install Dependencies**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Setup Your Database**
    * Place your SQLite file (e.g., `dresses.db`) in the project root folder.
    * **Crucial:** If your file is named differently, open `app.py` and change the filename in the connection setup (`SQLDatabase.from_uri`, around line 198). The filename appears twice, in the existence check and in the connection address:

    ```python
    # Change 'dresses.db' to your actual filename (in both places).
    if not os.path.exists("your_database_name.db"):
        raise FileNotFoundError("your_database_name.db was not found in the project folder.")

    # Keep "mode=ro&uri=true" so that the database is opened read-only.
    db = SQLDatabase.from_uri("sqlite:///file:your_database_name.db?mode=ro&uri=true")
    ```

4.  **Run the Application**
    ```bash
    streamlit run app.py
    ```

> ℹ️ **Note:** `requirements.txt` lists six packages. Five are pinned to exact versions: `streamlit` (1.52.2), `langchain` (0.3.27), `langchain-community` (0.3.30), `langchain-google-genai` (2.1.12), and `sqlalchemy` (2.0.45). The sixth, `langsmith`, has no version pinned, and the app imports it directly to download the prompt template from LangChain Hub. Keep the pinned versions, because the app uses LangChain classes that newer major versions may move or remove. The database path is relative, so start the app from the project folder. `app.py` imports its helpers from `function.py`, so keep both files in the same folder.

> 💡 **Tip:** A virtual environment is recommended to avoid dependency conflicts (`python -m venv venv`, then activate it before running `pip install`).

### 🗂️ Project Structure

```text
InsightSQL-ReAct-Engine/
├── app.py                # Main Streamlit app: UI, model, database connection, memory, ReAct agent, chat
├── function.py           # Helpers: session state, reset, API key and language callbacks
├── requirements.txt      # Python dependencies
├── dresses.db            # Sample SQLite database used by the demo
├── assets/               # Screenshots used in this README
│   ├── home_ui.png
│   ├── used_ui.png
│   ├── question_process_example.png
│   └── answer_example.png
└── README.md
```

### 🚀 Usage Guide

1.  **Configuration (Sidebar):**
    * Enter your **Google Gemini API Key**.
    * Select your **Language Preference** (English/Indonesian).
2.  **Connect:**
    * Click **"🚀 Connect to Database"**.
    * *(Note: The app automatically connects to the database file defined in the code).*
    * Wait for the "✅ Database Connected! System Ready." toast notification.
3.  **Query:**
    * Type your question naturally (e.g., *"Mana baju yang paling mahal?"* or *"Analyze the rating distribution"*).
    * Watch the tool cards that appear under your question. The `sql_db_query` card shows the start of the SQL that was generated, and opening a card shows the result that the tool returned.
    * Ask a follow-up question if you want. The agent remembers the conversation.
4.  **Manage:**
    * Use **"🧹 Clear Screen Only"** to tidy up the chat interface while keeping the memory.
    * Use **"🔄 Full System Reset"** to wipe the memory and the connection, then click **Connect to Database** again.
    * Change the **Language Preference** at any time. No reconnection is needed.

---

## 💡 Best Practices & FAQ

* **What data is in the demo?**
    The demo uses a sample SQLite database named `dresses.db` that holds fashion data about dresses, in a table named `dresses`. The gallery questions use its `Style`, `Rating`, and `Recommendation` columns.

* **Can I use my own database?**
    Yes, as long as it is a SQLite file. Put it in the project folder and change the filename in `app.py` (around line 198, in the connection setup), as described in the setup.

* **Why is the answer in a different language from my question?**
    The agent follows the **Language Preference** setting and not the language of the question. For example, a question in Indonesian is answered in English while English is selected. Change the setting to get answers in Indonesian.

* **Can the agent modify my database?**
    No. The prompt forbids statements that change data, and the app also opens the database in SQLite's read-only mode (`mode=ro` in the connection address). If the model still wrote an `INSERT`, `UPDATE`, `DELETE`, or `DROP` statement, SQLite would refuse it with an "attempt to write a readonly database" error, and the data would stay unchanged. Keep `mode=ro&uri=true` in the address when you switch to your own file.

* **Is my data sent to Google?**
    The model receives the structure of your tables, a few sample rows that the schema tool returns, and the rows returned by the queries that the agent runs. The summary of the conversation is also written by the model. Your whole database is not uploaded, but avoid connecting a database with information that must not leave your control.

* **Does the app need a LangSmith account?**
    No. The app downloads one public prompt (`hwchase17/react-chat`) from LangChain Hub and does not use a LangSmith key. It does need an internet connection when the agent is created.

* **Why does it take a few seconds to respond?**
    One question can need several model calls: the reasoning steps, and one more call to update the memory summary after the answer.

* **Why do I get a "Quota Exceeded" message?**
    The Google Gemini free tier has rate limits, and one question can use several model calls. If it happens, wait a minute and try again.

* **Why is the SQL in the card cut off?**
    A card title shows only the first 60 characters of the tool input. The full query is printed in the terminal where Streamlit runs.

* **Why do I not see the "Thought" text on the screen?**
    The cards show the tool calls and their results. The written reasoning of the model appears only in the terminal.

* **What if the agent never finishes?**
    LangChain stops an agent after 15 steps. In that case, the answer is a short message that the agent stopped because of the iteration or time limit. Make the question more specific and ask again.

---

## 📷 Gallery

This gallery shows the app in four screenshots, from the landing page to an answered analysis question. Each image has a short explanation of what it shows, what it is for, and what is happening in it.

### 1. Landing Interface
![Home UI](assets/home_ui.png)
This is the screen right after the app opens, before an API key is entered. The sidebar shows the **Page Configuration** section with an empty **Google API Key** field, the **Language Preference** drop-down set to English, the **Clear Screen Only** button, the red **Full System Reset** button, the **Connect to Database** button, and the collapsed **How To Use** and **FAQ** panels. The main area shows the title "InsightSQL: ReAct Agent Engine", the tagline "Beyond simple answers. Experience the logic.", and a short description of the ReAct architecture. Two yellow warnings follow. The first asks the user to enter the Google API Key, and the second says that the database is not connected and asks the user to click **Connect to Database**. The chat box already waits at the bottom with the hint "Ask a question about your data...".

### 2. Intelligent SQL Execution
![Active Session](assets/used_ui.png)
This screenshot shows the core experience. The API key is entered (masked) and the language is set to English in the sidebar, above the **Clear Screen Only**, **Full System Reset**, and **Connect to Database** buttons. The user asked the agent to analyze the customer satisfaction gap between the "Casual" and "Sexy" styles and to say which one is the "safer" purchase. Under the question, the tool cards show the agent's steps in order: `sql_db_list_tables`, `sql_db_schema` for the table `dresses`, and `sql_db_query`, whose title shows the start of the generated query, `SELECT LOWER(Style) AS Style, COUNT(*) AS total_dresses, AVG...`, cut off after 60 characters. "Complete!" cards appear between and after the tool cards. The start of the answer is visible below them, and the chat box waits at the bottom.

### 3. Transparent Reasoning & Logic
*The tool cards let the user inspect what the agent did. Below is an example of one question and the insight that the AI wrote from the result.*

#### Step 1: Query & Process
![Query & Process](assets/question_process_example.png)
This screenshot shows the user's question together with the cards of the agent: `sql_db_list_tables`, `sql_db_schema: dresses`, and `sql_db_query` with the beginning of the query, `SELECT Style, AVG(Rating) AS Average_Rating, SUM(Recommendat...`, separated by "Complete!" cards. It shows which tools were used and in which order. Opening a card shows the result that the tool returned. This screenshot and the previous one come from two separate runs of the same question, so the agent wrote a different query each time. The model can choose a different query on each run, and the conclusion should still be supported by the data.

<br>

#### Step 2: The Answer (Insight)
![AI Answer](assets/answer_example.png)
This screenshot shows the full answer to the same question, written in English like the selected language. The agent concludes that the "Casual" style is the safer purchase. It supports this with two points: an average rating of about 3.58 against about 3.38 for "Sexy", and 89 positive recommendations against 28. It closes with a short conclusion that explains why the combination makes "Casual" the more reliable choice. The reasoning in the last sentence is the model's own interpretation of the numbers and is not a fact that was read from the database.

---

## ⚠️ System Limitations

### 🏗️ Architectural Limitations
* **Session volatility.** The chat, the model, the toolkit, the memory, and the agent live in memory (Streamlit session state). Refreshing the browser clears them, and the database must be connected again.
* **Summary memory is lossy.** The memory keeps a summary written by the model and not the exact earlier messages, so small details of earlier answers can be lost. Each summary is also one more model call.
* **Agent overhead.** The agent can take several reasoning steps and several model calls for one question, which makes answers slower and uses more API quota than a single direct query.
* **Step limit.** LangChain stops an agent after 15 steps. A question that needs more than that ends with a short "stopped" message instead of an answer.
* **Needs LangChain Hub.** The base prompt is downloaded when the agent is created. Without an internet connection, the agent cannot be built, and the app shows a network error message.
* **Text-based ReAct format.** The agent depends on the model writing in a fixed text format. Parsing errors are sent back to the model for a retry, but a model that keeps breaking the format can use up the step limit.
* **The reasoning text is not on the screen.** The screen shows tool cards. The written Thought lines and the full SQL appear only in the terminal where Streamlit runs, and a card title shows only the first 60 characters of the tool input.
* **No row limit in the prompt.** The prompt does not set a maximum number of rows for a query, so a query that returns many rows sends many rows to the model. Ask for a specific number of rows when the table is large.
* **Read-only by design.** The database is opened in read-only mode, so the agent can read data but can never change it or save anything into it. If you remove `mode=ro&uri=true` from the connection address, only the prompt instruction protects your data.
* **Database format and location.** The app is currently optimized for **SQLite (`.db`)** files only. The database file must reside in the same directory from which the app is started, because the path is relative. If the file is missing, the app shows "Connection Failed: dresses.db was not found in the project folder." No empty database is created.
* **Fixed settings.** The model name, the temperature, the prompt, and the database filename are set in the code and cannot be changed from the interface.
* **Pinned LangChain version.** `ConversationSummaryMemory` and the agent classes used here are older LangChain interfaces. They work with the pinned versions, but newer major versions may change or remove them.
* **Bring your own API key.** The app depends on the user's own Gemini key and its quota. Table definitions, sample rows, query results, and conversation summaries are sent to Google's API.
* **No streaming of the final answer.** The tool cards appear live, but the final answer is displayed when the agent finishes.

### 🔬 Model & Domain Limitations
* **Answers are not guaranteed to be correct.** A generated query can run successfully and still answer a slightly different question than the one you meant. Check important results against the data, and read the tool cards to see which query was used.
* **Explanations are interpretations.** When the agent explains why a result happened, as in the gallery example, that explanation comes from the model's general reasoning and is not stored in the database.
* **Language enforcement is instruction-based.** The language rule is part of the prompt. It guides the model, and it is not a technical filter.
* **Vague questions can be misread.** If a question does not name the right column or value, the agent has to guess which ones are meant.

---

## 🚀 Future Work
* **Show the full SQL query.** Display the complete generated query and the written reasoning in the interface, not only in the terminal.
* **Database selection.** Let users upload a SQLite file or type its name in the interface instead of editing the code.
* **Row limit rule.** Add a maximum number of rows to the prompt so that large tables do not flood the model.
* **Local prompt copy.** Store the base prompt in the project so that the agent can be built without an internet connection to LangChain Hub.
* **Newer memory.** Move the memory to a current LangChain approach when the pinned versions are updated.
* **Model and temperature settings.** Let users choose the model and the temperature from the sidebar.
* **Chat export.** Let users download the conversation and the generated queries.
* **Streaming answers.** Show the final answer as it is written, which makes long answers feel faster.

---
**Author:** [Silvio Christian, Joe](https://www.linkedin.com/in/silvio-christian-joe)
*"Beyond simple answers. Experience the logic."*
