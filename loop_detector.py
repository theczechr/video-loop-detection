import cv2
import numpy as np
import argparse
import sys
import subprocess
import os

def analyze_video(file_path, min_loop_duration=1.0, window_size=5):
    cap = cv2.VideoCapture(file_path)
    if not cap.isOpened():
        sys.stderr.write(f"Error: Could not open video file {file_path}\n")
        sys.exit(1)

    fps = cap.get(cv2.CAP_PROP_FPS)
    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    if fps <= 0:
        fps = 30.0 # Fallback

    min_loop_frames = int(min_loop_duration * fps)
    
    # Pre-process frames for speed (resize, grayscale)
    processed_frames = []
    original_frames_count = 0
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        # Resize to small dimension for fast comparison
        small = cv2.resize(frame, (64, 64))
        gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
        processed_frames.append(gray)
        original_frames_count += 1

    cap.release()

    if original_frames_count < min_loop_frames + window_size:
        sys.stderr.write("Video too short for loop detection.\n")
        return None

    # Reference window: The start of the video
    ref_window = processed_frames[:window_size]
    
    best_match_frame = -1
    min_diff = float('inf')
    
    # Search for the loop point
    # We start searching after min_loop_frames
    # We stop ensuring we have enough frames for the window comparison
    search_end = len(processed_frames) - window_size
    
    scores = []

    for t in range(min_loop_frames, search_end):
        # Compare ref_window (frames 0..w) with target_window (frames t..t+w)
        target_window = processed_frames[t : t + window_size]
        
        diff = 0
        for i in range(window_size):
            # Mean Squared Error
            err = np.sum((ref_window[i].astype("float") - target_window[i].astype("float")) ** 2)
            err /= float(ref_window[i].shape[0] * ref_window[i].shape[1])
            diff += err
            
        diff /= window_size
        scores.append((t, diff))

        if diff < min_diff:
            min_diff = diff
            best_match_frame = t

    # Thresholding could be added here, but for now we take the global minimum
    # in the valid search range.
    
    if best_match_frame != -1:
        duration = best_match_frame / fps
        sys.stderr.write(f"Detected loop at frame {best_match_frame} (Time: {duration:.2f}s), Score: {min_diff:.2f}\n")
        return duration
    
    return None

def process_video(file_path, duration, fast_mode=False, output_format='matroska', output_file=None):
    # FFmpeg command to trim video
    cmd = [
        'ffmpeg',
        '-y', # Overwrite output if necessary
        '-hide_banner',
        '-loglevel', 'error',
        '-i', file_path,
        '-t', str(duration),
    ]
    
    # Only specify format if explicitly provided (e.g. for piping)
    if output_format:
        cmd.extend(['-f', output_format])
    
    if fast_mode:
        cmd.extend(['-c', 'copy'])
    
    if output_file:
        cmd.append(output_file)
    else:
        # If writing to stdout and no format specified, default to matroska as it's streamable
        if not output_format:
             cmd.extend(['-f', 'matroska'])
        cmd.append('pipe:1')
    
    try:
        if output_file:
            # Let FFmpeg write to file directly
            process = subprocess.Popen(cmd)
            process.wait()
        else:
            # Write to stdout
            process = subprocess.Popen(cmd, stdout=sys.stdout.buffer)
            process.wait()
        
        if process.returncode != 0:
             sys.stderr.write("FFmpeg failed.\n")
             sys.exit(process.returncode)
             
    except Exception as e:
        sys.stderr.write(f"Error executing ffmpeg: {e}\n")
        sys.exit(1)

def main():
    parser = argparse.ArgumentParser(description="Detect video loop and output trimmed version.")
    parser.add_argument("input_file", help="Path to the input video file")
    parser.add_argument("--min_duration", type=float, default=1.0, help="Minimum duration in seconds before looking for a loop")
    parser.add_argument("--fast", action="store_true", help="Use stream copying (faster but may not be frame-perfect)")
    parser.add_argument("--format", help="Output container format (e.g., matroska, webm). Defaults to 'matroska' if stdout, or inferred from output filename.")
    parser.add_argument("-o", "--output", help="Path to output file. If omitted, saves to 'output/' folder with '_looped' suffix.")
    parser.add_argument("--stdout", action="store_true", help="Write to stdout instead of a file.")

    args = parser.parse_args()
    
    if not os.path.exists(args.input_file):
         sys.stderr.write(f"File not found: {args.input_file}\n")
         sys.exit(1)

    # Determine Output Destination
    output_file = args.output
    output_format = args.format
    
    if args.stdout:
        output_file = None # Output to stdout
        if not output_format:
            output_format = 'matroska' # Default for stream
        
        if os.name == 'nt':
             sys.stderr.write("WARNING: Writing to stdout on Windows PowerShell using '>' redirection often corrupts binary data.\n")

    elif not output_file:
        # Auto-generate output filename in 'output/' directory
        base_name = os.path.splitext(os.path.basename(args.input_file))[0]
        ext = os.path.splitext(args.input_file)[1]
        
        # Create output directory if it doesn't exist
        output_dir = "output"
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
            
        output_file = os.path.join(output_dir, f"{base_name}_looped{ext}")
        
        # Infer format if not provided, otherwise default to matroska (ffmpeg handles extension usually)
        if not output_format:
             # Let FFmpeg guess based on extension, or default if we need to pass -f
             # We only need to pass -f explicitly if writing to pipe usually.
             # But process_video currently mandates a format argument. 
             # Let's make process_video smart about format.
             output_format = None # Let ffmpeg decide based on file extension

    # Analyze
    sys.stderr.write(f"Analyzing {args.input_file}...\n")
    loop_duration = analyze_video(args.input_file, min_loop_duration=args.min_duration)
    
    if loop_duration:
        sys.stderr.write(f"Loop found! Trimming to {loop_duration:.2f} seconds.\n")
        if output_file:
            sys.stderr.write(f"Saving to: {output_file}\n")
        
        process_video(args.input_file, loop_duration, fast_mode=args.fast, output_format=output_format, output_file=output_file)
    else:
        sys.stderr.write("No suitable loop point found.\n")
        sys.exit(1)

if __name__ == "__main__":
    main()
