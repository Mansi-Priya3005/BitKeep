# BitKeep

A Redis-like in-memory key-value store built from scratch in C++ — implementing the core data structures and networking model of Redis (hash table, sorted sets, TTL expiry, and a custom binary protocol) without relying on any existing database library.

## Why I built this

Most CRUD projects use a database as a black box. I wanted to understand what's actually happening underneath one — so I built the core engine of an in-memory store myself: the hash table that stores keys, the tree structure that powers sorted sets, the event loop that serves many clients at once, and the wire protocol that ties it all together.

## Features

- **Custom hash table** — open-chaining hash map with incremental (progressive) rehashing, so resizing never causes a latency spike on a single request
- **Sorted sets (ZSET)** — implemented with an intrusive AVL tree for ordered score-based lookups, backed by a hash index for O(1) member access
- **TTL / key expiry** — a binary min-heap tracks expiration times so the server can lazily and actively evict expired keys without scanning the whole keyspace
- **Thread pool** — offloads blocking work (e.g. large deletes) from the main event loop so the server stays responsive under load
- **Custom binary protocol** — a length-prefixed request/response format (not HTTP/REST) for compact, low-overhead client-server communication
- **Non-blocking I/O event loop** — a single-threaded reactor pattern handles many concurrent client connections without one thread per client

## Architecture

```
Client (TCP socket)
      │  custom binary protocol (length-prefixed frames)
      ▼
┌─────────────────────────────┐
│         14_server.cpp        │   event loop (poll-based), connection handling
└─────────────────────────────┘
      │
      ├── hashtable.cpp/h   →  core key-value store, incremental rehashing
      ├── avl.cpp/h         →  self-balancing tree backing sorted sets
      ├── zset.cpp/h        →  sorted set commands (ZADD, ZSCORE, ZRANGE, ...)
      ├── heap.cpp/h        →  min-heap for TTL-based key expiration
      ├── thread_pool.cpp/h →  background workers for blocking operations
      └── common.h / list.h →  shared macros (container_of) and intrusive list utilities
```

The hash table, AVL tree, and doubly-linked list are all **intrusive data structures** — the node lives inside the struct it belongs to (`Entry`, `ZNode`, etc.), and the `container_of` macro recovers the containing struct's address from a pointer to its embedded node. This is the same technique used in the Linux kernel's data structures, and avoids extra heap allocations per node.

## Getting started

### Requirements
- A C++ compiler with GNU extensions support (`g++`, since the intrusive-structure macros use `typeof`)
- Python 3 (for the included test client)

### Build

```bash
g++ -std=gnu++17 -O2 -o server 14_server.cpp avl.cpp hashtable.cpp heap.cpp thread_pool.cpp zset.cpp -lpthread
```

> Note: use `-std=gnu++17`, not `-std=c++17` — the container_of macro relies on the GNU `typeof` extension, which strict ISO C++ mode disables.

### Run

```bash
./server
```

The server starts listening and logs each client connection.

### Test

With the server running, in a separate terminal:

```bash
python3 test_client.py
```

Example output:
```
Testing SET...
Response data: b'\x00'                          # success
Testing GET...
Response data: b'\x02\x07\x00\x00\x00myvalue'    # type byte + length-prefixed value
```

## Protocol

BitKeep uses a compact binary protocol rather than RESP or JSON:
- Requests are length-prefixed frames containing a command and its arguments
- Responses begin with a status/type byte, followed by a length-prefixed payload where applicable

## What I learned

- Implementing incremental rehashing taught me why naive hash table resizing causes latency spikes in production systems, and how Redis avoids it
- Building the AVL tree by hand clarified the trade-offs between AVL and red-black trees for read-heavy, ordered workloads like ZSETs
- Writing the event loop surfaced real bugs around partial reads/writes on non-blocking sockets that don't show up in blocking, single-client code

## Roadmap

- [ ] Persistence (RDB-style snapshotting or an append-only log)
- [ ] Authentication
- [ ] Basic benchmark suite (throughput/latency under concurrent load)

## License

MIT 