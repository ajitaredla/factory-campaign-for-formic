# Factory Campaign for Formic

Formic rents robots to US factories. The robots stack and pack boxes. I built a GTM (go-to-market) agent that looks for food factories that might rent one and writes the first email to them.

It finds food makers and checks that each one runs its own plant. Then it picks the operations leader or the owner and writes the email. Code checks each email, and a second AI agent reads it too. I don't read every email. I look at the companies it stopped.

I use Apollo to find companies and people, Clay to read their websites, and Claude to check and write. Formic's [job ad](https://job-boards.greenhouse.io/formic/jobs/4700352006) names Apollo and Claude. Clay is my pick.

**No email has been sent to any factory. I start each run by hand.**

*This is my own project. Formic didn't ask for it.*

[See the process map in Puzzle](https://app.puzzleapp.io/share/14466/factory-campaign-for-formic/section/58063) or read [how it works](WORKFLOW.md).

## Why factories rent from Formic

Formic has 24 customer stories on its website, about 23 companies. I had two AI agents read all of them and note what each company was dealing with before the robots.

- 20 had heavy or repetitive work.
- 18 were growing or couldn't make enough.
- 12 couldn't find or keep enough workers.
- 8 had a problem with the upfront cost.

So each email starts with a customer who had one of these problems. The [full list](agent/CUSTOMERS.md) has the stories I use.

## An email it wrote

> **Stacking at your [city] bakery**
>
> ALTA Foods, a tortilla maker, saw its 12 stacking jobs turn over four times a year before it chose Formic to automate stacking. Formic rents robots at one fixed monthly price, with no upfront cost. Is turnover in stacking jobs a problem at your [city] bakery, where you make [product]?

The agent is told to pick the customer closest to what the reader makes. It can't change the first two sentences. I hid the city and the product so nobody can tell which bakery it is.

## Where it stands

| Test | What I needed | What I got |
|---|---|---|
| Does it pick real food makers with their own plant? | 48 of 50 right | **Passed.** 48 right, 2 unclear, 0 wrong |
| Can I trust the AI that checks the emails? | Catch every mistake I put in on purpose | **Passed.** Caught 11 of 11, and passed all 8 good emails |
| Shown a Formic customer and another company, can it pick the customer? | Right 70% of the time | **Failed.** 46%, and a coin toss gets 50% |
| Would a plant leader reply? | Real replies | **Don't know yet** |

The first test only just passed. An earlier round got 47 of 50 and failed, so I tested 50 new companies. AI agents did the judging, and at least 4 of the 48 have weak proof.

I wanted to use that third test to rank companies. It failed, so for now the agent picks them at random.

## Are the emails any good?

My first emails told people what their own company makes. An AI agent playing a busy plant leader ignored 4 of 5. So I changed them to start with a Formic customer, and tested old against new on 12 companies it hadn't written to before.

- The old version wrote 6 emails and the new one wrote 9. For the 6 companies that got both, two AI readers compared them without knowing which was new. One picked the new email for 4 of the 6, and the other for 5.
- Neither reader said a clear yes to any email. One would maybe answer 2 of the new ones, and the other 5.
- After that I fixed a few lines, including one that said more than Formic's website did, and had all 12 done again. This time 8 got an email that passed every check. The other 4 were stopped because the facts from their websites didn't show anything to stack.

It's a small test and the readers were AI, so I still don't know if a real person would reply.

## What went wrong

- **Job ads didn't work.** I tried to find factories by looking at who was hiring people to stack boxes. Most companies showed nothing, and many ads were for other jobs.
- **AI said yes too easily.** Early on, I couldn't confirm 4 of its first 9 yes answers. Now a yes only counts if the proof is on the company's website. In the last test that removed about 2 in 10 yes answers. Some of those were good companies, so I lose a few.
- **My ranking was a guess.** I hid 15 real Formic customers among 47 other companies. My ranking couldn't pick them out from their websites.
- **My code had bugs.** I asked AI agents to break it, and they did, many times. In one case an email could be changed after it was checked. I fixed what they found and added tests.
- **A visitor's question looked like proof.** The agent used a question someone had asked on a company's website as if the company had said it. The second agent caught it.

## What stops a bad email

- Every sentence needs a source, unless it's a question or one of the fixed lines about Formic and its customers.
- One agent writes and a different one checks. The one that checks has to pass a test first, and again if I change the rules.
- Mistakes go on [a list](agent/mistakes.json). I test the code and the second agent on them again, so I'll know if one comes back.
- If someone asks to stop, they don't get another email.
- If too many emails fail, can't be delivered or get reported as spam, everything stops.

Sending isn't connected yet, so I've only tested the last two with made-up data. When it is, a person will say yes once for each batch of 10. After 100 emails in a row with almost no changes, some can go out on their own. The limits are in the [settings file](policy.json).

## For developers

```
pip install pytest
python -m pytest -q
python -m example.run
```

The example uses made-up companies. I keep the real list private.

## Next

1. Connect the sending: work emails, HubSpot to keep track of customers, replies, and a short video for people who answer, made with HeyGen, which is also in the job ad.
2. Send a small batch and see who replies.
3. Rank companies by what real customers have in common, and test it on customers I haven't used yet.

