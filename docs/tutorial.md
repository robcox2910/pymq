---
title: "Build your own message queue in Python, step by step"
description: "A hands-on tutorial: build a small message queue in about 70 lines of plain Python, with first-in-first-out queues, acks, redelivery, dead letters and publish-subscribe topics."
---

# Build your own message queue, step by step

In this tutorial you'll write a small message queue from nothing, in about
70 lines of plain Python. No libraries, nothing to install: just Python
3.10 or newer and a text editor.

Think of the bakery from the [home page](index.md). The baker puts loaves
on the counter, customers take them one at a time, and the baker never has
to wait for anyone. Your program will do the same with messages. Producers
put messages on a named queue, consumers take them off in the order they
arrived, and a message isn't really gone until the consumer says "done".
If a consumer drops a message on the floor, it goes back on the counter for
someone else. At the end you'll add a newsletter too, where every
subscriber gets their own copy.

Everything runs in one program, one step at a time, so it prints exactly
the same thing every time you run it. PyMQ, the full project these docs
describe, is the grown-up version of what you're about to write.

Make a new file called `tiny_mq.py` and build it up as you go.

## Step 1: A Message and an Empty Broker

A message is a small parcel of data. Yours has an id number so the broker
can tell messages apart, a body saying what it's about, and a count of how
many times it has been handed out.

The broker is the bakery counter. It keeps a line of messages for each
queue name, plus a few other things you'll use in later steps: a shelf of
messages that have been handed out but not finished, a list of who wants
which newsletter, and a box for messages that keep failing.

```python
from collections import deque


class Message:
    """One message: an id number, what it says, and how many times it's been handed out."""

    def __init__(self, msg_id, body):
        self.id = msg_id
        self.body = body
        self.attempts = 0


class Broker:
    """A tiny message broker: named queues, acks, redelivery and topics."""

    def __init__(self, max_attempts=3):
        self.queues = {}  # queue name -> deque of messages waiting in line
        self.unacked = {}  # message id -> (queue name, message) handed out but not acked
        self.topics = {}  # topic -> names of the queues subscribed to it
        self.dead_letters = []  # messages that failed too many times
        self.max_attempts = max_attempts
        self.next_id = 1
```

A `deque` (say "deck") is a list that is quick to add to and take from at
both ends, which is what a queue needs.

## Step 2: Join the Back of the Line

Putting a message on a queue gives it the next id number and adds it to
the back of the line. If nobody has used that queue name before, the broker
makes a new empty line for it. A second method lets you peek at what is
waiting, front first. Add both to `Broker`:

<!-- fmt:off -->
```python
    def put(self, queue_name, body):
        """Add a message to the back of a queue, making the queue if it's new."""
        message = Message(self.next_id, body)
        self.next_id += 1
        self.queues.setdefault(queue_name, deque()).append(message)

    def waiting(self, queue_name):
        """List what the messages waiting in a queue say, front of the line first."""
        return [message.body for message in self.queues.get(queue_name, [])]
```
<!-- fmt:on -->

Try it:

```python
broker = Broker()
broker.put("orders", "1 loaf")
broker.put("orders", "2 croissants")
broker.put("orders", "3 buns")
print(broker.waiting("orders"))
```

```text
['1 loaf', '2 croissants', '3 buns']
```

## Step 3: Take From the Front, and Say Thank You

A consumer takes the message at the front of the line. This is FIFO,
short for first in, first out, just like a queue at the bakery.

When a message is handed out, the broker doesn't throw it away. It moves
it to the `unacked` shelf, keyed by its id. Only when the consumer calls `ack` (short for acknowledge, like signing
for a parcel) does the broker forget it for good. Add these to `Broker`:

<!-- fmt:off -->
```python
    def get(self, queue_name):
        """Hand out the message at the front of a queue, or None if it's empty."""
        line = self.queues.get(queue_name)
        if not line:
            return None
        message = line.popleft()
        message.attempts += 1
        self.unacked[message.id] = (queue_name, message)
        return message

    def ack(self, msg_id):
        """Say a message is finished with, so the broker can forget it for good."""
        self.unacked.pop(msg_id, None)
```
<!-- fmt:on -->

Try it:

```python
broker = Broker()
broker.put("orders", "1 loaf")
message = broker.get("orders")
print(message.body, "| waiting:", broker.waiting("orders"), "| unacked:", len(broker.unacked))
broker.ack(message.id)
print("after the ack, unacked:", len(broker.unacked))
```

```text
1 loaf | waiting: [] | unacked: 1
after the ack, unacked: 0
```

The loaf left the line straight away, so nobody else could take it, but
the broker still had it on the shelf until the ack.

## Step 4: Send Dropped Messages Back

