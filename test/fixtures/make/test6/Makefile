# test code for make completion with ".SECONDARY:" without prerequisites

.PHONY: all clean

all: prog

prog: prog.o
	touch $@

prog.o: prog.c
	touch $@

prog.c:
	touch $@

clean:
	rm -f prog prog.o prog.c

.SECONDARY:
