import json, hashlib, os, sys, time, urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed

SRC = "https://downloads.arduino.cc/libraries/library_index.json"
REPO = os.environ.get("GITHUB_REPOSITORY", "YOU/arduino-libraries-mirror")
TAG = os.environ.get("RELEASE_TAG", "libraries-mirror")

def release_url(group, filename):
    return f"https://github.com/{REPO}/releases/download/libraries-mirror-{group}/{filename}"

MAX_LIBRARIES = int(os.environ.get("MAX_LIBRARIES", "2000"))
FILTER_ARCHS = [a for a in os.environ.get("FILTER_ARCHS", "").split(",") if a]
FILTER_CATS = [c for c in os.environ.get("FILTER_CATS", "").split(",") if c]
PROXY = (os.environ.get("PROXY") or os.environ.get("HTTPS_PROXY")
         or os.environ.get("https_proxy") or "").strip()
MAX_WORKERS = int(os.environ.get("MAX_WORKERS", "8"))
TIMEOUT = 120

OUT_DIR = "files"
META_DIR = "meta"

CATEGORY_FA = {
    "Communication": "شبکه و ارتباطات",
    "Sensors": "سنسورها",
    "Display": "نمایشگرها و LCD",
    "Device Control": "کنترل تجهیزات و موتورها",
    "Signal Input/Output": "ورودی/خروجی و صدا",
    "Data Processing": "پردازش داده",
    "Timing": "زمان و زمان‌بندی",
    "Data Storage": "ذخیره‌سازی",
    "Other": "سایر",
    "Uncategorized": "دسته‌بندی‌نشده",
}


def make_opener():
    if PROXY:
        return urllib.request.build_opener(
            urllib.request.ProxyHandler({"http": PROXY, "https": PROXY})
        )
    return urllib.request.build_opener()


OPENER = make_opener()
# -------------------------


