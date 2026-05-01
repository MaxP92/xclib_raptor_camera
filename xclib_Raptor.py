# -*- coding: utf-8 -*-
"""
Created on Mon Dec 22 09:58:33 2025

@author: Maxime PINSARD
for Raptor Ninox 640 with PIXI XCLIB

TODO : clean the different functions to read/write
unused functions
"""

import sys, os, time 
import numpy as np

mainpath = r'C:\Users\ ' # if os.path.exists('C:\\Users\\Manip\\miniconda3')  else (preseau if os.path.exists(preseau)  )
# sys.path.append(mainpath )

os.chdir(mainpath)

import xclib
#from xclibex1 import *

try: print(os.path.abspath(__file__) )
except: pass


''' in XCLIB ex2.cpp

EXIST :
* xclib.pxd_setContrastBrightness(UNITSMAP, pxd_getContrast(1), UnScroll(b, -100.0, 100.0));
* err = pxd_setAdcGainOffset(UNITSMAP, 0, UnScroll(b, 0, 6), pxd_getAdcOffsetA(1), pxd_getAdcGainB(1), pxd_getAdcOffsetB(1));

* pxd_goAbortLive(UNITSMAP);
	else
	 *   pxd_goUnLive(UNITSMAP);
 
 * err = pxd_setHueSaturation(UNITSMAP, UnScroll(h, -90.0, +90.0), pxd_getUGain(UNITSMAP), pxd_getVGain(UNITSMAP));

in xclib_ex.cpp

aspect = pxd_imageAspectRatio();
	    if (aspect == 0.0)
		aspect = 1.0;
	    scalex = windImage[0].se.x/(double)pxd_imageXdim();
	    scaley = windImage[0].se.y/((double)pxd_imageYdim()
                             
  PIXCI pci express card ?
14bits max,  640x512 px, de 0.4 à 1.7 um de   wavelength   
 
pxd_setBlackLevel(1<<unit, val )

'''

IMAGEFILE_DIR = r'C:\Users\Manip\Desktop'
fmt_manual = IMAGEFILE_DIR + r'\ninox640_noALC.fmt'
fmt_auto = IMAGEFILE_DIR + r'\ninox640_ALC.fmt'
    
# -------------------------
# Fixed commands from Excel
# -------------------------

CMD_GET_SYSTEM_STATUS = b"\x49\x50"
CMD_SET_SYSTEM_STATUS_ENABLE_EPROM = b"\x4F\x13\x50"
CMD_SET_SYSTEM_STATUS_DISABLE_EPROM = b"\x4F\x12\x50\x4D"

CMD_GET_MANUFACTURER_DATA_1 = b"\x53\xAE\x05\x01\x00\x00\x02\x00\x50\xAB"
CMD_GET_MANUFACTURER_DATA_2 = b"\x53\xAF\x12\x50\BE" # is there really a \BE ??

# Temperature read commands
CMD_TEMP_READ_1 = b"\x53\xE0\x01\x6E\x50"
CMD_TEMP_READ_2 = b"\x53\xE1\x01\x50"
CMD_TEMP_READ_3 = b"\x53\xE0\x01\x6F\x50"
CMD_TEMP_READ_4 = b"\x53\xE1\x01\x50"

# TEC
CMD_TEC_ENABLE = b"\x53\xE0\x02\x00\x01\x50"
# Setpoint is variable → wrapper below

# NUC (Non Uniformity Correction) modes
CMD_NUC_RAW = b"\x53\xE0\x02\xF9\x40\x50"
CMD_NUC_OFFSET_BP = b"\x53\xE0\x02\xF9\x00\x50"
CMD_NUC_OFFSET_GAIN_BP = b"\x53\xE0\x02\xF9\x20\x50"
CMD_NUC_OFFSET_GAIN_DARK_BP = b"\x53\xE0\x02\xF9\x60\x50"
CMD_NUC_GET = b"\x53\xE0\x01\xF9\x50"
 

nuc_c = [ 'raw', 'Offset+Bad_px', 'Offset+Bad_px+Gain', 'Offset+Bad_px+Gain+Dark' ]

# Gain / Trigger
CMD_GAIN_HIGH = b"\x53\xE0\x02\xF2\x06\x50"
CMD_GAIN_LOW = b"\x53\xE0\x02\xF2\x00\x50"
CMD_EXT_TRIGGER_HIGH = b"\x53\xE0\x02\xF2\x46\x50"
CMD_EXT_TRIGGER_LOW = b"\x53\xE0\x02\xF2\x40\x50"

CMD_GAIN_HI_1 = b"\x53\xE0\x01\xC6\x50"
CMD_GAIN_LO_1 = b"\x53\xE1\x01\x50"
CMD_GAIN_HI_2 = b"\x53\xE0\x01\xC7\x50"
CMD_GAIN_LO_2 = b"\x53\xE1\x01\x50"

CMD_GAIN_TRIG_R = b"\x53\xE0\x01\xF2\x50"

CMD_EXP_EE = b"\x53\xE0\x01\xEE\x50"
# CMD_EXP_E1 = b"\x53\xE1\x01\x50"
CMD_EXP_EF = b"\x53\xE0\x01\xEF\x50"
# CMD_EXP_EF1 = b"\x53\xE1\x01\x50"
CMD_EXP_F0 = b"\x53\xE0\x01\xF0\x50"
CMD_EXP_R = b"\x53\xE1\x01\x50"
CMD_EXP_F1 = b"\x53\xE0\x01\xF1\x50"
# CMD_EXP_F2 = b"\x53\xE1\x01\x50"

CMD_FR_DD = b"\x53\xE0\x01\xDD\x50"
# CMD_EXP_R = b"\x53\xE1\x01\x50"
CMD_FR_DE = b"\x53\xE0\x01\xDE\x50"
CMD_FR_DF = b"\x53\xE0\x01\xDF\x50"
CMD_FR_E0 = b"\x53\xE0\x01\xE0\x50"

CMD_ALC_FanOff =  b"\x53\xE0\x02\x00\x83\x50" # ALC ON (auto exposure & auto gain) & Fan OFF & TEC ON
CMD_noALC_FanOff = b"\x53\xE0\x02\x00\x81\x50" # ALC OFF (auto exposure & auto gain) & Fan OFF & TEC ON
CMD_ALC_FanOn = b"\x53\xE0\x02\x00\x87\x50" # ALC ON (auto exposure & auto gain) & Fan ON & TEC ON
CMD_noALC_FanOn = b"\x53\xE0\x02\x00\x85\x50" # ALC OFF (auto exposure & auto gain) & Fan ON & TEC ON

CLOCK_FREQ = 40_000_000  # 40 MHz
TIMEOUT = .500    # sec
     
buffer_index=1
# aoi=None # for now
colorspace="Grey"

def tuple_to_hex(data):
    out = []
    for item in data:
        if isinstance(item, int):
            out.append(f"{item:02X}")
        elif isinstance(item, (bytes, bytearray)):
            out.extend(f"{b:02X}" for b in item)
        else:
            raise TypeError(f"Unsupported type: {type(item)}")
    return " ".join(out)

def bytes_to_hex_string(b):
    return ''.join(f'\\x{byte:02X}' for byte in b)
    
# def getmandat(umap, buf1 = CMD_GET_MANUFACTURER_DATA_1, buf2=CMD_GET_MANUFACTURER_DATA_2 ):
    
#     xclib.pxd_serialFlush(0x1, 0, 1, 1)
    
#     n=xclib.pxd_serialWrite(umap , 0, buf1 )
#     time.sleep(0.3)
#     buf = bytearray(8) ; r = xclib.pxd_serialRead(umap, 0, buf )
#     print(tuple_to_hex( bytes(buf[:r]) ) )
    
#     time.sleep(0.3)
#     n=xclib.pxd_serialWrite(umap , 0, buf2)
#     time.sleep(0.3)
#     buf = bytearray(16) ; r = xclib.pxd_serialRead(umap, 0, buf )
#     print(tuple_to_hex( bytes(buf[:r]) ) )
    
    
def CommandPacket(cmnd, resp) : # bytearray's

    # Flushing the port receieve queue is suggested.
    xclib.pxd_serialFlush(0x1, 0, 1, 1)

    # Send the command
    xclib.pxd_serialWrite(0x1, 0, cmnd)

    # Read response
    n = 1
    if resp != None :
        n = n + len(resp)
    tstart = time.time()
    while tstart+TIMEOUT > time.time() :
        avail = xclib.pxd_serialRead(0x1, 0, bytearray(0))
        if avail >= n :
            if resp != None :
                xclib.pxd_serialRead(0x1, 0, resp)
            status = bytearray(1)
            xclib.pxd_serialRead(0x1, 0, status)
            if status[0] == 0x50 : return(0)
            if status[0] >= 0x50 and status[0] <= 0x5F :
                return(status[0] & 0xFF)
            return(-3)          # invalid response
        time.sleep(.005)
    return(-1)                  # no response to command


