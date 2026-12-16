// Prints "Hello, <name>!" for the name given as the only argument.
// "hello_world --version" prints the version and git commit of the build.

#include <iostream>
#include <string_view>

#include "hello_world/cpp/hello/hello.h"
#include "hello_world/version/version.h"

int main(int argc, char** argv) {
  if (argc == 2 && std::string_view(argv[1]) == "--version") {
    std::cout << version::Version() << " " << version::Commit() << "\n";
    return 0;
  }
  if (argc != 2) {
    std::cerr << "usage: hello_world NAME\n";
    return 2;
  }
  const auto message = hello::Message(argv[1]);
  if (!message.has_value()) {
    std::cerr << "name is blank\n";
    return 1;
  }
  std::cout << *message << "\n";
  return 0;
}
