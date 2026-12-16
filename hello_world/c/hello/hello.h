#ifndef HELLO_WORLD_C_HELLO_HELLO_H_
#define HELLO_WORLD_C_HELLO_HELLO_H_

#include <stddef.h>

#ifdef __cplusplus
extern "C" {
#endif

// Writes "Hello, <name>!" into `out`, ignoring whitespace around `name`.
// Returns the length of the message, or -1 if `name` is blank or the
// message and its terminating NUL do not fit in `out_size` bytes.
int HelloMessage(const char* name, char* out, size_t out_size);

#ifdef __cplusplus
}  // extern "C"
#endif

#endif  // HELLO_WORLD_C_HELLO_HELLO_H_
