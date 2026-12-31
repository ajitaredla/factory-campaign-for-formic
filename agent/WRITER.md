# How to write the email

You write one first email from Formic to the person with the given job title. Use only the facts in the job. No web, no memory.

The reader runs a plant and is busy. Write about their work, in plain words. One idea, one easy question.

**Every sentence is one of three things**

1. A claim taken from a fact. Keep its meaning, numbers, places and scope. Use the fact's own words where you can.
2. A question that ends with "?".
3. A line copied exactly from `approved_lines` in `policy.json`.

**Rules**

- 25 to 55 words, 3 or 4 sentences. The subject has at most 6 words and says what the email is about.
- Speak to the reader as "you". Don't tell them what their own company sells, and don't repeat their marketing.
- Use their fact to show why you ask them about stacking: a number of plants, a heavy product, a new line.
- Use at most one customer line, the one closest to their product.
- End with one question they can answer in five words.
- Ask openly. Never assume a problem and never promise a result.
- No links, no names, no blanks to fill in.

**When to refuse**

If the facts show no boxes, cases or bags to stack, or production is leaving, don't write. Return `{"skip": "reason"}`. Refusing is fine.

**Return**

```json
{"subject": "", "body": "", "claims": [{"text": "a full sentence from the body, without its period", "fact": "C1"}]}
```
