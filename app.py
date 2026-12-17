"""Flask web application for Code Error Detector & Correction Assistant."""

import shutil
import sys
from flask import Flask, jsonify, render_template, request
from flask_cors import CORS
from config import Config
from analyzer import analyze_code
from analyzer.samples import SAMPLES
from sandbox import execute_code
from db import (
    init_db,
    save_analysis,
    list_history,
    get_history_entry,
    delete_history_entry,
    clear_history,
)


def create_app(test_config: dict | None = None) -> Flask:
    """Create and configure the Flask application instance."""
    app = Flask(__name__)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)

    CORS(app)
    db_path = app.config.get("DATABASE_PATH", Config.DATABASE_PATH)
    init_db(db_path)

    @app.route("/")
    def index():
        return render_template("index.html", active_page="home")

    @app.route("/about")
    def about():
        return render_template("about.html", active_page="about")

    @app.route("/api/health", methods=["GET"])
    def health():
        ai_mode = (
            f"Gemini ({Config.GEMINI_MODEL})"
            if Config.GEMINI_API_KEY
            else (
                f"OpenAI ({Config.OPENAI_MODEL})"
                if Config.OPENAI_API_KEY
                else "Local AST & Compiler Engine"
            )
        )
        return jsonify(
            {
                "status": "ok",
                "ai_mode": ai_mode,
                "external_ai_configured": bool(Config.GEMINI_API_KEY or Config.OPENAI_API_KEY),
                "runtimes": {
                    "python": sys.version.split()[0],
                    "c": bool(shutil.which("gcc")),
                    "cpp": bool(shutil.which("g++")),
                    "java": bool(shutil.which("javac") and shutil.which("java")),
                    "javascript": True,  # Embedded Duktape + Esprima
                },
            }
        )

    @app.route("/api/samples", methods=["GET"])
    def samples():
        return jsonify({"samples": SAMPLES})

    @app.route("/api/analyze", methods=["POST"])
    def api_analyze():
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify({"error": "Invalid JSON payload. Expected {code, language}."}), 400

        code = data.get("code")
        language = data.get("language")

        if not isinstance(code, str) or not code.strip():
            return jsonify({"error": "Please enter or paste some source code before analyzing."}), 400
        if not isinstance(language, str) or not language.strip():
            return jsonify({"error": "Please select a programming language."}), 400

        try:
            result = analyze_code(code, language)
            payload = result.to_dict()
            history_id = save_analysis(result.language, code, payload, db_path=db_path)
            payload["history_id"] = history_id
            return jsonify(payload), 200
        except ValueError as exc:
            return jsonify({"error": str(exc)}), 400
        except Exception as exc:
            return jsonify({"error": f"Analysis failed unexpectedly: {str(exc)}"}), 500

    @app.route("/api/run", methods=["POST"])
    def api_run():
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify({"error": "Invalid JSON payload. Expected {code, language}."}), 400

        code = data.get("code")
        language = data.get("language")
        stdin_data = data.get("stdin", "")

        if not isinstance(code, str) or not code.strip():
            return jsonify({"error": "Please enter source code before running."}), 400
        if not isinstance(language, str) or not language.strip():
            return jsonify({"error": "Please select a programming language."}), 400
        if not isinstance(stdin_data, str):
            stdin_data = ""

        try:
            run_result = execute_code(code, language, stdin_data=stdin_data)
            return jsonify(run_result), 200
        except ValueError as exc:
            return jsonify({"error": str(exc)}), 400
        except Exception as exc:
            return jsonify({"error": f"Execution failed unexpectedly: {str(exc)}"}), 500

    @app.route("/api/history", methods=["GET", "DELETE"])
    def api_history():
        if request.method == "DELETE":
            clear_history(db_path=db_path)
            return jsonify({"cleared": True}), 200
        items = list_history(limit=25, db_path=db_path)
        return jsonify({"history": items}), 200

    @app.route("/api/history/<int:entry_id>", methods=["GET", "DELETE"])
    def api_history_item(entry_id: int):
        if request.method == "DELETE":
            deleted = delete_history_entry(entry_id, db_path=db_path)
            if not deleted:
                return jsonify({"error": "History entry not found."}), 404
            return jsonify({"deleted": True}), 200

        item = get_history_entry(entry_id, db_path=db_path)
        if not item:
            return jsonify({"error": "History entry not found."}), 404
        return jsonify(item), 200

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host=Config.HOST, port=Config.PORT, debug=Config.DEBUG)
