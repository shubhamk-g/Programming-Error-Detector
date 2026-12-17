# Code Error Detector & Correction Assistant

An AI-powered programming error detection, explanation, correction, and sandboxed execution web application built with **Python (Flask)**, **AST / compiler diagnostics**, **SQLite**, and a responsive **Dark/Light** dashboard UI.

## Features

- **Multi-Language Syntax-Highlighted Code Editor** (CodeMirror 5 vendored locally) supporting:
  - **Python** (`ast` + scope, indentation, type, runtime-risk, and logical analysis)
  - **C** (`gcc -fsyntax-only -Wall -Wextra` + static bracket/logic analysis)
  - **C++** (`g++ -fsyntax-only -Wall -Wextra` + static bracket/logic analysis)
  - **Java** (`javac -Xlint:all` + static bracket/logic analysis)
  - **JavaScript** (`Esprima` ESTree AST + scope, `const` reassignment, missing semicolons, and function checks)
- **Comprehensive Error Detection**:
  - Syntax Errors, Logical Errors, Runtime Errors, Undefined Variables, Missing Semicolons, Incorrect Indentation, Type Errors, Missing Brackets, and Incorrect Function Usage.
- **Beginner-Friendly Explanations**:
  - Displays Error Name, Error Type, clickable Line Number, Technical Description, Why It Occurred, and Meaning in Simple English.
- **Correction Suggestions & Diff View**:
  - Generates corrected code, highlights removed (red) and added (green) lines, explains what changed and why, and supports one-click **Copy Code** and **Apply to Editor**.
  - Supports optional **Gemini** or **OpenAI** API enhancement via environment variables, plus a built-in deterministic AST-driven fallback engine that works completely offline.
- **Secure Sandboxed Code Execution**:
  - Never runs user code on the Flask server process.
  - Runs code in isolated temporary directories and child subprocesses with stripped environment variables, output caps, wall-clock timeouts, Windows Job Object process/memory limits, and an embedded Duktape sandbox for JavaScript.
  - Separates Program Output (`stdout`) and Execution Errors (`stderr` / compile errors).
- **SQLite Analysis History & Dark/Light Theme**:
  - Saves recent analyses in `db/codefix_history.db` so students can reload previous debugging sessions.

## Prerequisites

- **Python 3.10+**
- Optional system compilers for C, C++, and Java analysis & execution:
  - `gcc` and `g++` (e.g., MinGW / GCC) on `PATH`
  - `javac` and `java` (JDK) on `PATH`
- JavaScript parsing and sandboxed execution are built in via `esprima` and `dukpy` (no separate Node.js installation required).

## Setup Instructions

1. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **(Optional) Configure AI API Keys**:
   Copy `.env.example` to `.env` and set either `GEMINI_API_KEY` or `OPENAI_API_KEY`:
   ```bash
   copy .env.example .env
   ```
   > **Note:** Never commit `.env` or hardcode API keys in source files. If no API key is set, the application automatically runs using its built-in AST, compiler, and deterministic correction engine.

3. **Run the application**:
   ```bash
   python app.py
   ```
   Open your browser to **http://127.0.0.1:5000**

## Running Tests

```bash
pytest -v
```

## Project Structure

```text
CodeFix-AI/
├── app.py                  # Flask server & REST API endpoints
├── config.py               # Environment variable configuration
├── analyzer/               # Multi-language AST, compiler & AI correction engine
├── sandbox/                # Isolated subprocess & Windows Job Object code runner
├── db/                     # SQLite analysis history storage
├── templates/              # Jinja2 HTML pages (Home & About Project)
├── static/                 # CSS themes, JS controller, vendored CodeMirror assets
└── tests/                  # Automated pytest suite
```
