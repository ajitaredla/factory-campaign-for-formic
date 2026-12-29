# Factory Campaign for Formic

**The problem:** Formic rents robots to US factories. Its [GTM Engineer ad](https://job-boards.greenhouse.io/formic/jobs/4700352006) asks for automated, AI-powered campaigns that bring in more qualified leads, with results tracked.

**My idea:** one campaign for US food factories that keep advertising jobs lifting, stacking or packing by hand.

## What I learned first

**From 24 [Formic customer stories](https://formic.co/resources/customer-stories), covering 23 companies.** Two AI readers marked each story separately. I count a problem only when both said yes.

| Before renting from Formic, the story mentions | Companies |
|---|---|
| Heavy or repetitive hand work | 20 of 23 |
| Growing, or trouble keeping up with output | 18 of 23 |
| Trouble hiring or keeping workers | 12 of 23 |

These stories show only companies that bought, so they can't prove what makes a factory buy.

**From my first test.** I first looked for hand work plus growth in the last 90 days. I drew 100 workplaces at random from the public list kept by [OSHA](https://www.osha.gov/itadata), the US workplace safety agency. All were listed as food makers with 20 or more workers. Two AI readers looked up the first 20.

- Both readers found a dated job ad for lifting, stacking or packing by hand at 2 of 20. Both were unsure about 7 others, mostly because of missing or old dates.
- 0 of 20 had news of finished growth. One had an expansion still under way, which my rule did not count.

I stopped at 20 and dropped the growth rule. Both factories with hand work had posted at least three such ads in 90 days, which gave me the idea below.

## Part 1. Who to contact, and why now

**I believe** a food factory that keeps advertising hand-work jobs is a better first contact than one that doesn't.

**Because** repeat ads can mean the factory is growing or that workers keep leaving. For 19 of the 23 companies, the stories mention at least one of those problems. But the idea itself comes from only two factories.

**The sign:** two or more job ads for the same factory, posted on different days in the last 90 days. The duties must say people lift, stack or pack by hand. A job title alone does not count.

**Who to write to:** the person who runs the plant or its operations.

**My test: is the sign common enough to keep going?** I draw 100 new factories at random from the same list, leaving out the first 100. Two AI readers check them separately, and I check every yes and every disagreement. If fewer than 5 show the sign, I drop this idea. I chose that limit myself.

**Formic's test: is it a better first contact?** Contact equal random groups with and without the sign. Send both the same plain email, with no mention of a job ad. **I'm wrong if** the group with the sign doesn't book more meetings per 100 factories, by more than luck explains.

## Part 2. What to say

**The campaign: "A robot applied for your palletizing job."** Palletizing means stacking boxes on a pallet. Each message opens with the factory's own job ad, and a robot answers it. A short video shows a robot doing that work, labelled as a simulation unless it is real Formic footage.

**I believe** this opening gets more interested replies than a plain email with the same offer.

**Because** [Formic's story about Maintex](https://formic.co/resources/customer-stories/maintex-automates-with-formic-full-service-automation) says other vendors led with a price, while Formic opened with the customer's problem. That is one customer, so this is still a guess.

**The test:** two versions with the same offer, video, length and sender. Only the opening changes. An interested reply asks a question, asks for a price or agrees to talk. **I'm wrong if** the robot opening doesn't win by more than luck explains.

**Only Formic can run this test, and food factories alone are probably too few.** Proving a rise from 2% to 4% needs about 1,100 factories for each version. My first 20 suggest that about 500 of the 4,978 on my list show the sign, or 250 for each version. With only 20 checked, the real number could be anywhere from about 60 to 1,600 (95% range). To settle it, Formic would need to add makers of other boxed goods.

**Rules for the message:**

- The subject line names Formic and says "your palletizing job", never just "your job".
- It never pretends to be a real applicant or uses a factory's job application form.
- It says it is an ad, with a postal address and a way to opt out.
- It says the robot takes the heavy work, never that workers will lose their jobs.
- It skips factories with news of layoffs, closing or a strike in the last 12 months.
- If the ad is for other work, it names that work, but only if Formic publicly shows a robot doing it.
- Every fact about the factory comes from its own ad, with a link.

## Part 3. The system I will build

**I believe** one person can run this campaign in under 60 minutes a workday.

| Step | What happens | It works if |
|---|---|---|
| 1. Find | Collects new job ads each workday, with no files moved by hand | It runs 10 workdays in a row, and a run I break on purpose sends an alert |
| 2. Check | Confirms the factory, date and hand work. Removes customers Formic names in public, and factories with layoff, closing or strike news | At least 48 of 50 kept factories are right |
| 3. Person | Finds the plant or operations manager with Apollo | At least 45 of 50 still hold that job. Names stay private |
| 4. Write | Claude writes the email and the video script. HeyGen makes the video | No invented facts in 50 messages |
| 5. Approve | A person says yes or no | 20 messages marked no or left unanswered are not sent |
| 6. Send | Goes only to test inboxes I own | Every approved message reaches my test inboxes, and none goes anywhere else |
| 7. Record | Saves every step in HubSpot | 100 of 100 test actions I add, such as a reply, appear once each |
| 8. Stop | An opt-out or reply ends all messages to that person | 20 of 20 test opt-outs and replies stop the messages |
| 9. Measure | A dashboard shows replies, meetings, open deals, cost per customer and money earned per dollar spent for each version, using sample data marked as sample | Its numbers match a count by hand |

**The system fails if** any row fails, or if checking and approving 5 new messages takes 60 minutes or more on any of the 10 days.

**Channels:** I build email and video first. I draft LinkedIn posts and paid ads but don't run them, because they need Formic's budget and approval.

**Tools:** the GTM Engineer ad names Apollo, Instantly, HeyGen and Claude, but no CRM (the system that stores customers and deals). I use HubSpot. A Formic [sales ad](https://job-boards.greenhouse.io/formic/jobs/4685610006) names Salesforce, so I keep that step easy to swap. I try Apollo and Instantly for sending, and write down which I keep and why.

**Handover:** Formic's [Head of Marketing ad](https://job-boards.greenhouse.io/formic/jobs/4724916006) asks for documented systems that don't depend on one person, so I write a short guide for running and changing it.

## What only Formic can add

- **Real results.** Test inboxes prove that the system works, not that factories like the message.
- **Its customer, open deal and opt-out lists.** I can remove only the customers it names in public.
- **Approval** from its lawyer and brand team before any real send.
- **Separate email addresses** for the campaign, starting with a few emails a day so they don't land in spam.
