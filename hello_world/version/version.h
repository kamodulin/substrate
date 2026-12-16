// Reports the version and source commit of this build.
//
// A release build (--config=release) sets both from git. Any other build
// reports "dev" and "unknown", so that it stays cacheable.

#ifndef HELLO_WORLD_VERSION_VERSION_H_
#define HELLO_WORLD_VERSION_VERSION_H_

#include <string_view>

namespace version {

// Returns the output of git describe, such as "v1.2.0-3-gabc1234".
std::string_view Version();

// Returns the full git commit hash that the binary was built from.
std::string_view Commit();

}  // namespace version

#endif  // HELLO_WORLD_VERSION_VERSION_H_
