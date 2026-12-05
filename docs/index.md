---
title: "Build your own message queue in Python"
description: "How a message queue works, built from scratch in Python: queues, pub/sub, priorities, acks and leases, retries, dead letters and a networked broker, explained simply."
---

# PyMQ: Build Your Own Message Queue in Python

A message queue is like the counter in a busy bakery: the baker puts loaves
on it, and customers take them off one at a time, so neither has to wait
for the other. PyMQ is a message queue built from scratch, first inside one
program and then as a broker that programs reach over the network.

## What You'll Learn

- How messages line up first in, first out, and how urgent ones jump the queue.
- How one message can reach many readers with publish/subscribe.
- How acks and leases make sure a crashed worker's message goes to someone else.
- How retries, delays and dead letters deal with messages that keep failing.
- How a broker shares messages fairly between many clients over the network.

## Where to Start

1. Build one yourself first: the [step-by-step tutorial](tutorial.md) has
   you write a small message queue, with acks, redelivery and topics, in
   about 70 lines of plain Python.
2. Then read [Queues](concepts/queues.md) to see how messages line up.
3. After that, follow the menu in order. Each page builds on the one
   before.

## Install

You need Python 3.14 or newer. Install PyMQ with pip, Python's tool for
installing packages, which comes with Python:

```bash
pip install fromscratch-pymq
```

Then start a broker with the `pymq-broker` command. It listens on
127.0.0.1 port 5672 until you press Ctrl-C. Run `pymq-broker --help` to
see its options.

Or get the whole series at once with `pip install fromscratch-pystack`.
To read the code or run the tests, clone it from
[GitHub](https://github.com/robcox2910/pymq) and install
[uv](https://docs.astral.sh/uv/getting-started/installation/), then run
`uv sync --all-extras` and `uv run pytest` inside the folder. From a clone,
start the broker with `uv run pymq-broker`, and try the scripts in the
`examples/` folder with `uv run python examples/work_queue.py`.

## How a Message Queue Works

Imagine a busy bakery. The baker puts fresh loaves on the counter.
Customers line up and take loaves one at a time, first come first
served. The baker doesn't need to wait for each customer -- they just
keep baking. The counter holds the bread until someone picks it up.

A **message queue** works the same way for programs:

- **Producers** (bakers) put messages on the queue
- **Consumers** (customers) take messages off the queue
- The queue holds messages until someone processes them
- Producers and consumers don't need to be online at the same time

## Why Message Queues Matter

Message queues are everywhere:

- **Email** -- messages wait in your inbox until you read them
- **Online orders** -- your order sits in a queue until the warehouse processes it
- **Chat apps** -- messages are queued when you're offline, delivered when you reconnect
- **Video processing** -- uploaded videos queue up for encoding

## The Big Ideas

### 1. Queues -- The Bakery Counter

Messages line up in order. The first message added is the first one
taken out (**FIFO** -- First In, First Out). Like standing in line.

### 2. Pub/Sub -- The Newsletter

Instead of one customer taking one loaf, a **publisher** sends a
message to a **topic**, and ALL **subscribers** to that topic get
a copy. Like a newsletter -- one writer, many readers.

### 3. Priority -- The Express Lane

Some messages are more urgent than others. A **priority queue** lets
important messages jump ahead, like an express checkout lane.

### 4. Acknowledgement -- Signing for a Package

When a consumer takes a message, they **acknowledge** it to say
"I got it, you can delete it." If processing fails, the consumer can
**reject** the message to send it back on the queue for another try.

> **Good news:** the networked broker (see Part 2 below) has **leases**.
> If a consumer crashes or hangs without acknowledging, the lease runs out
> and the message goes to another consumer on its own. Read
> [Leases and Acks](concepts/leases-and-acks.md) to see how.

## Our Building Blocks

| Concept | Analogy | What It Does |
|---------|---------|-------------|
| **Queue** | Bakery counter | FIFO message storage |
| **Producer** | The baker | Add messages to a queue |
| **Consumer** | The customer | Take messages from a queue |
| **Pub/Sub** | Newsletter | Publish to topics, subscribers get copies |
| **Topic** | TV channel | Named stream of messages |
| **Priority Queue** | Express lane | Urgent messages first |
| **Dead Letter Queue** | Returned mail | Failed messages go here |
| **Acknowledgement** | Signing for a package | Confirm you processed it |

## Part 1: The Bakery Counter

Part 1 is the queue that lives inside one program. Read these in order:

1. [Queues](concepts/queues.md) -- messages lining up
2. [Pub/Sub](concepts/pubsub.md) -- one message, many readers
3. [Priority Queue](concepts/priority.md) -- the express lane
4. [Dead Letter Queue](concepts/dead-letter.md) -- the returned-mail box
5. [Saving Queues](concepts/saving.md) -- closing up for the night

## Part 2: A Real Post Office

The bakery counter lives inside one program. A real post office has a
building, a front door and many customers walking in from different
streets. Part 2 grows PyMQ into a **networked broker** that runs on
PyNet's own event loop (the part of a program that juggles many network
connections at once, one small step at a time). Read these in order:

1. [The Broker](concepts/broker.md) -- the sorting room behind the counter
2. [Topics and Wildcards](concepts/topics-and-wildcards.md) -- the notice board
3. [Leases and Acks](concepts/leases-and-acks.md) -- borrowing a parcel for a while
4. [Retries and Delays](concepts/retries-and-delays.md) -- trying again, a little later
5. [Dead Letters v2](concepts/dead-letters-v2.md) -- the returned-mail shelf
6. [Fair Dispatch](concepts/fair-dispatch.md) -- no clerk gets all the parcels
7. [Idempotency](concepts/idempotency.md) -- sending twice, delivered once
8. [Bindings](concepts/bindings.md) -- standing orders from the notice board
9. [Slow Subscribers](concepts/slow-subscribers.md) -- the full letterbox
10. [Reconnecting Clients](concepts/reconnecting-clients.md) -- walking back in after the door closed


Then [Property Testing](property-testing.md) shows how PyMQ checks that
every letter is accounted for, whatever you throw at it.

This project is part of the [From scratch in Python](https://robcox2910.github.io/) series.
