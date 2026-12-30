# FairLoad – AI-assisted case steering in health insurance care management

Building AI course project

## Summary

FairLoad supports a coordinator who distributes cases from three care-management programmes (mental health, after a heart attack, kidney disease) across four regional care-navigator teams. It estimates the effort of each case and proposes a balanced allocation. A person always decides.

## Background

Statutory health insurers in Germany run care-management programmes that support insured persons with specific conditions, for example:
* **Mental health** – support during longer periods of illness and on the way back to work
* **After a heart attack** – follow-up care, rehabilitation, return to everyday life
* **Kidney disease** – support around chronic kidney disease and dialysis

Cases are handled by regional care-navigator teams. Every team covers all programmes, and a case normally goes to the team of the insured person's region. A coordinator oversees the distribution and steps in when a region is overloaded. Today this is mostly done with simple rules and personal experience.

Problems with this approach:
* **Case count is not workload.** A complex mental-health case can take many times longer than a routine follow-up after a heart attack.
* **Regions are uneven.** Some regions generate far more cases than others, so a strict region rule overloads one team while others have free capacity.
* **Uneven utilisation** builds up unnoticed until a team is overloaded and insured persons have to wait.
* **Programmes compete for the same capacity.** Without a clear picture, capacity does not necessarily go where support has the biggest effect.
* **Fairness is hard to show.** When teams feel that work is distributed unevenly, there is no objective basis for the discussion.

My motivation: I work as a coordinator in this field, distributing cases across several teams. I wanted to find out whether the methods from this course could make this daily task more transparent, fairer and more effective for insured persons.

## How is it used?

1. **Programme suggestion.** For each new case, FairLoad suggests which programme fits (mental health, cardiac, renal) and how likely the person is to benefit from support.
2. **Effort estimation.** It estimates the expected effort in hours.
3. **Allocation proposal.** It proposes which team should take which case. By default a case stays in its home region; FairLoad only suggests moving it to another, preferably neighbouring, team when its home team would otherwise be overloaded.
4. **Review.** The coordinator checks the proposal, can fix individual assignments (for example, a person who already knows a team) and lets FairLoad rearrange the rest.
5. **Decision.** The coordinator confirms. Nothing is assigned automatically, and FairLoad never decides about benefits. It only helps to decide **whom support is offered to first** – taking part stays voluntary for insured persons.

**Users:** the coordinator. **Affected:** insured persons (timely support), team members (their workload), team leads.

Viewpoints to respect:
* Insured persons must not be disadvantaged by a model. The suggestion only affects the order and channel of an offer, never access to benefits.
* Team members must not feel monitored. FairLoad works only with **team-level** data, never with individual performance.
* Team leads need to understand why a proposal looks the way it does.

## Data sources and AI methods

| Step | Data | Method from the course |
| ----------- | ----------- | ----------- |
| 1. Programme suggestion | Structured case attributes, past programme assignments | Classification: logistic regression or k-nearest neighbours |
| 2. Expected benefit | Outcome of past supported cases (e.g. successful return to work) | Logistic regression |
| 3. Effort estimation | Closed cases: attributes and actual processing time | Linear regression |
| 4. Allocation | Estimated effort, team capacity, region of each case | Simulated annealing |
| Evaluation | Separate test period of historical cases | Train/test split, cross-validation |

The **cost function** of the allocation step combines several levers, each with a weight:
* spread of utilisation between teams
* penalty for a case handled outside its home region (higher for distant regions)
* optionally: deadlines, absences, continuity with a known team

Choosing these weights is a **professional decision** to be agreed with team leads, not something the AI decides.

### Demo

`case_allocation_demo.py` is a small working prototype of steps 3 and 4 using **only synthetic data**. It learns effort coefficients from 300 invented historical cases and distributes 26 new cases from the three programmes across four regional teams. Region 1 deliberately receives the most cases. Example output:

```
strictly by region | cases outside home region: 0
  team 1:  63.7 h of 40 h (159%)
  team 2:  25.4 h of 40 h ( 64%)
  team 3:  24.6 h of 40 h ( 62%)
  team 4:  18.0 h of 40 h ( 45%)
FairLoad proposal  | cases outside home region: 10
  team 1:  33.7 h of 40 h ( 84%)
  team 2:  32.3 h of 40 h ( 81%)
  team 3:  33.3 h of 40 h ( 83%)
  team 4:  32.4 h of 40 h ( 81%)
```

With a strict region rule, team 1 is at 159 % while team 4 is at 45 %. FairLoad brings all teams to about 81–84 % by moving a limited number of cases, preferably to neighbouring regions. The weight between "balance" and "stay in the region" can be adjusted. Steps 1 and 2 are described conceptually only, because they would require health data.

## Challenges

* **Health data.** Steps 1 and 2 would need data about illnesses. In Germany, this is specially protected social and health data (GDPR Art. 9, German Social Code), and health insurers may analyse it automatically only within narrow legal limits. Any real use needs a legal basis and close work with the data protection officer.
* **Fairness towards insured persons.** A model that predicts who benefits most could disadvantage groups, for example older people or people with several conditions. Results must be checked regularly for such effects.
* **Human decision.** FairLoad only proposes. A person always decides (GDPR Art. 22).
* **Works council.** Processing workload data can touch on employee monitoring. FairLoad works on team level only and should be introduced together with the works council.
* **Biased history.** Effort and benefit estimates learned from the past also reproduce past habits and inefficiencies.
* **Unknown situations.** New programmes, legal changes or exceptional events are not in the training data. The coordinator's judgement remains essential.
* **Small data.** One department has a limited number of cases. Simple models are therefore preferable to complex ones like neural networks, which would overfit.

## What next?

* Start with step 4 (allocation), which needs no health data, and test it in a small pilot.
* Clarify the legal basis for steps 1 and 2 before any work with real data.
* Add deadlines and absences to the cost function.
* Show a simple utilisation dashboard for the coordinator and team leads.
* Skills needed: data protection and legal expertise, data engineering, and support from internal IT and process management.

## Acknowledgments

* Methods based on the [Building AI](https://buildingai.elementsofai.com/) course by the University of Helsinki and MinnaLearn (hill climbing, simulated annealing, linear and logistic regression, k-nearest neighbours, overfitting).
* Demo code written by the author, using [NumPy](https://numpy.org/) (BSD licence).
* All data in the demo is synthetic. No data from any real organisation or person is used.
