#include "hello_world/c/hello/hello.h"

#include <ctype.h>
#include <stdio.h>
#include <string.h>

int HelloMessage(const char* name, char* out, size_t out_size) {
  while (isspace((unsigned char)*name)) {
    ++name;
  }
  size_t length = strlen(name);
  while (length > 0 && isspace((unsigned char)name[length - 1])) {
    --length;
  }
  if (length == 0) {
    return -1;
  }

  int written = snprintf(out, out_size, "Hello, %.*s!", (int)length, name);
  if (written < 0 || (size_t)written >= out_size) {
    return -1;
  }
  return written;
}
