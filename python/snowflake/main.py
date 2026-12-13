import math
import numpy as np
from PIL import Image

W = H = 400

cx, cy = 120.0, 120.0          
a, b   = 50.0, 30.0         
theta  = np.deg2rad(45.0)

ct, st = np.cos(theta), np.sin(theta)

img = np.full((H, W), 255, dtype=np.uint8)

def isBlack(x,y):
    black = False

    if 0.5*x + 0.25*y > 100: #граница
        black = True
    
    if x+y<25: #центральный вырез
        black = True

    if (x+y>50) and (x+2*y<75): #угловой вырез
        black = True
    
    dx, dy = x - cx, y - cy # эллипс
    xr =  dx*ct + dy*st
    yr = -dx*st + dy*ct
    if (xr/a)**2 + (yr/b)**2 <= 1.0:
        black = True

    return black

r11 = -1/2
r12 = -math.sqrt(3)/2
r21 = math.sqrt(3)/2
r22 = -1/2

for i in range(H):            
    for j in range(W):        
        x = j - 200
        y = 200 - i
        
        for k in range(6):
            if((y>=-math.sqrt(3)*x) and (y<= math.sqrt(3)*x)):
                print(k)
                break
            else:
                xn = x*r11 + y*r12
                yn = x*r21 + y*r22
                x = xn
                y = yn
        if(y<0):
            y=-y
        black = isBlack(x,y)
        if black:
            img[i, j] = 0

Image.fromarray(img, mode="L").save("out.png")
print("saved out.png")
