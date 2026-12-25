// SF-Talkie / Sherif Fathy / V1.0 / ESP-IDF 5.4, ESP32-S3-WROOM-1-N8
#include <stdio.h>
#include <stdbool.h>
#include <stdint.h>
#include <string.h>
#include <stdlib.h>
#include <stdatomic.h>
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "driver/gpio.h"
#include "driver/uart.h"
#include "driver/i2c_master.h"
#include "esp_adc/adc_oneshot.h"
#include "esp_timer.h"
#include "esp_task_wdt.h"
#include "esp_log.h"
#include "nvs_flash.h"
#include "nvs.h"
#include "channels.h"

enum { PTT=4, UP=5, DOWN=6, MENU=7, SDA=8, SCL=9, ARM=10, KEY=11,
       RUN=12, LOW_POWER=13, SQL=14, AMP=15, MIC=16, TXD=17, RXD=18,
       USB_HI=21, RX_LED=38, LOW_LED=39, ALERT=40, PG_RF=41, PG_CPU=42 };
#define RADIO UART_NUM_1
#define TX_TIME_MS 30000
#define BATT_LIMIT 3450
#define LOW_BATT 3550
#define OLED_ADDR 0x3c
static i2c_master_bus_handle_t bus;
static i2c_master_dev_handle_t oled, gauge;
static adc_oneshot_unit_handle_t adc;
static nvs_handle_t store;
static uint8_t slot, volume=4, squelch=4;
static int mv, soc, knob, rssi=-1;
static bool display_ok, gauge_ok, group_ok, radio_ok, nv_ok;
static bool high_power;
static atomic_bool keyed, forced_off;
static atomic_uint key_deadline, refresh_deadline;
static bool tx_enabled;
static char expected_group[90];

