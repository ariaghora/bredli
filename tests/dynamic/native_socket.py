import _socket
import errno
import selectors
import socket

# Exception hierarchy
print("exc:", socket.error is OSError, socket.timeout is TimeoutError,
      issubclass(socket.gaierror, OSError), issubclass(socket.herror, OSError))
print("types:", _socket.SocketType is _socket.socket, socket.has_ipv6, isinstance(socket.has_dualstack_ipv6(), bool))

# Byte-order conversions
print("byteorder:", socket.htons(80), socket.ntohs(socket.htons(80)),
      socket.htonl(0x12345678), socket.ntohl(socket.htonl(0x12345678)))
for fn, bad in [(socket.htons, -1), (socket.htons, 70000), (socket.htonl, -1), (socket.htonl, 1 << 32)]:
    try:
        fn(bad)
    except (ValueError, OverflowError) as e:
        print("bo_err:", type(e).__name__)

# IP address conversion
p4 = socket.inet_aton("127.0.0.1")
print("aton_ntoa:", p4, socket.inet_ntoa(p4))
p4p = socket.inet_pton(socket.AF_INET, "192.0.2.1")
print("pton4:", p4p, socket.inet_ntop(socket.AF_INET, p4p))
p6p = socket.inet_pton(socket.AF_INET6, "::1")
print("pton6:", len(p6p), p6p[-1], socket.inet_ntop(socket.AF_INET6, p6p))
try:
    socket.inet_pton(socket.AF_INET, "not-an-ip")
except OSError:
    print("pton_bad: OSError")
try:
    socket.inet_ntop(socket.AF_INET, b"123")
except ValueError:
    print("ntop_bad: ValueError")

# Service/protocol/hostname/addrinfo/nameinfo/if_*
print("host_ok:", isinstance(socket.gethostname(), str) and len(socket.gethostname()) > 0)
print("serv:", socket.getservbyname("http", "tcp"), socket.getservbyport(80, "tcp"), socket.getprotobyname("tcp"))
gai = socket.getaddrinfo("127.0.0.1", 80, socket.AF_INET, socket.SOCK_STREAM)
print("gai:", len(gai) >= 1, gai[0][0] == socket.AF_INET, gai[0][1] == socket.SOCK_STREAM, gai[0][4])
print("nameinfo:", socket.getnameinfo(("127.0.0.1", 80), socket.NI_NUMERICHOST | socket.NI_NUMERICSERV))
try:
    socket.getaddrinfo("definitely-not-numeric", 80, socket.AF_INET, socket.SOCK_STREAM, 0, socket.AI_NUMERICHOST)
except socket.gaierror as e:
    print("gaierror:", isinstance(e, OSError), isinstance(e.errno, int), isinstance(e.strerror, str) and len(e.strerror) > 0)

ifs = socket.if_nameindex()
idx0, name0 = ifs[0]
print("if_roundtrip:", len(ifs) > 0, socket.if_nametoindex(name0) == idx0, socket.if_indextoname(idx0) == name0)
print("cmsg:", socket.CMSG_LEN(4) >= 4, socket.CMSG_SPACE(4) >= socket.CMSG_LEN(4))

# Default timeout
print("def_to:", socket.getdefaulttimeout())
socket.setdefaulttimeout(2.5)
s_def = socket.socket()
print("def_to_set:", socket.getdefaulttimeout(), s_def.gettimeout(), s_def.timeout)
s_def.close()
socket.setdefaulttimeout(None)
print("def_to_reset:", socket.getdefaulttimeout())

