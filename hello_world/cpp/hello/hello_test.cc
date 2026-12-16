#include "hello_world/cpp/hello/hello.h"

#include <optional>

#include "gtest/gtest.h"

namespace hello {
namespace {

TEST(MessageTest, IncludesName) {
  EXPECT_EQ(Message("Ada"), "Hello, Ada!");
}

TEST(MessageTest, TrimsSurroundingWhitespace) {
  EXPECT_EQ(Message("  Ada  "), "Hello, Ada!");
}

TEST(MessageTest, RejectsBlankName) {
  EXPECT_EQ(Message("   "), std::nullopt);
}

}  // namespace
}  // namespace hello
