import keyboard
import time
import cv2
import numpy as np
from matplotlib import pyplot as plt
import pyautogui
import pydirectinput
import threading

visited_building_spots = []
free_building_spots = []

BUILDING_SPACING = 75
#BUILDING_SPACING = 50

# BUILD TIMES
'''
POWER_PLANT_BUILD_TIME = 8
BARRACKS_BUILD_TIME = 12
ORE_REFINERY_BUILD_TIME = 34
WAR_FACTORY_BUILD_TIME = 48
SERVICE_DEPOT_BUILD_TIME = 29
LIGHT_TANK_BUILD_TIME = 17
'''
# BUILD TIMES HALVED
POWER_PLANT_BUILD_TIME = 4
BARRACKS_BUILD_TIME = 6
ORE_REFINERY_BUILD_TIME = 17
WAR_FACTORY_BUILD_TIME = 24
SERVICE_DEPOT_BUILD_TIME = 14.5
LIGHT_TANK_BUILD_TIME = 9

CONFIDENCE_VAL = 0.7

def find_free_spot():
    location = [0, 0]
    free_spot_location = pyautogui.locateCenterOnScreen('12_free.png',confidence=CONFIDENCE_VAL)
    if free_spot_location != None:
        print("free_spot 12")
        location = [free_spot_location[0], free_spot_location[1]]
        location[1] -= BUILDING_SPACING
        return location
    if free_spot_location == None:
        free_spot_location = pyautogui.locateCenterOnScreen('12_free_2.png',confidence=CONFIDENCE_VAL)
    if free_spot_location != None:
        print("free_spot 12_2")
        location = [free_spot_location[0], free_spot_location[1]]
        location[1] -= BUILDING_SPACING
        return location
    if free_spot_location == None:
        free_spot_location = pyautogui.locateCenterOnScreen('3_free.png',confidence=CONFIDENCE_VAL)
    if free_spot_location != None:
        print("free_spot 3_1")
        location = [free_spot_location[0], free_spot_location[1]]
        location[0] += BUILDING_SPACING
        return location
    if free_spot_location == None:
        free_spot_location = pyautogui.locateCenterOnScreen('6_free.png',confidence=CONFIDENCE_VAL)
    if free_spot_location != None:
        print("free_spot 6_1")
        location = [free_spot_location[0], free_spot_location[1]]
        location[1] += BUILDING_SPACING
        return location
    if free_spot_location == None:
        free_spot_location = pyautogui.locateCenterOnScreen('6_free_2.png',confidence=CONFIDENCE_VAL)
    if free_spot_location != None:
        print("free_spot 6_2")
        location = [free_spot_location[0], free_spot_location[1]]
        location[1] += BUILDING_SPACING
        return location
    if free_spot_location == None:
        free_spot_location = pyautogui.locateCenterOnScreen('6_free_3.png',confidence=CONFIDENCE_VAL)
    if free_spot_location != None:
        print("free_spot 6_3")
        location = [free_spot_location[0], free_spot_location[1]]
        location[1] += BUILDING_SPACING
        return location
    if free_spot_location == None:
        free_spot_location = pyautogui.locateCenterOnScreen('6_free_4.png',confidence=CONFIDENCE_VAL)
    if free_spot_location != None:
        print("free_spot 6_4")
        location = [free_spot_location[0], free_spot_location[1]]
        location[1] += BUILDING_SPACING
        return location
    if free_spot_location == None:
        free_spot_location = pyautogui.locateCenterOnScreen('9_free_1.png',confidence=CONFIDENCE_VAL)
    if free_spot_location != None:
        print("free_spot 9_1")
        location = [free_spot_location[0], free_spot_location[1]]
        location[0] -= BUILDING_SPACING
        return location
    if free_spot_location == None:
        free_spot_location = pyautogui.locateCenterOnScreen('9_free_2.png',confidence=CONFIDENCE_VAL)
    if free_spot_location != None:
        print("free_spot 9_2")
        location = [free_spot_location[0], free_spot_location[1]]
        location[0] -= BUILDING_SPACING
        return location
    if free_spot_location == None:
        free_spot_location = pyautogui.locateCenterOnScreen('9_free_3.png',confidence=CONFIDENCE_VAL)
    if free_spot_location != None:
        print("free_spot 9_3")
        location = [free_spot_location[0], free_spot_location[1]]
        location[0] -= BUILDING_SPACING
        return location
    if free_spot_location == None:
        free_spot_location = pyautogui.locateCenterOnScreen('9_free_4.png',confidence=CONFIDENCE_VAL)
    if free_spot_location != None:
        print("free_spot 9_4")
        location = [free_spot_location[0], free_spot_location[1]]
        location[0] -= BUILDING_SPACING
        return location
    if free_spot_location == None:
        print("cannot find free spot")
    return location

