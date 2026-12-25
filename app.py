"""Streamlit screen for the Medical Report Analyzer."""

import hashlib
import textwrap

import streamlit as st
from pydantic import ValidationError

from analyzer import (
    MODEL,
    Report,
    add_flags,
    chat_about_report,
    explain,
    extract,
    read_report,
)


def friendly_model_error(error: Exception) -> str:
    """Turn a connection, model, or bad-output error into a clear next step."""
    if isinstance(error, (ValidationError, ValueError)):
        return "The model output could not be read. Please check the file and try again."
    message = str(error).lower()
    if "not found" in message or "404" in message:
        return f"Model '{MODEL}' is not downloaded yet. Run: ollama pull {MODEL}"
    if "connect" in message or "refused" in message:
        return "Ollama is not running. Start Ollama and try again."
    return f"Could not reach the model: {error}"


def wrap_plain_text(text: str, width: int = 88) -> str:
    """Wrap long lines so st.text displays paragraphs without horizontal scrolling."""
    wrapped_lines = []
    for line in text.splitlines():
        if not line.strip():
            wrapped_lines.append("")
        elif line.lstrip().startswith("- "):
            wrapped_lines.append(textwrap.fill(line, width=width, subsequent_indent="  "))
        else:
            wrapped_lines.append(textwrap.fill(line, width=width))
    return "\n".join(wrapped_lines)


def show_analysis(report: Report, rows: list[dict[str, str]], explanation: str) -> None:
    """Display the flagged results table and doctor-style plain-language summary."""
    st.subheader("Results")
    # Use st.text so model output is never rendered as HTML or Markdown.
    st.text(f"Report type: {report.report_type}")
    st.dataframe(rows, width="stretch")
    st.subheader("Doctor-style explanation")
    st.text(wrap_plain_text(explanation))


def clear_session_report() -> None:
    """Remove saved report analysis and chat history from memory."""
    for key in ("file_key", "report", "rows", "explanation", "chat_history"):
        st.session_state.pop(key, None)


def show_report_chat(report: Report, rows: list[dict[str, str]]) -> None:
    """Show a follow-up chat so the user can ask questions or push back."""
    st.subheader("Ask follow-up questions")
    st.caption("Discuss, question, or push back on the report. Chat stays in memory only.")
    history = st.session_state.setdefault("chat_history", [])
    for turn in history:
        with st.chat_message(turn["role"]):
            st.text(wrap_plain_text(turn["content"]))
    question = st.chat_input("Ask a question or challenge a point about this report...")
    if not question:
        return
    history.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.text(wrap_plain_text(question))
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                reply = chat_about_report(report, rows, history)
            except Exception as error:
                history.pop()
                st.error(friendly_model_error(error))
                return
            st.text(wrap_plain_text(reply))
    history.append({"role": "assistant", "content": reply})


def run_analysis(filename: str, data: bytes) -> None:
    """Read (with vision OCR if needed), flag, and explain a report in memory."""
    with st.spinner("Reading, checking values, and preparing your explanation..."):
        try:
            report_text = read_report(filename, data)
        except ValueError as error:
            st.error(str(error))
            return
        except Exception as error:
            st.error(friendly_model_error(error))
            return
        try:
            report = extract(report_text)
            if not report.results:
                st.warning("No lab test results were found. Please check the file.")
                return
            rows = add_flags(report)
            explanation = explain(report, rows)
        except Exception as error:
            st.error(friendly_model_error(error))
            return
        st.session_state["report"] = report
        st.session_state["rows"] = rows
        st.session_state["explanation"] = explanation
        st.session_state["chat_history"] = []


def show_uploaded_report() -> None:
    """Show the file uploader, Analyze button, results, and follow-up chat."""
    uploaded_file = st.file_uploader(
        "Upload a blood test report (PDF, TXT, PNG, or JPG)",
        type=["pdf", "txt", "png", "jpg", "jpeg"],
    )
    if uploaded_file is None:
        clear_session_report()
        return
    data = uploaded_file.getvalue()
    # Fingerprint the uploaded bytes so switching files resets old chat history.
    file_key = (uploaded_file.name, hashlib.sha256(data).hexdigest())
    if st.session_state.get("file_key") != file_key:
        clear_session_report()
        st.session_state["file_key"] = file_key
    if st.button("Analyze report"):
        # Run read_report inside the button so vision OCR never re-runs on chat messages.
        run_analysis(uploaded_file.name, data)
    if "report" in st.session_state:
        show_analysis(
            st.session_state["report"],
            st.session_state["rows"],
            st.session_state["explanation"],
        )
        show_report_chat(st.session_state["report"], st.session_state["rows"])


def main() -> None:
    """Render the Streamlit app screen."""
    st.title("Medical Report Analyzer")
    st.warning("Educational project only. This is not a diagnosis.")
    show_uploaded_report()


if __name__ == "__main__":
    main()
