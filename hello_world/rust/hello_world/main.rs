//! Prints "Hello, <name>!" for the name given as the only argument.
//! `hello_world --version` prints the version and git commit of the build.

use std::env;
use std::process::ExitCode;

fn main() -> ExitCode {
    let args: Vec<String> = env::args().collect();
    if args.len() == 2 && args[1] == "--version" {
        println!("{} {}", version::version(), version::commit());
        return ExitCode::SUCCESS;
    }
    if args.len() != 2 {
        eprintln!("usage: hello_world NAME");
        return ExitCode::from(2);
    }
    match hello::message(&args[1]) {
        Ok(message) => {
            println!("{message}");
            ExitCode::SUCCESS
        }
        Err(err) => {
            eprintln!("{err}");
            ExitCode::FAILURE
        }
    }
}
