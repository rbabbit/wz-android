#pragma once
#include <algorithm>
#include <cstdio>
// Read after the normal Android launch bridge has prepared the engine filesystem.
static int mobileDefenceVisualScale157()
{
    static const int scale = []() {
        int value = 2;
        if (FILE *file = fopen("/tmp/warzone-defence-visual-scale", "r")) {
            if (fscanf(file, "%d", &value) != 1) value = 2;
            fclose(file);
        }
        return std::max(1, std::min(5, value));
    }();
    return scale;
}