####
#
# Send command or query with verbose error messages
#
def SendCommandAndReport(cmnd, resp) : # bytearrays
    ret = CommandPacket(cmnd, resp)
    if ret == -1 : print("No response to command")
    if ret == -2 : print("port not open")
    if ret == -3 : print("Invalid response to command")
    if ret == -4 : print("Serial IO Exception")
    if ret > 0   : print("Error response to command: %d" % (ret))
    return(ret)
    
#
# Set camera register
#
def SendRegister(regadrs, regdata) :    # integers

    cmnd = [0x53, 0xE0, 0x02, regadrs, regdata, 0x50 ]
    ret = SendCommandAndReport(bytearray(cmnd), None)
    return(ret)


####
#
# Shortcut to send command which queries one byte,
# returning the value read, or an error code.
#
def SendQuery1(cmnd) :  # bytearray
    data = bytearray(1)

    ret = SendCommandAndReport(cmnd, data)
    if ret < 0 : return(-1)
    if ret != 0 : return(-ret)  # camera responded but with error code
    return(data[0] & 0xFF)      # value is never sign extended!


####
#
# Read camera register
# Returns <0 for error, or value between 0x00 and 0xFF
#
def QueryRegister(regadrs) :    # integer


    setadrs  = [ 0x53, 0xE0, 0x01, regadrs, 0x50 ]
    readadrs = [ 0x53, 0xE1, 0x01, 0x50 ]
    ret = SendCommandAndReport(bytearray(setadrs), None)
    if ret != 0 : return(ret)
    return(SendQuery1(bytearray(readadrs)))

####

def SetCameraSystemStatus(InitMode, DisableEepromComm) : # booleans

    # Option bits (2nd byte of command):
    # ACK enabled (bit 4)
    # FPGA enabled (bit 1)
    # EEPROM comm disabled (bit 0)
    # CHKSUM enable? (bit 6)
    # The Owl & Ninox don't use the EEPROM comm bit. ?
    #
    buf = bytearray([0x4F, 0x13, 0x50])

    # if OSPREY :
    #     if DisableEepromComm : buf[1] |= 0x01

    if InitMode :
        # Current status unknown! Always add checksum byte!
        bufx = bytearray(4)
        bufx[0] = buf[0]
        bufx[1] = buf[1]
        bufx[2] = buf[2]
        bufx[3] = bufx[0] ^ bufx[1] ^ bufx[2]  # compute checksum
        SendCommandAndReport(bufx,None)

    SendCommandAndReport(buf, None)


####
#
# Read and report serial number.
# On most cameras, the serial number is also
# read as part of manufacturing info.
#
def ReadSerialNumber() :
    buf1 =  [ 0x53, 0xAE, 0x05, 0x01, 0x00, 0x00, 0x02, 0x00, 0x50 ]
    buf2 =  [ 0x53, 0xAF, 0x02, 0x50 ]
    data = bytearray(2)

    SetCameraSystemStatus(False, True)
    SendCommandAndReport(bytearray(buf1), None)
    SendCommandAndReport(bytearray(buf2), data)
    SetCameraSystemStatus(False, False)
    print("Serial = %d" %  ( (data[0] + data[1]*256) ) )

#
# Read & report manufacturing info.
#
# Some cameras do not provide this info.
#
# In addition to serial number & build info,
# this reads and saves the camera-unique temperature
# conversion constants.
#
def ReportManufacturingInfo(data) : # bytearray
    print("Serial = %d" % ( (data[0] + data[1])*256))
    print("Build  = %.2d/%.2d/%.2d  %c%c%c%c%c" % (data[2], data[3], data[4],
                            data[5], data[6], data[7], data[8], data[9]))
    adcCal0   = data[11]*256 + data[10]
    adcCal40  = data[13]*256 + data[12]
    dacCal0   = data[15]*256 + data[14]
    dacCal40  = data[17]*256 + data[16]
    
    return adcCal0, adcCal40, dacCal0, dacCal40

####
#
def ReadManufacturingInfo() :
    
    buf1 =  [ 0x53, 0xAE, 0x05, 0x01, 0x00, 0x00, 0x02, 0x00, 0x50 ]
    buf2 =  [ 0x53, 0xAF, 0x12, 0x50 ]
    data = bytearray(18)

    SetCameraSystemStatus(False, True)
    SendCommandAndReport(bytearray(buf1), None)
    ret = SendCommandAndReport(bytearray(buf2), data)
    if ret == 0 :
        adcCal0, adcCal40, dacCal0, dacCal40 = ReportManufacturingInfo(data)
        
        return adcCal0, adcCal40, dacCal0, dacCal40
        
    else :
        print("Can't read manufacturing info")
    SetCameraSystemStatus(False, False)
    
    
# Read CCD temp.
# Needs manufacturing data.
# See note elsewhere about reading a 16 bit value from two registers.
#
'''
def SetExposure(exposure) : # float, seconds

    if OSPREY :
        digitalnumber = round(exposure * 80.0E6)
        SendRegister(0xEE, (digitalnumber>>24) & 0xFF)
        SendRegister(0xEF, (digitalnumber>>16) & 0xFF)
        SendRegister(0xF0, (digitalnumber>> 8) & 0xFF)
        SendRegister(0xF1, (digitalnumber>> 0) & 0xFF) # updated on LSB write!
    if NINOX640 :
        digitalnumber = round(exposure * 40.0E6)
        SendRegister(0xEE, (digitalnumber>>24) & 0xFF)
        SendRegister(0xEF, (digitalnumber>>16) & 0xFF)
        SendRegister(0xF0, (digitalnumber>> 8) & 0xFF)
        SendRegister(0xF1, (digitalnumber>> 0) & 0xFF) # updated on LSB write!
    if OWL640MINI :
        digitalnumber = round(exposure * 40.0E6)
        SendRegister(0x28, (digitalnumber>>24) & 0xFF)
        SendRegister(0x29, (digitalnumber>>16) & 0xFF)
        SendRegister(0x2A, (digitalnumber>> 8) & 0xFF)
        SendRegister(0x2B, (digitalnumber>> 0) & 0xFF) # updated on LSB write!
    if OWL640SWIR :
        digitalnumber = round(exposure * 72.0E6)
        SendRegister(0xEE, (digitalnumber>>24) & 0xFF)
        SendRegister(0xEF, (digitalnumber>>16) & 0xFF)
        SendRegister(0xF0, (digitalnumber>> 8) & 0xFF)
        SendRegister(0xF1, (digitalnumber>> 0) & 0xFF) # updated on LSB write!


####
#
# Set frame period/rate.
# Cameras may use different registers for frame period
# and different constants to convert from seconds
# to the register values.
#
def SetFramePeriod(period) : # float, seconds
    if OSPREY :
        digitalnumber = round(period * 80.0E6)
        SendRegister(0xDD, (digitalnumber>>24) & 0xFF)
        SendRegister(0xDE, (digitalnumber>>16) & 0xFF)
        SendRegister(0xDF, (digitalnumber>> 8) & 0xFF)
        SendRegister(0xE0, (digitalnumber>> 0) & 0xFF) # updated on LSB write!
    if NINOX640 :
        digitalnumber = round(period * 40.0E6)
        SendRegister(0xDD, (digitalnumber>>24) & 0xFF)
        SendRegister(0xDE, (digitalnumber>>16) & 0xFF)
        SendRegister(0xDF, (digitalnumber>> 8) & 0xFF)
        SendRegister(0xE0, (digitalnumber>> 0) & 0xFF) # updated on L

'''
     