# ---------- ۱۰۰۰ کتابخانه پرکاربرد ESP (سنسور، LCD، شبکه و ...) ----------
# مرتب‌شده بر اساس محبوبیت؛ بعضی کتابخانه‌های کلاسیک ضروری (مثل NewPing و
# LiquidCrystal_I2C) به صورت دستی به لیست اضافه شده‌اند.
# نسخه قبلی این لیست در backup/popular_libraries_esp_1000.json ذخیره شده است.
POPULAR_LIBRARIES_ESP = [
    "lvgl", "FastLED", "ArduinoJson", "WiFiManager",
    "Blinker", "IRremote", "TFT_eSPI", "Blynk",
    "PubSubClient", "IRremoteESP8266", "Adafruit NeoPixel", "Simple FOC",
    "MFRC522", "Adafruit GFX Library", "Watchy", "PJON",
    "RadioLib", "HID-Project", "RF24", "ESP8266Audio",
    "DHT sensor library", "ESP8266 and ESP32 OLED driver for SSD1306 displays", "HomeSpan", "PID",
    "TinyGSM", "Adafruit SSD1306", "rc-switch", "WebSockets",
    "Kalman Filter Library", "elk", "LoRa", "USB Host Shield Library 2.0",
    "LovyanGFX", "MIDI Library", "Control Surface", "ESP32 HUB75 LED MATRIX PANEL DMA Display",
    "ESP32-audioI2S-master", "FabGL", "TaskScheduler", "WS2812FX",
    "ESP32-BLE-Gamepad", "Firmata", "GPIOViewer", "HomeKit-ESP8266",
    "GxEPD2", "micro-ecc", "ESP-DASH", "GUIslice",
    "libdivide", "M5Stack", "MySensors", "Mozzi",
    "NeoPixelBus by Makuna", "Time", "TinyGPSPlus", "aREST",
    "ESP8266 Weather Station", "NimBLE-Arduino", "SdFat", "UniversalTelegramBot",
    "Adafruit Unified Sensor", "ESPUI", "MQTT", "OneButton",
    "ArduinoMenu library", "autowp-mcp2515", "DallasTemperature", "ElegantOTA",
    "FluxGarage RoboEyes", "AutoConnect", "ArduinoThread", "WireGuard-ESP32",
    "PxMatrix LED MATRIX library", "ESP32 BLE Arduino", "ELMDuino", "CAN_BUS_Shield",
    "Heltec ESP32 Dev-Boards", "GxEPD", "RTClib", "CAN",
    "PU2CLR SI4735", "QRCode", "ssd1306", "mcp_can",
    "RFM69_LowPowerLab", "EspSoftwareSerial", "OSC", "AMY Synthesizer",
    "NeoGPS", "M5Unified", "LiquidCrystal I2C", "Heltec_ESP32_LoRa_v3",
    "Adafruit ST7735 and ST7789 Library", "IBM LMIC framework", "SmartMatrix", "ESP Async WebServer",
    "MCCI LoRaWAN LMIC library", "OneWire", "arduinoFFT", "Bounce2",
    "Adafruit TinyUSB Library", "ModbusMaster", "home-assistant-integration", "WebSerial",
    "JPEGDEC", "Encoder", "RemoteDebug", "SmartRC-CC1101-Driver-Lib",
    "EmonLib", "modbus-esp8266", "StepperDriver", "DSC Keybus Interface",
    "NTPClient", "TMCStepper", "Adafruit MQTT Library", "IonDB",
    "Espalexa", "Madgwick", "OBD2", "IotWebConf",
    "DW1000", "LilyGo-EPD47", "Bolder Flight Systems MPU9250", "lv_examples",
    "WiFiEsp", "SSD1306Ascii", "Button2", "AnimatedGIF",
    "Adafruit PWM Servo Driver Library", "ESP32TinyUSB", "bitluni ESP32Lib", "FastAccelStepper",
    "ArduinoOTA", "madflight", "Thermal Printer Library", "M5StickC",
    "Adafruit ILI9341", "SPIMemory", "esp_dmx", "EspMQTTClient",
    "Firebase Arduino Client Library for ESP8266 and ESP32", "LedControl", "MD_Parola", "Adafruit GPS Library",
    "Adafruit PN532", "SerialTransfer", "ThingSpeak", "Bolder Flight Systems SBUS",
    "TM1637", "Adafruit Fingerprint Sensor Library", "mjson", "BLEPeripheral",
    "EasyButton", "MPU6050", "lcdgfx", "RF24Mesh",
    "ArtnetWifi", "SerialFlash", "Battery Sense", "ClusterDuck Protocol",
    "JC_Button", "microReticulum", "SimpleKalmanFilter", "Sqlite3Esp32",
    "ESP32-OTA", "HeatpumpIR", "XInput", "DS3232RTC",
    "FauxmoESP", "Firebase ESP32 Client", "M5StickCPlus", "EByte LoRa E32 library",
    "AceButton", "CapacitiveSensor", "U8g2", "M5Cardputer",
    "esp32FOTA", "Firebase ESP8266 Client", "Adafruit BNO055", "HeliOS",
    "ESP32_HTTPS_Server", "ESP8266 Influxdb", "ESP_WiFiManager", "Adafruit PCD8544 Nokia 5110 LCD library",
    "ArduinoUnit", "DFRobotDFPlayerMini", "M5GFX", "AirGradient Air Quality Sensor",
    "EmberGL", "MCUFRIEND_kbv", "PS3 Controller Host", "Adafruit BME280 Library",
    "RotaryEncoder", "Adafruit BusIO", "Automaton", "VL53L0X",
    "M5ez", "ServoEasing", "Adafruit MCP23017 Arduino Library", "ESP32-USB-Soft-Host",
    "LibSSH-ESP32", "OneWireHub", "Rtc by Makuna", "RF24Network",
    "Ai Esp32 Rotary Encoder", "Adafruit TFTLCD Library", "ESP32Encoder", "ESP32Synth",
    "SevSeg", "tgx", "LinkedList", "MicroShell",
    "ArduinoBLE", "WiFiEspAT", "PicoMQTT", "ESP32-BLE-MIDI",
    "XBee-Arduino library", "arduino-timer", "ezTime", "CircularBuffer",
    "Radio", "Google Cloud IoT Core JWT", "MD_MAX72XX", "Adafruit Motor Shield library",
    "EloquentTinyML", "M5Stack-SD-Updater", "MySQL Connector Arduino", "SimpleCLI",
    "XPT2046_Touchscreen", "JLed", "HttpClient", "arduinoVNC",
    "EnableInterrupt", "KWP2000", "UIPEthernet", "Adafruit TouchScreen",
    "Adafruit ADS1X15", "AppleMIDI", "GyverPortal", "Adafruit Thermal Printer Library",
    "ResponsiveAnalogRead", "RGB matrix Panel", "TMC2209", "ArtNet",
    "Legoino", "LoRaMesher", "PZEM004Tv30", "IRMP",
    "Adafruit LED Backpack Library", "ArduinoHttpClient", "aWOT", "Hello Drum",
    "ESPAsync_WiFiManager", "InkplateLibrary", "MPU9250", "BLE-MIDI",
    "souliss", "PacketSerial", "LiquidCrystal", "Timezone",
    "LiquidMenu", "TeensyStep", "Keypad", "Tiny4kOLED",
    "MCCI Arduino LoRaWAN Library", "HX711_ADC", "OpenTherm Library", "Etherkit Si5351",
    "ILI9341_t3", "M5Core2", "ESP32_Display_Panel", "ESP-StepperMotor-Server",
    "SparkFun MAX3010x Pulse and Proximity Sensor Library", "SX126x-Arduino", "tinyproto", "SparkFun u-blox GNSS Arduino Library",
    "StreamUtils", "Ethernet", "Adafruit BMP280 Library", "BitBang_I2C",
    "GEM", "hd44780", "CRSFforArduino", "SinricPro",
    "TJpg_Decoder", "ESPHap", "Talkie", "MakeBlockDrive",
    "BH1750", "FirebaseClient", "OctoWS2811", "ESP32 Digital RGB LED Drivers",
    "PNGdec", "ESP32Time", "uClock", "Adafruit CC3000 Library",
    "M5Atom", "EspNowCam", "AIfES for Arduino", "Adafruit AHRS",
    "Adafruit Floppy", "ESP8266 MQTT Mesh", "LCDMenuLib2", "QuickPID",
    "SensorLib", "MIDIcontroller", "SimpleFOCDrivers", "ESP Telnet",
    "JPEGDecoder", "3BC Language Virtual Machine", "Basecamp", "ros2arduino",
    "SerialDebug", "BME280", "PCF8574 library", "Brzo I2C",
    "OneBitDisplay", "Adafruit BMP085 Library", "Adafruit SleepyDog Library", "MPU6050_tockn",
    "DHT sensor library for ESPx", "M5Stack_Avatar", "DFPlayerMini_Fast", "bb_spi_lcd",
    "eFLL", "LDS", "LcdMenu", "SocketIoClient",
    "TM16xx LEDs and Buttons", "SigmaDSP", "PulseSensor Playground", "IBusBM",
    "LilyGo-AMOLED-Series", "Adafruit INA219", "FastEPD", "ArduinoUniqueID",
    "WifiLocation", "SensorFusion", "ArduinoOSC", "ESP32DMASPI",
    "OttoDIYLib", "TinyWireM", "ArduinoMqttClient", "BSEC Software Library",
    "ld2410", "Adafruit IO Arduino", "Adafruit Motor Shield V2 Library", "BasicLinearAlgebra",
    "MQUnifiedsensor", "WakeOnLan", "Mini Grafx", "TheengsDecoder",
    "bb_epaper", "CmdMessenger", "QC3Control", "Arduino OPL2",
    "DS3231", "TinyMqtt", "AccelStepper", "ADS1X15",
    "MotorCell", "C_StateMachine", "FastIMU", "ESP Mail Client",
    "Beelan LoRaWAN", "ESP32 BLE ANCS Notifications", "ESP32Servo", "FastLED NeoMatrix",
    "MAX30100lib", "Adafruit FONA Library", "FastBot", "Json Streaming Parser",
    "Mahony", "PsychicHttp", "EspUsbHost", "SD",
    "LPD8806", "MH-Z19", "SparkFun 9DoF IMU Breakout - ICM 20948 - Arduino Library", "TheThingsNetwork",
    "Ticker", "ANTIRTOS", "EasyDDNS", "LIDAR-Lite",
    "USB-MIDI", "Adafruit NeoMatrix", "ss_oled", "EthernetWebServer",
    "LittleFS_esp32", "PageBuilder", "ThingsBoard", "ArduinoTrace",
    "ESP-WiFiSettings", "Adafruit BluefruitLE nRF51", "Arduino_JSON", "ESP32TimerInterrupt",
    "Adafruit SPIFlash", "AS5600", "AUnit", "Sqlite Micro Logger",
    "ConfigManager", "EncButton", "ConfigurableFirmata", "Eventually",
    "ChronosESP32", "Opentherm", "ESP32-HTTP-Client", "Plotter",
    "BresserWeatherSensorReceiver", "AceRoutine", "ArduinoLog", "ESP Rotary",
    "uBitcoin", "M5EPD", "NtpClientLib", "SDI-12",
    "Adafruit WS2801 Library", "ESP32Console", "esp-fs-webserver", "Adafruit EPD",
    "Cpp_StateMachine", "ESP32-Chimera-Core", "VL53L1X", "Wasm3",
    "ESP-FlexyStepper", "SimpleFTPServer", "Brasilino", "OpenFontRender",
    "TOTP library", "SPIFlash_LowPowerLab", "Adafruit Circuit Playground", "Adafruit MPU6050",
    "SpotifyEsp32", "IRLremote", "ServoESP32", "ESP32 AnalogWrite",
    "GyverOLED", "roo_display", "TimeAlarms", "Adafruit_VL53L0X",
    "Async TCP", "NmraDcc", "OV5640 Auto Focus for ESP32 Camera", "PS2Keyboard",
    "ADS1115_WE", "SSLClient", "U8g2_for_Adafruit_GFX", "mcp_canbus",
    "MPU6050_light", "EEPROMEx", "ESPVGAX", "INA2xx",
    "TelnetStream", "Adafruit ESP8266", "EloquentArduino", "Adafruit TCS34725",
    "EloquentEsp32cam", "EthernetENC", "LilyGoLib", "NRFLite",
    "PsxNewLib", "PU2CLR RDA5807", "ANTPLUS-Arduino", "ACS712",
    "LoRa Serialization", "PS2KeyAdvanced", "lv_arduino", "SoftwareWire",
    "WiFi101", "FastCRC", "Somfy_Remote_Lib", "ESP32-TWAI-CAN",
    "ESP Async E1.31", "DFPlayer Mini Mp3 by Makuna", "L298N", "NeuralNetwork",
    "PCF8574", "Azure SDK for C", "MAX6675 library", "BackgroundAudio",
    "WiFi", "PMS Library", "TFT_eWidget", "CTBot",
    "ezButton", "EByte LoRa E22 library", "FastPID", "Adafruit SSD1351 library",
    "Adafruit VS1053 Library", "MusicWithoutDelay", "Ramp", "UbxGps",
    "AutoAnalogAudio", "DS1307RTC", "ESP32_Host_MIDI", "ESP8266Scheduler",
    "SimpleDHT", "sunset", "ESP32-targz", "FreqCount",
    "LCDMenuLib", "QTRSensors", "RFID_MFRC522v2", "Shellminator",
    "SoftWire", "SparkFun u-blox Arduino Library", "Easy Nextion Library", "ESP32_VS1053_Stream",
    "JTAG", "ShiftRegister74HC595", "MobaTools", "LSM303",
    "SIM800L HTTP connector", "FifteenStep", "Iridium SBD", "Kalman",
    "LiquidCrystal_PCF8574", "EByte LoRa E220 library", "StateMachine", "Ultrasonic",
    "YoutubeApi", "ArduinoIoTCloud", "Adafruit ImageReader Library", "EspNow2Mqtt",
    "HamShield", "htcw_gfx", "pngle", "ALA",
    "sTune", "Adafruit ADXL345", "Adafruit BME680 Library", "Adafruit GC9A01A",
    "Adafruit VC0706 Serial Camera Library", "TetrisAnimation", "XPowersLib", "Adafruit MLX90614 Library",
    "AcaiaArduinoBLE", "HLW8012", "NetWizard", "QMC5883LCompass",
    "TelegramBot", "Tuya_WiFi_MCU_SDK", "DigitalIO", "GSMSim",
    "RF24Ethernet", "Settings", "CodeCell", "E131",
    "QNEthernet", "SparkFun BME280", "Adafruit LiquidCrystal", "Approximate",
    "CheapStepper", "GoProControl", "IOTAppStory-ESP", "FujitsuAC",
    "NintendoSwitchControlLibrary", "Politician", "AESLib", "DMXUSB",
    "ESPiLight", "ESP32 ESP32S2 AnalogWrite", "Nintendo Extension Ctrl", "Stepper",
    "CayenneLPP", "M5StickCPlus2", "ModbusRTUSlave", "mWebSockets",
    "INA226", "ArduPID", "bsec2", "DShotRMT",
    "HX711", "ICM42688", "AutoPID", "CoogleIOT",
    "Dynamixel2Arduino", "I2C_EEPROM", "MD_MIDIFile", "Meshtastic",
    "esp-ps5", "SoftTimer", "CoAP simple library", "Fabrik2D",
    "thinger.io", "Vrekrer SCPI parser", "DS18B20", "RingBuf",
    "ANT-Arduino", "AsyncEspFsWebserver", "ChatGPT_Client", "Etherkit JTEncode",
    "ssd1306xled", "Task by Makuna", "Bolder Flight Systems UBLOX", "OBD2 K-Line",
    "tcMenu", "Chrono", "XboxSeriesXControllerESP32_asukiaaa", "DHTNEW",
    "Joystick_ESP32S2", "PersWiFiManager", "TeensyDMX", "Adafruit seesaw Library",
    "MicroNMEA", "PCA9685 16-Channel PWM Driver Module Library", "Vector", "Arduino_ConnectionHandler",
    "ArduLora", "AskSinPP", "Fingerprint Scanner TTL", "Preferences",
    "TinyUPnP", "Adafruit nRF8001", "Adafruit SH110X", "Adafruit SHT31 Library",
    "BMC", "RingBufCPP", "Adafruit SSD1331 OLED Driver Library for Arduino", "AsyncHTTPRequest_Generic",
    "Button", "DMXSerial2", "DmxSimple", "Adafruit RGB LCD Shield Library",
    "EmbeddedMqttBroker", "Ethernet3", "ESP8266 QRcode", "Queue",
    "Sim Racing Library", "SparkFun u-blox GNSS v3", "ESP32_BleSerial", "MPU9250_WE",
    "Pubnub", "ACAN2515", "Adafruit MAX31855 library", "ESPConnect",
    "M5AtomS3", "OneWireNg", "SimpleFSM", "Dimmable Light for Arduino",
    "ESP8266TimerInterrupt", "GovoroxSSLClient", "LibPrintf", "WiFiWebServer",
    "Adafruit MAX31865 library", "Adafruit MCP4725", "AsyncTelegram2", "ESP-Google-Sheet-Client",
    "LilyGo-T-RGB", "MPU9250_asukiaaa", "MsTimer2", "ESP32-OTA-Pull",
    "SBUS2", "Sim800L Library Revised", "uStepper", "Adafruit DotStar",
    "ArduinoBearSSL", "esp8266-google-home-notifier", "Lixie", "AXP202X_Library",
    "FixedPoints", "PCF8575", "phyphox BLE", "Simple-Hydroponics-Arduino",
    "SparkFun VL53L1X 4m Laser Distance Sensor", "WebSockets_Generic", "Adafruit AMG88xx Library", "Adafruit MPR121",
    "HCSR04", "LoRaLayer2", "SerialCommands", "FastBot2",
    "PCD8544", "Regexp", "Sqlite3 for ESP8266", "uRTCLib",
    "Adafruit BMP085 Unified", "Adafruit Protomatter", "Ethernet2", "movingAvg",
    "SNMP_Agent", "SparkFun BNO080 Cortex Based IMU", "ESP32-RTSPServer", "ESPLogger",
    "SpeedyStepper", "Adafruit NeoPXL8", "CRC", "Cytron Motor Drivers Library",
    "EspSaveCrash", "TFT_22_ILI9225", "TM1638plus", "Adafruit PixelDust",
    "EDB", "ESP32 Mail Client", "IniFile", "Windows Virtual Shields for Arduino",
    "M5CoreS3", "Nano33BLESensor", "WebSockets2_Generic", "DoubleResetDetector",
    "MsgPacketizer", "Seeeduino GPRS", "TeensyTimerTool", "ZMPT101B",
    "Adafruit TSL2561", "Ch376msc", "DFRobot_PH", "elapsedMillis",
    "HCSR04 ultrasonic sensor", "SLIC", "Adafruit Arcada Library", "Arduino_ESP32_OTA",
    "BME68x Sensor library", "Grove - LCD RGB Backlight", "SmartMatrix GFX", "SparkFun SCD30 Arduino Library",
    "APA102", "DMD2", "ESP_EEPROM", "PCMFlowG722",
    "Ringo by CircuitMess Library", "Seeed Arduino Sketchbook", "TFT", "AceTime",
    "Adafruit BNO08x", "JDI_MIP_Display", "LilyGO T-Wristband and T-Glass", "ReactESP",
    "S.Port sensor library for FrSky", "Sensirion Gadget BLE Arduino Lib", "SoapESP32", "Tlc5940",
    "TM1637TinyDisplay", "Trellis", "ACAN2517FD", "Adafruit DAP library",
    "DeepSleepScheduler", "EMailSender", "SDS011 sensor Library", "Seeed Arduino LSM6DS3",
    "TTN_esp32", "ArduinoECCX08", "CRC32", "EasyBuzzer",
    "ESP32 I2C Slave", "ESP8266MQTTClient", "M5Dial", "Neotimer",
    "pdi-framework", "Pozyx", "Sensirion I2C SCD4x", "sMQTTBroker",
    "Synapse", "WiFiMQTTManager Library", "WiFiProvisioner", "ACAN_ESP32",
    "Fetch", "ILI9341_T4", "keybrd", "SparkFun APDS9960 RGB and Gesture Sensor",
    "SparkFun Micro OLED Breakout", "absmouse", "Adafruit DRV2605 Library", "BLEOTA",
    "Bootstrapper", "EmbUI", "EPD Painter", "esp8266-google-tts",
    "ESPAsyncHTTPUpdateServer", "Freenove WS2812 Lib for ESP32", "Multi_OLED", "TinyLoRa",
    "WebConfig", "CPUVolt", "IFTTTMaker", "Irisoled",
    "JPEGENC", "MCP23017", "MH-Z CO2 Sensors", "Smoothed",
    "StateSpaceControl", "Yet Another Arduino Wiegand Library", "Adafruit LIS3DH", "CST816S",
    "esp8266_mdns", "ESPSupabase", "LoRaRF", "MultiButton",
    "Smartcar shield", "SparkFun MPU-9250 9 DOF IMU Breakout", "WebServer_WT32_ETH01", "MyLD2410",
    "Tasker", "VanBus", "Adafruit AHT10", "Adafruit AHTX0",
    "Dusk2Dawn", "ESP32MQTTClient", "WebSerialLite", "WiiChuck",
    "Adafruit RA8875", "BlueRobotics MS5837 Library", "CayenneMQTT", "Geometry",
    "GT7 UDP Telemetry Parser", "IP236x", "L3G", "lwIOLink",
    "MedianFilter", "SpritzCipher", "ACROBOTIC SSD1306", "Adafruit SHARP Memory Display",
    "ArduinoMqtt", "DHT11", "EloquentVision", "LEDMatrixDriver",
    "NeoPatterns", "NXPMotionSense", "PCF8575 library", "readguy",
    "TFMPlus", "Tween", "ADS1256", "FreqMeasure",
    "I2CSoilMoistureSensor", "Infrared", "ModuleInterface", "MQ131 gas sensor",
    "OpenWeather", "ProtoBot", "ReefwingAHRS", "RingBuffer",
    "arduino-sht", "DueFlashStorage", "EasyOpenTherm", "Embedis",
    "ESP OTA GitHub", "ESP32SPISlave", "Grove Temperature And Humidity Sensor", "LocoNet",
    "SolarCalculator", "Waveshare ILI9486", "AnalogMultiButton", "ClickButton",
    "cQueue", "ESP32_USB_STREAM", "I2CKeyPad", "MD_Menu",
    "RemoteXY", "AsyncMQTT_Generic", "Audio - Adafruit Fork", "Bitcraze PMW3901",
    "Eigen", "FlexyStepper", "ICM20948_WE", "Lepton FLiR Thermal Camera Module Library",
    "RPINOW", "Stator", "WiFiMan", "Adafruit LSM303DLHC",
    "FadeLed", "Midier", "TeensyVariablePlayback", "TridentTD_Linenotify",
    "DFRobot_SIM808", "QC2Control", "SNMP Manager", "unzipLIB",
    "VL6180X", "Adafruit TSL2591 Library", "aREST UI", "Canon BLE remote",
    "electricui-embedded", "ModbusRTUMaster", "Nova Fitness Sds dust sensors library", "TR064",
    "xsens_mti", "ClimateGuard RadSens", "esp32_ftpclient", "FastLEDHub",
    "IbusTrx", "lx16a-servo", "NETSGPClient", "NTC_Thermistor",
    "SparkFun External EEPROM Arduino Library", "SparkFun LSM6DS3 Breakout", "SparkFun LSM9DS1 IMU", "TS4231 Library",
    "AsyncDelay", "CSV Parser", "EEPROM_Rotate", "Firebase Arduino based on WiFiNINA",
    "Koyn", "MsgPack", "OLED_SSD1306_Chart", "Adafruit CCS811 Library",
    "Adafruit LSM6DS", "Analog Buttons", "CmdParser", "ESP32-PSRamFS",
    "EWMA", "LoRaNow", "M5StackChan", "Rosserial Arduino Library",
    "RunningAverage", "Streaming", "Voltage Reference", "AlertMe",
    "Arduino_DebugUtils", "CC1101", "Dictionary", "Pixie",
    "ggwave", "Grove - 125KHz RFID Reader", "Newt_Display", "Smooth",
    "SparkFun ADXL345 Arduino Library", "TAMC_GT911", "Gingoduino", "LongFi",
    "RTC", "Shutters", "Adafruit WipperSnapper", "AGirs",
    "Bleeper", "Bolder Flight Systems BMI088", "DebugLog", "DS2",
    "Ephemeris", "HC-SR04", "ILI9341_t3n", "MAVLink",
    "Mouse", "MPG", "PubSubClient3", "Ucglib",
    "base64", "DabbleESP32", "Ds1302", "Electronic Cats PN7150",
    "M5Stack_TreeView", "OneSheeld", "PrintEx", "ArduinoGraphics",
    "BGWiFiConfig", "FirebaseJson", "FlowSensor", "FT81x Arduino Driver",
    "HijelHID_BLEKeyboard", "MobaLedLib", "SuplaDevice", "Adafruit SGP30 Sensor",
    "CC3000 MDNS", "CirquePinnacle", "CronAlarms", "EncoderTool",
    "genieArduino", "INA226_WE", "M5Unit-ENV", "MiDispositivoMIDI_V3",
    "SID6581", "SparkFun Simultaneous RFID Tag Reader Library", "YAMLDuino", "AIS_NB_BC95",
    "ArduinoSensors", "ESP32-SpeexDSP", "ESP_DoubleResetDetector", "ESPAsync_WiFiManager_Lite",
    "mcu-renderer", "Nostr", "Pixie_Chroma", "Redis for Arduino",
    "RF433any", "SparkFun Spectral Triad AS7265X", "Adafruit MCP23008 library", "AsyncTimer",
    "BlueDisplay", "ChirpSDK", "Dabble", "DCF77",
    "ELMo", "Heltec ESP8266 Dev-Boards", "PMW3360 Module", "SHT31",
    "SoftI2C", "controlVoltage", "DDC-CI VPC library", "Esp32WifiManager",
    "Adafruit HMC5883 Unified", "Adafruit APDS9960 Library", "Crypto", "Adafruit Si7021 Library",
    "Adafruit HTU21DF Library", "Adafruit L3GD20 U", "Adafruit VEML6070 Library", "ESP Async TCP",
    "LiquidCrystal_I2C", "AsyncTCP", "NewPing", "Painless Mesh",
]

