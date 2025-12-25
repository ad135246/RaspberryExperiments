import board
import neopixel
import time

# --- CONFIGURATION ---
PIN = board.D18       
WIDTH = 32            
HEIGHT = 8            
BRIGHTNESS = 0.2     
BG_COLOR = (0, 0, 0)     

# PANEL WIRING TYPE
IS_COLUMN_MAJOR = True 

# COLOR PALETTE (Red, Green, Blue)
COLORS = [
    (255, 0, 0),  # Red
    (0, 255, 0),  # Green
    (0, 0, 255)   # Blue
]

pixels = neopixel.NeoPixel(
    PIN, WIDTH * HEIGHT, brightness=BRIGHTNESS, auto_write=False, pixel_order=neopixel.GRB
)

# --- FONT ---
FONT = {
    'A': [[0,1,1,0,0],[1,0,0,1,0],[1,0,0,1,0],[1,1,1,1,0],[1,0,0,1,0],[1,0,0,1,0],[1,0,0,1,0]],
    'd': [[0,0,0,1,0],[0,0,0,1,0],[0,1,1,1,0],[1,0,0,1,0],[1,0,0,1,0],[1,0,0,1,0],[0,1,1,1,0]],
    'i': [[0,0,1,0,0],[0,0,0,0,0],[0,0,1,0,0],[0,0,1,0,0],[0,0,1,0,0],[0,0,1,0,0],[0,0,1,0,0]],
    '\'':[[0,0,1,0,0],[0,0,1,0,0],[0,0,0,0,0],[0,0,0,0,0],[0,0,0,0,0],[0,0,0,0,0],[0,0,0,0,0]],
    's': [[0,0,0,0,0],[0,1,1,1,0],[1,0,0,0,0],[0,1,1,0,0],[0,0,0,1,0],[1,0,0,1,0],[0,1,1,0,0]],
    ' ': [[0,0,0,0,0],[0,0,0,0,0],[0,0,0,0,0],[0,0,0,0,0],[0,0,0,0,0],[0,0,0,0,0],[0,0,0,0,0]],
    'L': [[1,0,0,0,0],[1,0,0,0,0],[1,0,0,0,0],[1,0,0,0,0],[1,0,0,0,0],[1,0,0,0,0],[1,1,1,1,0]],
    'a': [[0,0,0,0,0],[0,0,0,0,0],[0,1,1,1,0],[0,0,0,1,0],[0,1,1,1,0],[1,0,0,1,0],[0,1,1,1,0]],
    'b': [[1,0,0,0,0],[1,0,0,0,0],[1,1,1,0,0],[1,0,0,1,0],[1,0,0,1,0],[1,0,0,1,0],[1,1,1,0,0]]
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

def construct_message_buffer(text):
    full_grid = [[] for _ in range(7)]
    
    for i, char in enumerate(text):
        char_matrix = FONT.get(char, FONT[' '])
        
        # Add the character pixels
        for r in range(7):
            full_grid[r].extend(char_matrix[r])
            
        # --- SPACING LOGIC ---
        # Only add a spacer pixel if we are NOT at the end
        if i < len(text) - 1:
            next_char = text[i+1]
            
            # If current char is ' OR next char is ', add NO space (tight fit)
            # Otherwise, add 1 column of empty space
            if char != "'" and next_char != "'":
                for r in range(7):
                    full_grid[r].append(0)
            
    return full_grid

def scroll_cycle(text):
    message_grid = construct_message_buffer(text)
    msg_width = len(message_grid[0])
    
    color_index = 0
    
    while True:
        # Pick the color for this run
        current_color = COLORS[color_index]
        
        # Determine scroll range
        for start_col in range(-WIDTH, msg_width):
            pixels.fill(BG_COLOR)
            
            for x_screen in range(WIDTH):
                col_to_draw = start_col + x_screen
                
                if 0 <= col_to_draw < msg_width:
                    for y in range(7): 
                        if message_grid[y][col_to_draw] == 1:
                            idx = get_pixel_index(x_screen, y + 1)
                            if idx is not None:
                                pixels[idx] = current_color
            
            pixels.show()
            time.sleep(0.04) # Speed
            
        # Switch color for next loop (0 -> 1 -> 2 -> 0...)
        color_index = (color_index + 1) % len(COLORS)

try:
    print("Scrolling with Color Cycle...")
    # Added spaces at end so it scrolls completely off before restarting
    scroll_cycle("Adi's Lab ") 
except KeyboardInterrupt:
    pixels.fill((0,0,0))
    pixels.show()