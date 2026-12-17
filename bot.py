import keyboard
import time
import pyautogui
import pydirectinput

# Note: opencv-python must be installed for confidence-based template
# matching in pyautogui, but it does not need to be imported here.

visited_building_spots = []
free_building_spots = []

BUILDING_SPACING = 75
#BUILDING_SPACING = 50

# BUILD TIMES (halved vs. the in-game defaults, which are kept below)
'''
POWER_PLANT_BUILD_TIME = 8
BARRACKS_BUILD_TIME = 12
ORE_REFINERY_BUILD_TIME = 34
WAR_FACTORY_BUILD_TIME = 48
SERVICE_DEPOT_BUILD_TIME = 29
LIGHT_TANK_BUILD_TIME = 17
'''
POWER_PLANT_BUILD_TIME = 4
BARRACKS_BUILD_TIME = 6
ORE_REFINERY_BUILD_TIME = 17
WAR_FACTORY_BUILD_TIME = 24
SERVICE_DEPOT_BUILD_TIME = 14.5
LIGHT_TANK_BUILD_TIME = 9

CONFIDENCE_VAL = 0.7

def locate_first(templates):
    """Return the centre of the first template found on screen, else None."""
    for template in templates:
        location = pyautogui.locateCenterOnScreen(template, confidence=CONFIDENCE_VAL)
        if location is not None:
            return location
    return None

def require(location, what):
    """Abort with a clear message when a template cannot be found."""
    if location is None:
        raise SystemExit("cannot find " + what + " on screen; aborting build order")
    return location

def find_free_spot():
    """Find a free building spot next to an existing building, or None."""
    for template, dx, dy in [
        ('12_free.png', 0, -BUILDING_SPACING),
        ('12_free_2.png', 0, -BUILDING_SPACING),
        ('3_free.png', BUILDING_SPACING, 0),
        ('6_free.png', 0, BUILDING_SPACING),
        ('6_free_2.png', 0, BUILDING_SPACING),
        ('6_free_3.png', 0, BUILDING_SPACING),
        ('6_free_4.png', 0, BUILDING_SPACING),
        ('9_free_1.png', -BUILDING_SPACING, 0),
        ('9_free_2.png', -BUILDING_SPACING, 0),
        ('9_free_3.png', -BUILDING_SPACING, 0),
        ('9_free_4.png', -BUILDING_SPACING, 0),
    ]:
        free_spot_location = pyautogui.locateCenterOnScreen(template, confidence=CONFIDENCE_VAL)
        if free_spot_location is not None:
            print("free_spot " + template)
            return [free_spot_location[0] + dx, free_spot_location[1] + dy]
    print("cannot find free spot")
    return None

def find_mcv():
    mcv_location = pyautogui.locateCenterOnScreen('mcv.png',confidence=CONFIDENCE_VAL)
    return mcv_location
def find_deployed_mcv():
    return locate_first([
        'deployed_mcv_grass_1.png',
        'deployed_mcv_grass_2.png',
        'deployed_mcv_grass_3.png',
        'deployed_mcv_grass_4.png',
    ])
def click_mcv():
    mcv_location = locate_first(['mcv.png', 'mcv_grass.png', 'mcv_grass2.png'])
    if mcv_location is None:
        print("cannot find mcv")
    else:
        pyautogui.moveTo(mcv_location[0], mcv_location[1])
        pyautogui.click()
        return mcv_location
def deploy_mcv():
    if click_mcv() is not None:
        pyautogui.click(button='right')
def click_power_plant_menu():
    power_plant_menu_location = require(locate_first([
        'power_plant_menu.png',
        'power_plant_menu2.png',
        'power_plant_menu_3.png',
    ]), "the power plant menu icon")
    pyautogui.moveTo(power_plant_menu_location[0], power_plant_menu_location[1])
    pyautogui.click()
    time.sleep(POWER_PLANT_BUILD_TIME)
    pyautogui.click()
def click_barracks_menu():
    barracks_menu_location = require(locate_first([
        'allied_barracks_menu_1.png',
        'allied_barracks_menu_2.png',
    ]), "the barracks menu icon")
    pyautogui.moveTo(barracks_menu_location[0], barracks_menu_location[1])
    pyautogui.click()
    time.sleep(BARRACKS_BUILD_TIME)
    pyautogui.click()
def click_ore_menu():
    ore_menu_location = require(locate_first(['ore_menu_1.png']), "the ore refinery menu icon")
    pyautogui.moveTo(ore_menu_location[0], ore_menu_location[1])
    pyautogui.click()
    time.sleep(ORE_REFINERY_BUILD_TIME)
    pyautogui.click()
def click_war_factory_menu():
    war_factory_menu_location = require(locate_first(['war_factory_menu_1.png']), "the war factory menu icon")
    pyautogui.moveTo(war_factory_menu_location[0], war_factory_menu_location[1])
    pyautogui.click()
    time.sleep(WAR_FACTORY_BUILD_TIME)
    pyautogui.click()
def click_service_depot_menu():
    service_depot_menu_location = require(locate_first(['service_depot_menu_1.png']), "the service depot menu icon")
    pyautogui.moveTo(service_depot_menu_location[0], service_depot_menu_location[1])
    pyautogui.click()
    time.sleep(SERVICE_DEPOT_BUILD_TIME)
    pyautogui.click()
def click_tank_context_menu():
    tank_context_menu_location = require(locate_first([
        'tank_context_menu.png',
        'tank_context_menu_2.png',
    ]), "the tank context menu icon")
    pyautogui.moveTo(tank_context_menu_location[0], tank_context_menu_location[1])
    pyautogui.click()
def build_light_tank(amount):
    click_tank_context_menu()
    light_tank_menu_location = require(locate_first([
        'light_tank_menu_1.png',
        'light_tank_menu_2.png',
    ]), "the light tank menu icon")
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
    if not free_building_spots:
        raise SystemExit("ran out of managed building spots; aborting build order")
    return free_building_spots.pop()

time.sleep(1)
print("Deploying Power Plant, " + str(POWER_PLANT_BUILD_TIME) + " second wait")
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