The shelf is there because consumers fail. A program can crash halfway
through a job, or lose its network connection, and then the message would
be lost if the broker had already thrown it away.

Real brokers give each consumer a time limit to ack. Amazon SQS, for
example, hides a message for a "visibility timeout" after handing it out,
and if it isn't deleted in time the message shows up again. There are no
clocks in your program, so instead you'll call `requeue_unacked` yourself
to mean "time's up". Every message still on the shelf goes back to the
front of its queue. Going through the shelf backwards and pushing each
message on at the front keeps them in the order they were handed out.

One more thing. Some messages make every consumer crash, perhaps because
the data inside is broken. Without a limit, that message would go round
and round forever. So after `max_attempts` tries the broker gives up and
puts it in `dead_letters`, where a person can look at it later.

<!-- fmt:off -->
```python
    def requeue_unacked(self):
        """Pretend the ack timer ran out: put every unacked message back at the front."""
        for queue_name, message in reversed(self.unacked.values()):
            if message.attempts < self.max_attempts:
                self.queues[queue_name].appendleft(message)
            else:
                self.dead_letters.append(message)
        self.unacked.clear()
```
<!-- fmt:on -->

Here Kim takes the croissants and trips over the cat before she can ack:

```python
broker = Broker()
broker.put("orders", "2 croissants")
broker.put("orders", "3 buns")
message = broker.get("orders")  # Kim takes it, then trips over the cat.
print("waiting:", broker.waiting("orders"))
broker.requeue_unacked()
print("waiting:", broker.waiting("orders"))
message = broker.get("orders")
print(message.body, "attempt", message.attempts)
```

```text
waiting: ['3 buns']
waiting: ['2 croissants', '3 buns']
2 croissants attempt 2
```

The croissants went back in front of the buns, and the next consumer got
them on their second attempt.

## Step 5: The Newsletter

So far each message goes to exactly one consumer, like a loaf of bread.
Sometimes you want everyone to hear the news instead. That's called
publish-subscribe, or pub/sub. A publisher sends a message to a topic,
and every subscriber gets a copy.

Your broker can do this with what it already has. Each subscriber gets
their own queue, and publishing puts a separate copy, with its own id, in
each one. That way every subscriber acks their own copy in their own time.
RabbitMQ's fanout exchange works in a similar way, copying each message
into every queue bound to it.

<!-- fmt:off -->
```python
    def subscribe(self, topic, queue_name):
        """Ask for a copy of everything published on a topic to land in a queue."""
        self.topics.setdefault(topic, []).append(queue_name)
        self.queues.setdefault(queue_name, deque())

    def publish(self, topic, body):
        """Send a message to a topic, putting its own copy in every subscribed queue."""
        for queue_name in self.topics.get(topic, []):
            self.put(queue_name, body)
```
<!-- fmt:on -->

Try it:

```python
broker = Broker()
broker.subscribe("news", "sam-inbox")
broker.subscribe("news", "kim-inbox")
broker.publish("news", "Fresh bread at 9!")
print(broker.waiting("sam-inbox"), broker.waiting("kim-inbox"))
```

```text
['Fresh bread at 9!'] ['Fresh bread at 9!']
```

## The Whole Program

Here's everything together, with a demo at the bottom. Save it as
`tiny_mq.py` and run `python tiny_mq.py`:

