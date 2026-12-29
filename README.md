# Factory Campaign for Formic

**The problem:** Formic rents robots to US factories. Its [GTM Engineer ad](https://job-boards.greenhouse.io/formic/jobs/4700352006) asks for automated, AI-powered campaigns that bring in more qualified leads (likely buyers), with results tracked.

**My idea:** one campaign for US food factories with a job open today for stacking or packing boxes by hand.

## What I learned first

**From 24 [Formic customer stories](https://formic.co/resources/customer-stories), covering 23 companies.** Two AI readers marked each story separately. I count a problem only when both said yes.

| Before renting from Formic, the story mentions | Companies |
|---|---|
| Heavy or repetitive hand work | 20 of 23 |
| Growing, or trouble keeping up with output | 18 of 23 |
| Trouble hiring or keeping workers | 12 of 23 |

These stories show only companies that bought, so they can't prove what makes a factory buy.

**From two small tests that failed.** I drew workplaces at random from the public list kept by [OSHA](https://www.osha.gov/itadata), the US workplace safety agency. All were listed as food makers with 20 or more workers. Two AI readers looked up each one separately.

| Rule I tried | Result | What I learned |
|---|---|---|
| Hand work plus growth in the last 90 days | 0 of 20 | Growth is rarely visible from outside |
| Two or more hand-work job ads in 90 days | 0 of 20 | The rule let in the wrong jobs and missed good ones |

In the second test, both AI readers said yes to 2 factories. I checked them and said no to both. One was hiring a dough mixer and a truck loader, which is not box stacking. The other had one clear box-stacking ad and one mixed ad. It failed the two-ad rule, but my new rule would count it. The second test also missed factories with only one ad, and the first missed one whose open ad showed no date.

I planned 100 factories for each test and stopped at 20, because neither rule was worth finishing.

## Part 1. Who to contact, and why now

**I believe** a food factory with an open box-stacking or packing job is a better first contact than one without.

**Because** in 20 of the 23 companies' stories, people did heavy or repetitive hand work before the robots came. An open job shows that people do this work by hand today. It doesn't show that the factory is struggling.

**The sign:** a job open today, on the company's own job site, for this factory. The duties must say people stack or pack boxes, cases or other finished products by hand. Mixing, truck loading, forklift work and job titles alone do not count.

**Who to write to:** the person who runs the plant or its operations.

**My test: is the sign common enough to keep going?** I take 20 factories from the same random list that nobody has looked up. Two AI readers check them separately, and I judge every yes, every unsure and every disagreement. **The pass mark is at least 2 of 20**, set before looking. If it fails, I stop using job ads to choose factories.

Luck matters with only 20. If 1 in 10 factories truly has the sign, I would still fail about 4 times in 10. If only 1 in 20 has it, I would pass about 1 time in 4. So a pass means only that the idea is worth building.

**Formic's test: is it a better first contact?** Contact equal random groups with and without the sign. Send both the same plain email, with no mention of a job ad. **I'm wrong if** the group with the sign doesn't book more meetings per 100 factories, by more than luck explains.

## Part 2. What to say

**The campaign: "A robot applied for your palletizing job."** Palletizing means stacking boxes on a pallet. Each message opens with the factory's own job ad, and a robot answers it. A short video shows a robot doing that work, labeled as a simulation unless it is real Formic footage.

**I believe** this opening gets more interested replies than a plain email with the same offer.

**Because** [Formic's story about Maintex](https://formic.co/resources/customer-stories/maintex-automates-with-formic-full-service-automation) says other vendors led with a price, while Formic opened with the customer's problem. That is one customer, so this is still a guess.

**The test:** two versions with the same offer, video, length and sender. Only the opening changes. An interested reply asks a question, asks for a price or agrees to talk. **I'm wrong if** the robot opening doesn't win by more than luck explains.

**Only Formic can run this test, and food factories alone are probably too few.** Proving a rise in interested replies from 2% to 4% needs about 1,100 factories for each version. If 2 in 20 factories show the sign, that is about 500 of the 4,978 on my list, or 250 for each version. To settle it, Formic would need to add makers of other boxed goods.

**Rules for the message:**

- The subject line names Formic and says "your palletizing job", never just "your job".
- It never pretends to be a real applicant or uses a factory's job application form.
- It says it is an ad, with a postal address and a way to opt out.
- It says the robot takes the heavy work, never that workers will lose their jobs.
- It skips factories with news of layoffs, closing or a strike in the last 12 months.
- If the ad is for packing, not pallets, it says so, and only if Formic publicly shows a robot doing that work.
- It is not sent if the job has closed.
- Every fact about the factory comes from its own ad, with a link.

## Part 3. The system I will build

**I believe** one person can run this campaign in under 60 minutes a workday.

| Step | What happens | It works if |
|---|---|---|
| 1. Find | Collects open job ads each workday, with no files moved by hand | It runs 10 workdays in a row, and a run I break on purpose sends an alert |
| 2. Check | Confirms the factory, the hand work and that the job is still open. Removes customers Formic names in public, and factories ruled out in Part 2 | At least 48 of 50 kept factories are right |
| 3. Person | Finds the plant or operations manager with Apollo, a contact database | At least 45 of 50 still hold that job. Names stay private |
| 4. Write | Claude writes the email and the video script. HeyGen, an AI video tool, makes the video | No invented facts in 50 messages |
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
- **Approval** from its lawyer and brand team before any factory gets a message.
- **Separate email addresses** for the campaign, starting with a few emails a day so they don't land in spam.
