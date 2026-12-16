#ifndef HELLO_WORLD_CPP_HELLO_HELLO_H_
#define HELLO_WORLD_CPP_HELLO_HELLO_H_

#include <optional>
#include <string>
#include <string_view>

namespace hello {

// Returns "Hello, <name>!", ignoring whitespace around `name`. Returns
// std::nullopt if `name` is blank.
std::optional<std::string> Message(std::string_view name);

}  // namespace hello

#endif  // HELLO_WORLD_CPP_HELLO_HELLO_H_
