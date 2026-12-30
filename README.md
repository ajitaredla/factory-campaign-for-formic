# Factory Campaign for Formic

Formic rents robots to US factories by the month. Rentals like this can run [3 or 5 years](https://www.controleng.com/robotics-as-a-service-expands-new-headquarters-machine-tending/), so one signed factory can pay for years.

I'm building an outreach line that finds food makers, checks them, writes to the person who runs operations, and stops itself when something is wrong. AI agents do the work. Code decides what may move on. A person handles only the exceptions and gives one yes per batch.

**Today I start each run by hand, and no email has been sent to any factory.**

*An independent project. Not made by or for Formic.*

**See the whole process:** [the map in Puzzle](https://app.puzzleapp.io/share/14466/factory-campaign-for-formic/section/58063), explained in [WORKFLOW.md](WORKFLOW.md).

## An email it wrote

> **Stacking cases across ▇▇▇▇ facilities**
>
> You have team members across ▇▇▇▇ production facilities. Formic rents robots at one fixed monthly price, with no upfront cost. Kari-Out's output rose 25% with Formic's palletizing robots, and it ordered 6 more. At any of the ▇▇▇▇, are cases stacked on pallets by hand?

The first sentence comes from the company's website, with the detail that could identify it hidden here. The next two were approved once, from Formic's own pages, so nobody has to approve them again in each email.

## Practice run

| | Companies |
|---|---|
| Picked at random from 47 checked food makers | 10 |
| Stopped: no contact found | 1 |
| Stopped: the writer refused, because the company says production is moving abroad | 1 |
| Stopped: the judge sent the email back, then the writer refused because the facts were too thin | 1 |
| Emails that passed every check | 7 |
| Emails sent | 0 |

This is the second set of emails for the same 10 companies. An AI agent reading the first set as a busy plant leader would have answered one or two of 8, so I changed the writing rules. In a blind comparison of all 8 pairs, a second agent liked the new version better in 5, the old one in 2, and tied 1. It would still answer only one.

So the emails are checked, but not good enough yet. That is the next thing to fix, and only real replies can prove it.

## The gates

| Gate | Passes when | Now |
|---|---|---|
| Is it a real fit? | 48 of 50 kept companies are judged right | **Failed.** 47 right, 3 unclear, 0 wrong |
| Does the ranking beat chance? | It scores a real Formic customer above another company at least 70% of the time | **Failed.** 46%, and a coin toss is 50% |
| Can the AI judge be trusted? | It catches every planted error and passes 80% of good emails | Passed. 8 of 8 errors, 7 of 8 good emails |
| Is the email true? | Code: every sentence is a sourced claim, a question or an approved line. Judge: the meaning matches the source | 7 of 8 passed |
| May it be sent? | The fit check, the judge and the email checks pass, the footer has an address and a way to opt out, and a person says yes to the batch | Off |

Because the ranking failed, companies are picked at random. Because the fit check failed, sending stays off.

The line also stops itself when 30% of the last 20 drafts fail (after at least 10), when more than 2% of emails bounce (after 50 sent), or when spam reports reach 0.1%. Below 1,000 emails, that means one report. A file named `STOP` halts it at once.

## How a person's work shrinks

1. **Practice (now).** Emails are saved, not sent.
2. **One yes per batch** of 10, exactly as written. A changed email needs a new yes.
3. **Automatic for random picks,** after 100 approved emails in a row with 2% or fewer changed. Top companies always wait for a yes.

The 100 and the 2% are my choices. The idea of easing off step by step comes from teams like [LangChain](https://www.langchain.com/blog/how-we-built-langchains-gtm-agent), where emails to one tier of leads go out if the sales rep doesn't act within 48 hours.

## What failed, and what I learned

| Test | Needed | Got | Lesson |
|---|---|---|---|
| Three ways to spot hand work from growth news and job ads | 5 of 100, 5 of 100, 2 of 20 | 0 of 20, 0 of 20, 1 of 20 | Most companies show nothing, and job ads matched the wrong jobs |
| Website shows its own factory and boxed products | 13 of 15 | 8 of 15 | It tested how a website is worded, not whether a robot would help |
| Own US plant, sells to businesses, checked by Claude alone | 48 of 50 | 4 of the first 9 not confirmed | An AI's yes needs proof from the page |
| The same rule, with Clay and a proof check | 48 of 50 | 47 of 50 | The proof check dropped 5 of 55 yes answers |
| Ranking by five public signs | 70% | 46% | I hid 15 real customers among 47 other companies. Their websites, read this way, didn't give them away |

Each time a rule failed, I replaced it and set a new pass mark before testing. In the fit check with Clay, 10 of the 50 came from an earlier run, and I told the judge partway to search the web before answering "unclear". The ranking test is small, and some of the 47 could be future customers.

In three rounds, agents attacked the code and found 26 holes. For example, a worker could swap an email after it was checked. I closed them and added tests. Code still can't catch a false hint inside a question or a subject line. That is the judge's job, and the judge is also an AI.

## Who Formic's customers are

Two AI readers went through 24 [customer stories](https://formic.co/resources/customer-stories) covering 23 companies. In 20, the robot stacks boxes on pallets. In 20, the work was heavy or repetitive, and 18 mention growth or too little capacity. Both readers named the same decision maker in 17: 10 operations or other leaders, 6 owners or presidents, 1 plant manager. So the line writes to operations leaders first, then owners. These are only the customers Formic chose to feature.

## Run it

```
pip install pytest
python -m pytest -q
python -m example.run
```

The example uses made-up companies and shows a passed email, a repair and three stops.

| File | What it does |
|---|---|
| [policy.json](policy.json) | Every limit, pass mark and approved line, in one place |
| [factory/gates.py](factory/gates.py) | The checks |
| [factory/line.py](factory/line.py) | Moves each company along, keeps the log, stops the line |
| [factory/rank.py](factory/rank.py) | Ranking, its test, and picking the contact |
| [tests/test_factory.py](tests/test_factory.py) | Tries to break the line |

## Not built yet

- **A daily start.** The agents run in my Claude workspace and hand their work to this code.
- **Real sending:** work emails, the follow-up, a HeyGen video for people who reply, and HubSpot to keep the records. Bounces and spam reports are entered by hand.

Next: write better emails, test the fit check on 50 new companies, and test a new ranking on customers I haven't used yet.

Apollo finds the companies and contacts, Clay reads their websites, and Claude checks, writes and judges. Apollo, Claude and HeyGen are named in Formic's [GTM Engineer ad](https://job-boards.greenhouse.io/formic/jobs/4700352006). Clay and HubSpot are my choices. I keep the list of companies private.