class RAPTORcamera:
    """
    Clean wrapper around EPIX PIXCI XCLIB functions.
    Supports:
        - Opening/closing the frame grabber
        - Snapping single images
        - Capturing sequences
        - Saving TIFF images
    """

    def __init__(self,
                 format="",
                 driver_params="",
                 units=1, # or 0 ??
                 image_dir=".",
                 baud=115200):
        self.format = format
        self.driver_params = driver_params
        self.units = units
        self.port = 0
        self.unit_map = (1 << units) - 1
        self.image_dir = image_dir
        # self.fmt_file = fmt_file
        self.buf_dflt_index = 1
        self.mode = 'snap' # default
        
        xclib.pxd_serialConfigure(self.unit_map, 0, baud, 8, 0, 1, 0, 0, 0) # for serialWrite
        xclib.pxd_serialFlush(self.unit_map, 0,1,1)
        
        self._opened = False
        print("init class Raptor")

    # ------------------------------------------------------------
    # OPEN / CLOSE
    # ------------------------------------------------------------
    
    '''
    def send_packet(self, packet):
        """Send a raw binary packet and read the reply."""
        # Write packet
        xclib.pxd_serialWrite(self.unit_map, 0, packet.encode())
    
        # Read up to 64 bytes
        reply = bytearray(64)
        n = xclib.pxd_serialRead(self.unit_map, 0, reply)
    
        # Trim to actual received length
        return bytes(reply[:n]).decode(errors="ignore")
    '''
    # -------------------------
    # Low-level send/receive
    # -------------------------
    def send(self, data: bytes):
        xclib.pxd_serialWrite(self.unit_map, self.port, data)

    def read(self, nbytes=256):
        buf = bytearray(nbytes)
        r = xclib.pxd_serialRead(self.unit_map, self.port, buf)
        return bytes(buf[:r])

    def read_register_16(self, cmd_hi, cmd_lo):
        self.send(cmd_hi)
        time.sleep(0.03)
        raw_hi = self.read()
        
        time.sleep(0.03)
        self.send(cmd_lo)
        time.sleep(0.03)
        raw_lo = self.read()
    
        # Convert bytes → hex string → integer
        return raw_hi, raw_lo #int((raw_hi[:-1] + raw_lo[:-1]).hex(), 16)

    
    def get_temperature(self):
        
        try: adcCal0, adcCal40, dacCal0, dacCal40 = ReadManufacturingInfo()
        except TypeError: print('_ _ reading temp failed, try again !'); return -1
        
        if (adcCal40-adcCal0) != 0 :
            r6E = QueryRegister(0x6E)
            # r6E = 0
            r6F = QueryRegister(0x6F)
            if r6E >= 0 and r6F >= 0 :
                # use calibration values at 0 deg and 40 deg
                # to convert DN to temperature.
                x = 40.0 / (adcCal40-adcCal0)
                y = (-40.0*adcCal0) / (adcCal40-adcCal0)
                ccdTemp = (r6E*256+r6F)*x+y
                ccdstr = "%.1f" % (ccdTemp)
                print("ccdtemp = %s degC" % ccdstr)
                return float(ccdstr)

    # -------------------------
    # High-level API
    # -------------------------

    def get_system_status(self):
        self.send(CMD_GET_SYSTEM_STATUS)
        time.sleep(0.03)
        
        reply = self.read()
        
        return tuple_to_hex(reply)

    # def get_temperature(self):
    #     """
    #     Excel sheet shows:
    #     - Send 6E → read
    #     - Send 6F → read
    #     Temperature = ADC_value * slope + offset
  
    #     """
    #     self.send(CMD_TEMP_READ_1)
    #     time.sleep(0.03)
    #     raw1 = self.read()
        
    #     self.send(CMD_TEMP_READ_2)
    #     time.sleep(0.03)
    #     raw2 = self.read()

    #     self.send(CMD_TEMP_READ_3)
    #     time.sleep(0.03)
    #     raw3 = self.read()
        
    #     self.send(CMD_TEMP_READ_4)
    #     time.sleep(0.03)
    #     raw4 = self.read()
        
    #     # print(raw1[:-1], raw2[:-1], raw3[:-1], raw4[:-1] )
    #     temp = round(-0.092*int( str(int.from_bytes( raw2[:-1]+ raw4[:-1] , "big") ), 16) + 110.755 , 1) # see Excel from R P 
    #     # for instance 1376 gives -15degC
    #     # 773 for 40degC : (773).to_bytes(2, byteorder="big")
    #     # int( str(int.from_bytes(b'\x02\x30', "big") ), 16) = int( '560', 16) = 1376 <> -15degC

    #     return temp # user can decode
    
    def toggle_fan_alc(self, fan_on_not, alc_on_not):
        '''CMD_ALC_FanOff 
        
        CMD_noALC_FanOff
        
        CMD_ALC_FanOn 
        
        CMD_noALC_FanOn'''
        
        if (fan_on_not and alc_on_not): 
            self.send(CMD_ALC_FanOn)
            
        elif (fan_on_not and not alc_on_not): 
            self.send(CMD_noALC_FanOn)
            
        elif (not fan_on_not and alc_on_not): 
            self.send(CMD_ALC_FanOff)
            
        elif (not fan_on_not and not alc_on_not): 
            self.send(CMD_noALC_FanOff)
        
        time.sleep(0.03)
        
        print('set fan ', repr(fan_on_not), '; set alc ', repr(alc_on_not) )
        
        return tuple_to_hex(self.read())
    
    def enable_tec(self):
        
        xclib.pxd_serialFlush(self.unit_map, 0, 1, 1)
        self.send(CMD_TEC_ENABLE)
        time.sleep(0.03)
        
        return tuple_to_hex(self.read())

    def set_tec_setpoint(self, temp_c):
        """
         
        """
        # if temp_c < 0:
        #     val = 256 + temp_c
        # else:
        #     val = temp_c
        xclib.pxd_serialFlush(self.unit_map, 0, 1, 1)
        
        if temp_c >= -17:
            val = (  temp_c  + 77.762)/0.04566 # see Excel from R P 
    
            # hex_str = "55E"
            # val = int(hex_str, 16)
            
            # val = 1374
            hex_str = f"{int(val):X}"
       # "55E"
            
            byte1 = int(hex_str[0:2], 16)       #  "55" → 0x55
            # print(f"byte1 = 0x{byte1:02X}")
            byte2 = int(hex_str[2] + "0", 16)   # "E" + "0" → "E0" → 0xE0
             # print(f"byte1 = 0x{byte2:02X}")
            cmd1 = bytes([0x53, 0xE0, 0x02, 0xFB, byte1, 0x50])
            cmd2 = bytes([0x53, 0xE0, 0x02, 0xFA, byte2, 0x50])
            #print("".join(f"\\x{b:02X}" for b in cmd1))
            # print(cmd1.hex(" ").upper())
            # print(cmd2.hex(" ").upper())
        else:   
            print('not recommended to put below -17°C ! : I put -20°C safe values')
            cmd1 = bytes([0x53, 0xE0, 0x02, 0xFB, 0x04, 0x50])
            cmd2 = bytes([0x53, 0xE0, 0x02, 0xFA, 0x6C, 0x50])
            

        self.send(cmd1)
        time.sleep(0.01)
        self.send(cmd2)
        time.sleep(0.03)
        
        return tuple_to_hex(self.read())
        
    def get_nuc(self):
        
        xclib.pxd_serialFlush(self.unit_map, 0, 1, 1)
        
        raw_hi, raw_lo = self.read_register_16(CMD_NUC_GET, CMD_EXP_R)
        
        ss = tuple_to_hex(raw_hi[:-1] + raw_lo[:-1]) 
       
        # print(ss)
        
        if ss == '40':
            nuc = nuc_c[0]# 'RAW'
        elif ss == '00':
            nuc = nuc_c[1]#'offs+bdPX'
        elif ss == '20':
            nuc = nuc_c[2]#'offs+bdPX+gain'
        elif ss == '60':
            nuc = nuc_c[-1]#'offs+bdPXgain+drk'
        else: nuc = 'err'
            
        return nuc
       
    def set_nuc(self, v_nuc):
         
        ''' 
        CMD_NUC_RAW   
        CMD_NUC_OFFSET_BP  
        CMD_NUC_OFFSET_GAIN_BP 
        CMD_NUC_OFFSET_GAIN_DARK_BP
        
        'raw', 'Offset+Bad_px', 'Offset+Bad_px+Gain', 'Offset+Bad_px+Gain+Dark'
        '''
        
        xclib.pxd_serialFlush(self.unit_map, 0, 1, 1)
        v_nuc_d  = ''
        
        if v_nuc == 'raw':
            self.send(CMD_NUC_RAW)
            v_nuc_d = v_nuc
        
        elif v_nuc == 'Offset+Bad_px':
            self.send(CMD_NUC_OFFSET_BP)
            v_nuc_d = v_nuc
        
        elif v_nuc == 'Offset+Bad_px+Gain':
            self.send(CMD_NUC_OFFSET_GAIN_BP)
            v_nuc_d = v_nuc
        
        elif v_nuc == 'Offset+Bad_px+Gain+Dark':
            self.send(CMD_NUC_OFFSET_GAIN_DARK_BP)
            v_nuc_d = v_nuc
    
        time.sleep(0.03)
        
        print('sent nuc ', repr( v_nuc_d) )
    
        return tuple_to_hex(self.read() )

    # -------------------------
    # Exposure / Gain / Frame rate
    # -------------------------

    def set_frame_rate(self, fps):
        """
        Implements the Excel sheet logic for frame rate.
        fps: desired frames per second
        """
        xclib.pxd_serialFlush(self.unit_map, 0, 1, 1)
    
        # Clock counts = clock_freq / fps
        counts = int(CLOCK_FREQ / fps)
    
        # Convert to 8 hex characters
        hex8 = f"{counts:08X}"
    
        # Split into 4 bytes
        b1 = int(hex8[0:2], 16)
        b2 = int(hex8[2:4], 16)
        b3 = int(hex8[4:6], 16)
        b4 = int(hex8[6:8], 16)
    
        # Build commands
        cmds = [
            bytes([0x53, 0xE0, 0x02, 0xDD, b1, 0x50]),
            bytes([0x53, 0xE0, 0x02, 0xDE, b2, 0x50]),
            bytes([0x53, 0xE0, 0x02, 0xDF, b3, 0x50]),
            bytes([0x53, 0xE0, 0x02, 0xE0, b4, 0x50]),
        ]
    
        # Send all 4 commands
        for cmd in cmds:
            self.send(cmd)
            
        time.sleep(0.03)
            
        return tuple_to_hex(self.read() )
        
    
    def get_framerate(self):
        '''
CMD_FR_DD = b"\x53\xE0\x01\xDD\x50"
CMD_EXP_R = b"\x53\xE1\x01\x50"
CMD_FR_DE = b"\x53\xE0\x01\xDE\x50"
CMD_FR_DF = b"\x53\xE0\x01\xDF\x50"
CMD_FR_E0 = b"\x53\xE0\x01\xE0\x50"
  
        '''
        
        xclib.pxd_serialFlush(self.unit_map, 0, 1, 1)
        
        _, p1 = self.read_register_16(CMD_FR_DD, CMD_EXP_R)
        _, p2 = self.read_register_16(CMD_FR_DE, CMD_EXP_R)
        _, p3 = self.read_register_16(CMD_FR_DF, CMD_EXP_R)
        _, p4 = self.read_register_16(CMD_FR_E0, CMD_EXP_R)
    
        # Combine depending on expected format
        # exposure = (part1 << 32) | (part2 << 16) | part3
        
        fps = CLOCK_FREQ /int.from_bytes(p1[:-1]+p2[:-1]+p3[:-1]+p4[:-1], "big")
        
        
        
    def get_exposure(self):
        
        '''
CMD_EXP_EE = b"\x53\xE0\x01\xEE\x50"
CMD_EXP_EF = b"\x53\xE0\x01\xEF\x50"
CMD_EXP_F0 = b"\x53\xE0\x01\xF0\x50"
CMD_EXP_R = b"\x53\xE1\x01\x50"
CMD_EXP_F1 = b"\x53\xE0\x01\xF1\x50"
        '''
        xclib.pxd_serialFlush(self.unit_map, 0, 1, 1)
        
        _, p1 = self.read_register_16(CMD_EXP_EE, CMD_EXP_R)
        _, p2 = self.read_register_16(CMD_EXP_EF, CMD_EXP_R)
        _, p3 = self.read_register_16(CMD_EXP_F0, CMD_EXP_R)
        _, p4 = self.read_register_16(CMD_EXP_F1, CMD_EXP_R)
    
        # Combine depending on expected format
        # exposure = (part1 << 32) | (part2 << 16) | part3
        
        exposure_ms = int.from_bytes(p1[:-1]+p2[:-1]+p3[:-1]+p4[:-1], "big")/CLOCK_FREQ*1000
        
        self.expo_real = round(exposure_ms/1000, 4) # sec
        
        return float("%.f" % round(exposure_ms) )
        
    def get_attribute_value(self, val = 'EXPOSURE TIME'):
        
        '''
        to match HAMAMATSU
        '''
        v=self.get_exposure()/1000 # from ms to sec
        
        return v # sec
        
    def set_attribute_value(self, val = 'EXPOSURE TIME', expo_sec = 0.008): # sec
        
        '''
        to match HAMAMATSU
        '''
        v = self.set_exposure(expo_sec*1000) # from sec to ms
        
        return v # sec

            
    def set_exposure(self, exposure_ms):
        """
        Implements the Excel sheet logic for exposure time.
        exposure_ms: desired exposure in milliseconds
        """
    
        xclib.pxd_serialFlush(self.unit_map, 0, 1, 1)
    
        # Clock period
        T = 1.0 / CLOCK_FREQ
    
        # Compute clock counts
        counts = int((exposure_ms / 1000.0) / T)
    
        # Convert to 8 hex characters (big endian)
        hex8 = f"{counts:08X}"
    
        # Split into 4 bytes
        b1 = int(hex8[0:2], 16)
        b2 = int(hex8[2:4], 16)
        b3 = int(hex8[4:6], 16)
        b4 = int(hex8[6:8], 16)
    
        # Build commands
        cmds = [
            bytes([0x53, 0xE0, 0x02, 0xEE, b1, 0x50]),
            bytes([0x53, 0xE0, 0x02, 0xEF, b2, 0x50]),
            bytes([0x53, 0xE0, 0x02, 0xF0, b3, 0x50]),
            bytes([0x53, 0xE0, 0x02, 0xF1, b4, 0x50]),
        ]
    
        # Send all 4 commands
        for cmd in cmds:
            self.send(cmd)
            time.sleep(0.03) 
        
        rr = tuple_to_hex(self.read() )
        self.expo_real = round(float(exposure_ms)/1000,4) # sec
        
        return rr
        
    def get_digital_gain(self):
        '''
CMD_GAIN_HI_1 = b"\x53\xE0\x01\xC6\x50"
CMD_GAIN_LO_1 = b"\x53\xE1\x01\x50"
CMD_GAIN_HI_2 = b"\x53\xE0\x01\xC7\x50"
CMD_GAIN_LO_2 = b"\x53\xE1\x01\x50"
        '''
        
        xclib.pxd_serialFlush(self.unit_map, 0, 1, 1)
        
        # high = self.read_register_16(CMD_GAIN_HI_1, CMD_GAIN_LO_1)
        # low  = self.read_register_16(CMD_GAIN_HI_2, CMD_GAIN_LO_2)
        
        # self.send(CMD_GAIN_HI_1)
        # time.sleep(0.03)
        # raw_hi1 = self.read()
        # time.sleep(0.03)
        # self.send(CMD_GAIN_LO_1)
        # time.sleep(0.03)
        # raw_lo1 = self.read()
        
        raw_hi1, raw_lo1 = self.read_register_16(CMD_GAIN_HI_1, CMD_GAIN_LO_1)
        
        # time.sleep(0.03)
        # self.send(CMD_GAIN_HI_2)
        # time.sleep(0.03)
        # raw_hi2 = self.read()
        # time.sleep(0.03)
        # self.send(CMD_GAIN_LO_2)
        # time.sleep(0.03)
        # raw_lo2 = self.read()
        raw_hi2, raw_lo2 = self.read_register_16(CMD_GAIN_HI_2, CMD_GAIN_LO_2)
        
        # high = raw_hi[:-1] + raw_lo[:-1] ; high =  bin(int.from_bytes(high, "big"))[2:]
        # low = raw_hi[:-1] + raw_lo[:-1]; low =  bin(int.from_bytes(low, "big"))[2:]
        # 
        # int_part = int(high, 2)
        # frac_part = int(low, 2)
        
        # Extract the two 8‑bit values directly
        int_part  = int.from_bytes(raw_hi1[:-1] + raw_lo1[:-1], "big")
        frac_part = int.from_bytes(raw_hi2[:-1] + raw_lo2[:-1], "big")
        
        gain = round(int_part + frac_part / 256, 2)
        
        gain_db = 20*np.log(gain)/np.log(10) #10^(F8/20)
  
        return float("%.1f" % gain_db)
        
    def set_digital_gain(self, gain_db):
        """
        Implements the Excel sheet logic for Digital Gain (dB).
        Produces two commands:
        - Coarse gain  -> C6
        - Fine gain    -> C7
        """
        
        xclib.pxd_serialFlush(self.unit_map, 0, 1, 1)
    
        # Step 1: dB → linear gain
        G = 10 ** (gain_db / 20.0)
    
        # Step 2: coarse and fine components
        coarse = int(G) & 0xFF
        fine = int((256 * G) % 256) & 0xFF
    
        # Step 3: build commands
        cmd_coarse = bytes([0x53, 0xE0, 0x02, 0xC6, coarse, 0x50])
        cmd_fine   = bytes([0x53, 0xE0, 0x02, 0xC7, fine,   0x50])
    
        # print(cmd_coarse.hex(" ").upper())
        # print(cmd_fine.hex(" ").upper())
        
        # Step 4: send both
        self.send(cmd_coarse)
        time.sleep(0.01)
        self.send(cmd_fine)
        time.sleep(0.03)
        
        print('sent dig gain to (linear) :', "{:.1g}".format(G) )
        
        return tuple_to_hex(self.read() )


    def set_analog_gain(self, gain_hi):
        """
        
        """
        xclib.pxd_serialFlush(self.unit_map, 0, 1, 1)
        
        if gain_hi:  # arbitrary threshold
            self.send(CMD_GAIN_HIGH)
        else:
            self.send(CMD_GAIN_LOW)
        time.sleep(0.03)
        
        print('sent Hian gain to ', repr( gain_hi) )

        return tuple_to_hex(self.read() )
        
    # # Example: disabling ALC
    # def disable_alc(self):
        
    #     sequence = [
    #         (b"\x53\xE0\x01\x00\x50", b"Tx1"),
    #         (b"\x53\xE1\x01\x50",     b"Tx2"),
    #         (b"\x53\xE0\x02\x00\x85\x50", b"Tx3"),
    #         (b"\x53\xE0\x01\x01\x50", b"Tx4"),
    #         (b"\x53\xE1\x01\x50",     b"Tx5"),
    #     ]
    
    #     for packet, label in sequence:
    #         print(f"Sending {label}: {packet.hex(' ').upper()}")
    #         # reply = self.send_packet( packet)
            
    #         self.send(packet)
    #         time.sleep(0.03)
    #         reply = self.read()
    #         print( 'reply' + tuple_to_hex(reply ) )
    
    
    def get_anlg_gain_trig(self):
        
        #CMD_GAIN_TRIG_R 
        
        xclib.pxd_serialFlush(self.unit_map, 0, 1, 1)
        
        raw_hi, raw_lo = self.read_register_16(CMD_GAIN_TRIG_R , CMD_EXP_R)
        
        ss = tuple_to_hex(raw_hi[:-1] + raw_lo[:-1]) 
       
        # print(ss)
        
        if ss == '06':
            nuc = 'HIGH'# free run HIGH anlgG
        elif ss == '00':
            nuc ='LOW'#free run LOW anlgG
        elif ss == '46':
            nuc = 'HIGH_extTrig'#External trigger HIGH anlgG
        elif ss == '40':
            nuc = 'LOW_extTrig'#External trigger LOW anlgG
    
        return nuc

    
    def open(self, fmt_file = ""):
        """Open the PIXCI frame grabber."""
        if self._opened:
            return
        
        
        # see https://www.epixinc.com/manuals/pixci_eb1/index.htm#6.2.%20The%20Simplest%20XCLIB%20Program
        err = xclib.pxd_PIXCIopen(self.driver_params,
                                  self.format,
                                  fmt_file)
        
        
        if err < 0:
            if xclib.pxd_mesgErrorCode(err) == 'Driver or Resource already opened for use': # -23
                self._opened = True
            else : self._opened = False
            raise RuntimeError(
                f"PIXCI open failed: {xclib.pxd_mesgErrorCode(err)}"
            )
        
        self._opened = True
        
        if "noALC" in fmt_file:
            print("no ALC")
        elif "ALC" in fmt_file:
            print("ALC : auto expo hardware")

    def close(self):
        """Close the PIXCI frame grabber."""
        print('opened state was : ', self._opened )
        if self._opened:
            xclib.pxd_PIXCIclose()
            self._opened = False

    # ------------------------------------------------------------
    # IMAGE INFO
    # ------------------------------------------------------------
    
    def img_disp_params(self, bb, hue, setContrast):
        ''' 
        # sets gain and offsets (black level)
        # gain A :  Pre-gain, dB. 
        gain B : post gain dB
        offsetA : Pre-offset, scaled to 1.0 for max pixel value
        offsetB : Pre-offset, scaled to 1.0 for max pixel value
        '''
        
        #xclib.pxd_setAdcGainOffset(self.unit_map, 0, gainA, offsetA, gainB, offsetB)
        
        #xclib.pxd_getAdcGainB(self.unit_map )
        
        
        
        if setContrast: 
            xclib.pxd_setContrastBrightness(self.unit_map, xclib.pxd_getContrast(self.unit_map), xclib.UnScroll(bb, -100.0, 100.0))
            
        xclib.pxd_setHueSaturation(self.unit_map, hue,  xclib.pxd_getUGain(self.unit_map) , xclib.pxd_getVGain(self.unit_map));
