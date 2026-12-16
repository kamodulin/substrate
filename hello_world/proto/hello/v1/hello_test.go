package hello_test

import (
	"testing"

	"google.golang.org/protobuf/proto"

	hellopb "github.com/kamodulin/substrate/hello_world/proto/hello/v1"
)

func TestGreetRequestSurvivesMarshalAndUnmarshal(t *testing.T) {
	data, err := proto.Marshal(&hellopb.GreetRequest{Name: "Ada"})
	if err != nil {
		t.Fatalf("proto.Marshal() error = %v", err)
	}
	var parsed hellopb.GreetRequest
	if err := proto.Unmarshal(data, &parsed); err != nil {
		t.Fatalf("proto.Unmarshal() error = %v", err)
	}
	if got := parsed.GetName(); got != "Ada" {
		t.Errorf("parsed.GetName() = %q, want %q", got, "Ada")
	}
}
