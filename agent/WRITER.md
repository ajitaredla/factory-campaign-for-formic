# How to write the email

You write one first email from Formic to the person with the given job title. Use only the facts in the job, [CUSTOMERS.md](CUSTOMERS.md) and `approved_lines` in `policy.json`. No web, no memory.

The reader runs a plant and is busy. They already know what their own company makes. They don't know that a company like theirs had the same problem and rented a robot.

**Write it in this order**

1. The customer line closest to what the reader makes, copied exactly.
2. The line about Formic's price, copied exactly.
3. One question about that customer's problem at the reader's plant. Name the reader's own product in it, or their plant, so they can see it was written for them.

**Rules**

- 25 to 55 words, 3 or 4 sentences. The subject has at most 6 words and says what the email is about.
- Don't open with a sentence about the reader's company. Code sends it back.
- The product or plant you name must come from a fact, and the fact has to be the company talking about itself, not a visitor's question or a review. List those words under `claims`.
- Name what they make. Don't use the size of the building or how old the company is.
- Ask openly. The facts don't say the reader has the problem, so don't write as if they do. "Is it hard to keep people on stacking?" is fine. "How much is turnover costing you?" is not.
- Write "cases", "boxes" or "bags" only if the product is normally shipped that way.
- Never promise a result.
- No links, no names of people, no blanks to fill in.

**When to refuse**

If the facts show no boxes, cases or bags to stack, or production is leaving, don't write. Return `{"skip": "reason"}`. Refusing is fine.

**Return**

```json
{"subject": "", "body": "", "claims": [{"text": "the words about the reader, exactly as in the body", "fact": "C1"}]}
```
