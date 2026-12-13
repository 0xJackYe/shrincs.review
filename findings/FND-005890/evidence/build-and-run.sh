#!/bin/bash
# cppt.sh : build famB-cpp's tests (as its Makefile does, with -DSHRINCS_B32) against the gtest shim and run them, no network
W=/tmp/claude-1000/s/538685895755/scratchpad/mut
exec docker run --rm -e EXTRA --network none -v /usr:/usr:ro -v $W/work/cpp:/c:ro -v $W/shim:/shim:ro -w /c ubuntu:26.04 bash -c '
g++ -O1 -std=c++17 -Wno-deprecated-declarations src/*.cpp tests/tests.cpp ${EXTRA:-} -I include -I /shim -o /tmp/run_tests -lssl -lcrypto -DSHRINCS_B32 2>&1 | grep -E "error" | head -5; /tmp/run_tests'