static uint32_t now(void) { return (uint32_t)(esp_timer_get_time()/1000); }
static void wait_ms(int delay) { vTaskDelay(pdMS_TO_TICKS(delay)); }
static bool expired(uint32_t t) { return (int32_t)(now()-t)>=0; }
static void pin(int p,int v) { gpio_set_level((gpio_num_t)p,v); }
static bool input(int p) { return gpio_get_level((gpio_num_t)p)!=0; }
static bool rails(void) { return input(PG_CPU) && input(PG_RF); }
static bool freq_ok(uint32_t hz) {
    return hz>=400000000u && hz<=480000000u && hz%12500u==0;
}
static bool channel_ok(channel_t c) {
    return freq_ok(c.receive_hz) && (c.transmit_hz==0 || freq_ok(c.transmit_hz)) &&
           (!c.tx_authorized || c.transmit_hz!=0) &&
           (!c.high_power_authorized || c.tx_authorized);
}
static void unkey(void) {
    pin(KEY,0);
    pin(ARM,0);
    pin(MIC,0);
    pin(LOW_POWER,1);
    atomic_store(&keyed,false);
}
static void guard_task(void *arg) {
    (void)arg;
    for (;;) {
        if (atomic_load(&keyed) && (input(PTT) || !rails() ||
            expired(atomic_load(&key_deadline)) || expired(atomic_load(&refresh_deadline)))) {
            unkey();
            atomic_store(&forced_off,true);
        }
        wait_ms(5);
    }
}
static void setup_io(void) {
    const int out[]={KEY,ARM,MIC,AMP,RUN,USB_HI,RX_LED,LOW_LED,LOW_POWER};
    const int in[]={PTT,UP,DOWN,MENU,SQL,PG_CPU,PG_RF,ALERT};
    for (size_t i=0;i<sizeof(out)/sizeof(out[0]);i++) {
        gpio_num_t p=(gpio_num_t)out[i];
        ESP_ERROR_CHECK(gpio_reset_pin(p));
        pin(p,p==LOW_POWER);
        ESP_ERROR_CHECK(gpio_set_direction(p,GPIO_MODE_OUTPUT));
    }
    for (size_t i=0;i<sizeof(in)/sizeof(in[0]);i++) {
        gpio_num_t p=(gpio_num_t)in[i];
        ESP_ERROR_CHECK(gpio_reset_pin(p));
        ESP_ERROR_CHECK(gpio_set_direction(p,GPIO_MODE_INPUT));
        ESP_ERROR_CHECK(gpio_set_pull_mode(p,GPIO_FLOATING));
    }
    unkey();
    pin(USB_HI,dedicated_supply_confirmed);
}
static void setup_radio_bus(void) {
    const uart_config_t config={.baud_rate=9600,.data_bits=UART_DATA_8_BITS,
      .parity=UART_PARITY_DISABLE,.stop_bits=UART_STOP_BITS_1,
      .flow_ctrl=UART_HW_FLOWCTRL_DISABLE,.source_clk=UART_SCLK_DEFAULT};
    ESP_ERROR_CHECK(uart_driver_install(RADIO,1024,0,0,NULL,0));
    ESP_ERROR_CHECK(uart_param_config(RADIO,&config));
    ESP_ERROR_CHECK(uart_set_pin(RADIO,TXD,RXD,UART_PIN_NO_CHANGE,UART_PIN_NO_CHANGE));
    ESP_ERROR_CHECK(uart_set_line_inverse(RADIO,UART_SIGNAL_TXD_INV));
}
static void power_down(void) {
    unkey();
    pin(AMP,0);
    pin(RX_LED,0);
    group_ok=false;
    radio_ok=false;
    tx_enabled=false;
    uart_wait_tx_done(RADIO,pdMS_TO_TICKS(50));
    // RXD at the SA818S must be low before pulling PD low (NiceRF p10).
    uart_set_line_inverse(RADIO,UART_SIGNAL_TXD_INV);
    wait_ms(5);
    pin(RUN,0);
}
static bool request(const char *tx,char *result,size_t capacity) {
    if (atomic_load(&keyed) || !rails()) return false;
    char line[120];
    int size=snprintf(line,sizeof line,"%s\r\n",tx);
    if (size<3 || size>=(int)sizeof line) return false;
    uart_flush_input(RADIO);
    if (uart_write_bytes(RADIO,line,size)!=size) return false;
    uint32_t stop=now()+330;
    size_t n=0;
    while (!expired(stop)) {
        unsigned char ch=0;
        if (uart_read_bytes(RADIO,&ch,1,pdMS_TO_TICKS(12))!=1) continue;
        if (ch=='\r') continue;
        if (ch=='\n') {
            if (!n) continue;
            result[n]=0;
            if (strcmp(result,tx)==0) { n=0; continue; }
            return true;
        }
        if (ch<32 || ch>126 || n+1>=capacity) return false;
        result[n++]=(char)ch;
    }
    return false;
}
static bool command(const char *tx,const char *expected) {
    char line[120];
    return request(tx,line,sizeof line) && strcmp(expected,line)==0;
}
static bool startup_radio(void) {
    power_down();
    if (!rails()) return false;
    wait_ms(60);
    pin(RUN,1);
    uart_set_line_inverse(RADIO,0);
    wait_ms(650);
    for (int i=0;i<3;i++) {
        if (command("AT+DMOCONNECT","+DMOCONNECT:0")) return true;
        wait_ms(100);
    }
    power_down();
    return false;
}
static bool group_readback(void) {
    char answer[120];
    return request("AT+DMOREADGROUP",answer,sizeof answer) &&
           strncmp(answer,"+DMOREADGROUP=",14)==0 && strcmp(answer+14,expected_group)==0;
}
static void select_channel(void) {
    unkey();
    pin(AMP,0);
    pin(RX_LED,0);
    group_ok=false;
    tx_enabled=false;
    rssi=-1;
    channel_t c=channels[slot];
    if (!radio_ok || !channel_ok(c)) return;
    char cmd[120];
    const uint32_t tx=c.transmit_hz?c.transmit_hz:c.receive_hz;
    snprintf(expected_group,sizeof expected_group,"0,%lu.%04lu,%lu.%04lu,0000,%u,0000",
       (unsigned long)(tx/1000000u),(unsigned long)(tx%1000000u/100u),
       (unsigned long)(c.receive_hz/1000000u),(unsigned long)(c.receive_hz%1000000u/100u),squelch);
    snprintf(cmd,sizeof cmd,"AT+DMOSETGROUP=%s",expected_group);
    if (!command(cmd,"+DMOSETGROUP:0")) return;
    snprintf(cmd,sizeof cmd,"AT+DMOSETVOLUME=%u",volume);
    if (!command(cmd,"+DMOSETVOLUME:0")) return;
    if (!command("AT+SETFILTER=0,0,0","+DMOSETFILTER:0")) return;
    group_ok=group_readback();
    tx_enabled=group_ok && signed_off_for_tx && c.tx_authorized && freq_ok(c.transmit_hz);
}
static int signal_level(void) {
    char result[32];
    if (!request("RSSI?",result,sizeof result) || strncmp(result,"RSSI:",5)!=0) return -1;
    size_t n=strlen(result+5);
    if (n<1 || n>3 || strspn(result+5,"0123456789")!=n) return -1;
    return atoi(result+5);
}

