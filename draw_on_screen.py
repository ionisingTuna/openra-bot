import win32gui
import win32api
import random
import time
import math

dc = win32gui.GetDC(0)
red = win32api.RGB(255, 0, 0)

x = 1
y = 1

while True:
    x = math.floor(x)
    y = math.floor(y)
    win32gui.SetPixel(dc, x, y, red)
    time.sleep(0.0001)
    if x == 0:
        x = 1
    if y == 0:
        y = 1
    x += random.randint(0,max(math.floor(x/y),1))
    y += random.randint(0,max(math.floor(y/x),1))
    x += abs(x-(1920/2))
    y += abs(y-(1080/2))
    if x < 0 or x > 1919:
        x = 1
    y += random.randint(-1,1)
    if y < 0 or y > 1079:
        y = 1