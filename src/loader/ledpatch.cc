/*
 * ledpatch.cc - starts the LED patch for the C64 Ultimate from RAM
 *
 * Based on kickstart_u64ii.cc of prkl_ultimate (SpiffyCrew, GideonZ, ...), GPL-3.0.
 * Nothing is written to flash: no flash driver is linked in, and the one function
 * that talks to the flash chip only reads. A power cycle brings the flashed firmware back.
 */

#include "update_common.h"
#include "checksums.h"
#include "i2c_drv.h"
#include "wifi_cmd.h"
#include "product.h"
#include "usb_base.h"
#include "w25q_flash.h"
#include "small_printf.h"
#include <stdarg.h>

#define PATCH_NAME            "LED PATCH VERSION 2.1"
#ifndef REQUIRED_FPGA_VERSION // the emulator test sets another
#define REQUIRED_FPGA_VERSION 0x26 // "126"
#endif
#define REQUIRED_ESP32_MAJOR  1
#define REQUIRED_ESP32_MINOR  14

// The application of the official C64 Ultimate firmware 1.2.1 as it is in the flash
#define OFFICIAL_APP_LENGTH   1264536
#define OFFICIAL_APP_CRC32    0x26563FC3

extern uint32_t _ledpatch_app_start;
extern uint32_t _ledpatch_app_end;

static void window_putc(char c, void **param)
{
    static int line = 0;
    if (c == '\n') {
        ((Window *)param)->move_cursor(0, ++line);
    } else {
        ((Window *)param)->output(c);
    }
}

static void window_print(Window *window, const char *fmt, ...)
{
    va_list ap;
    va_start(ap, fmt);
    _my_vprintf(window_putc, (void **)window, fmt, ap);
    va_end(ap);
    window->getScreen()->sync();
}

static void read_flash(uint32_t address, uint32_t length, uint8_t *buffer)
{
    portENTER_CRITICAL();
    SPI_FLASH_CTRL = SPI_FORCE_SS; // drive CSn low
    SPI_FLASH_DATA = W25Q_ContinuousArrayRead_LowFrequency;
    SPI_FLASH_DATA = uint8_t(address >> 16);
    SPI_FLASH_DATA = uint8_t(address >> 8);
    SPI_FLASH_DATA = uint8_t(address);
    while (length--) {
        *(buffer++) = SPI_FLASH_DATA;
    }
    SPI_FLASH_CTRL = SPI_FORCE_SS | SPI_LEVEL_SS;
    portEXIT_CRITICAL();
}

// CRC-32 of zlib, four bits at a time
static uint32_t crc32_update(uint32_t crc, const uint8_t *data, uint32_t length)
{
    static const uint32_t table[16] = {
        0x00000000, 0x1DB71064, 0x3B6E20C8, 0x26D930AC, 0x76DC4190, 0x6B6B51F4, 0x4DB26158, 0x5005713C,
        0xEDB88320, 0xF00F9344, 0xD6D6A3E8, 0xCB61B38C, 0x9B64C2B0, 0x86D3D2D4, 0xA00AE278, 0xBDBDF21C
    };
    while (length--) {
        crc ^= *(data++);
        crc = (crc >> 4) ^ table[crc & 15];
        crc = (crc >> 4) ^ table[crc & 15];
    }
    return crc;
}

static bool official_firmware_in_flash(uint8_t fpga_type)
{
    uint32_t address;
    switch (fpga_type) { // as in update_u64ii.cc
    case 2:  address = 0x220000; break;
    case 3:  address = 0x3C0000; break;
    default: return false;
    }
    static uint8_t buffer[1024];
    uint32_t crc = 0xFFFFFFFF;
    uint32_t length = OFFICIAL_APP_LENGTH;
    while (length) {
        uint32_t now = (length > sizeof(buffer)) ? sizeof(buffer) : length;
        read_flash(address, now, buffer);
        crc = crc32_update(crc, buffer, now);
        address += now;
        length -= now;
    }
    return ~crc == OFFICIAL_APP_CRC32;
}

static bool check_esp32(Window *window)
{
    uint16_t major = 0, minor = 0;
    char moduleName[32];

    esp32.EnableRunMode();
    vTaskDelay(200);
    wifi_command_init();
    wifi_detect(&major, &minor, moduleName, 32);
    if (wifi_detect(&major, &minor, moduleName, 32) != pdTRUE) { // second time should pass
        window_print(window, "Module:    not found\n");
        return false;
    }
    window_print(window, "Module:    %d.%d\n", major, minor);
    return (major == REQUIRED_ESP32_MAJOR) && (minor == REQUIRED_ESP32_MINOR);
}

static void launch(void)
{
    uint32_t *src    = &_ledpatch_app_start;
    uint32_t *dest   = (uint32_t *)*(src++);
    uint32_t  length = *(src++);
    void (*run)(void) = (void (*)(void))*(src++);

    for (uint32_t i = 0; i < (length + 3) / 4; i++) {
        *(dest++) = *(src++);
    }
    ioWrite8(ITU_IRQ_GLOBAL, 0); // as the firmware does before it starts an update file
    run();
    while (1)
        ;
}

static void restart(Window *window)
{
    window_print(window, "\n\033\021Restarting the normal firmware...\n");
    vTaskDelay(600);
    wifi_machine_reboot();
    vTaskDelay(400);
    window_print(window, "Please turn the machine off and on.\n");
    while (1) {
        vTaskDelay(200);
    }
}

extern "C" int ultimate_main(int argc, char *argv[])
{
    i2c->enable_scan(true, false);
    setup("\033\025** C64 Ultimate " PATCH_NAME " **\n\033\037");

    Window *window = new Window(screen, 0, 2, screen->get_size_x(), screen->get_size_y() - 3);
    window->draw_border();
    usb2.initHardware();

    window->move_cursor(0, 0);
    window_print(window, "\033\037Unofficial. Loads to RAM only: turning\n"
                         "the machine off removes it.\n\n\033\021");

    uint8_t fpga = getFpgaVersion();
    window_print(window, "FPGA core: 1%02X\n", fpga);
    bool module_ok = check_esp32(window); // also needed for the restart
    window_print(window, "Firmware:  ");
    bool firmware_ok = official_firmware_in_flash(getFpgaType());
    window_print(window, firmware_ok ? "official 1.2.1\n" : "not the official 1.2.1\n");
    bool file_ok = calc_checksum((uint8_t *)&_ledpatch_app_start, (uint8_t *)&_ledpatch_app_end) == CHK_ultimate_app;
    window_print(window, "This file: %s\n", file_ok ? "OK" : "damaged");

    if (!file_ok) {
        user_interface->popup("This file is damaged.\nNothing was changed.", BUTTON_OK);
    } else if ((fpga != REQUIRED_FPGA_VERSION) || !module_ok || !firmware_ok) {
        user_interface->popup("Only for official firmware 1.2.1.\nNothing was changed.", BUTTON_OK);
    } else if (user_interface->popup("Start the LED patch?", BUTTON_YES | BUTTON_NO) == BUTTON_YES) {
        window_print(window, "\n\033\027Starting...\n");
        launch();
    }
    restart(window);
    return 0;
}

extern "C" {
int _close(int file) { return -1; }
ssize_t _write(int file, const void *ptr, size_t len) { return 0; }
ssize_t _read(int file, void *ptr, size_t len) { return 0; }
off_t _lseek(int file, off_t ptr, int dir) { return 0; }
}
