# Factory Campaign for Formic

Formic rents robots to US factories. I'm building a campaign that finds food makers that could use one and writes to the person who runs the plant.

*An independent project. Not made by or for Formic.*

## Where it stands

| Part | Status |
|---|---|
| Choose which companies to contact | Four rules tested, none passed. The fifth is next |
| Find companies | I pulled lists of US companies coded as food or drink makers from Apollo through Claude. It does not run on a schedule yet |
| Check, find the manager, write, approve, send, record, stop, measure | Not built |

## Why food makers

Two AI readers went through 24 [Formic customer stories](https://formic.co/resources/customer-stories) covering 23 companies. In 20 of them, the robot stacks boxes on pallets, and 15 of the 23 make food or drinks.

These stories show only companies that bought, so they can't prove what makes a company buy.

## Four rules tested, none passed

I set the pass marks before looking at any results. Two AI readers checked every company separately. On the second and third rules, I made the final call.

| Rule for choosing a company | Needed | Got | What it taught me |
|---|---|---|---|
| Hand work, plus growth in the last 90 days | 5 of 100 | 0 of the first 20, so I stopped early | None of the 20 showed clear growth from the outside |
| Two or more ads for hand work in 90 days | 5 of 100 | 0 of the first 20, so I stopped early. The AI readers said yes to 2, and I rejected both | It counted jobs that don't fit, such as mixing dough and loading trucks |
| One open job stacking or packing by hand | 2 of 20 | 1 of 20 | Most of the 20 had no matching job. Most ads that came close didn't clearly say the work is by hand |
| Website shows its own factory and boxed products | 13 of 15 of Formic's own food customers | 8 of 15 | It tested how a website is worded, not whether a robot would help |

I also ran the fourth rule on 20 random companies. Both readers passed 4, and I needed 5. They gave the same answer on 17, and I needed 18. While they were still working, I replaced one check, my own review of all 20, with this comparison. I had not seen any results.

**Next rule:** the company runs its own US factory and sells to stores or other businesses. It must get 48 of 50 right on companies I haven't looked at. This rule only removes companies that can't use a robot. It doesn't show who needs one first.

## How it will work

```mermaid
flowchart TD
  A[Find companies<br/>Apollo] --> B[Check them<br/>Claude]
  B --> C[Find the plant manager<br/>Apollo]
  C --> D[Write email and video<br/>Claude and HeyGen]
  D --> E{Does a person approve?}
  E -->|Yes| F[Send to my test inboxes only]
  E -->|No| G[Not sent]
  F --> H[Record in HubSpot]
  F --> I[Stop after a reply or opt-out]
  H --> J[Measure results]
```

## Choices I made

- **A person will approve every message.** One wrong claim to a factory costs more than a slower send.
- **Claude must quote its proof.** If the company's site doesn't show it, the answer is "not sure", never "yes".
- **Apollo, Claude and HeyGen** are named in Formic's [GTM Engineer ad](https://job-boards.greenhouse.io/formic/jobs/4700352006). HubSpot is my choice, because the ad names no system for storing customers.

## Limits

- Test inboxes can show that the system works. They can't show that factories will reply.
- I can leave out only the customers Formic names in public.
