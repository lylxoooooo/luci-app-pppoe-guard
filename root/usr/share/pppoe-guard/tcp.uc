// SPDX-License-Identifier: MIT
// Numeric IP, no DNS, no application payload, verified interface binding.
import * as socket from 'socket';
function finish(s, state, reason) {
    if (s) s.close();
    print(state, ' ', reason, '\n');
    exit(0);
}
function result(s, err) {
    if (err === 0) finish(s, 'ok', 0);
    if (err === 111) finish(s, 'ok', 'refused_reachable');
    if (err === 110) finish(s, 'fail', 110);
    finish(s, 'unknown', err === null ? 'errno' : err);
}
let fam = ARGV[0], addr = ARGV[1], port = int(ARGV[2]), dev = ARGV[3], ms = int(ARGV[4]) * 1000;
if (length(ARGV) != (fam == '6' ? 6 : 5) || (fam != '4' && fam != '6') || port != 443 || ms < 1000 || ms > 5000 || !match(dev, /^[a-zA-Z0-9_][a-zA-Z0-9_.-]{0,14}$/))
    finish(null, 'unknown', 'args');
let octets = iptoarr(addr);
if (!octets || length(octets) != (fam == '4' ? 4 : 16)) finish(null, 'unknown', 'address');
let s = socket.create(fam == '4' ? socket.AF_INET : socket.AF_INET6, socket.SOCK_STREAM | socket.SOCK_NONBLOCK, 0);
if (!s) finish(null, 'unknown', 'create');
if (!s.setopt(socket.SOL_SOCKET, socket.SO_BINDTODEVICE, dev + '\x00')) finish(s, 'unknown', 'bind');
let bound = s.getopt(socket.SOL_SOCKET, socket.SO_BINDTODEVICE);
if (bound !== dev && bound !== dev + '\x00') finish(s, 'unknown', 'bind_verify');
if (fam == '6') {
    let src = ARGV[5], rawsrc = iptoarr(src);
    if (!rawsrc || length(rawsrc) != 16 || (rawsrc[0] & 0xe0) != 0x20)
        finish(s, 'unknown', 'source');
    if (!s.bind({ address: src, port: 0 })) finish(s, 'unknown', 'source_bind');
}
if (s.connect({ address: addr, port: port })) finish(s, 'ok', 0);
let err = s.error(true);
if (err !== 115) result(s, err); // EINPROGRESS, Linux
let ev = socket.poll(ms, [s, socket.POLLOUT | socket.POLLERR | socket.POLLHUP]);
if (!ev || length(ev) != 1) finish(s, 'unknown', 'poll');
if (ev[0][1] === 0) finish(s, 'fail', 110);
err = s.getopt(socket.SOL_SOCKET, socket.SO_ERROR);
if (err === 0 && !(ev[0][1] & socket.POLLOUT)) finish(s, 'unknown', 'poll_flags');
result(s, err);
