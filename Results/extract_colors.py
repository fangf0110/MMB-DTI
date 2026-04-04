from PIL import Image
from collections import Counter
import math

def rgb_to_hex(r, g, b):
    return '#{:02x}{:02x}{:02x}'.format(r, g, b)

img = Image.open('d:\\Research\\MBG-DTI-Results\\Results\\arch.png').convert('RGB')
img.thumbnail((200, 200)) # Resize to speed up
colors = img.getcolors(maxcolors=img.size[0]*img.size[1])
colors.sort(key=lambda x: x[0], reverse=True)

extracted = []
for count, color in colors:
    r, g, b = color
    # filter out background (whites/grays/blacks)
    if r > 240 and g > 240 and b > 240: continue
    if r < 30 and g < 30 and b < 30: continue
    # difference to filter out pure grays
    if max(r,g,b) - min(r,g,b) < 20: continue
    
    # ensure it's distinct from already extracted
    distinct = True
    for er, eg, eb in extracted:
        dist = math.sqrt((r-er)**2 + (g-eg)**2 + (b-eb)**2)
        if dist < 40:
            distinct = False
            break
            
    if distinct:
        extracted.append((r,g,b))
        print(f"{rgb_to_hex(r,g,b)} - Count: {count}")
    
    if len(extracted) >= 10:
        break
