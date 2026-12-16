#include "hello_world/c/hello/hello.h"

#include <array>

#include "gtest/gtest.h"

namespace {

TEST(HelloMessageTest, IncludesName) {
  std::array<char, 64> out;
  EXPECT_EQ(HelloMessage("Ada", out.data(), out.size()), 11);
  EXPECT_STREQ(out.data(), "Hello, Ada!");
}

TEST(HelloMessageTest, TrimsSurroundingWhitespace) {
  std::array<char, 64> out;
  EXPECT_EQ(HelloMessage(" \tAda \n", out.data(), out.size()), 11);
  EXPECT_STREQ(out.data(), "Hello, Ada!");
}

TEST(HelloMessageTest, RejectsBlankName) {
  std::array<char, 64> out;
  EXPECT_EQ(HelloMessage("   ", out.data(), out.size()), -1);
}

TEST(HelloMessageTest, FitsMessageAndNulExactly) {
  std::array<char, 12> out;  // "Hello, Ada!" is 11 bytes, plus its NUL.
  EXPECT_EQ(HelloMessage("Ada", out.data(), out.size()), 11);
  EXPECT_STREQ(out.data(), "Hello, Ada!");
}

TEST(HelloMessageTest, RejectsBufferWithoutRoomForNul) {
  std::array<char, 11> out;
  EXPECT_EQ(HelloMessage("Ada", out.data(), out.size()), -1);
}

}  // namespace
