# How it works

Each step does one job, and then the work gets checked. If an email fails, it goes back to be fixed, twice at most. If a company doesn't fit, it's dropped.

[Open the process map in Puzzle](https://app.puzzleapp.io/share/14466/factory-campaign-for-formic/section/58063). You can only view it, and you don't need a login.

I drew the map because Formic's [Head of Marketing ad](https://job-boards.greenhouse.io/formic/jobs/4724916006) asks for systems that are written down and don't depend on one person.

```mermaid
flowchart TD
  A[Find food makers<br/>Apollo] --> B{Own US plant,<br/>sells to businesses?<br/>Clay, then Claude}
  B -->|No proof| X[Dropped]
  B -->|Yes| C[Pick 10]
  C --> D[Find who runs operations<br/>Apollo]
  D --> E[Write the email<br/>Claude]
  E --> F{Code checks it,<br/>then a second agent}
  F -->|Fix, twice at most| E
  F -->|Still bad| Y[A person looks]
  F -->|Good| G[Saved, not sent]
  G -.-> H[A person says yes<br/>to the batch, then send]
  H -.-> I[Reply goes to<br/>a sales rep]
  I -.-> J[Count signed rentals<br/>and learn who buys]
  J -.-> C
```

Solid lines work today. Dotted lines are next.

## The steps

| Step | What happens | Works today? |
|---|---|---|
| 1. Find | Apollo gives US food and drink makers. Code drops repeats, companies with no website and Formic's own customers | Yes |
| 2. Check | Clay reads the website and answers yes, no or not sure. Claude opens the page and looks for the proof | Yes |
| 3. Pick | 10 companies, at random for now | Yes |
| 4. Find the person | Someone who runs operations, or the owner | Yes, but not their email address yet |
| 5. Write | A short email that starts with a Formic customer who had the same kind of problem. If the facts are too thin, the agent says no | Yes |
| 6. Check the email | Code checks sources, numbers and length. A separate agent checks the meaning | Yes |
| 7. Send | One yes for the whole batch | No |
| 8 to 12. After sending | HubSpot, replies, one follow-up, signed rentals, better ranking | No, except a one-page note for the sales rep. It says why the company was picked, what the email said and what to ask |

## Reading the map

Blue is a tool, purple is AI, orange is a person. A flask means it's built and being tested. A page means it's not built yet. Click a step to read more.

## The agent

The agent does steps 1 to 6. From step 4 on, it asks the code what to do next, does it and hands it in, so it can't skip one of those steps. A different agent has to approve the email.

- [What the agent does on each run](agent/AGENT.md)
- [How it writes](agent/WRITER.md)
- [Why Formic's customers rented](agent/CUSTOMERS.md)
- [How the second agent checks the email](agent/JUDGE.md)
- [Mistakes it made, and the rule that stops each one](agent/mistakes.json)
