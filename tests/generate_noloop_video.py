import cv2
import numpy as np

def create_noloop_video(filename='noloop_video.mp4', width=640, height=480, fps=30, duration_sec=5):
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(filename, fourcc, fps, (width, height))

    total_frames = int(duration_sec * fps)
    
    print(f"Generating non-looping video: {duration_sec}s")

    for i in range(total_frames):
        frame = np.zeros((height, width, 3), np.uint8)
        
        # Just a line moving across, never returning
        cv2.line(frame, (i % width, 0), (i % width, height), (0, 0, 255), 5)
        
        out.write(frame)

    out.release()

if __name__ == "__main__":
    create_noloop_video()
