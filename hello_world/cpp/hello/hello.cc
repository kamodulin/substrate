#include "hello_world/cpp/hello/hello.h"

#include <optional>
#include <string>
#include <string_view>

namespace hello {
namespace {

constexpr std::string_view kWhitespace = " \t\n\r\f\v";

std::string_view Trim(std::string_view text) {
  const size_t first = text.find_first_not_of(kWhitespace);
  if (first == std::string_view::npos) {
    return {};
  }
  const size_t last = text.find_last_not_of(kWhitespace);
  return text.substr(first, last - first + 1);
}

}  // namespace

std::optional<std::string> Message(std::string_view name) {
  const std::string_view trimmed = Trim(name);
  if (trimmed.empty()) {
    return std::nullopt;
  }
  std::string message = "Hello, ";
  message.append(trimmed);
  message.push_back('!');
  return message;
}

}  // namespace hello
