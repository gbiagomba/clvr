build:
	chmod +x cli/clvr.py

run:
	./cli/clvr.py new

validate:
	./cli/clvr.py validate examples/*.json

clean:
	rm -f examples/*.json examples/*.md