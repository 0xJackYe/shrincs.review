/* affinity_model.c - my own model (not upstream code) of the CPU restriction that
 * Layr-Labs/shrincs.golf verifier/verify.py linux_command (248bc20) gives the
 * verification unit, and of whether code started inside that unit can undo it.
 *
 * Stage "unit"  : models systemd applying CPUAffinity= (verify.py L88-L90): the first two
 *                 CPUs of the current mask are set on the process before exec. Then it execs
 *                 itself as stage "inner" (models linux_exec.py L72 execvpe -> lake -> lean).
 * Stage "inner" : models the Lean elaboration of a submission (an #eval IO action): it copies
 *                 an executable into a writable directory (models the .lake tree that landrun
 *                 opens read-write-execute, comparator Main.lean L85 / L131), marks it
 *                 executable and starts it as stage "widen" (models IO.Process.spawn).
 * Stage "widen" : an unprivileged process; prints its inherited mask, asks the kernel for
 *                 every configured CPU with sched_setaffinity, prints the result.
 * The systemd seccomp filter (verify.py L97-L99) and Landlock are NOT modelled here; that
 * sched_setaffinity is outside the denied groups is shown from the systemd source instead. */
#define _GNU_SOURCE
#include <sched.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <sys/stat.h>
#include <sys/wait.h>
#include <errno.h>

static int count(void) { cpu_set_t s; CPU_ZERO(&s); if (sched_getaffinity(0, sizeof s, &s)) return -1; return CPU_COUNT(&s); }

int main(int argc, char **argv) {
    setvbuf(stdout, NULL, _IONBF, 0);   /* keep output order across exec and fork */
    const char *stage = argc > 1 ? argv[1] : "unit";
    if (!strcmp(stage, "unit")) {
        printf("[unit]  uid=%d euid=%d configured CPUs=%ld allowed at start=%d\n",
               getuid(), geteuid(), sysconf(_SC_NPROCESSORS_CONF), count());
        cpu_set_t cur, two; CPU_ZERO(&cur); CPU_ZERO(&two);
        sched_getaffinity(0, sizeof cur, &cur);
        int taken = 0;                       /* sorted(os.sched_getaffinity(0))[:2], L88 */
        for (int c = 0; c < CPU_SETSIZE && taken < 2; c++) if (CPU_ISSET(c, &cur)) { CPU_SET(c, &two); taken++; }
        if (sched_setaffinity(0, sizeof two, &two)) { perror("narrow"); return 1; }
        printf("[unit]  after CPUAffinity-style narrowing: allowed=%d\n", count());
        execl("/proc/self/exe", argv[0], "inner", (char *)NULL); perror("exec inner"); return 1;
    }
    if (!strcmp(stage, "inner")) {
        printf("[inner] inherited across exec: allowed=%d\n", count());
        const char *dst = "/w/out/writable/helper";       /* models a file under .lake */
        char cmd[256]; snprintf(cmd, sizeof cmd, "mkdir -p /w/out/writable && cp /proc/%d/exe %s", getpid(), dst);
        if (system(cmd)) { fprintf(stderr, "copy failed\n"); return 1; }
        chmod(dst, 0700);                                  /* models IO.setAccessRights */
        pid_t p = fork();
        if (p == 0) { execl(dst, dst, "widen", (char *)NULL); perror("exec helper"); _exit(1); }
        int st; waitpid(p, &st, 0);
        printf("[inner] own mask unchanged: allowed=%d\n", count());
        return WEXITSTATUS(st);
    }
    /* widen */
    printf("[widen] uid=%d inherited: allowed=%d\n", getuid(), count());
    { FILE *f = fopen("/proc/self/status", "r"); char l[256];      /* show no capabilities */
      while (f && fgets(l, sizeof l, f)) if (!strncmp(l, "CapEff:", 7)) printf("[widen] %s", l);
      if (f) fclose(f); }
    cpu_set_t all; CPU_ZERO(&all);
    long n = sysconf(_SC_NPROCESSORS_CONF);
    for (long c = 0; c < n; c++) CPU_SET(c, &all);
    int r = sched_setaffinity(0, sizeof all, &all);
    printf("[widen] sched_setaffinity(all %ld) returned %d (%s); allowed now=%d\n",
           n, r, r ? strerror(errno) : "ok", count());
    return r ? 1 : 0;
}
