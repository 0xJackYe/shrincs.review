/* LD_PRELOAD shim for FND-079294 runs: deny socket creation and connection. */
#include <errno.h>
#include <sys/socket.h>
int socket(int d, int t, int p) { (void)d; (void)t; (void)p; errno = EACCES; return -1; }
int connect(int s, const struct sockaddr *a, socklen_t l) { (void)s; (void)a; (void)l; errno = EACCES; return -1; }
