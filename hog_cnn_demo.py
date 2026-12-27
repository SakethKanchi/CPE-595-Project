import cv2
import numpy as np
from tensorflow.keras.models import load_model

# Load your trained CNN model
model = load_model('fallnet_mobilenetv2.h5')

# Initialize HOG person detector
hog = cv2.HOGDescriptor()
hog.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())

# Open video
cap = cv2.VideoCapture('fall.mp4')
input_size = (96, 96)

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.resize(frame, (980, 740))

    # Detect people using HOG
    boxes, _ = hog.detectMultiScale(frame, winStride=(8,8))

    for (x, y, w, h) in boxes:
        person_crop = frame[y:y+h, x:x+w]
        try:
            resized_crop = cv2.resize(person_crop, input_size)
            norm_crop = resized_crop / 255.0
            input_tensor = np.expand_dims(norm_crop, axis=0)
            pred = model.predict(input_tensor, verbose=0)[0][0]

            # Only show label if fall is detected
            if pred < 0.5:
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 0, 255), 3)
                cv2.putText(frame, 'FALL', (x, y - 10), 
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
            else:
                # Draw silent border for tracking
                cv2.rectangle(frame, (x, y), (x+w, y+h), (200, 200, 200), 1)
        except:
            continue

    cv2.imshow("Fall Detection - CNN + HOG", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
