#pragma once
#include <cstdint>

// Display-only state: damage within the same band never extends the pulse.
struct MobileHealthPulse
{
    bool initialized = false;
    unsigned level = 0;
    uint32_t began = 0;
    static unsigned band(uint32_t body, uint32_t maximum) {
        if (!maximum) return 0;
        const uint64_t percent = uint64_t(body) * 100 / maximum;
        return percent <= 33 ? 2 : percent <= 66 ? 1 : 0;
    }
    void observe(unsigned next, uint32_t now) {
        if (!initialized || next != level) {
            initialized = true;
            level = next;
            began = now;
        }
    }
    bool visible(uint32_t now) const {
        return initialized && level != 0 && uint32_t(now - began) < 2000;
    }
};
