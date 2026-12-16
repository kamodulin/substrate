// The hello_world command prints "Hello, <name>!" for the name given as its argument.
// "hello_world --version" prints the version and git commit of the build.
package main

import (
	"fmt"
	"os"

	"github.com/kamodulin/substrate/hello_world/go/hello"
	"github.com/kamodulin/substrate/hello_world/version"
)

func main() {
	if len(os.Args) == 2 && os.Args[1] == "--version" {
		fmt.Println(version.Version, version.Commit)
		return
	}
	if len(os.Args) != 2 {
		fmt.Fprintln(os.Stderr, "usage: hello_world NAME")
		os.Exit(2)
	}
	message, err := hello.Message(os.Args[1])
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
	fmt.Println(message)
}
