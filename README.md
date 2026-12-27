<img src="docs/banner.webp" alt="Fall Detection course project">

# Fall Detection

This CPE 595 group project compares two fall detection demos and provides a Streamlit interface for trying the saved classifier.

![Fall detection demo output](images/output.png)

## Features

- YOLO demo that flags wide bounding boxes in the included video.
- HOG person detection with a CNN that classifies each crop.
- Streamlit interface for images, videos, and webcam input. Image and video uploads can send an email alert.

## How it works

The saved output in [FallNet_MobileNetV2.ipynb](FallNet_MobileNetV2.ipynb) records a MobileNetV2-based classifier export and 86.5% validation accuracy. The webcam and upload modes use the saved classifier to label frames.

## Run it

From the repository root, use Python 3.12 and install the dependencies in a virtual environment:

```sh
uv venv --python 3.12 .venv
source .venv/bin/activate
uv pip install -r requirements.txt
python yolo_aspect_ratio_demo.py
python hog_cnn_demo.py
streamlit run streamlit_app.py
```

The desktop demos play [fall.mp4](fall.mp4). Press `t` to quit the YOLO demo or `q` to quit the HOG demo. Use **Sign Up** to make a local account for the Streamlit app. Set `EMAIL_ADDRESS` and `EMAIL_PASSWORD` in the app's environment to enable Gmail SMTP alerts.

## Project structure

- [YOLO demo](yolo_aspect_ratio_demo.py), [HOG and CNN demo](hog_cnn_demo.py), and [Streamlit app](streamlit_app.py) are separate entry points.
- [Fall](Fall/) contains images and labels for classifier training and testing; [fall_dataset](fall_dataset/) contains the detection dataset.

## Limits

This is a course prototype, not a safety or medical system. The validation accuracy does not measure live fall detection performance. Local accounts use unsalted SHA-256 password hashes in `users.csv`; do not reuse a real password. Webcam mode labels frames and does not email alerts.
