.PHONY: build clean
PARSER_DIRS := $(patsubst %/,%,$(wildcard parsers/*/))

build:
	@for dir in $(PARSER_DIRS); do \
		$(MAKE) -C $$dir build; \
		done

clean:
	@for dir in $(PARSER_DIRS); do \
		$(MAKE) -C $$dir clean; \
		done