#err = pxd_setAdcGainOffset(UNITSMAP, 0, UnScroll(b, 0, 6), pxd_getAdcOffsetA(1), pxd_getAdcGainB(1), pxd_getAdcOffsetB(1));

 
#aspect = pxd_imageAspectRatio();
     
        #  exposure) #period, in milliseconds
        
        
        # setExposureGainOffset is just For SILICON VIDEO
        # should I take just more frames to enhance exposure time ?
        
    def acq_params_get(self):    
        
        # gA = xclib.pxd_getAdcGainA(self.unit_map )
        # gB = xclib.pxd_getAdcGainB(self.unit_map )
        # expo = xclib.pxd_SILICONVIDEO_getExposure(self.unit_map)
        
        ctr = xclib.pxd_getContrast(self.unit_map)
        bb = xclib.pxd_getBrightness(self.unit_map)
        hh = xclib.pxd_getHue(self.unit_map)
        
        return ctr, bb, hh
    
    def resolution(self):
        """Return (width, height)."""
        return xclib.pxd_imageXdim(), xclib.pxd_imageYdim()

    def num_buffers(self):
        """Return number of frame buffers."""
        return xclib.pxd_imageZdim()
    
    def bit_depth(self): return xclib.pxd_imageBdim() 
    
    def channels(self): return xclib.pxd_imageCdim()

    # ------------------------------------------------------------
    # SNAP SINGLE FRAME
    # ------------------------------------------------------------
    def snap(self, buffer_index=1, timeout = 0, raise_cond = True):
        """
        Capture a single frame into the specified buffer.
        
        ALSO : xclib_cam.do_video1(1) # 1 does not use win Event
        # or put it explictly
        """
        err = xclib.pxd_doSnap(self.unit_map, buffer_index, int(timeout*1000) ) #timeout in ms
        if (err < 0 and raise_cond):
            raise RuntimeError(
                f"Snap failed: {xclib.pxd_mesgErrorCode(err)}"
            )
        return -err
    # ------------------------------------------------------------
    # SAVE SINGLE FRAME
    # ------------------------------------------------------------
    def save_tiff(self, buffer_index=1, filename=None, savemode = 16, name00=''):
        """
        Save a single buffer to TIFF.
        If filename is None, auto-generate one.
        """
        if filename is None:
            filename = os.path.join(
                self.image_dir,
                ("image_{buffer_%d}_%s.tif"% (buffer_index, name00) )
            )

        if os.path.exists(filename):
            raise FileExistsError(f"File already exists: {filename}")

        err = xclib.pxd_saveTiff(
            self.unit_map,
            filename,
            buffer_index,
            0, 0, -1, -1,
            savemode, 0
        )

        if err < 0:
            raise RuntimeError(
                f"TIFF save failed: {xclib.pxd_mesgErrorCode(err)}"
            )

        return filename

    # ------------------------------------------------------------
    # CAPTURE SEQUENCE
    # ------------------------------------------------------------
    def capture_sequence(self):
        """
        Capture a sequence into all frame buffers.
        Blocks until finished.
        """
        zdim = self.num_buffers()

        err = xclib.pxd_goLiveSeq(
            self.unit_map,
            1, zdim,
            1, zdim,
            xclib.pxd_imageIdim()
        )
        if err < 0:
            raise RuntimeError(
                f"Sequence start failed: {xclib.pxd_mesgErrorCode(err)}"
            )

        # Wait until sequence is done
        while xclib.pxd_goneLive(self.unit_map, 0) != 0:
            time.sleep(0.01)

    # ------------------------------------------------------------
    # SAVE SEQUENCE
    # ------------------------------------------------------------
    def save_sequence(self):
        """
        Save all frame buffers to TIFF files.
        """
        zdim = self.num_buffers()
        saved_files = []

        for i in range(1, zdim + 1):
            filename = os.path.join(
                self.image_dir,
                f"seq_{i:06d}.tif"
            )

            if os.path.exists(filename):
                raise FileExistsError(f"File exists: {filename}")

            err = xclib.pxd_saveTiff(
                self.unit_map,
                filename,
                i,
                0, 0, -1, -1,
                0, 0
            )
            if err < 0:
                raise RuntimeError(
                    f"Save failed at frame {i}: {xclib.pxd_mesgErrorCode(err)}"
                )

            saved_files.append(filename)

        return saved_files

    # # READ
    
    def wait_for_frame(self, timeout = 0.1, force_wait = True): # timeout in sec
        '''
        t0 = time.perf_counter()
        for i in range(1000):
            time.sleep(0.001)
        print((time.perf_counter() - t0) , "s")
        possible to sleep 1ms, but dangerous on other Windows (can be 15ms ??)
        t0 = time.perf_counter()
        time.sleep(0.001)
        print((time.perf_counter() - t0)*1000 , "ms")
        PC manip : sleeps 0.5 ms instead of 1ms
        PC Susmita : sleeps 0.5 ms instead of 1ms
        PC portable Dimab : sleeps 15ms instead of 1ms
        print(time.get_clock_info("monotonic")) => 0.0156ms
        
        
        In snap mode, must not timeout in wait (already in snap) Si moy > 10 and disp-nb-moy, faire seq sinin snap pour eviter effect frame précédente à haut temps expo , si acq moy pas juste live faire wait temps-expo/2 pour éviter grab garbage d'avant si mit avec gros temps exp
        
        si oui wait 1ms pour acq live et ensuite 1ms par check buffer, sinon wait expo at first 
        Force wait dans wait_ : si live or not
        Modif cond_restrat moy_img, et restart each acq si moy > 10 ? Assurer que restart a lieu dans fonction si not fastmode pour toutes acq

        - Pour auto_exp : put temps expo in camera self then use it for timeout and snap timeout
        '''
        err = 0
        # if isinstance(timeout, tuple):
        # timeout # expo in sec
        if timeout is None: return 
        elif timeout < 0: timeout=0 # 200ns par appel
        
        # try:
        # print(t_out, expo)
        # if xclib.pxd_capturedBuffer(self.unit_map) >= self.num_buffers():
        #     self.start_acquisition()
        #     if verbose > 0: print("New instance buffer ...", end="", flush=True)
        
        
        fc = xclib.pxd_capturedFieldCount(self.unit_map)
        # print('='*10)
        if (force_wait and timeout > 0): time.sleep( self.expo_real/10  ) # si on prend un N°buff au milieu de son acq, il peut contenir une moitié de data non voulue (du timestamp d'avant le changement de polar par exemple)
        # il faut donc wait très peu si on est en live (on se fiche du buffer integrity), et sinon on start/stop pour etre sûr d'avoir du neuf
        else: time.sleep(0.001) # 1ms
        # time.sleep(expo/1000*1.2)
        # print(xclib.pxd_capturedBuffer(self.unit_map))
        # print('capt %d' % xclib.pxd_capturingBuffer((1 << 1) - 1) )
        nfc = xclib.pxd_capturedFieldCount(self.unit_map)
        mm = 1
        tst = time.time()
        while nfc == fc:
            nfc = xclib.pxd_capturedFieldCount(self.unit_map)
            if time.time()-tst > timeout: 
                if (not (nfc% mm) and timeout > 0): 
                    self.expo_real = self.get_exposure()/1000 # from ms to sec
                    print(f'timed out reaching {round(timeout*1000)}ms (corresp. to fact*exposure({round(self.expo_real*1000)}))') #  (I print only every {mm}times)
                err = 1
                break
            time.sleep(0.001) # pc Susmita or 'Manip' : does indeed sleep 1ms or so
       
        return err
    
    def wait_for_frame_fast(self, timeout=0, idx=None, verbose = 1):
        # timeout in sec
        
            
        if timeout is None or timeout>0.1: # same timeout ?
            timeout=0.1
        # try:
        
        # if xclib.pxd_capturedBuffer(self.unit_map) >= self.num_buffers():
        #     self.start_acquisition()
        #     if verbose > 0: print("New instance buffer ...", end="", flush=True)
        
        tstart = time.time()
        while xclib.pxd_goneLive(self.unit_map, 0) != 0:
            #print("\r                    \r", end="", flush=True)
            # time.sleep(.005)
            if verbose > 1: print("Capturing images ...", end="", flush=True)
            
            if time.time() > tstart+ timeout:
                # xclib.pxd_goAbortLive(self.unit_map)
                # user("Image sequence capture aborted after %d seconds" % timeout)
                return    
            
    def read_multiple_images(self):
        
        pass
            
    def read_newest_image(self, aoi= None, buffer_index = None):

        '''
        cx = round((xclib.pxd_imageXdim()-AOIM_XDIM)/2)      # left coordinate of centered AOI
        cy = round((xclib.pxd_imageYdim()-AOIM_YDIM)/2)      # top  coordinate of centered AOI
        cx, cy, cx+AOIM_XDIM, cy+AOIM_YDIM
        
        '''
          # ------------------------------------------------------------
          # READ BUFFER INTO NUMPY ARRAY
          # ------------------------------------------------------------
 
        """
        Read the image buffer into a NumPy array.
  
        aoi = (x1, y1, x2, y2) or None for full frame
        colorspace = "Grey", "RGB", "YCRCB", etc.
        """
        if buffer_index is None:
            buffer_index = xclib.pxd_capturedBuffer(self.unit_map ) if self.mode == 'sequence' else self.buf_dflt_index # self.num_buffers() is even worse for good timing of frames !!
        # in doSnap the example uses 1 for buffer_index in both functions
        
        # xclib.pxd_defineImage(self.unit_map, buffer_index, 0, 0, -1,-1, colorspace)
        # xclib.pxd_defineImage( 0x1, 1, 0, 0, -1,-1, "Grey")
        # print('def ok')
        #print(buffer_index)

        xdim, ydim = self.resolution()
        cdim = 1 #self.channels()
        bpp = self.bit_depth()
  
        # AOI selection
        if aoi is None:
            x1, y1, x2, y2 = 0, 0, xdim, ydim
        else:
            x1, y1, x2, y2 = aoi
  
        width = x2 - x1
        height = y2 - y1
        
        buf = np.zeros((height * width * cdim,), dtype=np.uint16)
        
        if buffer_index == -1: # write
            
                err = xclib.pxd_writeushort(
                    self.unit_map,
                    self.buf_dflt_index,
                    x1, y1, x2, y2,
                    buf,
                    colorspace
                )
        else: 
        
            # Choose buffer type
            if bpp <= 8:
                buf = np.zeros((height * width * cdim,), dtype=np.uint8)
                err = xclib.pxd_readuchar(
                    self.unit_map,
                    buffer_index,
                    x1, y1, x2, y2,
                    buf,
                    colorspace
                )
            else:
                
                err = xclib.pxd_readushort(
                    self.unit_map,
                    buffer_index,
                    x1, y1, x2, y2,
                    buf,
                    colorspace
                )
    
            if err < 0:
                raise RuntimeError(
                    f"Buffer read failed: {xclib.pxd_mesgErrorCode(err)}"
                )
                
  
       
        return buf.reshape((height, width))
    
    # # Reshape into image
    # if cdim == 1:
    #     else:
    #         return buf.reshape((height, width, cdim))
        
    def start_acquisition(self,timeout=0, nb = 1):
        # it sets up acq, and start
        
        '''start_sequence
        nb just for the print
        '''
        
        # self.stop_acquisition()
        
        #self._frame_counter.reset(self._alloc_nframes)
        
        zdim = self.num_buffers()
        print('xclib : starting', repr(self.mode), ' moy', nb,  ' exp', round(self.expo_real,3), 'timeout', round(timeout, 3) )
        
        if self.mode == 'sequence': 
        
            err = xclib.pxd_goLiveSeq( self.unit_map, 1, zdim, # first buffer, last buffer
                                  1, 0, # first buffer, last buffer (again) or 0 for continuous
                                  xclib.pxd_imageIdim() ) # returns the number of stored fields within a frame buffer,
            if err < 0: raise RuntimeError( self.mode + f" failed: {xclib.pxd_mesgErrorCode(err)}" )  
                                  
        elif self.mode == 'snap': 
            #self.buf_dflt_index = 1 # zdim
            try:
                self.snap( buffer_index=self.buf_dflt_index, timeout = timeout*1000) #  Image frame buffer, timeout in ms        # The doSnap will timeout, if image isn't captured, after timeout              
                err = 0
            #print("pxd_doSnap: %s" % ("Ok" if err>=0 else xclib.pxd_mesgErrorCode(err) ))
            except RuntimeError: print(f'cam could not snap after timeout {timeout*1000}ms'); err = 1
        
        return err
        
        
    def setup_acquisition(self, mode = 'sequence', nframes = 1):
        # can I set up without starting ?
        # sequence is used for live, Snap is used for img saving or moyennes
        
        ''' # Report info, snap image, snap
        # another image. 
        DOES ONLY PRINTS
        do_imsize()
        do_vidsize()
        '''
        # xclib_cam.do_imsize()
        # xclib_cam.do_vidsize()
        
        self.mode = mode
        # self.nframes = nframes
        
        # zdim = self.num_buffers()
   
    def stop_acquisition(self): # see DCAM
        # if self.acquisition_in_progress():
        #     self._frame_counter.update_acquired_frames(self._get_acquired_frames())
        #     lib.dcamcap_stop(self.handle)
        print('asked to stop raptor cam')
        
        if (hasattr(self, "mode") and self.mode == 'sequence'):
            xclib.pxd_goAbortLive(self.unit_map) 
            xclib.pxd_goUnLive(self.unit_map)
            print('raptor cam stopped')
        
        
        
    def clear_acquisition(self):  # clear = stop ??
        
        self.stop_acquisition()
        
        if (hasattr(self, "mode") and self.mode == 'snap'): self.read_newest_image(buffer_index = -1) # write zeros
        
        xclib.pxd_mesgFault(self.unit_map)     # Check for faults, such as erratic sync
    # or insufficient PCI bus bandwidth
    
 

 

