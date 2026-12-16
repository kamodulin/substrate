#include <string>

#include "gtest/gtest.h"
#include "hello_world/proto/hello/v1/hello.pb.h"

namespace {

TEST(GreetRequestTest, SurvivesSerializeAndParse) {
  hello_world::proto::hello::v1::GreetRequest request;
  request.set_name("Ada");

  hello_world::proto::hello::v1::GreetRequest parsed;
  ASSERT_TRUE(parsed.ParseFromString(request.SerializeAsString()));

  EXPECT_EQ(parsed.name(), "Ada");
}

}  // namespace
