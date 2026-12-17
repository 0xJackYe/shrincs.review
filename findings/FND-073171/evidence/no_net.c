#define _GNU_SOURCE
#include <errno.h>
#include <sys/types.h>
#include <sys/socket.h>

int socket(int domain, int type, int protocol) {
    (void)domain; (void)type; (void)protocol; errno = EPERM; return -1;
}
int socketpair(int domain, int type, int protocol, int sv[2]) {
    (void)domain; (void)type; (void)protocol; (void)sv; errno = EPERM; return -1;
}
int connect(int fd, const struct sockaddr *addr, socklen_t len) {
    (void)fd; (void)addr; (void)len; errno = EPERM; return -1;
}
ssize_t sendto(int fd, const void *buf, size_t len, int flags,
               const struct sockaddr *addr, socklen_t alen) {
    (void)fd; (void)buf; (void)len; (void)flags; (void)addr; (void)alen;
    errno = EPERM; return -1;
}
ssize_t sendmsg(int fd, const struct msghdr *msg, int flags) {
    (void)fd; (void)msg; (void)flags; errno = EPERM; return -1;
}
