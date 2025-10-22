import cv2 # works the camera
import time
import os

def capture_face():
    os.makedirs("data", exist_ok=True)
    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("Not possible to access camera")
        return 
    
    for i in range(3):
        time.sleep(2)
        ret, frame = cap.read()
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        filename = f"data/frame{i}.jpg"
        cv2.imwrite(filename, cv2.cvtColor(frame, cv2.COLOR_RGB2BGR))
        
    if not ret:
        print("Frame not captured")

    cap.release()
    cv2.destroyAllWindows()
    
    return frame
    

def main():
    frame = capture_face()
    

        
if __name__ == "__main__":
    main()