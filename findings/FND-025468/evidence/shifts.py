"""Shift a vector in place by one byte, using a single progress record.

An extra trailing zero is logical only. Each run index is zero based.
"""
from itertools import groupby


def run_sum(x):
    return sum(i*sum(1 for _ in block) for i, (_, block) in enumerate(groupby(x)))


def marker(x, t):
    assert type(x) is bytes and 0 <= t <= len(x)
    normal = x + b'\x00'
    return t, int(normal[t] != 0), run_sum(normal) % len(normal)


def recover(z, record):
    """Return the target vector solely from a new-length vector and the tag."""
    t, nonzero, rem = record
    if nonzero and z[t] == 0:
        return z
    word = z + b'\x00'
    run = (run_sum(word) - rem) % len(z)
    i = 0
    for number, (_, chars) in enumerate(groupby(word)):
        width = sum(1 for _ in chars)
        if number == run:
            assert width >= 2
            old = word[:i]+word[i+1:]
            assert old[-1] == 0 and marker(old[:-1],t)==record
            return old[:t]+b'\x00'+old[t:-1]
        i += width
    raise ValueError("Run is absent")


def target(x,t):
    return x[:t]+b'\x00'+x[t:]


def mixed(x,t,b):
    y = target(x,t)
    w = x + b'\x00'
    return w[:b]+y[b:]


def replace_page(z,y,w):
    """Choose the highest differing page, if there is any."""
    i = len(z)
    while i and z[i-1] == y[i-1]:
        i -= 1
    if not i:
        return None
    start = (i-1)//w*w
    return start//w, z[:start]+y[start:start+w]+z[start+w:]
