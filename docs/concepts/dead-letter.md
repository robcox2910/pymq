---
title: "Dead letter queues: returned mail"
description: "How a dead letter queue catches messages that keep failing, so they can be looked at instead of lost."
---

# Dead Letter Queue

## Returned Mail

When the post office can't deliver a letter (wrong address, nobody
home after 3 attempts), they don't throw it away -- they return it
to the sender or put it in a "dead letter" box for review.

A **dead letter queue** (DLQ) works the same way. If a message fails
to be processed after a set number of attempts, it moves to the DLQ
instead of being lost forever. Someone can review the DLQ later to
figure out what went wrong.

## Dead Letter Queue in PyMQ

```python
from pymq.queue import MessageQueue

q = MessageQueue("orders", max_retries=2)
q.put("order #42")

msg = q.get()
# Processing fails... message goes back on the queue
q.reject(msg)  # retry 1

msg = q.get()
q.reject(msg)  # retry 2

msg = q.get()
q.reject(msg)  # too many retries -- moved to dead letter queue!

dlq_msg = q.get_dead_letter()  # Retrieve from DLQ for inspection
print(dlq_msg.body, dlq_msg.retries)  # order #42 3
```

`max_retries` is a whole number, 0 or more. With 0, the first rejection
sends a message straight to the dead letter queue. A negative limit
raises `ValueError`, because it isn't a real setting.

## What We Test

- Rejected messages are retried up to max_retries.
- After max retries, messages move to the dead letter queue.
- Dead letter messages can be retrieved for inspection.
- A retry limit below zero is refused.

## What's Next

You've learned the core ideas of message queuing: queues, pub/sub,
priorities, and dead letter handling. Real messaging systems such as
RabbitMQ and Amazon SQS are built from ideas like these.

Next, keep your messages safe when the program stops. Head to
[Saving Queues](saving.md).
