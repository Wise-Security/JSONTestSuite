## Makefile for building the $(ParserName) JSON parser Docker image
ParserName := test_java_simple_json_1_1_1

## Define phony targets
.PHONY: build clean

build:
	@echo "Building image wisesecurity/$(ParserName)..."
	@sudo docker build -t wisesecurity/$(ParserName) .

clean:
	@echo "Removing image wisesecurity/$(ParserName)..."
	@sudo docker rmi wisesecurity/$(ParserName) || true
