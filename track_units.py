import pyautogui
import win32gui
import win32api

dc = win32gui.GetDC(0)
red = win32api.RGB(255, 0, 0)

CONFIDENCE_VAL = 0.7
locations = []

location = [500,500]
i = 0
while True:
    i += 1
    if i % 10 == 0:
        print('i:', i)
        tank_unit_position = pyautogui.locateCenterOnScreen('tank_unit_1.png',confidence=CONFIDENCE_VAL)
        if tank_unit_position == None:
            tank_unit_position = pyautogui.locateCenterOnScreen('light_tank_unit_1.png',confidence=CONFIDENCE_VAL)
        if tank_unit_position == None:
            tank_unit_position = pyautogui.locateCenterOnScreen('light_tank_unit_2.png',confidence=CONFIDENCE_VAL)
        if tank_unit_position == None:
            tank_unit_position = pyautogui.locateCenterOnScreen('heavy_tank_unit_1.png',confidence=CONFIDENCE_VAL)
        if tank_unit_position == None:
            tank_unit_position = pyautogui.locateCenterOnScreen('heavy_tank_unit_2.png',confidence=CONFIDENCE_VAL)
        if tank_unit_position == None:
            tank_unit_position = pyautogui.locateCenterOnScreen('heavy_tank_unit_3.png',confidence=CONFIDENCE_VAL)
        if tank_unit_position == None:
            tank_unit_position = pyautogui.locateCenterOnScreen('heavy_tank_unit_4.png',confidence=CONFIDENCE_VAL)
        if tank_unit_position == None:
            tank_unit_position = pyautogui.locateCenterOnScreen('heavy_tank_unit_5.png',confidence=CONFIDENCE_VAL)
        if tank_unit_position == None:
            tank_unit_position = pyautogui.locateCenterOnScreen('ranger_unit_1.png',confidence=CONFIDENCE_VAL)
        if tank_unit_position == None:
            tank_unit_position = (15,15)
        location = [tank_unit_position[0],tank_unit_position[1]]
        if tank_unit_position != None:
            pyautogui.moveTo(location[0], location[1])
            pyautogui.click()
        if tank_unit_position[0] < 15:
            location[0] = 500
        if tank_unit_position[1] < 15:
            location[1] = 500
        if tank_unit_position[0] > 1900:
            location[0] = 500
        if tank_unit_position[1] > 1000:
            location[1] = 500
    print(location)
    locations.append(location)
    for loc in locations:
        win32gui.SetPixel(dc, loc[0], loc[1], red)
        win32gui.SetPixel(dc, loc[0]+1, loc[1]+1, red)
        win32gui.SetPixel(dc, loc[0]+2, loc[1]+2, red)
        win32gui.SetPixel(dc, loc[0]+3, loc[1]+3, red)
        win32gui.SetPixel(dc, loc[0]+4, loc[1]+4, red)
