import board
import neopixel
import time

# --- Configuration ---
# GPIO 18 is 'board.D18'. 
# On Pi 5, this uses the new lgpio system we just installed.
pixel_pin = board.D18  
num_pixels = 256
ORDER = neopixel.GRB  # Try RGB if colors are swapped

# --- Initialize ---
# brightness 0.3 is roughly equal to your old setting of 77
pixels = neopixel.NeoPixel(
    pixel_pin, num_pixels, brightness=0.3, auto_write=False, pixel_order=ORDER
)

print("Starting LED test...")

try:
    # Fill Red
    print("Filling Red")
    pixels.fill((255, 0, 0))
    pixels.show()
    
    # Keep them on for 5 seconds so you can see them
    time.sleep(5) 

    # Clear (Turn off)
    print("Clearing")
    pixels.fill((0, 0, 0))
    pixels.show()

except Exception as e:
    print(f"An error occurred: {e}")

print("Done.")