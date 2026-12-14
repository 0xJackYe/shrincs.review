"""Run the entire one-counter history with fixed neighbors."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from machine import U, State, layout, replace, relabel, resolve, restart


def history(page):
    g = layout(page)
    j = 2**30+31
    positions = [0,j-1,j+1,U-1]
    values = [256,1,255,256]
    f = State.make(positions,values,False,19).image(g)
    count = 0
    for current in range(256):
        f = replace(g,f,relabel(g,f,True,j))
        held,step = restart(g,f)
        assert held.marked and held.label == j and step is None
        wanted = State.make(positions[:2]+[j]+positions[2:],
                            values[:2]+[current+1]+values[2:],False,j//32)
        writes = list(resolve(g,f))
        assert current == 0 or len(writes)==3
        for i,w in enumerate(writes):
            f = replace(g,f,w)
            state,next_write = restart(g,f)
            assert state == wanted
            assert next_write == (writes+[None])[i+1]
            count += 1
        assert f == wanted.image(g)
    try:
        relabel(g,f,True,j)
    except AssertionError:
        pass
    else:
        raise AssertionError("No pending label may select value 256")
    print(page, "bytes,", 256, "increments,", count, "cut checks, exhausted",flush=True)


if __name__=="__main__":
    for size in (512,1024,2048,4096):
        history(size)
