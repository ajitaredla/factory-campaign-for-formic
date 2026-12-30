# Factory Campaign for Formic

Formic rents robots to US factories by the month. [Control Engineering](https://www.controleng.com/robotics-as-a-service-expands-new-headquarters-machine-tending/) describes 3- or 5-year contracts, so one signed factory can pay for years. I'm building a campaign that finds food makers like the ones that already rent, and writes to operations leaders and owners, who led the decision in most of its customer stories.

*An independent project. Not made by or for Formic.*

**See the whole process:** [the map in Puzzle](https://app.puzzleapp.io/share/14466/factory-campaign-for-formic/section/58063), explained in [WORKFLOW.md](WORKFLOW.md).

## Where it stands

| Part | Status |
|---|---|
| Find companies | Works, started by hand |
| Check that each one is a real fit | Works, started by hand. 47 of 50 right, and I needed 48, so it has not passed |
| Rank them, find the decision maker, write, approve, send, record, measure | Not built |

## What Formic's customers show

Two AI readers went through 24 [Formic customer stories](https://formic.co/resources/customer-stories) covering 23 companies.

| Question | What the stories say | How I use it |
|---|---|---|
| Who rents? | 15 of 23 make food or drinks. In 20, the robot stacks boxes on pallets | Start with food and drink makers |
| Why? | Heavy, repetitive work in 20, growth or too little capacity in 18, hiring trouble in 12 | Open with heavy work and capacity, not hiring |
| Who led the decision? | In the 17 where both readers named the same person: 10 operations or other leaders, 6 owners or presidents, 1 plant manager | Write to operations leaders and owners first |

These are only the customers Formic chose to feature, so this is a starting point, not proof.

## How the check works

The rule: the company makes food or drinks in its own US plant and sells to stores or other businesses.

1. **Apollo** gives a list of US food and drink makers with 11 to 2,000 people.
2. **Plain filters** drop repeats, companies with no website, and the customers Formic names in public.
3. **Clay** reads each company's website, answers yes, no or not sure, and copies the sentences that prove it.
4. **Claude agents** open those pages and look for the sentences, or better ones on the same site. If the proof isn't there, the company is dropped.
5. **A separate Claude agent** judges the companies that passed, without seeing the earlier answers. This step is only for testing.

## Latest result

| | Companies |
|---|---|
| Checked | 125 |
| Clay said yes | 55 |
| Kept after the proof check | 50 |
| Judged right | 47 |
| Judged unclear | 3 |
| Judged wrong | 0 |

I set the pass mark at 48 before the test, and unclear counts as a miss. So this is a fail by one.

The 50 come from two runs. Between them, I left out CBD companies and stopped having Claude research the ones Clay wasn't sure about. Before the last 50 companies, I told the judge to search the web before answering "unclear".

The judge is also an AI and read most pages as summaries, so it can be wrong too.

## Five rules tested, none passed

| Rule for choosing a company | Needed | Got | What it taught me |
|---|---|---|---|
| Hand work, plus growth in the last 90 days | 5 of 100 | 0 of the first 20, so I stopped early | Growth was hard to see from the outside |
| Two or more ads for hand work in 90 days | 5 of 100 | 0 of the first 20, so I stopped early | It counted jobs that don't fit, such as mixing dough |
| One open job stacking or packing by hand | 2 of 20 | 1 of 20 | Most of the 20 had no matching job |
| Website shows its own factory and boxed products | 13 of 15 of Formic's own food customers | 8 of 15 | It tested how a website is worded, not whether a robot would help |
| Own US plant, sells to businesses | 48 of 50 | 47 of 50 | With Claude alone, 4 of the first 9 yes answers could not be confirmed, so I added Clay and a proof check. That check dropped 5 of Clay's 55 yes answers |

The fifth rule only removes companies that can't use a robot. It doesn't show who should come first. I plan to rank companies by how much they look like the customers above.

## What comes next

```mermaid
flowchart TD
  A[Find companies<br/>Apollo] --> B[Check them<br/>Clay]
  B --> C[Check the proof<br/>Claude]
  C -.-> D[Rank by likeness<br/>to past customers]
  D -.-> E[Find the operations<br/>leader or owner<br/>Apollo]
  E -.-> F[Write emails and video<br/>Claude and HeyGen]
  F -.-> G{Does a person<br/>approve?}
  G -.->|No| H[Fix or drop]
  G -.->|Yes| I[Send, then record<br/>in HubSpot]
  I -.-> J{Did they reply?}
  J -.->|Yes| K[Sales rep books<br/>a meeting]
  J -.->|No| L[One follow-up,<br/>then stop]
  K -.-> M[Track meetings, rentals,<br/>renewals and added robots]
  L -.-> M
  M -.-> D
```

Solid lines work today. Dotted lines are planned.

The score is signed rentals, not replies, and what is learned from signed factories changes the ranking. In this project, emails go only to my test inboxes. That can show the loop works, but not that it brings in customers.

I'll test the check again on 50 new companies before it runs on a schedule.

Apollo, Claude and HeyGen are named in Formic's [GTM Engineer ad](https://job-boards.greenhouse.io/formic/jobs/4700352006). Clay and HubSpot are my choices.