def find_mcv():
    mcv_location = pyautogui.locateCenterOnScreen('mcv.png',confidence=CONFIDENCE_VAL)
    return mcv_location
def find_deployed_mcv():
    deployed_mcv_location = pyautogui.locateCenterOnScreen('deployed_mcv_grass_1.png',confidence=CONFIDENCE_VAL)
    if deployed_mcv_location == None:
        deployed_mcv_location = pyautogui.locateCenterOnScreen('deployed_mcv_grass_2.png',confidence=CONFIDENCE_VAL)
    if deployed_mcv_location == None:
        deployed_mcv_location = pyautogui.locateCenterOnScreen('deployed_mcv_grass_3.png',confidence=CONFIDENCE_VAL)
    if deployed_mcv_location == None:
        deployed_mcv_location = pyautogui.locateCenterOnScreen('deployed_mcv_grass_4.png',confidence=CONFIDENCE_VAL)
    return deployed_mcv_location
def click_mcv():
    mcv_location = pyautogui.locateCenterOnScreen('mcv.png',confidence=CONFIDENCE_VAL)
    if mcv_location == None:
        mcv_location = pyautogui.locateCenterOnScreen('mcv_grass.png',confidence=CONFIDENCE_VAL)
    if mcv_location == None:
        mcv_location = pyautogui.locateCenterOnScreen('mcv_grass2.png',confidence=CONFIDENCE_VAL)
    if mcv_location == None:
        print("cannot find mcv")
    else:
        pyautogui.moveTo(mcv_location[0], mcv_location[1])
        pyautogui.click()
        return mcv_location
def deploy_mcv():
    click_mcv()
    pyautogui.click(button='right')
def click_power_plant_menu():
    power_plant_menu_location = pyautogui.locateCenterOnScreen('power_plant_menu.png',confidence=CONFIDENCE_VAL)
    if power_plant_menu_location == None:
        power_plant_menu_location = pyautogui.locateCenterOnScreen('power_plant_menu2.png',confidence=CONFIDENCE_VAL)
    if power_plant_menu_location == None:
        power_plant_menu_location = pyautogui.locateCenterOnScreen('power_plant_menu_3.png',confidence=CONFIDENCE_VAL)
    pyautogui.moveTo(power_plant_menu_location[0], power_plant_menu_location[1])
    pyautogui.click()
    time.sleep(POWER_PLANT_BUILD_TIME)
    pyautogui.click()
def click_barracks_menu():
    barracks_menu_location = pyautogui.locateCenterOnScreen('allied_barracks_menu_1.png',confidence=CONFIDENCE_VAL)
    if barracks_menu_location == None:
        barracks_menu_location = pyautogui.locateCenterOnScreen('allied_barracks_menu_2.png',confidence=CONFIDENCE_VAL)
    pyautogui.moveTo(barracks_menu_location[0], barracks_menu_location[1])
    pyautogui.click()
    time.sleep(BARRACKS_BUILD_TIME)
    pyautogui.click()
def click_ore_menu():
    ore_menu_location = pyautogui.locateCenterOnScreen('ore_menu_1.png',confidence=CONFIDENCE_VAL)
    pyautogui.moveTo(ore_menu_location[0], ore_menu_location[1])
    pyautogui.click()
    time.sleep(ORE_REFINERY_BUILD_TIME)
    pyautogui.click()
def click_war_factory_menu():
    war_factory_menu_location = pyautogui.locateCenterOnScreen('war_factory_menu_1.png',confidence=CONFIDENCE_VAL)
    pyautogui.moveTo(war_factory_menu_location[0], war_factory_menu_location[1])
    pyautogui.click()
    time.sleep(WAR_FACTORY_BUILD_TIME)
    pyautogui.click()