# Loopback TCP server/client + recv_into + makefile + dup + fromfd + inheritable
with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as srv:
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    print("reuseaddr:", srv.getsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR) != 0)
    print("inheritable:", srv.get_inheritable())
    srv.set_inheritable(True)
    print("inheritable_t:", srv.get_inheritable())
    srv.set_inheritable(False)
    print("inheritable_f:", srv.get_inheritable())
    srv.bind(("127.0.0.1", 0))
    srv.listen(5)
    addr = srv.getsockname()
    print("srv_family_type:", srv.family == socket.AF_INET, srv.type == socket.SOCK_STREAM, srv.proto == 0)

    cli = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    cli.connect(addr)
    conn, peer = srv.accept()
    print("peer_match:", cli.getpeername() == addr, peer == cli.getsockname())

    cli.sendall(b"hello_tcp_world")
    ba = bytearray(5)
    n1 = conn.recv_into(ba)
    mv = memoryview(bytearray(16))
    n2 = conn.recv_into(mv, 10)
    print("tcp_recv:", n1, bytes(ba[:n1]), n2, bytes(mv[:n2]))

    # makefile stream over socket
    f_w = conn.makefile("wb")
    f_w.write(b"line1\nline2\n")
    f_w.flush()
    f_w.close()
    conn.shutdown(socket.SHUT_WR)
    f_r = cli.makefile("r", encoding="utf-8")
    lines = f_r.readlines()
    f_r.close()
    print("makefile:", lines)

    # dup & fromfd
    d = cli.dup()
    print("dup_ok:", d.fileno() >= 0 and d.fileno() != cli.fileno())
    f2 = socket.fromfd(d.fileno(), socket.AF_INET, socket.SOCK_STREAM)
    print("fromfd_ok:", f2.fileno() >= 0 and f2.fileno() != d.fileno())
    f2.close()
    d.close()
    conn.close()
    cli.close()

# UDP sendto / recvfrom / recvfrom_into
u_srv = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
u_srv.bind(("127.0.0.1", 0))
u_addr = u_srv.getsockname()
u_cli = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
u_cli.bind(("127.0.0.1", 0))
u_cli_addr = u_cli.getsockname()
u_cli.sendto(b"udp_msg_1", u_addr)
data, src = u_srv.recvfrom(64)
print("udp1:", data, src == u_cli_addr)
u_cli.sendto(b"udp_msg_2", 0, u_addr)
ubuf = bytearray(32)
un, src2 = u_srv.recvfrom_into(ubuf)
print("udp2:", un, bytes(ubuf[:un]), src2 == u_cli_addr)
u_cli.close()
u_srv.close()

# AF_UNIX socketpair: non-blocking BlockingIOError + timeout TimeoutError
a, b = socket.socketpair(socket.AF_UNIX, socket.SOCK_STREAM)
a.setblocking(False)
print("nonblock:", a.getblocking(), a.gettimeout())
try:
    a.recv(16)
except BlockingIOError as e:
    print("nonblock_err:", isinstance(e, OSError), e.errno in (errno.EAGAIN, errno.EWOULDBLOCK))

a.settimeout(0.05)
print("timeout_mode:", a.getblocking(), a.gettimeout())
try:
    a.recv(16)
except TimeoutError as e:
    print("timeout_err:", isinstance(e, socket.timeout), isinstance(e, OSError))

b.sendall(b"unix_ok")
print("unix_recv:", a.recv(16))

# selectors.DefaultSelector with socketpair
sel = selectors.DefaultSelector()
sel.register(a, selectors.EVENT_READ, data="reader")
print("sel_empty:", sel.select(timeout=0.01))
b.sendall(b"sel_go")
ready = sel.select(timeout=1.0)
print("sel_ready:", len(ready), ready[0][0].data, ready[0][1] == selectors.EVENT_READ, a.recv(16))
sel.unregister(a)
sel.close()
a.close()
b.close()

# connect_ex on closed port returns non-zero errno
tmp = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
tmp.bind(("127.0.0.1", 0))
closed_addr = tmp.getsockname()
tmp.close()
c_ex = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
rc_ex = c_ex.connect_ex(closed_addr)
print("connect_ex_closed:", rc_ex != 0)
c_ex.close()
