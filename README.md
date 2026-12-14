# Mahendra Nath

Backend engineer at Info Edge (Naukri.com) in Noida, working on checkout and payment systems in Java and Spring Boot. Outside work I build systems projects: change data capture, IPv4 routing tables, rate limiting.

B.Tech ECE, NIT Patna (CGPA 8.65) · **Codeforces Expert** (max 1701) · **LeetCode** max 2296 · **CodeChef 5★** (max 2022) · IICPC Codefest 2025: rank 212 of 18,000+

[Portfolio](https://mahendrasiddh.github.io/portfolio/) · [LinkedIn](https://www.linkedin.com/in/mahendra-nath/) · [Codeforces](https://codeforces.com/profile/bitcrafter) · [LeetCode](https://leetcode.com/u/mahendra_siddh/) · [CodeChef](https://www.codechef.com/users/bitcrafter) · work.mahendra.nath@gmail.com

![Java](https://img.shields.io/badge/Java-ED8B00?style=flat-square&logo=openjdk&logoColor=white)
![Spring Boot](https://img.shields.io/badge/Spring_Boot-6DB33F?style=flat-square&logo=springboot&logoColor=white)
![C++](https://img.shields.io/badge/C++20-00599C?style=flat-square&logo=cplusplus&logoColor=white)
![Go](https://img.shields.io/badge/Go-00ADD8?style=flat-square&logo=go&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=flat-square&logo=postgresql&logoColor=white)
![Redis](https://img.shields.io/badge/Redis-DC382D?style=flat-square&logo=redis&logoColor=white)
![RabbitMQ](https://img.shields.io/badge/RabbitMQ-FF6600?style=flat-square&logo=rabbitmq&logoColor=white)
![Kafka](https://img.shields.io/badge/Kafka-231F20?style=flat-square&logo=apachekafka&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=flat-square&logo=docker&logoColor=white)

## Experience

**Software Engineer, Info Edge India** · Jan 2026 – present

- **Idempotent checkout:** added a Redis-based idempotency lock, so duplicate requests during traffic bursts no longer turn into duplicate payments.
- **Transactional outbox:** moved payment processing to an asynchronous pipeline, so checkout no longer fails when a downstream service is down. RabbitMQ dead-letter exchanges handle retries for PayU transactions.
- **CRM automation:** automated cheque-payment validation in the internal CRM. It replaced a manual approval chain run over email.

## Projects

### [db-event-streamer](https://github.com/MahendraSiddh/db-event-streamer)
Streams changes to a Postgres table into browser clients in real time, with no polling and no triggers. *Node.js, PostgreSQL, Redis Streams, WebSockets*

```mermaid
flowchart LR
    PG[(PostgreSQL)] -- "WAL (pgoutput)" --> L[db-listener]
    L -- XADD --> RS[(Redis Stream)]
    RS -- XREAD --> W[api-ws-server]
    W -- WebSocket --> C[Browser clients]
    C -. "last event ID on reconnect" .-> W
```

- **Log-based change capture:** reads the write-ahead log through a logical replication slot. Events arrive in commit order, and database writes aren't slowed down.
- **Decoupled services:** the WAL reader and the WebSocket server are connected by a capped Redis Stream. A burst of client connections can't stall the reader.
- **Replay on reconnect:** a reconnecting client sends the last event ID it saw, and the server replays what it missed. If the replication slot is lost, the listener rescans the table and sends out the current state again.
- **Batched acknowledgements:** WAL acknowledgements are batched over a 200 ms window, and only the highest LSN in each batch is acknowledged. That saves a round trip to the database for every event.

### [RouteX](https://github.com/MahendraSiddh/RouteX)
An IPv4 routing table and policy engine in C++20, modelled on a router's control plane. *C++20, CMake, GoogleTest*

- **Fast lookups:** longest-prefix match on a binary trie handles **~7M lookups/s at 100K routes** on an Apple M1. A linear scan was already **147x slower** at 10K routes.
- **Two concurrency models:** one uses a `std::shared_mutex`. The other uses copy-on-write snapshots: readers load an immutable snapshot through an atomic `shared_ptr` and never wait on writers.
- **Deterministic route selection:** picks the best route by administrative distance, then metric, protocol, next hop and route ID. A first-match policy engine can reject routes or rewrite them before they're installed.
- **Tested:** 61 GoogleTest cases, including randomized trie tests and multi-threaded stress tests.

```mermaid
xychart-beta
    title "RouteX trie lookups (millions/sec, Apple M1)"
    x-axis "Routes in table" ["1K", "10K", "100K"]
    y-axis "M lookups/sec" 0 --> 25
    bar [21.1, 12.1, 7.2]
```

### [distributed_task_scheduler](https://github.com/MahendraSiddh/distributed_task_scheduler)
Assigns prioritized tasks to a pool of employees and shows progress live. *Spring Boot, MySQL, Redis, RabbitMQ, React*

- **Fair assignment:** a scheduled job matches pending tasks, by priority and then age, to idle employees. The employees with the fewest assignments go first, so work spreads evenly.
- **Enforced lifecycle:** Spring State Machine controls every status change: pending → running → completed, or failed → retrying.
- **Live updates:** each task has a Redisson lock, and STOMP over WebSocket pushes updates to the admin and employee dashboards.

### In progress

- [rate-limiter](https://github.com/MahendraSiddh/rate-limiter): an adaptive API rate limiter. OpenResty/Lua at the edge, a Go decision engine, sliding-window counters kept in Redis by an atomic Lua script, and anomaly scoring by a Python sidecar over gRPC.

## Skills

- **Languages:** Java, C++, Go, Python, JavaScript/TypeScript, SQL
- **Backend:** Spring Boot, Node.js, Express, FastAPI
- **Data and messaging:** PostgreSQL, MySQL, Redis, RabbitMQ, Kafka, Elasticsearch
- **Tools:** Docker, Jenkins, Git, Linux

## GitHub activity

<p>
  <img height="165" src="https://github-readme-stats.vercel.app/api?username=MahendraSiddh&show_icons=true&hide_border=true" alt="GitHub stats" />
  <img height="165" src="https://github-readme-stats.vercel.app/api/top-langs/?username=MahendraSiddh&layout=compact&hide_border=true&hide=html,css,jupyter%20notebook&exclude_repo=Gallery-App,portfolio,topcourses,tic-tac-toe-Game" alt="Top languages" />
</p>

## Contest ratings

211 rated contests across three platforms. The charts are regenerated every week from each site's public data.

<a href="https://codeforces.com/profile/bitcrafter"><img src="assets/codeforces.svg" alt="Codeforces rating history" width="100%" /></a>
<a href="https://leetcode.com/u/mahendra_siddh/"><img src="assets/leetcode.svg" alt="LeetCode contest rating history" width="100%" /></a>
<a href="https://www.codechef.com/users/bitcrafter"><img src="assets/codechef.svg" alt="CodeChef rating history" width="100%" /></a>
