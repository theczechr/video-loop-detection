
import cv2
import numpy as np

def create_test_video(filename='test_video.mp4', width=640, height=480, fps=30, duration_sec=5, loop_sec=2):
    # Define the codec and create VideoWriter object
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(filename, fourcc, fps, (width, height))

    total_frames = int(duration_sec * fps)
    loop_frames = int(loop_sec * fps)
    
    print(f"Generating video: {duration_sec}s total, pattern loops every {loop_sec}s ({loop_frames} frames)")

    for i in range(total_frames):
        # Create a black image
        frame = np.zeros((height, width, 3), np.uint8)
        
        # Calculate position based on loop_frames to create a perfect loop
        # The circle moves from left to right and resets every loop_sec
        progress = (i % loop_frames) / loop_frames
        x_pos = int(progress * width)
        
        # Draw a circle
        cv2.circle(frame, (x_pos, height // 2), 50, (0, 255, 0), -1)
        
        # Add frame number text for debugging
        cv2.putText(frame, f"Frame: {i}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)

        out.write(frame)

    out.release()
    print(f"Video saved to {filename}")

if __name__ == "__main__":
    create_test_video()
