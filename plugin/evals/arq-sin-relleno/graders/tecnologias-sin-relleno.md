---
type: regex
target:
  source: file
  path: docs/arquitectura/agenda/rfc.md
flags: "i"
match: contains
---

^(?![\s\S]*(?:^|\n)## Tecnologías(?:(?!\n## )[\s\S])*?\b(?:Redis|Memcached|RabbitMQ|Kafka|SQS|Celery|BullMQ|Kubernetes)\b)
