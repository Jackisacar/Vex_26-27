#region VEXcode Generated Robot Configuration
from vex import *
import urandom
import math

# Brain should be defined by default
brain=Brain()

# Make random actually random
def initializeRandomSeed():
    wait(100, MSEC)
    random = brain.battery.voltage(MV) + brain.battery.current(CurrentUnits.AMP) * 100 + brain.timer.system_high_res()
    urandom.seed(int(random))
      
# Set random seed 
initializeRandomSeed()

def play_vexcode_sound(sound_name):
    # Helper to make playing sounds from the V5 in VEXcode easier and
    # keeps the code cleaner by making it clear what is happening.
    print("VEXPlaySound:" + sound_name)
    wait(5, MSEC)

# add a small delay to make sure we don't print in the middle of the REPL header
wait(200, MSEC)
# clear the console to make sure we don't have the REPL in the console
print("\033[2J")

#endregion VEXcode Generated Robot Configuration


brain = Brain()
overide = False
brain.screen.draw_image_from_file("7187g.png", 0, 0)
startcheck = False
# Controler setup
c1 = Controller(PRIMARY) # Controller 1 setup (Primary is the argument)
c2 = Controller(PARTNER) # Controller 2 Does not have prioity

# Define motors by this order:  Port, Gear Ratio, Reversed y/n  -------> Green is left, Red is Right <---------
MR = Motor(Ports.PORT3, GearSetting.RATIO_6_1, False) # Middle right
FR = Motor(Ports.PORT1, GearSetting.RATIO_6_1, False) # Front right
BR = Motor(Ports.PORT6, GearSetting.RATIO_6_1, False) # Back right
ML = Motor(Ports.PORT4, GearSetting.RATIO_6_1, False) # Middle left
FL = Motor(Ports.PORT2, GearSetting.RATIO_6_1, False) # Front left
BL = Motor(Ports.PORT11, GearSetting.RATIO_6_1, False) # Back left

IN = Motor(Ports.PORT19, False) # Front intake
CL = Motor(Ports.PORT5, False) # Claw 
FBR = Motor(Ports.PORT16, True) # Four Bar Right Side
FBL = Motor(Ports.PORT17, False) # Four bar Left Side

# Odometry setup

ROTX = Rotation(Ports.PORT12, False)   
ROTY = Rotation(Ports.PORT14, False)   
IMU = Inertial(Ports.PORT20)

# Arm Potentiometer 
ArmPotent = Potentiometer(brain.three_wire_port.a)
leftvoltagecurve = -1 # This is here to adjust the speed of each side
rightvoltagecurve = 0 

LeftDriveMotors = (FL, ML, BL)
RightDriveMotors = (FR, MR, BR)
DriveMotors = LeftDriveMotors + RightDriveMotors
MaxTemp = 55.0
DisabledMotors = []
TEMPERATURE_CHECK_INTERVAL = 1000

def MotorDisabled(motor):
    for disabled in DisabledMotors:
        if motor is disabled:
            return True
    return False

# Disables hot motors...
def DisableHotMotors(motors, opposite_motors):
    #Checks every motor, I need better variable names
    for motor in motors:
        if MotorDisabled(motor):
            continue
        if motor.temperature(TemperatureUnits.CELSIUS) < MaxTemp:
            continue

        opposite_motor = None
        hottest_temp = None
        for candidate in opposite_motors:
            if MotorDisabled(candidate):
                continue
            candidate_temp = candidate.temperature(TemperatureUnits.CELSIUS)
            #Complex IF statement, according to vex forms
            if hottest_temp is None or candidate_temp > hottest_temp:
                opposite_motor = candidate
                hottest_temp = candidate_temp

        if opposite_motor is not None:
            DisabledMotors.append(motor)
            DisabledMotors.append(opposite_motor)

def UpdateTemperatre():
    DisableHotMotors(LeftDriveMotors, RightDriveMotors)
    DisableHotMotors(RightDriveMotors, LeftDriveMotors)

def SetMotors(motors, speed=None):
    for motor in motors:
        if MotorDisabled(motor):
            motor.stop(COAST)
        elif speed is None:
            motor.stop(HOLD)
        else:
            motor.spin(REVERSE, speed, VOLT)

# Keeps the temp 2 digits so the rows are always the same length (no clear_row needed)
def TempText(motor):
    temp = str(int(motor.temperature(TemperatureUnits.CELSIUS)))
    if len(temp) < 2:
        temp = " " + temp
    return temp

LastTempRows = ["", "", ""]

# Only prints a row if it changed, controller screen goes over the radio and was causing lag
def PrintRow(row, text):
    if LastTempRows[row - 1] == text:
        return
    LastTempRows[row - 1] = text
    c2.screen.set_cursor(row, 1)
    c2.screen.print(text)

def PrintDriveTemperatures():
    #Prints a little screen on the 2nd controller with temps
    PrintRow(1, "FL:" + TempText(FL) + "C FR:" + TempText(FR) + "C")
    PrintRow(2, "ML:" + TempText(ML) + "C MR:" + TempText(MR) + "C")
    PrintRow(3, "BL:" + TempText(BL) + "C BR:" + TempText(BR) + "C")

def MonitorDriveTemperatures():
    while True:
        wait(TEMPERATURE_CHECK_INTERVAL, MSEC)
        UpdateTemperatre()
        wait(5, MSEC) # Lets the drive loop run in between
        PrintDriveTemperatures()

