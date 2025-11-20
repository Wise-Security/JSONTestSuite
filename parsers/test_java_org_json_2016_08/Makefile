## Makefile for building the $(ParserName) JSON parser Docker image
ParserName := test_java_org_json_2016_08

## Define phony targets
.PHONY: build clean

build:
	@echo "Building image wisesecurity/$(ParserName)..."
	@sudo docker build -t wisesecurity/$(ParserName) .

clean:
	@echo "Removing image wisesecurity/$(ParserName)..."
	@sudo docker rmi wisesecurity/$(ParserName) || true
