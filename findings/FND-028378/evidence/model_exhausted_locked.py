# Clean-room model of FileStateStore file operations at PIN-R1-net-wallet
# (shrincsnet/bdk-dev 88a2202a, src/shrincs/state.rs), replicating only the
# step order that matters here:
#   reserve:      lock(create_new .lock) -> read .state -> write -> drop lock
#   mark_exhausted: write Exhausted, lock neither taken nor removed (L348-351)
#   state:        read .state, no lock (L322-324)
#   sign_message: reserve Err propagates, no stateless fallback (signer L254-256)
import os, tempfile

class Locked(Exception): pass

class Store:
    def __init__(self, d): self.dir = d
    def p(self, ext): return os.path.join(self.dir, f"key.{ext}")
    def write(self, content):
        with open(self.p("tmp"), "w") as f: f.write(content); f.flush(); os.fsync(f.fileno())
        os.rename(self.p("tmp"), self.p("state"))
    def read(self):
        try: return open(self.p("state")).read().strip()
        except FileNotFoundError: return None
    def state(self): return self.read()
    def reserve(self):
        try: fd = os.open(self.p("lock"), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError: raise Locked(self.p("lock"))
        try:
            s = self.read()
            if s is None or s == "exhausted": return None
            n = int(s.split("=")[1]); self.write(f"next={n+1}\n"); return n
        finally:
            os.close(fd); os.remove(self.p("lock"))
    def mark_exhausted(self): self.write("exhausted\n")  # ignores .lock entirely

def sign(store):
    try: counter = store.reserve()
    except Locked: return "Err(SignError::State(Locked)) - no stateless fallback"
    return f"stateful counter {counter}" if counter is not None else "stateless signature"

with tempfile.TemporaryDirectory() as d:
    s = Store(d); s.write("next=3\n")
    print("baseline reserve:", s.reserve(), "| state:", s.state())
    # Stale lock: ignored Drop removal failure, or crash (state.rs L190-196, L245-249)
    open(s.p("lock"), "w").close()
    print("stale .lock present; sign:", sign(s))
    # Documented recovery step 1: mark exhausted (Locked doc L194-195)
    s.mark_exhausted()
    print("after mark_exhausted Ok: state() =", s.state(), "| .lock exists:", os.path.exists(s.p("lock")))
    print("sign after mark_exhausted:", sign(s))
    print("reserve after mark_exhausted: ", end="")
    try: print(s.reserve())
    except Locked: print("Err(Locked), not Ok(None) as trait contract L67-69 promises for exhausted keys")
    # Only manual lock removal restores the stateless path
    os.remove(s.p("lock"))
    print("after manual .lock removal: sign:", sign(s))