def click_service_depot_menu():
    service_depot_menu_location = pyautogui.locateCenterOnScreen('service_depot_menu_1.png',confidence=CONFIDENCE_VAL)
    pyautogui.moveTo(service_depot_menu_location[0], service_depot_menu_location[1])
    pyautogui.click()
    time.sleep(SERVICE_DEPOT_BUILD_TIME)
    pyautogui.click()
def click_tank_context_menu():
    tank_context_menu_location = pyautogui.locateCenterOnScreen('tank_context_menu.png',confidence=CONFIDENCE_VAL)
    if tank_context_menu_location == None:
        tank_context_menu_location = pyautogui.locateCenterOnScreen('tank_context_menu_2.png',confidence=CONFIDENCE_VAL)
    pyautogui.moveTo(tank_context_menu_location[0], tank_context_menu_location[1])
    pyautogui.click()
def build_light_tank(amount):
    click_tank_context_menu()
    light_tank_menu_location = pyautogui.locateCenterOnScreen('light_tank_menu_1.png',confidence=CONFIDENCE_VAL)
    if light_tank_menu_location == None:
        light_tank_menu_location = pyautogui.locateCenterOnScreen('light_tank_menu_2.png',confidence=CONFIDENCE_VAL)
    pyautogui.moveTo(light_tank_menu_location[0], light_tank_menu_location[1])
    msg = "Building "+str(amount)+  " Light Tanks"
    print(msg)
    for i in range(amount):
        pyautogui.click()


print("Bot initialized")
keyboard.wait("t")
print("Starting Tank Build order")
print("Deploying MCV")
deploy_mcv()
keyboard.press('q')
keyboard.press('q')
pydirectinput.press('q')
pydirectinput.press('q')
#mcv_loc = find_deployed_mcv()
mcv_loc = pyautogui.position()
free_building_spots = [
    [mcv_loc[0], mcv_loc[1]-BUILDING_SPACING], # top
    [mcv_loc[0]+BUILDING_SPACING, mcv_loc[1]-BUILDING_SPACING], # top right
    [mcv_loc[0]+BUILDING_SPACING, mcv_loc[1]], # right
    [mcv_loc[0]+BUILDING_SPACING, mcv_loc[1]+BUILDING_SPACING], # bottom right
    [mcv_loc[0], mcv_loc[1]+BUILDING_SPACING], # bottom
    [mcv_loc[0]-BUILDING_SPACING, mcv_loc[1]+BUILDING_SPACING], # bottom left
    [mcv_loc[0]-BUILDING_SPACING, mcv_loc[1]], # left
    [mcv_loc[0]-BUILDING_SPACING, mcv_loc[1]-BUILDING_SPACING], # top left
]

def find_managed_spot():
    return free_building_spots.pop()

time.sleep(1)
print("Deploying Power Plant, 8 second wait")
click_power_plant_menu()
mcv_loc = find_deployed_mcv()
#pyautogui.moveTo(find_free_spot())
pyautogui.moveTo(find_managed_spot())
pyautogui.click()
print("Deploying Barracks")
click_barracks_menu()
mcv_loc = find_deployed_mcv()
#pyautogui.moveTo(find_free_spot())
pyautogui.moveTo(find_managed_spot())
pyautogui.click()
print("Deploying Ore Refinery")
click_ore_menu()
mcv_loc = find_deployed_mcv()
#pyautogui.moveTo(find_free_spot())
pyautogui.moveTo(find_managed_spot())
pyautogui.click()
print("Deploying War Factory")
click_war_factory_menu()
mcv_loc = find_deployed_mcv()
#pyautogui.moveTo(find_free_spot())
pyautogui.moveTo(find_managed_spot())
pyautogui.click()
print("Deploy Power Plant")
click_power_plant_menu()
mcv_loc = find_deployed_mcv()
#pyautogui.moveTo(find_free_spot())
pyautogui.moveTo(find_managed_spot())
pyautogui.click()
print("Deploying Ore Refinery")
click_ore_menu()
mcv_loc = find_deployed_mcv()
#pyautogui.moveTo(find_free_spot())
pyautogui.moveTo(find_managed_spot())
pyautogui.click()
print("Deploying Service Depot")
click_service_depot_menu()
mcv_loc = find_deployed_mcv()
#pyautogui.moveTo(find_free_spot())
pyautogui.moveTo(find_managed_spot())
pyautogui.click()

# Lets start building tanks
build_light_tank(amount=5)
time.sleep(LIGHT_TANK_BUILD_TIME*5)
pydirectinput.press('q')
