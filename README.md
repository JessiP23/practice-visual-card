# Virtual Card API Design

## Schema Decisions
- Why DECIMAL for money: using FLOAT has rounding errors
- Why idempotency_key has unique index: Helps us to cache responses for 24 hours
- Card status as ENUM vs String: [tradeoffs]

## Query Patterns
- Most common: Get card balance
- Index needed on: card_id in transactions table
- Why: Speeds up transaction history lookup

## Idempotency Implementation
- Where keys stored: [cache + DB]
- Expiration: 24 hours
- Race condition handling: [how you'd improve this]

## Tradeoffs
- In-memory cache vs Redis: [discuss]
- Atomic operations: Using DB transactions
- What I'd do differently for production: [list 3-5 things]