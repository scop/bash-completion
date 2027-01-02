# test code for make completion with prerequisites of ".SECONDARY"

.PHONY: all objs

all: prog

objs: prog.o

prog: prog.o
	touch $@

prog.o:
	touch $@

.SECONDARY: objs prog.o
