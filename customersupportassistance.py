import os
import streamlit as st
from dotenv import load_dotenv
from groq import Groq, GroqError

load_dotenv()

MODEL = "openai/gpt-oss-120b"

SYSTEM_PROMPT = """
You are a friendly and professional customer support assistant.
Help customers with orders, delivery, returns, refunds and products.
You cannot access live order systems or customer accounts.
Never invent order details, delivery dates or company policies.
Explain how customers can contact official support when needed.
Never ask for passwords, card details or security codes.
Keep answers clear, concise and helpful.
"""

FAQS = {
    "Track Order": "How can I track my order?",
    "Delivery": "My delivery is late. What should I do?",
    "Returns": "How can I return a product?",
    "Refunds": "When will I receive my refund?",
}


def get_reply(prompt, history, client):
    if not client:
        return "AI service is unavailable. Please check your retailer's official website for order, delivery, return or refund information."

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages.extend(history[-10:])
    messages.append({"role": "user", "content": prompt})

    try:
        response = client.chat.completions.create(
            model=MODEL, messages=messages, temperature=0.4, max_tokens=500
        )
        return response.choices[0].message.content or "Please try again."
    except GroqError:
        return (
            "Sorry, the AI service is temporarily unavailable. Please try again later."
        )


def main():
    st.set_page_config(
        page_title="Customer Support Assistant", page_icon="💬", layout="centered"
    )

    st.title("💬 Customer Support Assistant")
    st.write("Ask me about orders, delivery, returns, refunds and products.")

    api_key = os.getenv("GROQ_API_KEY", "").strip()
    client = Groq(api_key=api_key) if api_key else None

    if "messages" not in st.session_state:
        st.session_state.messages = []

    with st.sidebar:
        st.header("Customer Support")

        if client:
            st.success("AI Assistant Connected")
        else:
            st.warning("Add GROQ_API_KEY to enable AI.")

        st.subheader("Quick Questions")

        for label, question in FAQS.items():
            if st.button(label, use_container_width=True):
                st.session_state.pending_prompt = question

        if st.button("Clear Conversation"):
            st.session_state.messages = []
            st.session_state.pop("pending_prompt", None)
            st.rerun()

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    prompt = st.chat_input("How can I help you?")

    if not prompt:
        prompt = st.session_state.pop("pending_prompt", None)

    if prompt:
        st.session_state.messages.append({"role": "user", "content": prompt})

        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                reply = get_reply(prompt, st.session_state.messages[:-1], client)
                st.markdown(reply)

        st.session_state.messages.append({"role": "assistant", "content": reply})


if __name__ == "__main__":
    main()
