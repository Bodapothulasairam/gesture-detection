import cv2
import mediapipe as mp
import numpy as np
from collections import deque
import time

class GestureDetector:
    def __init__(self):
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=2,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.5
        )
        self.mp_drawing = mp.solutions.drawing_utils
        self.gesture_history = deque(maxlen=10)
        
    def detect_gesture(self, landmarks):
        """Detect gesture based on hand landmarks"""
        # Thumb up detection
        if landmarks[4].y < landmarks[3].y and landmarks[8].y > landmarks[6].y:
            return "THUMB_UP"
        
        # Open palm detection
        fingers_up = 0
        if landmarks[4].x > landmarks[3].x:  # Right hand thumb
            fingers_up += 1
        for i in [8, 12, 16, 20]:  # Other fingers
            if landmarks[i].y < landmarks[i-2].y:
                fingers_up += 1
        
        if fingers_up == 5:
            return "OPEN_PALM"
        elif fingers_up == 0:
            return "FIST"
        elif fingers_up == 2:
            return "PEACE"
        elif fingers_up == 1:
            return "POINT"
        
        return "UNKNOWN"
    
    def process_frame(self, frame):
        """Process a single frame and detect gestures"""
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(rgb_frame)
        
        gesture = None
        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                # Draw hand landmarks
                self.mp_drawing.draw_landmarks(
                    frame, hand_landmarks, self.mp_hands.HAND_CONNECTIONS
                )
                
                # Detect gesture
                gesture = self.detect_gesture(hand_landmarks.landmark)
                self.gesture_history.append(gesture)
        
        return frame, gesture
    
    def get_most_common_gesture(self):
        """Get the most common gesture from recent history"""
        if not self.gesture_history:
            return None
        return max(set(self.gesture_history), key=self.gesture_history.count)

def main():
    detector = GestureDetector()
    cap = cv2.VideoCapture(0)
    
    print("Gesture Detection System Started")
    print("Press 'q' to quit")
    
    fps_start_time = time.time()
    fps_frame_count = 0
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        frame, gesture = detector.process_frame(frame)
        
        # Calculate FPS
        fps_frame_count += 1
        if time.time() - fps_start_time >= 1.0:
            fps = fps_frame_count
            fps_frame_count = 0
            fps_start_time = time.time()
        else:
            fps = 0
        
        # Display gesture and FPS
        if gesture:
            cv2.putText(frame, f"Gesture: {gesture}", (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        
        if fps > 0:
            cv2.putText(frame, f"FPS: {fps}", (10, 70),
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        
        cv2.imshow('Gesture Detection', frame)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