static i2c_master_dev_handle_t peripheral(uint8_t address) {
    i2c_master_dev_handle_t dev=NULL;
    i2c_device_config_t cfg={.dev_addr_length=I2C_ADDR_BIT_LEN_7,.device_address=address,.scl_speed_hz=400000};
    ESP_ERROR_CHECK(i2c_master_bus_add_device(bus,&cfg,&dev));
    return dev;
}
static void setup_sensors(void) {
    i2c_master_bus_config_t cfg={.i2c_port=I2C_NUM_0,.sda_io_num=SDA,.scl_io_num=SCL,
        .clk_source=I2C_CLK_SRC_DEFAULT,.glitch_ignore_cnt=7};
    ESP_ERROR_CHECK(i2c_new_master_bus(&cfg,&bus));
    oled=peripheral(OLED_ADDR);
    gauge=peripheral(0x36);
    adc_oneshot_unit_init_cfg_t unit={.unit_id=ADC_UNIT_1};
    ESP_ERROR_CHECK(adc_oneshot_new_unit(&unit,&adc));
    adc_oneshot_chan_cfg_t channel={.bitwidth=ADC_BITWIDTH_12,.atten=ADC_ATTEN_DB_12};
    ESP_ERROR_CHECK(adc_oneshot_config_channel(adc,ADC_CHANNEL_0,&channel));
    ESP_ERROR_CHECK(adc_oneshot_config_channel(adc,ADC_CHANNEL_1,&channel));
}
static bool measure(void) {
    uint8_t v[2],s[2],rv=0x02,rs=0x04;
    int raw=0,sys=0;
    gauge_ok=false;
    if (adc_oneshot_read(adc,ADC_CHANNEL_0,&raw)==ESP_OK) knob=(raw*100+2047)/4095;
    if (adc_oneshot_read(adc,ADC_CHANNEL_1,&sys)!=ESP_OK || sys<1400) return false;
    if (i2c_master_transmit_receive(gauge,&rv,1,v,2,20)!=ESP_OK ||
        i2c_master_transmit_receive(gauge,&rs,1,s,2,20)!=ESP_OK) return false;
    mv=(((int)v[0]<<8)|v[1])*5/64;
    soc=s[0]>100?100:s[0];
    gauge_ok=mv>=2500 && mv<=4260 && s[0]<110;
    return gauge_ok;
}