# ۱۰۰۰ کتابخانه پرکاربرد AVR (و کتابخانه‌های عمومی سازگار با AVR)
# کتابخانه‌های اختصاصی AVR مثل Servo، TimerOne، EtherCard، MIDIUSB و ...
POPULAR_LIBRARIES_AVR = [
    "Low-Power", "EtherCard", "FreeRTOS", "TMRpcm",
    "MIDIUSB", "Corsair Lighting Protocol", "TimerOne", "LogicAnalyzer",
    "VGAX", "SoftI2CMaster", "DMXSerial", "TVout",
    "AltSoftSerial", "Arduboy", "ArduinoSTL", "Servo",
    "PinChangeInterrupt", "Arduboy2", "Nintendo", "ArduinoModbus",
    "BTLE", "Keyboard", "arduino-fsm", "USBMIDI",
    "arduino-menusystem", "SoftModem", "NeoSWSerial", "Gamebuino Classic",
    "Tone", "PololuLedStrip", "U8glib", "SevenSegmentTM1637",
    "MSGEQ7", "CONTROLLINO", "tinySPI", "TMC2130Stepper",
    "WiFiNINA", "Sleep_n0m1", "ps2dev", "Volume",
    "DigiCombo", "HardwareSerial_RS485", "ADCTouch", "dcf77_xtal",
    "TimerInterrupt", "LowPower_LowPowerLab", "PCM", "SoftPWM",
    "dw-link", "EEPROMWearLevel", "RBL_nRF8001", "TimerThree",
    "uArmLibrary", "TinySnore", "TMC2208Stepper", "FastGPIO",
    "OPC", "ATtinySerialOut", "Buzz", "Parse Arduino SDK",
    "PPMEncoder", "Zumo32U4", "EtherSia", "STM32duino ST25DV",
    "RC_ESC", "SwissHandmade MiniPirate", "DU-INO", "fix_fft",
    "WiFiSpi", "USIWire", "FingerLib", "Gesture PAJ7620",
    "GyverPID", "PrometheusArduino", "SparkFun BQ27441 LiPo Fuel Gauge Arduino Library", "TFT Touch Shield v2.0",
    "uStepper S", "Adafruit FT6206 Library", "AWS-SDK-ESP8266", "efont Unicode Font Data",
    "GyverStepper", "IP5306_I2C", "Neurona", "NTP",
    "PWMMotorControl", "RTC RV-3028-C7 Arduino Library", "simpleRPC", "SimpleSerialShell",
    "AIChatBot", "AP33772S", "CommandParser", "DRA818",
    "DualVNH5019MotorShield", "Gaussian", "MySQL_MariaDB_Generic", "OLED SSD1306 - SH1106",
    "RunningMedian", "U8glib-HAL", "avrtos", "INA219_WE",
    "MQTTPubSubClient", "Phant", "programmable_air", "ProtoCentral ADS1220 24-bit ADC Library",
    "ProtoCentral MAX30003 ECG AFE Sensor Library", "QuickCharge", "GoogleMapsApi", "LMP91000",
    "MatrixMath", "max7219", "OBD2 CanBus", "PID_v2",
    "PulsePosition", "QN8066", "STS_Servos", "vovagorodok_ArduinoBleOTA",
    "ZikoMatrix", "ADXL345_WE", "Countimer", "ESP32MotorControl",
    "ESP8266_AT_WebServer", "ESPDateTime", "HUB75nano", "MCP23S17",
    "RS485", "Seeed Arduino SSCMA", "SerialUI", "Switch",
    "ThermistorLibrary", "Adafruit MP3", "ArduinoMDNS", "ButtonFever",
    "ContinuousStepper", "Ethernet_Generic", "Forgetfulino", "heltec-eink-modules",
    "ICM42670P", "microDS18B20", "PNGenc", "PololuMaestro",
    "RRE Font Library", "SensorModbusMaster", "ShiftRegister-PWM-Library", "Shifty",
    "Adafruit Si5351 Library", "ADCTouchSensor", "ArxContainer", "Bluepad32 for NINA-W10 boards",
    "EMUcan", "FR_Math", "Mini QOI", "OctoPrintAPI",
    "PixhawkArduinoMAVLink", "TwitterApi", "Adafruit AVRProg", "Adafruit FRAM I2C",
    "Adafruit MPL3115A2 Library", "avdweb_AnalogReadFast", "BareBoneSim800", "CD74HC4067",
    "GY521", "MagStripe", "MegunoLink", "RGB",
    "SdFat - Adafruit Fork", "SparkFun ATECCX08a Arduino Library", "SparkFun VL53L5CX Arduino Library", "Yaesu FT857D CAT",
    "Adafruit HX8357 Library", "Adafruit Trellis Library", "Adafruit Zero FFT Library", "ADS1220_WE",
    "ArduinoQueue", "ArduRoomba", "ArduZ80", "AS5047P",
    "BlockNot", "Callback", "EloquentSurveillance", "EthernetWebServer_SSL",
    "FrequencyDetector", "gma3", "Grove 4-Digit Display", "GSM",
    "GyverOS", "HAMqttDevice", "MCP23017_WE", "NeoNextion",
    "PU2CLR SI470X", "RBD_Timer", "SafeString", "SparkFun AS3935 Lightning Detector Arduino Library",
    "SparkFun BNO08x Cortex Based IMU", "ST7789 AVR", "Adafruit AS7341", "Adafruit PM25 AQI Sensor",
    "Ambient ESP32 ESP8266 lib", "BME680", "FRAM_I2C", "microLED",
    "NeoPixelConnect", "ProcessScheduler", "Shift Register LED Matrix Lib", "THERMISTOR",
    "TinyDHT sensor library", "Tsunami", "Adafruit MCP9808 Library", "AY3891x",
    "EmbAJAX", "FDC2214", "J1850 VPW Arduino Transceiver Library", "libasm",
    "Packetizer", "StringSplitter", "zlib_turbo", "Adafruit MLX90640",
    "Arduino_Modulino", "hp_BH1750", "Kinematics", "MCP4725",
    "MD_UISwitch", "ProtoCentral MAX86150 PPG and ECG IC library", "SparkFun CCS811 Arduino Library", "SX1509 IO Expander",
    "TCA9548", "TMC429", "VS1053 for use with SdFat", "BTS7960",
    "digitalWriteFast", "FanController", "InterpolationLib", "MCP_DAC",
    "ProtoCentral ADS1262 32-bit precision ADC Library", "PU2CLR SI4844", "Seeed Arduino FS", "StreamDebugger",
    "ACE128", "AceSegment", "Allocator", "AMT630A_OSD",
    "Analog-Digital Multiplexers", "Arduboy-TinyFont", "avdweb_VirtualDelay", "ConfigAssist",
    "DABDUINO", "EduIntro", "ESP-NOW MIDI", "Grove - OLED Display 0.96",
    "MD_AD9833", "MultiMap", "Queuetue HX711 Library", "TFMini",
    "Ubidots MQTT for ESP8266", "Capacitor", "DFRobot_SIM7000", "MCP7940",
    "Multi_BitBang", "my92xx", "MyOwnBricks", "OpenMenuOS",
    "OpenMV Arduino RPC", "RockBLOCK-9704", "SparkFun ATSHA204 Library", "TFLI2C",
    "TinyScreen", "UiUiUi", "VGAXUA", "Volume 3",
    "Adafruit STMPE610", "Adafruit TLC5947", "Adafruit_VL6180X", "ArduboyTones",
    "Blinkenlight", "EncoderButton", "ESP_SSLClient", "HLK-LD2450",
    "I2C-Sensor-Lib iLib", "LCDBigNumbers", "MAX30100", "MBUSPayload",
    "MultiFuncShield", "N64Controller", "Pico_USB_Disp", "PL_microEPD",
    "QuarkTS", "Sharer", "Simple-SolarTracker-Arduino", "TickTwo",
    "TimerMs", "xy6020l", "ArduinoIRC", "BBQ10Keyboard",
    "Brief", "Ethernet_Shield_W5200", "FirmataExpress", "Goertzel",
    "hackAIR", "IFX007T-Motor-Control", "kari", "MS5611",
    "MX1508", "SIM808", "SimpleDCMotor", "SimpleEspNowConnection",
    "TimerInterrupt_Generic", "TM1637 Driver", "Trill", "Uptime Library",
    "WiFiNINA_Generic", "arduino-timer-api", "Arduino_Sensorkit", "Comp6DOF_n0m1",
    "ESP32epdx", "Framebuffer GFX", "HT1632", "I2Cwrapper",
    "MDNS_Generic", "Mirobot", "Norman", "OSFS",
    "Pico_Bidir_DShot", "Pushbutton", "QList", "SevSegShift",
    "STM32duino LSM6DSOX", "swRTC", "unoHID", "ABB PowerOne Aurora inverter communication protocol",
    "Adafruit FRAM SPI", "Adafruit IS31FL3731 Library", "Adafruit LSM9DS0 Library", "Adafruit Sensor Lab",
    "Adafruit SSD1306 Wemos Mini OLED", "Arduino_LSM6DS3", "Arduino_LSM9DS1", "CoinMarketCapApi",
    "CS5530", "DWIN_DGUS_HMI", "GyverNTP", "hueDino",
    "INA219", "INA228", "LCD_I2C", "LIN master emulation with background operation",
    "MD_YM2413", "portenta-pro-community-solutions", "PowerMonitor", "SharpDistSensor",
    "SimpleRotary", "SlackAPI", "SPI VFD", "STM32duino VL53L8CX",
    "TaskManager", "TinyOLED-Fonts", "TM1650", "Unistep2",
    "AD9833", "Adafruit microbit Library", "Adafruit TensorFlow Lite", "ALog",
    "DFRobot_HuskylensV2", "DigitLedDisplay", "eOS", "Grove - Infrared Receiver And Emitter",
    "LoraSx1262", "MD_REncoder", "Adafruit BMP3XX Library", "ArduinoDMX",
    "AxisJoystick", "Bolder Flight Systems Eigen", "CarreraDigitalControlUnit", "CoopThreads",
    "DHT20", "DHTlib", "Embedded Template Library ETL", "extEEPROM",
    "GCodeParser", "Grove Ultrasonic Ranger", "LSM6", "MqttLogger",
    "PU2CLR AKC695X", "ReefwingMSP", "retroTerm", "SparkFun Qwiic IR Thermometer MLX90614 Arduino Library",
    "STM32duino LSM6DSL", "WiFiManager_NINA_Lite", "ZumoShield", "AccelStepperWithDistances",
    "Adafruit Si4713 Library", "Array", "CEClient", "FastDisplayPrototyping",
    "Grove - LoRa Radio 433MHz 868MHz", "Gyver433", "HoverboardAPI", "HT16K33",
    "losant-mqtt-arduino", "MAX6675", "MD_YX5300", "MQ135",
    "PDLS_EXT3_Basic_Global", "PHPoC", "RBD_Button", "RemoteDebug2",
    "sACN", "simple ht16k33 library", "SparkFun DMX Shield Library", "StereoSID",
    "STM32encoder", "STUSB4500", "Timer", "TinyGPS",
    "WearLeveling", "Adafruit AM2315", "Adafruit ICM20649", "Adafruit ICM20X",
    "Adafruit seesaw Peripheral", "Arducam_Mega", "Arduino_APDS9960", "BlenderServoAnimation",
    "CurveFitting", "DFRobot_BMI160", "Easy NeoPixels", "FourteenSegDisplay",
    "imuFilter", "LPD6803 RGB Pixels", "MideaIRWrapper", "nanoFORTH",
    "NeoPixel Painter", "PCF8591 library", "pdulib", "ProtoCentral FDC1004 Capacitive Sensor Library",
    "RadioHead", "ReGIS", "ShiftDisplay", "Sodaq_nbIOT",
    "SparkFun HTU21D Humidity and Temperature Sensor Breakout", "TonePitch", "Webbino", "AdvancedLogger",
    "Arduino-Websocket-Fast", "Board Identify", "C_Allocator", "CFSM",
    "Commander", "DigiFont", "Endo-Continuum-Robot", "ESP32 Lite Pack Library",
    "fp64lib", "HaierProtocol", "i2cdetect", "leOS2",
    "LibLanc", "MBusinoLib", "MCP23017_RT", "MD_DS3231",
    "MD_TCS230", "MicroOsc", "NTPClient_Generic", "PyDuinoBridge",
    "Sensirion I2C SEN66", "ServoInput", "ServoSmooth", "SimplePortal",
    "Small e-paper Shield V2", "Sodaq_DS3231", "SparkFun Weather Meter Kit Arduino Library", "Statistic",
    "uICAL", "Adafruit TinyFlash", "ArduinoHttpServer", "AsyncMQTT_ESP32",
    "base64_encode", "CRMX_TimoTwo", "Embedded Type-C PID", "EspBootstrap",
    "FiaPhy", "FTDebouncer", "Grove LED Bar", "HardWire",
    "NOKIA5110_TEXT", "Open RTS", "PololuRPiSlave", "PWMServo",
    "RotaryDial", "Seeed Arduino Mic", "Seeed Arduino rpcWiFi", "SinricPro_Generic",
    "SparkFun BMI270 Arduino Library", "ssd1327", "SunPosition", "TFMPI2C",
    "YuaMQTT", "ACAN2517", "Adafruit Keypad", "ANSI",
    "ArduLite", "CIE-PN532", "CuteBuzzerSounds", "DFPlayerMini",
    "DFRobot_ID809", "DigiKeyboardFr", "DovesLapTimer", "DS18B20_RT",
    "EEManager", "FastTrig", "GyverBME280", "GyverFilters",
    "ICP-101xx Pressure Sensor Library", "LiquidCrystal I2C Multilingual", "Lixie II", "MaerklinMotorola",
    "Magellan_SIM7020E", "Mcp3208", "MCP4728", "ModbusConfig",
    "mString", "Paperdink", "PCMFlow", "pid-autotune",
    "RevEng PAJ7620", "Seeed Arduino Audio", "SevenSeg", "SparkFun WM8960 Arduino Library",
    "STM32duino LSM6DS3", "TIFF_G4", "TM1637_RT", "ad7124",
    "Adafruit 10DOF", "Commander-API", "DFRobot_GDL", "EasyNTPClient",
    "GifDecoder", "Grove-3-Axis-Digital-Accelerometer-2g-to-16g-LIS3DHTR", "GyverNTC", "HLK-LD245X",
    "InputEvents", "InternalTemperature", "LedDisplay", "LIN master portable",
    "LiquidCrystal_I2C_Hangul", "MicroDebug", "ODriveArduino", "PPM-reader",
    "ProtoCentral ADS1292R ECG and Respiration boards library", "R30X-Fingerprint-Sensor-Library", "r89m Buttons", "S8_UART",
    "Sensirion I2C SHT4x", "SimpleHOTP", "SSD1306 OLED Display", "TCP over Serial",
    "tinyECC", "TinyStepper_28BYJ_48", "UniversalTransmitter", "WeatherStationDataRx",
    "WiFiWire", "Accelerometer ADXL345", "Adafruit Feather OLED", "Adafruit MAX1704X",
    "AM4096", "AnalogTouch", "AVR_PWM", "bluemicro_hid",
    "Braccio", "DFRobot_DF2301Q", "EmbeddedTerminal", "FTOLED",
    "FunctionGenerator", "GoPRO", "Grove - Barometer Sensor BME280", "Grove - Multichannel Gas Sensor",
    "GyverSegment", "HX711_MP", "IRsmallDecoder", "LIS3MDL",
    "MAX1704X", "mudlink", "MultiButtons", "NoDelay",
    "OmEspHelpers", "Pelco_And_Arduino", "Pixel_Spork", "qlibs",
    "RadiationWatch", "Rfid134 by Makuna", "SakuraIO", "SerialMP3Player",
    "SHT2x", "SonarI2C", "SparkFun Qwiic Scale NAU7802 Arduino Library", "SparkFun Swarm Satellite Arduino Library",
    "StreamLib", "TwitchApi", "Volume2", "XboxControllerNotificationParser",
    "AceCommon", "Adafruit MAX31856 library", "Adafruit MCP3008", "BitBool",
    "CoopTask", "DHTStable", "EspHtmlTemplateProcessor", "FrequencyTimer2",
    "GyverButton", "GyverMAX7219", "GyverPower", "HLK-LD6002",
    "KerbalSimpit", "MD_Cubo", "MicroFlow", "MPC_ruih",
    "Music Shield", "Nokia 5110 LCD library", "PN5180", "SparkFun LTE Shield Arduino Library",
    "SparkFun TLC5940", "SunRise", "TBPubSubClient", "TCA9548A",
    "TFT Touch Shield V1.0", "Touch Screen Driver", "u-blox GNSS", "ULWOS2",
    "VEML6040", "Z80", "Adafruit HUSB238 Library", "Adafruit INA260 Library",
    "Adafruit SSD1327", "BotleticsSIM7000", "CRSF", "cst816t",
    "DCCpp", "DFRobot_BMX160", "ESPManager", "FIR filter",
    "GRGB", "GyverGFX", "GyverIO", "HardwareBLESerial",
    "Homeyduino", "I2C", "ICM45686", "INA3221_RT",
    "KY040-rotary", "LiquidCrystal_74HC595", "MCP79412RTC", "Mhz19",
    "MiCS6814-I2C", "munet", "PCM51xx DAC", "PixelMaestro",
    "POV library", "ptScheduler", "Qmi8658c", "QuickStats",
    "Sharp GP2Y Dust Sensor", "SparkFun STUSB4500", "SparkFun UM980 Triband RTK GNSS Arduino Library", "Telemetrix4Arduino",
    "TinyMPU6050", "UHS2-MIDI", "uKit Explore", "WiFiNINA_-_Adafruit_Fork",
    "ACAN_T4", "AceCRC", "AD9850SPI", "Adafruit MMA8451 Library",
    "Adafruit VL53L1X", "Arduino_LSM6DSOX", "BioData", "CST816_TouchLib",
    "DHT12 sensor library", "DTS6012M_UART", "EmotiBit FeatherWing", "ESP_AT_Lib",
    "ezBuzzer", "frt", "GyverINA", "HID Buttons",
    "HighPowerStepperDriver", "Improv WiFi Library", "LC_baseTools", "LinxESP32",
    "MagAlpha Angle Sensor Library", "mcu-max", "midi2", "MQTTPubSubClient_Generic",
    "MultitapKeypad", "Muwerk ustd library", "NetEEPROM", "NonBlockingRTTTL",
    "Ps2KeyboardHost", "ReactiveArduino", "Satspares_DWIN_DGUS_HMI", "SCL3300",
    "SharpIR", "Sodaq_RN2483", "SparkFun LIS3DH Arduino Library", "SparkFun SerLCD Arduino Library",
    "TriacDimmer", "Troyka-IMU", "Unishox Progmem Decompressor", "UUID",
    "Wio LTE Arduino Library", "XY2-100", "AD524X", "Adafruit BLEFirmata",
    "Adafruit LSM9DS1 Library", "Adafruit NAU7802 Library", "Adafruit SI1145 Library", "Adafruit SoftServo",
    "Adafruit SSD1305", "Adafruit TLC59711", "Adafruit VEML7700 Library", "AP_DCC_Library",
    "AVR-IoT-Cellular", "BluetoothSerial", "CAN Adafruit Fork", "DFRobot_AS3935",
    "eForth1", "float16", "Goldelox-Serial-Arduino-Library", "Grove - Air quality sensor",
    "GSON", "GyverTM1637", "IridiumSBDi2c", "ListLib",
    "MCP342x", "MCP_ADC", "MemoryUsage", "MFRC522-spi-i2c-uart-async",
    "MT6701-arduino", "N64Pad", "PlayRtttl", "PPM",
    "SN76489", "SparkFun HyperDisplay SSD1309", "SparkFun Qwiic Alphanumeric Display Arduino Library", "StopWatch_RT",
    "SWAP", "tdslite", "TM1638lite", "uTimerLib",
    "YouTubeLiveStreamArduino", "ACANFD_STM32", "Adafruit UNTZtrument", "ADS1118 library",
    "ADS122U04 ADC Arduino Library", "ArdBitmap", "ArduboyPlaytune", "arduino-async-duplex",
    "arduino-managed-serial-device", "Atmel TSS463C VAN bus Datalink Controller library", "Bang", "Bolder Flight Systems BME280",
    "BraccioRobot", "DABShield", "DynamixelShield", "EasyVR",
    "EMUSerial", "GSM_Generic", "GyverDB", "GyverMotor",
    "I2C_LCD", "incbin", "KT0803", "MCP3XXX",
    "MCUVoltage", "Modbus-Serial", "NB_Generic", "OctoSonar",
    "PCA9685", "Plaquette", "Pro Trinket USB Keyboard Library", "ProtoCentral Pulse Express SpO2 Heartrate and BPT sensor",
    "ScioSense_ENS16x", "SlowMotionServo", "SNMP", "TheThingsNode",
    "ToneLibrary", "Adafruit MLX90393", "Adafruit VEML6075 Library", "ADNS3080",
    "AmazonDRS", "Arduino_NineAxesMotion", "Arduino_OAuth", "Automaton-Esp8266",
    "Bifrost library for HC-SR04", "CoDrone", "CustomJWT", "DFRobot_BME680",
    "DualSenseController", "Dynamixel", "Etherkit Morse", "ezLED",
    "FastShiftIn", "FastShiftOut", "FireTimer", "GyverBus",
    "GyverPWM", "HPDL1414", "INA3221", "JKBMSInterface",
    "Joystick", "MotorVID28", "MovingAveragePlus", "MpesaSTK",
    "MPR121", "Muwerk scheduler library", "mwc_stepper", "nRF905 Radio Library",
    "printHelpers", "PU2CLR KT0915", "QDEC", "RoxMux",
    "Seeed Arduino rpcUnified", "Seven Segment Library", "SparkFun MicroView", "STM32duino LSM6DSO",
    "Yet Another Arduino PcInt Library", "Adafruit 9DOF", "Adafruit CAP1188 Library", "Adafruit DotStarMatrix",
    "advancedSerial", "AS5X47", "AVR-context", "BMW IBus KBus",
    "CH9328-Keyboard", "Chassis", "ChatGPTuino", "CS5490",
    "DFRobot_ESP_EC_BY_GREENPONIK", "DFRobot_SHT20", "DS2431", "EasyWebServer",
    "ERM19264_UC1609", "escposprinter", "FlightSimSwitches", "FTServo",
    "Gamer", "GParser", "Grafici-GFX", "GyverMenu",
    "GyverOLEDMenu", "GyverPush", "I2C AXP192 Power management", "I2C BM8563 RTC",
    "ICOM 746 CAT Control", "InputDebounce", "MD_MAXPanel", "MeArm-Robot-Arm",
    "microDS3231", "MrMx - AW9523B", "NecDecoder", "Neo7Segment",
    "NextionX2", "OPTIGA Trust M", "Oregon", "PGMWrap",
    "PID_v1_bc", "PPPOSClient", "ProtoCentral MAX30205 Body Temperature Sensor Library", "PT6312",
    "Relay", "SmartButton Library", "SmartEverything CC2541", "SparkFun SCD4x Arduino Library",
    "SparkFun ST25DV64KC Arduino Library", "SparkFun TMAG5273 Arduino Library", "StringUtils", "VEDirect",
    "Virtual Joystick for LVGL", "WaveHC", "XYZgeomag", "Adafruit MPL115A2",
    "Adafruit SHT4x Library", "ADSWeather", "AMK_CYD_Universal_TFT", "analogComp",
    "Arduino_Opta_Blueprint", "ArduinoINA219", "Async_Operations", "AsyncHTTPSRequest_Generic",
    "AT24C", "Blues Wireless Notecard", "EncoderStepCounter", "Exosite",
    "Forecaster", "GTimer", "GyverTimers", "htcw_uix",
    "HUB75Enano", "I2CScanner", "JC_EEPROM", "LCD_ST7032",
    "MAX44009 library", "MultiFunctionShield", "NDEF_MFRC522", "Oversampling",
    "PCA9635", "PH4502C-Sensor", "roo_windows", "SparkFun MAX1704x Fuel Gauge Arduino Library",
    "SparkFun MMA8452Q Accelerometer", "STM32duino VL53L1X", "TCS34725", "Temperature",
    "TimeOut", "TMP117-Arduino", "Toggle", "toneAC",
    "zForce Air Library", "AD7193", "Adafruit AM2320 sensor library", "Adafruit AW9523",
    "Adafruit LIS3MDL", "ADXL362", "AllWize", "Arduino Uno WiFi Dev Ed Library",
    "Bolder Flight Systems MS4525", "Bolder Flight Systems VectorNav", "Brushless Servo", "Buffered Streams",
    "CharDisplay", "DFRobot_ENS160", "DFRobot_Heartrate", "DriveCell",
    "EEWrap", "ESP32 Rest Client", "fast_math", "FreqPeriodCounter",
    "GyverDS18", "HAMqttDiscoveryHandler", "HD44780_LCD_PCF8574", "HL1606 LED Strip PWM",
    "I2CKeyPad8x8", "ipMIDI", "IRRemoteControl", "KeyboardAzertyFr",
    "KXTJ3-1057", "leOS", "LPS", "MAX31855_RT",
    "Max44009", "MAX6675_Thermocouple", "MicroQt", "Motor Driver Library",
    "MT8870", "OpenPager", "PciManager", "Picaso-Serial-Arduino-Library",
    "Pololu3piPlus32U4", "PU2CLR BK108X", "RTT Stream", "sACNSource",
    "SavLayFilter", "SCPI_Parser", "ScreenUi", "SHT85",
    "Sleepy Pi 2", "SomeSerial", "Sony9PinRemote", "SparkFun I2C GPS Reading and Control",
    "SparkFun XM125 Arduino Library", "TimerEvent", "TLE9879 BLDC Motor Control Shield", "uEEPROMLib",
    "UPnP_Generic", "WatchDog", "WeatherMeters", "Accelerometer ADXL335",
    "AD985X", "Adafruit MCP4728", "Adafruit MPRLS Library", "Adafruit SCD30",
    "Adafruit TMP006", "ArucoLite", "Balboa32U4", "BitArray",
    "BraccioV2", "BytePack", "Camino", "CIE1931",
    "CoolNeon TCL", "CSE_ModbusRTU", "CurrentTransformer", "DCCEXProtocol",
    "Debouncer", "DFRobot_DF1201S", "DHT22", "Differential Steering",
    "DRV8835MotorShield", "EmSevenSegment", "ESP Line Notify", "Ethernet_Manager",
    "FixedPID", "FlixPeriph", "ft817", "GLEE2023",
]

