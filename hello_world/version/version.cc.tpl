#include "hello_world/version/version.h"

#include <string_view>

namespace version {

std::string_view Version() { return "{VERSION}"; }

std::string_view Commit() { return "{COMMIT}"; }

}  // namespace version
