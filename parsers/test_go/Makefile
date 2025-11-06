## Makefile for building the Go JSON parser Docker image
ParserName := test_go

.PHONY: build
build:
	@echo "Building image wisesecurity/$(ParserName)..."
	@sudo docker build -t wisesecurity/$(ParserName) .