# مجموع: ۱۰۰۰ کتابخانه ESP + ۱۰۰۰ کتابخانه AVR/عمومی = ۲۰۰۰ کتابخانه
POPULAR_LIBRARIES = POPULAR_LIBRARIES_ESP + POPULAR_LIBRARIES_AVR

# ----------------------------------------


def safe_filename(s):
    return s.replace("/", "_").replace("\\", "_").replace(":", "_")


def get(url, dest=None, ua="arduino-cli/1.0.0"):
    req = urllib.request.Request(url, headers={"User-Agent": ua})
    with OPENER.open(req, timeout=TIMEOUT) as r:
        data = r.read()
    if dest:
        os.makedirs(os.path.dirname(dest) or ".", exist_ok=True)
        with open(dest, "wb") as f:
            f.write(data)
    return data


def vkey(v):
    """مقایسه نسخه‌ها؛ نسخه نهایی بر پیش‌نسخه (مثل 1.0.0-beta) اولویت دارد"""
    v = (v or "").strip().lstrip("vV")
    head, sep, _ = v.partition("-")
    nums = []
    for part in head.replace("_", ".").split("."):
        digits = "".join(ch for ch in part if ch.isdigit())
        nums.append(int(digits) if digits else 0)
    while len(nums) < 6:
        nums.append(0)
    return nums[:6] + [0 if sep else 1]


