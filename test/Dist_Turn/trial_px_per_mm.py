import cv2

# Global variables
clicked = False
ref_points = []

def mouse_callback(event, x, y, flags, params):
    global clicked, ref_points
    
    # If the left mouse button is clicked, record the starting (x, y) coordinates
    if event == cv2.EVENT_LBUTTONDOWN:
        ref_points = [(x, y)]
        clicked = True

    # If the left mouse button is released, record the ending (x, y) coordinates
    elif event == cv2.EVENT_LBUTTONUP:
        ref_points.append((x, y))
        clicked = False

        # Draw a rectangle around the region of interest (ROI)
        cv2.rectangle(frame, ref_points[0], ref_points[1], (0, 255, 0), 2)
        cv2.imshow("Frame", frame)

def calculate_ppm(roi_width_pixels, known_width_mm):
    # Calculate PPM
    ppm = roi_width_pixels / known_width_mm
    return ppm

def main():
    global frame
    
    # Start the video stream
    cap = cv2.VideoCapture(0)
    
    # Create a window and set a mouse callback function
    cv2.namedWindow("Frame")
    cv2.setMouseCallback("Frame", mouse_callback)
    
    while True:
        # Capture frame-by-frame
        ret, frame = cap.read()
        
        # Display the frame
        cv2.imshow("Frame", frame)
        
        # Wait for the 'q' key to exit loop
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
        
        # Check if ROI has been selected
        if len(ref_points) == 2:
            roi_width_pixels = abs(ref_points[1][0] - ref_points[0][0])
            
            # Known width of the object placed in the ROI (in millimeters)
            known_width_mm = 30  # You need to measure this
            
            # Calculate PPM
            ppm = calculate_ppm(roi_width_pixels, known_width_mm)
            print("Pixels per millimeter (PPM):", ppm)
            break

    # Release the video capture object and close all windows
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()

