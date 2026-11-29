VALIDATOR ?= gtfs-validator-8.0.1-cli.jar
.PHONY: all osm gtfs validate
all: gtfs
osm:      ; python3 scripts/fetch_osm.py
gtfs:     ; python3 scripts/build_gtfs.py
validate: ; java -jar $(VALIDATOR) -i release/mumbai-metro-gtfs.zip -o release/validation --country_code in
