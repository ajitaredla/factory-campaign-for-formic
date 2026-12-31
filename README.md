# Factory Campaign for Formic

Formic rents robots to US factories. The robots stack and pack boxes. I built a GTM (go-to-market) agent that looks for food factories that might rent one and writes the first email to them.

It finds food makers and checks that each one runs its own plant. Then it picks the operations leader or the owner and writes the email. Code checks each email, and a second AI agent reads it too. I don't read every email. I look at the companies it stopped.

**No email has been sent to any factory. I start each run by hand.**

*This is my own project. Formic didn't ask for it.*

[See the process map in Puzzle](https://app.puzzleapp.io/share/14466/factory-campaign-for-formic/section/58063) or read [how it works](WORKFLOW.md).

## An email it wrote

> **Stacking cases of [product]**
>
> Your [product] are made for [type of buyer]. Kari-Out's output rose 25% with Formic's palletizing robots, and it ordered 6 more. Formic rents robots at one fixed monthly price, with no upfront cost. How are your cases stacked on pallets today?

The first sentence comes from the company's website. The next two come from Formic's website, and the agent can't change them. I hid the words that would give the company away.

## Where it stands

| Test | What I needed | What I got |
|---|---|---|
| Does it pick real food makers with their own plant? | 48 of 50 right | **Passed.** 48 right, 2 unclear, 0 wrong |
| Can I trust the AI that checks the emails? | Catch every mistake I put in on purpose | **Passed.** Caught 8 of 8, and passed all 8 good emails |
| Can it tell who is most likely to rent? | Right 70% of the time | **Failed.** 46%, and a coin toss gets 50% |
| Would a plant leader reply? | Real replies | **Don't know yet** |

The first test only just passed. An earlier round got 47 of 50 and failed, so I tested 50 new companies. AI agents did the judging, and at least 4 of the 48 have weak proof.

The ranking failed, so the agent doesn't use it. For now it picks companies at random.

## The last run

I gave it 10 companies picked at random.

- For 5, it wrote an email that passed every check.
- 4 were stopped because nothing on their website showed boxes to stack.
- 1 was stopped because it couldn't find anyone to write to.

Then I asked another AI agent to read the 5 emails as a busy plant leader. It said maybe to the one above and no to the other four. A plant leader already knows what their company makes, so the first sentence was wasted. I need to fix that before I send anything.

## What went wrong

- **Job ads didn't work.** I tried to find factories by looking at who was hiring people to stack boxes. Most companies showed nothing, and many ads were for other jobs.
- **AI said yes too easily.** Early on, I couldn't confirm 4 of its first 9 yes answers. Now a yes only counts if the proof is on the company's website. In the last test that removed about 2 in 10 yes answers. Some of those were good companies, so I lose a few.
- **My ranking was a guess.** I hid 15 real Formic customers among 47 other companies. My ranking couldn't pick them out from their websites.
- **My code had bugs.** I asked AI agents to break it, and they did, many times. In one case an email could be changed after it was checked. I fixed what they found and added tests.

## What stops a bad email

- Every sentence needs a source, unless it's a question or one of a few fixed lines about Formic.
- One agent writes and a different one checks.
- The one that checks has to pass a test first, and again if I change the rules.
- If someone asks to stop, they don't get another email.
- If too many emails fail, can't be delivered or get reported as spam, everything stops.

Sending isn't connected yet, so I've only tested the last two with made-up data. When it is, a person will say yes once for each batch of 10. After 100 emails in a row with almost no changes, some can go out on their own. The limits are in the [settings file](policy.json).

## For developers

```
pip install pytest
python -m pytest -q
python -m example.run
```

The example uses made-up companies.

## Next

1. Write a better email. I'll open with what a Formic customer got.
2. Rank companies by what real customers have in common, and test it on customers I haven't used yet.
3. Connect the sending: work emails, HubSpot to keep track of customers, replies, and a short HeyGen video for people who answer.

I use Apollo to find companies and people, Clay to read their websites, and Claude to check and write. Formic's [job ad](https://job-boards.greenhouse.io/formic/jobs/4700352006) names Apollo, Claude and HeyGen. Clay and HubSpot are my picks. I keep the company list private.
