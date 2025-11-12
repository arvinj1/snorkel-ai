// Smoke test that dynamically loads the plugin
#include <dlfcn.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef int (*plugin_func_t)(int, int);

int main() {
    const char* plugin_path = "./build/plugin/plugin.so";
    
    // Attempt to load the plugin
    void* handle = dlopen(plugin_path, RTLD_LAZY);
    if (!handle) {
        fprintf(stderr, "Failed to load plugin: %s\n", dlerror());
        return 1;
    }
    
    // Resolve the plugin function
    plugin_func_t plugin_add = (plugin_func_t)dlsym(handle, "plugin_add");
    if (!plugin_add) {
        fprintf(stderr, "Failed to resolve plugin_add: %s\n", dlerror());
        dlclose(handle);
        return 1;
    }
    
    // Call the plugin function
    int result = plugin_add(5, 3);
    if (result != 8) {
        fprintf(stderr, "Unexpected result: expected 8, got %d\n", result);
        dlclose(handle);
        return 1;
    }
    
    printf("SUCCESS: plugin_add(5, 3) = %d\n", result);
    dlclose(handle);
    return 0;
}
