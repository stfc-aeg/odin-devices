"""
    Manual: https://support.arctic.de/fan-controller
"""

import os


class Fan():
    def __init__(self, maxSpeed = 0, minSpeed = 0):
        self.maxSpeed = maxSpeed
        self.minSpeed = minSpeed
        
class ArcticFanController():
    def __init__(
            self,
            hardwareDeviceIndex = -1,
            fan1 = Fan(),
            fan2 = Fan(),
            fan3 = Fan(),
            fan4 = Fan(),
            fan5 = Fan(),
            fan6 = Fan(),
            fan7 = Fan(),
            fan8 = Fan(),
            fan9 = Fan(),
            fan10 = Fan(),
        ):
        if hardwareDeviceIndex == -1:
            self.getHardwareDeviceIndex()
        else:
            self.hardwareDeviceIndex = hardwareDeviceIndex
        self.fans = {
            1: fan1,
            2: fan2,
            3: fan3,
            4: fan4,
            5: fan5,
            6: fan6,
            7: fan7,
            8: fan8,
            9: fan9,
            10: fan10,
        }
        
    def getHardwareDeviceIndex(self):
        files = os.listdir("/sys/class/hwmon")
        for file in files:
            if os.path.isfile("/sys/class/hwmon/" + file + "/name"):
                with open("/sys/class/hwmon/" + file + "/name") as f:
                    contents = f.read().strip()
                    if contents == "arctic_fan":
                        self.hardwareDeviceIndex = os.path.basename(file)[5:]
                        return
        raise Exception("No hwmon driver for arctic_fan found. Check 'dmesg | tail' and that the module is loaded.")
            
    def read_pwm(self, index, debug=False):
        if debug:
            print("Reading file /sys/class/hwmon/hwmon" + str(self.hardwareDeviceIndex) + '/pwm' + str(index))
        with open('/sys/class/hwmon/hwmon' + str(self.hardwareDeviceIndex) + '/pwm' + str(index)) as f:
            return int(f.read().strip())
        
    def get_pwm_as_percent(self, index, debug=False):
        value = self.read_pwm(index, debug)
        return value*100/255

    def read_rpm(self, index, debug=False):
        if debug:
            print("Reading file /sys/class/hwmon/hwmon" + str(self.hardwareDeviceIndex) + '/fan' + str(index) + '_input')
        with open('/sys/class/hwmon/hwmon' + str(self.hardwareDeviceIndex) + '/fan' + str(index) + '_input') as f:
            return  float(f.read().strip())

    def write_pwm(self, index, pwm, debug=False):
        if debug:
            print("Writing " + str(pwm) + " to file /sys/class/hwmon/hwmon" + str(self.hardwareDeviceIndex) + '/pwm' + str(index))
        with open('/sys/class/hwmon/hwmon' + str(self.hardwareDeviceIndex) + '/pwm' + str(index), "w") as f:
            f.write(str(pwm))
            
    def write_pwm_percent(self, index, pwm_percent, debug=False):
        value = round(pwm_percent*255/100)
        self.write_pwm(index, value, debug)

    def write_rpm(self, index, rpm, debug=False):
        if self.fans[index].maxSpeed <= 0:
            pwm = ((rpm - self.fans[index].minSpeed)/(self.fans[index].maxSpeed - self.fans[index].minSpeed)) * 225
            pwm = round(pwm)
            self.write_pwm(index, pwm, debug)
        else:
            raise Exception("Cannot set RPM of fan " + str(index) + " without a max speed being set for it.")