// Original 5x7 column font: digits, uppercase letters and punctuation.
static const char alphabet[]="0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ-:%. /";
static const uint8_t shapes[][5]={
 {62,65,65,65,62},{0,66,127,64,0},{98,81,73,73,70},{34,65,73,73,54},
 {24,20,18,127,16},{39,69,69,69,57},{62,73,73,73,50},{1,113,9,5,3},
 {54,73,73,73,54},{38,73,73,73,62},
 {126,9,9,9,126},{127,73,73,73,54},{62,65,65,65,34},{127,65,65,34,28},
 {127,73,73,73,65},{127,9,9,9,1},{62,65,73,73,58},{127,8,8,8,127},
 {0,65,127,65,0},{32,64,64,64,63},{127,8,20,34,65},{127,64,64,64,64},
 {127,2,12,2,127},{127,4,8,16,127},{62,65,65,65,62},{127,9,9,9,6},
 {62,65,81,33,94},{127,9,25,41,70},{38,73,73,73,50},{1,1,127,1,1},
 {63,64,64,64,63},{31,32,64,32,31},{127,32,24,32,127},{99,20,8,20,99},
 {3,4,120,4,3},{97,81,73,69,67},{8,8,8,8,8},{0,0,36,0,0},
 {99,19,8,100,99},{0,64,0,0,0},{0,0,0,0,0},{64,32,8,4,2}
};
static uint8_t screen[1025];
static void draw(int page,int x,const char *s) {
    while (*s && x<=122) {
        const char *glyph=strchr(alphabet,*s++);
        if (glyph) memcpy(screen+1+page*128+x,shapes[glyph-alphabet],5);
        x+=6;
    }
}
static bool oled_write(const uint8_t *buf,size_t size) {
    return i2c_master_transmit(oled,buf,size,60)==ESP_OK;
}
static bool panel_on(void) {
    const uint8_t init[]={0,0xae,0xd5,0x80,0xa8,63,0xd3,0,0x40,0x8d,0x14,0x20,0,
        0xa1,0xc8,0xda,0x12,0x81,0x7f,0xd9,0xf1,0xdb,0x40,0xa4,0xa6,0xaf};
    return oled_write(init,sizeof init);
}
static void display(int menu,bool timeout) {
    char line[32];
    memset(screen,0,sizeof screen);
    screen[0]=0x40;
    draw(0,0,"SF-TALKIE   UHF");
    int battery=gauge_ok?soc:0;
    for (int x=104;x<125;x++) screen[1+x]=(x==104 || x==124)?127:65;
    for (int x=0;x<17*battery/100;x++) screen[107+x]=93;
    screen[126]=28;
    screen[127]=28;
    snprintf(line,sizeof line,"CH %02u   %s",slot+1,atomic_load(&keyed)?"TX":
        !rails()?"RAIL FAULT":!radio_ok?"RADIO ERR":!group_ok?"UNSET / LOCK":
        input(SQL)?"RX STANDBY":"RX ACTIVE");
    draw(2,0,line);
    if (gauge_ok) snprintf(line,sizeof line,"BAT %d%%  %d MV",soc,mv);
    else snprintf(line,sizeof line,"BAT SENSOR FAULT");
    draw(3,0,line);
    snprintf(line,sizeof line,"VOL %d%%   AF %u",knob,volume);
    draw(4,0,line);
    for (int x=0;x<knob;x++) screen[1+5*128+x]=(x%5==4)?0:14;
    if (rssi<0) snprintf(line,sizeof line,"RSSI --     SQL %u",squelch);
    else snprintf(line,sizeof line,"RSSI %03d    SQL %u",rssi,squelch);
    draw(6,0,line);
    const char *message=timeout?"TIMEOUT - RELEASE":!nv_ok?"NVS FAULT":
        !gauge_ok?"TX INHIBIT":mv<LOW_BATT?"LOW BATTERY":menu==1?"MENU  AF LEVEL":
        menu==2?"MENU  SQUELCH":menu==3?"MENU  TX POWER":
        !tx_enabled?"TX LOCKED":high_power?"POWER HIGH":"POWER LOW";
    draw(7,0,message);
    const uint8_t window[]={0,0x21,0,127,0x22,0,7};
    display_ok=oled_write(window,sizeof window) && oled_write(screen,sizeof screen);
}