def generate_arrow_array(size=2048):
    """
    Crée une image 2048x2048 avec une flèche verticale centrée en haut.
    """
    arr = np.ones((size, size), dtype=np.uint16)*50
    
    arrow_height=round(size/10); arrow_width=round(size/25)

    cx = size // 2  # centre horizontal

    # Corps de la flèche (rectangle vertical)
    arr[0:arrow_height, cx - arrow_width//2 : cx + arrow_width//2] = 500
    tt= round(size/10)
    arr[cx-tt:cx+tt, cx - tt : cx + tt] = 7000

    # Pointe de la flèche (triangle)
    for i in range(arrow_height):
        half_width = int((arrow_height - i) * 0.5)
        arr[i, cx - half_width : cx + half_width] = 5000

    return arr



# noise = np.random.randint(0, 50, ARRAY0.shape, dtype=np.int16)

class MockCamera:
    def __init__(self, size0=2048):
        self.mode = 'sequence'
        self.expo_real = 0.008
        self.nframes = 1
        self._acq_params = { "mode": "sequence", "nframes": 1, "expo": 0.008, }
        self.cnt = 0
        self._opened  = True
        self.ARRAY0 = generate_arrow_array(size= size0) # !!!!!!!!!
        self.szlst = 5
        self.expo_offset = 50
        self.img = [np.clip(np.random.poisson(self.expo_offset/50*self.ARRAY0) , 0, 65535).astype(np.uint16) for _ in range(self.szlst)]
        

    def setup_acquisition(self, mode='sequence', nframes=1):
        self.mode = mode
        self.nframes = nframes

    def start_acquisition(self, timeout=0, nb=1):
        if self.mode == 'snap':
            time.sleep(timeout)
            
            #         if self.mode == 'snap': time.sleep(timeout if (timeout is not None and nb is not None) else self.expo_real)

    def stop_acquisition(self):
        print('asked to stop M cam')

    def clear_acquisition(self):
        pass

    def read_newest_image(self, aoi=None):
        # bruit aléatoire ±50
        # plt.figure(); plt.imshow(img)
        img = self.img[self.cnt%self.szlst]
        # crop si AOI fourni
        if aoi is not None:
            x1, y1, x2, y2 = aoi
            img = img[y1:y2, x1:x2]
        self.cnt += 1
        return img

    def wait_for_frame(self, timeout=0.1, force_wait=True):
        timeout = self.expo_real if (force_wait is None or not force_wait) else timeout
        time.sleep(timeout)
    def snap(self, buffer_index=1, timeout = 0, raise_cond = True):
        timeout = self.expo_real if (raise_cond) else timeout
        time.sleep(timeout)
        return 0
    def set_attribute_value(self, val='EXPOSURE TIME', expo_sec=0.008):
        self.set_exposure( expo_sec*1000)

    def get_attribute_value(self, val='EXPOSURE TIME'):
        return self.expo_real
    
    def set_exposure(self, exposure_ms, simple=True):
        
        expo_real = exposure_ms/1000
        # img = ARRAY0.astype(np.int32) + np.round(expo_offset* np.abs(noise)/50)
        self.expo_offset = round(expo_real*1000 )
      
        # img = ARRAY0.astype(np.int32)/(5)*(self.expo_offset**0.5) 
        if simple: self.img = [np.clip(im*(expo_real/self.expo_real) , 0, 65535).astype(np.uint16) for im in self.img]
        else: self.img = [np.clip(np.random.poisson(self.expo_offset/50*self.ARRAY0) , 0, 65535).astype(np.uint16) for _ in range(self.szlst)]
        
        self.expo_real = expo_real
        # intensité liée à l'exposition

    def get_exposure(self, exposure_ms=0):
        print(self.expo_real)
        return self.expo_real*1000
    def close(self):
        
        print('opened state was : ', self._opened )



if __name__ == '__main__' :
    
    
    
    class class_gui:
        def __init__(self):
            pass
    '''
    xclib.pxd_infoModel((1 << 1) - 1 )
    #38
    xclib.pxd_infoSubmodel((1 << 1) - 1 ) # 16145
    
    xclib.pxd_infoMemsize((1 << 1) - 1 )
    
    xclib.pxd_infoDriverId()
    

buf = bytearray(64)
n = xclib.pxd_serialRead(umap, 0, buf)
print(buf[:n])

xclib.pxd_serialConfigure((1 << 1) - 1, 0, 115200, 8, 0, 1, 0,0,0 )

xclib.pxd_serialFlush(umap, 0,1,1)

xclib.pxd_serialWrite(umap, 0, b"49 50\n")
time.sleep(0.05)

buf = bytearray(64)
n = xclib.pxd_serialRead(umap, 0, buf)
print(buf[:n])



BAUD : 19200 → garbage bytes
9600 : nothing

115200 : TGPTET : invalid commands

655360 : garbage bytes

in XCAP serial is disabled
    
    '''
   

    # class classgui(): pass
    # from RAPTORcamera import RAPTORcamera
    
    

    
    
    
    class_gui.camera = RAPTORcamera( image_dir= IMAGEFILE_DIR)
    
    cam = class_gui.camera
    
    xclib.pxd_serialFlush((1 << 1) - 1 , 0,1,1)
    
    
    
    try : 
        # class_gui.camera.open(fmt_file = "")
        # class_gui.camera.open(fmt_file = fmt_auto)
        class_gui.camera.open(fmt_file = fmt_manual)
    except: 
        import traceback
        traceback.print_exc()
    # err= xclib.pxd_PIXCIopen("",
    #                               "",
    #                               fmt)
    # time.sleep(0.05)
    
    # Set Camera Status
    SetCameraSystemStatus(False, False)
    
    camera = class_gui.camera
    
    # Read and report serial number and manufacturing info
    ReadSerialNumber()
    ReadManufacturingInfo()
     
    
    # Read and report CCD temp
    print( class_gui.camera.get_temperature() )
    
    # print( class_gui.camera.get_nuc() )
    xclib.pxd_serialFlush((1 << 1) - 1 , 0,1,1)
    
    print(class_gui.camera.get_digital_gain())
    
    print(class_gui.camera.get_exposure()) # ms
    
    print( 'anlg Hi' if 'HIGH' in class_gui.camera.get_anlg_gain_trig() else 'anlg LOW')
    
    print(class_gui.camera.get_nuc())
    
    wd, ht = camera.resolution() # Return (width, height).
    print(wd, ht)
    print(camera.bit_depth(), camera.acq_params_get(), camera.channels())
    array = np.zeros((ht, wd), dtype=np.uint16) 
    
    # print(class_gui.camera.get_system_status() )
    # print( class_gui.camera.get_temperature() )
    
    raise Exception("code halts here") 
    
    camera.toggle_fan_alc( False,  False )
    
    print( class_gui.camera.get_temperature() )
    temp_c = -18
    camera.set_tec_setpoint(temp_c)
    
    camera.toggle_fan_alc( True,  False )
    
    self = class_gui.camera
    
    # class_gui.camera.disable_alc()
    time.sleep(0.5)
    class_gui.camera.set_exposure(1000)  # ms
    time.sleep(0.5)
    # print( tuple_to_hex(class_gui.camera.read() ))
      
     
    
    raise Exception("code halts here") 
    camera.buf_dflt_index
    nn = 10 #cam.num_buffers()+1
    expo = 50
    camera.set_exposure(expo)  # ms
    time.sleep(0.03)
    print( camera.get_exposure())
    mode = 'snap'
    camera.setup_acquisition(mode = mode)
    if mode != 'snap': camera.start_acquisition()
    cc = []
    # time.sleep(max(expo/1000/10*1.3, 0.05) )
    expo /= 1000
    t_out_f =  lambda timeoutpct, expo: (timeoutpct/100) * (
    (0.0775 + 1*(expo - 0.031)) if expo < 0.03 else
    2.5*expo if expo < 0.1 else
    (lambda a,b: (1/40)*np.log(np.exp(40*a)+np.exp(40*b)))(
        1.5*expo*(1 + 0.5*np.log(0.3/expo)),
        1.5*expo
    )
)
    t_out = t_out_f(100, expo)
    xg, yt, xr, yb = 10, 10, 500, 500
    
    tt = time.time()
    for i in range(0, nn):
        if mode == 'snap':
            camera.start_acquisition(timeout= t_out)
        else:
            camera.wait_for_frame( timeout= t_out, force_wait = True )
        cc.append( camera.read_newest_image( aoi= (xg, yt, xr, yb) ) )
        # array += cc
    print( round((time.time() - tt), 2) ) 
    camera.stop_acquisition() 
    
    import tifffile as tiff
    print(os.getcwd())

    for i, arr in enumerate(cc):
        filename = f"image_{i+5}.tif"
        tiff.imwrite(filename, arr)
        print(f"Saved {filename}")

    raise Exception("code halts here") 
    
    camera.setup_acquisition(mode = 'sequence')
    camera.start_acquisition()
    #frames = [cam.read_newest_image() for i in range(1, cam.num_buffers()+1)]  # read_buffer(i)
    frames = [None]*(nn)
    
    for i in range(0, nn):
        fc = xclib.pxd_capturedFieldCount((1 << 1) - 1)
        print('='*10)
        time.sleep(1/1000)
        # time.sleep(expo/1000*1.2)
        print(xclib.pxd_capturedBuffer((1 << 1) - 1 ))
        print('capt %d' % xclib.pxd_capturingBuffer((1 << 1) - 1) )
        nfc = xclib.pxd_capturedFieldCount((1 << 1) - 1)
        tst = time.time()
        while nfc == fc:
            nfc = xclib.pxd_capturedFieldCount((1 << 1) - 1)
            if time.time()-tst > expo/1000*1.8: break
        print(nfc); print(time.time()-tst)
        frames[i] = cam.read_newest_image()
    # frames = np.stack([cam.read_newest_image() for _ in range(cam.num_buffers())])
    # frames = [None] * cam.num_buffers()
    
    cam.stop_acquisition() 
    
    raise Exception("code halts here") 
    
    import matplotlib.pyplot as plt
    for i, frame in enumerate(frames):
        
        plt.figure()
        plt.imshow(frame, cmap='gray')
        plt.title(f"Frame {i}")
        plt.colorbar()
        plt.show()
        if i >2: break
    print(xclib.pxd_capturedFieldCount((1 << 1) - 1))
    cam.stop_acquisition() # stop_sequence()
    
    class_gui.camera.setup_acquisition(mode = 'sequence')
    class_gui.camera.start_acquisition()
    time.sleep(0.3)
    cam.stop_acquisition() 
    time.sleep(0.3)
    class_gui.camera.setup_acquisition(mode = 'snap', nframes =  1) 
    time.sleep(0.3)
    # cam.stop_acquisition() 
    # time.sleep(0.3)
    class_gui.camera.start_acquisition()
    time.sleep(0.3)
    arr = class_gui.camera.read_newest_image()
    class_gui.camera.snap()
    class_gui.camera.save_tiff(buffer_index=1, name00='noobj_1150nm')
    
    class_gui.camera.close()
    
    raise Exception("code halts here") 
    # Example usage:
    

    # videoFormatAsIncluded
    
    class_gui.camera.disable_alc()
    
    class_gui.camera.close()
    
    # Snap a single frame
    class_gui.camera.snap()
    class_gui.camera.save_tiff(buffer_index=1, name00='noobj_1150nm')
    
    '''xclib.pxd_capturedBuffer(0) , xclib.pxd_capturedFieldCount(0), and  xclib.pxd_buffersFieldCount(0, bytearray(64))'''
    
    raise Exception("code halts here") 
    
    class_gui.camera.img_disp_params( gainA, offsetA, gainB, offsetB, setContrast)
    
    #
    import xclibex1 as xclib_cam # ask to continue with ENTER etc.
    class_gui.camera.snap()
    xclib_cam.do_savebmp('obj') # 8 bits
    
    raise Exception("code halts here") 
 
     
    # Snap a single frame
    class_gui.camera.snap()
    class_gui.camera.save_tiff(buffer_index=1)
    
    # Capture a full sequence
    class_gui.camera.capture_sequence()
    files = class_gui.camera.save_sequence()
    print("Saved:", files)
    
    # 
   # pxd_goAbortLive(unit_map) 
   #pxd_goUnLive(unit_map) # optional but recommended
    
    class_gui.camera.close()
    
    import numpy as np
    from PIL import Image
    
    # Load 8-bit PNG
    img8 = Image.open(r"C:\Users\Manip\Desktop\Python\Coefficients_optiques\logo_fresnel2.png").convert("L")   # ensure grayscale
    arr8 = np.array(img8, dtype=np.uint16)        # convert to 16-bit container
    
    # Convert 8-bit (0–255) → 12-bit (0–4095)
    arr12 = (arr8.astype(np.uint16) << 4)         # multiply by 16
    
    # Optional: clip to 12-bit range (safety)
    arr12 = np.clip(arr12, 0, 4095)
    
    # Save as 16-bit PNG
    img16 = Image.fromarray(arr12, mode="I;16")
    img16.save("output_12bit_in_16bit.png")

    from pylablib.devices import DCAM
    camera = DCAM.DCAMCamera()
    camera.set_attribute_value('EXPOSURE TIME', 0.008)
    camera.setup_acquisition(mode = 'sequence')
    camera.start_acquisition()
    
    camera._frame_format = 'array'
    # r=camera.read_newest_image()
    nbr_image = 1000;
    
    tt=time.time();
    arr3D = camera.grab( nframes=nbr_image, frame_timeout=0.5, missing_frame="skip", return_info=False, buff_size=None)
    
    print(time.time() - tt)
    
    
    ht=2048; wd=2048; nb_max_mdflt = 10001
    
    camera._frame_format = 'list'
    
    camera.setup_acquisition(mode = 'snap', nframes =  nbr_image) # for safety
    camera.start_acquisition()
    ### Tableau vide ou on ajoutera nos images pour la moyenne
    
    array = np.zeros((nbr_image, ht, wd), dtype=np.uint16) 
    i_previous = -1
    flag = False
    tt=time.time(); i=0
    while i < nbr_image:
        
        try:
            if i_previous == i: 
                if flag: print('got blocked in avg at i = ', repr(i)); break
                flag = True
            else: i_previous = i
            #Parfois il y a des erreurs, l'image n'est pas récupérée et le programme plante                
            camera.wait_for_frame()
            # print('in avg img loop ', repr(i))
            
            if nbr_image<nb_max_mdflt: array[i] = camera.read_newest_image()
            else: array += camera.read_newest_image() # this is long
            
            i += 1
            # print(i)
        except Exception as e: print(e)
    print(time.time() - tt)  
    
    
    
    if len(array.shape)==2:    #nbr_image<100
        arr3D = np.uint16( array/ nbr_image)
    else: 
        arr3D = array.mean(axis=0).astype(np.uint16)
    ### Division du tableau par le nombre d'images
    
    
    
    camera.stop_acquisition() ; camera.close()
    
    '''

        umap = (1 << 1) - 1
        
        
        xclib.pxd_serialConfigure(umap, 0, 9600, 8, 0, 1, 0,0,0 )  # unit_map, rsvd0, baud, bits, parity, stopbits, rsvd1, rsvd2, rsvd3):
        
        #baud btw : 512.4 and 12,500,000.0 baud
        
        xclib.pxd_serialFlush(umap, 0, 1, 1);
        
        xclib.pxd_serialWrite(umap, 0, b'Set Gain=12.345000\n' )
        
        xclib.pxd_serialWrite(umap, 0, b"GETP,EXP\r")
        
        cmd = f"SETP,EXP,{5000}\r" # 5000 µs exposure 
        xclib.pxd_serialWrite(umap, 0, cmd.encode())
        
        xclib.pxd_serialWrite(umap, 0, b"GETP,EXP\r")
        
        xclib.pxd_serialWrite(umap, 0, b"GETP,VER\r")
        
        xclib.pxd_serialWrite(umap, 0, b"GETP,EXP\r")
        
        
        print("Exposure now:", val)
        
        x
        n = xclib.pxd_serialWrite(umap,0,  b'*IDN?\r')
        print("bytes written:", n)
        
        buf = bytearray(64)   # allocate a 64‑byte buffer
        
        buf = bytearray(64)   # allocate a 64‑byte buffer
        
        n = xclib.pxd_serialRead(umap, 0, buf ) #, len(buf))
        
        reply = bytes(buf[:n]).decode(errors="ignore")
        print("Camera replied:", reply)
    
        
    
        
        expo, gA, gB = class_gui.camera.acq_params_get()
        
        xclib.pxd_setAdcGainOffset(umap , 0, 1, 0, 1, 0)
    -6
        xclib.pxd_getAdcGainA(umap )
    
    '''