<!-- tutorial:program:start -->
```python
from collections import deque


class Message:
    """One message: an id number, what it says, and how many times it's been handed out."""

    def __init__(self, msg_id, body):
        self.id = msg_id
        self.body = body
        self.attempts = 0


class Broker:
    """A tiny message broker: named queues, acks, redelivery and topics."""

    def __init__(self, max_attempts=3):
        self.queues = {}  # queue name -> deque of messages waiting in line
        self.unacked = {}  # message id -> (queue name, message) handed out but not acked
        self.topics = {}  # topic -> names of the queues subscribed to it
        self.dead_letters = []  # messages that failed too many times
        self.max_attempts = max_attempts
        self.next_id = 1

    def put(self, queue_name, body):
        """Add a message to the back of a queue, making the queue if it's new."""
        message = Message(self.next_id, body)
        self.next_id += 1
        self.queues.setdefault(queue_name, deque()).append(message)

    def waiting(self, queue_name):
        """List what the messages waiting in a queue say, front of the line first."""
        return [message.body for message in self.queues.get(queue_name, [])]

    def get(self, queue_name):
        """Hand out the message at the front of a queue, or None if it's empty."""
        line = self.queues.get(queue_name)
        if not line:
            return None
        message = line.popleft()
        message.attempts += 1
        self.unacked[message.id] = (queue_name, message)
        return message

    def ack(self, msg_id):
        """Say a message is finished with, so the broker can forget it for good."""
        self.unacked.pop(msg_id, None)

    def requeue_unacked(self):
        """Pretend the ack timer ran out: put every unacked message back at the front."""
        for queue_name, message in reversed(self.unacked.values()):
            if message.attempts < self.max_attempts:
                self.queues[queue_name].appendleft(message)
            else:
                self.dead_letters.append(message)
        self.unacked.clear()

    def subscribe(self, topic, queue_name):
        """Ask for a copy of everything published on a topic to land in a queue."""
        self.topics.setdefault(topic, []).append(queue_name)
        self.queues.setdefault(queue_name, deque())

    def publish(self, topic, body):
        """Send a message to a topic, putting its own copy in every subscribed queue."""
        for queue_name in self.topics.get(topic, []):
            self.put(queue_name, body)


if __name__ == "__main__":
    broker = Broker()
    for order in ["1 loaf", "2 croissants", "3 buns"]:
        broker.put("orders", order)
    print("waiting:", broker.waiting("orders"))

    message = broker.get("orders")
    print("Sam takes", message.body, "and acks it")
    broker.ack(message.id)

    message = broker.get("orders")
    print("Kim takes", message.body, "and trips over the cat")
    broker.requeue_unacked()
    print("waiting:", broker.waiting("orders"))

    while message := broker.get("orders"):
        print("Sam takes", message.body, "on attempt", message.attempts, "and acks it")
        broker.ack(message.id)

    broker.put("orders", "mystery cake")
    while message := broker.get("orders"):
        print("A worker takes the", message.body, "on attempt", message.attempts, "and crashes")
        broker.requeue_unacked()
    print("dead letters:", [message.body for message in broker.dead_letters])

    broker.subscribe("news", "sam-inbox")
    broker.subscribe("news", "kim-inbox")
    broker.publish("news", "Fresh bread at 9!")
    print("sam-inbox:", broker.waiting("sam-inbox"))
    print("kim-inbox:", broker.waiting("kim-inbox"))
```
<!-- tutorial:program:end -->

<!-- tutorial:output:start -->
```text
waiting: ['1 loaf', '2 croissants', '3 buns']
Sam takes 1 loaf and acks it
Kim takes 2 croissants and trips over the cat
waiting: ['2 croissants', '3 buns']
Sam takes 2 croissants on attempt 2 and acks it
Sam takes 3 buns on attempt 1 and acks it
A worker takes the mystery cake on attempt 1 and crashes
A worker takes the mystery cake on attempt 2 and crashes
A worker takes the mystery cake on attempt 3 and crashes
dead letters: ['mystery cake']
sam-inbox: ['Fresh bread at 9!']
kim-inbox: ['Fresh bread at 9!']
```
<!-- tutorial:output:end -->

The orders came out in the order they went in. Kim's croissants weren't
lost when she tripped: they went back to the front and Sam got them on
attempt 2. The mystery cake crashed a worker three times, so the broker
gave up on it and put it in the dead letters instead of trying forever.
And one publish put a copy of the news in both inboxes.

## Make It Better

Your broker works, but it has some gaps that real brokers have to fill.
Here's one to try: after the timer runs out and someone else takes Kim's
croissants, Kim could wake up and ack them using the old id. Your broker
would believe her, even though the new consumer hasn't finished. PyMQ
shows a fix for that and for several other things:

- Refuse late acks. Give every delivery its own fresh number and a real
  time limit, and ignore an ack for a delivery that has run out. See
  [leases and acks](concepts/leases-and-acks.md).
- Don't retry straight away. Wait a little before each new try, twice as
  long each time. See [retries and delays](concepts/retries-and-delays.md).
- Keep a note of why a message died, and let someone put it back or clear
  the box out. See [dead letters, take two](concepts/dead-letters-v2.md).
- Subscribe to lots of topics at once with patterns like `job.*.failed`.
  See [topics and wildcards](concepts/topics-and-wildcards.md) and
  [bindings](concepts/bindings.md).
- Cope with getting the same message twice, which redelivery makes
  possible. See [idempotency](concepts/idempotency.md).
- Keep the waiting messages when the program stops. See
  [saving queues](concepts/saving.md).

Or install PyMQ and compare it with yours: `pip install fromscratch-pymq`.

<!-- series:next-tutorial:start -->
## What's Next

Want to go deeper? The [PyMQ docs](index.md) explain every idea from this tutorial in more detail and show what the full project can do.

Next tutorial: [PyLLM](https://robcox2910.github.io/pyllm/tutorial/): you'll build a tiny language model that counts letters in Pokémon names, then rolls dice to invent new ones.

Or pick any other tutorial from the [Build It Yourself](https://robcox2910.github.io/tutorials/) page. Each one stands on its own, so you can start wherever you like.
<!-- series:next-tutorial:end -->