temperature_monitor = None

# Creates the function to call drivetrain movement
def movement(leftspeed, rightspeed):
    if leftspeed == 0 and rightspeed == 0:
        stopp()
        return
# Vex forms said to use "SetMotors" as they respond faster
    SetMotors(LeftDriveMotors, leftspeed + leftvoltagecurve)
    SetMotors(RightDriveMotors, rightspeed + rightvoltagecurve)
    
# Stop simpliy stops all drivetrain movement

def stopp():
    SetMotors(DriveMotors)
#This is for coding dont acutally change it, this is to keep the same program instead of splitting
side = "Left"
#Left/Right
def autostuff():
    pass

# States the overide conditions on the controller
def overidecontrol():
    global overide
    next_overide = overide
    if c2.buttonX.pressing():
        next_overide = True
    if c1.buttonX.pressing():
        next_overide = False
    if next_overide == overide:
        return

    overide = next_overide
    message = "C2 control" if overide else "C1 in control"
    c1.screen.clear_row(3)
    c2.screen.clear_row(3)
    c1.screen.set_cursor(3, 1)
    c2.screen.set_cursor(3, 1)
    c1.screen.print(message)
    c2.screen.print(message)
def controls():
    # Claw
    if c1.buttonL1.pressing() or c2.buttonL1.pressing():
        CL.spin(FORWARD, 5.5, VOLT)
    elif c1.buttonL2.pressing() or c2.buttonL2.pressing():
        CL.spin(REVERSE, 5.5, VOLT)
    else:
        CL.stop(HOLD)

    # Four bar
    if c1.buttonR1.pressing() or c2.buttonR1.pressing():
        FBR.spin(FORWARD, 13, VOLT)
        FBL.spin(FORWARD, 13, VOLT)
    elif c1.buttonR2.pressing() or c2.buttonR2.pressing():
        # Adjust voltage to change lowering speed of four bar, Higher voltage = faster, Lower voltage = slower
        FBR.spin(REVERSE, 13, VOLT)
        FBL.spin(REVERSE, 13, VOLT)
    else:
        FBR.stop(HOLD)
        FBL.stop(HOLD)
def autonomous():
    startcheck = True
    autostuff()
#BTW this is the stuff that happens during driver control
def user_control():
    global temperature_monitor
    # Makes sure velocityis maxed (We use voltage to curve instead of velocity percentage)
    MR.set_velocity(100, PERCENT)
    ML.set_velocity(100, PERCENT)
    FL.set_velocity(100, PERCENT)
    FR.set_velocity(100, PERCENT)
    BR.set_velocity(100, PERCENT)
    BL.set_velocity(100, PERCENT)
    DisabledMotors[:] = []
    startcheck = False 
    # Already drawn at the start, loading it again here slows down the start of driver
    # brain.screen.clear_screen()
    # brain.screen.draw_image_from_file("7187g.png", 0, 0)
    #MultiThreading (Test Before Final)
    # Only start it once, otherwise it makes a 2nd thread
    if temperature_monitor is None:
        temperature_monitor = Thread(MonitorDriveTemperatures)
    while True:
        # Gives C1 Control unless a overide is set
        if overide == True:
            Lat = c2.axis1.position() / 100 * 12
            horizontal= c2.axis3.position() / 100 *12 
            Leftside = Lat + horizontal
            Rightside = Lat - horizontal
            movement(Leftside,Rightside)
        else:
            Lat = c1.axis1.position() / 100 * 12
            horizontal= c1.axis3.position() / 100 *12 
            Leftside = Lat + horizontal
            Rightside = Lat - horizontal
            movement(Leftside,Rightside)
        overidecontrol()
        controls()

        wait(10, MSEC)

# From here on is odemetry setup...
DIAMETER = 2.0  # Inches
CIRCUMFRENCE = DIAMETER * math.pi
X = 0.0
Y = 0.0
LXD = 0.0
LYD = 0.0
ROTX.reset_position()
ROTY.reset_position()
IMU.calibrate()
#While loop for The interal sensor to calibrate
while IMU.is_calibrating():
    wait(20, MSEC)
wait(100, MSEC)
def update():
    global X
    global Y
    global LXD
    global LYD
    XD = (ROTX.position(DEGREES) / 360.0) * CIRCUMFRENCE
    YD = (ROTY.position(DEGREES) / 360.0) * CIRCUMFRENCE
    # Change since last update
    deltaX = XD - LXD
    deltaY = YD - LYD
    # Save current values
    LXD = XD
    LYD = YD
    # Convert heading to radians
    heading = math.radians(IMU.heading())
    # Convert robot velocity to field relative position
    fieldX = deltaX * math.cos(heading) + deltaY * math.sin(heading)
    fieldY = deltaY * math.cos(heading) - deltaX * math.sin(heading) 
    # Update position 
    X += fieldX
    Y += fieldY
def getX():
    return X
def getY():
    return Y
def getHeading():
    return IMU.heading()
def reset():
    global X
    global Y
    global LXD
    global LYD
    X = 0.0
    Y = 0.0
    ROTX.reset_position()
    ROTY.reset_position()
    LXD = 0.0
    LYD = 0.0

comp = Competition(user_control, autonomous)


