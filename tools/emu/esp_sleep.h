#pragma once
#include "Arduino.h"
typedef int gpio_num_t;
#define ESP_SLEEP_WAKEUP_ALL 0
#define ESP_SLEEP_WAKEUP_EXT0 2
inline int esp_sleep_get_wakeup_cause(){return 0;}
inline void esp_sleep_disable_wakeup_source(int){}
inline void esp_sleep_enable_timer_wakeup(unsigned long long){}
inline void esp_sleep_enable_ext0_wakeup(gpio_num_t,int){}
inline void esp_light_sleep_start(){}
#ifndef LOW
#define LOW 0
#define HIGH 1
#endif
inline int digitalRead(int){return 1;}
