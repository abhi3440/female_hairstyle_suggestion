import cv2
import numpy as np
import mediapipe as mp
import joblib # type: ignore
import os

# Load model and encoder
model = joblib.load("insta/face_shape_model.pkl")
label_encoder = joblib.load("insta/label_encoder.pkl")

# Mediapipe
mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(static_image_mode=True)

def distance(p1, p2):
    return np.linalg.norm(np.array(p1) - np.array(p2))

def extract_features(landmarks):
    try:
        jaw_left = landmarks[234]
        jaw_right = landmarks[454]
        chin = landmarks[152]
        forehead = landmarks[10]
        cheek_left = landmarks[93]
        cheek_right = landmarks[323]
        eye_left = landmarks[33]
        eye_right = landmarks[263]
        nose_tip = landmarks[1]
        nose_bottom = landmarks[2]
        mouth_left = landmarks[61]
        mouth_right = landmarks[291]
        chin_left = landmarks[199]
        chin_right = landmarks[429]
        temple_left = landmarks[67]
        temple_right = landmarks[297]

        jaw_width = distance(jaw_left, jaw_right)
        cheek_width = distance(cheek_left, cheek_right)
        face_height = distance(forehead, chin)
        chin_width = distance(chin_left, chin_right)
        eye_distance = distance(eye_left, eye_right)
        nose_length = distance(nose_tip, nose_bottom)
        mouth_width = distance(mouth_left, mouth_right)
        forehead_width = distance(temple_left, temple_right)
        jaw_to_chin = distance(jaw_left, chin)
        eye_to_mouth = distance(eye_left, mouth_left)

        # Ratios
        jaw_face_ratio = jaw_width / face_height
        cheek_face_ratio = cheek_width / face_height
        eye_mouth_ratio = eye_to_mouth / face_height
        nose_face_ratio = nose_length / face_height
        chin_face_ratio = chin_width / face_height
        forehead_face_ratio = forehead_width / face_height

        return [ jaw_width, cheek_width, face_height, chin_width,
            eye_distance, nose_length, mouth_width, forehead_width,
            jaw_to_chin, eye_to_mouth,
            jaw_face_ratio, cheek_face_ratio, eye_mouth_ratio,
            nose_face_ratio, chin_face_ratio, forehead_face_ratio
        ]
    except Exception as e:
        print(f"Error extracting features: {e}")
        return None

def predict_face_shape(image_path):
    try:
        # ✅ Check if file exists
        if not os.path.exists(image_path):
            print(f"File does not exist: {image_path}")
            return None
        
        # ✅ Read image with error checking
        img = cv2.imread(image_path)
        
        # ✅ Check if image was loaded successfully
        if img is None:
            print(f"Failed to load image: {image_path}")
            return None
        
        # ✅ Check if image is empty
        if img.size == 0:
            print(f"Image is empty: {image_path}")
            return None
        
        # ✅ Convert color space with safety check
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        
        # Process with MediaPipe
        results = face_mesh.process(img_rgb)
        
        if results.multi_face_landmarks:
            h, w, _ = img.shape
            landmarks = [(int(lm.x * w), int(lm.y * h)) for lm in results.multi_face_landmarks[0].landmark]
            features = extract_features(landmarks)
            if features:
                pred = model.predict([features])[0]
                label = label_encoder.inverse_transform([pred])[0]
                return label
        else:
            print("No face landmarks detected")
            return None
            
    except Exception as e:
        print(f"Error in predict_face_shape: {e}")
        return None
    
    return None