def fetch_verify(url, checksum, dest, name):
    algo, want = checksum.split(":", 1)
    if algo.upper() == "SHA-256":
        hash_fn = hashlib.sha256
    elif algo.upper() == "MD5":
        hash_fn = hashlib.md5
    else:
        raise ValueError(f"unsupported algo: {algo}")
    want = want.lower()

    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        with open(dest, "rb") as f:
            data = f.read()
        if hash_fn(data).hexdigest().lower() == want:
            return len(data)
        os.remove(dest)

    data = get(url, dest)
    if hash_fn(data).hexdigest().lower() != want:
        try:
            os.remove(dest)
        except OSError:
            pass
        raise ValueError(f"checksum mismatch: {name}")
    return len(data)


def select_latest(libs):
    by_name = {}
    for lib in libs:
        n = lib["name"]
        if n not in by_name or vkey(lib["version"]) > vkey(by_name[n]["version"]):
            by_name[n] = lib
    return list(by_name.values())


def pick_libraries(libs):
    archs = {a.lower() for a in FILTER_ARCHS}
    cats = {c.lower() for c in FILTER_CATS}

    def allowed(lib):
        if archs:
            lib_archs = {a.lower() for a in lib.get("architectures", [])}
            if not (lib_archs & archs or lib_archs & {"*", "all"}):
                return False
        if cats and lib.get("category", "").lower() not in cats:
            return False
        return True

    by_name = {l["name"].lower(): l for l in libs}

    selected = []
    seen = set()

    def add_from_list(names, group):
        for n in names:
            key = n.lower()
            if key in seen:
                continue
            lib = by_name.get(key)
            if not lib:
                continue
            seen.add(key)
            if not allowed(lib):
                continue
            selected.append((lib, group))

    add_from_list(POPULAR_LIBRARIES_ESP, "esp")
    add_from_list(POPULAR_LIBRARIES_AVR, "avr")

    if len(selected) < MAX_LIBRARIES:
        existing = {l["name"].lower() for l, _ in selected}
        rest = sorted(
            (l for l in libs
             if l["name"].lower() not in existing and allowed(l)),
            key=lambda x: x["name"].lower()
        )
        for l in rest:
            if len(selected) >= MAX_LIBRARIES:
                break
            selected.append((l, "avr"))

    return selected[:MAX_LIBRARIES]


