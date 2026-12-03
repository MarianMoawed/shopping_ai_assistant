import base64
import os

import streamlit as st
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="ShopWise AI", page_icon="🛍️", layout="centered")
st.title("ShopWise AI")
st.caption("Tell me what you're looking for, and I'll help you find it.")

if not os.getenv("OPEN_ROUTER_API_KEY"):
    st.error("Set OPEN_ROUTER_API_KEY in your .env file to start chatting.")
    st.stop()

if "messages" not in st.session_state:
    st.session_state.messages = []
if "composer_id" not in st.session_state:
    st.session_state.composer_id = 0

if st.sidebar.button("Clear conversation"):
    st.session_state.messages = []
    st.session_state.composer_id += 1
    st.rerun()

uploaded_image = st.sidebar.file_uploader(
    "Add a product image (optional)",
    type=["jpg", "jpeg", "png", "webp"],
    key=f"image_upload_{st.session_state.composer_id}",
)
if uploaded_image:
    st.sidebar.image(uploaded_image, caption=uploaded_image.name)

if not st.session_state.messages:
    st.info("Try asking for a product by name, category, budget, or rating.")

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        if image := message.get("image"):
            st.image(image, caption=message["image_name"], width=360)
        st.write(message["content"])

prompt = st.text_area(
    "Message",
    placeholder="Describe what you're shopping for, or ask about the image.",
    key=f"message_input_{st.session_state.composer_id}",
)

if st.button(
    "Send",
    type="primary",
    disabled=not prompt.strip() and uploaded_image is None,
):
    image_bytes = uploaded_image.getvalue() if uploaded_image else None
    image_mime_type = uploaded_image.type if uploaded_image else None

    if uploaded_image and (
        not image_mime_type or not image_mime_type.startswith("image/")
    ):
        st.error("The selected file does not have a valid image type.")
        st.stop()

    user_text = prompt.strip()
    if image_bytes and not user_text:
        user_text = "Identify the product in this image and recommend matching products."

    user_message = {"role": "user", "content": user_text}
    if image_bytes:
        user_message.update(
            {
                "image": image_bytes,
                "image_name": uploaded_image.name,
                "image_mime_type": image_mime_type,
            }
        )
    st.session_state.messages.append(user_message)

    agent_messages = []
    for index, message in enumerate(st.session_state.messages):
        content = message["content"]
        if index == len(st.session_state.messages) - 1 and image_bytes:
            encoded_image = base64.b64encode(image_bytes).decode("ascii")
            image_url = f"data:{image_mime_type};base64,{encoded_image}"
            content = [
                {"type": "text", "text": content},
                {"type": "image_url", "image_url": {"url": image_url}},
            ]
        agent_messages.append({"role": message["role"], "content": content})

    with st.chat_message("assistant"):
        with st.spinner("Looking for the right products..."):
            from shopping_ai_assistant.shopping_agent import agent

            result = agent.invoke({"messages": agent_messages})
            answer = result["messages"][-1].content

        st.write(answer)
        st.session_state.messages.append(
            {"role": "assistant", "content": answer}
        )

    st.session_state.composer_id += 1
    st.rerun()