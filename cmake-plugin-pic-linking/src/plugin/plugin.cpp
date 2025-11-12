// Plugin implementation (shared library)
#include "../vendored/mylib/mylib.h"

extern "C" {
    int plugin_add(int a, int b) {
        return add_numbers(a, b);
    }
}
