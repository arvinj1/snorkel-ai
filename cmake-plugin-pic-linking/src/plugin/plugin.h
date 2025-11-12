// Plugin interface header
#ifndef PLUGIN_H
#define PLUGIN_H

#ifdef __cplusplus
extern "C" {
#endif

typedef int (*plugin_func_t)(int, int);

int plugin_add(int a, int b);

#ifdef __cplusplus
}
#endif

#endif // PLUGIN_H
