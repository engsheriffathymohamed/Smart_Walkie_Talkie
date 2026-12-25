#pragma once
#include <stdint.h>
#include <stdbool.h>
// SF-Talkie V1.0. Review, rebuild and flash both handsets for an approved plan.
// Units: Hz, 12.5 kHz raster, 400..480 MHz hardware range (not legal authority).
// Do not populate transmit fields without the specific operating authorization.
typedef struct {
    uint32_t receive_hz;
    uint32_t transmit_hz;  // zero = receive-only
    bool tx_authorized;
    bool high_power_authorized;
} channel_t;
static const channel_t channels[16] = {0};
static const bool signed_off_for_tx = false;
// Use ILIM only on an identified dedicated 5 V >= 1.5 A source, never on an unknown host.
static const bool dedicated_supply_confirmed = false;