def process_library(lib, group):
    filename = safe_filename(
        lib.get("archiveFileName") or f"{lib['name']}-{lib['version']}.zip"
    )
    group_dir = os.path.join(OUT_DIR, group)
    os.makedirs(group_dir, exist_ok=True)
    dest = os.path.join(group_dir, filename)
    last_error = None
    for attempt in range(3):
        try:
            size = fetch_verify(lib["url"], lib["checksum"], dest, lib["name"])
            return {"ok": True, "name": lib["name"], "version": lib["version"],
                    "filename": filename, "size": size, "group": group}
        except Exception as e:
            last_error = e
            if attempt < 2:
                time.sleep(1 + attempt)
    return {"ok": False, "name": lib["name"], "version": lib["version"],
            "error": str(last_error), "group": group}


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(META_DIR, exist_ok=True)

    print(f"Downloading {SRC}")
    idx = json.loads(get(SRC))
    all_libs = idx.get("libraries", [])
    print(f"Total libraries in index: {len(all_libs)}")

    libs_latest = select_latest(all_libs)
    print(f"Unique libraries: {len(libs_latest)}")

    selected = pick_libraries(libs_latest)
    print(f"Selected: {len(selected)} (MAX={MAX_LIBRARIES})")

    if not selected:
        sys.exit("No libraries selected")

    by_cat = Counter(
        l.get("category") or "Uncategorized" for l, _ in selected
    )
    print("Categories:")
    for cat, cnt in by_cat.most_common():
        print(f"  - {cat}: {cnt}")

    print("Downloading in parallel...")
    t0 = time.time()
    results = []
    failed = []
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
        futs = {pool.submit(process_library, lib, group): (lib, group)
                for lib, group in selected}
        for i, fut in enumerate(as_completed(futs), 1):
            r = fut.result()
            results.append(r)
            if r["ok"]:
                print(f"  [{i}/{len(selected)}] OK {r['name']} "
                      f"({r['size']/1024/1024:.2f} MB)")
            else:
                failed.append(r)
                print(f"  [{i}/{len(selected)}] FAIL {r['name']}: {r['error']}")

    ok_map = {(r["name"], r["group"]): r for r in results if r["ok"]}
    new_libs = []
    for lib, group in selected:
        key = (lib["name"], group)
        if key not in ok_map:
            continue
        r = ok_map[key]
        new_lib = dict(lib)
        new_lib["url"] = release_url(group, r["filename"])
        new_libs.append(new_lib)

    new_index = {"libraries": new_libs}
    with open("library_index.json", "w", encoding="utf-8") as f:
        json.dump(new_index, f, indent=2, ensure_ascii=False)

    total = sum(r["size"] for r in results if r["ok"])
    stats = {
        "selected": len(selected),
        "mirrored": len(ok_map),
        "failed": len(failed),
        "esp_count": sum(1 for r in results if r["ok"] and r["group"] == "esp"),
        "avr_count": sum(1 for r in results if r["ok"] and r["group"] == "avr"),
        "total_size_mb": round(total / 1024 / 1024, 2),
        "elapsed_seconds": round(time.time() - t0, 1),
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    json.dump(stats, open(os.path.join(META_DIR, "stats.json"), "w"),
              indent=2, ensure_ascii=False)

    print(f"\nDone: {stats['mirrored']}/{stats['selected']} | "
          f"ESP={stats['esp_count']} AVR={stats['avr_count']} | "
          f"{stats['total_size_mb']} MB")


if __name__ == "__main__":
    main()