typedef struct { int gpio; bool raw,stable; uint32_t change; } button_t;
static bool pressed(button_t *b) {
    bool down=!input(b->gpio);
    if (b->raw!=down) { b->raw=down; b->change=now(); }
    if (down!=b->stable && now()-b->change>=25) {
        b->stable=down;
        return down;
    }
    return false;
}
static void settings_load(void) {
    nv_ok=nvs_flash_init()==ESP_OK && nvs_open("talkie",NVS_READWRITE,&store)==ESP_OK;
    if (!nv_ok) return;
    nvs_get_u8(store,"slot",&slot);
    nvs_get_u8(store,"volume",&volume);
    nvs_get_u8(store,"sql",&squelch);
    if (slot>=16) slot=0;
    if (volume<1 || volume>8) volume=4;
    if (squelch<1 || squelch>8) squelch=4;
}
static void settings_save(void) {
    if (!nv_ok) return;
    nv_ok=nvs_set_u8(store,"slot",slot)==ESP_OK &&
          nvs_set_u8(store,"volume",volume)==ESP_OK &&
          nvs_set_u8(store,"sql",squelch)==ESP_OK && nvs_commit(store)==ESP_OK;
}
static bool ready(void) {
    return tx_enabled && group_ok && radio_ok && nv_ok && display_ok && rails() &&
           gauge_ok && mv>=BATT_LIMIT && soc>=5 && signed_off_for_tx &&
           channels[slot].tx_authorized && channel_ok(channels[slot]);
}
static bool begin_tx(void) {
    if (!ready() || input(PTT)) return false;
    pin(AMP,0);
    pin(RX_LED,0);
    if (!group_readback()) { tx_enabled=false; group_ok=false; return false; }
    if (!measure() || !ready() || input(PTT)) return false;
    pin(LOW_POWER,!(high_power && channels[slot].high_power_authorized));
    pin(MIC,1);
    wait_ms(15);
    if (!ready() || input(PTT)) { unkey(); return false; }
    atomic_store(&forced_off,false);
    atomic_store(&key_deadline,now()+TX_TIME_MS);
    atomic_store(&refresh_deadline,now()+350);
    pin(ARM,1);
    pin(KEY,1);
    atomic_store(&keyed,true);
    return true;
}
void app_main(void) {
    setup_io();
    ESP_ERROR_CHECK(esp_task_wdt_add(NULL));
    setup_radio_bus();
    setup_sensors();
    settings_load();
    display_ok=panel_on();
    if (xTaskCreate(guard_task,"ptt_guard",3072,NULL,10,NULL)!=pdPASS) {
        power_down();
        ESP_LOGE("SF","No transmit safety task");
        return;
    }
    button_t buttons[4]={{.gpio=PTT},{.gpio=UP},{.gpio=DOWN},{.gpio=MENU}};
    bool release_seen=false, timeout=false, dirty=false, dim=false;
    int menu=0;
    uint32_t last_input=now(), next_draw=0, next_meter=0, next_try=0, next_signal=0;
    for (;;) {
        esp_task_wdt_reset();
        bool event[4];
        for (int i=0;i<4;i++) {
            event[i]=pressed(&buttons[i]);
            if (event[i]) last_input=now();
        }
        if (atomic_exchange(&forced_off,false)) {
            release_seen=false;
            timeout=!input(PTT);
        }
        if (!buttons[0].stable && input(PTT) && now()-buttons[0].change>50) {
            release_seen=true;
            timeout=false;
        }
        if (expired(next_meter)) {
            measure();
            next_meter=now()+250;
            pin(LOW_LED,!gauge_ok || mv<LOW_BATT || soc<10);
        }
        if (!rails() || (gauge_ok && mv<3150)) {
            if (radio_ok) power_down();
            release_seen=false;
            next_try=now()+2000;
        } else if (!radio_ok && expired(next_try)) {
            radio_ok=startup_radio();
            esp_task_wdt_reset();
            if (radio_ok) select_channel();
            release_seen=false;
            next_try=now()+5000;
        }
        if (atomic_load(&keyed)) {
            if (input(PTT) || !ready() || expired(atomic_load(&key_deadline))) {
                unkey();
                release_seen=false;
                timeout=!input(PTT);
            } else {
                atomic_store(&refresh_deadline,now()+350);
            }
        } else if (!buttons[0].stable && input(PTT)) {
            if (event[3]) menu=(menu+1)%4;
            int delta=(int)event[1]-(int)event[2];
            if (delta) {
                if (menu==0) {
                    slot=(slot+16+delta)%16;
                    high_power=false;
                } else if (menu==1) volume=1+(volume+7+delta)%8;
                else if (menu==2) squelch=1+(squelch+7+delta)%8;
                else high_power=delta>0 && channels[slot].high_power_authorized;
                dirty=true;
                release_seen=false;
                select_channel();
            }
            if (dirty && now()-last_input>=1200) { settings_save(); dirty=false; }
        } else if (event[0]) {
            if (!menu && release_seen && !timeout) begin_tx();
            release_seen=false;
        }
        bool rx=group_ok && !atomic_load(&keyed) && !input(SQL) && rails();
        pin(AMP,rx);
        pin(RX_LED,rx);
        if (rx || atomic_load(&keyed)) last_input=now();
        if (group_ok && !atomic_load(&keyed) && input(PTT) && expired(next_signal)) {
            rssi=signal_level();
            next_signal=now()+2500;
        }
        if (now()-last_input>12000) menu=0;
        bool save=now()-last_input>45000;
        if (save!=dim) {
            uint8_t contrast[]={0,0x81,save?0x04:0x7f};
            if (oled_write(contrast,sizeof contrast)) dim=save;
            else display_ok=false;
        }
        if (expired(next_draw)) {
            if (!display_ok) display_ok=panel_on();
            if (display_ok) display(menu,timeout);
            next_draw=now()+(dim?1200:200);
        }
        wait_ms(10);
    }
}
