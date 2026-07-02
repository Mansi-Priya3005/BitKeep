# Redis-Like In-Memory Data Store

A high-performance, multi-threaded in-memory data store built in C++. This project implements core Redis-like functionality, including a hash table for key-value storage, a custom heap for expiration management, and a sorted set (ZSet) implemented with AVL trees.

## Features
- **Core Storage**: Hash table with support for `GET` and `SET` commands.
- **Sorted Sets (ZSet)**: Implemented using AVL trees and hash maps for $O(\log N)$ operations.
- **Concurrency**: High-performance multi-threaded server utilizing a thread pool to handle concurrent client requests.
- **Event-Driven**: Non-blocking I/O using a reactor pattern.
- **Custom Protocol**: Implementation of a binary serialization protocol for efficient client-server communication.

## Project Structure
The repository is organized by module:
- `final-server-implementation`: The final iteration of the server including the thread pool, ZSet, and AVL implementation.
- `01-network-basics to 02-hashtable-core/`: Foundations of networking and basic storage.
- `03-avl-tree to 05-data-struct-refactor/`: Implementation of complex data structures and refactoring for scalability.
- `06-heap-management/`:Introduction of heap-based TTL (Time-To-Live) logic.

## Build & Run

### Prerequisites
- `g++` (or any C++17 compatible compiler)
- `make` (optional, for build automation)

### Compilation & testing
Navigate to the directory (e.g., `final-server-implementation/`) and compile the server:
```bash
g++ -o server 14_server.cpp avl.cpp hashtable.cpp heap.cpp thread_pool.cpp zset.cpp -lpthread

For Testing:
- A Python-based test client is provided in the final-server-implementation directory to verify protocol implementation and data operations:
- python3 test_client.py
