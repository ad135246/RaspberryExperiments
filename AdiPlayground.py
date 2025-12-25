import board
import neopixel
import time
import digitalio

# --- CONFIGURATION ---
LED_PIN = board.D18       
SWITCH_PIN = board.D17

WIDTH = 32            
HEIGHT = 8            
BRIGHTNESS = 0.2     
BG_COLOR = (0, 0, 0)     

# PANEL WIRING TYPE (Vertical ZigZag)
IS_COLUMN_MAJOR = True 

# COLOR PALETTE (Red, Green, Blue)
COLORS = [
    (255, 0, 0),  # Red
    (0, 255, 0),  # Green
    (0, 0, 255)   # Blue
]

# --- SETUP HARDWARE ---

# 1. Setup LEDs
pixels = neopixel.NeoPixel(
    LED_PIN, WIDTH * HEIGHT, brightness=BRIGHTNESS, auto_write=False, pixel_order=neopixel.GRB
)

# 2. Setup Switch (Button)
# Pull.UP means the pin reads "True" when disconnected (Switch OFF),
# and "False" when connected to Ground (Switch ON).
switch = digitalio.DigitalInOut(SWITCH_PIN)
switch.direction = digitalio.Direction.INPUT
switch.pull = digitalio.Pull.UP

# --- FONT DEFINITIONS ---
FONT = {
    'A': [[0,1,1,0,0],[1,0,0,1,0],[1,0,0,1,0],[1,1,1,1,0],[1,0,0,1,0],[1,0,0,1,0],[1,0,0,1,0]],
    'F': [[1,1,1,1,0],[1,0,0,0,0],[1,0,0,0,0],[1,1,1,0,0],[1,0,0,0,0],[1,0,0,0,0],[1,0,0,0,0]],
    'H': [[1,0,0,0,1],[1,0,0,0,1],[1,0,0,0,1],[1,1,1,1,1],[1,0,0,0,1],[1,0,0,0,1],[1,0,0,0,1]],
    'K': [[1,0,0,0,1],[1,0,0,1,0],[1,0,1,0,0],[1,1,0,0,0],[1,0,1,0,0],[1,0,0,1,0],[1,0,0,0,1]],
    'L': [[1,0,0,0,0],[1,0,0,0,0],[1,0,0,0,0],[1,0,0,0,0],[1,0,0,0,0],[1,0,0,0,0],[1,1,1,1,0]],
    'N': [[1,0,0,0,1],[1,1,0,0,1],[1,0,1,0,1],[1,0,0,1,1],[1,0,0,0,1],[1,0,0,0,1],[1,0,0,0,1]],
    'W': [[1,0,0,0,1],[1,0,0,0,1],[1,0,0,0,1],[1,0,1,0,1],[1,0,1,0,1],[1,1,0,1,1],[1,0,0,0,1]],
    
    'a': [[0,0,0,0,0],[0,0,0,0,0],[0,1,1,1,0],[0,0,0,1,0],[0,1,1,1,0],[1,0,0,1,0],[0,1,1,1,0]],
    'b': [[1,0,0,0,0],[1,0,0,0,0],[1,1,1,0,0],[1,0,0,1,0],[1,0,0,1,0],[1,0,0,1,0],[1,1,1,0,0]],
    'c': [[0,0,0,0,0],[0,0,0,0,0],[0,1,1,1,0],[1,0,0,0,0],[1,0,0,0,0],[1,0,0,0,0],[0,1,1,1,0]],
    'd': [[0,0,0,1,0],[0,0,0,1,0],[0,1,1,1,0],[1,0,0,1,0],[1,0,0,1,0],[1,0,0,1,0],[0,1,1,1,0]],
    'e': [[0,0,0,0,0],[0,0,0,0,0],[0,1,1,1,0],[1,0,0,1,0],[1,1,1,1,0],[1,0,0,0,0],[0,1,1,1,0]],
    'f': [[0,0,1,1,0],[0,1,0,0,0],[1,1,1,1,0],[0,1,0,0,0],[0,1,0,0,0],[0,1,0,0,0],[0,1,0,0,0]],
    'g': [[0,0,0,0,0],[0,0,0,0,0],[0,1,1,1,0],[1,0,0,1,0],[0,1,1,1,0],[0,0,0,1,0],[0,1,1,1,0]],
    'h': [[1,0,0,0,0],[1,0,0,0,0],[1,1,1,0,0],[1,0,0,1,0],[1,0,0,1,0],[1,0,0,1,0],[1,0,0,1,0]],
    'i': [[0,0,1,0,0],[0,0,0,0,0],[0,0,1,0,0],[0,0,1,0,0],[0,0,1,0,0],[0,0,1,0,0],[0,0,1,0,0]],
    'k': [[1,0,0,0,0],[1,0,0,0,0],[1,0,0,1,0],[1,0,1,0,0],[1,1,0,0,0],[1,0,1,0,0],[1,0,0,1,0]],
    'l': [[0,1,1,0,0],[0,0,1,0,0],[0,0,1,0,0],[0,0,1,0,0],[0,0,1,0,0],[0,0,1,0,0],[0,0,1,1,0]],
    'm': [[0,0,0,0,0],[0,0,0,0,0],[1,1,0,1,0],[1,0,1,0,1],[1,0,1,0,1],[1,0,1,0,1],[1,0,1,0,1]],
    'n': [[0,0,0,0,0],[0,0,0,0,0],[1,1,1,0,0],[1,0,0,1,0],[1,0,0,1,0],[1,0,0,1,0],[1,0,0,1,0]],
    'o': [[0,0,0,0,0],[0,0,0,0,0],[0,1,1,1,0],[1,0,0,1,0],[1,0,0,1,0],[1,0,0,1,0],[0,1,1,1,0]],
    'r': [[0,0,0,0,0],[0,0,0,0,0],[1,0,1,1,0],[1,1,0,0,0],[1,0,0,0,0],[1,0,0,0,0],[1,0,0,0,0]],
    's': [[0,0,0,0,0],[0,1,1,1,0],[1,0,0,0,0],[0,1,1,0,0],[0,0,0,1,0],[1,0,0,1,0],[0,1,1,0,0]],
    't': [[0,0,0,0,0],[0,1,0,0,0],[1,1,1,0,0],[0,1,0,0,0],[0,1,0,0,0],[0,1,0,1,0],[0,0,1,0,0]],

    '\'':[[0,0,1,0,0],[0,0,1,0,0],[0,0,0,0,0],[0,0,0,0,0],[0,0,0,0,0],[0,0,0,0,0],[0,0,0,0,0]],
    '.': [[0,0,0,0,0],[0,0,0,0,0],[0,0,0,0,0],[0,0,0,0,0],[0,0,0,0,0],[0,0,0,0,0],[0,1,0,0,0]],
    ' ': [[0,0,0,0,0],[0,0,0,0,0],[0,0,0,0,0],[0,0,0,0,0],[0,0,0,0,0],[0,0,0,0,0],[0,0,0,0,0]],
}

