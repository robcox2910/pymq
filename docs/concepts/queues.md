---
title: "Queues: messages standing in line"
description: "How a message queue lines messages up first in, first out, and how PyMQ's MessageQueue puts, takes and acknowledges them."
---

# Queues

## Standing in Line

A queue is just a line. The first person to join is the first to be
served. In computing, this is called **FIFO** -- First In, First Out.

```
Producer adds:   [A] → [B] → [C]
Consumer takes:  [A] first, then [B], then [C]
```

## Messages

Each item in the queue is a **message** -- a piece of data with some
metadata (extra facts about the data, like a postmark on a letter). Printed
out, a message looks like this:

```
Message(id='3f2b8c1e-5a7d-4e9b-9c0a-1d2e3f4a5b6c', body='Process order #42', timestamp='2026-03-22T10:30:00.123456+00:00', priority=0, retries=0)
```

The `id` is a random UUID (universally unique identifier), a label made up
so that no two messages ever share one. The `timestamp` records when the
message was made, and `retries` counts how many times it has been rejected.

## Queues in PyMQ

```python
from pymq.queue import MessageQueue

q = MessageQueue("orders")
q.put("Process order #42")
q.put("Process order #43")

msg = q.get()       # first in, first out
print(msg.body)     # Process order #42
q.acknowledge(msg)  # "Got it, delete it"
```

The message `get` hands you is a copy, like a receipt. Scribbling on it
(changing its body, priority or retry count) never changes the message
the queue is keeping; `acknowledge` and `reject` find the real one by its
`id`.

## What We Test

- Messages come out in the order they went in (FIFO).
- Getting from an empty queue returns None.
- Acknowledged messages are removed permanently.
- Unacknowledged messages can be requeued.
- Editing a message you were handed never changes the queue.

## What's Next

We have a simple queue. Now let's broadcast messages to multiple
listeners. Head to [Pub/Sub](pubsub.md).
