# app.py
import streamlit as st
import cv2
import numpy as np
from tensorflow.keras.models import load_model
from PIL import Image
import tempfile
from send_email import send_alert_email
from tensorflow.keras.applications import MobileNetV2
from streamlit_webrtc import webrtc_streamer, VideoTransformerBase
import av
import pandas as pd
import hashlib
import os

# Load the CNN model
model = load_model("fallnet_mobilenetv2.h5", compile=False, custom_objects={
    'MobileNetV2': MobileNetV2
})
input_size = (96, 96)

st.set_page_config(page_title="Fall Detection App", layout="centered")
st.title("🎈 Fall Detection System")

# CSV file to store user data
USER_CSV = "users.csv"

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def load_users():
    if os.path.exists(USER_CSV):
        df = pd.read_csv(USER_CSV)
        return {row["email"]: row["password"] for _, row in df.iterrows()}
    return {}

def save_user(email, password):
    hashed = hash_password(password)
    new_df = pd.DataFrame([[email, hashed]], columns=["email", "password"])
    new_df.to_csv(USER_CSV, mode='a', index=False, header=not os.path.exists(USER_CSV))

# Login or Signup UI
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

auth_option = st.sidebar.selectbox("Choose Option", ["Login", "Sign Up"])

if not st.session_state.logged_in:
    users = load_users()
    if auth_option == "Login":
        st.subheader("Login")
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        if st.button("Login"):
            if email in users and users[email] == hash_password(password):
                st.session_state.logged_in = True
                st.session_state.user_email = email
            else:
                st.warning("Invalid email or password")
        st.stop()
    elif auth_option == "Sign Up":
        st.subheader("Sign Up")
        new_email = st.text_input("New Email")
        new_password = st.text_input("New Password", type="password")
        if st.button("Create Account"):
            if new_email and new_password:
                if new_email not in users:
                    save_user(new_email, new_password)
                    st.success("Account created. Please log in.")
                else:
                    st.warning("Account already exists")
            else:
                st.warning("Please enter email and password")
        st.stop()

st.success(f"Logged in as {st.session_state.user_email}")

option = st.radio("Select Input Type", ["Upload Video", "Upload Image", "Use Webcam"])

# Prediction function
def predict_frame(frame):
    try:
        img = cv2.resize(frame, input_size)
        img = img / 255.0
        pred = model.predict(np.expand_dims(img, axis=0))[0][0]
        return pred
    except Exception as e:
        return None

# Upload video
def handle_uploaded_video():
    uploaded_file = st.file_uploader("Upload a video file", type=["mp4", "avi", "mov"])
    if uploaded_file:
        tfile = tempfile.NamedTemporaryFile(delete=False)
        tfile.write(uploaded_file.read())
        cap = cv2.VideoCapture(tfile.name)

        stframe = st.empty()
        alert_sent = False

        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break

            pred = predict_frame(frame)
            if pred is not None and pred < 0.5:
                cv2.putText(frame, "FALL DETECTED", (30, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 0, 255), 3)
                if not alert_sent:
                    send_alert_email(st.session_state.user_email)
                    alert_sent = True
                    st.error("Fall was detected. Alert sent!")
            stframe.image(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB), channels="RGB")

        cap.release()
        if not alert_sent:
            st.success("No fall detected.")

# Webcam
class FallDetectionTransformer(VideoTransformerBase):
    def __init__(self):
        self.model = load_model("fallnet_mobilenetv2.h5")

    def transform(self, frame: av.VideoFrame) -> np.ndarray:
        image = frame.to_ndarray(format="bgr24")
        resized = cv2.resize(image, (96, 96)) / 255.0
        pred = self.model.predict(np.expand_dims(resized, axis=0))[0][0]

        if pred < 0.5:
            cv2.putText(image, "FALL DETECTED", (30, 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 0, 255), 3)
        return image

def handle_webcam():
    st.warning("Ensure you allow camera access in browser.")
    webrtc_streamer(
        key="fall-detection",
        video_transformer_factory=FallDetectionTransformer,
        media_stream_constraints={"video": True, "audio": False}
    )

# Image Upload
def handle_uploaded_image():
    uploaded_image = st.file_uploader("Upload an image", type=["jpg", "jpeg", "png"])
    if uploaded_image is not None:
        image = Image.open(uploaded_image).convert("RGB")
        img_np = np.array(image)
        resized = cv2.resize(img_np, input_size) / 255.0
        pred = model.predict(np.expand_dims(resized, axis=0))[0][0]

        label = "FALL DETECTED" if pred < 0.5 else "NOT FALL"
        color = (255, 0, 0) if pred < 0.5 else (0, 255, 0)

        st.image(img_np, caption="Uploaded Image", channels="RGB")
        st.markdown(f"### Result: :{'red_circle' if pred < 0.5 else 'green_circle:'} **{label}**")
        if pred < 0.5:
            send_alert_email(st.session_state.user_email)
            st.error("Fall detected in uploaded image. Alert sent!")


if option == "Upload Video":
    handle_uploaded_video()
elif option == "Upload Image":
    handle_uploaded_image()
else:
    handle_webcam()