def get_pixel_index(x, y):
    if x < 0 or x >= WIDTH or y < 0 or y >= HEIGHT:
        return None

    if IS_COLUMN_MAJOR:
        if x % 2 == 0: return (x * HEIGHT) + y
        else:          return (x * HEIGHT) + (HEIGHT - 1 - y)
    else:
        if y % 2 == 0: return (y * WIDTH) + x
        else:          return (y * WIDTH) + (WIDTH - 1 - x)

def trim_matrix(char_matrix):
    cols_with_pixels = []
    width = len(char_matrix[0])
    for col in range(width):
        if any(row[col] == 1 for row in char_matrix):
            cols_with_pixels.append(col)
            
    if not cols_with_pixels: return None
        
    min_col = min(cols_with_pixels)
    max_col = max(cols_with_pixels)
    
    trimmed = []
    for row in char_matrix:
        trimmed.append(row[min_col : max_col + 1])
    return trimmed

def construct_message_buffer(text):
    full_grid = [[] for _ in range(7)]
    for i, char in enumerate(text):
        if char == ' ':
            for r in range(7): full_grid[r].extend([0, 0, 0, 0])
            continue

        raw_matrix = FONT.get(char, FONT[' '])
        trimmed = trim_matrix(raw_matrix)
        if trimmed is None: trimmed = raw_matrix

        for r in range(7): full_grid[r].extend(trimmed[r])

        if i < len(text) - 1:
            next_char = text[i+1]
            if char != "'" and next_char != "'":
                for r in range(7): full_grid[r].append(0)
    return full_grid

def scroll_once(text, color):
    """Scrolls the given text exactly ONE time across the screen"""
    message_grid = construct_message_buffer(text)
    msg_width = len(message_grid[0])
    
    # Scroll range includes entering and leaving the screen
    for start_col in range(-WIDTH, msg_width):
        
        # --- INPUT CHECK ---
        # If the switch state changes MID-SCROLL, we want to react immediately?
        # Uncomment the 2 lines below if you want instant interruption.
        # Otherwise, it waits until the text finishes scrolling to switch.
        
        # if is_switch_on() and "not here" in text: return 
        # if not is_switch_on() and "Welcome" in text: return

        pixels.fill(BG_COLOR)
        
        for x_screen in range(WIDTH):
            col_to_draw = start_col + x_screen
            
            if 0 <= col_to_draw < msg_width:
                for y in range(7): 
                    if message_grid[y][col_to_draw] == 1:
                        idx = get_pixel_index(x_screen, y + 1)
                        if idx is not None:
                            pixels[idx] = color
        
        pixels.show()
        time.sleep(0.04) 

def is_switch_on():
    # Value is False if connected to Ground (Switch ON/Closed)
    # Value is True if open (Switch OFF/Open)
    return not switch.value

# --- MAIN LOOP ---
try:
    print("Program Started.")
    print("Switch ON  (GND) -> Welcome...")
    print("Switch OFF (OPEN) -> Adi is not here.")
    
    color_index = 0
    
    while True:
        # 1. Select Color
        current_color = COLORS[color_index]
        
        # 2. Check Switch
        if is_switch_on():
            current_color = COLORS[1]
            msg = "Welcome to Adi's Lab. Knock First   "
        else:
            current_color = COLORS[0]
            msg = "Adi is not here.   "
            
        # 3. Scroll the chosen message once
        scroll_once(msg, current_color)
        
        # 4. Cycle color for the next pass
        #color_index = (color_index + 1) % len(COLORS)

except KeyboardInterrupt:

    pixels.fill((0,0,0))
    pixels.show()