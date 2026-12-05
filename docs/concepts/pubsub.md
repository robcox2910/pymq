---
title: "Pub/sub: one message, many readers"
description: "How publish/subscribe sends one message to every subscriber of a topic, like a newsletter, with PyMQ's PubSub."
---

# Pub/Sub

## The Newsletter

A regular queue is like a bakery counter -- one customer takes each
loaf. But what if you want EVERYONE to get a copy? That's a
**newsletter**: one publisher, many subscribers.

**Pub/Sub** (Publish/Subscribe) works the same way:

```
Publisher sends "Breaking News!"
    │
    ├── Subscriber A gets "Breaking News!"
    ├── Subscriber B gets "Breaking News!"
    └── Subscriber C gets "Breaking News!"
```

## Topics -- TV Channels

Messages are organised into **topics** (like TV channels). You
subscribe to the channels you care about:

```python
from pymq.pubsub import PubSub

def my_handler(topic, message):
    print(f"{topic}: {message}")

def another_handler(topic, message):
    print(f"Forecast: {message}")

bus = PubSub()
bus.subscribe("sports", my_handler)
bus.subscribe("weather", another_handler)

bus.publish("sports", "Team wins championship!")
# sports: Team wins championship!
# Only my_handler is called -- another_handler ignores sports
```

## When a Subscriber Trips Over

What if one reader's letterbox is jammed? The postman doesn't give up and go
home -- he still delivers to every other house on the street. PyMQ works the
same way: if one subscriber's handler crashes, every other subscriber still
gets the message. Only *after* everyone has been visited does `publish()`
raise a `DeliveryError`, which lists exactly which handlers failed and why --
so problems are never hidden, and never spoil it for everyone else.

## What We Test

- Publishing delivers to all subscribers of that topic.
- Subscribers to other topics don't receive the message.
- Multiple subscribers to the same topic all get the message.
- Unsubscribing stops delivery.
- A crashing subscriber doesn't stop the others; `DeliveryError` reports it.

## What's Next

Some messages are more urgent than others.
Head to [Priority Queue](priority.md).
